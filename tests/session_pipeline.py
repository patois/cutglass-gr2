# SPDX-License-Identifier: MIT
"""Actual two-deck bindings/cache/decoder calls; no PCM devices are opened."""
import ctypes as C
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from session import DualAudio
from memory import dual_deck_policy
from file_deck import FileDeck,NativeFileSource
from playlist import Decoder,RATE
from playlist_decode import tone
from file_pipeline import wait

def main(library,decoder):
    policy=dual_deck_policy(2*1024**3)
    policy.update(history_frames_per_deck=65536,history_seconds_per_deck=65536/RATE,total_history_bytes=65536*32,
                  file_frames_per_deck=RATE*5,total_file_bytes=RATE*5*32,file_bytes_per_deck=RATE*5*16)
    with patch('session.dual_deck_policy',return_value=policy):audio=DualAudio(library=Path(library).resolve())
    lib=audio.lib;lib.session_fixture_tick.argtypes=[C.c_void_p,C.c_int];lib.session_fixture_tick.restype=None
    lib.session_fixture_cached.argtypes=[C.c_void_p,C.c_uint64,C.c_void_p];lib.session_fixture_cached.restype=C.c_int
    source=[NativeFileSource(deck) for deck in audio.decks]
    files=[FileDeck(s,lambda:Decoder(decoder)) for s in source]
    try:
        assert all(s.capacity==RATE*5 for s in source)
        assert audio.decks[0].handle!=audio.decks[1].handle
        assert not audio.status().started and not any(s.active for s in audio.status().stream)
        lib.session_fixture_tick(audio.handle,200)
        assert audio.decks[0].status().captured==audio.decks[1].status().captured==25600
        audio.decks[0].set(19,.5);lib.session_fixture_tick(audio.handle,2)
        assert audio.decks[0].status().mix==audio.decks[1].status().mix==.5
        assert audio.status().deck1_gain==audio.status().deck2_gain==1
        audio.decks[0].switch('other');assert list(audio.routes().capture)==[2,1]
        try:audio.decks[1].switch('other')
        except ValueError:pass
        else:raise AssertionError('Reciprocal route accepted')
        assert audio.decks[1].source=='usb' and list(audio.routes().capture)==[2,1]
        with tempfile.TemporaryDirectory(prefix='cutglass-session-files-') as td:
            paths=[Path(td)/f'deck-{i}.wav' for i in range(2)]
            for i,path in enumerate(paths):tone(path,RATE,RATE*2,frequency=400+i*900)
            audio.decks[0].set(10,1)
            for deck,path in zip(files,paths):deck.load([path])
            wait(lambda:files[1].snapshot()['phase']=='READY')
            assert source[1].status().mode and not source[0].status().mode
            held=audio.decks[0].status().position;lib.session_fixture_tick(audio.handle,8)
            assert audio.decks[0].status().position==held
            audio.decks[0].set(10,0);wait(lambda:files[0].snapshot()['phase']=='READY')
            assert source[0].status().mode and source[1].status().mode
            for i in range(2):
                values=(C.c_float*2)();assert lib.session_fixture_cached(audio.decks[i].handle,1000,values)
                truth=Decoder(decoder).read(files[i].playlist.tracks[0],1000,1)
                for ch in range(2):assert abs(values[ch]-truth[ch])<1e-7
            before=list(audio.routes().capture)
            try:audio.restore_routes(('other','other'),(True,True))
            except ValueError:pass
            else:raise AssertionError('Latent FILE feedback accepted')
            assert list(audio.routes().capture)==before and all(s.status().mode for s in source)
            # A route swap is restored atomically and never passes through a
            # reciprocal intermediate state. FILE bookmarks remain intact.
            audio.restore_routes(('analog','other'),(True,True))
            assert list(audio.routes().capture)==[0,2]
            for i in range(2):files[i].set_mode(False)
            assert not any(s.status().mode for s in source)
            assert list(audio.routes().capture)==[0,2]
        print('PASS: borrowed two-deck audio bindings, split cache capacity, shared fader, independent held file adoption, real decoded source cells, latent feedback rejection and atomic route swap')
    finally:
        for deck in files:deck.close()
        audio.close()
    assert audio.handle is None and all(deck.handle is None for deck in audio.decks)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
