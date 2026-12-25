# SPDX-License-Identifier: MIT
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from frame_profile import FrameProfile

class Tests(unittest.TestCase):
    def test_cpu_and_collection_deltas_and_callback_lifetime(self):
        import gc
        from unittest.mock import patch
        from frame_profile import RuntimeProfile
        profile=RuntimeProfile();stages={}
        profile.start()
        try:self.assertIn(profile.collection,gc.callbacks)
        finally:profile.close()
        self.assertNotIn(profile.collection,gc.callbacks)
        with patch('frame_profile.time.thread_time',side_effect=[1.,1.005,1.007]), \
             patch('frame_profile.time.perf_counter',side_effect=[2.,2.001,3.,3.002]):
            profile.sample(stages)
            for _ in range(2):
                profile.collection('start',{})
                profile.collection('stop',{})
            profile.sample(stages)
            self.assertAlmostEqual(stages['display_cpu_ms'],5.)
            self.assertAlmostEqual(stages['gc_ms'],3.)
            profile.sample(stages)
            self.assertAlmostEqual(stages['display_cpu_ms'],2.)
            self.assertEqual(stages['gc_ms'],0.)

    def test_input_profile_samples_only_new_completed_batches(self):
        from frame_profile import InputProfile
        profile=InputProfile();stages={}
        profile.add(.004,.001,.002,.001,.0005,.0001,.0003,1)
        profile.add(.008,.003,.001,.002,.0015,.0009,.0017,8)
        profile.sample(stages)
        self.assertEqual(stages,dict(input_dispatch_ms=12,input_cpu_ms=4,input_lock_ms=3,input_lights_ms=3,
                                     input_read_ms=2,input_decode_ms=1,input_handlers_ms=2))
        self.assertEqual((profile.polls,profile.messages),(2,9))
        profile.sample(stages)
        self.assertFalse(any(stages.values()))
        self.assertEqual((profile.polls,profile.messages),(0,0))
        profile.add(.002,.0005,.001,0.,0.,0.,0.,0)
        profile.sample(stages)
        self.assertAlmostEqual(stages['input_cpu_ms'],.5)
        self.assertEqual(stages['input_lights_ms'],0.)

    def test_distributions_count_periodic_work_and_bound_history(self):
        p=FrameProfile(100)
        self.assertEqual(p.summary(),{})
        for i in range(101):
            p.add(.04 if i==100 else .016,.004,.010,dict(report_ms=8 if i==100 else 0,cache_hits=i))
        s=p.summary()
        self.assertEqual(s['frame_samples'],100)
        self.assertEqual(s['frames_over_20ms'],1)
        self.assertEqual(s['frames_over_33ms'],1)
        self.assertEqual(s['p95_frame_ms'],16)
        self.assertEqual(s['p99_frame_ms'],16)
        self.assertEqual(s['max_frame_ms'],40)
        self.assertEqual(s['stage_ms']['report_ms']['maximum'],8)
        self.assertAlmostEqual(s['stage_ms']['report_ms']['mean'],.08)
        self.assertNotIn('cache_hits',s['stage_ms'])
        self.assertAlmostEqual(s['fps'],100/1.624)

    def test_writer_window_and_cumulative_counts_survive_wrap(self):
        p=FrameProfile(2)
        for t in (.018,.04,.022):p.add(t,.01,.002,{})
        old=p.snapshot()
        for _ in range(5):p.add(.016,.01,.002,{})
        self.assertEqual(old.summary()['total_frames'],3)
        self.assertEqual(old.summary()['frames_over_20ms'],2)
        self.assertEqual(p.summary()['frames_over_20ms'],0)
        self.assertEqual(p.summary()['total_over_20ms'],2)
        self.assertEqual(p.summary()['total_over_33ms'],1)
    def test_samples_are_detached_and_missing_stages_are_zero(self):
        p=FrameProfile();stage=dict(surface_prepare_ms=1)
        p.add(.016,.004,.010,stage);stage['surface_prepare_ms']=99
        p.add(.018,.006,.010,{})
        self.assertEqual(p.summary()['stage_ms']['surface_prepare_ms']['maximum'],1)
        self.assertEqual(p.summary()['stage_ms']['surface_prepare_ms']['mean'],.5)

class SlowTraceTests(unittest.TestCase):
    def test_only_slow_frames_copy_context_and_keep_a_bounded_history(self):
        from frame_profile import SlowFrameTrace
        trace=SlowFrameTrace(capacity=2);calls=[];context={'files':[{'phase':'publish'}]};stages={'poll_ms':3,'cache_hits':99}
        def snapshot():calls.append(1);return context
        self.assertFalse(trace.record(.025,.01,.01,stages,snapshot,1))
        self.assertFalse(calls);self.assertIsNone(trace.take())
        self.assertTrue(trace.record(.026,.01,.01,stages,snapshot,2))
        context['files'][0]['phase']='idle';stages['poll_ms']=99
        packet=trace.take();self.assertEqual(packet['events'][0]['context']['files'][0]['phase'],'publish')
        self.assertEqual(packet['events'][0]['stages'],{'poll_ms':3})
        self.assertIsNone(trace.take())
        trace.record(.04,.02,.02,{},snapshot,3);trace.record(.05,.03,.02,{},snapshot,4)
        latest=trace.take();self.assertEqual(latest['total'],3)
        self.assertEqual([r['sequence'] for r in latest['events']],[2,3])
        self.assertEqual(packet['events'][0]['sequence'],1)

    def test_deck_peaks_survive_eviction_without_duplicating_recent_rows(self):
        from frame_profile import SlowFrameTrace
        trace=SlowFrameTrace(capacity=2)
        def add(ms,shot=0,**info):
            trace.record(ms/1000,.01,.01,{'screenshot_ms':shot},lambda:{'panel':0,**info},1)
        add(35,early=True)
        add(33,early=True)
        first=trace.take()
        self.assertEqual(first['peak_sequences'],{'first_minute':1})
        self.assertEqual(first['archived_peaks'],[])
        add(31)
        add(40,contacts=1,early=True)
        add(34)
        add(60,panel=2)
        add(55,transition=True)
        add(50,saver=True)
        add(70,shot=35)
        packet=trace.take()
        self.assertEqual(packet['peak_sequences'],{'first_minute':1,'later':5,'contact':4})
        self.assertEqual({e['group']:e['sequence'] for e in packet['archived_peaks']},packet['peak_sequences'])
        self.assertEqual([e['sequence'] for e in packet['events']],[8,9])
        add(55,contacts=1)
        self.assertEqual(len(trace.take()['archived_peaks']),2)
        self.assertEqual(packet['peak_sequences']['contact'],4)
        self.assertEqual(first['peak_sequences'],{'first_minute':1})

    def test_pacing_corrects_oversleep_and_rebases_after_stalls(self):
        from frame_profile import FramePacer
        pacer=FramePacer()
        start=10.
        for _ in range(600):
            now=start+.005
            start=now+pacer.delay(start,now)+.001
        self.assertAlmostEqual(start,20.001)
        self.assertEqual(pacer.delay(start,start+.040),0)
        self.assertAlmostEqual(pacer.delay(start+.040,start+.043),1/60-.003)
        self.assertAlmostEqual(pacer.delay(40.,40.005),1/60-.005)
