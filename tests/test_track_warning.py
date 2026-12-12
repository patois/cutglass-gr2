# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from track_warning import track_warning
from controls import Controls
from geometry import SETTINGS_PAGES,SETTINGS_TABS,SETTINGS_CALIBRATE
from test_controls import Audio

class Tests(unittest.TestCase):
    def cue(self,position=48000*54,**values):
        info=dict(mode=True,position=position,track_start=0,track_end=48000*60,has_next=True,loading=False)
        info.update(values.pop('info',{}))
        return track_warning(info,values.pop('enabled',True),values.pop('lead',15),playing=values.pop('playing',True),velocity=values.pop('velocity',1),**values)
    def test_next_countdown_pulses_only_in_the_enabled_forward_window(self):
        cue=self.cue(now=.2);self.assertEqual((cue['tag'],cue['text']),('NEXT','0:06'));self.assertTrue(cue['pulse'])
        self.assertFalse(self.cue(now=.7)['pulse']);self.assertTrue(self.cue(now=.7)['warning'])
        self.assertFalse(self.cue(48000*44)['warning']);self.assertTrue(self.cue(48000*45)['warning'])
        self.assertIsNone(self.cue(enabled=False));self.assertIsNone(self.cue(info=dict(mode=False)))
    def test_hold_reverse_stop_and_cache_miss_keep_readout_without_flashing(self):
        for options in (dict(held=True),dict(velocity=-1),dict(velocity=0),dict(playing=False),dict(info=dict(loading=True))):
            cue=self.cue(now=.2,**options);self.assertFalse(cue['warning']);self.assertEqual(cue['text'],'0:06')
        self.assertEqual(self.cue(48000*53,velocity=-1)['text'],'0:07')
    def test_final_sample_reaches_zero_and_next_track_uses_new_boundary(self):
        cue=self.cue(48000*60-2,velocity=0,info=dict(has_next=False));self.assertEqual((cue['tag'],cue['text']),('END','0:00'));self.assertTrue(cue['warning'])
        self.assertFalse(self.cue(48000*60-1,playing=False,velocity=0,info=dict(has_next=False))['warning'])
        cue=self.cue(48000*60,info=dict(track_start=48000*60,track_end=48000*150,has_next=False))
        self.assertEqual((cue['tag'],cue['text']),('END','1:30'));self.assertFalse(cue['warning'])
        self.assertEqual(self.cue(0,info=dict(track_end=48000*5400))['text'],'1H30')
        self.assertIsNone(self.cue(info=dict(track_end=0)));self.assertIsNone(self.cue(float('nan')))
    def test_settings_are_bounded_discrete_and_numeric_push_preserves_pitch(self):
        a=Audio();c=Controls(a,lambda _:None);c.change_view(2);c.focus='warning_lead';c.set('pitch',.025);c.focus='warning_lead'
        c.turn('OP',-10,10);self.assertEqual(c.values['warning_lead'],25)
        c.shift=True;c.turn('OP',1,11);self.assertEqual(c.values['warning_lead'],24.5)
        c.set('warning_lead',999);self.assertEqual(c.values['warning_lead'],120)
        c.set('warning_lead',-10);self.assertEqual(c.values['warning_lead'],1)
        c.shift=False;c.button('OP_PUSH',True);c.button('OP_PUSH',False);self.assertEqual(c.values['pitch'],.025)
        c.setting('end_warning');self.assertFalse(c.end_warning)
        c.restore(dict(end_warning=False,values=dict(warning_lead=30)));self.assertFalse(c.end_warning);self.assertEqual(c.values['warning_lead'],30)
        self.assertEqual(SETTINGS_PAGES[-1],'FILES');self.assertEqual(len(SETTINGS_TABS),7)
        for x,y,w,h in SETTINGS_TABS:self.assertLessEqual(y+h,SETTINGS_CALIBRATE[1])

if __name__=='__main__':unittest.main()
