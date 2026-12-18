# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls,EncoderDetents,DETENT_ANCHORS
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def make(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        return cs,SessionControls(cs)
    def test_two_click_hold_pause_reversal_and_external_changes(self):
        for fine in (False,True):
            c=Controls(Audio(),lambda _:None);c.shift=fine
            c.set('pitch',-.00001)
            c.turn('TOP1',1,10);self.assertEqual(c.values['pitch'],0)
            for stamp in (10.1,10.2):
                c.turn('TOP1',1,stamp);self.assertEqual(c.values['pitch'],0)
            c.turn('TOP1',1,10.3);self.assertGreater(c.values['pitch'],0)
            for reverse,pause in ((False,True),(True,False)):
                c.set('pitch',-.00001);c.turn('TOP1',1,20)
                c.turn('TOP1',-1 if reverse else 1,21 if pause else 20.1)
                self.assertLess(c.values['pitch'],0) if reverse else self.assertGreater(c.values['pitch'],0)
            # A touch/reset at exactly the held anchor must also release it.
            c.set('pitch',-.00001);c.turn('TOP1',1,30);c.set('pitch',0)
            c.turn('TOP1',1,30.1);self.assertGreater(c.values['pitch'],0)
    def test_all_approved_interior_anchors_both_directions_normal_and_fine(self):
        for key,anchors in DETENT_ANCHORS.items():
            for fine in (False,True):
                for sign in (-1,1):
                    c=Controls(Audio(),lambda _:None);c.shift=fine;c.view=2
                    if key=='pan_y':c.geometry.pan_y=sign*.00001
                    elif key=='pan_x':c.geometry.pan_x=sign*.00001
                    else:c.set(key,anchors[0]+sign*(.5 if key=='warning_lead' else .00001))
                    get=lambda: c.camera_pan(key) if key in ('pan_x','pan_y') else c.values[key]
                    for stamp in (10,10.1,10.2):
                        c.edit_setting('OP',key,-sign,stamp)
                        self.assertEqual(get(),anchors[0],(key,fine,sign,stamp))
                    c.edit_setting('OP',key,-sign,10.3)
                    self.assertLess(sign*(get()-anchors[0]),0,(key,fine,sign))
    def test_grouped_and_fractional_events_and_independent_encoders(self):
        def adjust(d,token,current,delta,stamp):return d.adjust(token,token,current,delta,.1,(0,),stamp,(-1,1))
        grouped=EncoderDetents();split=EncoderDetents()
        a=adjust(grouped,'a',-.05,4,10);b=-.05
        for _ in range(4):b=adjust(split,'a',b,1,10)
        self.assertAlmostEqual(a,b);self.assertAlmostEqual(a,.1)
        d=EncoderDetents();a=adjust(d,'a',-.05,1,10)
        b=adjust(d,'b',-.05,1,10)
        self.assertEqual(a,b)
        for _ in range(4):a=adjust(d,'a',a,.5,10.1)
        self.assertEqual(a,0);a=adjust(d,'a',a,.5,10.2);self.assertAlmostEqual(a,.05)
        b=adjust(d,'b',b,1,10.2);self.assertEqual(b,0)
    def test_target_switches_and_input_loss_cancel_hold(self):
        c=Controls(Audio(),lambda _:None);c.view=2;c.set('eq_mid',-.001)
        c.edit_setting('OP','eq_mid',1,10)
        c.edit_setting('OP','cue_source',1,10.1)
        c.edit_setting('OP','eq_mid',1,10.2);self.assertGreater(c.values['eq_mid'],0)
        for reset in (c.reset_input,lambda:c.change_view(0)):
            c.set('pitch',-.00001);c.turn('TOP1',1,20);reset()
            c.turn('TOP1',1,20.1);self.assertGreater(c.values['pitch'],0)
    def test_camera_menu_and_performance_share_parameter_hold(self):
        cs,r=self.make();a,b=cs
        for family in ('SINGLE','TWO DECKS'):
            a.camera_family=family;r.choose_view(2 if family=='TWO DECKS' else 0)
            a.encoder_bank='UTILITY';a.set('pan_x',-.001)
            a.turn('RIGHT3',1,10);self.assertEqual(a.camera_pan('pan_x'),0)
            # Same target edited through its explicit Settings camera entry.
            for stamp in (10.1,10.2):
                a.edit_setting('OP','camera_d1_pan_x',1,stamp)
                self.assertEqual(a.camera_pan('pan_x'),0)
            a.edit_setting('OP','camera_d1_pan_x',1,10.3)
            self.assertGreater(a.camera_pan('pan_x'),0)
            self.assertEqual(b.camera_pan('pan_x'),0)
    def test_dj_eq_both_decks_and_last_setting_shortcut(self):
        cs,r=self.make()
        for number in range(1,9):
            key=('eq_high','eq_mid','eq_low','eq_trim')[(number-1)//2];c=cs[(number-1)%2]
            anchor=DETENT_ANCHORS[key][0];c.set(key,anchor-.001)
            for stamp in (10,10.1,10.2):
                r.message(dict(type='panel',event=['turn','RIGHT'+str(number),1],timestamp=stamp))
                self.assertEqual(c.values[key],anchor)
            r.message(dict(type='panel',event=['turn','RIGHT'+str(number),1],timestamp=10.3))
            self.assertGreater(c.values[key],anchor)
        from last_setting import adjust
        c=cs[0];c.set('input_gain',.999);c.settings_hold_target=dict(key='input_gain',deck=0,camera_family='SINGLE')
        for stamp in (20,20.1,20.2):
            adjust(c,1,stamp);self.assertEqual(c.values['input_gain'],1)
        adjust(c,1,20.3);self.assertGreater(c.values['input_gain'],1)
    def test_explicit_camera_deck_switch_clears_previous_target_hold(self):
        cs,r=self.make();a,b=cs;a.camera_family='SINGLE'
        a.set('camera_d1_pan_x',-.001);a.set('camera_d2_pan_x',-.001)
        a.edit_setting('OP','camera_d1_pan_x',1,10)
        a.edit_setting('OP','camera_d2_pan_x',1,10.1)
        a.edit_setting('OP','camera_d1_pan_x',1,10.2)
        self.assertGreater(a.geometry.pan_x,0);self.assertEqual(b.geometry.pan_x,0)
    def test_touch_edit_only_clears_the_edited_parameter_hold(self):
        cs,r=self.make();a,b=cs
        a.set('pitch',-.00001);a.turn('TOP1',1,10)
        a.set('eq_high',-.001);a.edit_setting('RIGHT1','eq_high',1,10.01)
        a.set('camera_d2_pan_x',40)
        a.turn('TOP1',1,10.1);self.assertEqual(a.values['pitch'],0)
        a.set('eq_high',0);a.edit_setting('RIGHT1','eq_high',1,10.11)
        self.assertGreater(a.values['eq_high'],0)
    def test_slip_has_no_hold_and_endpoints_move_away_immediately(self):
        c=Controls(Audio(),lambda _:None)
        for fine in (False,True):
            c.shift=fine;c.set('slip',.1599);c.edit_setting('OP','slip',1,10)
            self.assertGreater(c.values['slip'],.16)
            c.set('level',1);c.turn('TOP5',-1,11);self.assertLess(c.values['level'],1)
        c.set('pitch',0);c.turn('TOP1',1,12);self.assertGreater(c.values['pitch'],0)
