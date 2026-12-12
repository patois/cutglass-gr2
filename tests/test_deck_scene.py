# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry
from deck_scene import projection,geometries,DECK_SPACING,badge_rect,record_hit,visible,corner_rects
from controls import Controls
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_projected_record_transform_preserves_scale_radius_and_inverse_angles(self):
        for size in (7,10,12):
            record=Geometry(size=size,width_mm=153.6,height_mm=90)
            for zoom in (.05,.1,.25,1,4):
                camera=Geometry(width_mm=153.6,height_mm=90,overview_zoom=zoom,pan_x=35,pan_y=-20)
                for offset in (-DECK_SPACING,0,DECK_SPACING):
                    g=projection(camera,record,offset)
                    for angle in (-2.4,-.2,0,1.1):
                        radius=record.radius*.8;x,y=radius*math.cos(angle),radius*math.sin(angle)
                        point=g.overview_project(x,y);truth=camera.overview_project(x+offset,y)
                        for actual,expected in zip(point,truth):self.assertAlmostEqual(actual,expected,places=10)
                        measured,r,_,limit=g.contact(*point,0)
                        self.assertAlmostEqual(measured,angle,places=10);self.assertAlmostEqual(r/limit,.8,places=10)
    def setup_scene(self):
        self.a=[Audio(),Audio()];self.c=[Controls(a,lambda _:None) for a in self.a]
        self.c[0].geometry.overview_zoom=.08;self.c[1].geometry.overview_zoom=.8
        self.r=SessionControls(self.c);return geometries(self.c,0)
    def touch(self,phase,ident,point,timestamp):
        self.r.message(dict(type='touch_contact',event=[phase,ident,*point],precise=list(point),quantum=[1.28,1.25],timestamp=timestamp))
    def test_both_visible_records_scratch_without_changing_encoder_focus(self):
        scene=self.setup_scene();self.assertTrue(all(visible(g) for g in scene))
        points=[g.overview_project(100,0) for g in scene]
        self.c[1].change_view(2)  # Its stored Settings page does not hide the visible record.
        for i,point in enumerate(points):self.touch('down',10+i,point,10)
        self.assertEqual(self.r.selected,0);self.assertEqual(self.r.contact_owners,{10:0,11:1})
        for a in self.a:self.assertIn((10,1),a.calls)
        for i,g in enumerate(scene):self.touch('move',10+i,g.overview_project(100*math.cos(.1),100*math.sin(.1)),10.01)
        for a in self.a:self.assertAlmostEqual(sum(value for key,value in a.calls if key==11),.1/math.tau*48000*1.8,places=6)
        self.touch('cancel',10,points[0],10.02);self.assertIn(11,self.c[1].contacts)
        self.touch('cancel',11,points[1],10.02);self.assertFalse(self.r.contacts)
    def test_camera_changes_reanchor_ghost_without_creating_a_scratch(self):
        scene=self.setup_scene();point=scene[1].overview_project(100,0);self.touch('down',11,point,10)
        self.a[1].calls.clear()
        self.r.message(dict(type='panel',event=['turn','RIGHT6',1],timestamp=10.01))
        self.assertTrue(any(key==22 for key,value in self.a[1].calls))
        self.touch('move',11,point,10.02)
        self.assertFalse(any(key==11 and abs(value)>1e-6 for key,value in self.a[1].calls))
        self.assertEqual(self.r.selected,0)
    def test_badge_selects_on_release_without_holding_record_and_cancel_is_safe(self):
        scene=self.setup_scene();rect=badge_rect(scene[1],self.c[0]);self.assertIsNotNone(rect)
        x,y,w,h=rect;point=(x+w/2,y+h/2)
        self.assertFalse(record_hit(scene[1],*point))
        self.touch('down',9,point,10);self.assertEqual(self.r.selected,0)
        self.assertFalse(any(key==10 for key,value in self.a[1].calls))
        self.touch('cancel',9,point,10.01);self.assertEqual(self.r.selected,0)
        self.touch('down',9,point,10.02);self.touch('up',9,point,10.03);self.assertEqual(self.r.selected,1)
    def setup_pads(self):
        self.setup_scene();self.c[0].geometry.overview_zoom=.1
        return geometries(self.c,0)
    def pad(self,scene,deck,pad=0):
        x,y,w,h=dict(corner_rects(scene[deck],self.c[0]))[pad]
        return x+w/2,y+h/2
    def test_corners_are_outside_record_and_follow_the_projected_chassis(self):
        scene=self.setup_pads()
        for deck in (0,1):
            self.assertEqual(len(corner_rects(scene[deck],self.c[0])),4)
            for pad,rect in corner_rects(scene[deck],self.c[0]):
                x,y,w,h=rect;point=x+w/2,y+h/2
                self.assertFalse(record_hit(scene[deck],*point))
                self.assertGreaterEqual(w,24);self.assertGreaterEqual(h,24)
                self.touch('down',30+pad,point,10)
                self.assertEqual(self.r.nudge_contacts[30+pad][0],deck)
                self.assertIn((28,1),self.a[deck].calls)
                self.assertFalse(any(key==10 for key,value in self.a[deck].calls))
                self.touch('up',30+pad,point,10.02)
                self.assertEqual(self.a[deck].calls[-1],(28,0))
    def test_five_mixed_contacts_keep_brakes_and_records_independent(self):
        scene=self.setup_pads()
        points=[self.pad(scene,0,0),self.pad(scene,0,2),self.pad(scene,1,0),
                scene[0].overview_project(100,0),scene[1].overview_project(100,0)]
        for ident,point in enumerate(points):self.touch('down',ident,point,10)
        self.assertEqual(len(self.r.contacts),5)
        self.touch('up',0,points[0],10.01);self.assertEqual(self.a[0].calls[-1],(28,1))
        self.touch('up',3,points[3],10.02);self.assertEqual(self.a[0].calls[-1],(13,0))
        self.assertIn(4,self.c[1].contacts)
        self.touch('cancel',1,points[1],10.03);self.assertEqual(self.a[0].calls[-1],(28,0))
        self.assertIn(2,self.c[1].contacts)
        self.r.reset_input();self.assertFalse(self.r.contacts);self.assertFalse(self.r.nudge_contacts)
        self.assertIn((28,0),self.a[1].calls);self.assertIn((10,0),self.a[1].calls)
    def test_slide_out_cancels_without_restarting_or_becoming_a_scratch(self):
        scene=self.setup_pads();point=self.pad(scene,0)
        self.touch('down',11,point,10)
        self.touch('move',11,scene[0].overview_project(100,0),10.01)
        self.assertEqual(self.a[0].calls[-1],(28,0))
        self.touch('move',11,point,10.02)
        self.assertEqual(self.c[0].contacts[11],('blocked',))
        self.assertFalse(any(key==10 for key,value in self.a[0].calls))
        self.touch('cancel',11,point,10.03);self.assertFalse(self.r.contacts)
    def test_camera_and_modal_changes_cancel_braking_and_reused_id_releases_owner(self):
        scene=self.setup_pads();point=self.pad(scene,0)
        self.touch('down',11,point,10)
        replacement=self.pad(scene,1)
        self.touch('down',11,replacement,10.01)
        self.assertEqual(self.a[0].calls[-1],(28,0));self.assertEqual(self.r.nudge_contacts[11][0],1)
        self.c[0].geometry.pan_y+=200;self.r.refresh_scene_contacts()
        self.assertEqual(self.a[1].calls[-1],(28,0))
        self.touch('cancel',11,replacement,10.02)
        scene=self.setup_pads();point=self.pad(scene,1)
        self.touch('down',11,point,10)
        self.r.message(dict(type='panel',event=['button','MAC',True],timestamp=10.01))
        self.assertEqual(self.a[1].calls[-1],(28,0))
        self.assertEqual(self.c[1].contacts[11],('blocked',))
        self.touch('up',11,point,10.02);self.assertFalse(self.r.contacts)
    def test_selection_does_not_transfer_a_corner_to_the_other_deck(self):
        scene=self.setup_pads();point=self.pad(scene,0)
        self.touch('down',11,point,10);self.r.select(1)
        self.assertEqual(self.r.nudge_contacts[11][0],0)
        self.assertFalse(any(key==28 and value for key,value in self.a[1].calls))
        self.touch('up',11,point,10.02)
        self.assertEqual(self.a[0].calls[-1],(28,0));self.assertFalse(self.r.contacts)
    def test_bottom_source_identifies_file_and_each_capture_route(self):
        from cutglass import active_source
        self.setup_scene()
        for i,c in enumerate(self.c):
            c.deck_index=i
            for source,expected in (('analog','ANALOG'),('usb','USB'),('other','DECK '+str(2-i))):
                c.source=source;self.assertEqual(active_source(c),expected)
            c.file_info['mode']=True;self.assertEqual(active_source(c),'FILE')
if __name__=='__main__':unittest.main()
