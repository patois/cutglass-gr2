# SPDX-License-Identifier: MIT
"""Routing/cache behavior with fake source estimators; native DSP is checked separately."""
from array import array
from pathlib import Path
import json
import tempfile
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from source_tempo import Reading,UNSET,SourceBeatCounters,octave_contest,resolve_opening
from playlist import RATE,MAX_READ

class Tests(unittest.TestCase):
    def setUp(self):
        self.reads=[];owner=self
        class Audio:
            source='analog'
            def tempo(self,vinyl):owner.assertFalse(vinyl);return 90,.8
            def estimate_tempo(self,samples):return samples[-1],.9
            def tempo_analyzer(self,*,file_frames=None):
                audio=self
                class Analyzer:
                    def __init__(self):self.samples=array('f')
                    def push(self,samples):self.samples.extend(samples);self.samples=self.samples[-RATE*16*2:]
                    def result(self):
                        value,confidence=audio.estimate_tempo(self.samples)
                        return dict(bpm=value,confidence=confidence,ambiguity=0,candidates=[(value,confidence,1)] if value else [])
                    def __enter__(self):return self
                    def __exit__(self,*_):pass
                return Analyzer()
        class File:
            source=SimpleNamespace(samples_finite=lambda _:True)
            track=None;mode=False;looped=False
            def tempo_track(self):return self.mode,self.track,self.looped
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):owner.reads.append(track.path);return array('f',[track.bpm]*count*2)
            def cancel(self):pass
        self.files=[File(),File()];self.audio=[Audio(),Audio()]
        self.controllers=[SimpleNamespace(beats=True,values=dict(pitch=0,rpm=100/3)) for _ in range(2)]
        self.s=SimpleNamespace(files=self.files,audio=SimpleNamespace(decks=self.audio),controllers=self.controllers,router=SimpleNamespace(current=self.controllers[0]))
        self.counter=SourceBeatCounters(self.s,decoder_factory=Decoder,autostart=False)
    def track(self,path='song',bpm=120):return SimpleNamespace(path=Path(path),fingerprint=(1,2,3,4),frames=RATE*4,bpm=bpm)
    def test_sampling_without_diagnostics_skips_status_and_retains_tempo(self):
        from tempo_model import AnalysisBudget
        budget=self.counter.budget=AnalysisBudget(2)
        self.files[0].mode=True;self.files[0].track=self.track()
        self.files[1].mode=True;self.files[1].track=self.track()
        self.counter.remember(self.counter.file_key(self.files[0].track,False),(120,.9))
        with patch('tempo_model.pool_status',return_value=[dict(ready=True)]) as status:
            readings=self.counter.sample()
            self.assertEqual(readings[0],(120,.9))
            status.assert_not_called()
            budget.diagnostics_enabled=True
            self.assertEqual(self.counter.sample(),readings)
            self.assertTrue(self.counter.tracking and self.counter.model_status)
            budget.diagnostics_enabled=False
            self.assertEqual(self.counter.sample(),readings)
            status.assert_called_once_with()
            self.assertFalse(self.counter.tracking or self.counter.model_status)

    def test_no_live_work_or_file_decode_during_pressure(self):
        self.counter.budget=SimpleNamespace(available=lambda:False)
        self.audio[0].tempo=lambda _:self.fail('live analysis started')
        self.assertEqual(self.counter.sample()[0],(None,0))
        self.files[0].mode=True;self.files[0].track=self.track()
        self.counter.stop.set()
        self.assertEqual(self.counter.sample()[0],(None,0))
        self.assertFalse(self.reads)

    def test_opening_requires_independent_support_in_either_direction(self):
        first=dict(candidates=[(86,.66,.96),(172,.76,.88)])
        self.assertTrue(octave_contest(first))
        self.assertFalse(octave_contest(dict(first,direct_pulse=True)))
        self.assertFalse(octave_contest(dict(candidates=[(86,.7,1),(129,.8,.9)])))
        for b in (86,172):
            self.assertEqual(resolve_opening(first,dict(candidates=[(b,.7,2)]))[0],b)
        self.assertIsNone(resolve_opening(first,first))
        self.assertIsNone(resolve_opening(first,dict(candidates=[(120,.8,2)])))

    def test_preview_retries_find_quiet_gaps_without_admitting_inference(self):
        from tempo_model import AnalysisBudget
        track=self.files[0].track=self.track()
        track.frames=RATE*48
        self.files[0].mode=True
        key=self.counter.file_key(track,False)
        for controller in self.controllers:
            controller.file_info=dict(mode=True,phase='READY',loading=False,
                                      position=0,first=0,end=RATE*32)
        # One quiet frame in three. A 50 ms retry at 60 Hz always
        # lands at the same phase, even when both heads are buffered.
        for hz in (58,59.94,60,61):
            for start in range(50):
                budget=self.counter.budget=AnalysisBudget(2)
                now=start/1000
                frame=0
                def present():
                    nonlocal frame
                    while frame/hz<=now:
                        budget.frame(frame/hz,1/hz,.01,False,frame%3!=1,0)
                        frame+=1
                def advance(delay):
                    nonlocal now
                    self.assertGreaterEqual(delay,.02)
                    self.assertLessEqual(delay,.05)
                    now+=delay
                    present()
                    return now>=1
                present()
                with patch('tempo_model.time.monotonic',side_effect=lambda:now),patch.object(self.counter.stop,'wait',side_effect=advance):
                    self.assertTrue(self.counter.wait_for_budget(0,key,preview=True),(hz,start))
                    self.assertTrue(budget.preview_available())
                    self.assertFalse(budget.available())

    def test_retry_rechecks_new_gesture_and_audio_deadlines(self):
        from tempo_model import AnalysisBudget
        budget=self.counter.budget=AnalysisBudget(2)
        track=self.files[0].track=self.track()
        self.files[0].mode=True
        key=self.counter.file_key(track,False)
        for controller in self.controllers:
            controller.file_info=dict(mode=False,phase='READY',loading=False)
        now=1.
        budget.frame(now,.017,.01,False,True,0)
        waits=[]
        def advance(delay):
            nonlocal now
            waits.append(delay);now+=delay
            budget.frame(now,.017,.01,len(waits)==1,False,int(len(waits)>1))
            return len(waits)==4
        with patch('tempo_model.time.monotonic',side_effect=lambda:now),patch.object(self.counter.stop,'wait',side_effect=advance):
            self.assertFalse(self.counter.wait_for_budget(0,key,preview=True))
            self.assertEqual(len(waits),4)
            self.assertFalse(budget.preview_available())
            self.assertFalse(budget.available())
            self.assertEqual(budget.reason,'audio')

    def test_preview_only_requests_space_with_reserves_and_still_needs_quiet_frames(self):
        from tempo_model import AnalysisBudget
        from file_deck import PrefetchBudget
        prefetch=self.s.prefetch=PrefetchBudget()
        budget=self.counter.budget=AnalysisBudget(2)
        for controller in self.controllers:
            controller.file_info=dict(mode=True,phase='READY',loading=False,
                                      position=RATE*12,first=0,end=RATE*32)
        peer=self.controllers[1].file_info
        with patch('time.monotonic',return_value=1.01) as clock:
            budget.frame(1.,.017,.01,False,True,0)
            for field,value in (('end',RATE*21),('first',RATE*6),('phase','LOADING'),('loading',True)):
                with patch.dict(peer,{field:value}):
                    self.assertFalse(self.counter.preview_ready())
                    self.assertEqual(prefetch.preview_requested_until,0)
            self.assertTrue(prefetch.acquire(1.))
            self.assertFalse(self.counter.preview_ready())
            prefetch.release(1.02)
            self.assertFalse(prefetch.acquire(1.03))
            budget.frame(1.017,.017,.01,False,True,0)
            clock.return_value=1.034
            budget.frame(1.034,.017,.01,False,False,0)
            self.assertFalse(self.counter.preview_ready())
            clock.return_value=1.051
            budget.frame(1.051,.017,.01,False,False,0)
            self.assertTrue(self.counter.preview_ready())
            self.assertFalse(budget.available())
            self.assertTrue(prefetch.acquire(1.12))
            prefetch.release(1.13)

    def test_preview_gap_is_not_permission_for_inference(self):
        from tempo_model import AnalysisBudget
        budget=self.counter.budget=AnalysisBudget(2)
        for controller in self.controllers:
            controller.file_info=dict(mode=True,phase='READY',loading=False,
                                      position=RATE*12,first=0,end=RATE*32)
        with patch('tempo_model.time.monotonic',return_value=1.05):
            budget.frame(1.,.017,.01,False,True,0)
            budget.frame(1.04,.017,.01,False,False,0)
            self.assertTrue(self.counter.preview_ready())
            self.assertFalse(budget.available())
            self.controllers[1].file_info['end']=RATE*18
            self.assertFalse(self.counter.preview_ready())
            self.controllers[1].file_info['end']=RATE*32
            budget.frame(1.045,.017,.01,True,False,0)
            self.assertFalse(self.counter.preview_ready())
        for interval,work,xruns in ((.026,.01,0),(.017,.016,0),(.017,.01,1)):
            budget=AnalysisBudget(2)
            with patch('tempo_model.time.monotonic',return_value=1.05):
                budget.frame(1.,interval,work,False,True,xruns)
                self.assertFalse(budget.preview_available())

    def test_preview_can_use_quiet_gap_with_fully_buffered_short_peer(self):
        from tempo_model import AnalysisBudget
        budget=self.counter.budget=AnalysisBudget(2)
        track=self.files[0].track=self.track()
        track.frames=RATE*48
        self.files[0].mode=True
        key=self.counter.file_key(track,False)
        active=dict(mode=True,phase='READY',loading=False,repeat='OFF',
                    position=0,first=0,end=RATE*16,frames=track.frames)
        peer=dict(active,end=RATE*3,frames=RATE*3)
        self.controllers[0].file_info=active
        self.controllers[1].file_info=peer
        with patch('tempo_model.time.monotonic',return_value=1.05):
            budget.frame(1.,.017,.01,False,True,0)
            budget.frame(1.04,.017,.01,False,False,0)
            with patch.object(self.counter.stop,'wait',return_value=True) as wait:
                self.assertTrue(self.counter.wait_for_budget(0,key,preview=True))
                wait.assert_not_called()
                self.assertFalse(self.counter.wait_for_budget(0,key))
                wait.assert_called_once()
            for change in (dict(repeat='ALL'),dict(repeat='SINGLE'),dict(repeat=None),
                           dict(end=RATE*3-1),dict(position=RATE*3),dict(position=-1),
                           dict(loading=True),dict(phase='LOADING'),dict(phase='ERROR'),
                           dict(frames=0,end=0),dict(first=1,position=RATE*2)):
                with self.subTest(change=change):
                    self.controllers[1].file_info=dict(peer,**change)
                    self.assertFalse(self.counter.preview_ready())
            self.controllers[1].file_info=dict(active,first=RATE*39,position=RATE*47,end=RATE*48)
            self.assertTrue(self.counter.preview_ready())
            self.controllers[1].file_info['position']-=1
            self.assertFalse(self.counter.preview_ready())
            self.controllers[1].file_info=peer
            active['end']=RATE*12-1
            self.assertFalse(self.counter.preview_ready())
            active['end']=RATE*12
            self.assertTrue(self.counter.preview_ready())
            budget.frame(1.045,.017,.01,True,False,0)
            self.assertFalse(self.counter.preview_ready())

    def test_first_chunk_preview_never_votes_or_runs_inference(self):
        counter=self.counter
        clear=dict(bpm=120,confidence=.9,ambiguity=.1,bass_support=.9,candidates=[(120,.9,1)])
        for first,expected in ((clear,120),(dict(clear,bpm=None,candidates=[]),None),
                               (dict(clear,bass_support=.4),None),
                               (dict(clear,candidates=[(120,.9,1),(60,.8,.97)]),None),
                               (dict(clear,candidates=[(60,.9,1)]),None),('cancel',None)):
            with self.subTest(first=first):
                track=self.files[0].track=self.track(str(len(self.reads)))
                track.frames=RATE*16
                self.files[0].mode=True
                key=counter.file_key(track,False)
                observations=[]
                def observe():
                    reading=counter.file_reading(0,key,track,False,schedule=False)
                    observations.append((reading.bpm,reading.hint))
                worker=self.audio[0].tempo_analyzer()
                worker.model=SimpleNamespace()
                def native():
                    if len(worker.samples)==RATE*16:
                        if first=='cancel':
                            self.files[0].mode=False
                            return clear
                        return first
                    observe()
                    return dict(bpm=None,candidates=[])
                worker.native_result=native
                def budget(index,key,preview=False):
                    if not preview:observe()
                    return True
                def result(native):
                    self.assertEqual(len(worker.samples),RATE*32)
                    self.assertIsNone(native['bpm'])
                    return dict(candidates=[(135,.85,1)])
                with patch.object(self.audio[0],'tempo_analyzer',return_value=worker), \
                     patch.object(worker,'result',side_effect=result) as model, \
                     patch.object(counter,'wait_for_budget',side_effect=budget), \
                     patch.object(counter,'publish_partial',wraps=counter.publish_partial) as publish:
                    value=counter.analyze_file(0,key,track,False)
                self.assertFalse(counter.partial or counter.active)
                if first=='cancel':
                    publish.assert_not_called()
                    model.assert_not_called()
                    self.assertNotIn(key,counter.cache)
                else:
                    model.assert_called_once()
                    self.assertEqual(observations,[(expected,'SCANNING'),(None,'SCANNING')])
                    self.assertEqual(value[0],135)
                    self.assertEqual(counter.cache[key],value)

    def test_ambiguous_intro_waits_for_second_region_without_rereading(self):
        from tempo_analysis import Analyzer
        track=self.files[0].track=self.track()
        track.frames=RATE*48
        self.files[0].mode=True
        key=self.counter.file_key(track,False)
        observations=[]
        counter=self.counter
        class Model:
            def result(self,native,mark,epoch,snapshot,**kwargs):
                observations.append((mark,snapshot(),counter.partial.get(key)))
                b=86 if mark==RATE*16 else 172
                return dict(candidates=[(b,.8,2)],model_quality=.85)
        class Worker(Analyzer):
            def __init__(self,*,file_frames=None):self.frames=0;self.model=Model();self.live=False
            @property
            def epoch(self):return (0,0)
            def snapshot(self):
                observations.append(('defer',counter.partial.get(key)))
                return self.frames
            def push(self,samples):self.frames+=len(samples)//2
            def native_result(self):
                if self.frames==8*RATE:return dict(bpm=86,direct_pulse=True,candidates=[(86,.9,1)])
                if self.frames==16*RATE:return dict(candidates=[(86,.66,.96),(172,.76,.88)])
                return dict(candidates=[(172,.63,1.75),(43,.55,.51),(86,.79,.34)])
            def close(self):pass
        self.audio[0].tempo_analyzer=Worker
        self.assertEqual(self.counter.sample()[0][0],172)
        self.assertEqual(len(self.reads),6)
        self.assertEqual(observations[0],('defer',(None,0)))
        self.assertEqual([o for o in observations if o[0]!='defer'],[(t*RATE,t*RATE,(172,.59)) for t in (16,32,48)])
        self.assertFalse(self.counter.partial)
        self.assertGreater(self.counter.cache[key][1],.59)

    def test_completed_file_cache_survives_restart_without_decoding(self):
        with tempfile.TemporaryDirectory() as folder:
            self.s.root=Path(folder);self.counter.cache_path=self.s.root/'tempo-cache.json'
            self.files[0].mode=True;self.files[0].track=self.track()
            self.assertEqual(self.counter.sample()[0],(120,.9))
            restarted=SourceBeatCounters(self.s,decoder_factory=lambda **_:self.fail('Cached track decoded again'),autostart=False)
            self.assertEqual(restarted.sample()[0],(120,.9))
            self.files[0].track.fingerprint=(1,2,4,5)
            self.assertNotIn(restarted.file_key(self.files[0].track,False),restarted.cache)
    def test_first_frame_reads_only_completed_files_before_workers_start(self):
        import threading
        ready=threading.Event()
        with tempfile.TemporaryDirectory() as folder:
            self.s.root=Path(folder);self.counter.cache_path=self.s.root/'tempo-cache.json'
            deck,peer=self.files
            deck.mode=True;deck.track=self.track()
            self.counter.sample();self.reads.clear()
            peer.mode=True;peer.track=self.track('fresh',140)
            self.controllers[0].values['rpm']=45
            class Counter(SourceBeatCounters):
                def refresh_files(self):
                    super().refresh_files()
                    if self.values[1]==(140,.9):ready.set()
            c=Counter(self.s,decoder_factory=self.counter.decoder_factory,autostart=False)
            try:
                c.refresh_files()
                self.assertAlmostEqual(c.display()[0][0][0],162)
                self.assertEqual(c.values[1],(None,0))
                self.assertFalse(c.file_workers or c.worker or c.jobs or self.reads)
                c.start();c.start()
                self.assertTrue(ready.wait(3))
                self.assertEqual(len(c.file_workers),2)
                self.assertEqual(self.reads,[peer.track.path])
            finally:c.close()
            c.start()
            self.assertFalse(c.worker.is_alive() or any(t.is_alive() for t in c.file_workers))

    def test_persistent_cache_rejects_old_versions_and_malformed_results(self):
        with tempfile.TemporaryDirectory() as folder:
            self.s.root=Path(folder);self.counter.cache_path=self.s.root/'tempo-cache.json'
            self.files[0].mode=True;self.files[0].track=self.track();self.counter.sample()
            original=json.loads(self.counter.cache_path.read_text())
            for alteration in ('version','nan','range','fingerprint','oversize','partial-invalid'):
                value=json.loads(json.dumps(original))
                if alteration=='version':value['analyzer']=['older']
                elif alteration=='nan':value['entries'][0][-1]=float('nan')
                elif alteration=='range':value['entries'][0][-2]=301
                elif alteration=='fingerprint':value['entries'][0][1]=[1,2]
                elif alteration=='oversize':value['entries']*=33
                else:value['entries'].append(['invalid'])
                self.counter.cache_path.write_text(json.dumps(value))
                restarted=SourceBeatCounters(self.s,autostart=False);self.assertFalse(restarted.cache,alteration)
            self.counter.cache_path.write_bytes(b' '*524289)
            self.assertFalse(SourceBeatCounters(self.s,autostart=False).cache)
    def test_failed_cache_write_preserves_in_memory_analysis(self):
        with tempfile.TemporaryDirectory() as folder:
            self.counter.cache_path=Path(folder)/'tempo-cache.json';self.files[0].mode=True;self.files[0].track=self.track()
            with patch('source_tempo.atomic_json',side_effect=PermissionError):
                self.assertEqual(self.counter.sample()[0],(120,.9))
            self.assertEqual(self.counter.sample()[0],(120,.9));self.assertEqual(len(self.reads),1)
    def test_transient_and_provisional_results_are_not_persisted(self):
        with tempfile.TemporaryDirectory() as folder:
            self.counter.cache_path=Path(folder)/'tempo-cache.json';self.files[0].mode=True;self.files[0].track=self.track()
            self.counter.partial['uncompleted']=(234,.8)
            self.audio[0].estimate_tempo=lambda _:(_ for _ in ()).throw(RuntimeError('Transient'))
            self.assertEqual(self.counter.sample()[0],(None,0));self.assertFalse(self.counter.cache_path.exists())
    def test_analysis_affinity_without_lowering_python_priority(self):
        self.counter.analysis_cpu=5
        with patch('source_tempo.os.setpriority',create=True) as nice,patch('source_tempo.os.sched_setaffinity',create=True) as pin:
            self.counter.prepare_worker()
        nice.assert_not_called();pin.assert_called_once_with(0,{5})
    def test_analysis_affinity_opt_out_and_restricted_host_are_safe(self):
        with patch('source_tempo.os.setpriority',create=True),patch('source_tempo.os.sched_setaffinity',create=True) as pin:
            self.counter.prepare_worker();pin.assert_not_called()
            self.counter.analysis_cpu=0;pin.side_effect=PermissionError
            self.counter.prepare_worker()
    def test_live_uses_capture_and_target_speed_without_scratch_output(self):
        for held,speed in ((False,1),(True,-12),(False,.1)):
            self.controllers[0].held=held;self.controllers[0].velocity=speed
            self.assertEqual(self.counter.sample()[0],(90,.8))
        self.controllers[0].values.update(rpm=45,pitch=.08)
        self.assertAlmostEqual(self.counter.sample()[0][0],90*1.35*1.08)
    def test_file_uses_cached_original_track_and_ignores_background_input(self):
        self.files[0].mode=True;self.files[0].track=self.track()
        for held,speed in ((True,-8),(False,0),(True,6)):
            self.controllers[0].held=held;self.controllers[0].velocity=speed
            self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(len(self.reads),1)
        self.files[0].track=self.track('next',150);self.assertEqual(self.counter.sample()[0],(150,.9))
    def test_track_changed_during_analysis_does_not_publish_stale_tempo(self):
        self.files[0].mode=True;self.files[0].track=self.track()
        original=self.audio[0].estimate_tempo
        def changed(samples):
            self.files[0].track=self.track('next',150)
            return original(samples)
        self.audio[0].estimate_tempo=changed
        self.assertEqual(self.counter.sample()[0],(None,0))
        self.assertFalse(self.counter.partial);self.assertFalse(self.counter.cache)
        self.audio[0].estimate_tempo=original
        self.assertEqual(self.counter.sample()[0],(150,.9))
    def test_disabled_sampler_parks_until_display_observes_a_toggle(self):
        c=self.counter
        for deck in self.files:deck.mode=True;deck.track=self.track()
        c.cache[c.file_key(self.files[0].track,False)]=(126,.8)
        waits=[]
        def wait(timeout):
            waits.append(timeout)
            if len(waits)==1:
                self.assertIsNotNone(timeout)
                self.controllers[0].beats=False
                c.display()
            elif len(waits)==2:
                self.assertIsNone(timeout)
                self.assertEqual(c.values,((None,0),(None,0)))
                c.file_changed(0)
            elif len(waits)==3:
                self.assertIsNone(timeout)
                self.controllers[0].beats=True
                c.display()
            else:
                self.assertIsNotNone(timeout)
                self.assertEqual(c.values,((126,.8),(126,.8)))
                c.stop.set()
                return False
            self.assertTrue(c.file_update.is_set())
            return True
        with patch.object(c.file_update,'wait',side_effect=wait),patch('tempo_model.close_pools') as close:
            c.run()
            close.assert_called_once_with()
        self.assertEqual(len(waits),4)
        self.assertEqual(self.reads,[])

    def test_disabled_sampler_checks_for_late_pools_before_parking(self):
        c=self.counter
        self.controllers[0].beats=False
        c.active[0]='retiring'
        c.capture_progress[0]=(10,0)
        with patch('tempo_model.close_pools') as close:
            c.sample()
            self.assertFalse(c.parked)
            self.assertIsNone(c.capture_progress[0])
            c.active.clear()
            c.sample()
            self.assertTrue(c.parked)
            self.assertEqual(close.call_count,2)

    def test_file_mode_and_disabled_bpm_release_unused_live_analysis(self):
        closed=[]
        for i,audio in enumerate(self.audio):audio.close_tempo=lambda i=i:closed.append(i)
        self.files[0].mode=True;self.files[0].track=self.track()
        self.counter.sample();self.assertIn(0,closed)
        closed.clear();self.controllers[0].beats=False
        self.assertEqual(self.counter.sample(),((None,0),(None,0)))
        self.assertEqual(closed,[0,1])
    def test_cross_deck_source_follows_original_peer_tempo_not_its_scratches(self):
        self.files[0].mode=True;self.files[0].track=self.track();self.audio[0].source='other';self.audio[1].source='other'
        self.controllers[0].values['rpm']=45
        self.assertAlmostEqual(self.counter.sample()[1][0],162)
        self.files[0].mode=False;self.assertEqual(self.counter.sample(),((None,0),(None,0)))

    def shared_inputs(self):
        calls=[]
        for i,audio in enumerate(self.audio):
            audio.owner=self.s.audio
            audio.source='usb'
            audio.tempo=lambda _,i=i:calls.append(i) or (90+i*30,.8)
            audio.close_tempo=lambda:None
            self.controllers[i].values['input_gain']=1.
        return calls

    def test_equal_live_feeds_sample_once_even_if_scheduling_closes_between_decks(self):
        calls=self.shared_inputs()
        c=self.counter;now=[0.]
        c.clock=lambda:now[0]
        c.budget=SimpleNamespace(available=lambda:len(calls)==int(now[0]*2))
        for i in range(8):
            now[0]=i*.5
            left,right=c.sample()
            self.assertEqual(left,right)
            self.assertEqual(left[0],90)
            self.assertAlmostEqual(left[1],.8)
        self.assertEqual(calls,[0]*8)
        self.assertTrue(all(t.locked for t in c.trackers))
        self.assertEqual(len(c.trackers[1].observations),0)
        self.assertEqual(tuple(r.source for r in c._readings),(0,1))
        self.controllers[0].values['pitch']=.05
        self.controllers[1].values['rpm']=45
        self.assertAlmostEqual(c.values[0][0],94.5)
        self.assertAlmostEqual(c.values[1][0],121.5)
        c.budget.available=lambda:False
        now[0]+=29.
        self.assertTrue(all(v for v,q in c.sample()))
        now[0]+=1.
        self.assertEqual(c.sample(),((None,0),(None,0)))
        self.assertEqual(calls,[0]*8)

    def test_matching_gain_is_required_and_file_or_other_never_share_a_live_pass(self):
        calls=self.shared_inputs()
        self.audio[0].source=self.audio[1].source='analog'
        c=self.counter
        self.assertEqual(c.sample(),((90,.8),(90,.8)))
        self.controllers[1].values['input_gain']=2.
        self.assertEqual(c.sample(),((90,.8),(120,.8)))
        for control in self.controllers:control.values['input_gain']=0.
        self.assertEqual(c.sample(),((90,.8),(120,.8)))
        for control in self.controllers:control.values['input_gain']=1.
        self.files[0].mode=True;self.files[0].track=self.track(bpm=128)
        self.assertEqual(c.sample(),((128,.9),(120,.8)))
        self.files[0].mode=False;self.audio[0].source='other'
        self.controllers[1].values['pitch']=.05
        self.assertEqual(c.sample(),((126,.8),(126,.8)))
        self.assertEqual(calls,[0,0,1,0,1,1,1])

    def test_joining_the_second_live_input_keeps_the_existing_analyzer(self):
        calls=self.shared_inputs()
        self.audio[0].source='analog'
        self.assertEqual(self.counter.sample(),((90,.8),(120,.8)))
        self.audio[0].source='usb'
        for _ in range(3):self.assertEqual(self.counter.sample(),((120,.8),(120,.8)))
        self.audio[1].source='analog'
        self.assertEqual(self.counter.sample(),((90,.8),(120,.8)))
        self.assertEqual(calls,[0,1,1,1,1,0,1])

    def test_shared_feed_rechecks_gain_and_does_not_cache_failure(self):
        calls=self.shared_inputs()
        with patch.object(self.audio[0],'tempo',side_effect=MemoryError):
            self.assertEqual(self.counter.sample(),((None,0),(120,.8)))
        self.assertEqual(calls,[1])
        def change_gain(_):
            self.controllers[1].values['input_gain']=2.
            return 120,.8
        self.audio[1].tempo=change_gain
        self.assertEqual(self.counter.sample(),((90,.8),(120,.8)))
        self.assertEqual(calls,[1,0])

    def test_shared_counters_keep_independent_capture_watchdogs(self):
        self.shared_inputs()
        count=[0,0];now=[0.]
        self.counter.clock=lambda:now[0]
        for i,a in enumerate(self.audio):
            a.status=lambda i=i:SimpleNamespace(captured=count[i])
        self.assertEqual(self.counter.sample(),((90,.8),(90,.8)))
        count[0]=96000;now[0]=2.
        self.assertEqual(self.counter.sample(),((90,.8),(None,0)))
        self.assertEqual(self.counter.display()[1],('','CHECK INPUT'))
        count[1]=count[0]=120000;now[0]=2.5
        self.assertEqual(self.counter.sample(),((90,.8),(90,.8)))

    def test_display_updates_pitch_and_rpm_without_repeat_sampling(self):
        for source in (0,1):
            peer=1-source
            self.files[source].mode=True
            self.files[source].track=self.track()
            self.files[peer].mode=False
            self.audio[peer].source='other'
            for c in self.controllers:c.values.update(pitch=0,rpm=100/3)
            self.assertEqual(self.counter.sample(),((120,.9),(120,.9)))
            before=list(self.reads)
            self.controllers[source].values['pitch']=.05
            self.controllers[peer].values['rpm']=45
            with patch.object(self.counter,'base',side_effect=AssertionError('resampled')):
                self.assertAlmostEqual(self.counter.values[source][0],126)
                self.assertAlmostEqual(self.counter.values[peer][0],170.1)
                self.controllers[source].values['pitch']=-.05
                self.assertAlmostEqual(self.counter.values[peer][0],153.9)
            self.assertEqual(self.reads,before)
            self.files[source].mode=False
            self.counter.file_changed(source)
            self.counter.refresh_files()
            self.assertEqual(self.counter.values,((None,0),(None,0)))

    def test_fresh_live_estimate_survives_delayed_file_exit_signal(self):
        self.counter.file_changed(1)
        self.audio[1].source='other'
        self.counter.sample()
        self.counter.refresh_files()
        self.controllers[0].values['pitch']=.1
        self.assertAlmostEqual(self.counter.values[0][0],99)
        self.assertAlmostEqual(self.counter.values[1][0],99)
        self.controllers[1].values['pitch']=-.1
        self.assertAlmostEqual(self.counter.values[1][0],89.1)

    def test_simultaneous_file_and_cross_deck_changes_keep_origin(self):
        for source in (0,1):
            self.files[source].mode=True
            self.files[source].track=self.track()
            self.files[1-source].mode=False
            self.audio[1-source].source='other'
            self.counter.remember(self.counter.file_key(self.files[source].track,False),(120,.8))
            self.counter.file_changed(0)
            self.counter.file_changed(1)
            self.counter.refresh_files()
            self.assertEqual(self.counter.values,((120,.8),(120,.8)))
            self.controllers[source].values['pitch']=.1
            self.assertAlmostEqual(self.counter.values[1-source][0],132)
            self.controllers[source].values['pitch']=0

    def test_whole_file_uses_bounded_reads_and_skips_silent_intro(self):
        starts=[];owner=self
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):
                owner.assertLessEqual(count,MAX_READ)
                starts.append(start);return array('f',[128 if start else 0]*count*2)
            def cancel(self):pass
        self.counter.decoder_factory=Decoder
        self.files[0].mode=True;self.files[0].track=self.track();self.files[0].track.frames=48000*90
        self.assertEqual(self.counter.sample()[0],(128,.9))
        self.assertEqual(starts,list(range(0,90*RATE,8*RATE)))
        self.counter.sample();self.assertEqual(len(starts),12)
    def test_cross_deck_observes_each_live_source_once_per_poll(self):
        for source in (0,1):
            self.audio[source].source='analog'
            self.controllers[1-source].values['rpm']=100/3
            self.audio[1-source].source='other'
            self.controllers[source].values['rpm']=45
            calls=[]
            self.audio[source].tempo=lambda vinyl:calls.append(vinyl) or (100,.9)
            for n in (1,2):
                result=self.counter.sample()
                self.assertEqual(len(calls),n)
                self.assertAlmostEqual(result[source][0],135)
                self.assertAlmostEqual(result[1-source][0],135)

    def test_fast_file_refresh_tracks_identity_speed_and_peer_without_live_votes(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track()
        key=self.counter.file_key(deck.track,False)
        self.controllers[0].values['rpm']=45
        self.controllers[1].values['pitch']=.05
        self.audio[1].tempo=lambda _:self.fail('Extra LIVE observation')
        self.counter.publish_partial(key,(100,.7))
        self.assertTrue(self.counter.file_update.is_set())
        self.counter.refresh_files()
        self.assertEqual(self.counter.values,((135,.7),(None,0)))
        self.assertEqual(self.counter.display()[1][0],'SCANNING')
        self.audio[1].source='other'
        self.counter.remember(key,(120,.9))
        self.counter.refresh_files()
        self.assertEqual(self.counter.display()[1],('',''))
        for (value,confidence),expected in zip(self.counter.values,(162,170.1)):
            self.assertAlmostEqual(value,expected)
            self.assertEqual(confidence,.9)
        deck.track=self.track('different')
        self.counter._readings=UNSET
        self.counter.refresh_files()
        self.assertEqual(self.counter.values,((None,0),)*2)
        self.assertFalse(self.reads)

    def test_frame_notifies_on_mode_epoch_and_actual_track_only(self):
        from session_app import PerformanceSession
        from unittest.mock import Mock,call
        info=dict(mode=False,epoch=0,current=0,paths=(),names=(),selected=0,
                  phase='READY',repeat='OFF',order='FORWARD',seed=0,repeat_identity=0,error='')
        c=SimpleNamespace(file_info={},encoder_popup=None,cancel_record_contacts=Mock(),cancel_track_preview=Mock())
        fake=SimpleNamespace(files=[SimpleNamespace(snapshot=info.copy)],controllers=[c],
                             file_markers=[None],deferred_routes=None)
        beats=Mock()
        def step(**changes):
            info.update(changes)
            PerformanceSession.poll_files(fake,beats)
        step()
        step(selected=2)
        self.assertFalse(beats.file_changed.called)
        step(mode=True)
        step(position=200)
        step(selected=0)
        step(queued_track=2)
        self.assertEqual(beats.file_changed.call_args_list,[call(0)])
        step(current=2)
        step(epoch=1)
        step(mode=False)
        step(current=0)
        self.assertEqual(beats.file_changed.call_args_list,[call(0)]*4)

    def test_switch_interrupts_blocked_tempo_read_and_starts_latest_track(self):
        import threading
        entered=threading.Event();released=threading.Event();started=threading.Event()
        owner=self
        class Decoder:
            def __init__(self,**kwargs):self.first=False
            def read(self,track,start,count):
                owner.reads.append(track.path)
                if track.path==Path('old'):
                    self.first=True;entered.set();released.wait(5)
                    raise ValueError('cancelled')
                started.set()
                return array('f',[128])*count*2
            def cancel(self):
                if self.first:released.set()
        deck=self.files[0];deck.mode=True;deck.track=self.track('old')
        counter=SourceBeatCounters(self.s,decoder_factory=Decoder)
        try:
            self.assertTrue(entered.wait(2))
            deck.track=self.track('new')
            counter.file_changed(0)
            self.assertTrue(started.wait(2))
            self.assertTrue(released.is_set())
            self.assertEqual(self.reads,[Path('old'),Path('new')])
        finally:
            released.set();counter.close()

    def test_matching_track_survives_epoch_but_leaving_file_retires_pending_work(self):
        from unittest.mock import Mock
        c=self.counter;d=self.files[0];d.mode=True;d.track=self.track()
        key=c.file_key(d.track,False)
        decoder=Mock();c.decoders[0]=decoder;c.active[0]=key
        c.jobs[0]=(key,d.track,False)
        c.file_changed(0);c.refresh_files()
        decoder.cancel.assert_not_called()
        self.assertIn(0,c.jobs)
        d.mode=False;c.file_changed(0);c.refresh_files()
        decoder.cancel.assert_called_once()
        self.assertNotIn(0,c.jobs)

    def test_boundary_wakes_only_file_work_and_clears_previous_bpm_on_miss(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track('new')
        counter=self.counter
        counter.file_workers=[object()]  # No decoder threads in this deterministic test.
        counter._readings=(Reading(112,.5,0,True),Reading(93,.9,1,False))
        self.audio[1].tempo=lambda _:self.fail('Extra LIVE observation')
        counter.file_changed(0)
        self.assertTrue(counter.file_update.is_set())
        self.assertEqual(counter.values[0],(112,.5))
        self.assertFalse(counter.jobs)
        counter.refresh_files()
        self.assertEqual(counter.values,((None,0),(93,.9)))
        self.assertEqual(counter.jobs.pop(0)[0],counter.file_key(deck.track,False))
        counter.refresh_files()
        self.assertFalse(counter.jobs)
        self.assertFalse(self.reads)

    def test_boundary_uses_latest_cached_track_and_rechecks_after_racing_seek(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track('first')
        counter=self.counter;counter.file_workers=[object()]
        counter.file_changed(0)
        deck.track=self.track('latest')
        counter.remember(counter.file_key(deck.track,False),(120,.8))
        self.controllers[0].values['pitch']=.05
        counter.refresh_files()
        self.assertEqual(counter.values[0],(126,.8))
        self.assertFalse(counter.jobs)
        counter.file_changed(0)
        def racing_read(*_):
            deck.track=self.track('changed')
            return 95,.7
        with patch.object(counter,'file_tempo',side_effect=racing_read):counter.refresh_files()
        self.assertEqual(counter.values[0],(126,.8))
        self.assertFalse(self.reads)

    def test_shared_analysis_publishes_to_both_decks_while_disk_write_is_blocked(self):
        import threading
        writing=threading.Event();release=threading.Event();published=threading.Event()
        class Counter(SourceBeatCounters):
            def refresh_files(self):
                super().refresh_files()
                if self.values==((120,.9),(120,.9)):published.set()
        def write(*_):
            published.clear();writing.set();release.wait(5)
        for deck in self.files:deck.mode=True;deck.track=self.track()
        with tempfile.TemporaryDirectory() as folder,patch('source_tempo.atomic_json',write):
            self.s.root=Path(folder)
            counter=Counter(self.s,decoder_factory=self.counter.decoder_factory)
            try:
                self.assertTrue(writing.wait(2))
                counter.file_update.set()
                self.assertTrue(published.wait(2))
                self.assertEqual(self.reads,[self.files[0].track.path])
            finally:
                release.set();counter.close()

    def test_shared_scan_survives_owner_change_while_new_track_starts(self):
        import threading
        first=threading.Event();resume=threading.Event();cancelled=threading.Event()
        second=threading.Event();ready=threading.Event()
        owner=self
        class Decoder:
            def __init__(self,**kwargs):self.busy=False
            def read(self,track,start,count):
                owner.reads.append(track.path)
                if track.path==Path('shared'):
                    self.busy=True;first.set();resume.wait(5);self.busy=False
                else:second.set()
                return array('f',[track.bpm])*count*2
            def cancel(self):
                if self.busy:cancelled.set();resume.set()
        class Counter(SourceBeatCounters):
            def refresh_files(self):
                super().refresh_files()
                if self.values==((130,.9),(120,.9)):ready.set()
        self.files[0].mode=True;self.files[0].track=self.track('shared')
        counter=Counter(self.s,decoder_factory=Decoder)
        try:
            self.assertTrue(first.wait(2))
            self.files[1].mode=True;self.files[1].track=self.track('shared')
            self.files[0].track=self.track('next',130)
            counter.file_changed(0);counter.file_changed(1)
            self.assertTrue(second.wait(2))
            self.assertFalse(cancelled.is_set())
            resume.set();self.assertTrue(ready.wait(2))
            self.assertEqual(self.reads,[Path('shared'),Path('next')])
        finally:
            resume.set();counter.close()

    def test_handoff_preserves_queued_work_and_retires_only_unused_scans(self):
        from unittest.mock import Mock
        for index in (0,1):
            c=self.counter;c.file_workers=[object(),object()]
            peer=1-index
            for d in self.files:d.mode=True;d.track=self.track('shared')
            key=c.file_key(self.files[index].track,False)
            decoder=Mock();c.decoders[index]=decoder;c.active[index]=key
            self.files[index].track=self.track('new')
            c.file_changed(index);c.refresh_files()
            decoder.cancel.assert_not_called()
            self.assertEqual(c.jobs[peer][1].path,Path('new'))
            self.files[peer].track=self.track('third')
            c.file_changed(peer);c.refresh_files()
            decoder.cancel.assert_called_once()
            self.assertEqual(c.jobs[peer][1].path,Path('new'))
            self.assertEqual(c.jobs[index][1].path,Path('third'))
            c.jobs.clear();c.decoders.clear();c.active.clear()

    def test_shared_file_claim_reuses_evidence_and_recovers_after_cancellation(self):
        track=self.track()
        for deck in self.files:deck.mode=True;deck.track=track
        key=self.counter.file_key(track,False)
        self.counter.active[0]=key;self.counter.partial[key]=(122,.6)
        self.assertEqual(self.counter.analyze_file(1,key,track,False),(122,.6))
        self.assertFalse(self.reads)
        self.counter.active.clear();self.counter.partial.clear()
        self.assertEqual(self.counter.analyze_file(1,key,track,False),(120,.9))
        self.assertEqual(self.reads,[track.path])
        self.assertEqual(self.counter.analyze_file(0,key,track,False),(120,.9))
        self.assertEqual(len(self.reads),1)

    def test_tiny_loop_keeps_stereo_order_and_partial_tail_with_bounded_calls(self):
        deck=self.files[0];deck.mode=deck.looped=True;deck.track=self.track()
        deck.track.frames=7
        cycle=array('f',range(14))
        decoder=SimpleNamespace(cancel=lambda:None,read=lambda *_:cycle[:])
        self.counter.decoder_factory=lambda **kwargs:decoder
        pushes=[]
        analyzer=self.audio[0].tempo_analyzer()
        analyzer.push=lambda pcm:pushes.append(pcm)
        analyzer.result=lambda:dict(candidates=[])
        self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
        self.counter.sample()
        actual=array('f')
        for chunk in pushes:actual.extend(chunk)
        self.assertEqual(actual,(cycle*(RATE*16//7+1))[:RATE*32])
        self.assertLessEqual(len(pushes),66)
        self.assertLessEqual(max(map(len,pushes)),RATE//2)

    def test_repeat_key_depends_on_whether_the_opening_needs_padding(self):
        for i,deck in enumerate(self.files):
            deck.mode=True;deck.looped=bool(i);deck.track=self.track()
        self.controllers[1].values['pitch']=.05
        for frames,reads in ((16*RATE-1,4),(16*RATE,2),(24*RATE,3)):
            self.reads.clear();self.counter.cache.clear()
            for deck in self.files:deck.track.frames=frames
            self.assertEqual(self.counter.sample(),((120,.9),(126,.9)))
            self.assertEqual(len(self.reads),reads)

    def test_long_repeat_toggle_does_not_cancel_in_flight_scan(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track();deck.track.frames=24*RATE
        original=self.counter.decoder_factory
        class ToggleDecoder(original):
            def read(self,track,start,count):
                deck.looped=not deck.looped
                return super().read(track,start,count)
        self.counter.decoder_factory=ToggleDecoder
        self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(len(self.reads),3)
        self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(len(self.reads),3)

    def test_long_loop_cache_from_previous_revision_is_reused(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track();deck.track.frames=16*RATE
        key=self.counter.file_key(deck.track,False)
        legacy=(*key[:2],True,key[3])
        self.counter.cache[legacy]=(114,.7)
        self.assertEqual(self.counter.sample()[0],(114,.7))
        self.assertFalse(self.reads)
        self.assertIn(key,self.counter.cache)
        self.assertNotIn(legacy,self.counter.cache)

    def test_two_read_loop_wraps_from_first_buffer_without_resizing_it(self):
        deck=self.files[0];deck.mode=deck.looped=True;deck.track=self.track()
        deck.track.frames=RATE*12+1
        first=array('f',range(MAX_READ*2))
        tail=array('f',[-1])*(deck.track.frames-MAX_READ)*2
        decoder=SimpleNamespace(cancel=lambda:None,read=lambda _,start,n:tail if start else first)
        self.counter.decoder_factory=lambda **kwargs:decoder
        pushes=[]
        analyzer=self.audio[0].tempo_analyzer()
        analyzer.push=pushes.append
        analyzer.result=lambda:dict(candidates=[])
        self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
        self.counter.sample()
        self.assertEqual(list(map(len,pushes)),[MAX_READ*2,len(tail),2*(RATE*16-deck.track.frames)])
        self.assertIs(pushes[2].obj,first)
        self.assertEqual(pushes[2],first[:len(pushes[2])])

    def test_default_decoder_uses_own_ring_then_follows_a_handoff(self):
        from playlist import Decoder,DecodeCancelled
        from source_tempo import retained_reader
        self.counter.decoder_factory=Decoder
        calls=[]
        def retained(index,decoder,track,start,frames):
            calls.append((index,start))
            if self.files[index].track is track:return array('f',[120])*frames*2
        for i,deck in enumerate(self.files):
            deck.tempo_samples=lambda *args,i=i:retained(i,*args)
            deck.source=SimpleNamespace(samples_finite=lambda _:True,read_stereo=object(),tempo_read=object())
            deck.mode=True
        def chunks(decoder,track):
            self.reads.append((decoder.pipe_reader,decoder.decoder_nice))
            yield decoder.tempo_samples(decoder,track,0,MAX_READ)
            self.files[0].track=None;self.files[1].track=track
            yield decoder.tempo_samples(decoder,track,MAX_READ,MAX_READ)
        track=self.files[0].track=self.track()
        track.frames=2*MAX_READ
        with patch.object(Decoder,'tempo_chunks',chunks):
            self.assertEqual(self.counter.file_tempo(0,track,False),(120,.9))
        self.assertEqual(self.reads,[(self.files[0].source.read_stereo,15)])
        self.assertEqual(calls,[(0,0),(0,MAX_READ),(1,MAX_READ)])
        reader=retained_reader(*self.files)
        decoder=Decoder()
        self.assertIsNone(reader(decoder,self.track('missing'),0,32))
        self.assertEqual(calls[-2:],[(0,0),(1,0)])
        decoder.cancel()
        with self.assertRaises(DecodeCancelled):reader(decoder,track,12,32)
        self.assertEqual(calls[-1],(0,12))

    def test_long_scans_reuse_pages_but_a_short_loop_retains_its_opening(self):
        from playlist import Decoder
        self.counter.decoder_factory=Decoder
        deck=self.files[0];deck.mode=True;deck.looped=True
        def chunks(decoder,track):
            self.assertEqual(decoder.reuse_tempo,track.frames>=2*MAX_READ)
            first=decoder.tempo_buffer(MAX_READ)
            first[0]=100.
            yield first
            second=decoder.tempo_buffer(track.frames-MAX_READ)
            second[0]=120.
            second[-1]=120.
            yield second
        endings=[]
        def estimate(samples):
            endings.append(samples[-2*RATE])
            return 120.,.9
        self.audio[0].estimate_tempo=estimate
        with patch.object(Decoder,'tempo_chunks',chunks):
            for seconds in (15,16):
                deck.track=self.track(str(seconds))
                deck.track.frames=RATE*seconds
                self.counter.file_tempo(0,deck.track,True)
        self.assertEqual(endings,[100.,0.])

    def test_analysis_keeps_each_slots_pipe_and_priority_when_both_rings_miss(self):
        from playlist import Decoder
        self.counter.decoder_factory=Decoder
        def chunks(decoder,track):
            self.assertIsNone(decoder.tempo_samples(decoder,track,0,track.frames))
            self.reads.append((decoder.pipe_reader,decoder.decoder_nice))
            yield array('f',[120])*track.frames*2
        for i,deck in enumerate(self.files):
            deck.tempo_samples=lambda *args:None
            deck.source=SimpleNamespace(samples_finite=lambda _:True,read_stereo=object(),tempo_read=object())
            deck.mode=True;deck.track=self.track(str(i))
        with patch.object(Decoder,'tempo_chunks',chunks):
            for i,deck in enumerate(self.files):
                self.assertEqual(self.counter.file_tempo(i,deck.track,False),(120,.9))
        self.assertEqual(self.reads,[(deck.source.read_stereo,15) for deck in self.files])

    def test_analysis_stops_between_decoder_blocks_and_closes_pipe(self):
        from playlist import Decoder as NativeDecoder
        owner=self
        class Decoder(NativeDecoder):
            def read(self,*args):owner.fail('Independent seek during paired scan')
            def tempo_chunks(self,track):
                try:
                    owner.reads.append('first')
                    yield array('f',[120])*MAX_READ*2
                    owner.reads.append('second')
                    yield array('f',[120])*MAX_READ*2
                finally:owner.reads.append('closed')
        self.counter.decoder_factory=Decoder
        d=self.files[0];d.mode=True;d.track=self.track();d.track.frames=2*MAX_READ
        with patch.object(self.counter,'wait_for_budget',side_effect=[True,True,False]):
            self.assertEqual(self.counter.file_tempo(0,d.track,False),(None,0))
        self.assertEqual(self.reads,['first','closed'])
        self.assertFalse(self.counter.cache)
        self.reads.clear()
        self.assertEqual(self.counter.file_tempo(0,d.track,False),(120,.9))
        self.assertEqual(self.reads,['first','second','closed'])

    def test_short_loop_preview_requires_direct_consensus_and_full_budget_to_finish(self):
        for frames,direct,rival,show in ((RATE*12+1,True,0,True),(480,True,0,True),
                                         (RATE*4,True,.99,False),(RATE*4,False,0,False)):
            with self.subTest(frames=frames,direct=direct,rival=rival):
                self.counter.cache.clear()
                deck=self.files[0];deck.mode=deck.looped=True;deck.track=self.track()
                deck.track.frames=frames
                key=self.counter.file_key(deck.track,True)
                rows=[(120,.9,1.)]
                if rival:rows.append((60,.9,rival))
                native=dict(bpm=120,confidence=.9,ambiguity=0,bass_support=1,
                            candidates=rows,direct_pulse=direct)
                analyzer=self.audio[1].tempo_analyzer()
                analyzer.model=SimpleNamespace()
                analyzer.native_result=lambda:native
                allowed=[]
                def admit(index,identity,preview=False):
                    self.assertEqual(identity,key)
                    if not preview:
                        self.assertEqual(len(analyzer.samples),RATE*16*2)
                        self.assertEqual(self.counter.partial.get(key),(120,.9) if show else None)
                        self.assertNotIn(key,self.counter.cache)
                        allowed.append(True)
                    return True
                def finish(value):
                    self.assertIs(value,native)
                    self.assertEqual(allowed,[True])
                    return value
                analyzer.result=finish
                self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
                with patch.object(self.counter,'wait_for_budget',side_effect=admit):
                    result=self.counter.file_tempo(0,deck.track,True)
                self.assertEqual(result,(None,0) if rival else (120,.9))
                self.assertEqual(self.counter.cache[key],result)
                self.assertFalse(self.counter.partial)

    def test_single_pass_preview_keeps_exact_length_and_rejects_rivals(self):
        for frames,bass,rival,show in ((RATE*4,.8,0,True),(RATE*15+7,.9,0,True),
                                       (RATE*8,.79,0,False),(RATE*12,1,.99,False)):
            with self.subTest(frames=frames,bass=bass,rival=rival):
                self.counter.cache.clear()
                deck=self.files[0];deck.mode=True;deck.track=self.track()
                deck.track.frames=frames
                key=self.counter.file_key(deck.track,False)
                native=dict(bpm=120,confidence=.9,ambiguity=.1,bass_support=bass,
                            candidates=[(120,.9,1.),(60,.9,rival)],direct_pulse=False)
                analyzer=self.audio[1].tempo_analyzer()
                analyzer.model=SimpleNamespace()
                analyzer.native_result=lambda:native
                self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
                checks=[]
                def admit(index,identity,preview=False):
                    checks.append(preview)
                    if not preview:
                        self.assertEqual(len(analyzer.samples),frames*2)
                        self.assertEqual(self.counter.partial.get(key),(120,.9) if show else None)
                        self.assertNotIn(key,self.counter.cache)
                    return True
                def finish(value):
                    self.assertIs(value,native)
                    self.assertFalse(checks[-1])
                    return value
                analyzer.result=finish
                with patch.object(self.counter,'wait_for_budget',side_effect=admit):
                    result=self.counter.file_tempo(0,deck.track,False)
                self.assertTrue(checks[0]);self.assertFalse(checks[-1])
                self.assertEqual(result,(None,0) if rival else (120,.9))
                self.assertEqual(self.counter.cache[key],result)
                self.assertFalse(self.counter.partial)

    def test_worker_admits_single_pass_preview_before_full_cooldown(self):
        # Exercise the outer job gate as well as the analyzer. Stop at
        # the first wait for the full budget and inspect the visible BPM.
        for frames,eligible in ((4*RATE-1,False),(4*RATE,True),(16*RATE-1,True)):
            with self.subTest(frames=frames):
                counter=self.counter
                counter.stop.clear()
                self.reads.clear()
                deck=self.files[0];deck.mode=True;deck.track=self.track()
                deck.track.frames=frames
                key=counter.file_key(deck.track,False)
                counter.jobs[0]=(key,deck.track,False)
                counter.wake[0].set()
                self.controllers[0].file_info=dict(mode=True,phase='READY',loading=False,
                    first=0,position=0,end=frames,frames=frames,repeat='OFF')
                self.controllers[1].file_info=dict(mode=False,phase='READY',loading=False)
                counter.budget=SimpleNamespace(available=lambda:False,preview_available=lambda:True)
                analyzer=self.audio[1].tempo_analyzer()
                analyzer.model=SimpleNamespace()
                analyzer.native_result=lambda:dict(bpm=120,confidence=.9,ambiguity=.1,
                    bass_support=.9,candidates=[(120,.9,1.)],direct_pulse=True)
                analyzer.result=lambda *_:self.fail('inference during a preview gap')
                self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
                def pause(_):
                    counter.stop.set()
                    self.assertEqual(len(analyzer.samples),frames*2 if eligible else 0)
                    self.assertEqual(counter.partial.get(key),(120,.9) if eligible else None)
                    self.assertNotIn(key,counter.cache)
                    return True
                with patch.object(counter.stop,'wait',side_effect=pause) as wait:
                    counter.run_files(0)
                wait.assert_called_once()
                self.assertFalse(counter.partial or counter.jobs or counter.active)
                self.assertEqual(bool(self.reads),eligible)

    def test_single_pass_below_four_seconds_bypasses_cache_and_scan_on_both_routes(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track()
        deck.track.frames=RATE*4-1
        self.audio[1].source='other'
        counter=self.counter
        key=counter.file_key(deck.track,False)
        counter.cache[key]=(45.,.44)
        counter.file_workers=[True]
        for cached in (True,False):
            if not cached:counter.cache.clear()
            counter.file_changed(0);counter.refresh_files()
            self.assertEqual(counter.display(),(((None,0),(None,0)),('TOO SHORT','TOO SHORT')))
            counter.sample()
            self.assertEqual(counter.display(),(((None,0),(None,0)),('TOO SHORT','TOO SHORT')))
            self.assertFalse(self.reads or counter.jobs or counter.active)
        deck.looped=True
        counter.file_changed(0);counter.refresh_files()
        self.assertEqual(counter.display()[1],('WAITING','WAITING'))
        self.assertTrue(counter.jobs[0][2])

    def test_loop_preview_rechecks_ownership_during_repeats(self):
        deck=self.files[0];deck.mode=deck.looped=True;deck.track=self.track()
        analyzer=self.audio[0].tempo_analyzer()
        analyzer.model=SimpleNamespace()
        analyzer.native_result=lambda:self.fail('Lost ownership before preview')
        self.audio[0].tempo_analyzer=lambda *,file_frames=None:analyzer
        def admit(index,key,preview=False):
            self.assertTrue(preview)
            if len(analyzer.samples)>RATE:deck.looped=False
            return not self.counter.scan_cancelled(index,key)
        with patch.object(self.counter,'wait_for_budget',side_effect=admit):
            self.assertEqual(self.counter.file_tempo(0,deck.track,True),(None,0))
        self.assertFalse(self.counter.cache or self.counter.partial or self.counter.active)
        self.assertLess(len(analyzer.samples),RATE*16*2)

    def test_only_single_pass_files_have_a_fixed_analysis_length(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track()
        audio=self.audio[0]
        with patch.object(audio,'tempo_analyzer',wraps=audio.tempo_analyzer) as opened:
            for frames,looped in ((RATE*8,False),(RATE*8,True),(RATE*16,False)):
                self.counter.cache.clear()
                deck.track.frames=frames;deck.looped=looped
                self.counter.sample()
                opened.assert_called_once_with(file_frames=None if looped else frames)
                opened.reset_mock()

    def test_short_loop_is_repeated_to_analysis_window(self):
        lengths=[]
        self.files[0].mode=True;self.files[0].looped=True;self.files[0].track=self.track()
        original=self.audio[0].estimate_tempo
        def estimate(samples):lengths.append(len(samples));return original(samples)
        self.audio[0].estimate_tempo=estimate
        self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(lengths,[RATE*16*2])
    def test_file_between_sixteen_and_thirty_two_seconds_checks_its_tail(self):
        starts=[]
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):starts.append(start);return array('f',[128]*count*2)
            def cancel(self):pass
        self.counter.decoder_factory=Decoder
        self.files[0].mode=True;self.files[0].track=self.track();self.files[0].track.frames=RATE*24
        self.assertEqual(self.counter.sample()[0],(128,.9))
        self.assertEqual(starts,[0,RATE*8,RATE*16])
    def test_versioned_cache_ignores_previous_analyzer(self):
        track=self.track();self.files[0].mode=True;self.files[0].track=track
        for old in (('spectral-hypotheses',1,'flux',False,48000,480,1024),('spectral-hypotheses',2,'power-bass/flux',False,48000,480,2048)):
            self.counter.cache[(str(track.path),track.fingerprint,False,old)]=(60,.99)
        self.assertEqual(self.counter.sample()[0],(120,.9));self.assertEqual(len(self.reads),1)
    def test_track_change_cancels_before_next_read_without_caching(self):
        owner=self
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):
                owner.reads.append(start);owner.files[0].track=owner.track('next')
                return array('f',[128])*count*2
            def cancel(self):pass
        self.counter.decoder_factory=Decoder
        self.files[0].mode=True;track=self.track();track.frames=RATE*90;self.files[0].track=track
        self.assertEqual(self.counter.sample()[0],(None,0));self.assertEqual(self.reads,[0])
        self.assertFalse(self.counter.cache)
    def test_broken_file_retries_are_shared_bounded_and_clear_on_success(self):
        track=self.track();counter=self.counter
        for f in self.files:f.mode=True;f.track=track
        calls=[]
        def broken(**kwargs):
            calls.append(now)
            raise MemoryError('optional analyzer unavailable')
        factory=counter.decoder_factory;counter.decoder_factory=broken;counter.clock=lambda:now
        for tick in range(60):
            now=tick*.5
            self.assertEqual(counter.sample(),((None,0),(None,0)))
            self.assertEqual(counter.display()[1],('RETRYING','RETRYING'))
        self.assertEqual(calls,[0,.5,1.5,3.5,7.5,15.5,23.5])
        self.assertFalse(counter.cache or counter.jobs or counter.active or counter.decoders)
        counter.decoder_factory=factory
        self.files[1].track=self.track('fresh',135)
        self.assertEqual(counter.sample(),((None,0),(135,.9)))
        now=31.5
        self.assertEqual(counter.sample(),((120,.9),(135,.9)))
        self.assertFalse(counter.retries)

    def test_failed_scan_replaces_provisional_bpm_without_scheduling_a_retry(self):
        c=self.counter;track=self.track()
        self.files[0].mode=True;self.files[0].track=track
        self.audio[1].source='other'
        key=c.file_key(track,False)
        c.publish_partial(key,(123.,.8));c.refresh_files()
        self.assertEqual(c.values,((123.,.8),)*2)
        c.file_update.clear()
        with patch.object(self.audio[0],'tempo_analyzer',side_effect=OSError):
            c.analyze_file(0,key,track,False)
        self.assertTrue(c.file_update.is_set())
        c.refresh_files()
        self.assertEqual(c.display(),(((None,0),)*2,('RETRYING',)*2))
        self.assertFalse(c.jobs or self.reads)
        c.retire_scans(set())
        self.assertEqual(c.sample(),((120,.9),)*2)
        self.assertEqual(c.display()[1],('',''))

    def test_file_worker_survives_allocation_failure_and_scans_replacement(self):
        import threading,time
        c=self.counter;f=self.files[0];f.mode=True;f.track=self.track()
        worker=threading.Thread(target=c.run_files,args=(0,),daemon=True)
        c.file_workers.append(worker);worker.start()
        try:
            with patch.object(self.audio[0],'tempo_analyzer',side_effect=MemoryError):
                self.assertEqual(c.sample()[0],(None,0))
                deadline=time.monotonic()+2
                while time.monotonic()<deadline:
                    with c.lock:
                        if c.retries and not c.jobs:break
                    time.sleep(.005)
                else:self.fail('Failed scan did not retire')
                self.assertTrue(c.file_update.is_set())
                c.refresh_files()
                self.assertEqual(c.display()[1][0],'RETRYING')
            self.assertTrue(worker.is_alive())
            f.track=self.track('replacement',127)
            c.file_changed(0);c.file_update.clear();c.refresh_files()
            self.assertTrue(c.file_update.wait(2))
            self.assertEqual(c.sample()[0],(127,.9))
        finally:c.close()
        self.assertFalse(worker.is_alive())

    def test_retired_scans_and_cancelled_decoders_leave_no_backoff(self):
        from playlist import DecodeCancelled
        c=self.counter;f=self.files[0];f.mode=True;f.track=self.track()
        with patch.object(self.audio[0],'tempo_analyzer',side_effect=DecodeCancelled()):
            c.sample()
        self.assertFalse(c.retries or c.decoders or c.active)
        with patch.object(self.audio[0],'tempo_analyzer',side_effect=MemoryError):
            for i in range(5):
                f.track=self.track(str(i));c.sample()
                self.assertLessEqual(len(c.retries),2)
        self.assertFalse(c.decoders or c.active or c.partial)
        c.retire_scans(set())
        self.assertFalse(c.retries)
        self.assertEqual(c.sample()[0],(120,.9))

    def test_live_resource_failure_leaves_peer_and_next_poll_working(self):
        for error in (MemoryError,OSError,RuntimeError):
            with patch.object(self.audio[0],'tempo',side_effect=error),patch.object(self.audio[0],'close_tempo',create=True) as close:
                self.assertEqual(self.counter.sample(),((None,0),(90,.8)))
                close.assert_called_once_with()
            self.assertEqual(self.counter.sample(),((90,.8),(90,.8)))

    def test_decoder_failure_does_not_cache_unknown(self):
        def fail(*_):raise ValueError('synthetic decode failure')
        self.files[0].mode=True;self.files[0].track=self.track();self.audio[0].estimate_tempo=fail
        self.assertEqual(self.counter.sample()[0],(None,0));self.assertFalse(self.counter.cache)
    def test_file_worker_does_not_block_live_or_other_file_and_close_cancels(self):
        import threading,time
        entered=[threading.Event(),threading.Event()];cancelled=threading.Event();owner=self
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):
                entered[int(str(track.path))].set();cancelled.wait(3)
                if cancelled.is_set():raise ValueError('cancelled')
                return array('f',[128])*count*2
            def cancel(self):cancelled.set()
        for i in range(2):self.files[i].mode=True;self.files[i].track=self.track(str(i));self.files[i].track.frames=RATE*90
        counter=SourceBeatCounters(self.s,decoder_factory=Decoder)
        try:
            for event in entered:self.assertTrue(event.wait(2))
            self.files[1].mode=False
            start=time.monotonic();self.assertEqual(counter.sample()[1],(90,.8));self.assertLess(time.monotonic()-start,.5)
        finally:counter.close()
        self.assertTrue(cancelled.is_set());self.assertFalse(any(t.is_alive() for t in counter.file_workers))

    def test_playlist_advances_follow_the_audio_head_with_fixed_browser_selection(self):
        import threading
        from file_deck import FileDeck
        from file_timeline import FileTimeline
        tracks=[self.track('a',120),self.track('b',148)]
        for track in tracks:track.name=track.path.name
        timeline=FileTimeline(tracks,repeat='ALL',order='REVERSE')
        head=[timeline.origin];file=object.__new__(FileDeck);file.lock=threading.Lock()
        file.selected=0;file.playlist=timeline;file.queue_job=None
        file.source=SimpleNamespace(status=lambda:SimpleNamespace(mode=True,position=head[0]),samples_finite=lambda _:True)
        self.s.files[0]=file
        for offset,bpm in ((0,148),(tracks[0].frames,120),(tracks[0].frames*2,148)):
            head[0]=timeline.origin+offset
            self.assertEqual(self.counter.sample()[0],(bpm,.9))
            self.assertEqual(file.selected,0)
        self.assertEqual(self.reads,[Path('b'),Path('a')])

    def test_no_reading_explains_wait_scan_and_completed_scan_on_both_routes(self):
        deck=self.files[0];deck.mode=True;deck.track=self.track()
        self.audio[1].source='other'
        c=self.counter;c.file_workers=[True]
        key=c.file_key(deck.track,False)
        c.sample()
        self.assertEqual(c.display()[1],('WAITING',)*2)
        c.active[0]=key
        c.sample()
        self.assertEqual(c.display()[1],('SCANNING',)*2)
        c.remember(key,(None,0));c.refresh_files()
        self.assertEqual(c.display()[1],('NO ESTIMATE',)*2)
        c.remember(key,(120,.9));c.refresh_files()
        self.assertEqual(c.display(),(c.values,('','')))
        self.controllers[0].beats=False;c.sample()
        self.assertEqual(c.display()[1],('',''))

    def test_stalled_capture_cannot_refresh_an_established_bpm_forever(self):
        now=[0.];count=[0]
        self.counter.clock=lambda:now[0]
        self.audio[0].status=lambda:SimpleNamespace(captured=count[0])
        for i in range(9):now[0]=i*.5;count[0]=i*24000;self.counter.sample()
        self.assertTrue(self.counter.trackers[0].locked)
        now[0]=15.;self.assertEqual(self.counter.sample()[0][0],90)
        now[0]=35.;self.assertIsNone(self.counter.sample()[0][0])
        self.assertEqual(self.counter.display()[1][0],'CHECK INPUT')
        now[0]=36.;count[0]+=48000;self.assertEqual(self.counter.sample()[0][0],90)
        self.assertEqual(self.counter.display()[1][0],'')

    def test_native_candidate_tracking_resets_on_capture_epoch_and_expires_a_stall(self):
        now=[0.];count=[0];self.counter.clock=lambda:now[0]
        self.audio[0].status=lambda:SimpleNamespace(captured=count[0])
        self.audio[0].tempo_evidence=dict(candidates=[(90,.8,1.2),(180,.7,.4)])
        self.audio[0].tempo_epoch=0
        for i in range(17):now[0]=i*.5;count[0]=i*24000;self.counter.sample()
        self.assertTrue(self.counter.trackers[0].locked)
        now[0]=45.;self.assertIsNone(self.counter.sample()[0][0])
        for i in range(17):now[0]=46+i*.5;count[0]+=24000;self.counter.sample()
        self.assertTrue(self.counter.trackers[0].locked)
        self.audio[0].tempo_epoch=1;now[0]+=.5;count[0]+=24000
        self.assertIsNone(self.counter.sample()[0][0]);self.assertFalse(self.counter.trackers[0].locked)

    def test_capture_stall_discards_once_and_resume_cannot_reuse_old_epoch(self):
        now=[0.];count=[0];discarded=[];audio=self.audio[0]
        self.counter.clock=lambda:now[0];audio.status=lambda:SimpleNamespace(captured=count[0])
        audio.tempo_epoch=0;audio.tempo_evidence=dict(candidates=[(90,.8,1.2),(180,.7,.4)])
        def discard():discarded.append(now[0]);audio.tempo_epoch+=1
        audio.discard_tempo=discard
        for i in range(17):now[0]=i*.5;count[0]=i*24000;self.counter.sample()
        self.assertTrue(self.counter.trackers[0].locked)
        for second in (10,11,12):now[0]=second;self.assertAlmostEqual(self.counter.sample()[0][0],90)
        self.assertEqual(len(discarded),1)
        now[0]=12.5;count[0]+=24000
        self.assertIsNone(self.counter.sample()[0][0]);self.assertFalse(self.counter.trackers[0].locked)



    def test_waiting_scan_keeps_slot_when_track_moves_to_peer(self):
        import threading
        c=self.counter
        waiting=threading.Event()
        c.output_ready=lambda:waiting.set() or False
        original=self.track('shared')
        for d in self.files:d.mode=True;d.track=original
        worker=threading.Thread(target=c.run_files,args=(0,))
        c.file_workers=[worker]
        worker.start()
        try:
            c.file_tempo(0,original,False)
            self.assertTrue(waiting.wait(2))
            self.files[0].track=self.track('next')
            c.file_changed(0);c.refresh_files()
            c.file_tempo(1,original,False)
            with c.lock:
                self.assertEqual({i:j[1].path for i,j in c.jobs.items()},{0:Path('shared'),1:Path('next')})
            self.assertFalse(self.reads)
        finally:c.close()

    def test_waiting_scan_does_not_remove_replacement_on_cancel(self):
        import threading
        c=self.counter
        waiting=threading.Event();resume=threading.Event();done=threading.Event()
        def ready():
            waiting.set()
            return resume.wait(2)
        c.output_ready=ready
        c.save_cache=done.set
        d=self.files[0];d.mode=True;d.track=self.track('old')
        worker=threading.Thread(target=c.run_files,args=(0,))
        c.file_workers=[worker]
        worker.start()
        try:
            c.file_tempo(0,d.track,False)
            self.assertTrue(waiting.wait(2))
            d.track=self.track('next')
            c.file_changed(0);c.refresh_files()
            resume.set()
            self.assertTrue(done.wait(2))
            self.assertEqual(self.reads,[Path('next')])
            self.assertEqual(c.file_tempo(0,d.track,False),(120,.9))
        finally:
            resume.set();c.close()

    def test_file_scan_waits_for_output_progress_before_creating_decoder(self):
        import threading
        entered=threading.Event();output=SimpleNamespace(frames=0)
        self.s.audio.status=lambda:SimpleNamespace(stream=[output])
        self.files[0].mode=True;self.files[0].track=self.track()
        class Decoder:
            def __init__(self,**kwargs):entered.set()
            def read(self,track,start,count):return array('f',[track.bpm]*count*2)
            def cancel(self):pass
        counter=SourceBeatCounters(self.s,decoder_factory=Decoder)
        try:
            self.assertFalse(entered.wait(.15))
            output.frames=RATE
            self.assertTrue(entered.wait(2))
        finally:counter.close()

    def test_queued_file_scan_can_cancel_and_close_before_output_starts(self):
        import threading,time
        entered=threading.Event()
        self.s.audio.status=lambda:SimpleNamespace(stream=[SimpleNamespace(frames=0)])
        self.files[0].mode=True;self.files[0].track=self.track()
        class Decoder:
            def __init__(self,**kwargs):entered.set()
            def cancel(self):pass
        counter=SourceBeatCounters(self.s,decoder_factory=Decoder)
        self.assertFalse(entered.wait(.15));self.files[0].mode=False
        start=time.monotonic();counter.close()
        self.assertLess(time.monotonic()-start,1.)
        self.assertFalse(entered.is_set());self.assertFalse(any(t.is_alive()for t in counter.file_workers))

if __name__=='__main__':unittest.main()
