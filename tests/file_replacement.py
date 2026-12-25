# SPDX-License-Identifier: MIT
"""Gated decoder requests against the real native file engine, without device I/O."""
import ctypes as C
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,NativeFileSource
from playlist import Decoder,DecodeCancelled,RATE
from file_pipeline import wait
from playlist_decode import tone

def main(library,decoder_dir):
    lib=C.CDLL(str(Path(library).resolve()));p=C.c_void_p
    lib.pipeline_open.argtypes=[];lib.pipeline_open.restype=p
    lib.pipeline_close.argtypes=[p];lib.pipeline_close.restype=None
    lib.pipeline_playing.argtypes=[p];lib.pipeline_playing.restype=C.c_int
    lib.deck_set.argtypes=[p,C.c_int,C.c_double];lib.deck_set.restype=None
    handle=lib.pipeline_open();assert handle
    source=NativeFileSource(SimpleNamespace(lib=lib,handle=handle,policy={'total_bytes':2*1024**3}),cache_frames=RATE*5)
    entered=threading.Event();released=threading.Event();gate=[None]
    class GatedDecoder(Decoder):
        def probe(self,path):
            if Path(path)==gate[0]:
                entered.set()
                while not released.wait(.01):
                    if self.cancelled.is_set():raise DecodeCancelled('Cancelled gated request')
            return super().probe(path)
    deck=FileDeck(source,lambda:GatedDecoder(decoder_dir,sample_validator=source.samples_finite))
    def blocked(path):
        entered.clear();released.clear();gate[0]=path;deck.load([path]);assert entered.wait(5)
    def stays_live():
        for _ in range(20):
            assert not source.status().mode,'Older record activated before replacement was ready'
            time.sleep(.01)
    try:
        with tempfile.TemporaryDirectory(prefix='cutglass-replacement-') as td:
            paths=[Path(td)/name for name in ('one.wav','two.wav','three.wav')]
            for i,path in enumerate(paths):tone(path,RATE,RATE,frequency=613+i*307)
            # First adoption preserves the running state already present in LIVE.
            deck.load([paths[0]]);wait(lambda:deck.snapshot()['phase']=='READY');assert source.status().mode
            assert lib.pipeline_playing(handle)
            # Allocation failure before or during a replacement must
            # preserve the current deck and leave the loader available.
            from unittest.mock import patch
            old=deck.playlist;epoch=source.status().epoch
            wait(lambda:deck.cache_decoder is not None)
            for target,name in ((deck,'decoder_factory'),(source,'encode')):
                with patch.object(target,name,side_effect=MemoryError):
                    deck.load([paths[1]])
                    wait(lambda:deck.snapshot()['phase']=='ERROR')
                    assert 'memory' in deck.snapshot()['error']
                    assert deck.loader.is_alive() and deck.playlist is old
                    assert source.status().epoch==epoch and source.status().mode and lib.pipeline_playing(handle)
            # Hold reclamation on the loader while readers inspect the new
            # playlist. Neither metadata nor operation access may wait for free.
            retiring=threading.Event();resume=threading.Event()
            discard=source.discard
            def pause_discard(stage):
                if threading.current_thread() is deck.loader:
                    retiring.set();resume.wait(5)
                discard(stage)
            blocked(paths[1])
            source.discard=pause_discard
            try:
                released.set();assert retiring.wait(5)
                for lock in (deck.lock,deck.operation):
                    assert lock.acquire(timeout=.5)
                    lock.release()
                published=deck.snapshot()
                assert published['phase']=='READY' and published['paths']==(str(paths[1]),)
                assert published['epoch']==source.status().epoch and published['mode']
            finally:
                source.discard=discard;resume.set()
            # Adoption uses the current motor state, not the state captured at
            # load request time. Include running/stopped and held deferral.
            for initial,latest,held in ((False,False,False),(True,True,False),(False,True,False),(True,False,False),(False,True,True),(True,False,True)):
                lib.deck_set(handle,0,int(initial))
                if held:lib.deck_set(handle,10,1)
                blocked(paths[0]);lib.deck_set(handle,0,int(latest));released.set()
                if held:
                    time.sleep(.15);assert deck.snapshot()['phase']=='LOADING'
                    lib.deck_set(handle,10,0)
                wait(lambda:deck.snapshot()['phase']=='READY')
                assert bool(lib.pipeline_playing(handle))==latest
            lib.deck_set(handle,0,1)
            deck.set_mode(False);old=deck.playlist;blocked(paths[1]);stays_live();assert deck.playlist is old
            released.set();wait(lambda:deck.snapshot()['phase']=='READY');assert source.status().mode
            assert deck.snapshot()['paths']==(str(paths[1]),)
            deck.set_mode(False);old=deck.playlist;blocked(Path(td)/'missing.wav');stays_live()
            released.set();wait(lambda:deck.snapshot()['phase']=='ERROR')
            assert not source.status().mode and not deck.snapshot()['desired'] and deck.playlist is old
            blocked(paths[2]);deck.set_mode(False);released.set();wait(lambda:deck.snapshot()['phase']=='READY')
            assert not source.status().mode and deck.snapshot()['paths']==(str(paths[2]),)
            # A fresh explicit FILE choice owns the mode even if preparation
            # later fails; it is not rolled back by an older request.
            blocked(Path(td)/'missing.wav');deck.set_mode(True);assert source.status().mode
            released.set();wait(lambda:deck.snapshot()['phase']=='ERROR')
            assert source.status().mode and deck.snapshot()['desired']
            deck.set_mode(False);blocked(paths[0]);deck.load([paths[1]],activate=False)
            wait(lambda:deck.snapshot()['phase']=='READY' and deck.snapshot()['paths']==(str(paths[1]),))
            assert not source.status().mode
            blocked(paths[0]);deck.load([Path(td)/'missing.wav'])
            wait(lambda:deck.snapshot()['phase']=='ERROR')
            assert not source.status().mode and not deck.snapshot()['desired']
            # A prior deferred LIVE choice is also retained through failure.
            deck.set_mode(True);lib.deck_set(handle,10,1);deck.set_mode(False)
            assert source.status().mode
            blocked(Path(td)/'missing.wav');released.set();wait(lambda:deck.snapshot()['phase']=='ERROR')
            assert not deck.snapshot()['desired'] and source.status().mode
            lib.deck_set(handle,10,0);wait(lambda:not source.status().mode)
            # Browser LOAD appends, retaining the adopted playhead and every
            # pending addition. CLEAR invalidates a blocked decoder and leaves
            # an empty FILE head without touching capture or transport.
            gate[0]=None;released.set();deck.load([paths[0]])
            wait(lambda:deck.snapshot()['phase']=='READY');lib.deck_set(handle,0,0)
            before=deck.snapshot()['logical_position'];deck.append([paths[1]])
            wait(lambda:deck.snapshot()['phase'] in ('READY','ERROR'))
            assert deck.snapshot()['phase']=='READY',deck.snapshot()
            assert deck.snapshot()['paths']==tuple(map(str,paths[:2]))
            assert abs(deck.snapshot()['logical_position']-before)<1e-6
            gate[0]=paths[2];entered.clear();released.clear();deck.append([paths[2]]);assert entered.wait(5)
            deck.append([paths[0]]);released.set();wait(lambda:deck.snapshot()['phase']=='READY')
            assert deck.snapshot()['paths']==tuple(map(str,(*paths,paths[0])))
            entered.clear();released.clear();deck.append([paths[2]]);assert entered.wait(5)
            deck.clear();released.set();time.sleep(.1)
            assert deck.snapshot()['phase']=='EMPTY' and not deck.snapshot()['paths'] and not deck.snapshot()['loading']
            assert source.status().mode and source.status().total==0 and not lib.pipeline_playing(handle)
            gate[0]=None;deck.append([paths[1]]);wait(lambda:deck.snapshot()['phase']=='READY')
            assert deck.snapshot()['paths']==(str(paths[1]),)
        print('PASS: LIVE replacement isolation, failure rollback, latest explicit mode intent and superseded gated requests')
    finally:released.set();deck.close();lib.pipeline_close(handle)

if __name__=='__main__':main(sys.argv[1],sys.argv[2])
