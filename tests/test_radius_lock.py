# SPDX-License-Identifier: MIT
"""Synthetic radius-reference, handoff and persistence checks, not touch feel."""
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,settings_rows
from record_angle import draw_guide
from settings_ui import value,help_default
from vinyl_config import capture_config,apply_config
from test_controls import Audio


class Tests(unittest.TestCase):
    def make(self,enabled=True,compensation=True):
        g=Geometry(overview_zoom=.3,zoom_compensation=compensation)
        c=Controls(Audio(),lambda _:None,g);c.radius_lock=enabled
        return c,g
    def touch(self,c,g,phase,ident,radius,angle,stamp):
        p=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
        c.touch([phase,ident,*p],stamp,precise=p,geometry=g,record_only=True)
    def travel(self,radius,compensation,enabled=True):
        c,g=self.make(enabled,compensation)
        self.touch(c,g,'down',1,40,0,10)
        self.touch(c,g,'move',1,radius,0,10.01)
        c.audio.calls.clear()
        self.touch(c,g,'move',1,radius,8/radius,10.02)
        return sum(v for k,v in c.audio.calls if k==11)
    def test_retracing_a_cell_uses_current_time_and_guard(self):
        c,g=self.make()
        g.record_angle=True
        a,b=g.overview_project(65,0),g.overview_project(65,5)
        def send(phase,p,stamp,q):
            c.touch([phase,1,*p],stamp,precise=p,quantum=q,geometry=g,record_only=True)
        send('down',a,10,[1,1])
        motion=c.contacts[1][1]
        for j,p in enumerate((b,a,b,a)):
            stamp=10.01+j*.01
            send('move',p,stamp,[1,1])
            self.assertEqual(c.audio.source_time,stamp)
            self.assertEqual(motion.guard_radius_mm,4)
        self.assertAlmostEqual(motion.travel,0,places=12)
        send('move',b,10.05,[32,32])
        self.assertGreater(motion.guard_radius_mm,4)
        for i,q in enumerate(([False,1],[65,1],[1],{},None)):
            send('move',b,10.06+i*.01,q)
            self.assertEqual(motion.guard_radius_mm,4)
            self.assertEqual(motion.grip_noise,(0,0))

    def test_equal_tangential_travel_keeps_first_radius_sensitivity(self):
        for compensation in (False,True):
            self.assertAlmostEqual(self.travel(40,compensation),self.travel(80,compensation),places=7)
            self.assertAlmostEqual(self.travel(40,compensation,False),2*self.travel(80,compensation,False),places=7)
    def test_first_radius_survives_radial_motion_and_multifinger_handoff(self):
        c,g=self.make()
        for phase,ident,radius,stamp in (('down',1,40,10),('move',1,80,10.01),
                                         ('down',2,100,10.02),('up',1,80,10.03)):
            self.touch(c,g,phase,ident,radius,0,stamp)
            self.assertAlmostEqual(c.locked_radius_mm,40)
        self.assertAlmostEqual(c.contacts[2][1].grip_radius,40)
        self.touch(c,g,'cancel',2,100,0,10.04)
        self.assertIsNone(c.locked_radius_mm)
        self.touch(c,g,'down',3,90,0,10.05)
        self.assertAlmostEqual(c.locked_radius_mm,90)
    def test_setting_change_is_latched_to_next_grab_without_audio_or_reanchor(self):
        c,g=self.make();self.touch(c,g,'down',1,40,0,10)
        before=list(c.audio.calls);contact=c.contacts[1]
        c.setting('radius_lock')
        self.assertEqual(value(c,'radius_lock'),'OFF / NEXT GRAB')
        self.assertEqual(c.audio.calls,before);self.assertIs(c.contacts[1],contact)
        self.assertAlmostEqual(c.locked_radius_mm,40)
        self.touch(c,g,'cancel',1,40,0,10.01)
        self.touch(c,g,'down',2,70,0,10.02)
        self.assertIsNone(c.locked_radius_mm)
        c.setting('radius_lock');self.assertEqual(value(c,'radius_lock'),'ON / NEXT GRAB')
        self.assertIsNone(c.locked_radius_mm)
    def test_guide_uses_first_radius_for_every_contact_in_both_compensation_states(self):
        for compensation in (False,True):
            c,g=self.make(compensation=compensation)
            self.touch(c,g,'down',1,40,0,10)
            self.touch(c,g,'move',1,80,.1,10.01)
            self.touch(c,g,'down',2,100,.4,10.02)
            lines=[];d=SimpleNamespace(line=lambda pts,*_:lines.append(pts),rect=lambda *_:None)
            before=list(c.audio.calls);draw_guide(d,c,g,(150,200,150))
            self.assertEqual(c.audio.calls,before);self.assertEqual(len(lines),4)
            for arc in lines[1:3]:
                for p in arc:
                    _,r,_,limit=g.contact(*p,0)
                    self.assertAlmostEqual(r/limit*g.radius,40)
    def test_cancel_input_and_new_grab_cannot_reuse_old_reference(self):
        c,g=self.make();self.touch(c,g,'down',1,40,0,10)
        c.reset_input();self.assertIsNone(c.locked_radius_mm)
        self.touch(c,g,'down',2,80,0,10.01);self.assertAlmostEqual(c.locked_radius_mm,80)
    def test_center_reference_is_bounded_and_radial_motion_is_silent(self):
        c,g=self.make();self.touch(c,g,'down',1,0,0,10)
        self.assertGreaterEqual(c.locked_radius_mm,4)
        self.touch(c,g,'move',1,40,0,10.01)
        self.assertTrue(all(v==0 for k,v in c.audio.calls if k==11))
    def test_default_strict_restore_per_deck_copy_and_settings_controls(self):
        for saved,expected in (({},False),({'radius_lock':True},True),({'radius_lock':1},False),({'radius_lock':'ON'},False)):
            c,g=self.make();c.restore(saved);self.assertEqual(c.radius_lock,expected)
        a,g=self.make();b,h=self.make(False)
        apply_config(b,capture_config(a));self.assertTrue(b.radius_lock)
        b.change_view(2);b.settings_category(12)
        x,y,w,height=dict(settings_rows(12))['radius_lock']
        for phase in ('down','up'):b.touch([phase,5,x+20,y+20],12)
        self.assertFalse(b.radius_lock);self.assertTrue(a.radius_lock)
        b.focus='radius_lock';b.settings_level='EDIT';b.turn('OP',-1,12.1)
        self.assertTrue(b.radius_lock);self.assertEqual(help_default(b,'radius_lock'),'OFF')


if __name__=='__main__':unittest.main()
