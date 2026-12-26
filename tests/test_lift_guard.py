# SPDX-License-Identifier: MIT
"""Synthetic lift spikes and deliberate signed spins; no physical-feel claim."""
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from motion import Motion,NOMINAL_OMEGA
from controls import Controls
from geometry import Geometry,SCRATCH_RESPONSES
from test_controls import Audio

class Tests(unittest.TestCase):
    def stroke(self,sign=1,speed=1):
        m=Motion(0,10)
        for i in range(1,9):m.move(sign*speed*i*.008*NOMINAL_OMEGA,10+i*.008)
        return m

    def test_locked_glides_and_brakes_in_both_directions_at_combined_size(self):
        # A fractional centre gives different endpoint rounding around
        # opposite arcs even though the underlying speeds are identical.
        for sign in (-1,1):
            # An UP at the same pixel alone leaves one interval of
            # uncertainty. A preceding stationary MOVE is a definite stop.
            for approach,tail,minimum,maximum in (
                    (6,(.5,)*3,.2,.5),(6,(1,)*3,.7,1),
                    (6,(1,.5,.1),0,.24),(6,(1,0,0),0,0),
                    (3,(2.5,1.5,.5),0,.8),(3,(3,2,1),.4,.95)):
                g=Geometry(overview_zoom=.133,zoom_compensation=False,record_angle=True)
                x,y=g.overview_project(0,0)
                g.pan_x=(735.72-x)/(g.px*g.overview_zoom)
                g.pan_y=(304.22-y)/(g.py*g.overview_zoom)
                c=Controls(Audio(),lambda _:None,g);c.radius_lock=True
                angle=0
                for i,rate in enumerate((0,)+(approach,)*4+tail):
                    angle+=sign*rate*.008*NOMINAL_OMEGA
                    xy=[round(v) for v in g.overview_project(75*math.cos(angle),75*math.sin(angle))]
                    phase='down' if not i else 'up' if i==7 else 'move'
                    c.touch([phase,1,*xy],10+i*.008,xy,(1,1),geometry=g,record_only=True)
                speed=sign*c.last_release['speed']
                self.assertGreaterEqual(speed,minimum)
                self.assertLessEqual(speed,maximum)
                self.assertFalse(c.contacts)

    def test_isolated_final_fast_interval_does_not_replace_preceding_momentum(self):
        for sign in (-1,1):
            m=self.stroke(sign)
            m.move(m.angle+sign*.25,10.065)
            self.assertGreater(abs(m.release(10.065)),2)
            self.assertAlmostEqual(m.release(10.065,guard_lift=True),sign,places=7)
            self.assertEqual(len(m.samples),10)  # No rewrite of the held path.
            self.assertAlmostEqual(m.travel,sign*(.064*NOMINAL_OMEGA+.25))

    def test_two_terminal_spikes_and_fast_unconfirmed_reversal_do_not_fling(self):
        for sign in (-1,1):
            m=self.stroke(sign)
            for i in (1,2):m.move(m.angle+sign*.3,10.064+i*.004)
            self.assertLessEqual(abs(m.release(10.072,guard_lift=True)),1)
            m=self.stroke(sign);m.move(m.angle-sign*.3,10.068)
            self.assertGreater(m.release(10.068,guard_lift=True)*sign,0)

    def test_initial_slow_interval_does_not_validate_two_fast_spikes(self):
        for epoch in (0.,10.,86400.,1e8):
            for sign in (-1,1):
                for slow in (-.001,.25,1.):
                    m=Motion(0,epoch,.002)
                    step=sign*.008*NOMINAL_OMEGA
                    for i,rate in enumerate((slow,6,6),1):
                        dt=epoch+i*.008
                        if i==3:self.assertFalse(m.accepts_lift(rate*step,dt))
                        m.move(m.angle+rate*step,dt,rate*step,.002)
                    held=list(m.samples)
                    self.assertGreater(sign*m.release(dt),5)
                    self.assertEqual(m.release(dt,guard_lift=True),0)
                    self.assertEqual(list(m.samples),held)
                    self.assertTrue(m.accepts_lift(6*step,epoch+.032))
                for rates in ((.8,2,3),(1,3,6),(2,6,9)):
                    m=Motion(0,epoch)
                    for i,rate in enumerate(rates,1):
                        dt=epoch+i*.008
                        if i==3:self.assertTrue(m.accepts_lift(rate*step,dt))
                        m.move(m.angle+rate*step,dt,rate*step)
                    self.assertAlmostEqual(m.release(dt,guard_lift=True),m.release(dt))

    def test_deliberate_fast_spins_and_accelerating_pushes_remain_signed(self):
        for sign in (-1,1):
            for speed in (1,3,6,12):
                m=self.stroke(sign,speed)
                self.assertAlmostEqual(m.release(10.064,guard_lift=True),sign*speed,places=6)
            m=self.stroke(sign)
            for i in range(1,5):m.move(m.angle+sign*6*.008*NOMINAL_OMEGA,10.064+i*.008)
            self.assertGreater(m.release(10.096,guard_lift=True)*sign,3)
            m=Motion(0,10)
            for i in range(1,9):
                t=i*.008;m.move(sign*(.5*t+6*t*t)*NOMINAL_OMEGA,10+t)
            self.assertAlmostEqual(m.release(10.064,guard_lift=True),m.release(10.064))

    def test_stops_cancels_sparse_history_and_stale_lifts_remain_safe(self):
        self.assertEqual(Motion(0,10).release(10.01,guard_lift=True),0)
        for sign in (-1,1):
            m=self.stroke(sign,6)
            self.assertEqual(m.release(11,guard_lift=True),0)
            m.move(m.angle,10.072);self.assertEqual(m.release(10.072,guard_lift=True),0)
            m.suspend(m.angle,10.08);self.assertEqual(m.release(10.08,guard_lift=True),0)
            m=Motion(0,10);m.move(sign*.3,10.008)
            self.assertEqual(m.release(10.008,guard_lift=True),0)

    def test_release_skips_support_and_fit_when_the_outcome_is_known(self):
        from unittest.mock import patch
        for sign in (-1,1):
            m=self.stroke(sign,2)
            with patch('motion.median',side_effect=AssertionError):
                self.assertAlmostEqual(m.release(10.064,guard_lift=True),sign*2)
            end=m.last_motion
            with patch.object(m,'fit',side_effect=AssertionError):
                with patch.object(m,'lift_prefix',side_effect=AssertionError):
                    self.assertEqual(m.release(end+2.01*m.cadence,guard_lift=True),0)
            self.assertGreater(sign*m.release(end+1.99*m.cadence,guard_lift=True),0)
            m.move(m.angle,end+.008)
            with patch.object(m,'lift_prefix',side_effect=AssertionError):
                self.assertEqual(m.release(end+.008,guard_lift=True),0)

    def test_short_reversal_ends_support_for_a_jump_back_on_lift(self):
        for sign in (-1,1):
            for steps in (1,2):
                m=self.stroke(sign,6)
                for i in range(1,steps+1):
                    m.move(m.angle-sign*.008*NOMINAL_OMEGA,10.064+i*.008,half_width=.002)
                step=sign*6*.008*NOMINAL_OMEGA
                for j in (1,2,3):
                    stamp=10.064+(steps+j)*.008
                    self.assertEqual(m.accepts_lift(step,stamp),j==3)
                    m.move(m.angle+step,stamp,half_width=.002)
                    path=list(m.samples)
                    speed=m.release(stamp,guard_lift=True)
                    if j<3:self.assertLessEqual(sign*speed,0)
                    else:self.assertAlmostEqual(sign*speed,6)
                    self.assertAlmostEqual(m.release(stamp),sign*6)
                    self.assertEqual(path,list(m.samples))

    def test_subcell_wobble_preserves_support_until_cumulative_reversal(self):
        for sign in (-1,1):
            m=self.stroke(sign,6)
            m.halves[-1]=.002
            for i in (1,2):
                m.move(m.angle-sign*.0021,10.064+i*.008,half_width=.002)
                self.assertEqual(m.accepts_lift(sign*.008*6*NOMINAL_OMEGA,10.072+i*.008),i==1)

    def test_lift_after_short_reverse_drag_for_one_to_five_fingers(self):
        for response in SCRATCH_RESPONSES:
            for count in range(1,6):
                for sign in (-1,1):
                    g=Geometry(overview_zoom=.3,zoom_compensation=False)
                    g.scratch_response=response
                    c=Controls(Audio(),lambda _:None,g);c.tracking=False
                    def report(phase,t,travel):
                        for ident in range(count):
                            angle=ident*.7+sign*travel*NOMINAL_OMEGA
                            x,y=g.overview_project(65*math.cos(angle),65*math.sin(angle))
                            c.touch([phase,ident,x,y],t,geometry=g,record_only=True)
                        c.flush_grip()
                    report('down',10,0)
                    for i in range(1,9):report('move',10+i*.008,i*.008*6)
                    report('move',10.072,.064*6-.008)
                    before=sum(v for k,v in c.audio.calls if k==11)
                    report('up',10.080,.064*6-.008+.008*6)
                    self.assertAlmostEqual(before,sum(v for k,v in c.audio.calls if k==11))
                    self.assertAlmostEqual(sign*c.last_release['speed'],-1)
                    self.assertFalse(c.contacts)

    def test_pre_stop_speed_cannot_support_a_new_fast_lift(self):
        for old in (-6,6):
            for new in (-6,6):
                m=self.stroke(1,old)
                m.move(m.angle,10.072)
                for i in range(1,4):
                    stamp=10.072+i*.008
                    step=new*.008*NOMINAL_OMEGA
                    self.assertEqual(m.accepts_lift(step,stamp),i==3)
                    m.move(m.angle+step,stamp)
                    self.assertAlmostEqual(m.release(stamp),new,places=7)
                    self.assertAlmostEqual(m.release(stamp,guard_lift=True),new if i==3 else 0,places=7)

    def test_discarded_moves_cannot_restart_a_stop_or_hide_reordered_lift(self):
        for sign in (-1,1):
            for gap in (.001,.004,.008,.012):
                for spike in (-.3,.3):
                    m=self.stroke(sign);stop=10.064+gap
                    m.move(m.angle,stop)
                    for i in (1,2):
                        stamp=stop+i*.001
                        m.move(m.angle+spike,stamp)
                        before=(list(m.samples),list(m.halves),m.travel)
                        self.assertEqual(m.release(stamp,guard_lift=True),0)
                        self.assertEqual((list(m.samples),list(m.halves),m.travel),before)
            m=self.stroke(sign);m.move(m.angle+sign*.3,10.068)
            self.assertEqual(m.release(10.067,guard_lift=True),0)
            self.assertAlmostEqual(m.release(10.068,guard_lift=True),sign)

    def test_stationary_report_before_final_move_spike_stops_whole_grip(self):
        for response in SCRATCH_RESPONSES:
            for count in range(1,6):
                for sign in (-1,1):
                    g=Geometry(overview_zoom=.3,zoom_compensation=False)
                    g.scratch_response=response
                    a=Audio();c=Controls(a,lambda _:None,g);c.tracking=False
                    def report(phase,t,travel):
                        for ident in range(count):
                            angle=ident*.7+sign*travel
                            x,y=g.overview_project(65*math.cos(angle),65*math.sin(angle))
                            c.touch([phase,ident,x,y],t,geometry=g,record_only=True)
                        c.flush_grip()
                    report('down',10,0)
                    for i in range(1,9):report('move',10+i*.008,i*.008*NOMINAL_OMEGA)
                    report('move',10.068,.064*NOMINAL_OMEGA)
                    report('move',10.069,.064*NOMINAL_OMEGA+.3)
                    before=[v for k,v in a.calls if k==11]
                    report('up',10.070,.064*NOMINAL_OMEGA+.3)
                    self.assertEqual([v for k,v in a.calls if k==11],before)
                    self.assertEqual([v for k,v in a.calls if k==13],[0])
                    self.assertEqual(c.last_release['speed'],0)
                    self.assertFalse(c.contacts)

    def test_up_spike_is_rejected_only_without_compensation_for_one_to_five_fingers(self):
        for response in SCRATCH_RESPONSES:
            for compensated in (False,True):
                for count in range(1,6):
                    for sign in (-1,1):
                        g=Geometry(overview_zoom=.3,zoom_compensation=compensated)
                        g.scratch_response=response
                        a=Audio();c=Controls(a,lambda _:None,g);c.tracking=False
                        def touch(phase,ident,angle,t):
                            x,y=g.overview_project(65*math.cos(angle),65*math.sin(angle))
                            c.touch([phase,ident,x,y],t,geometry=g,record_only=True)
                        for ident in range(count):touch('down',ident,ident*.7,10)
                        for i in range(1,9):
                            for ident in range(count):touch('move',ident,ident*.7+sign*i*.008*NOMINAL_OMEGA,10+i*.008)
                        c.flush_grip();before=sum(v for k,v in a.calls if k==11)
                        for ident in range(count):touch('up',ident,ident*.7+sign*(.064*NOMINAL_OMEGA+.25),10.065)
                        after=sum(v for k,v in a.calls if k==11)
                        self.assertFalse(c.contacts);self.assertIsNone(c.grip)
                        speed=[v for k,v in a.calls if k==13][-1]
                        if not compensated:
                            self.assertAlmostEqual(after,before,places=7)
                            self.assertLessEqual(abs(speed),1.1)
                            self.assertGreater(speed*sign,0)
                        else:self.assertGreater((after-before)*sign,0)

    def test_pending_compensation_uses_current_grips_law(self):
        g=Geometry(overview_zoom=.3,zoom_compensation=False)
        c=Controls(Audio(),lambda _:None,g);c.tracking=False
        def touch(phase,angle,t):
            c.touch([phase,1,*g.overview_project(65*math.cos(angle),65*math.sin(angle))],t,geometry=g,record_only=True)
        touch('down',0,10)
        for i in range(1,9):touch('move',i*.008*NOMINAL_OMEGA,10+i*.008)
        c.request_zoom_compensation(True)
        self.assertFalse(g.compensates_zoom)
        before=sum(v for k,v in c.audio.calls if k==11)
        touch('up',.064*NOMINAL_OMEGA+.25,10.065)
        self.assertAlmostEqual(sum(v for k,v in c.audio.calls if k==11),before)
        self.assertLessEqual(abs(c.last_release['speed']),1.1)

if __name__=='__main__':unittest.main()
