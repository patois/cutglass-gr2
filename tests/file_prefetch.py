# SPDX-License-Identifier: MIT
"""A repeating stationary file must finish both-side prefetch, then go idle."""
from array import array
import ctypes as C
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,NativeFileSource,PrefetchBudget
from playlist import Track,RATE,identity


class ConstantDecoder:
    def __init__(self):self.cancelled=threading.Event()
    def cancel(self):self.cancelled.set()
    def probe(self,path):
        path=Path(path);return Track(path,RATE,RATE,2,RATE,identity(path))
    def read(self,track,start,count):return array('f',(.125,-.125))*count


def wait(test):
    end=time.monotonic()+10
    while time.monotonic()<end:
        if test():return
        time.sleep(.01)
    raise AssertionError('Prefetch did not reach its bounded target window')


def main(library):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    lib.pipeline_open.argtypes=[];lib.pipeline_open.restype=p
    lib.pipeline_close.argtypes=[p];lib.pipeline_close.restype=None
    handle=lib.pipeline_open();assert handle
    class CountedSource(NativeFileSource):
        encodes=0
        advance_cache=False
        low_memory=False
        def encode(self,program,**kwargs):
            if self.low_memory and threading.current_thread() is deck.worker:raise MemoryError
            self.encodes+=1;result=super().encode(program,**kwargs)
            if self.advance_cache and threading.current_thread() is deck.worker:
                state=self.status();assert self.seek(state.position+RATE/100)
            return result
    source=CountedSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*12)
    deck=FileDeck(source,ConstantDecoder)
    def stable(first,end,encodes):
        wait(lambda:source.status().first==first and source.status().end==end)
        time.sleep(.15);count=source.encodes;time.sleep(.35)
        assert source.encodes==count==encodes,(source.encodes,count,encodes)
        status=source.status();assert status.end-status.first==source.capacity
        assert not deck.snapshot()['error']
    try:
        with tempfile.TemporaryDirectory(prefix='cutglass-prefetch-') as td:
            path=Path(td)/'constant.wav';path.write_bytes(b'Synthetic decoder identity fixture')
            deck.configure(repeat='ALL');deck.load((path,))
            wait(lambda:deck.snapshot()['phase']=='READY')
            origin=int(source.status().position);assert origin>source.capacity
            first=origin-source.capacity//2;end=first+source.capacity
            stable(first,end,3)
            margin=source.capacity//4
            source.low_memory=True
            assert source.seek(first+margin//2)
            wait(lambda:'memory' in deck.snapshot()['error'])
            assert deck.worker.is_alive() and not deck.snapshot()['worker_busy']
            assert source.status().first==first and source.status().end==end
            source.low_memory=False;deck.cache_event.set()
            stable(first-margin,end-margin,4)
            assert source.seek(end-margin-margin//2)
            stable(first,end,5)
            # Move the source head slightly during every cache encode. Eager
            # tiny forward jobs must not starve completion of the past half.
            epoch=source.status().epoch;before=source.encodes;source.advance_cache=True
            deck.load((path,))
            wait(lambda:source.status().epoch!=epoch and deck.snapshot()['phase']=='READY')
            wait(lambda:source.status().end-source.status().first==source.capacity)
            count=source.encodes;time.sleep(.35)
            assert source.encodes==count and count-before<=5,(before,count,source.encodes)
            status=source.status();assert status.first<status.position<status.end
            assert status.end-status.position>RATE*2
            # A contact holds speculative prefetch, while initial playback
            # and both short reserves fill even with the shared slot occupied.
            large_handle=lib.pipeline_open();assert large_handle
            large=NativeFileSource(SimpleNamespace(lib=lib,handle=large_handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*48)
            extra=FileDeck(large,ConstantDecoder)
            budget=extra.prefetch=PrefetchBudget()
            budget.slot.acquire()
            try:
                extra.configure(repeat='ALL');extra.load((path,))
                def buffered():
                    s=large.status()
                    return s.position-s.first>=RATE*8 and s.end-s.position>=RATE*8
                wait(buffered)
                budget.frame(time.monotonic(),True,False)
                budget.slot.release()
                time.sleep(.1)
                s=large.status();assert s.end-s.first<large.capacity
                wait(lambda:large.status().end-large.status().first==large.capacity)
                assert not extra.snapshot()['error']
                # With a warm record, defer margin filling at ten seconds
                # of runway. A new head with five seconds must bypass it.
                state=large.status()
                budget.start_playback(time.monotonic(),[SimpleNamespace(file_info=extra.snapshot())])
                assert budget.resume_at>time.monotonic()+4
                assert large.seek(state.end-RATE*10)
                extra.cache_event.set()
                time.sleep(.15)
                assert large.status().end==state.end
                assert large.seek(state.end-RATE*5)
                extra.cache_event.set()
                wait(lambda:large.status().end>=state.end+RATE*4)
                assert time.monotonic()<budget.resume_at
                assert large.status().epoch==state.epoch
                print('PASS: startup defers speculative fill but a low reserve still refills')
            finally:extra.close();lib.pipeline_close(large_handle)
            # With less than one CHUNK of forward demand, an out-of-cache
            # seek must fill through the head before backfilling history. The
            # old choice kept resetting its empty window and never became ready.
            small_handle=lib.pipeline_open();assert small_handle
            small=NativeFileSource(SimpleNamespace(lib=lib,handle=small_handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*5)
            small_deck=FileDeck(small,ConstantDecoder)
            try:
                small_deck.configure(repeat='ALL');small_deck.load((path,))
                wait(lambda:small_deck.snapshot()['phase']=='READY' and small.status().end-small.status().first==small.capacity)
                prior=small.status();target=prior.end+RATE*2
                assert small.seek(target)
                wait(lambda:not small.status().loading and small.status().end-small.status().first==small.capacity)
                status=small.status();assert status.first<target<status.end
                assert status.epoch==prior.epoch+1,(prior.epoch,status.epoch)
                time.sleep(.2);assert small.status().epoch==status.epoch
                assert not small_deck.snapshot()['error']
            finally:small_deck.close();lib.pipeline_close(small_handle)
        print('PASS: out-of-cache seek with a five-second cache fills through the head before history; one window reset')
        print(f'PASS: advancing-head prefetch fills both sides in {count-before} jobs and idles')
        print('PASS: stationary repeated-file prefetch fills both sides in three jobs, then idles; left/right movement each needs one job and settles')
    finally:deck.close();lib.pipeline_close(handle)


if __name__=='__main__':main(sys.argv[1])
