# SPDX-License-Identifier: MIT
"""Exercise actual decoder, worker and native cache without device I/O."""
from array import array
import ctypes as C
import math
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,NativeFileSource,CAPTURE_LAG
from playlist import Decoder,RATE
from playlist_decode import tone

def wait(test,timeout=15):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        value=test()
        if value:return value
        time.sleep(.01)
    raise AssertionError('File worker transition timed out')

def main(library,decoder_dir):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    for name,args,result in (('pipeline_open',[],p),('pipeline_close',[p],None),('pipeline_tick',[p,C.c_int],None),('pipeline_cached',[p,C.c_uint64,p],C.c_int),('deck_set',[p,C.c_int,C.c_double],None)):
        fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
    handle=lib.pipeline_open();assert handle
    source=NativeFileSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*5)
    counts=[0]
    class CountingDecoder(Decoder):
        def read(self,*args):counts[0]+=1;return super().read(*args)
    factory=lambda:CountingDecoder(decoder_dir,sample_validator=source.samples_finite);deck=FileDeck(source,factory)
    try:
        with tempfile.TemporaryDirectory(prefix='cutglass-pipeline-') as td:
            paths=[]
            for i,rate in enumerate((44100,48000,96000,48000,44100,48000)):
                path=Path(td)/f'track-{i}.wav';tone(path,rate,rate*2,frequency=613+i*137);paths.append(path)
            # Keep live held during a complete load. The staged record must not
            # take over until the hand is released; capture still advances.
            lib.pipeline_tick(handle,200);lib.deck_set(handle,10,1)
            deck.load(paths);time.sleep(.4);assert not source.status().mode
            lib.pipeline_tick(handle,50);lib.deck_set(handle,10,0)
            wait(lambda:deck.snapshot()['phase']=='READY');s=source.status();assert s.mode and s.total==RATE*12
            boundary=deck.snapshot();assert boundary['track_start']==0 and boundary['track_end']==RATE*2 and boundary['has_next']
            # Read the cross-track source and phase-encoded groove directly
            # from native retained cells against an independent full decode.
            decoder=factory();playlist=deck.playlist
            raw=playlist.read(decoder,0,RATE*5+CAPTURE_LAG);encoded=source.encode(raw)
            for frame in (0,1000,RATE*2-1,RATE*2,RATE*2+1):
                values=(C.c_float*4)()
                wait(lambda:lib.pipeline_cached(handle,frame,values))
                for ch in range(2):
                    assert abs(values[ch]-raw[frame*2+ch])<1e-7
                    assert abs(values[ch+2]-encoded[frame*2+ch])<1e-6
            # A stationary head near a former cache edge must settle, rather
            # than alternately decoding/evicting the two sides forever.
            assert source.seek(RATE*3.8)
            boundary=deck.snapshot();assert boundary['current']==1 and boundary['track_start']==RATE*2 and boundary['track_end']==RATE*4
            wait(lambda:source.status().first+source.capacity//4<=source.status().position<=source.status().end-source.capacity//4)
            time.sleep(.15);settled=counts[0];time.sleep(.35);assert counts[0]==settled
            assert source.seek(0);wait(lambda:source.status().first==0 and source.status().end>=RATE*2)
            original=deck.snapshot()['paths'];deck.load([Path(td)/'missing.wav'])
            wait(lambda:deck.snapshot()['phase']=='ERROR');assert source.status().mode and deck.snapshot()['paths']==original
            # Operator-style selection is silent; confirmation seeks. A distant
            # track is prepared off the active cache and adopted once ready.
            deck.select(4);assert source.status().position==0;assert deck.seek_selected()
            wait(lambda:abs(source.status().position-RATE*8)<1)
            assert source.status().mode and not source.status().loading
            lib.deck_set(handle,10,1);before=source.status().position;lib.pipeline_tick(handle,200)
            assert source.status().position==before
            lib.deck_set(handle,10,0);deck.set_mode(False);assert not source.status().mode
            deck.set_mode(True);assert source.status().mode and source.status().position==before
            # Latest replacement wins and all retained metadata/PCM agree.
            deck.load(paths[:2]);deck.load(paths[3:])
            wait(lambda:deck.snapshot()['phase']=='READY' and len(deck.snapshot()['names'])==3)
            assert source.status().total==RATE*6 and source.status().position==0
            lib.pipeline_tick(handle,64);advanced=source.status().position;time.sleep(.4)
            assert source.status().position==advanced  # no duplicate queued adoption/reset
            decoder.cancel()
        print('PASS: asynchronous staged file adoption, held load/capture, raw/groove track joins, failed-load preservation, selected-track seek, source resume and latest replacement')
    finally:deck.close();lib.pipeline_close(handle)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
