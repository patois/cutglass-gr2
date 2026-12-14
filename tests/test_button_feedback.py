# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.clock=patch('controls.time.monotonic',return_value=100);self.clock.start();self.addCleanup(self.clock.stop)
        self.audio=[Audio(),Audio()];self.c=[Controls(a,lambda _:None) for a in self.audio];self.r=SessionControls(self.c)
    def edge(self,name,down):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def press(self,name):self.edge(name,True);self.edge(name,False)
    def speed(self):
        self.edge('SHIFT',True);self.press('ENV');self.edge('SHIFT',False)
    def popup(self):return self.r.current.button_popup[:2]
    def test_views_speed_pitch_source_and_bank_report_resulting_state(self):
        for name,label in (('FIL','DECK 2'),('MIX','DECK 1+2 / ACTIVE 2'),('WIN','DECK 1')):
            self.press(name);self.assertEqual(self.popup()[1],label)
        self.speed();self.assertEqual(self.popup(),('ENV / SPEED / DECK 1','45.00 RPM'))
        self.speed();self.assertEqual(self.popup()[1],'33.33 RPM')
        self.c[0].set('pitch',.03);self.press('ENV');self.assertEqual(self.popup()[1],'PITCH +0.00%')
        self.c[0].source='usb';self.press('EFX');self.assertEqual(self.popup(),('FX / CAMERA LINK','LINKED / ABSOLUTE'))
        self.press('PEQ');self.assertEqual(self.popup()[1],'UTILITY')
        self.press('PEQ');self.assertEqual(self.popup()[1],'DJ EQ')
        self.press('MAC');self.assertEqual(self.popup(),('MAC / FILES / DECK 1','OPEN' if self.r.current.view==3 else 'CLOSED'))
        self.press('MAC');self.assertEqual(self.popup(),('MAC / FILES / DECK 1','OPEN' if self.r.current.view==3 else 'CLOSED'))
    def test_settings_buttons_clear_prior_messages_without_new_feedback(self):
        for name in ('SETTINGS',):
            self.speed();self.assertIsNotNone(self.r.current.button_popup)
            self.press(name);self.assertEqual(self.r.current.view,2)
            self.assertTrue(all(c.button_popup is None for c in self.c))
            self.press(name);self.assertEqual(self.r.current.view,0)
            self.assertTrue(all(c.button_popup is None for c in self.c))
    def test_delayed_release_reports_press_time_deck(self):
        self.edge('SHIFT',True);self.edge('ENV',True);self.edge('SHIFT',False);self.press('FIL');self.edge('ENV',False)
        self.assertEqual(self.r.selected,1);self.assertEqual(self.c[1].values['rpm'],100/3)
        self.assertEqual(self.popup(),('ENV / SPEED / DECK 1','45.00 RPM'))
    def test_shift_view_feedback_and_guide_inspection_do_not_apply_actions(self):
        self.press('MIX');self.edge('SHIFT',True);self.press('FIL');self.edge('SHIFT',False)
        self.assertEqual(self.popup(),('FIL / FOCUS','DECK 2'));self.assertEqual(self.r.scene_view,2)
        self.edge('SHIFT',True);self.press('MIX');self.edge('SHIFT',False)
        self.assertTrue(self.r.current.help);self.r.current.button_popup=None
        before=self.r.current.values['rpm'];self.speed()
        self.assertEqual(self.r.current.values['rpm'],before);self.assertIsNone(self.r.current.button_popup)
        self.edge('SHIFT',True);self.press('MIX');self.edge('SHIFT',False)
        self.assertFalse(self.r.current.help);self.assertEqual(self.popup(),('SHIFT+MIX / GUIDE','CLOSED'))
    def test_disable_is_shared_clears_feedback_and_preserves_button_actions(self):
        self.speed();self.r.current.setting('button_popups');self.r.sync_shared(0)
        self.assertTrue(all(not c.button_popups and c.button_popup is None for c in self.c))
        self.press('FIL');self.speed()
        self.assertEqual(self.r.selected,1);self.assertEqual(self.c[1].values['rpm'],45)
        self.assertTrue(all(c.button_popup is None for c in self.c))
        self.r.current.setting('button_popups');self.r.sync_shared(1)
        self.speed();self.assertEqual(self.popup()[1],'33.33 RPM')
    def test_suppressed_modal_action_has_no_result_message(self):
        c=self.r.current;c.load_question=('test.wav',);c.button_popup=None
        self.speed();self.assertEqual(c.values['rpm'],100/3);self.assertIsNone(c.button_popup)

if __name__=='__main__':unittest.main()
