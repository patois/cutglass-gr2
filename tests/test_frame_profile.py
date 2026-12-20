# SPDX-License-Identifier: MIT
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from frame_profile import FrameProfile

class Tests(unittest.TestCase):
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

    def test_samples_are_detached_and_missing_stages_are_zero(self):
        p=FrameProfile();stage=dict(surface_prepare_ms=1)
        p.add(.016,.004,.010,stage);stage['surface_prepare_ms']=99
        p.add(.018,.006,.010,{})
        self.assertEqual(p.summary()['stage_ms']['surface_prepare_ms']['maximum'],1)
        self.assertEqual(p.summary()['stage_ms']['surface_prepare_ms']['mean'],.5)
