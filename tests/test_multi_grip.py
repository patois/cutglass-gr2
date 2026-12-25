# SPDX-License-Identifier: MIT
"""Rigid grip geometry/continuity; no claim of measured skin forces."""
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry,TRAVEL_MODES
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries
from test_controls import Audio

class Tests(unittest.TestCase):
    def setup_grip(self,mode='RECORD ANGLE',combined=False,selected=0):
        cs=[Controls(Audio(),lambda _:None,Geometry(overview_zoom=.3)) for _ in range(2)]
        for c in cs:c.geometry.travel_mode=mode;c.tracking=False
        r=SessionControls(cs,selected);r.choose_view(2 if combined else selected)
        g=geometries(cs,selected)[selected];c=cs[selected]
        def touch(phase,ident,angle,t,radius=45,quantum=None):
            x,y=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
            c.touch([phase,ident,x,y],t,geometry=g,record_only=True,precise=(x,y) if quantum else None,quantum=quantum)
        c.audio.grip_controls=c
        return c,c.audio,touch,g,r
    def travel(self,a):
        a.grip_controls.flush_grip();return sum(v for k,v in a.calls if k==11)
    def test_lift_wobble_after_stationary_report_keeps_held_travel_without_fling(self):
        for count in (1,2,5):
            for compensated in (False,True):
                for sign in (-1,1):
                    for wobble in (-.0005,.0005):
                        c,a,t,g,_=self.setup_grip()
                        g.zoom_compensation=compensated
                        def report(phase,angle,stamp):
                            for i in range(count):t(phase,i,i+angle,stamp,quantum=(1,1))
                            c.flush_grip()
                        report('down',0,10)
                        for n in range(1,7):report('move',sign*.03*n,10+n*.01)
                        report('move',sign*.18,10.064)
                        before=self.travel(a)
                        report('up',sign*.18+wobble,10.068)
                        self.assertGreater((self.travel(a)-before)*wobble,0)
                        self.assertEqual(a.calls[-1],(13,0))
                        self.assertFalse(c.contacts)

    def test_quiet_release_keeps_native_momentum_without_a_trace(self):
        for count in (1,2):
            expected=None
            for enabled in (True,False):
                c,a,t,_,_=self.setup_grip()
                c.diagnostics_enabled=enabled
                for n in range(6):
                    for i in range(count):t('move' if n else 'down',i,i+.02*n,10+n*.008)
                for i in range(count):t('up',i,i+.1,10.041)
                self.assertEqual(c.last_release is not None,enabled)
                self.assertEqual(a.calls[-1][0],13)
                self.assertGreater(a.calls[-1][1],0)
                if enabled:expected=a.calls
                else:self.assertEqual(a.calls,expected)

    def test_join_copies_bounded_motion_history_without_sharing_edits(self):
        c,a,t,_,_=self.setup_grip()
        for n in range(40):
            t('move' if n else 'down',1,.01*n,10+n*.002,quantum=(1,1))
        seed=c.contacts[1][1]
        before=list(a.calls)
        t('down',2,2,10.079)
        shared=c.grip.motion
        self.assertEqual(a.calls,before)
        self.assertTrue(shared.fit_path)
        self.assertFalse(seed.fit_path)
        for key in ('samples','halves'):
            left,right=getattr(seed,key),getattr(shared,key)
            self.assertIsNot(left,right)
            self.assertEqual(left,right)
            self.assertEqual(left.maxlen,right.maxlen)
            self.assertEqual(len(left),32)
        saved=tuple(shared.samples),tuple(shared.halves)
        seed.suspend(1.,10.08)
        self.assertEqual((tuple(shared.samples),tuple(shared.halves)),saved)
        shared.move(.5,10.081)
        self.assertEqual(len(seed.samples),1)
        self.assertEqual(len(seed.halves),1)

    def test_coherent_two_to_five_finger_rotation_does_not_multiply_travel(self):
        for count in range(2,6):
            for mode in TRAVEL_MODES:
                c,a,t,g,_=self.setup_grip(mode)
                starts=[i*math.tau/count for i in range(count)]
                for i,angle in enumerate(starts):t('down',i,angle,10)
                for step in range(1,9):
                    for i,angle in enumerate(starts):t('move',i,angle+step*.02,10+step*.008)
                # Independent average of each retained travel law; never sum fingers.
                expected=sum(g.scratch_delta(angle,angle+.16,0) for angle in starts)/count*86400/math.tau
                self.assertAlmostEqual(self.travel(a),expected,places=7)
                self.assertEqual(len(c.grip.motion.samples),9)
                self.assertGreater(c.grip.motion.release(10.065),0)
    def test_one_add_many_lift_original_then_continue_at_different_angle(self):
        for mode in TRAVEL_MODES:
            for combined in (False,True):
                for selected in (0,1):
                    c,a,t,g,_=self.setup_grip(mode,combined,selected)
                    t('down',1,0,10)
                    for i in range(1,5):t('move',1,i*.02,10+i*.008)
                    before=self.travel(a);t('down',2,2,10.033);self.assertEqual(self.travel(a),before)
                    for i in range(1,5):
                        t('move',1,.08+i*.02,10.032+i*.008);t('move',2,2+i*.02,10.032+i*.008)
                    before=self.travel(a);a.calls.clear();motion=c.grip.motion;t('up',1,.16,10.065)
                    self.assertIs(c.grip.motion,motion);self.assertFalse(any(k in (10,13,22) for k,v in a.calls));self.assertEqual(self.travel(a),0)
                    for i in range(1,5):t('move',2,2.08+i*.02,10.064+i*.008)
                    self.assertGreater(self.travel(a),0)
                    t('up',2,2.16,10.097)
                    self.assertGreater([v for k,v in a.calls if k==13][-1],0)
                    self.assertIsNone(c.grip);self.assertFalse(c.contacts)
    def test_same_report_join_and_departure_are_independent_of_contact_order(self):
        for join_first in (False,True):
            for up_first in (False,True):
                c,a,t,g,_=self.setup_grip();t('down',1,0,10)
                for n in range(1,13):
                    stamp=10+n*.008
                    if n==4 and join_first:t('down',2,2,stamp)
                    if n==8 and up_first:t('up',1,n*.02,stamp)
                    if n<8:t('move',1,n*.02,stamp)
                    if n==4 and not join_first:t('down',2,2,stamp)
                    if n>4:t('move',2,2+(n-4)*.02,stamp)
                    if n==8 and not up_first:t('up',1,n*.02,stamp)
                self.assertAlmostEqual(self.travel(a),.24*86400/math.tau,places=7)
    def test_conflicting_equal_radius_fingers_cancel_and_stationary_finger_resists(self):
        c,a,t,g,_=self.setup_grip();t('down',1,0,10);t('down',2,2,10)
        for i in range(1,8):t('move',1,i*.02,10+i*.008);t('move',2,2-i*.02,10+i*.008)
        self.assertAlmostEqual(self.travel(a),0,places=8);self.assertEqual(c.grip.motion.release(10.057),0)
        c,a,t,g,_=self.setup_grip();t('down',1,0,10);t('down',2,2,10)
        t('move',1,.1,10.008);self.assertAlmostEqual(self.travel(a),.05*86400/math.tau)
    def test_radius_changes_in_one_report_use_both_fingers_latest_positions(self):
        for mode in TRAVEL_MODES:
            for order in ((1,2),(2,1)):
                c,a,t,g,_=self.setup_grip(mode)
                t('down',1,0,10,30);t('down',2,2,10,60)
                for i in order:t('move',i,(.1,1.9)[i-1],10.008,(36,54)[i-1])
                expected=(36**2-54**2)/(36**2+54**2)*g.scratch_delta(0,.1,0)
                self.assertAlmostEqual(self.travel(a),expected*86400/math.tau,places=7)
                self.assertEqual(len([v for k,v in a.calls if k==11]),1)
                self.assertEqual(a.source_time,10.008)
    def test_finger_entering_spindle_does_not_dilute_same_report(self):
        for mode in TRAVEL_MODES:
            for order in ((1,2),(2,1)):
                c,a,t,g,_=self.setup_grip(mode)
                t('down',1,0,10,30);t('down',2,2,10,60)
                for i in order:t('move',i,(.1,1.9)[i-1],10.008,(35,2)[i-1])
                self.assertAlmostEqual(self.travel(a),g.scratch_delta(0,.1,0)*86400/math.tau,places=7)
                self.assertEqual(len([v for k,v in a.calls if k==11]),1)
    def test_lift_uses_final_radius_and_guard_in_either_report_order(self):
        for mode in TRAVEL_MODES:
            for locked in (False,True):
                for moving in (False,True):
                    for radius,turn in ((2,0),(35,0),(60,0),(50,.02)):
                        for order in ((1,2),(2,1)):
                            c,a,t,g,_=self.setup_grip(mode)
                            c.radius_lock=locked
                            t('down',1,0,10,35);t('down',2,2,10,60)
                            start=.02 if moving else 0
                            if moving:
                                t('move',1,start,10.008,35);t('move',2,2,10.008,60)
                            a.calls.clear()
                            for i in order:
                                if i==1:t('move',1,start+.04,10.016,35)
                                else:t('up',2,2+turn,10.016,radius)
                            w=0 if radius==2 else (35 if locked else radius)**2
                            scale=(60+radius)/70 if locked else 1
                            expected=(35**2*g.scratch_delta(start,start+.04,0)+w*scale*g.scratch_delta(2,2+turn,0))/(35**2+w)
                            self.assertAlmostEqual(self.travel(a),expected*86400/math.tau,places=7)
                            self.assertEqual(len([v for k,v in a.calls if k==11]),1)
                            self.assertEqual(a.source_time,10.016)
                            self.assertEqual(set(c.contacts),{1})
    def test_lift_crossing_guard_and_cancel_ignore_unusable_endpoints(self):
        for phase,angle,radius,share in (('up',2-math.pi,60,1),('cancel',0,2,.5)):
            for order in ((1,2),(2,1)):
                c,a,t,g,_=self.setup_grip()
                t('down',1,0,10,60);t('down',2,2,10,60)
                for i in order:
                    if i==1:t('move',1,.04,10.008,60)
                    else:t(phase,2,angle,10.008,radius)
                self.assertAlmostEqual(self.travel(a),.04*share*86400/math.tau,places=7)
    def test_still_partner_stops_final_lift_motion_after_report_timeout(self):
        c,a,t,_,_=self.setup_grip()
        t('down',1,0,10);t('down',2,2,10)
        t('up',2,2.04,10.008)
        self.assertIsNotNone(c.grip.pending)
        self.assertAlmostEqual(self.travel(a),.02*86400/math.tau)
        self.assertEqual(a.calls[-1],(22,1))
        self.assertEqual(c.grip.motion.release(10.009),0)
        t('up',1,0,10.01)
        self.assertEqual(a.calls[-1],(13,0))
    def test_resuming_finger_contributes_only_after_its_new_anchor(self):
        for both in (False,True):
            for order in ((1,2),(2,1)):
                c,a,t,g,_=self.setup_grip()
                t('down',1,0,10,2 if both else 35);t('down',2,2,10,2)
                for j in range(2):
                    for i in order:t('move',i,(.1+.1*j,1.9+.1*j)[i-1],10.008+j*.008,(35,60)[i-1])
                expected=[0 if both else .1,.1]
                self.travel(a)
                turns=[v*math.tau/86400 for k,v in a.calls if k==11]
                self.assertEqual(len(turns),2)
                for value,want in zip(turns,expected):self.assertAlmostEqual(value,want)
    def test_resume_after_pause_uses_complete_report_for_timing(self):
        for pause in (.1,.8,1.2):
            for order in ((1,2),(2,1)):
                c,a,t,g,_=self.setup_grip()
                c.radius_lock=True
                t('down',1,0,10,75,(1,1));t('down',2,2,10,70,(1,1))
                for j in range(2):
                    stamp=10.02+j*pause
                    for i in order:t('move',i,(.18 if not j else 0,2)[i-1],stamp,(75,1)[i-1],(1,1))
                self.assertAlmostEqual(self.travel(a),0,places=7)
                self.assertEqual(len([v for k,v in a.calls if k==11]),2)
                self.assertAlmostEqual(a.interval,.0128)
                self.assertEqual(a.source_time,stamp)
                self.assertAlmostEqual(c.grip.motion.path_velocity,-.18/.0128*1.8/math.tau)
    def test_opposing_contacts_after_long_hold_preserve_quiet_interval(self):
        for order in ((1,2),(2,1)):
            c,a,t,g,_=self.setup_grip()
            t('down',1,0,10);t('down',2,2,10)
            for i in order:t('move',i,(.1,1.9)[i-1],10.7,quantum=(1,1))
            self.assertAlmostEqual(self.travel(a),0,places=7)
            self.assertAlmostEqual(a.interval,.7)
            self.assertAlmostEqual(c.grip.motion.path_velocity,0)
    def test_radius_squared_leverage_and_radial_motion(self):
        c,a,t,g,_=self.setup_grip();t('down',1,0,10,30);t('down',2,2,10,60)
        t('move',1,.1,10.008,30);self.assertAlmostEqual(self.travel(a),.1/5*86400/math.tau)
        before=self.travel(a);t('move',2,2,10.016,90);self.assertAlmostEqual(self.travel(a),before)
    def test_last_stationary_finger_holds_and_cancellation_does_not_fling(self):
        c,a,t,g,r=self.setup_grip();t('down',1,0,10);t('down',2,2,10)
        t('move',1,.1,10.008);t('up',1,.1,10.009);self.assertEqual(c.grip.motion.release(10.01),0)
        t('up',2,2,10.01);self.assertEqual([v for k,v in a.calls if k==13][-1],0)
        t('down',1,0,11);t('down',2,2,11);t('move',2,2.1,11.008)
        t('cancel',1,0,11.009);self.assertTrue(c.record_members());t('cancel',2,2.1,11.01)
        self.assertEqual(a.calls[-1],(10,0));self.assertIsNone(c.grip)
    def test_camera_reanchor_and_input_loss_keep_contacts_safe(self):
        c,a,t,g,r=self.setup_grip();t('down',1,0,10);t('down',2,2,10)
        t('move',1,.1,10.008);before=self.travel(a);c.reanchor_grip(g)
        self.assertEqual(self.travel(a),before);self.assertEqual(c.grip.motion.release(10.009),0)
        c.reset_input();self.assertIsNone(c.grip);self.assertFalse(c.contacts)
    def test_modal_and_layout_cancellation_discards_pending_aggregate(self):
        for change in (lambda c:c.set_monitor_layout('OFF'),lambda c:c.set_status_bar('fader_bar',False),lambda c:c.settings_category(3),lambda c:c.open_marker_picker(),lambda c:c.change_view(2)):
            c,a,t,g,_=self.setup_grip();t('down',1,0,10);t('down',2,2,10);t('move',1,.1,10.008)
            self.assertIsNotNone(c.grip.pending);change(c);self.assertIsNone(c.grip)
            before=list(a.calls);c.flush_grip();self.assertEqual(a.calls,before)
    def test_near_spindle_contact_does_not_invent_an_angle(self):
        c,a,t,g,_=self.setup_grip();t('down',1,0,10,2);t('down',2,2,10,60)
        t('move',2,2.1,10.008,60);t('move',2,2.2,10.016,60)
        self.assertAlmostEqual(self.travel(a),.2*86400/math.tau,places=7)
        t('move',1,math.pi,10.024,2);self.assertAlmostEqual(self.travel(a),.2*86400/math.tau,places=7)
