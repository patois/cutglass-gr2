# SPDX-License-Identifier: MIT
"""Paired LIVE tempo measurements. Synthetic stereo inputs, no audio devices."""
import argparse
from contextlib import contextmanager
import ctypes as C
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
from tempo_analysis import Analyzer
from tempo_lock import TempoLock
from tempo_model import ModelSlot,close_pools
from live_tempo import LiveTempoLock
from tempo_signals import impulses

RATE=48000
TEMPOS=(74,85,90,96,120,128,160,174)
STRAIGHT=dict(syncopated=False,hats=.14)
BUSY=dict(division=4,hats=.60,swing=.12,jitter=.005,drop=7)


@contextmanager
def worker(runtime=None):
    """Compile the real capture/analyzer code with a finite in-memory input."""
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'worker.so'
        subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',
                        str(ROOT/'tests/tempo_worker.c'),'-lm','-ldl','-pthread','-o',str(path)],check=True)
        if runtime:
            for name in ('tempo-model','tempo-model.onnx','libonnxruntime.so.1'):
                (path.parent/name).symlink_to((runtime/name).resolve(strict=True))
        lib=C.CDLL(str(path))
        lib.test_capture_open.restype=C.c_void_p
        lib.test_capture_close.argtypes=lib.test_capture_reset.argtypes=[C.c_void_p]
        lib.test_capture_close.restype=lib.test_capture_reset.restype=None
        lib.deck_append.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        lib.deck_append.restype=None
        lib.test_fixture_s16.argtypes=[C.c_void_p,C.c_int,C.c_double,C.c_int]
        try:yield lib
        finally:
            if runtime:close_pools()


class Stream:
    def __init__(self,lib):
        self.lib=lib
        self.analyzer=Analyzer(lib)
        self.engine=lib.test_capture_open()
        if not self.engine:
            self.analyzer.close()
            raise MemoryError
        # Separate model histories let the previous policy request work
        # on its original schedule when LIVE skips a clear drum grid.
        self.reference=ModelSlot(self.analyzer.model.pool) if self.analyzer.model else None
        self.requests=[0,0]
        self.old=TempoLock()
        self.current=LiveTempoLock()
        self.frames=0

    def close(self):
        if self.reference:self.reference.close()
        self.analyzer.close()
        self.lib.test_capture_close(self.engine)

    def poll(self,pcm):
        assert len(pcm)%4==0
        count=len(pcm)//4
        self.lib.deck_append(self.engine,pcm,count)
        self.frames+=count
        a=self.analyzer
        if not a.capture(self.engine):raise RuntimeError('Capture failed')
        native=a.native_result()
        evidence=a.result(native)
        previous=dict(native)
        previous.pop('live_window',None)
        if self.reference:
            previous=self.reference.result(previous,a.cursor[0],a.epoch,a.snapshot,live=True)
        now=self.frames/RATE
        old=self.old.observe(previous,now,a.epoch)
        new=self.current.observe(evidence,now,a.epoch)
        # Reproducible source time. An optional inference result becomes
        # available on the following poll for both versions. Never time the
        # speed of the builder or conflate this with wall-clock acquisition.
        for i,slot in enumerate((self.reference,a.model)):
            if slot and slot.future:
                if slot.requested==a.cursor[0]:self.requests[i]+=1
                slot.future.result()
        return now,old[0],new[0]

    def play(self,pcm,frames=RATE//2):
        return [self.poll(pcm[i:i+4*frames]) for i in range(0,len(pcm)-4*frames+1,4*frames)]


def patterns(lib):
    for bpm in (*TEMPOS,50,60,200,210):
        edge=bpm not in TEMPOS
        for mode in range(2 if edge else 3):
            pcm=C.create_string_buffer(24*RATE*4)
            if not lib.test_fixture_s16(pcm,24*RATE,bpm,mode):raise MemoryError
            yield 'steady',f'fixture{mode}',0,bpm,pcm.raw
        for name,options in (('straight',STRAIGHT),('offset',{}),('busy',BUSY)):
            if not edge or name!='offset':
                yield 'steady',name,0,bpm,impulses(bpm,24,**options)
    for bpm in TEMPOS:
        length=round(16*bpm/60)*60/bpm
        pcm=b''.join(impulses(bpm,length,**settings) for settings in (STRAIGHT,BUSY,{}))
        yield 'texture','drums',0,bpm,pcm
    for first,last in ((90,180),(180,90),(90,120),(120,90),(96,128),(128,96)):
        for name,options in (('straight',STRAIGHT),('offset',{})):
            pcm=impulses(first,30,**options)+impulses(last,30,**options)
            yield 'change',name,first,last,pcm


def score(rows,goal,index,offset):
    misses=[t-offset for row in rows if (t:=row[0])>offset and abs((row[index] or 0)-goal)>.02*goal]
    start=max(misses,default=0)+.5
    return start if start<=rows[-1][0]-offset-5 else None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime',type=Path,help='Enable the source-built model from this runtime directory.')
    args=parser.parse_args()
    with worker(args.runtime) as lib:
        totals={}
        requests=[0,0]
        for group,name,first,last,pcm in patterns(lib):
            stream=Stream(lib)
            try:
                if args.runtime and not stream.analyzer.model:raise RuntimeError('Model unavailable')
                rows=stream.play(pcm)
            finally:stream.close()
            results=[score(rows,last,i,30 if first else 0) for i in (1,2)]
            print(json.dumps(dict(group=group,pattern=name,first=first,goal=last,
                                  previous=results[0],live=results[1])),flush=True)
            totals.setdefault(group,[]).append(results)
            for i,n in enumerate(stream.requests):requests[i]+=n
        if args.runtime:print('Model requests, previous and LIVE',*requests)
        for group,results in totals.items():
            for name,values in zip(('previous','live'),zip(*results)):
                ok=[v for v in values if v is not None]
                print(group,name,len(ok),'of',len(results),'median seconds among passes',median(ok) if ok else '-')


if __name__=='__main__':main()
