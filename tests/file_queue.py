# SPDX-License-Identifier: MIT
"""Synthetic decoded FILE queue checks against the native sample renderer."""
import ctypes as C
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,NativeFileSource
from playlist import Decoder,RATE
from playlist_decode import tone
from file_pipeline import wait

def main(library,decoder_dir):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    for name,args,result in (('pipeline_open',[],p),('pipeline_close',[p],None),('pipeline_tick',[p,C.c_int],None),('deck_set',[p,C.c_int,C.c_double],None)):
        fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
    handle=lib.pipeline_open();assert handle
    source=NativeFileSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*5)
    deck=FileDeck(source,lambda:Decoder(decoder_dir,sample_validator=source.samples_finite))
    try:
        with tempfile.TemporaryDirectory(prefix='cutglass-queue-') as td:
            paths=[]
            for i in range(3):
                path=Path(td)/f'track-{i}.wav';tone(path,RATE,RATE,frequency=613+i*137);paths.append(path)
            deck.load(paths);wait(lambda:deck.snapshot()['phase']=='READY');deck.select(2)
            stale=(deck.sequence,1);assert not deck.confirm_selected('QUEUE NEXT',stale)
            assert deck.confirm_selected('QUEUE NEXT',(deck.sequence,2))
            wait(lambda:deck.snapshot()['queued_ready']);assert source.status().position==0
            # Replace a prepared queue: last confirmation wins, with no seek.
            deck.select(-1);assert deck.confirm_selected('QUEUE NEXT')
            wait(lambda:deck.snapshot()['queued_ready']);assert deck.snapshot()['queued_track']==1
            deck.select(1)  # Keep a later browsing cursor independent of the queue.
            lib.deck_set(handle,0,1)
            for _ in range(2000):
                lib.pipeline_tick(handle,1)
                if deck.snapshot()['queued_track'] is None:break
            wait(lambda:deck.snapshot()['queued_track'] is None)
            state=deck.snapshot();assert state['current']==1 and RATE<=state['position']<RATE*1.3,state
            assert state['paths']==tuple(map(str,paths)) and state['selected']==2
            # A stopped deck retains a prepared queue; cueing now cancels it.
            lib.deck_set(handle,0,0);deck.select(1);assert deck.confirm_selected('QUEUE NEXT')
            wait(lambda:deck.snapshot()['queued_ready']);assert deck.confirm_selected('LOAD NOW')
            wait(lambda:source.status().position>=RATE*2);assert deck.snapshot()['queued_track'] is None
            deck.configure('SINGLE');wait(lambda:deck.snapshot()['phase']=='READY')
            deck.select(-2);assert deck.confirm_selected('QUEUE NEXT');wait(lambda:deck.snapshot()['queued_ready'])
            # Native handoff can replace a SINGLE timeline without loading in render.
            old=source.status();assert source.seek(deck.snapshot()['track_end']-50) # explicit seek cancels
            wait(lambda:deck.snapshot()['queued_track'] is None)
            assert deck.confirm_selected('QUEUE NEXT');wait(lambda:deck.snapshot()['queued_ready'])
            lib.deck_set(handle,0,1)
            for _ in range(2000):
                lib.pipeline_tick(handle,1)
                if deck.snapshot()['queued_track'] is None:break
            wait(lambda:deck.snapshot()['queued_track'] is None)
            state=deck.snapshot();assert state['current']==0 and state['repeat_identity']==0,state
            assert source.status().epoch>old.epoch
        print('FILE queue worker: decoded preparation, replacement, stopped transport, LOAD cancellation and SINGLE handoff passed')
    finally:deck.close();lib.pipeline_close(handle)

if __name__=='__main__':main(*sys.argv[1:])
