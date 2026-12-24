# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from control_guide import controls as guide
from session_controls import SessionControls
from settings_ui import value
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.a=[Audio(),Audio()];self.c=[Controls(a,lambda _:None) for a in self.a];self.r=SessionControls(self.c)
    def turn(self,number,delta=1,time=10):self.r.message(dict(type='panel',event=['turn','RIGHT'+str(number),delta],timestamp=time))
    def button(self,name):
        for down in (True,False):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def test_encoder_overlay_visibility_is_saved_visual_state_without_audio_edits(self):
        c,other=self.c
        self.assertTrue(c.encoder_overlay);c.contacts[8]=('disk',None)
        before=list(self.a[0].calls);c.setting('encoder_overlay')
        self.assertFalse(c.encoder_overlay);self.assertEqual(self.a[0].calls,before)
        self.assertEqual(c.contacts[8],('disk',None));self.r.sync_shared(0)
        self.assertFalse(other.encoder_overlay)
        c.visuals_linked=True;self.r.sync_shared(0);self.assertFalse(other.encoder_overlay)
        restored=Controls(Audio(),lambda _:None);restored.restore(dict(encoder_overlay=False,button_popups=False))
        self.assertFalse(restored.encoder_overlay);self.assertFalse(restored.button_popups)
        restored.restore(dict(encoder_overlay='off',button_popups=0))
        self.assertTrue(restored.encoder_overlay);self.assertTrue(restored.button_popups)

    def test_bank_values_fit_and_shift_matches_utility_assignments(self):
        from dj_eq import bank_rows
        c=self.c[0]
        for deck in self.c:deck.values.update(eq_high=-.999999,eq_low=-1,eq_mid=1,eq_trim=1)
        c.eq_type='ISOLATOR'
        def check():
            rows=bank_rows(c)
            for pair in rows:
                for label,value in pair:self.assertLessEqual(len(label)+len(value),14,(label,value))
            return rows
        self.assertEqual(check()[2][0],('D1 LOW','KILL'))
        c.encoder_bank='UTILITY';c.fader_curve='EQUAL POWER';c.cue_source='DECK 2'
        c.values.update(scope_gain=8,scope_time=65536,slip=.35)
        self.assertEqual(check()[0][0],('PHONES','DECK 2'))
        self.assertEqual(check()[2][1],('WINDOW','1365.3MS'))
        c.shift=True
        self.assertEqual(check()[0][0],('UNUSED',''))
        self.assertEqual(check()[1][0][0],'PAN Y')

    def test_default_bank_led_two_column_ownership_and_no_focus_change(self):
        self.assertTrue(self.r.led_state()['PEQ']);self.assertEqual(self.r.current.encoder_bank,'DJ EQ')
        for i,key in enumerate(('eq_high','eq_mid','eq_low','eq_trim')):
            for deck in (0,1):
                before=[dict(c.values) for c in self.c];self.turn(i*2+deck+1)
                self.assertGreater(self.c[deck].values[key],before[deck][key]);self.assertEqual(self.c[1-deck].values,before[1-deck])
                self.assertEqual(self.r.selected,0)
        self.r.select(1);self.turn(1,-1,12);self.assertEqual(self.r.selected,1)
        self.assertEqual(self.c[1].values['eq_high'],.04)
    def test_eq_toggle_restores_utility_shift_and_never_resets_positions(self):
        self.turn(1);positions=[dict(c.values) for c in self.c];self.button('PEQ')
        self.assertFalse(self.r.led_state()['PEQ']);self.assertTrue(all(c.encoder_bank=='UTILITY' for c in self.c))
        self.turn(3);self.assertNotEqual(self.c[0].geometry.pan_x,0)
        self.button('PEQ');self.assertEqual([c.values for c in self.c],positions)
        self.assertTrue(self.r.led_state()['PEQ'])
        self.r.current.shift=True;before=self.c[0].values['eq_high'];self.turn(1,-1,12)
        self.assertAlmostEqual(self.c[0].values['eq_high'],before-.02)
        self.assertEqual(self.c[0].geometry.pan_y,0)
    def test_all_six_bands_fine_adjust_and_snap_exactly_to_zero_from_both_sides(self):
        for kind in ('CLASSIC','ISOLATOR'):
            for c in self.c:c.eq_type=kind
            for fine in (False,True):
                self.r.current.shift=fine
                step=.02 if fine else .04
                for number in range(1,7):
                    deck=(number-1)%2;key=('eq_high','eq_mid','eq_low')[(number-1)//2]
                    for sign in (-1,1):
                        self.c[deck].set(key,sign*.013)
                        self.c[deck].acceleration.history.clear()
                        self.turn(number,-sign,20)
                        self.assertEqual(self.c[deck].values[key],0.0)
                        self.assertEqual(value(self.c[deck],key),'+0.0DB')
                        self.turn(number,-sign,21)
                        self.assertAlmostEqual(self.c[deck].values[key],-sign*step)
        self.r.current.shift=False
    def test_type_is_shared_preserves_positions_and_defaults_classic(self):
        c=self.c[0];self.turn(1,-4);self.turn(4,3)
        positions=[dict(c.values) for c in self.c]
        c.setting('eq_type');self.r.sync_shared(0)
        self.assertTrue(all(c.eq_type=='ISOLATOR' for c in self.c));self.assertEqual([c.values for c in self.c],positions)
        self.assertIn((36,True),self.a[0].calls)
        c.set('eq_high',-1);self.assertEqual(value(c,'eq_high'),'KILL')
        c.setting('eq_type');self.assertEqual(value(c,'eq_high'),'-26.0DB')
        c.restore(dict(eq_type='ISOLATOR',mix_schema=1,values=dict(eq_mid=.7)));self.assertEqual(c.values['eq_mid'],.7)
        self.assertEqual(c.eq_type,'ISOLATOR')
    def test_both_banks_guide_labels_values_and_preview_gate(self):
        items={i.ident:i for i in guide(self.c[0])}
        self.assertEqual([items['RIGHT'+str(i)].label for i in range(1,9)],['D1 HIGH','D2 HIGH','D1 MID','D2 MID','D1 LOW','D2 LOW','D1 TRIM','D2 TRIM'])
        self.assertTrue(all(items['RIGHT'+str(i)].shifted=='FINE' for i in range(1,9)))
        self.c[0].help=True;before=[dict(c.values) for c in self.c];self.turn(2)
        self.assertEqual([c.values for c in self.c],before);self.button('PEQ');self.assertEqual(self.c[0].encoder_bank,'DJ EQ')
        self.c[0].help=False;self.button('PEQ');self.assertEqual({i.ident:i for i in guide(self.c[0])}['RIGHT2'].label,'XFADE CURVE')
    def test_fx_links_visuals_and_operator_retains_confirmation_action(self):
        actions=[];self.c[0].action=actions.append;self.button('EFX')
        self.assertEqual(actions,['geometry']);self.assertTrue(self.c[0].visuals_linked);self.turn(2);self.assertNotIn('input',actions)
        self.r.message(dict(type='panel',event=['button','SHIFT',True]))
        self.r.message(dict(type='panel',event=['turn','OP',-1],timestamp=11));self.assertEqual(actions[-1],'input_manual')
