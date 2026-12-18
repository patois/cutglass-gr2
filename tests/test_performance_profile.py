# SPDX-License-Identifier: MIT
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
spec=importlib.util.spec_from_file_location('performance_profile',ROOT/'tools/performance-profile.py')
profile_tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(profile_tool)


class Tests(unittest.TestCase):
    def test_scoped_merge_preserves_user_state_and_is_idempotent(self):
        profile=json.loads((ROOT/'profiles/starting-point.json').read_text())
        saved=dict(session_schema=4,global_settings=dict(theme='PAPER',cue_device='chosen',geometry=dict(width_mm=155,height_mm=87)),
                   session_mix=.37,browser_bookmarks=['/media/music'],selected_deck=1,
                   decks=[dict(source=s,playlist_paths=['/media/music/example.wav'],current_track=2,
                               geometry=dict(overview_zoom=.3,pan_x=20),values=dict(custom=9)) for s in ('analog','usb')])
        before=deepcopy(saved);result=profile_tool.prepare(saved,profile)
        self.assertEqual(saved,before)
        self.assertEqual(result['global_settings']['geometry'],saved['global_settings']['geometry'])
        for key in ('session_mix','browser_bookmarks','selected_deck'):self.assertEqual(result[key],saved[key])
        for old,new in zip(saved['decks'],result['decks']):
            for key in ('source','playlist_paths','current_track'):self.assertEqual(new[key],old[key])
            self.assertEqual(new['geometry']['overview_zoom'],.3);self.assertEqual(new['values']['custom'],9)
        self.assertEqual(profile_tool.prepare(result,profile),result)

    def test_profile_roundtrips_through_actual_controller_and_scope(self):
        from controls import Controls
        from geometry import Geometry
        from settings_scope import hydrate
        from test_controls import Audio
        profile=json.loads((ROOT/'profiles/starting-point.json').read_text())
        for _ in range(2):
            c=Controls(Audio(),lambda _:None)
            saved=hydrate(profile['deck'],profile['global_settings'])
            c.geometry=Geometry.from_preferences(saved['geometry']);c.restore(saved)
            self.assertEqual(c.geometry.scratch_response,'STANDARD');self.assertTrue(c.geometry.compensates_zoom)
            self.assertEqual(c.cartridge,'DIGITAL');self.assertTrue(c.tracking)
            self.assertEqual(c.hand_follow,'CURRENT');self.assertFalse(c.scratch_prediction)
            for key,value in profile['deck']['values'].items():self.assertAlmostEqual(c.values[key],value)
            self.assertEqual(c.output_latency_us,6000)

    def test_legacy_or_malformed_settings_are_rejected(self):
        profile=json.loads((ROOT/'profiles/starting-point.json').read_text())
        for saved in ({},dict(session_schema=3),dict(session_schema=4,decks=[{},{}],global_settings=[])):
            with self.assertRaises(ValueError):profile_tool.prepare(saved,profile)
