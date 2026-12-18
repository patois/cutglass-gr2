# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from file_deck import NativeFileSource,DecodeError
from geometry import settings_rows,settings_keys
from settings_scope import scope
from settings_ui import value,help_default,HINTS
from session_app import normalize_preferences
from test_controls import Audio
import test_settings_scope

class Tests(unittest.TestCase):
    def test_strict_default_restore_global_save_and_operator_edit(self):
        c=Controls(Audio(),lambda _:None)
        self.assertFalse(c.scratch_prediction);self.assertEqual(help_default(c,'scratch_prediction'),'OFF')
        for saved,expected in ((True,True),(False,False),(1,False),('ON',False),(None,False)):
            c.restore(dict(scratch_prediction=saved));self.assertEqual(c.scratch_prediction,expected)
            self.assertEqual([v for k,v in c.audio.calls if k==40][-1],expected)
        s=test_settings_scope.Tests().make();a,b=s.controllers;a.change_view(2);a.settings_category(13)
        x,y,w,h=dict(settings_rows(13,a))['scratch_prediction']
        for phase in ('down','up'):a.touch([phase,1,x+20,y+20],10)
        self.assertTrue(a.scratch_prediction);s.router.sync_shared(0);self.assertTrue(b.scratch_prediction)
        saved=s.preference_value();self.assertTrue(saved['global_settings']['scratch_prediction'])
        self.assertTrue(all('scratch_prediction' not in d for d in saved['decks']))
        for prefs in normalize_preferences(saved)[1]:
            c=Controls(Audio(),lambda _:None);c.restore(prefs);self.assertTrue(c.scratch_prediction)
        a.focus='scratch_prediction';a.settings_index=settings_keys(a).index('scratch_prediction');a.settings_level='EDIT'
        a.turn('OP',1,11);self.assertFalse(a.scratch_prediction)
        a.shift=True;a.turn('OP',-1,12);self.assertTrue(a.scratch_prediction)
        self.assertEqual(scope('scratch_prediction',a),'GLOBAL');self.assertIn('6 ms',HINTS['scratch_prediction'])

    def test_pending_label_tracks_each_grip_and_adding_a_finger_does_not_relatch(self):
        c=Controls(Audio(),lambda _:None)
        point=c.geometry.overview_project(65,0)
        c.touch(['down',1,*point],10);self.assertFalse(c.scratch_prediction_active)
        c.setting('scratch_prediction');self.assertEqual(value(c,'scratch_prediction'),'ON / NEXT GRAB')
        c.touch(['down',2,*point],10.001);self.assertFalse(c.scratch_prediction_active)
        c.touch(['up',1,*point],10.002);self.assertFalse(c.scratch_prediction_active)
        c.touch(['up',2,*point],10.003);self.assertEqual(value(c,'scratch_prediction'),'ON')
        c.touch(['down',3,*point],10.004);self.assertTrue(c.scratch_prediction_active)
        c.setting('scratch_prediction');self.assertEqual(value(c,'scratch_prediction'),'OFF / NEXT GRAB')
        c.reset_input();self.assertFalse(c.contacts)

    def test_unpublished_native_stage_receives_immutable_track_layout_and_failure_discards(self):
        lib=SimpleNamespace(deck_file_stage=Mock(return_value=123),deck_file_stage_window=Mock(return_value=1),deck_file_stage_layout=Mock(return_value=1))
        source=SimpleNamespace(lib=lib,capacity=8192,discard=Mock())
        layout=((0,12000,33000),48000,144000,True,None)
        stage=NativeFileSource.stage(source,144000,70000,layout)
        self.assertEqual(stage,123)
        args=lib.deck_file_stage_layout.call_args.args
        self.assertEqual((args[0],list(args[1]),args[2],args[3]),(123,[0,12000,33000],3,48000))
        source.discard.assert_not_called();lib.deck_file_stage_layout.return_value=0
        with self.assertRaises(DecodeError):NativeFileSource.stage(source,144000,0,layout)
        source.discard.assert_called_once_with(123)

if __name__=='__main__':unittest.main()
