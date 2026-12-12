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
    def switch(self):
        name='FIL' if self.router.selected==0 else 'WIN'
        self.button(name,True);self.button(name,False)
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
    def test_visual_scope_copies_camera_and_appearance_without_sound_or_grip_motion(self):
        self.router.select(1);self.touch('down',9);self.router.select(0)
        first,other=self.c;first.geometry.pan_x=40;first.geometry.overview_zoom=.8
        first.theme='EMBER';first.label='NIGHT';first.values['scope_gain']=2;first.monitor_layout='VERTICAL RIGHT'
        other.geometry.size=7;other.geometry.overview_scale=False;other.values['pitch']=-.03
        first.source_to_live=True;self.audio[1].calls.clear()
        first.visuals_linked=True
        self.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=10))
        self.assertTrue(other.visuals_linked);self.assertEqual(other.theme,'EMBER')
        self.assertEqual(other.label,'SEPIA')
        self.assertEqual(other.geometry.pan_x,first.geometry.pan_x)
        self.assertEqual(other.geometry.overview_zoom,.8);self.assertEqual(other.values['scope_gain'],2)
        self.assertEqual(other.monitor_layout,'VERTICAL RIGHT');self.assertIn(9,other.contacts)
        self.assertEqual(other.contacts[9][0],'disk');self.assertIn((22,1),self.audio[1].calls)
        self.assertFalse(any(key in (11,13,10) for key,value in self.audio[1].calls))
        self.assertEqual(other.geometry.size,7);self.assertFalse(other.geometry.overview_scale)
        self.assertEqual(other.values['pitch'],-.03);self.assertFalse(other.source_to_live)
        first.visuals_linked=False;old_pan=other.geometry.pan_x
        self.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=11))
        self.assertFalse(other.visuals_linked);self.assertEqual(other.geometry.pan_x,old_pan)
        self.assertNotEqual(first.geometry.pan_x,old_pan)
    def test_record_label_stays_individual_when_visual_linking_is_enabled(self):
        first,other=self.c;first.label='DUB';other.label='WHITE';first.visuals_linked=True
        self.router.sync_shared(0);first.setting('label');self.router.sync_shared(0)
        self.assertEqual((first.label,other.label),('ACID','WHITE'))
        self.router.select(1);other.label_target=1;other.setting('label');self.router.sync_shared(1)
        self.assertEqual((first.label,other.label),('ACID','NIGHT'))
        other.label_target=2
        from settings_ui import value
        self.assertEqual(value(other,'label'),'MIXED')
        other.setting('label');self.router.sync_shared(1)
        self.assertEqual((first.label,other.label),('WHITE','WHITE'))

    def test_individual_visual_preferences_survive_deck_selection(self):
        first,other=self.c;first.theme='EMBER';other.theme='CLASSIC';first.label='DUB';other.label='WHITE'
        first.values['scope_gain']=2;other.values['scope_gain']=.5
        first.monitor_layout='VERTICAL LEFT';other.monitor_layout='OFF'
        self.switch();self.switch()
        self.assertEqual((first.theme,other.theme),('EMBER','CLASSIC'))
        self.assertEqual((first.label,other.label),('DUB','WHITE'))
        self.assertEqual((first.values['scope_gain'],other.values['scope_gain']),(2,.5))
        self.assertEqual((first.monitor_layout,other.monitor_layout),('VERTICAL LEFT','OFF'))
    def test_record_label_choices_are_discrete_and_restore_safely(self):
        from labels import LABELS
        c=self.c[0];c.change_view(2);c.focus='label';c.label=LABELS[0]
        for expected in (*LABELS[1:],LABELS[0]):
            c.setting('label');self.assertEqual(c.label,expected)
        c.turn('OP',-3,10);self.assertEqual(c.label,LABELS[3])
        c.restore({'label':'WHITE'});self.assertEqual(c.label,'WHITE')
        c.restore({'label':'unknown'});self.assertEqual(c.label,'SEPIA')
        c.restore({'label':None});self.assertEqual(c.label,'SEPIA')
        self.assertFalse(any(key in (11,13) for key,value in self.audio[0].calls))

if __name__=='__main__':unittest.main()
