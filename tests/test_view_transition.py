# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
from unittest.mock import patch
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
    @patch("session_controls.time.monotonic",lambda:10.)
    def test_combined_zoom_both_directions_preserves_cameras_and_exact_endpoints(self):
        saved=[dict(c.geometry.__dict__) for c in self.c]
        self.c[1].combined_zoom=.2;self.c[1].combined_pan_x=35;self.c[1].combined_pan_y=-10
        combined=[(c.combined_zoom,c.combined_pan_x,c.combined_pan_y) for c in self.c]
        for view in (2,1,2,0):
            before=geometries(self.c,self.r.selected)
            self.r.choose_view(view,animate=True);slide=self.r.view_slide
            self.assertIsNotNone(slide)
            self.assertEqual(self.pose(geometries(self.c,self.r.selected)),self.pose(before))
            self.r.cancel_view_slide();target=geometries(self.c,self.r.selected)
            self.r.view_slide=slide
            for c in self.c:c.view_slide=slide
            self.r.advance_view_slide(slide.started+slide.duration/2)
            middle=geometries(self.c,self.r.selected)
            for old,new,g in zip(before,target,middle):
                self.assertAlmostEqual(g.overview_zoom,math.sqrt(old.overview_zoom*new.overview_zoom))
                for a,b,v in zip(old.overview_project(0,0),new.overview_project(0,0),g.overview_project(0,0)):
                    self.assertAlmostEqual(v,(a+b)/2)
                point=g.overview_project(60,0)
                self.assertAlmostEqual(g.contact(*point,0)[1]/g.contact(*point,0)[3],60/g.radius)
            self.r.advance_view_slide(slide.started+slide.duration+1e-6)
            self.assertIsNone(self.r.view_slide)
            self.assertEqual(self.pose(geometries(self.c,self.r.selected)),self.pose(target))
        self.assertEqual([dict(c.geometry.__dict__) for c in self.c],saved)
        self.assertEqual([(c.combined_zoom,c.combined_pan_x,c.combined_pan_y) for c in self.c],combined)
    def test_rapid_combined_retarget_keeps_pose_and_clip(self):
        for view in (2,1,2,0):
            before=geometries(self.c,self.r.selected)
            self.r.choose_view(view,animate=True);slide=self.r.view_slide
            after=geometries(self.c,self.r.selected)
            self.assertEqual(self.pose(before),self.pose(after))
            self.assertEqual([getattr(g,'scene_clip',None) for g in before],[getattr(g,'scene_clip',None) for g in after])
            self.r.advance_view_slide(slide.started+.08)
    def test_combined_clip_eases_and_focus_only_does_not_move_camera(self):
        self.r.choose_view(2,animate=True);slide=self.r.view_slide
        self.r.advance_view_slide(slide.started+slide.duration/2)
        self.assertEqual([(g.scene_clip[0],g.scene_clip[2]) for g in geometries(self.c,0)],[(0,768),(256,768)])
        self.r.advance_view_slide(slide.started+slide.duration+1e-6)
        before=self.pose(geometries(self.c,0));self.r.view_button('MIX')
        self.assertIsNone(self.r.view_slide)
        self.assertEqual(self.pose(geometries(self.c,1)),before)
        self.assertEqual([(g.scene_clip[0],g.scene_clip[2]) for g in geometries(self.c,1)],[(0,512),(512,512)])
    def test_repeated_navigation_and_focus_keep_inflight_transition(self):
        self.r.choose_view(2,animate=True);slide=self.r.view_slide
        self.r.advance_view_slide(slide.started+.08)
        before=self.pose(geometries(self.c,0))
        self.r.view_button('MIX')
        self.assertIs(self.r.view_slide,slide)
        self.assertEqual(self.pose(geometries(self.c,1)),before)
        self.r.choose_view(2,animate=True)
        self.assertIs(self.r.view_slide,slide)
        self.r.choose_view(1,animate=True);slide=self.r.view_slide
        self.r.choose_view(1,animate=True)
        self.assertIs(self.r.view_slide,slide)
    def test_menu_or_help_cancels_combined_transition(self):
        for mode in ('settings','help'):
            self.r.choose_view(0)
            self.r.choose_view(2,animate=True);slide=self.r.view_slide
            if mode=='settings':self.r.current.change_view(2)
            else:self.r.current.help=True
            self.r.advance_view_slide(slide.started+.08)
            self.assertIsNone(self.r.view_slide)
            self.r.current.help=False
    def test_combined_held_contacts_reanchor_independently(self):
        self.r.choose_view(2)
        points=[g.overview_project(60,0) for g in geometries(self.c,0)]
        for i,point in enumerate(points):
            self.r.message(dict(type='touch_contact',event=['down',10+i,*point],timestamp=10))
        self.assertEqual(self.r.contact_owners,{10:0,11:1})
        for view in (0,2):
            self.r.choose_view(view,animate=True);slide=self.r.view_slide
            self.r.advance_view_slide(slide.started+.12)
            for c in self.c:c.audio.calls.clear()
            for i,point in enumerate(points):
                self.r.message(dict(type='touch_contact',event=['move',10+i,*point],timestamp=10.02))
            for c in self.c:self.assertFalse(any(key==11 and abs(value)>1e-6 for key,value in c.audio.calls))
        self.r.message(dict(type='touch_contact',event=['up',10,*points[0]],timestamp=10.03))
        self.assertEqual(self.r.contact_owners,{11:1})
    def test_stationary_held_contact_reanchors_without_source_travel(self):
        point=geometries(self.c,0)[0].overview_project(60,0)
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
        self.assertEqual(self.r.contact_owners,{10:0});self.c[0].audio.calls.clear()
        self.r.choose_view(1,animate=True);slide=self.r.view_slide;self.r.advance_view_slide(slide.started+.12)
        self.r.message(dict(type='touch_contact',event=['move',10,*point],timestamp=10.02))
        self.assertFalse(any(key==11 and abs(value)>1e-6 for key,value in self.c[0].audio.calls))
        self.assertEqual(self.r.contact_owners,{10:0})

if __name__=='__main__':unittest.main()
