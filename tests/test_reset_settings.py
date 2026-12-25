# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import tempfile
import threading
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls,DEFAULTS
from geometry import Geometry,SETTINGS_KEYS
from session_controls import SessionControls
from session_app import PerformanceSession
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_shift_operator_fine_edits_an_item_without_entering_edit_mode(self):
        c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(12)
        c.settings_index=SETTINGS_KEYS[12].index('mass');c.focus='mass';c.shift=True
        before=c.values['mass'];c.turn('OP',-1,10)
        self.assertAlmostEqual(c.values['mass']-before,.00215)
        self.assertEqual((c.settings_level,c.settings_index),('ITEMS',SETTINGS_KEYS[12].index('mass')))
        c.shift=False;c.turn('OP',-1,11);self.assertEqual(c.focus,'slip')
    def test_reset_confirmation_defaults_to_no_and_cancel_never_resets(self):
        calls=[];c=Controls(Audio(),calls.append);c.change_view(2);c.settings_category(7)
        c.setting('reset_all');self.assertEqual(c.question_kind,'reset');self.assertFalse(c.load_yes)
        c.answer_load(False);self.assertNotIn('reset_all',calls)
        c.setting('reset_all');c.answer_load(True);self.assertEqual(calls.count('reset_all'),1)
    def test_reset_restores_both_controllers_and_keeps_content_objects(self):
        class Deck(Audio):
            output_latency_us=12000
            def __init__(self,source):super().__init__();self.source=source
        class File:
            def __init__(self):self.mode=True;self.selected=3;self.policy=None
            def set_mode(self,value):self.mode=value
            def configure(self,*policy):self.policy=policy
            def select(self,delta):self.selected+=delta
            def snapshot(self):return dict(selected=self.selected,mode=self.mode)
        decks=[Deck('other'),Deck('other')];files=[File(),File()]
        session=PerformanceSession.__new__(PerformanceSession)
        session.controllers=[Controls(a,lambda _:None) for a in decks];session.files=files;session.browsers=[object(),object()]
        def routes(sources,modes):
            for a,source in zip(decks,sources):a.source=source
        session.audio=SimpleNamespace(decks=decks,restore_routes=routes)
        session.router=SessionControls(session.controllers,1,scene_view=2)
        session.router.lights.values=dict(screen_brightness=.3,led_brightness=.2)
        session.save_preferences=lambda:None
        for c in session.controllers:
            c.diagnostics_enabled=False
            c.theme='EMBER';c.values['pitch']=.07;c.geometry=Geometry(size=7,width_mm=180);c.visuals_linked=True
        identities=list(session.controllers);session.reset_settings()
        self.assertEqual(session.controllers,identities);self.assertEqual(session.files,files)
        self.assertEqual((session.router.selected,session.router.scene_view),(0,0))
        for i,c in enumerate(session.controllers):
            self.assertFalse(c.diagnostics_enabled)
            self.assertEqual(c.theme,'SILVER');self.assertEqual(c.geometry,Geometry())
            self.assertEqual(c.values['pitch'],0);self.assertEqual(c.encoder_bank,'DJ EQ')
            self.assertEqual(c.source,('analog','usb')[i]);self.assertEqual(c.output_latency_us,6000)
            self.assertEqual(c.applied_latency_us,12000);self.assertFalse(c.visuals_linked)
            self.assertIs(c.file_deck,files[i]);self.assertFalse(files[i].mode)
            self.assertEqual(files[i].policy[:2],('OFF','FORWARD'));self.assertEqual(files[i].selected,0)
            self.assertEqual(c.values['screen_brightness'],1);self.assertEqual(c.values['led_brightness'],1)
        self.assertEqual(session.controllers[0].values['mix'],0)

if __name__=='__main__':unittest.main()
