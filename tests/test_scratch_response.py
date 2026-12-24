# SPDX-License-Identifier: MIT
"""Synthetic geometry/routing checks; no physical scratch-feel claim."""
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,SCRATCH_RESPONSES
from deck_scene import geometries
from session_controls import SessionControls
from record_angle import draw_guide
from vinyl_config import capture_config,apply_config,review_config
from test_controls import Audio


class Tests(unittest.TestCase):
    def test_legacy_saved_choices_preserve_law_and_default(self):
        for mode,response,compensation in (
                ('FIXED 100%','STANDARD',True),('REAL MM','STANDARD',False),
                ('RECORD ANGLE','SPINDLE GUARD',False)):
            g=Geometry(overview_zoom=.25);g.travel_mode=mode
            old=g.scratch_delta(.3,.4,0)
            restored=Geometry.from_preferences(g.__dict__)
            self.assertEqual((restored.scratch_response,restored.compensates_zoom),(response,compensation))
            self.assertEqual(restored.scratch_delta(.3,.4,0),old)
        self.assertEqual((Geometry().scratch_response,Geometry().compensates_zoom),('STANDARD',True))

    def test_same_calibrated_screen_arc_is_zoom_independent_with_compensation(self):
        for response in SCRATCH_RESPONSES[:2]:
            for size in (7,10,12):
                for fraction in (.2,.6,.9):
                    for zoom in (.15,.5,1,2):
                        for sign in (-1,1):
                            g=Geometry(size=size,overview_zoom=zoom)
                            g.scratch_response=response;g.zoom_compensation=True
                            r=g.radius*fraction
                            # Same 2 mm screen arc at the same relative radius.
                            delta=sign*2/(zoom*r)
                            self.assertAlmostEqual(g.scratch_delta(.3,.3+delta,0),sign*2/r)
                            g.zoom_compensation=False
                            self.assertAlmostEqual(g.scratch_delta(.3,.3+delta,0),sign*2/(zoom*r))

    def test_full_circle_and_radius_relationship_with_compensation_off(self):
        for response in SCRATCH_RESPONSES[:2]:
            for zoom in (.15,.5,1,2):
                g=Geometry(overview_zoom=zoom);g.scratch_response=response;g.zoom_compensation=False
                total=sum(g.scratch_delta(i*math.tau/64,(i+1)*math.tau/64,0) for i in range(64))
                self.assertAlmostEqual(total,math.tau)
                self.assertAlmostEqual(g.scratch_delta(0,2/(20*zoom),0),2*g.scratch_delta(0,2/(40*zoom),0))

    def test_response_changes_preserve_compensation_and_round_trip_and_copy(self):
        for comp in (False,True):
            for response in SCRATCH_RESPONSES:
                a=Controls(Audio(),lambda _:None);b=Controls(Audio(),lambda _:None)
                a.geometry.zoom_compensation=comp;a.geometry.scratch_response=response
                g=Geometry.from_preferences({k:v for k,v in a.geometry.__dict__.items() if k!='record_angle'})
                restored=Controls(Audio(),lambda _:None,g);restored.restore({'record_angle':a.geometry.record_angle})
                self.assertEqual(capture_config(restored),capture_config(a))
                apply_config(b,capture_config(a))
                self.assertEqual(capture_config(b),capture_config(a))
                self.assertEqual(len(review_config(b,capture_config(a))),9)
                self.assertEqual((b.geometry.scratch_response,b.geometry.compensates_zoom),(response,comp))

    def test_guard_cell_uncertainty_scales_with_compensated_travel(self):
        for zoom in (.15,.5,1,2):
            g=Geometry(overview_zoom=zoom,record_angle=True,zoom_compensation=False)
            p=g.overview_project(50,30);raw=g.touch_noise(*p,0,(1,1))
            g.zoom_compensation=True
            for scaled,baseline in zip(g.touch_noise(*p,0,(1,1)),raw):self.assertAlmostEqual(scaled,baseline*zoom)

    def test_capture_survives_rim_and_other_deck_area_and_cancel(self):
        for combined in (False,True):
            for response in SCRATCH_RESPONSES[:2]:
                for comp in (False,True):
                    cs=[Controls(Audio(),lambda _:None,Geometry(overview_zoom=.15)) for _ in range(2)]
                    c=cs[0];c.geometry.scratch_response=response;c.geometry.zoom_compensation=comp
                    r=SessionControls(cs);r.choose_view(2 if combined else 0)
                    if combined:c.combined_zoom=.15
                    g=geometries(cs,0)[0]
                    def touch(phase,radius,angle,t):
                        p=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
                        self.assertTrue(0<p[0]<1024 and 34<p[1]<600,p)
                        r.message(dict(type='touch_contact',event=[phase,7,*p],precise=p,timestamp=t))
                    touch('down',30,0,10);self.assertEqual(c.contacts[7][0],'disk')
                    other_calls=list(cs[1].audio.calls)
                    touch('move',280,0,10.008)
                    self.assertEqual(c.contacts[7][0],'disk');self.assertEqual(r.contact_owners[7],0)
                    touch('move',280,.12,10.016)
                    expected=.12*(.15 if comp else 1)*86400/math.tau
                    self.assertAlmostEqual(sum(v for k,v in c.audio.calls if k==11),expected)
                    self.assertEqual(cs[1].audio.calls,other_calls)
                    touch('cancel',280,.12,10.024)
                    self.assertFalse(c.contacts);self.assertNotIn(7,r.contact_owners)
                    self.assertEqual(c.audio.calls[-1],(10,0))

    def test_outside_down_cannot_grab_hidden_unprojected_record(self):
        cs=[Controls(Audio(),lambda _:None,Geometry(overview_zoom=.15)) for _ in range(2)]
        r=SessionControls(cs);r.choose_view(2);cs[0].combined_zoom=.15
        g=geometries(cs,0)[0];p=g.overview_project(0,-195)
        r.message(dict(type='touch_contact',event=['down',8,*p],timestamp=10))
        self.assertFalse(any(c[0]=='disk' for d in cs for c in d.contacts.values()))
        self.assertNotIn(8,r.contact_owners)

    def test_single_center_hold_square_follows_finger_without_turning_record(self):
        for response in SCRATCH_RESPONSES:
            g=Geometry(overview_zoom=.3);g.scratch_response=response
            c=Controls(Audio(),lambda _:None,g)
            def touch(phase,x,t):
                p=g.overview_project(x,0)
                c.touch([phase,1,*p],t,geometry=g,record_only=True)
                return p
            touch('down',40,10)
            before=list(c.audio.calls)
            for x,t in ((2,10.008),(-1,10.016)):
                px,py=touch('move',x,t)
                lines=[];squares=[]
                d=SimpleNamespace(line=lambda *args:lines.append(args),rect=lambda *args:squares.append(args))
                draw_guide(d,c,g,(150,200,150))
                self.assertEqual(len(lines),1)
                self.assertEqual([r[:4] for r in squares],[(px-2,py-2,4,4)])
                self.assertEqual(c.audio.calls,before)
            touch('move',-40,10.024)
            self.assertEqual([v for k,v in c.audio.calls if k==11],[0])
            touch('up',-40,10.032)
            self.assertEqual(c.audio.calls[-1],(13,0))

    def test_scratch_guide_is_identical_with_compensation_on_and_off_and_read_only(self):
        g=Geometry(overview_zoom=.15);c=Controls(Audio(),lambda _:None,g)
        for phase,radius,angle,t in (('down',30,0,10),('move',200,.1,10.008)):
            p=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
            c.touch([phase,1,*p],t,geometry=g,record_only=True)
        before=list(c.audio.calls);calls=[]
        d=SimpleNamespace(line=lambda pts,color:calls.append(pts),rect=lambda *args:None)
        draw_guide(d,c,g,(150,200,150));self.assertEqual(len(calls),3)
        compensated=list(calls)
        g.zoom_compensation=False;calls.clear();draw_guide(d,c,g,(150,200,150))
        self.assertEqual(len(calls),3)
        self.assertEqual(calls,compensated)
        self.assertEqual(c.audio.calls,before)
        # Every arc point remains at the held finger's radius, beyond the rim.
        for p in calls[1]:self.assertAlmostEqual(g.contact(*p,0)[1]/g.contact(*p,0)[3]*g.radius,200)
        c.scratch_guide=False;calls.clear();draw_guide(d,c,g,(150,200,150));self.assertFalse(calls)


if __name__=='__main__':unittest.main()
