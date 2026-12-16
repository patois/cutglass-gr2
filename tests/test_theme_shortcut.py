# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from palette import THEMES
from session_controls import SessionControls
from test_controls import Audio


class Tests(unittest.TestCase):
    def setUp(self):
        self.cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        self.r=SessionControls(self.cs)
    def button(self,name,down):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def turn(self,delta):self.r.message(dict(type='panel',event=['turn','OP',delta],timestamp=10.1))
    def test_press_shows_current_then_turns_cycle_both_decks_without_opening_settings(self):
        self.button('SETTINGS',True)
        self.assertEqual(self.cs[0].theme,'SILVER');self.assertEqual(self.cs[0].encoder_popup[1],'theme')
        self.turn(-1);self.assertEqual([c.theme for c in self.cs],[THEMES[1]]*2)
        self.turn(1);self.assertEqual([c.theme for c in self.cs],['SILVER']*2)
        self.turn(1);self.assertEqual([c.theme for c in self.cs],[THEMES[-1]]*2)
        self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,0)
        self.assertFalse(self.cs[0].theme_cycle_used)
    def test_normal_press_and_shift_export_retain_press_time_ownership(self):
        self.button('SETTINGS',True);self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,2)
        self.assertIsNone(self.cs[0].encoder_popup)
        self.button('SETTINGS',True);self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,0)
        called=[];self.cs[0].activate=lambda action:called.append(action)
        self.button('SHIFT',True);self.button('SETTINGS',True);self.button('SHIFT',False)
        self.turn(-1);self.assertEqual(self.cs[0].theme,'SILVER')
        self.button('SETTINGS',False);self.assertEqual(called,['SAVE'])
    def test_settings_cursor_and_draft_survive_cycling(self):
        c=self.cs[0];c.change_view(2);c.settings_category(3);c.open_marker_picker();c.marker_picker=3
        context=(c.view,c.settings_page,c.settings_level,c.settings_index,c.focus,c.marker_picker)
        self.button('SETTINGS',True);self.turn(-2);self.button('SETTINGS',False)
        self.assertEqual((c.view,c.settings_page,c.settings_level,c.settings_index,c.focus,c.marker_picker),context)
        self.assertEqual(c.theme,THEMES[2])
    def test_button_owner_survives_focus_change_and_input_loss_cancels(self):
        self.button('SETTINGS',True);self.r.select(1);self.turn(-1);self.button('SETTINGS',False)
        self.assertEqual([c.theme for c in self.cs],[THEMES[1]]*2)
        self.assertEqual([c.view for c in self.cs],[0,0])
        self.button('SETTINGS',True);self.r.reset_input();self.turn(-1);self.button('SETTINGS',False)
        self.assertEqual([c.theme for c in self.cs],[THEMES[1]]*2)
        self.assertEqual(self.cs[1].view,0)
    def test_load_dialog_and_guide_inspection_do_not_cycle(self):
        c=self.cs[0];c.load_question=('fixture',)
        self.button('SETTINGS',True);self.turn(-1)
        self.assertEqual(c.theme,'SILVER')
        self.r.reset_input();c.help=True;c.guide_live=False
        self.button('SETTINGS',True);self.turn(-1);self.button('SETTINGS',False)
        self.assertEqual(c.theme,'SILVER')
    def test_cycling_preserves_audio_and_marker_configuration(self):
        c=self.cs[0];before=dict(c.values);c.audio.calls.clear()
        self.button('SETTINGS',True);self.turn(-3);self.button('SETTINGS',False)
        self.assertEqual(c.values,before);self.assertEqual(c.marker_style,'LINE')
        self.assertFalse(c.audio.calls)

if __name__=='__main__':unittest.main()
