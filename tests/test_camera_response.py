# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_pan_uses_moderate_screen_steps_with_faster_shifted_axis(self):
        for shifted,key,size in ((False,'pan_x',1024),(True,'pan_y',600)):
            c=Controls(Audio(),lambda _:None);c.shift=shifted;steps=[]
            scale=(c.geometry.px if key=='pan_x' else c.geometry.py)*c.zoom_value
            for i in range(20):
                before=c.camera_pan(key);c.turn('RIGHT3',1,10+i*.008)
                steps.append((c.camera_pan(key)-before)*scale/size)
            self.assertAlmostEqual(steps[0],.0125)
            self.assertLessEqual(max(steps),.025+1e-10)
            self.assertGreater(max(steps),.02)
    def test_zoom_small_steps_accelerate_only_to_a_moderate_ceiling(self):
        c=Controls(Audio(),lambda _:None);c.set('zoom',.5);ratios=[]
        for i in range(20):
            before=c.zoom_value;c.turn('RIGHT4',1,10+i*.008);ratios.append(c.zoom_value/before)
        self.assertAlmostEqual(ratios[0],math.exp(.035))
        self.assertLessEqual(max(ratios),math.exp(.07)+1e-10)
        self.assertGreater(max(ratios),1.06)

if __name__=='__main__':unittest.main()
