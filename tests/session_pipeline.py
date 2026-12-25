# SPDX-License-Identifier: MIT
"""Actual two-deck bindings/cache/decoder calls; no PCM devices are opened."""
import ctypes as C
from contextlib import nullcontext
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from session import DualAudio
from audio import Status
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
        states=audio.frame_states()
        for deck,state in zip(audio.decks,states):
            reference=deck.status();panel=deck.panel_status()
            wave=deck.wave_info();previous=deck.scopes(2,1,include_live=False)[2]
            for key,_ in wave._fields_:assert getattr(wave,key)==getattr(previous,key),key
            for key,_ in state._fields_:assert getattr(state,key)==getattr(reference,key),key
            assert state.hf_reduction_db==reference.hf_reduction_db
            assert (panel.playing,panel.cue_valid)==(reference.playing,reference.cue_valid)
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
            assert audio.decks[0].status().playing and not audio.decks[1].status().playing
            audio.decks[1].set(0,1)
            files[0].load([paths[0]]);wait(lambda:files[0].snapshot()['phase']=='READY')
            assert audio.decks[0].status().playing and audio.decks[1].status().playing
            for i in range(2):
                values=(C.c_float*2)();assert lib.session_fixture_cached(audio.decks[i].handle,1000,values)
                truth=Decoder(decoder).read(files[i].playlist.tracks[0],1000,1)
                for ch in range(2):assert abs(values[ch]-truth[ch])<1e-7
            # Force an audio advance between the FILE and mixer polls.
            # Even a busy-lock retry must preserve the pose of each file head.
            lib.session_fixture_tick(audio.handle,16)
            for busy in (False,True):
                paired=Status(),Status()
                with patch.object(source[0],'_try_frame',return_value=0) if busy else nullcontext():
                    heads=[file.snapshot(state) for file,state in zip(files,paired)]
                reference=audio.frame_states()
                lib.session_fixture_tick(audio.handle,3)
                with patch.object(audio,'_try_frame',return_value=0) if busy else nullcontext():
                    states=audio.frame_states(paired)
                for i,state in enumerate(states):
                    assert state.position==heads[i]['position']==reference[i].position
                    assert state.rotation==reference[i].rotation
                    assert state.position!=source[i].status().position
                    _,wave=audio.decks[i].stable_scopes(1024,480,heads[i])
                    assert wave.vinyl_head==state.position
                    _,wave=audio.decks[i].stable_scopes(1024,480)
                    assert wave.vinyl_head==source[i].status().position
            audio.restore_routes(('other','other'),(True,True))
            assert list(audio.routes().capture)==[2,2]
            files[0].set_mode(False)
            try:files[1].set_mode(False)
            except ValueError:pass
            else:raise AssertionError('Reciprocal LIVE feedback accepted')
            assert not source[0].status().mode and source[1].status().mode and files[1].snapshot()['desired']
            assert b'FEEDBACK LOOP' in audio.decks[1].status().error
            files[0].set_mode(True)
            audio.decks[0].set(10,1);files[0].set_mode(False)
            files[1].set_mode(False);assert not source[1].status().mode
            audio.decks[0].set(10,0)
            wait(lambda:files[0].snapshot()['error'].startswith('FEEDBACK LOOP') and files[0].snapshot()['desired'])
            assert source[0].status().mode
            files[1].set_mode(True)
            files[0].load([paths[0]]);wait(lambda:files[0].snapshot()['phase']=='READY')
            assert source[0].status().mode and source[1].status().mode
            # A route swap is restored atomically and never passes through a
            # reciprocal intermediate state. FILE bookmarks remain intact.
            audio.restore_routes(('analog','other'),(True,True))
            assert list(audio.routes().capture)==[0,2]
            for i in range(2):files[i].set_mode(False)
            assert not any(s.status().mode for s in source)
            assert list(audio.routes().capture)==[0,2]
        print('PASS: borrowed audio, split caches, independent adoption, real decoded cells, reciprocal FILE capture, guarded/deferred LIVE rejection and atomic route swap')
    finally:
        for deck in files:deck.close()
        audio.close()
    assert audio.handle is None and all(deck.handle is None for deck in audio.decks)
