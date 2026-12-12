# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.audio=[Audio(),Audio()];self.actions=[[],[]]
        self.c=[Controls(a,actions.append) for a,actions in zip(self.audio,self.actions)]
        self.router=SessionControls(self.c)
    def button(self,name,down):self.router.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def touch(self,phase,ident):self.router.message(dict(type='touch_contact',event=[phase,ident,600,300],timestamp=10))
    def switch(self):self.button('WIN',True);self.button('WIN',False)
    def test_independent_held_contacts_survive_switch_and_release(self):
        self.touch('down',1);self.touch('down',2);self.switch()
        for ident in (3,4,5):self.touch('down',ident)
        self.assertEqual(len(self.router.contacts),5)
        self.assertEqual(set(self.c[0].contacts),{1,2});self.assertEqual(set(self.c[1].contacts),{3,4,5})
        self.audio[1].calls.clear();self.touch('up',1)
        self.assertEqual(self.audio[1].calls,[]);self.assertEqual(set(self.c[0].contacts),{2})
        self.touch('cancel',2);self.assertEqual(self.audio[0].calls[-1],(10,0))
        self.assertIn(3,self.c[1].contacts)
        for ident in (3,4,5):self.touch('cancel',ident)
        self.assertEqual(self.audio[1].calls[-1],(10,0))
    def test_press_time_deck_and_modifier_are_retained(self):
        self.button('SHIFT',True);self.button('OP_PUSH',True)
        self.button('SHIFT',False);self.switch();self.button('OP_PUSH',False)
        self.assertIn('file_mode',self.actions[0]);self.assertNotIn('file_mode',self.actions[1])
    def test_cross_deck_transport_chord_and_consumed_releases(self):
        self.button('PLAY',True);self.switch();self.button('PRESET',True)
        for c in self.c:c.audio.calls.clear()
        self.button('PLAY',False);self.button('PRESET',False)
        self.assertFalse(any(self.audio[i].calls for i in range(2)))
        self.assertFalse(any(c.pressed for c in self.c))
        # A consumed chord may omit release events. A fresh press must work.
        self.button('PLAY',True);self.button('PRESET',True)
        self.button('PLAY',True);self.button('PLAY',False)
        self.assertIn((0,True),self.audio[1].calls)
        self.button('PRESET',False)
        self.assertFalse(self.router.button_owners)
    def test_hidden_ui_touch_cannot_commit_and_fader_pickup_is_global(self):
        self.c[0].contacts[7]=('ui',('setting','beats'),(0,0,1024,600),True)
        self.router.contact_owners[7]=0;self.switch()
        self.router.message(dict(type='touch_contact',event=['up',7,600,300],timestamp=10))
        self.assertTrue(self.c[0].beats)
        self.c[1].set('mix',.5)
        self.router.message(dict(type='analog',values={'2':32768}))
        self.router.message(dict(type='analog',values={'2':33000}))
        self.assertEqual(self.c[0].values['mix'],self.c[1].values['mix'])
        self.assertEqual(self.c[0].applied,self.c[1].applied)
        self.assertFalse(self.c[0].pickup)
    def test_shift_win_resets_only_selected_camera_and_loss_cancels_both(self):
        for c in self.c:c.geometry.pan_x=20
        self.button('SHIFT',True);self.button('WIN',True);self.button('WIN',False)
        self.assertEqual(self.router.selected,0);self.assertEqual(self.c[0].geometry.pan_x,0);self.assertEqual(self.c[1].geometry.pan_x,20)
        self.touch('down',1);self.router.select(1);self.touch('down',2);self.router.reset_input()
        self.assertFalse(self.router.contacts);self.assertFalse(self.router.contact_owners)
        self.assertTrue(all(not c.shift and not c.pressed for c in self.c))
    def test_encoder_keeps_source_timestamp_and_affects_selected_deck(self):
        self.switch();self.router.message(dict(type='panel',event=['turn','TOP1',1],timestamp=123.456))
        self.assertEqual(self.c[0].values['pitch'],0);self.assertGreater(self.c[1].values['pitch'],0)
        self.assertEqual(self.c[1].acceleration.history['TOP1'][0],123.456)
if __name__=='__main__':unittest.main()
