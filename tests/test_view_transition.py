# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries,projection,DECK_SPACING
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.c=[Controls(Audio(),lambda _:None) for _ in range(2)];self.r=SessionControls(self.c)
        self.c[0].geometry.overview_zoom=.12;self.c[0].geometry.pan_x=30;self.c[0].geometry.pan_y=-20
        self.c[1].geometry.overview_zoom=.8;self.c[1].geometry.pan_x=-80;self.c[1].geometry.pan_y=40
    def pose(self,scene):return [(g.overview_zoom,*g.overview_project(0,0)) for g in scene]
    def test_slide_preserves_each_saved_camera_and_reaches_the_destination_exactly(self):
        saved=[dict(c.geometry.__dict__) for c in self.c];before=geometries(self.c,0)
        target=tuple(projection(self.c[1].geometry,c.geometry,(i-1)*DECK_SPACING) for i,c in enumerate(self.c))
        self.r.choose_view(1,animate=True);slide=self.r.view_slide
        self.assertEqual(self.pose(geometries(self.c,1)),self.pose(before))
        self.r.advance_view_slide(slide.started+slide.duration/2);middle=geometries(self.c,1)
        self.assertAlmostEqual(middle[0].overview_zoom,math.sqrt(.12*.8))
        self.assertAlmostEqual(middle[1].overview_project(0,0)[0]-middle[0].overview_project(0,0)[0],DECK_SPACING*middle[0].px*middle[0].overview_zoom)
        self.r.advance_view_slide(slide.started+slide.duration+1e-6)
        self.assertIsNone(self.r.view_slide);self.assertEqual(self.pose(geometries(self.c,1)),self.pose(target))
        self.assertEqual([dict(c.geometry.__dict__) for c in self.c],saved)
    def test_rapid_retarget_starts_at_current_visible_pose(self):
        self.r.choose_view(1,animate=True);slide=self.r.view_slide
        self.r.advance_view_slide(slide.started+.08);before=self.pose(geometries(self.c,1))
        self.r.choose_view(0,animate=True);self.assertEqual(self.pose(geometries(self.c,0)),before)
    def test_combined_view_cancels_slide_and_keeps_fixed_halves(self):
        self.r.choose_view(1,animate=True);self.r.choose_view(2,animate=True)
        self.assertIsNone(self.r.view_slide)
        self.assertEqual([(g.scene_clip[0],g.scene_clip[2]) for g in geometries(self.c,1)],[(0,512),(512,512)])
    def test_stationary_held_contact_reanchors_without_source_travel(self):
        point=geometries(self.c,0)[0].overview_project(60,0)
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
        self.assertEqual(self.r.contact_owners,{10:0});self.c[0].audio.calls.clear()
        self.r.choose_view(1,animate=True);slide=self.r.view_slide;self.r.advance_view_slide(slide.started+.12)
        self.r.message(dict(type='touch_contact',event=['move',10,*point],timestamp=10.02))
        self.assertFalse(any(key==11 and abs(value)>1e-6 for key,value in self.c[0].audio.calls))
        self.assertEqual(self.r.contact_owners,{10:0})

if __name__=='__main__':unittest.main()
