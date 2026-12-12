# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from display import Display
from vinyl_colors import VINYLS,VINYL_COLORS
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_material_choices_are_saved_and_individual(self):
        a,b=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls((a,b))
        a.visuals_linked=True
        for name in VINYLS[1:]+VINYLS[:1]:
            a.setting('vinyl_color');r.sync_shared(0)
            self.assertEqual(a.vinyl_color,name);self.assertEqual(b.vinyl_color,'BLACK')
        a.restore(dict(vinyl_color='RUBY'));self.assertEqual(a.vinyl_color,'RUBY')
        a.restore(dict(vinyl_color='invalid'));self.assertEqual(a.vinyl_color,'BLACK')
    def test_material_tint_is_passed_as_vertex_color(self):
        d=Display.__new__(Display);d.renderer=None;d.flush=lambda:None;runs=[]
        def geometry(renderer,texture,vertices,count,indices,length):
            runs.append([(v.r,v.g,v.b,v.a) for v in vertices]);return 0
        d.geometry_text=geometry
        points=((0,0),(10,0),(10,10),(0,10))
        for name,tint in VINYL_COLORS.items():
            if tint is None:continue
            self.assertTrue(d.textured_quad(None,points,tint))
            self.assertEqual(runs[-1],[(*tint,255)]*6)

if __name__=='__main__':unittest.main()
