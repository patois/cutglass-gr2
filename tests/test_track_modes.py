# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_timeline import TRACK_MODES,track_mode,track_policy
from controls import Controls
from session_controls import SessionControls
from session_app import PerformanceSession
from settings_ui import value
from test_controls import Audio

class Tests(unittest.TestCase):
    def make(self):
        s=PerformanceSession.__new__(PerformanceSession)
        s.audio=SimpleNamespace(decks=[Audio(),Audio()]);s.files=[SimpleNamespace(configure=Mock()) for _ in range(2)]
        s.controllers=[Controls(a,lambda name,i=i:s.action(i,name)) for i,a in enumerate(s.audio.decks)]
        s.router=SessionControls(s.controllers)
        return s
    def tap(self,r,shift=True):
        r.message(dict(type='panel',event=['button','SHIFT',shift]))
        r.message(dict(type='panel',event=['button','MAC',True]))
        r.message(dict(type='panel',event=['button','SHIFT',False]))
        r.message(dict(type='panel',event=['button','MAC',False]))
    def test_nine_policy_cycle_configures_both_decks_without_changing_transport_or_focus(self):
        s=self.make();r=s.router
        for mode in (*TRACK_MODES[1:],TRACK_MODES[0]):
            self.tap(r)
            self.assertEqual([track_mode(c.repeat,c.order) for c in s.controllers],[mode,mode])
            self.assertEqual(r.selected,0);self.assertEqual(r.current.view,0);self.assertEqual(r.current.focus,'pitch')
            for c,f in zip(s.controllers,s.files):f.configure.assert_called_with(*track_policy(mode),c.shuffle_seed)
            self.assertEqual(r.current.encoder_popup[:2],('SHIFT+MAC','playback_policy'))
    def test_settings_policy_tap_and_encoder_use_all_nine_choices_and_reverse_cycle(self):
        s=self.make();c=s.controllers[0]
        for mode in TRACK_MODES[1:]:
            c.playlist_choice(1);self.assertEqual(value(c,'playback_policy'),mode)
        c.playlist_choice(-1);self.assertEqual(track_mode(c.repeat,c.order),'SINGLE REPEAT / RANDOM')
        c.playlist_choice(-7);self.assertEqual(track_mode(c.repeat,c.order),'FORWARD')
    def test_repeat_and_random_combination_is_directly_readable_and_editable(self):
        s=self.make();c=s.controllers[0];c.repeat='ALL';c.order='RANDOM'
        self.assertEqual(value(c,'playback_policy'),'REPEAT ALL / RANDOM')
        self.tap(s.router);self.assertEqual((c.repeat,c.order),('OFF','FORWARD'))
    def test_modifier_press_ownership_duplicate_down_and_modal_blocking(self):
        s=self.make();r=s.router
        for event in (('SHIFT',True),('MAC',True),('MAC',True),('SHIFT',False),('MAC',False)):
            r.message(dict(type='panel',event=['button',*event]))
        self.assertEqual(r.current.order,'REVERSE');self.assertEqual(s.files[0].configure.call_count,1)
        r.current.load_question=();r.current.question_kind='bookmark_delete'
        self.tap(r);self.assertEqual(r.current.order,'REVERSE');self.assertEqual(s.files[0].configure.call_count,1)
    def test_guide_inspection_does_not_apply_shortcut(self):
        s=self.make();s.router.current.help=True;s.router.current.guide_live=False
        self.tap(s.router);self.assertEqual(s.router.current.order,'FORWARD');s.files[0].configure.assert_not_called()
    def test_guide_explicit_shift_mac_requires_live_controls(self):
        s=self.make();c=s.router.current;c.help=True;c.guide_live=False
        s.router.guide_navigate('MAC',True);self.assertEqual(c.order,'FORWARD');self.assertTrue(c.help)
        c.guide_live=True;s.router.guide_navigate('MAC',True)
        self.assertEqual(c.order,'REVERSE');self.assertFalse(c.help)
    def test_pending_repeat_mode_is_visible_and_all_policies_roundtrip(self):
        s=self.make();c=s.controllers[0];c.repeat='SINGLE';c.order='FORWARD'
        c.file_info.update(repeat='OFF',order='FORWARD',phase='LOADING')
        self.assertEqual(value(c,'playback_policy'),'SINGLE REPEAT / WAIT')
        c.file_info['phase']='ERROR';self.assertEqual(value(c,'playback_policy'),'SINGLE REPEAT / ERROR')
        for mode in TRACK_MODES:self.assertEqual(track_mode(*track_policy(mode)),mode)
        with self.assertRaises(ValueError):track_policy('invalid')
