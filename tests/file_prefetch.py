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
from file_deck import FileDeck,NativeFileSource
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
        def encode(self,program):self.encodes+=1;return super().encode(program)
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
            assert source.seek(first+margin//2)
            stable(first-margin,end-margin,4)
            assert source.seek(end-margin-margin//2)
            stable(first,end,5)
        print('PASS: stationary repeated-file prefetch fills both sides in three jobs, then idles; left/right movement each needs one job and settles')
    finally:deck.close();lib.pipeline_close(handle)


if __name__=='__main__':main(sys.argv[1])
