# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from state_writer import JsonStateWriter,atomic_json
import test_settings_scope


class Tests(unittest.TestCase):
    def test_diagnostics_require_fresh_regular_request_at_startup(self):
        import os,time
        from state_writer import REPORT_REQUEST,REPORT_SECONDS,reporting_requested
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);request=root/REPORT_REQUEST
            request.parent.mkdir(parents=True)
            idle=JsonStateWriter(root)
            try:
                request.symlink_to(root)
                self.assertFalse(reporting_requested(root))
                request.unlink();request.touch()
                for offset in (-REPORT_SECONDS-1,60):
                    stamp=time.time()+offset
                    os.utime(request,(stamp,stamp))
                    self.assertFalse(reporting_requested(root))
                request.touch()
                active=JsonStateWriter(root)
                try:
                    self.assertTrue(active.reporting)
                    request.unlink()
                    deadline=time.monotonic()+3
                    while active.reporting and time.monotonic()<deadline:time.sleep(.02)
                    self.assertFalse(active.reporting)
                    request.touch()
                    for writer in (idle,active):
                        writer.submit('preferences',{'theme':'SUGAR'})
                        writer.flush(timeout=2)
                        self.assertFalse(writer.reporting)
                    self.assertFalse((root/'status.json').exists())
                finally:active.close()
            finally:idle.close()

    def test_disarm_discards_trace_without_changing_contact_or_autosave(self):
        from types import SimpleNamespace as NS
        from unittest.mock import Mock
        from session_app import configure_diagnostics,service_session
        ctrl=NS(preferences_dirty=True)
        session=NS(router=NS(contacts={5:1}),event_lock=threading.Lock(),audio=Mock(),
                   files=[NS(source=NS())],controllers=[ctrl],poll_persistence=Mock(),save_preferences=Mock())
        display=NS()
        configure_diagnostics(session,display,True)
        ctrl.last_release=dict(speed=.5)
        session.router.input_trace.append(dict(type='panel'))
        configure_diagnostics(session,display,False)
        self.assertIsNone(session.router.input_trace)
        self.assertIsNone(display.profile)
        self.assertIsNone(ctrl.last_release)
        self.assertFalse(session.files[0].diagnostics_enabled or ctrl.diagnostics_enabled)
        session.audio.set_diagnostics.assert_called_with(False)
        self.assertEqual(session.router.contacts,{5:1})
        stream=NS(_fields_=(),active=True,buffer=288,xruns=2)
        session.audio.status.return_value=NS(stream=[stream]*3)
        service_session(session,Mock(),10)
        session.save_preferences.assert_called_once_with(background=True)
        self.assertEqual(ctrl.main_stats,(True,288,2))

    def test_diagnostics_preserve_exact_json_and_yield_between_events(self):
        from unittest.mock import patch
        from itertools import count
        from state_writer import _diagnostic_blocks
        events=[dict(sequence=i,stages={'draw_ms':i/7},context=dict(theme='a"b',flags=[None,True,False])) for i in range(32)]
        status=dict(decks=({'name':'白\n'},dict(values=[.15,-3])),rendering={'mean':.2})
        self.assertEqual(len(list(_diagnostic_blocks(dict(archived_peaks=events[:3])))),7)
        for payload in (dict(archived_peaks=events[:3]),{},{'events':[]},{'decks':None},status,dict(total=62,events=events)):
            self.assertEqual(''.join(_diagnostic_blocks(payload)),json.dumps(payload))
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'slow-frames.json'
            ticks=count()
            with patch('state_writer.time.perf_counter',side_effect=lambda:next(ticks)*.0004),patch('state_writer.time.sleep') as sleep:
                atomic_json(path,dict(events=events))
            self.assertGreater(sleep.call_count,1)
            self.assertTrue(all(call.args==(.001,) for call in sleep.call_args_list))
            self.assertEqual(path.read_text(),json.dumps(dict(events=events)))

    def test_grouped_diagnostics_keep_order_and_exact_json_at_batch_edges(self):
        from state_writer import _diagnostic_blocks
        for n in (0,1,15,16,17,31,32,33):
            fields={'title"白'+str(i):[None,True,-0.,i/7] for i in range(n)}
            sections=dict(decks=[dict(name='a'),dict(name='b')],rendering=dict(samples=n),events=[])
            for payload in ({**fields,**sections},{**sections,**fields},fields):
                self.assertEqual(''.join(_diagnostic_blocks(payload)),json.dumps(payload))

    def test_status_yields_between_columns_without_blocking_submission(self):
        from unittest.mock import patch
        from frame_profile import FrameProfile
        entered=threading.Event()
        resume=threading.Event()
        def yield_worker(delay):
            self.assertEqual(delay,.001)
            self.assertIsNot(threading.current_thread(),threading.main_thread())
            entered.set()
            self.assertTrue(resume.wait(3))
        frames=FrameProfile()
        for i in range(240):
            stages={'first_ms':i/7,'second_ms':i}
            if i<239:stages['sparse_ms']=i*.5
            frames.add(.016,.01,.006,stages)
        value=dict(rendering={},decks=[dict(values=[1])])
        expected=json.dumps(dict(rendering=frames.summary(),decks=value['decks']))
        with tempfile.TemporaryDirectory() as name,patch('state_writer.DIAGNOSTIC_SLICE',0),patch('state_writer.time.sleep',side_effect=yield_worker):
            def publish(path,snapshot):
                self.assertTrue(entered.is_set())
                atomic_json(path,snapshot)
            writer=JsonStateWriter(Path(name),write=publish)
            try:
                generation=writer.submit_status(value,frames)
                self.assertTrue(entered.wait(2))
                frames.add(.055,.05,.005,dict(third_ms=555))
                value['decks'][0]['values'][0]=2
                resume.set()
                writer.flush('status',generation,timeout=3)
                self.assertEqual((Path(name)/'status.json').read_text(),expected)
            finally:resume.set();writer.close()

    def test_bad_trace_keeps_last_complete_report(self):
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'slow-frames.json'
            atomic_json(path,dict(events=[dict(sequence=1)]))
            with self.assertRaises(TypeError):
                atomic_json(path,dict(events=[dict(sequence=2),dict(error=object())]))
            self.assertEqual(json.loads(path.read_text()),dict(events=[dict(sequence=1)]))
            self.assertEqual(list(path.parent.iterdir()),[path])

    def test_detached_status_keeps_nested_values_from_submission(self):
        from state_writer import detach_status
        source=dict(decks=([dict(position=42)],),active=True)
        copy=detach_status(source)
        source['decks'][0][0]['position']=99
        self.assertEqual(copy,dict(decks=[[dict(position=42)]],active=True))

    def test_trace_ring_remains_detached_while_worker_writes_nested_path(self):
        from frame_profile import SlowFrameTrace
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);entered=threading.Event();release=threading.Event()
            def write(path,value):
                entered.set();self.assertTrue(release.wait(5));atomic_json(path,value)
            writer=JsonStateWriter(root,write=write);trace=SlowFrameTrace(capacity=2)
            source=dict(files=[dict(phase='publish')])
            try:
                trace.record(.04,.03,.01,{},lambda:source,1)
                writer.submit_trace(trace.take());self.assertTrue(entered.wait(2))
                source['files'][0]['phase']='idle'
                for now in range(2,5):trace.record(.04,.03,.01,{},lambda:source,now)
            finally:release.set();writer.close()
            saved=json.loads((root/'work/runtime/diagnostics/slow-frames.json').read_text())
            self.assertEqual(saved['total'],1)
            self.assertEqual(saved['events'][0]['context']['files'][0]['phase'],'publish')
            self.assertEqual(len(trace.events),2)

    def test_slow_storage_does_not_block_submit_and_pending_snapshots_coalesce(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);entered=threading.Event();release=threading.Event();calls=[]
            def write(path,value):
                calls.append((path.name,threading.get_ident()))
                if len(calls)==1:entered.set();self.assertTrue(release.wait(5))
                atomic_json(path,value)
            writer=JsonStateWriter(root,write=write)
            original=dict(values=[1]);writer.submit('preferences',original)
            self.assertTrue(entered.wait(2));original['values'].append(2)
            try:
                for i in range(1000):writer.submit('status',dict(frame=i))
                writer.submit('preferences',dict(values=[3]))
                latest=writer.submit('preferences',dict(values=[4]))
                self.assertEqual(len(writer.snapshot()['pending']),2)
                self.assertGreaterEqual(writer.snapshot()['coalesced'],999)
            finally:release.set();writer.close()
            self.assertEqual(json.loads((root/'geometry.json').read_text()),dict(values=[4]))
            self.assertEqual(json.loads((root/'status.json').read_text()),dict(frame=999))
            self.assertEqual(len(calls),3)
            self.assertTrue(all(ident!=threading.get_ident() for _,ident in calls))
            writer.flush('preferences',latest,timeout=1)
            with self.assertRaises(RuntimeError):writer.submit('status',{})

    def test_submitted_nested_state_is_detached_before_worker_reads_it(self):
        with tempfile.TemporaryDirectory() as name:
            entered=threading.Event();release=threading.Event();seen=[]
            def write(path,value):
                entered.set();self.assertTrue(release.wait(5));seen.append(value)
            writer=JsonStateWriter(Path(name),write=write)
            value=dict(decks=[dict(pitch=1)])
            try:
                writer.submit('preferences',value);self.assertTrue(entered.wait(2))
                value['decks'][0]['pitch']=9
            finally:release.set();writer.close()
            self.assertEqual(seen,[dict(decks=[dict(pitch=1)])])

    def test_preference_batches_match_json_across_path_and_field_boundaries(self):
        from state_writer import _preference_blocks
        for size in (0,1,31,32,33,127,128,129,1024):
            paths=[f'collection/{i} "ß"\\\n🎧.wav' for i in range(size)]
            for deck in ({'playlist_paths':paths,'next':True},
                         {'first':None,'playlist_paths':paths,'last':3.5},
                         {'first':3,'playlist_paths':paths}):
                value=dict(session_schema=4,decks=[deck,dict(playlist_paths=paths[::-1])],selected_deck=1)
                self.assertEqual(''.join(_preference_blocks(value)),json.dumps(value))
        for value in (dict(decks=[]),dict(decks=[{},None]),dict(decks=[dict(playlist_paths=[None,1])])):
            self.assertEqual(''.join(_preference_blocks(value)),json.dumps(value))

    def test_large_autosave_yields_and_late_error_keeps_prior_snapshot(self):
        from unittest.mock import patch
        from itertools import count
        paths=['sample.wav']*1024
        value=dict(decks=[dict(playlist_paths=paths)])
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'geometry.json'
            ticks=count()
            with patch('state_writer.time.perf_counter',side_effect=lambda:next(ticks)*.0004),patch('state_writer.time.sleep') as pause:
                atomic_json(path,value)
                self.assertGreater(pause.call_count,4)
            expected=json.dumps(value).encode()
            self.assertEqual(path.read_bytes(),expected)
            paths.append(object())
            with self.assertRaises(TypeError):atomic_json(path,value)
            self.assertEqual(path.read_bytes(),expected)
            self.assertEqual(list(path.parent.glob('.geometry.json-*')),[])

    def test_failed_serialization_preserves_file_cleans_temporary_and_recovers(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);path=root/'geometry.json';path.write_text('{"previous": true}');path.chmod(0o640)
            writer=JsonStateWriter(root)
            try:
                generation=writer.submit('preferences',dict(valid=[1],bad=object()))
                with self.assertRaises(OSError):writer.flush('preferences',generation,timeout=2)
                self.assertEqual(json.loads(path.read_text()),dict(previous=True))
                self.assertEqual(list(root.glob('.geometry.json-*')),[])
                self.assertIn('preferences',writer.poll_errors())
                generation=writer.submit('preferences',dict(latest=2));writer.flush('preferences',generation,timeout=2)
                self.assertEqual(json.loads(path.read_text()),dict(latest=2))
                self.assertEqual(path.stat().st_mode&0o777,0o640)
                self.assertFalse(writer.snapshot()['errors'])
            finally:writer.close()

    def test_before_failure_never_replaces_previous_preferences(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);path=root/'geometry.json';path.write_text('{}')
            writer=JsonStateWriter(root)
            def refuse():raise OSError('fixture migration check failed')
            try:
                generation=writer.submit('preferences',dict(new=True),before=refuse)
                with self.assertRaisesRegex(OSError,'migration check'):writer.flush('preferences',generation,timeout=2)
                self.assertEqual(path.read_text(),'{}')
            finally:writer.close()

    def test_session_snapshot_and_later_edit_keep_independent_dirty_state(self):
        with tempfile.TemporaryDirectory() as name:
            session=test_settings_scope.Tests().make();session.root=Path(name)
            entered=threading.Event();release=threading.Event()
            def write(path,value):entered.set();release.wait(5);atomic_json(path,value)
            session.state_writer=JsonStateWriter(session.root,write=write)
            try:
                c=session.controllers[0];c.preferences_dirty=True
                self.assertTrue(session.save_preferences(background=True));self.assertTrue(entered.wait(2))
                self.assertFalse(c.preferences_dirty)
                c.values['pitch']=.03;c.preferences_dirty=True
                release.set();session.state_writer.flush(timeout=2)
                self.assertTrue(c.preferences_dirty)
                self.assertNotEqual(json.loads((session.root/'geometry.json').read_text())['decks'][0]['values']['pitch'],.03)
                self.assertTrue(session.save_preferences())
                self.assertEqual(json.loads((session.root/'geometry.json').read_text())['decks'][0]['values']['pitch'],.03)
            finally:release.set();session.state_writer.close()

    def test_autosave_owns_one_detached_snapshot_while_edits_continue(self):
        from unittest.mock import patch
        from file_browser import Bookmarks
        from device_lights import LIGHT_RANGES
        with tempfile.TemporaryDirectory() as name:
            session=test_settings_scope.Tests().make();session.root=Path(name)
            folder=session.root/'collection';folder.mkdir()
            session.bookmarks=Bookmarks([str(folder)],root=session.root)
            light=next(iter(LIGHT_RANGES));session.router.lights.saved[light]=.8
            for c in session.controllers:
                c.file_info.update(paths=['one.wav','two.wav'],current=1,selected=1)
                c.pending_zoom_compensation=True
            expected=json.loads(json.dumps(session.preference_value()))
            entered=threading.Event();release=threading.Event()
            def write(path,value):
                entered.set();release.wait(5);atomic_json(path,value)
            session.state_writer=JsonStateWriter(session.root,write=write)
            try:
                with patch('state_writer.deepcopy',side_effect=AssertionError('second copy')):
                    self.assertTrue(session.save_preferences(background=True))
                self.assertTrue(entered.wait(2))
                session.router.globals.data['values']['scope_opacity']=.12
                session.router.globals.data['geometry']['width_mm']=219
                session.router.lights.saved[light]=.4
                session.bookmarks.add(session.root)
                for c in session.controllers:
                    c.file_info['paths'].clear()
                    c.geometry.zoom=.1;c.pending_zoom_compensation=False
                    c.values['pitch']=.02;c.combined_pan_x=77;c.preferences_dirty=True
                release.set();session.state_writer.flush(timeout=2)
                self.assertEqual(json.loads((session.root/'geometry.json').read_text()),expected)
                self.assertTrue(all(c.preferences_dirty for c in session.controllers))
            finally:release.set();session.state_writer.close()

    def test_idle_writer_releases_saved_snapshot_and_callback(self):
        import weakref
        class Snapshot(dict):pass
        with tempfile.TemporaryDirectory() as name:
            writer=JsonStateWriter(Path(name))
            try:
                value=Snapshot(decks=[]);ref=weakref.ref(value)
                writer.submit_preferences(value,before=lambda held=value:None)
                del value
                writer.flush(timeout=2)
                self.assertIsNone(ref())
            finally:writer.close()

    def test_pending_shuffle_maps_saved_cursors_off_input_thread(self):
        from unittest.mock import patch
        from file_timeline import ordered_indices
        with tempfile.TemporaryDirectory() as name:
            session=test_settings_scope.Tests().make();session.root=Path(name)
            for c in session.controllers:
                c.order='RANDOM';c.shuffle_seed=72
                c.file_info.update(paths=tuple(map(str,range(512))),order='RANDOM',seed=51,
                                   selected=511,current=3,queued_track=7)
            expected=json.loads(json.dumps(session.preference_value()))
            entered=threading.Event();release=threading.Event()
            def sort(*args):
                self.assertIs(threading.current_thread(),session.state_writer.thread)
                entered.set();self.assertTrue(release.wait(3))
                return ordered_indices(*args)
            session.state_writer=JsonStateWriter(session.root)
            try:
                with patch('file_timeline.ordered_indices',sort):
                    self.assertTrue(session.save_preferences(background=True))
                    self.assertTrue(entered.wait(2))
                    with session.event_lock:
                        for c in session.controllers:
                            c.order='REVERSE';c.shuffle_seed=42;c.preferences_dirty=True
                            c.file_info.update(selected=5,current=8,queued_track=None,paths=())
                    release.set();session.state_writer.flush(timeout=3)
                self.assertEqual(json.loads((session.root/'geometry.json').read_text()),expected)
                self.assertTrue(all(c.preferences_dirty for c in session.controllers))
            finally:release.set();session.state_writer.close()

    def test_autosave_failure_rearms_retry_without_losing_new_changes(self):
        with tempfile.TemporaryDirectory() as name:
            session=test_settings_scope.Tests().make();session.root=Path(name)
            def fail(path,value):raise OSError('fixture full storage')
            session.state_writer=JsonStateWriter(session.root,write=fail)
            try:
                session.controllers[0].preferences_dirty=True
                self.assertTrue(session.save_preferences(background=True))
                with self.assertRaises(OSError):session.state_writer.flush(timeout=2)
                session.poll_persistence()
                self.assertTrue(all(c.preferences_dirty for c in session.controllers))
                self.assertIn('SAVE FAILED',session.router.current.notice)
                session.state_writer.write=atomic_json
                self.assertTrue(session.save_preferences())
                self.assertEqual(json.loads((session.root/'geometry.json').read_text())['session_schema'],4)
            finally:session.state_writer.close()
