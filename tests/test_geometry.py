# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry,TOP_CENTERS,RECORD_DIAMETERS
from controls import Controls,TOP
class Audio:
    def __init__(self):self.calls=[]
    def set(self,key,value):self.calls.append((key,value))
    def drag(self,frames,seconds,velocity):self.calls.append((11,frames))
class Tests(unittest.TestCase):
    def test_exact_mm_arc_is_radius_dependent(self):
        g=Geometry();frames=[]
        for radius in (50,100):
            a=g.project(0,radius);b=g.project(radius*math.sin(.1),radius*math.cos(.1))
            angle1,_=g.polar(*a);angle2,_=g.polar(*b)
            self.assertAlmostEqual(abs(angle2-angle1),.1)
            # The same 10 mm arc has half the angle at twice the radius.
            b=g.project(radius*math.sin(10/radius),radius*math.cos(10/radius))
            angle2,_=g.polar(*b);frames.append(abs(angle2-angle1)*48000*1.8/math.tau)
        self.assertAlmostEqual(frames[0],frames[1]*2)
    def test_horizontal_and_vertical_physical_scale(self):
        g=Geometry(width_mm=154,height_mm=86)
        a=g.project(0,0);b=g.project(10,10)
        self.assertAlmostEqual(b[0]-a[0],10*1024/154)
        self.assertAlmostEqual(b[1]-a[1],10*600/86)
        self.assertNotEqual(b[0]-a[0],b[1]-a[1])
    def test_riaa_dimensions_and_visible_contact(self):
        for size,diameter in ((7,174.6),(10,250.8),(12,301.6)):
            g=Geometry(size=size,orientation='HORIZONTAL');self.assertEqual(g.diameter,diameter)
            _,radius=g.polar(512,325);self.assertAlmostEqual(radius,g.radius*.9)
    def test_real_touch_uses_mm_not_miniature_radius(self):
        for focus,radius in (('INNER',50),('OUTER',140)):
            a=Audio();c=Controls(a,lambda _:None,Geometry(focus=focus,orientation='HORIZONTAL'));c.view=1
            x,y=c.geometry.project(0,radius);c.touch(['down',1,x,y],10)
            x,y=c.geometry.project(10,radius);c.touch(['move',1,x,y],10.01)
            self.assertAlmostEqual(a.calls[-1][1],-math.atan(10/radius)*48000*1.8/math.tau)
    def test_top_five_cards_use_entire_display(self):
        a=Audio();c=Controls(a,lambda _:None)
        for i,x in enumerate(TOP_CENTERS):
            c.touch(['down',i,x,40]);self.assertEqual(c.focus,TOP[i])
    def test_tab_change_blocks_existing_contacts_until_release(self):
        a=Audio();c=Controls(a,lambda _:None)
        c.touch(['down',1,500,325],10);c.touch(['down',2,480,325],10)
        c.change_view(1);calls=list(a.calls)
        c.touch(['move',1,500,350],10.01);c.touch(['up',1,500,350],10.02)
        self.assertEqual(a.calls,calls);self.assertIn(2,c.contacts)
    def test_vertical_layout_matches_mm_geometry(self):
        g=Geometry(orientation='VERTICAL');angle,radius=g.polar(780,300)
        self.assertAlmostEqual(angle,0);self.assertAlmostEqual(radius,g.radius*.9)
        a=g.project(radius,0);b=g.project(radius,10)
        aa,_=g.polar(*a);ab,_=g.polar(*b)
        self.assertAlmostEqual(ab-aa,math.atan(10/radius))
    def test_contact_angle_and_radial_motion(self):
        g=Geometry()
        for angle in (0,math.pi/2,math.pi,-math.pi/2):
            a=g.project(80*math.cos(angle),80*math.sin(angle))
            b=g.project(90*math.cos(angle),90*math.sin(angle))
            self.assertAlmostEqual(g.polar(*b)[0]-g.polar(*a)[0],0)
        for orientation,x,y,sign in (('VERTICAL',780,300,1),('LEFT',244,300,-1)):
            g=Geometry(orientation=orientation)
            self.assertGreater((g.polar(x,y+10)[0]-g.polar(x,y)[0])*sign,0)
    def test_old_menu_area_is_scratchable(self):
        a=Audio();c=Controls(a,lambda _:None);c.view=1
        c.geometry=Geometry(focus='INNER')
        c.touch(['down',1,900,300],10)
        self.assertEqual(c.contacts[1][0],'disk')
        c.touch(['move',1,900,320],10.012)
        self.assertGreater(a.calls[-1][1],0)
    def test_invalid_calibration_is_rejected(self):
        for width in (0,float('nan'),1000):
            with self.assertRaises(ValueError):Geometry(width_mm=width)
if __name__=='__main__':unittest.main()
