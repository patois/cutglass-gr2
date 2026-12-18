# SPDX-License-Identifier: MIT
"""Zoom-independent on-screen arc travel, including uncertainty and release."""
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry
from controls import Controls
from test_controls import Audio
from session_controls import SessionControls

class Tests(unittest.TestCase):
    def test_new_defaults_and_saved_travel_modes_keep_their_meaning(self):
        from copy import deepcopy
        self.assertEqual(Geometry().travel_mode,'FIXED 100%')
        self.assertEqual(Geometry.from_preferences({}).travel_mode,'FIXED 100%')
        for saved,expected in ((dict(overview_scale=True),'REAL MM'),
                               (dict(overview_scale=False),'REAL MM'),
                               (dict(overview_scale=True,fixed_zoom_travel=False),'REAL MM'),
                               (dict(overview_scale=True,fixed_zoom_travel=True),'FIXED 100%')):
            before=deepcopy(saved);g=Geometry.from_preferences(saved)
            self.assertEqual(g.travel_mode,expected);self.assertEqual(saved,before)
            self.assertEqual(Geometry.from_preferences(g.__dict__).travel_mode,expected)

    def test_fixed_travel_preserves_inner_outer_radius_and_radial_motion(self):
        for size in (7,10,12):
            for zoom in (.25,.5,1,2):
                g=Geometry(size=size,overview_zoom=zoom)
                for sign in (-1,1):
                    travel=[]
                    for fraction in (.3,.6):
                        radius=g.radius*fraction;start=g.overview_project(radius,0)
                        end=(start[0],start[1]+sign*.05*g.py)
                        a=g.contact(*start,0)[0];b=g.contact(*end,0)[0]
                        travel.append(abs(g.scratch_delta(a,b,0)))
                    self.assertGreater(travel[0],travel[1])
                    self.assertAlmostEqual(travel[0]/travel[1],2,delta=.0001)
                a=g.contact(*g.overview_project(g.radius*.3,0),0)[0]
                b=g.contact(*g.overview_project(g.radius*.6,0),0)[0]
                self.assertAlmostEqual(g.scratch_delta(a,b,0),0,places=12)

    def test_equal_screen_arcs_match_actual_size_across_calibration_and_record_sizes(self):
        for size in (7,10,12):
            for width,height in ((154,86),(154,90),(190,70)):
                for zoom in (.05,.25,.5,1,2,4):
                    g=Geometry(size=size,width_mm=width,height_mm=height,overview_zoom=zoom,fixed_zoom_travel=True)
                    # At a given radial fraction, a fixed calibrated screen arc
                    # has angle inversely proportional to displayed magnification.
                    for sign in (-1,1):
                        start=.7;baseline=sign*.008
                        self.assertAlmostEqual(g.scratch_delta(start,start+baseline/zoom,0),baseline,places=12)
                        point=g.overview_project(g.radius*.6*math.cos(start),g.radius*.6*math.sin(start))
                        self.assertAlmostEqual(g.contact(*point,0)[0],start)
                        normal=Geometry(**{**g.__dict__,'fixed_zoom_travel':False})
                        a=g.touch_noise(*point,0,(1,1));b=normal.touch_noise(*point,0,(1,1))
                        for scaled,raw in zip(a,b):self.assertAlmostEqual(scaled,raw*zoom,places=8)
    def test_signed_controller_release_uses_same_scaled_travel(self):
        for zoom in (.25,.5,1,2):
            for sign in (-1,1):
                g=Geometry(overview_zoom=zoom,fixed_zoom_travel=True)
                a=Audio();c=Controls(a,lambda _:None,g);c.tracking=False
                start=-.1;rate=sign*.16/zoom
                def point(angle):return g.overview_project(g.radius*.4*math.cos(angle),g.radius*.4*math.sin(angle))
                x,y=point(start);g.pan_x+=(650-x)/(zoom*g.px);g.pan_y+=(360-y)/(zoom*g.py)
                c.touch(['down',1,*point(start)],10)
                for i in range(1,9):c.touch(['move',1,*point(start+rate*.012*i)],10+.012*i)
                c.touch(['up',1,*point(start+rate*.096)],10.096)
                travel=sum(value for key,value in a.calls if key==11)
                self.assertAlmostEqual(travel,sign*.16*.096*48000*1.8/math.tau,places=7)
                self.assertAlmostEqual(a.calls[-1][1],sign*.16*1.8/math.tau,places=7)
    def test_persistence_linking_and_mode_edit_cancels_only_its_deck(self):
        a,b=Controls(Audio(),lambda _:None),Controls(Audio(),lambda _:None)
        router=SessionControls([a,b]);a.visuals_linked=True;b.geometry.travel_mode='REAL MM'
        a.geometry.travel_mode='FIXED 100%';router.sync_shared(0)
        self.assertEqual(b.geometry.travel_mode,'REAL MM')
        self.assertEqual(Geometry(**a.geometry.__dict__).travel_mode,'FIXED 100%')
        a.contacts[7]=('disk',None);b.contacts[8]=('disk',None)
        a.geometry_change('travel_mode','REAL MM')
        self.assertEqual(a.contacts[7],('blocked',));self.assertEqual(b.contacts[8][0],'disk')
