# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries,record_hit,combined_slot
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.c=[Controls(Audio(),lambda _:None) for _ in range(2)];self.r=SessionControls(self.c);self.c[0].encoder_bank=self.c[1].encoder_bank='UTILITY';self.r.choose_view(2)
    def turn(self,name,delta):self.r.message(dict(type='panel',event=['turn',name,delta],timestamp=10))
    def test_zoom_and_pan_change_only_focused_combined_camera_even_when_visuals_linked(self):
        self.c[0].visuals_linked=True;self.r.sync_shared(0)
        single=[dict(c.geometry.__dict__) for c in self.c];before=geometries(self.c,0)
        self.turn('RIGHT4',2);self.turn('RIGHT3',1);self.c[0].shift=True;self.turn('RIGHT3',-1);self.c[0].shift=False
        after=geometries(self.c,0)
        self.assertNotEqual(before[0].cache_key,after[0].cache_key)
        self.assertEqual(before[1].cache_key,after[1].cache_key)
        self.assertEqual([dict(c.geometry.__dict__) for c in self.c],single)
        self.r.select(1);self.turn('RIGHT4',1)
        self.assertEqual(geometries(self.c,1)[0].cache_key,after[0].cache_key)
        self.assertIsNotNone(self.c[1].combined_zoom)
        self.c[1].reset_camera();self.r.sync_shared(1)
        self.assertEqual(geometries(self.c,1)[1].cache_key,before[1].cache_key)
    def test_projected_touch_inverse_and_clipping_match_edited_table(self):
        self.c[0].set('zoom',.4);self.c[0].set('pan_x',150);self.r.sync_shared(0)
        scene=geometries(self.c,0);point=scene[0].overview_project(100,0)
        angle,radius,_,limit=scene[0].contact(*point,0)
        self.assertAlmostEqual(angle,0);self.assertAlmostEqual(radius/limit,100/self.c[0].geometry.radius)
        self.assertFalse(record_hit(scene[0],*point)) # Hidden beyond Deck 1's half.
        self.c[0].reset_camera();self.r.sync_shared(0)
        scene=geometries(self.c,0);point=scene[0].overview_project(90,0)
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
        self.c[0].audio.calls.clear();self.turn('RIGHT4',1)
        self.r.message(dict(type='touch_contact',event=['move',10,*point],timestamp=10.02))
        self.assertFalse(any(key==11 and abs(value)>1e-6 for key,value in self.c[0].audio.calls))
        self.r.reset_input()
    def test_combined_record_contacts_pass_through_faded_monitor_and_lower_overlays(self):
        for layout,owner,point in (('HORIZONTAL',0,(80,500)),('VERTICAL LEFT',0,(40,300)),
                                  ('VERTICAL RIGHT',1,(980,300)),('VERTICAL L/R',0,(40,300)),('VERTICAL L/R',1,(980,300)),('OFF',1,(900,590))):
            with self.subTest(layout=layout):
                self.r.reset_input()
                for c in self.c:c.monitor_layout=layout
                self.c[owner].combined_pan_x=self.c[owner].combined_pan_y=0
                scene=geometries(self.c,0);g=scene[owner]
                x,y=g.overview_project(100,0)
                self.c[owner].combined_pan_x+=(point[0]-x)/(g.px*g.overview_zoom)
                self.c[owner].combined_pan_y+=(point[1]-y)/(g.py*g.overview_zoom)
                scene=geometries(self.c,0)
                self.assertTrue(record_hit(scene[owner],*point))
                self.assertFalse(record_hit(scene[1-owner],*point))
                self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
                self.assertEqual(self.r.contact_owners,{10:owner})
                self.assertEqual(self.r.selected,0)
                self.r.message(dict(type='touch_contact',event=['up',10,*point],timestamp=10.02))
                self.assertFalse(self.r.contacts)

    def test_combined_preferences_are_independent_and_reject_invalid_values(self):
        self.c[0].restore(dict(combined_camera=dict(zoom=.3,pan_x=20,pan_y=-15)))
        self.assertEqual((self.c[0].zoom_value,self.c[0].camera_pan('pan_x'),self.c[0].camera_pan('pan_y')),(.3,20,-15))
        c=Controls(Audio(),lambda _:None);c.restore(dict(combined_camera=dict(zoom=float('nan'),pan_x=999,pan_y=True)))
        self.assertEqual((c.combined_zoom,c.combined_pan_x,c.combined_pan_y),(None,0,0))

if __name__=='__main__':unittest.main()
