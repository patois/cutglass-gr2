# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries,pad_rects,rim_hit,rim_polar,rim_half_width,record_hit
from test_controls import Audio

class PlatterAudio(Audio):
    def __init__(self):super().__init__();self.rim_segments=[]
    def platter_drag(self,radians,seconds,velocity):self.rim_segments.append((radians,seconds,velocity))

class Tests(unittest.TestCase):
    def setUp(self):
        self.a=[PlatterAudio(),PlatterAudio()];self.c=[Controls(a,lambda _:None) for a in self.a]
        for c in self.c:c.geometry.overview_zoom=.1
        self.r=SessionControls(self.c)
    def scene(self):return geometries(self.c,self.r.selected)
    def point(self,deck,angle=0,radius=163):return self.scene()[deck].overview_project(radius*math.cos(angle),radius*math.sin(angle))
    def touch(self,phase,ident,point,t):self.r.message(dict(type='touch_contact',event=[phase,ident,*point],precise=list(point),timestamp=t))
    def pad(self,deck,which):
        x,y,w,h=dict(pad_rects(self.scene()[deck],self.r.current))[which];return x+w/2,y+h/2
    def test_reused_id_during_guide_entry_cancels_only_its_old_record(self):
        from unittest.mock import patch
        self.r.menu_motion.enabled=True
        left,right=[self.point(i,radius=85) for i in range(2)]
        self.touch('down',1,left,10);self.touch('down',2,right,10)
        self.assertEqual(self.r.contact_owners,{1:0,2:1})
        with patch('time.monotonic',return_value=10.01):
            for name,down in [('SHIFT',True),('MIX',True),('MIX',False),('SHIFT',False)]:
                self.r.message(dict(type='panel',event=['button',name,down]))
            self.assertTrue(self.r.current.help)
            self.assertTrue(all(c.contacts[i+1][0]=='disk' for i,c in enumerate(self.c)))
            for audio in self.a:audio.calls.clear()
            self.touch('down',1,right,10.01)
            self.assertEqual(self.r.contact_owners,{2:1})
            self.assertEqual(self.r.saver.contacts,{2})
            self.assertIn((10,0),self.a[0].calls)
            self.assertNotIn((10,0),self.a[1].calls)
            self.assertIn(1,self.r.menu_motion.blocked)
        with patch('time.monotonic',return_value=10.5):
            self.touch('up',1,right,10.5)
            self.assertIn(2,self.c[1].contacts)
            self.touch('up',2,right,10.51)
        self.assertFalse(self.r.contacts)
        self.assertFalse(self.r.saver.contacts)
        self.assertIn((10,0),self.a[1].calls)
        self.assertFalse(any(k in (11,13) for a in self.a for k,v in a.calls))

    def test_pitch_drag_is_local_and_camera_refresh_projects_all_holds_once(self):
        from unittest.mock import patch
        self.r.choose_view(2)
        left,right=self.scene()
        points=(self.point(0,radius=70),self.point(0,1.3),self.pad(0,4))
        for ident,point in enumerate(points):self.touch('down',ident,point,10)
        before=list(self.a[0].calls)
        self.c[0].pickup=True;self.c[0].previous=12000
        with patch('session_controls.geometries',wraps=geometries) as project:
            self.touch('down',3,right.overview_project(221,108),10)
            self.assertEqual(project.call_count,1)
            for i in range(10):self.touch('move',3,right.overview_project(221,100-i*2),10.01+i*.01)
            self.assertEqual(project.call_count,1)
            self.assertEqual(self.r.selected,0)
            self.assertEqual(self.a[0].calls,before)
            self.assertEqual((self.c[0].pickup,self.c[0].previous),(True,12000))
            self.assertAlmostEqual(self.c[1].values['pitch'],.08)
            self.assertEqual([self.r.contacts[i][0] for i in range(4)],['disk','rim','nudge','pitch_touch'])
            self.c[0].combined_pan_x+=3
            self.c[1].combined_pan_x+=3
            self.r.refresh_scene_contacts()
            self.assertEqual(project.call_count,2)
            self.assertIs(self.r.scene_contacts[0],self.r.rim_contacts[1][3])
            self.assertNotEqual(self.r.scene_contacts[0].cache_key,left.cache_key)
            self.assertEqual(self.r.contacts[3][0],'blocked')
            self.assertFalse(any(key==11 for key,value in self.a[0].calls))
            self.touch('up',3,right.overview_project(221,108),10.12)
            self.assertAlmostEqual(self.c[1].values['pitch'],.08)
            self.assertEqual(set(self.r.contacts),{0,1,2})
            self.assertEqual(project.call_count,2)

    def test_push_pad_directions_combine_without_multiplying_force(self):
        fwd,rev=self.pad(0,4),self.pad(0,5)
        self.touch('down',1,fwd,10);self.assertIn((29,1),self.a[0].calls)
        self.touch('down',2,fwd,10.01);self.assertIn((29,1),self.a[0].calls)
        self.touch('down',3,rev,10.02);self.assertEqual(self.a[0].calls[-2],(29,0))
        self.touch('up',1,fwd,10.03);self.assertIn((29,0),self.a[0].calls)
        self.touch('up',2,fwd,10.04);self.assertEqual(self.a[0].calls[-2],(29,-1))
        self.touch('cancel',3,rev,10.05);self.assertEqual(self.a[0].calls[-2],(29,0))
        self.assertFalse(any(key in (10,30) for key,value in self.a[0].calls))
    def test_rim_inverse_geometry_and_travel_at_multiple_scales(self):
        for zoom in (.1,.16,1,3):
            for size in (7,10,12):
                c=self.c[0];c.geometry.overview_zoom=zoom;c.geometry.size=size
                g=self.scene()[0]
                for angle in (-2.4,-.3,.4,2.1):
                    point=g.overview_project(163*math.cos(angle),163*math.sin(angle))
                    measured,radius=rim_polar(g,*point)
                    self.assertAlmostEqual(measured,angle);self.assertAlmostEqual(radius,163)
                self.assertFalse(record_hit(g,*g.overview_project(163,0)))
                self.assertFalse(rim_hit(g,*g.overview_project(149,0)))
    def test_rim_coordinate_cell_uncertainty_scales_with_zoom_and_angle(self):
        small=self.scene()[0];point=small.overview_project(163,0)
        half=rim_half_width(small,*point,(1.28,1.25));self.assertGreater(half,0)
        self.c[0].geometry.overview_zoom=1;large=self.scene()[0]
        fine=rim_half_width(large,*large.overview_project(163,0),(1.28,1.25))
        self.assertAlmostEqual(half/fine,10,delta=.1)
        self.assertEqual(rim_half_width(small,*point,None),0)
        self.assertEqual(rim_half_width(small,*point,(float('nan'),1)),0)
    def test_rim_reverses_without_holding_record_and_releases_signed_momentum(self):
        self.touch('down',1,self.point(1,0),10)
        self.assertEqual(self.r.selected,0);self.assertIn((30,1),self.a[1].calls)
        self.assertFalse(any(key==10 for key,value in self.a[1].calls))
        for i in range(1,5):self.touch('move',1,self.point(1,-.04*i),10+i*.01)
        self.assertAlmostEqual(sum(delta for delta,_,_ in self.a[1].rim_segments),-.16)
        self.touch('up',1,self.point(1,-.16),10.041)
        self.assertEqual(self.a[1].calls[-1][0],31);self.assertLess(self.a[1].calls[-1][1],0)
        self.assertFalse(self.r.contacts)
    def test_five_mixed_contacts_and_rim_handoff_keep_owner_deck(self):
        points=[self.point(0),self.point(0,.1),self.point(0,.2,100),self.point(1),self.pad(1,4)]
        for i,p in enumerate(points):self.touch('down',i,p,10)
        self.assertEqual(len(self.r.contacts),5)
        self.assertIn((10,1),self.a[0].calls)
        self.touch('move',1,self.point(0,.15),10.01);self.assertFalse(self.a[0].rim_segments)
        self.touch('up',0,points[0],10.02);self.assertEqual(self.a[0].calls[-1],(30,1))
        self.touch('move',1,self.point(0,.2),10.03)
        self.assertAlmostEqual(self.a[0].rim_segments[-1][0],.05)
        self.touch('cancel',1,self.point(0,.2),10.04);self.assertEqual(self.a[0].calls[-1],(30,0))
        self.assertIn(2,self.c[0].contacts);self.assertIn(3,self.c[1].contacts)
        self.r.reset_input();self.assertFalse(self.r.contacts);self.assertFalse(self.r.rim_contacts)
        for a in self.a:self.assertIn((30,0),a.calls);self.assertIn((29,0),a.calls)
    def test_camera_reanchors_rim_and_modal_cancels_both_decks(self):
        point=self.point(1);self.touch('down',1,point,10)
        self.c[0].geometry.pan_y+=10;self.r.refresh_scene_contacts()
        self.touch('move',1,point,10.01)
        self.assertAlmostEqual(self.a[1].rim_segments[-1][0],0)
        self.r.message(dict(type='panel',event=['button','SHIFT',True],timestamp=10.02))
        self.r.message(dict(type='panel',event=['button','MIX',True],timestamp=10.02))
        self.assertEqual(self.a[1].calls[-1],(30,0));self.assertEqual(self.c[1].contacts[1],('blocked',))
        self.touch('up',1,point,10.03);self.assertFalse(self.r.contacts)
    def test_stationary_lift_does_not_invent_a_push_and_reused_id_cancels(self):
        point=self.point(0);self.touch('down',1,point,10)
        self.touch('move',1,self.point(0,.08),10.01)
        self.touch('up',1,self.point(0,.08),10.2);self.assertEqual(self.a[0].calls[-1],(31,0))
        self.touch('down',1,point,11);self.touch('down',1,self.point(1),11.01)
        self.assertEqual(self.a[0].calls[-1],(30,0));self.assertIn((30,1),self.a[1].calls)
        self.touch('cancel',1,self.point(1),11.02);self.assertFalse(self.r.contacts)

if __name__=='__main__':unittest.main()
