# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import SETTINGS_KEYS,settings_rows
from settings_ui import HINTS,help_limits,draw_settings_help
from palette import deck_palette
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.clock=patch('controls.time.monotonic',return_value=100);self.now=self.clock.start();self.addCleanup(self.clock.stop)
        self.c=Controls(Audio(),lambda _:None);self.c.change_view(2);self.c.settings_category(1)
    def advance(self,t):
        self.now.return_value=t;return self.c.settings_help_key()
    def test_idle_delay_persists_until_interaction_and_encoder_continues_edit(self):
        c=self.c;c.settings_level='EDIT';c.focus='mass'
        self.assertIsNone(self.advance(100));self.assertIsNone(self.advance(101.9))
        self.assertEqual(self.advance(102),'mass');self.assertEqual(self.advance(10000),'mass')
        old=c.values['mass'];c.turn('OP',-1,10)
        self.assertIsNone(c.settings_help);self.assertGreater(c.values['mass'],old)
        self.assertIsNone(self.advance(10001));self.assertEqual(self.advance(10002),'mass')
    def test_context_switch_requires_fresh_delay_and_categories_never_show(self):
        c=self.c;self.advance(100);self.advance(102)
        c.settings_category(3);self.assertIsNone(self.advance(200))
        self.assertEqual(self.advance(202),'theme')
        c.settings_level='CATEGORIES';self.assertIsNone(self.advance(300));self.assertIsNone(self.advance(999))
    def test_touch_help_does_not_change_setting_and_popup_tap_only_dismisses(self):
        c=self.c;x,y,w,h=dict(settings_rows(1))['pitch_range'];before=c.pitch_range
        p=(x+w-24,y+h-18)
        c.touch(['down',1,*p],10);c.touch(['up',1,*p],10.1)
        self.assertEqual(c.settings_help_key(),'pitch_range');self.assertEqual(c.pitch_range,before)
        c.touch(['down',2,700,400],11);c.touch(['up',2,700,400],11.1)
        self.assertIsNone(c.settings_help);self.assertEqual(c.pitch_range,before)
    def test_suppressed_outside_settings_and_during_held_input(self):
        c=self.c
        for view in (0,3):
            c.change_view(view);self.advance(100);self.assertIsNone(self.advance(999))
        c.change_view(2);c.settings_category(1);c.contacts[1]=('blocked',)
        self.advance(100);self.assertIsNone(self.advance(999))
        c.reset_input();self.assertIsNone(self.advance(999));self.assertEqual(self.advance(1001),'cartridge')
        c.calibrating=True;self.assertIsNone(self.advance(2000))
    def test_every_setting_has_function_and_values_and_popup_renders(self):
        c=self.c
        class Drawing:
            def __init__(self):self.words=[]
            def rect(self,*args):pass
            def text(self,x,y,s,*args):self.words.append(s)
        for page,keys in enumerate(SETTINGS_KEYS):
            for key in keys:
                self.assertTrue(HINTS[key],key);self.assertTrue(help_limits(c,key),key)
                c.settings_category(page);c.focus=key;self.advance(100);self.advance(102)
                d=Drawing();draw_settings_help(d,c,deck_palette(c.theme))
                self.assertTrue(any('CURRENT:' in s for s in d.words),key)
                self.assertTrue(any('VALUES:' in s for s in d.words),key)
    def test_marker_chooser_help_uses_pending_style_and_input_loss_clears(self):
        c=self.c;c.open_marker_picker();self.advance(100)
        self.assertEqual(self.advance(102),'marker_style')
        c.turn('OP',-2,10);self.assertIsNone(c.settings_help)
        self.advance(102);self.assertEqual(self.advance(104),'marker_style')
        c.reset_input();self.assertIsNone(c.settings_help)