def application(library,decoder):
    import json
    import os
    import ctypes.util
    from session_app import PerformanceSession
    from display import Display
    from cutglass import draw,active_source
    from geometry import Geometry,TOP_CENTERS
    policy=dual_deck_policy(2*1024**3)
    policy.update(history_frames_per_deck=65536,history_seconds_per_deck=65536/RATE,total_history_bytes=65536*32,
                  file_frames_per_deck=RATE*5,total_file_bytes=RATE*5*32,file_bytes_per_deck=RATE*5*16)
    with tempfile.TemporaryDirectory(prefix='cutglass-session-app-') as td:
        root=Path(td);path=root/'music.wav';tone(path,RATE,RATE*2,frequency=835)
        sentinel=root/'capture.wav';sentinel.write_bytes(b'preserved user capture')
        prefs=dict(browser_bookmarks=['/media/Cutglass Bookmark Test','/etc','relative','/media/Cutglass Bookmark Test'],source='usb',mix_schema=1,values=dict(pitch=.02,input_gain=1.5,mix=1),
                   geometry=dict(width_mm=153.6,height_mm=90,overview_scale=False),playlist_paths=[str(path)],vinyl_source='FILE')
        def make(value):
            with patch('session.dual_deck_policy',return_value=policy):audio=DualAudio(library=Path(library).resolve())
            def test_deck(source,*,media_root):
                assert media_root==Path('/media').resolve()
                return FileDeck(source,lambda:Decoder(decoder),media_root=root.resolve())
            with patch('session_app.FileDeck',test_deck):result=PerformanceSession(value,root,audio=audio)
            result.start_persistence();return result
        session=make(prefs);d=None
        try:
            assert session.bookmarks.value()==['/media/Cutglass Bookmark Test']
            assert all(b.bookmarks is session.bookmarks for b in session.browsers)
            wait(lambda:session.files[0].snapshot()['phase']=='READY')
            # Simulate the cached startup state before artwork preparation.
            c=session.controllers[0];c.file_info=dict(c.file_info,mode=False,phase='LOADING')
            assert active_source(c)=='USB'
            states=session.frame_states()
            assert active_source(c)=='FILE' and c.file_info['phase']=='READY'
            assert c.file_info['indices'] is session.files[0].playlist.indices
            assert c.file_info['position']==states[0].position
            assert not session.audio.status().started
            assert all(d.deck_states is states and d.monitor_decks is session.controllers for d in session.controllers)
            profile={}
            session.frame_states(profile=profile)
            assert profile['poll_files_ms']>=0 and profile['poll_states_ms']>=0
            assert session.controllers[0].values['pitch']==.02 and session.controllers[0].values['input_gain']==1.5
            assert session.controllers[0].audio.status().playing and not session.controllers[1].audio.status().playing and session.audio.mix==0
            assert [c.source for c in session.controllers]==['usb','analog']
            assert all(c.geometry.width_mm==153.6 and c.geometry.overview_scale for c in session.controllers)
            def button(name,down):session.router.message(dict(type='panel',event=['button',name,down],timestamp=10))
            def source_turn(delta,stamp):
                # Exercise the Settings input-card handler and real route workers.
                session.router.current.edit_setting('OP','source',delta,stamp)
            button('FIL',True);button('FIL',False);assert session.router.selected==1
            # This fixture has no render loop to advance the view transition.
            session.router.advance_view_slide(time.monotonic()+1)
            c=session.router.current
            assert c.encoder_bank=='DJ EQ' and session.router.led_state()['PEQ']
            for number in (1,2):session.router.message(dict(type='panel',event=['turn','RIGHT'+str(number),1],timestamp=9))
            assert all(abs(deck.values['eq_high']-.04)<1e-12 for deck in session.controllers)
            assert session.router.selected==1
            button('PEQ',True);button('PEQ',False)
            assert c.encoder_bank=='UTILITY' and not session.router.led_state()['PEQ']
            source_turn(1,10)
            assert c.source=='analog' and c.source_pending=='usb'
            session.poll_sources(c.encoder_popup[2]-.01);assert c.source=='analog'
            session.poll_sources(c.encoder_popup[2]+.01);assert c.source=='usb' and c.encoder_popup is None
            session.action(0,'input_prev');session.poll_sources(float('inf'));assert session.controllers[0].source=='other'
            assert not session.files[0].snapshot()['desired']
            session.action(0,'file_on');assert session.files[0].snapshot()['desired']
            source_turn(1,11)
            assert c.source=='usb' and c.source_pending=='other' and not c.source_preview_error
            session.cancel_source_preview(1)
            source_turn(2,11.1)
            assert c.source_pending=='file' and not c.source_preview_error
            session.cancel_source_preview(1)
            session.controllers[0].end_warning=False;session.controllers[0].set('warning_lead',30)
            session.files[0].load([root/'missing.wav']);wait(lambda:session.files[0].snapshot()['phase']=='ERROR');session.poll_files()
            assert session.controllers[0].encoder_popup[1]=='file_error'
            from settings_ui import value as setting_value
            assert setting_value(session.controllers[0],'file_error')==session.files[0].snapshot()['error'].upper()[:54] and setting_value(session.controllers[0],'file_error')
            session.files[0].load([path]);wait(lambda:session.files[0].snapshot()['phase']=='READY');session.poll_files()
            assert session.controllers[0].encoder_popup is None
            session.poll_files();session.router.sync_shared(0);session.save_preferences();saved=json.loads((root/'geometry.json').read_text())
            assert saved['browser_bookmarks']==['/media/Cutglass Bookmark Test']
            assert saved['session_schema']==4 and saved['selected_deck']==1 and saved['session_mix']==0
            assert saved['decks'][0]['source_to_live'] is False and saved['global_settings']['visuals_linked'] is False
            assert saved['global_settings']['end_warning'] is False and saved['global_settings']['values']['warning_lead']==30
            assert saved['decks'][0]['playlist_paths']==[str(path)] and sentinel.read_bytes()==b'preserved user capture'
            os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=ctypes.util.find_library('SDL2-2.0'))
            d=Display();d.audio=session.audio.decks[1]
            from menu_cache import MenuCache
            d.menu_cache=MenuCache(d,session.event_lock)
            from session_app import configure_diagnostics,deck_state
            configure_diagnostics(session,d,False)
            texts=[];original=d.text
            def text(x,y,value,*args):texts.append((x,y,value));return original(x,y,value,*args)
            d.text=text
            for controller in session.controllers:controller.monitor_decks=session.controllers
            for layout in ('HORIZONTAL','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R','OFF'):
                c.monitor_layout=layout;texts.clear();draw(d,c,c.audio.status(),0);d.present()
                assert (8,9,'2') in texts
                for i,label in enumerate(('PITCH','BEND','STARTUP','BRAKE','VINYL TRIM')):
                    assert any(word==label and abs(x-TOP_CENTERS[i])<100 for x,y,word in texts)
                if layout!='OFF':assert any('DECK1' in word.replace(' ','') for x,y,word in texts) and any('DECK2' in word.replace(' ','') for x,y,word in texts)
            # Settings input preview includes FILE; utility Shift+RIGHT1 is unassigned.
            # Populate deck 2 without changing its retained USB capture route.
            session.files[1].load([path],activate=False)
            wait(lambda:session.files[1].snapshot()['phase']=='READY');session.poll_files()
            session.controllers[0].audio.switch('analog');session.controllers[0].source='analog'
            source_turn(1,12)
            session.poll_sources(float('inf'))
            assert c.source=='other'
            source_turn(1,13)
            session.poll_sources(float('inf'))
            wait(lambda:session.files[1].snapshot()['mode']);session.poll_files()
            assert c.file_info['mode'] and c.source=='other'
            c.audio.set(10,1)
            source_turn(1,14)
            session.poll_sources(float('inf'))
            assert session.files[1].snapshot()['mode'] and not session.files[1].snapshot()['desired']
            c.audio.set(10,0)
            wait(lambda:not session.files[1].snapshot()['mode']);session.poll_files()
            assert c.source=='analog'
            source_turn(1,15)
            session.poll_sources(float('inf'))
            assert c.source=='usb'
            source_turn(2,16)
            session.poll_sources(float('inf'))
            wait(lambda:session.files[1].snapshot()['mode'])
            source_turn(2,17)
            session.poll_sources(float('inf'))
            wait(lambda:not session.files[1].snapshot()['mode']);session.poll_files()
            assert c.source=='usb'
            c.geometry.overview_zoom=.08;c.geometry.pan_x=c.geometry.pan_y=0;c.monitor_layout='HORIZONTAL'
            texts.clear();draw(d,c,c.audio.status(),0);d.present()
            assert any(word=='DECK 1' for x,y,word in texts) and any(word=='DECK 2' for x,y,word in texts)
            assert any(word=='D2 / USB' for x,y,word in texts)
            c.change_view(2);texts.clear();draw(d,c,c.audio.status(),0)
            assert any(word=='SOURCE TO LIVE' for x,y,word in texts)
            c.settings_category(5);texts.clear();draw(d,c,c.audio.status(),0)
            assert any(word=='CAMERA LINK' for x,y,word in texts) and any(word=='UNLINKED' for x,y,word in texts)
            assert any(word=='DECK 2' for x,y,word in texts)
            assert not any(word in ('LIVE LEVEL','LIVE/VINYL MIX') for x,y,word in texts)
            # Shift+Play returns FILE to its start without replacing a saved cue.
            session.files[1].set_mode(True);wait(lambda:session.files[1].snapshot()['mode']);session.poll_files()
            assert session.files[1].source.seek(RATE//2)
            c.activate('CUE');assert c.audio.status().cue_valid
            button('SHIFT',True);button('PLAY',True);button('SHIFT',False);button('PLAY',False)
            wait(lambda:abs(c.audio.status().position)<1)
            assert session.files[1].snapshot()['mode'] and c.audio.status().cue_valid
            c.activate('RECALL');assert abs(c.audio.status().position-RATE//2)<1

            # Cue placement uses native cue/head coordinates and remains aligned
            # after a seek/recall, without releasing the held contact.
            from cue_marker import state as cue_marker_state
            from deck_scene import geometries
            c.change_view(0);g=geometries(session.controllers,1)[1]
            x,y=g.overview_project(65,0)
            c.touch(['down',778,x,y],20,geometry=g,record_only=True)
            c.activate('CUE');marker=cue_marker_state(c)
            assert marker is not None and abs(marker[0])<1e-8 and abs(marker[1]-65)<1e-8
            assert 778 in c.contacts and c.audio.status().held
            draw(d,c,c.audio.status(),0)
            c.touch(['cancel',778,x,y],20.1,geometry=g,record_only=True)
            assert session.files[1].source.seek(RATE//4)
            c.activate('RECALL');marker=cue_marker_state(c)
            assert marker is not None and abs(marker[0])<1e-8
            c.activate('CLEAR CUE');assert cue_marker_state(c) is None

            # Compare Settings with actual prepared art and native marker geometry.
            from menu_cache import settings_key,settings_snapshot
            from settings_ui import draw_settings
            from geometry import SETTINGS_KEYS
            from palette import deck_palette
            def settings_pixels(cached):
                menu=settings_snapshot(c);palette=deck_palette(c.theme,c.deck_index)
                d.clear()
                if cached:d.menu_cache.draw(settings_key(menu,palette),lambda:draw_settings(d,menu,palette))
                else:draw_settings(d,menu,palette)
                d.flush();pixels=(C.c_uint32*(1024*600))()
                assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096)==0
                return tuple(value&0xffffff for value in pixels)
            for page in range(len(SETTINGS_KEYS)):
                c.settings_category(page);direct=settings_pixels(False)
                assert settings_pixels(True)==direct,('native Settings cache',page)
                assert settings_pixels(True)==direct,('native Settings cache reuse',page)
            assert d.profile is None and d.menu_cache.hits==d.menu_cache.misses==0
            assert deck_state(c,c.audio.status())['last_release'] is None
            configure_diagnostics(session,d,True)
            c.last_release=dict(speed=-.5,timestamp=10.,motion_age=.002,cadence=.008)
            release=deck_state(c,c.audio.status())['last_release']
            assert release==c.last_release and release is not c.last_release
            configure_diagnostics(session,d,False)
            assert c.last_release is None and deck_state(c,c.audio.status())['last_release'] is None
            assert release['speed']==-.5
            configure_diagnostics(session,d,True)
            previous_theme=c.theme
            try:
                c.settings_category(3)
                for theme in ('TECHNO','ORBITAL','SILVER'):
                    c.set_theme(theme)
                    direct=settings_pixels(False)
                    assert settings_pixels(True)==direct,theme
                    hits=d.menu_cache.hits
                    assert settings_pixels(True)==direct and d.menu_cache.hits==hits+1,theme
            finally:c.set_theme(previous_theme)
            print('PASS: native Settings cache RGB matches direct drawing with prepared artwork')
        finally:
            if d:d.close()
            session.close()
        session=make(saved)
        try:
            assert session.router.selected==1 and [c.source for c in session.controllers]==['other','usb']
            assert session.controllers[0].values['pitch']==.02
            assert not session.controllers[0].end_warning and session.controllers[0].values['warning_lead']==30
            wait(lambda:session.files[0].snapshot()['phase']=='READY');session.poll_files()
            assert session.controllers[0].file_info['mode']
            other=root/'second.wav';tone(other,RATE,RATE*2,frequency=1207)
            file=session.files[0];file.load([path,other]);wait(lambda:file.snapshot()['phase']=='READY')
            controller=session.controllers[0];controller.repeat='SINGLE';controller.order='RANDOM';controller.shuffle_seed=991
            session.action(0,'playlist_policy');wait(lambda:file.snapshot()['phase']=='READY' and file.playlist.repeat=='SINGLE')
            target=file.playlist.indices.index(1);file.select(target-file.snapshot()['selected']);assert file.seek_selected()
            wait(lambda:file.snapshot()['phase']=='READY' and file.snapshot()['repeat_identity']==1)
            wait(lambda:file.playlist.indices[file.snapshot()['current']]==1)
            controller.audio.set(10,1);controller.repeat='ALL';session.action(0,'playlist_policy');time.sleep(.15)
            session.poll_files();session.save_preferences();pending=json.loads((root/'geometry.json').read_text())
            assert pending['global_settings']['repeat']=='ALL' and pending['decks'][0]['repeat_identity']==1
            controller.audio.set(10,0);wait(lambda:file.snapshot()['phase']=='READY' and file.playlist.repeat=='ALL')
            controller.repeat='SINGLE';session.action(0,'playlist_policy');wait(lambda:file.snapshot()['phase']=='READY' and file.playlist.repeat=='SINGLE')
            selected=1-target;file.select(selected-file.snapshot()['selected'])
            session.poll_files();session.save_preferences();policy_saved=json.loads((root/'geometry.json').read_text())
            assert policy_saved['decks'][0]['playlist_paths']==[str(path),str(other)]
        finally:session.close()
        session=make(policy_saved)
        try:
            assert session.bookmarks.value()==['/media/Cutglass Bookmark Test']
            wait(lambda:session.files[0].snapshot()['phase']=='READY');session.poll_files();file=session.files[0];info=file.snapshot()
            assert (info['repeat'],info['order'],info['seed'])==('SINGLE','RANDOM',991)
            assert file.playlist.indices[info['current']]==1 and info['selected']==selected
            assert info['paths']==(str(path),str(other))
        finally:session.close()
        # Reopening reciprocal capture routes must wait for an actual FILE
        # head, then restore both routes without discarding the saved intent.
        from copy import deepcopy
        reciprocal=deepcopy(policy_saved)
        reciprocal['decks'][0].update(source='other',vinyl_source='FILE')
        reciprocal['decks'][1].update(source='other',vinyl_source='LIVE')
        session=make(reciprocal)
        try:
            early=session.preference_value()
            assert [d['source'] for d in early['decks']]==['other','other']
            wait(lambda:session.files[0].snapshot()['phase']=='READY')
            session.poll_files();assert session.deferred_routes is None
            assert [c.source for c in session.controllers]==['other','other']
            assert list(session.audio.routes().capture)==[2,2]
            assert list(session.audio.routes().file)==[1,0]
            session.action(0,'live')
            assert session.files[0].snapshot()['mode'] and session.files[0].snapshot()['desired']
            assert 'FEEDBACK LOOP' in session.controllers[0].notice
            session.router.choose_view(0);c=session.controllers[0]
            c.shift=True;c.turn('OP',-1,20);session.poll_sources(float('inf'))
            assert c.source_pending=='analog' and session.files[0].snapshot()['mode']
            c.button('OP_PUSH',True);c.shift=False;c.button('OP_PUSH',False);session.poll_files()
            assert c.source=='analog' and not session.files[0].snapshot()['mode']
            c.shift=True;c.turn('OP',-3,21);c.button('OP_PUSH',True);c.shift=False;c.button('OP_PUSH',False)
            wait(lambda:session.files[0].snapshot()['mode']);session.poll_files()
            selected=session.files[0].snapshot()['selected'];before_position=c.audio.status().position
            c.shift=False;c.turn('OP',1 if selected else -1,22)
            assert session.files[0].snapshot()['selected']!=selected and c.audio.status().position==before_position
            assert c.op_track_pending is not None
            c.button('OP_PUSH',True);c.button('OP_PUSH',False)
            assert c.op_track_pending is None
            wait(lambda:session.files[0].snapshot()['phase']=='READY');session.poll_files()
            assert session.files[0].snapshot()['mode'] and c.source=='analog'
            session.activate_source(1,'analog');assert session.controllers[1].source=='analog'
            assert session.action(0,'live') is True
            assert not session.files[0].snapshot()['mode']
            # Camera Link must persist independent appearance/visibility choices.
            for i,controller in enumerate(session.controllers):
                controller.theme=('EMBER','PAPER')[i];controller.encoder_bank='UTILITY'
                controller.monitor_layout=('VERTICAL LEFT','OFF')[i]
                controller.encoder_overlay=controller.transport_bar=controller.fader_bar=bool(i)
                controller.values['scope_opacity']=(.2,.9)[i]
            session.controllers[0].visuals_linked=True;session.controllers[0].link_scope_gain=True;session.router.sync_shared(0)
            view_link_saved=session.preference_value()
            assert view_link_saved['global_settings']['link_scope_gain'] and not view_link_saved['global_settings']['link_scope_window']
            assert all('link_scope_gain' not in d and 'link_scope_layout' not in d for d in view_link_saved['decks'])
            # Reset uses the real shared route transaction and asynchronous file
            # policy workers, and must preserve every existing capture byte.
            before_paths=[list(file.snapshot()['paths']) for file in session.files]
            session.reset_settings()
            wait(lambda:all(not file.snapshot()['mode'] for file in session.files))
            session.poll_files();session.save_preferences()
            reset=json.loads((root/'geometry.json').read_text())
            assert reset['selected_deck']==0 and reset['scene_view']==0 and reset['session_mix']==0
            assert [deck['source'] for deck in reset['decks']]==['analog','usb']
            assert all(deck['vinyl_source']=='LIVE' for deck in reset['decks'])
            assert reset['global_settings']['repeat']=='OFF' and reset['global_settings']['order']=='FORWARD'
            # The physical shortcut applies all nine order/repeat combinations through
            # the real policy workers, preserving both deck transports.
            from file_timeline import TRACK_MODES,track_mode,track_policy
            before_playing=[bool(c.audio.status().playing) for c in session.controllers]
            for mode in (*TRACK_MODES[1:],TRACK_MODES[0]):
                session.router.message(dict(type='panel',event=['button','SHIFT',True]))
                session.router.message(dict(type='panel',event=['button','MAC',True]))
                session.router.message(dict(type='panel',event=['button','SHIFT',False]))
                session.router.message(dict(type='panel',event=['button','MAC',False]))
                wait(lambda:all(f.snapshot()['phase'] in ('READY','EMPTY') for f in session.files))
                session.poll_files()
                assert all(track_mode(c.repeat,c.order)==mode for c in session.controllers)
                assert all((f.snapshot()['repeat'],f.snapshot()['order'])==track_policy(mode) for f in session.files if f.playlist)
                assert [bool(c.audio.status().playing) for c in session.controllers]==before_playing
                assert session.router.current.view==0
                session.save_preferences();mode_saved=json.loads((root/'geometry.json').read_text())
                assert (mode_saved['global_settings']['repeat'],mode_saved['global_settings']['order'])==track_policy(mode)

            assert [list(file.snapshot()['paths']) for file in session.files]==before_paths
            assert sentinel.read_bytes()==b'preserved user capture'
        finally:session.close()
        session=make(view_link_saved)
        try:
            assert all(c.visuals_linked and c.encoder_bank=='UTILITY' for c in session.controllers)
            assert [c.theme for c in session.controllers]==['EMBER','EMBER']
            assert [c.monitor_layout for c in session.controllers]==['VERTICAL LEFT','VERTICAL LEFT']
            for key in ('encoder_overlay','transport_bar','fader_bar'):
                assert [getattr(c,key) for c in session.controllers]==[False,False]
            assert [c.values['scope_opacity'] for c in session.controllers]==[.2,.2]
            assert all(c.link_scope_gain and not c.link_scope_layout and not c.link_scope_window for c in session.controllers)
        finally:session.close()
    print('PASS: two-deck application migration, calibrated per-deck state, source encoder, feedback notice, persistent selection/playlists and software drawing in every monitor layout')

if __name__=='__main__':
    main(sys.argv[1],sys.argv[2]);application(sys.argv[1],sys.argv[2])
