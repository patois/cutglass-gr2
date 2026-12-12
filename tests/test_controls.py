# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
class Audio:
    def __init__(self):self.calls=[]
    def set(self,k,v):self.calls.append((k,v))
    def drag(self,frames,seconds,velocity):self.calls.append((11,frames));self.interval=seconds
    def status(self):return SimpleNamespace(playing=False,recording=False)
class Tests(unittest.TestCase):
    def setUp(self):self.a=Audio();self.c=Controls(self.a,lambda _:None)
    def test_independent_contacts(self):
        for i in range(5):self.c.touch(['down',i,350+i*10,240])
        self.assertEqual(len(self.c.contacts),5)
        self.c.touch(['up',0,350,240]);self.assertEqual(len(self.c.contacts),4)
        self.assertNotEqual(self.a.calls[-1],(10,0))
        self.c.touch(['move',1,400,240]);self.assertEqual(self.a.calls[-1][0],11)
        for i in range(1,5):self.c.touch(['cancel',i,0,0])
        self.assertEqual(self.a.calls[-1],(10,0))
    def test_recovery_and_fresh_gesture(self):
        self.c.button('PLAY',True);self.c.button('PRESET',True);self.c.button('PLAY',False);self.c.button('PRESET',False)
        self.assertFalse(self.a.calls)
        self.c.button('PLAY',True);self.c.button('PLAY',False);self.assertEqual(self.a.calls[-1],(0,True))
    def test_consumed_chord_without_releases_allows_fresh_play(self):
        self.c.button('PLAY',True);self.c.button('PRESET',True)
        self.c.button('PLAY',True);self.c.button('PLAY',False)
        self.assertEqual(self.a.calls,[(0,True)])
    def test_operator_and_fine(self):
        self.c.turn('OP',-1,1);self.assertGreater(self.c.values['pitch'],0)
        self.c.set('pitch',0);self.c.shift=True;self.c.turn('TOP1',1,2)
        self.assertAlmostEqual(self.c.values['pitch'],.0004)
    def test_slow_fader_accumulates(self):
        def adc(x):self.c.message(dict(type='analog',values={'2':x}))
        adc(32767);adc(32768)
        for v in range(32769,33000):adc(v)
        self.assertGreater(self.c.values['pitch'],.0003)
        self.c.set('pitch',-.08);self.assertTrue(self.c.pickup)
    def test_touch_ramp_uses_source_time(self):
        self.c.touch(['down',1,500,325],10)
        self.c.touch(['move',1,500,335],10.016)
        self.assertAlmostEqual(self.a.interval,.016)
    def test_crossing_spindle_does_not_jump(self):
        self.c.touch(['down',1,500,325],10)
        self.c.touch(['move',1,320,325],10.016)
        self.c.touch(['move',1,140,325],10.032)
        self.assertEqual(self.a.calls[-1],(11,0))
        self.c.touch(['up',1,320,325],10.048)
        self.assertEqual(self.a.calls[-1],(13,0))
    def test_input_loss_cancels(self):
        self.c.touch(['down',1,350,240]);self.c.reset_input();self.assertEqual(self.a.calls[-1],(10,0));self.assertFalse(self.c.contacts)
if __name__=='__main__':unittest.main()
