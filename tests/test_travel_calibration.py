# SPDX-License-Identifier: MIT
"""Independent numerical travel references; no sensor or instrument acceptance."""
import itertools
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry
from session_controls import SessionControls
from deck_scene import geometries


class Audio:
    def __init__(self):self.calls=[]
    def set(self,key,value):self.calls.append((key,value))
    def drag(self,frames,seconds,velocity,**kwargs):self.calls.append((11,frames))


class Tests(unittest.TestCase):
    def test_signed_strokes_and_release_against_independent_arc_reference(self):
        # Generate screen coordinates from calibrated millimetres, not the
        # implementation's forward projection or scratch_delta function.
        dimensions=((154.,86.),(220.,50.))
        modes=('REAL MM','FIXED 100%','ANGLE')
        cases=itertools.product(dimensions,(7,10,12),modes,(.05,.25,1.,2.,4.),
                                (.35,.6,.9),(100/3,45),(-1,1),(0.,3.13))
        count=0
        for (width,height),size,mode,zoom,fraction,rpm,sign,start in cases:
            with self.subTest(size=size,mode=mode,zoom=zoom,fraction=fraction,rpm=rpm,sign=sign,start=start,width=width):
                g=Geometry(width_mm=width,height_mm=height,size=size,overview_zoom=zoom)
                g.travel_mode=mode
                px,py=1024/width,600/height
                radius={7:87.3,10:125.4,12:150.8}[size]*fraction
                def world(angle):
                    # In ANGLE, a constant screen-polar speed is the reference;
                    # unequal calibrated X/Y scales intentionally distort world angles.
                    theta=math.atan2(px*math.sin(angle),py*math.cos(angle)) if mode=='ANGLE' else angle
                    return radius*math.cos(theta),radius*math.sin(theta)
                wx,wy=world(start)
                fit=459/(radius/fraction*math.sqrt(px*py))
                g.pan_x=-wx;g.pan_y=-wy-90/(py*fit)
                c=Controls(Audio(),lambda _:None,g);c.set('rpm',rpm)
                def screen(t):
                    x,y=world(start+sign*t/3)
                    return 512+(x-wx)*zoom*px,300+(y-wy)*zoom*py
                c.touch(['down',1,*screen(0)],10)
                self.assertEqual(c.contacts[1][0],'disk')
                for step in range(1,7):
                    t=step*.012;x,y=screen(t)
                    self.assertTrue(0<=x<1024 and 34<=y<600)
                    c.touch(['move',1,x,y],10+t)
                factor=zoom if mode=='FIXED 100%' else 1
                expected=sign*.072/3*factor*48000*1.8/math.tau
                self.assertAlmostEqual(sum(v for k,v in c.audio.calls if k==11),expected,delta=1e-7)
                c.touch(['up',1,*screen(.072)],10.072)
                self.assertEqual(c.audio.calls[-1][0],13)
                self.assertAlmostEqual(c.audio.calls[-1][1],sign/3*factor*1.8/math.tau,delta=1e-8)
                self.assertNotIn(1,c.contacts);count+=1
        self.assertEqual(count,2160)

    def test_equal_screen_arcs_have_declared_zoom_and_radius_response(self):
        for mode,size,zoom,fraction,sign in itertools.product(
                ('REAL MM','FIXED 100%'),(7,10,12),(.25,1.,4.),(.35,.6,.9),(-1,1)):
            g=Geometry(size=size,overview_zoom=zoom);g.travel_mode=mode
            radius={7:87.3,10:125.4,12:150.8}[size]*fraction
            # A 2 mm circular screen arc subtends s/(zoom*r) radians.
            theta=sign*2/(zoom*radius)
            cx,cy=g.overview_project(0,0)
            a=g.contact(cx+zoom*radius*1024/154,cy,0)[0]
            b=g.contact(cx+zoom*radius*1024/154*math.cos(theta),
                        cy+zoom*radius*600/86*math.sin(theta),0)[0]
            expected=sign*2/radius/(zoom if mode=='REAL MM' else 1)
            self.assertAlmostEqual(g.scratch_delta(a,b,0),expected,delta=1e-12)

    def test_radial_motion_and_cancel_do_not_create_travel_or_release_throw(self):
        for mode,size,zoom in itertools.product(('REAL MM','FIXED 100%','ANGLE'),(7,10,12),(.25,1.,4.)):
            g=Geometry(size=size,overview_zoom=zoom);g.travel_mode=mode
            # Keep the stroke visible even at high zoom; use a vertical radial line.
            g.pan_x=0;g.pan_y=-g.radius*.6-90/(g.py*g.overview_fit)
            c=Controls(Audio(),lambda _:None,g)
            c.touch(['down',1,512,300],10)
            self.assertEqual(c.contacts[1][0],'disk');c.audio.calls.clear()
            for step in range(1,7):c.touch(['move',1,512,300+step],10+step*.012)
            self.assertAlmostEqual(sum(v for k,v in c.audio.calls if k==11),0,delta=1e-8)
            c.touch(['cancel',1,512,306],10.08)
            self.assertEqual(c.audio.calls[-1],(10,0))
            self.assertFalse(any(k==13 for k,v in c.audio.calls))

    def test_stationary_contacts_survive_pan_and_zoom_in_each_deck_view(self):
        for mode,size,scene,zoom in itertools.product(
                ('REAL MM','FIXED 100%','ANGLE'),(7,10,12),(0,1,2),(.25,1.,4.)):
            with self.subTest(mode=mode,size=size,scene=scene,zoom=zoom):
                controllers=[Controls(Audio(),lambda _:None,Geometry(size=size)) for _ in range(2)]
                selected=1 if scene==1 else 0
                router=SessionControls(controllers,selected=selected,scene_view=scene)
                for c in controllers:
                    c.geometry.travel_mode=mode;c.encoder_bank='UTILITY';c.visuals_linked=False
                c=controllers[selected]
                if scene==2:c.combined_zoom=zoom
                else:c.geometry.overview_zoom=zoom
                g=geometries(controllers,selected)[selected]
                x,y=g.overview_project(g.radius*.6,0)
                target=(256 if scene==2 else 512,300)
                dx=(target[0]-x)/(g.px*zoom);dy=(target[1]-y)/(g.py*zoom)
                if scene==2:c.combined_pan_x+=dx;c.combined_pan_y+=dy
                else:c.geometry.pan_x+=dx;c.geometry.pan_y+=dy
                def touch(phase,t):router.message(dict(type='touch_contact',event=[phase,1,*target],timestamp=t))
                touch('down',10);self.assertEqual(c.contacts[1][0],'disk')
                c.audio.calls.clear()
                for step,encoder in enumerate(('RIGHT3','RIGHT4'),1):
                    router.message(dict(type='panel',event=['turn',encoder,1],timestamp=10+step*.02))
                    touch('move',10+step*.02+.01)
                    self.assertEqual(c.contacts[1][0],'disk')
                self.assertTrue(any(k==22 for k,v in c.audio.calls))
                self.assertAlmostEqual(sum(abs(v) for k,v in c.audio.calls if k==11),0,delta=1e-7)
                touch('up',10.08)
                self.assertEqual(c.audio.calls[-1][0],13)
                self.assertAlmostEqual(c.audio.calls[-1][1],0,delta=1e-8)


if __name__=='__main__':unittest.main()
