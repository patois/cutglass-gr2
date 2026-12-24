# SPDX-License-Identifier: MIT
"""Independent ideal-coordinate gesture tests; no instrument fidelity claim."""
from pathlib import Path
import math
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry,TRAVEL_MODES,settings_rows
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries
from record_angle import draw_guide
from settings_ui import value,help_default
from test_controls import Audio

class Tests(unittest.TestCase):
    def gesture(self,zoom=1,size=12,combined=False,sign=1,radius=20):
        a=Audio();c=Controls(a,lambda _:None,Geometry(size=size,overview_zoom=zoom,record_angle=True))
        other=Controls(Audio(),lambda _:None)
        router=SessionControls((c,other));router.choose_view(2 if combined else 0)
        if combined:c.combined_zoom=zoom;c.combined_pan_x=50;c.combined_pan_y=0
        g=geometries((c,other),0)[0]
        # Use the real scene inverse/hit routing with ideal subpixel positions.
        for i in range(49):
            angle=.7+sign*i*math.tau/48
            p=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
            router.message(dict(type='touch_contact',event=['down' if i==0 else 'move',7,*p],precise=p,timestamp=20+i*.008))
        p=g.overview_project(radius*math.cos(.7),radius*math.sin(.7))
        router.message(dict(type='touch_contact',event=['up',7,*p],precise=p,timestamp=20+48*.008+.004))
        return c,a
    def test_old_defaults_flags_and_saved_choices_remain_unchanged(self):
        self.assertEqual(Geometry().travel_mode,'FIXED 100%')
        self.assertEqual(Geometry.from_preferences({}).travel_mode,'FIXED 100%')
        positional=Geometry(154.,86.,12,'OUTER','VERTICAL',True,False,1.,.4,12.,-8.)
        self.assertEqual((positional.travel_mode,positional.overview_zoom,positional.pan_x,positional.pan_y),('REAL MM',.4,12.,-8.))
        self.assertEqual(Geometry.from_preferences(dict(overview_scale=False)).travel_mode,'REAL MM')
        for mode in TRAVEL_MODES[:3]:
            g=Geometry();g.travel_mode=mode;flags=(g.fixed_zoom_travel,g.overview_scale)
            restored=Geometry.from_preferences(dict(g.__dict__))
            self.assertEqual(restored.travel_mode,mode)
            g.travel_mode='RECORD ANGLE';self.assertEqual((g.fixed_zoom_travel,g.overview_scale),flags)
            self.assertEqual(Geometry.from_preferences(dict(g.__dict__)).travel_mode,'RECORD ANGLE')
            g.travel_mode=mode;self.assertEqual(g.__dict__,restored.__dict__)
    def test_full_turn_and_release_match_across_sizes_zoom_and_views(self):
        speeds=[]
        for combined in (False,True):
            for size in (7,10,12):
                for zoom in (.15,.4,1):
                    for sign in (-1,1):
                        with self.subTest(combined=combined,size=size,zoom=zoom,sign=sign):
                            c,a=self.gesture(zoom,size,combined,sign)
                            self.assertAlmostEqual(sum(v for k,v in a.calls if k==11),sign*86400,places=7)
                            speed=[v for k,v in a.calls if k==13][-1]
                            self.assertGreater(sign*speed,0);speeds.append(sign*speed)
                            self.assertFalse(c.contacts)
        self.assertLess(max(speeds)-min(speeds),1e-8)
    def test_uncertainty_is_angular_even_when_legacy_fixed_flag_is_saved(self):
        for zoom in (.15,.5,1,2):
            g=Geometry(overview_zoom=zoom,record_angle=True)
            baseline=Geometry(overview_zoom=zoom,fixed_zoom_travel=False,overview_scale=True)
            p=g.overview_project(50,30)
            for a,b in zip(g.touch_noise(*p,0,(1,1)),baseline.touch_noise(*p,0,(1,1))):self.assertAlmostEqual(a,b,places=8)
    def test_radius_lock_and_guard_use_one_current_camera_anchor_per_move(self):
        from unittest.mock import patch
        g=Geometry(overview_zoom=.3,record_angle=True)
        a=Audio();c=Controls(a,lambda _:None,g);c.radius_lock=True
        points=[g.overview_project(50*math.cos(v),50*math.sin(v)) for v in (3.1,-3.1)]
        c.touch(['down',1,*points[0]],10,precise=points[0],quantum=(1,1),geometry=g,record_only=True)
        with patch.object(g,'contact',wraps=g.contact) as inverse:
            c.touch(['move',1,*points[1]],10.008,precise=points[1],quantum=(1,1),geometry=g,record_only=True)
            inverse.assert_called_once_with(*points[0],0)
        self.assertAlmostEqual(sum(v for k,v in a.calls if k==11),(math.tau-6.2)*86400/math.tau)

    def test_spindle_guard_chords_match_independent_segment_distance(self):
        from record_angle import hold_contact
        from motion import Motion
        for zoom in (.15,.45):
            g=Geometry(overview_zoom=zoom,record_angle=True)
            for radius in (4.1,7.99,8.01,30):
                for other in (4.2,8.1,60):
                    for step in range(1,37):
                        # Sweep across the angle seam with unequal lever arms.
                        delta=step*math.pi/36
                        t=3.12
                        x,y=g.overview_project(radius*math.cos(t),radius*math.sin(t))
                        px,py=g.overview_project(other*math.cos(t+delta),other*math.sin(t+delta))
                        motion=Motion(t,10)
                        angle,r,dead,_=g.contact(px,py,0)
                        held=hold_contact(g,('disk',motion,x,y),px,py,angle,r,dead,0,10.01,0)
                        # If the perpendicular falls outside the segment,
                        # the closer endpoint sets the distance to the spindle.
                        chord=math.hypot(other*math.cos(delta)-radius,other*math.sin(delta))
                        distance=min(radius,other)
                        if max(radius,other)*math.cos(delta)<distance:
                            distance=radius*other*math.sin(delta)/chord
                        self.assertEqual(held,distance<=4)

    def test_spindle_hold_hysteresis_resume_and_unsafe_crossing_do_not_jump(self):
        g=Geometry(overview_zoom=.3,record_angle=True);a=Audio();c=Controls(a,lambda _:None,g)
        def touch(phase,x,y,t):
            p=g.overview_project(x,y);c.touch([phase,1,*p],t,precise=p,geometry=g,record_only=True)
        touch('down',20,0,10);a.calls.clear()
        touch('move',-20,0,10.008)  # No sample at the spindle: reject the crossing chord.
        self.assertTrue(c.contacts[1][1].suspended);self.assertFalse(any(k==11 for k,v in a.calls))
        touch('move',3,0,10.016);touch('move',4.5,0,10.024)
        self.assertTrue(c.contacts[1][1].suspended)
        touch('move',6,0,10.032);self.assertFalse(c.contacts[1][1].suspended)
        self.assertIn((22,1),a.calls);self.assertEqual([v for k,v in a.calls if k==11],[0])
        touch('move',6,1,10.040);touch('up',6,1,10.044)
        self.assertLess(abs(sum(v for k,v in a.calls if k==11)),3000)
    def test_lift_from_hold_region_has_no_invented_release_fling(self):
        g=Geometry(record_angle=True);a=Audio();c=Controls(a,lambda _:None,g)
        for phase,x,y,t in (('down',20,0,10),('move',3,0,10.008),('up',-20,0,10.016)):
            p=g.overview_project(x,y);c.touch([phase,8,*p],t,precise=p,geometry=g,record_only=True)
        self.assertEqual([v for k,v in a.calls if k==13],[0]);self.assertFalse(c.contacts)
    def test_response_touch_and_operator_keep_compensation_independent(self):
        c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(1)
        before=dict(c.values);c.audio.calls.clear()
        x,y,w,h=dict(settings_rows(1))['scratch_response']
        c.touch(['down',8,x+30,y+30],10);c.touch(['up',8,x+30,y+30],10.01)
        self.assertEqual(c.geometry.scratch_response,'SPINDLE GUARD')
        self.assertTrue(c.geometry.compensates_zoom)
        c.focus='scratch_response';c.settings_level='EDIT';c.turn('OP',-1,10.02)
        self.assertEqual(c.geometry.scratch_response,'STANDARD')
        c.shift=True;c.turn('OP',1,10.03)
        self.assertEqual(value(c,'scratch_response'),'SPINDLE GUARD')
        self.assertEqual(help_default(c,'scratch_response'),'STANDARD')
        self.assertTrue(c.geometry.compensates_zoom)
        self.assertEqual(c.values,before);self.assertFalse(any(k in (16,17,18,20,21,38) for k,v in c.audio.calls))
    def test_guide_is_transient_and_does_not_change_audio_or_artwork(self):
        g=Geometry(record_angle=True,overview_zoom=.3);a=Audio();c=Controls(a,lambda _:None,g)
        calls=[];d=SimpleNamespace(line=lambda *args:calls.append(('line',args)),rect=lambda *args:calls.append(('rect',args)))
        before=dict(g.__dict__);draw_guide(d,c,g,(150,200,150));self.assertFalse(calls)
        p=g.overview_project(20,0);c.touch(['down',7,*p],10,geometry=g,record_only=True)
        audio_before=list(a.calls);draw_guide(d,c,g,(150,200,150))
        self.assertEqual([x[0] for x in calls],['line','line','line','rect']);self.assertEqual(a.calls,audio_before);self.assertEqual(g.__dict__,before)
        calls.clear();c.scratch_guide=False;draw_guide(d,c,g,(150,200,150));self.assertFalse(calls)
    def test_native_guide_matches_projected_pixels_with_camera_and_grip_changes(self):
        from record_angle import _arc
        from display import line_points
        lines=[]
        def record(points,count,color):
            self.assertEqual(len(points),count)
            lines.append((bytes(points),color))
        def fallback(points,color):record(line_points(tuple(points)),len(points),color)
        d=SimpleNamespace(line=fallback,native_line=record,rect=lambda *args:None)
        c=SimpleNamespace(scratch_guide=True,locked_radius_mm=None,contacts={})
        for size in (7,10,12):
            g=Geometry(size=size,overview_zoom=.21,pan_x=-86.5,pan_y=-20)
            for locked in (None,62.75):
                c.locked_radius_mm=locked
                for zoom in (.21,1,.43):
                    g.overview_zoom=zoom
                    expected=[]
                    c.contacts.clear()
                    for i in range(5):
                        x,y=g.overview_project(120*math.cos(i),120*math.sin(i))
                        c.contacts[i]=('disk',SimpleNamespace(suspended=i==2),x,y)
                        if i==2:continue
                        angle,r,_,limit=g.contact(x,y,0)
                        radius=r/limit*g.radius if locked is None else locked
                        points=tuple(g.overview_project(radius*math.cos(angle+j*math.pi/48),
                                     radius*math.sin(angle+j*math.pi/48)) for j in range(-8,9))
                        expected.append(bytes(line_points(points)))
                    for repeat in range(2):
                        lines.clear()
                        draw_guide(d,c,g,(150,200,150))
                        self.assertEqual([pixels for pixels,_ in lines[1:-1]],expected)
                        self.assertEqual(lines[0][0],bytes(line_points(g.overview_outline(4,24))))
                        self.assertEqual(len(lines),6)
        self.assertLessEqual(_arc.cache_info().currsize,8)
    def test_dynamic_marker_covers_all_travel_modes_and_single_combined_views(self):
        for mode in TRAVEL_MODES:
            for selected in (0,1):
                for combined in (False,True):
                    cs=[Controls(Audio(),lambda _:None,Geometry(overview_zoom=.3)) for _ in range(2)]
                    for c in cs:c.geometry.travel_mode=mode
                    router=SessionControls(cs,selected);router.choose_view(2 if combined else selected)
                    gs=geometries(cs,selected)
                    for index in (range(2) if combined else (selected,)):
                        c=cs[index];g=gs[index];p=g.overview_project(20,0)
                        c.touch(['down',8,*p],10,geometry=g,record_only=True)
                        before=list(c.audio.calls);contact=c.contacts[8];geometry=dict(g.__dict__);calls=[]
                        d=SimpleNamespace(line=lambda *args:calls.append(('line',args)),rect=lambda *args:calls.append(('rect',args)))
                        draw_guide(d,c,g,(150,200,150));self.assertEqual([x[0] for x in calls],['line']*3+['rect'])
                        c.scratch_guide=False;calls.clear();draw_guide(d,c,g,(150,200,150));self.assertFalse(calls)
                        self.assertEqual(c.audio.calls,before);self.assertIs(c.contacts[8],contact);self.assertEqual(g.__dict__,geometry)
    def test_dynamic_marker_global_toggle_keeps_held_contact_and_help_is_explicit(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs)
        a,b=cs;p=a.geometry.overview_project(20,0);a.touch(['down',9,*p],10,record_only=True)
        contact=a.contacts[9];before=list(a.audio.calls)
        b.change_view(2);b.settings_category(3)
        x,y,w,h=dict(settings_rows(3))['scratch_guide']
        for phase in ('down','up'):b.touch([phase,1,x+20,y+20],10.1)
        r.sync_shared(1);self.assertFalse(a.scratch_guide);self.assertFalse(b.scratch_guide)
        self.assertIsNone(b.settings_help_key());self.assertIs(a.contacts[9],contact);self.assertEqual(a.audio.calls,before)
        b.focus='scratch_guide';b.settings_level='EDIT';b.turn('OP',-1,10.2);r.sync_shared(1)
        self.assertTrue(a.scratch_guide);self.assertTrue(b.scratch_guide)
        b.turn('OP',1,10.3);r.sync_shared(1);self.assertFalse(a.scratch_guide)
        self.assertEqual(help_default(b,'scratch_guide'),'ON');self.assertEqual(value(b,'scratch_guide'),'OFF')
        self.assertEqual(a.audio.calls,before);self.assertIs(a.contacts[9],contact)
    def test_dynamic_marker_restore_defaults_and_boolean_validation(self):
        for saved,expected in (({},True),({'scratch_guide':False},False),({'scratch_guide':True},True),({'scratch_guide':0},True),({'scratch_guide':'OFF'},True)):
            c=Controls(Audio(),lambda _:None);c.restore(saved);self.assertEqual(c.scratch_guide,expected)
    def test_new_mode_is_per_deck_and_independent_of_camera_link_and_interpolation(self):
        cs=[Controls(Audio(),lambda _:None) for i in range(2)];r=SessionControls(cs)
        cs[0].visuals_linked=True;cs[0].geometry.travel_mode='RECORD ANGLE';r.sync_shared(0)
        self.assertEqual(cs[1].geometry.travel_mode,'FIXED 100%')
        self.assertTrue(all(not hasattr(c,'scratch_interpolation') for c in cs))
    def test_reported_cell_near_spindle_holds_and_guide_reflects_its_support(self):
        g=Geometry(record_angle=True,overview_zoom=.15);a=Audio();c=Controls(a,lambda _:None,g)
        p=g.overview_project(8,0);c.touch(['down',1,*p],10,precise=p,quantum=(16,16),geometry=g,record_only=True)
        m=c.contacts[1][1];self.assertTrue(m.suspended);self.assertGreater(m.guard_radius_mm,8)
        calls=[];d=SimpleNamespace(line=lambda pts,color:calls.append(pts),rect=lambda *args:None)
        draw_guide(d,c,g,(150,200,150));self.assertEqual(len(calls),1)
        self.assertAlmostEqual(calls[0][0][0]-g.overview_project(0,0)[0],m.guard_radius_mm*1.25*g.px*g.overview_zoom)
        p=g.overview_project(20,0);c.touch(['move',1,*p],10.008,precise=p,quantum=(16,16),geometry=g,record_only=True)
        self.assertFalse(c.contacts[1][1].suspended);self.assertEqual([v for k,v in a.calls if k==11],[0])
    def test_hold_support_uses_the_active_projection_zoom(self):
        g=Geometry(record_angle=True,zoom=1,overview_zoom=.15);a=Audio();c=Controls(a,lambda _:None,g);c.view=1
        x,y=g.project(8,0);g.pan_x+=(500-x)/g.px;g.pan_y+=(300-y)/g.py
        p=g.project(8,0);c.touch(['down',1,*p],10,precise=p,quantum=(16,16))
        self.assertIn(1,c.contacts);self.assertFalse(c.contacts[1][1].suspended)
        self.assertEqual(c.contacts[1][1].guard_radius_mm,4)
    def test_passive_spindle_contact_remains_held_safely_after_driver_release(self):
        g=Geometry(record_angle=True,overview_zoom=.3);a=Audio();c=Controls(a,lambda _:None,g)
        for ident,x in ((1,20),(2,3)):
            p=g.overview_project(x,0);c.touch(['down',ident,*p],10,geometry=g,record_only=True)
        p=g.overview_project(20,0);c.touch(['up',1,*p],10.008,geometry=g,record_only=True)
        self.assertTrue(c.contacts[2][1].suspended)
        self.assertFalse(any(k==13 for k,v in a.calls))
        p=g.overview_project(20,0);c.touch(['up',2,*p],10.016,geometry=g,record_only=True)
        self.assertEqual([v for k,v in a.calls if k==13],[0]);self.assertFalse(c.contacts)
    def test_saved_opt_in_rejects_non_boolean_values(self):
        for bad in (1,'yes',None):
            with self.assertRaises(ValueError):Geometry(record_angle=bad)

if __name__=='__main__':unittest.main()
