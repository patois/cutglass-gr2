# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from theme_layouts import REFERENCE_LAYOUTS
from controls import Controls
from geometry import Geometry,inside
from session_controls import SessionControls
from deck_scene import geometries,pad_rects,pitch_rect
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_reference_art_uses_one_uniform_scale_and_distinct_deck_bounds(self):
        for theme,pair in REFERENCE_LAYOUTS.items():
            if theme=='TECHNO':self.assertEqual(pair[0],pair[1])
            else:self.assertNotEqual(pair[0],pair[1])
            for record in pair:
                x,y,w,h=record['crop'];left,top,ww,hh=record['box']
                scale=166/record['outer_radius']
                self.assertAlmostEqual(ww/w,hh/h,places=7)
                self.assertAlmostEqual(ww/w,scale,places=7)
                self.assertAlmostEqual(ww/hh,w/h,places=7)
                if theme=='TECHNO':self.assertEqual(record['label_world'],50)
                else:self.assertGreater(record['label_world'],50)
                self.assertLess(record['label_world'],80)

    def test_deck_components_keep_clearance_from_platter_and_each_other(self):
        import math
        for theme,pair in REFERENCE_LAYOUTS.items():
            for side,record in enumerate(pair):
                components=(*record['buttons'],record['slot'])
                for rect in components:
                    x,y,w,h=rect
                    distance=math.hypot(max(x,0,-x-w),max(y,0,-y-h))
                    # Full-size platter/strobe boundary is fixed at 166 mm.
                    self.assertGreater(distance-166,2,(theme,side,rect))
                    if theme=='8BIT':self.assertGreaterEqual(distance-166,4,(side,rect))
                    left,top,ww,hh=record['box']
                    self.assertGreaterEqual(x,left);self.assertLessEqual(x+w,left+ww)
                    self.assertGreaterEqual(y,top);self.assertLessEqual(y+h,top+hh)
                for i,(x,y,w,h) in enumerate(components):
                    for xx,yy,ww,hh in components[i+1:]:
                        gap=max(xx-x-w,x-xx-ww,yy-y-h,y-yy-hh)
                        self.assertGreater(gap,0,(theme,side))

    def test_sugar_uses_one_paired_hardware_column(self):
        a,b=REFERENCE_LAYOUTS['SUGAR']
        for name in ('box','outer_radius','buttons','slot','thumb','label_world'):
            self.assertEqual(a[name],b[name],name)
        for x,y,w,h in a['buttons']:
            self.assertGreaterEqual(x-166,14)
            self.assertLess(x+w,min(r['box'][0]+r['box'][2] for r in (a,b)))
        self.assertNotEqual(a['label_source'],b['label_source'])
        self.assertNotEqual(a['button_sources'],b['button_sources'])

    def test_sugar_spindles_and_case_edges_share_the_same_paired_frame(self):
        a,b=REFERENCE_LAYOUTS['SUGAR']
        self.assertAlmostEqual(a['box'][0]+166,b['box'][0]+166)
        self.assertEqual(tuple(a['center'][i]-a['crop'][i] for i in (0,1)),
                         tuple(b['center'][i]-b['crop'][i] for i in (0,1)))
        self.assertNotEqual(a['material_source_geometry'],(*a['center'],a['outer_radius']))
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        for c in cs:c.theme='SUGAR'
        SessionControls(cs,scene_view=2)
        left,right=geometries(cs,0)
        for point in ((0,0),(-166,0),(166,0),(180,0)):
            x,y=left.overview_project(*point);xx,yy=right.overview_project(*point)
            self.assertAlmostEqual(xx-x,512);self.assertAlmostEqual(yy,y)

    def test_reference_buttons_and_pitch_hit_geometry_for_every_theme_deck_and_size(self):
        for theme,pair in REFERENCE_LAYOUTS.items():
            for size in (7,10,12):
                cs=[Controls(Audio(),lambda _:None,Geometry(size=size)) for _ in range(2)]
                for c in cs:c.theme=theme
                r=SessionControls(cs,scene_view=2)
                for deck,(g,record) in enumerate(zip(geometries(cs,0),pair)):
                    with self.subTest(theme=theme,size=size,deck=deck):
                        pads=dict(pad_rects(g,cs[0]))
                        for n,(x,y,w,h) in enumerate(record['buttons'],4):
                            point=g.overview_project(x+w/2,y+h/2)
                            self.assertTrue(inside(pads[n],*point))
                            r.message(dict(type='touch_contact',event=['down',70,*point],timestamp=10))
                            self.assertEqual(cs[deck].contacts[70][0],'nudge')
                            r.message(dict(type='touch_contact',event=['up',70,*point],timestamp=10.02))
                        sx,sy,sw,sh=record['slot'];th=record['thumb'][3]
                        for fraction,expected in ((0,.08),(.5,0),(1,-.08)):
                            point=g.overview_project(sx+sw/2,sy+th/2+fraction*(sh-th))
                            self.assertTrue(inside(pitch_rect(g,cs[0]),*point))
                            r.message(dict(type='touch_contact',event=['down',71,*point],timestamp=11))
                            self.assertAlmostEqual(cs[deck].values['pitch'],expected,places=6)
                            self.assertEqual(r.selected,0)
                            r.message(dict(type='touch_contact',event=['up',71,*point],timestamp=11.02))
                        self.assertFalse(r.contacts)

if __name__=='__main__':unittest.main()
