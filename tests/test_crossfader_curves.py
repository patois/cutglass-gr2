# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from crossfader import FADER_CURVES,crossfade_gains,curve_code,curve_lines,curve_plot_rect
from controls import Controls
from test_controls import Audio
from session_controls import SessionControls

class Tests(unittest.TestCase):
    def test_laws_endpoints_symmetry_and_center(self):
        centers=(1,1,math.sqrt(.5),.5)
        for curve,center in zip(FADER_CURVES,centers):
            self.assertEqual(crossfade_gains(0,curve),(1,0));self.assertEqual(crossfade_gains(1,curve),(0,1))
            for x in (0,.01,.04,.2,.5,.75,.98,1):
                a,b=crossfade_gains(x,curve);ra,rb=crossfade_gains(1-x,curve)
                self.assertAlmostEqual(a,rb);self.assertAlmostEqual(b,ra)
                if curve=='EQUAL POWER':self.assertAlmostEqual(a*a+b*b,1)
                if curve=='LINEAR':self.assertAlmostEqual(a+b,1)
            for value in crossfade_gains(.5,curve):self.assertAlmostEqual(value,center)
    def test_plot_coordinates_are_actual_gain_laws_including_sharp_corners(self):
        for curve in FADER_CURVES:
            for lag in (0,1,5):
                channels=curve_lines(curve,lag,10,20,90,25)
                for channel,points in enumerate(channels):
                    for x,y in points:self.assertAlmostEqual(1-(y-20)/24,crossfade_gains((x-10)/89,curve,lag)[channel])
                if curve=='SHARP':self.assertIn((10+lag/100*89,44),channels[1])
    def test_curve_previews_keep_the_same_plot_aspect_in_every_container(self):
        for width,height in ((300,16),(112,55),(90,39),(94,27),(380,100)):
            x,y,w,h=curve_plot_rect(10,20,width,height)
            self.assertAlmostEqual((w-1)/(h-1),2)
            self.assertGreaterEqual(x-2,10);self.assertGreaterEqual(y-2,20)
            self.assertLessEqual(x+w+2,10+width);self.assertLessEqual(y+h+2,20+height)
    def test_right2_is_discrete_shared_and_saved_names_restore(self):
        a,b=Controls(Audio(),lambda _:None),Controls(Audio(),lambda _:None)
        router=SessionControls([a,b])
        for curve in FADER_CURVES:
            a.restore(dict(fader_curve=curve));router.sync_shared(0)
            self.assertEqual(b.fader_curve,curve);self.assertIn((23,curve_code(curve)),a.audio.calls)
        a.shift=True;a.turn('RIGHT2',1,10);router.sync_shared(0)
        self.assertEqual(a.fader_curve,'BLEND');self.assertEqual(b.fader_curve,'BLEND')
