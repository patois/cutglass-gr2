# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import math
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from motion import Motion,NOMINAL_OMEGA
class Tests(unittest.TestCase):
    def gesture(self,speed,acceleration=0):
        m=Motion(0,10)
        for i in range(1,7):
            t=i*.01;m.move((speed*t+.5*acceleration*t*t)*NOMINAL_OMEGA,10+t)
        return m
    def test_sparse_cell_steps_keep_source_time(self):
        m=Motion(0,10,half_width=.002)
        for n in range(1,8):
            m.move(n*.003,10+n*.15,half_width=.002)
            self.assertAlmostEqual(m.interval,.15)
            self.assertAlmostEqual(m.path_velocity,.003/.15/NOMINAL_OMEGA)

    def test_signed_momentum(self):
        for speed in (-2,-1,1,2):self.assertAlmostEqual(self.gesture(speed).release(10.06),speed,places=5)
    def test_three_steady_intervals_end_the_initial_push(self):
        for sign in (-1,1):
            for epoch in (0.,86400.,1e8):
                for intervals in ((.008,)*4,(.009,.006,.010,.008)):
                    m=Motion(0,epoch,.002)
                    t=epoch
                    for rate,dt in zip((.25,6,6,6),intervals):
                        t+=dt
                        dx=sign*rate*dt*NOMINAL_OMEGA
                        m.move(m.angle+dx,t,dx,.002)
                    held=m.travel,m.path_velocity,tuple(m.samples)
                    for guard in (True,False):
                        for delay in (0.,.004,.008):
                            self.assertAlmostEqual(m.release(t+delay,guard_lift=guard),6*sign,delta=.00002)
                        self.assertEqual(m.release(t+.05,guard_lift=guard),0)
                    self.assertEqual((m.travel,m.path_velocity,tuple(m.samples)),held)

    def test_braking_into_a_slower_steady_stroke_keeps_momentum(self):
        for sign in (-1,1):
            for epoch in (0.,86400.,1.e8):
                for intervals in ((.008,)*7,(.006,.010,.008,.009,.006,.010,.008)):
                    for slow in (.25,1.,1.5):
                        m=Motion(0,epoch);t=epoch
                        for rate,dt in zip((6,6,6,6,slow,slow,slow),intervals):
                            t+=dt
                            dx=sign*rate*dt*NOMINAL_OMEGA
                            m.move(m.angle+dx,t,dx)
                        held=m.travel,m.path_velocity,tuple(m.samples)
                        for guard in (True,False):
                            for delay in (0.,.002,.006):
                                self.assertAlmostEqual(m.release(t+delay,guard_lift=guard),slow*sign,delta=.00002)
                            self.assertEqual(m.release(t+.05,guard_lift=guard),0)
                        self.assertEqual((m.travel,m.path_velocity,tuple(m.samples)),held)
                        m.move(m.angle,t+.008)
                        self.assertEqual(m.release(t+.009),0)

    def test_uncertain_or_too_short_steps_cannot_force_a_release(self):
        for sign in (-1,1):
            for half,dt in ((.022,.008),(0,.0008)):
                m=Motion(0,0,half)
                for i,rate in enumerate((6,6,6,6,.5,.5,.5),1):
                    dx=sign*rate*dt*NOMINAL_OMEGA
                    m.move(m.angle+dx,i*dt,dx,half)
                self.assertEqual(m.release(i*dt),0)

    def test_endpoint_cells_resolve_glides_and_brakes(self):
        for sign in (-1,1):
            for half,fast,tail,low,high in ((.006,6,(.5,.5,.5),.35,.5),
                                            (.01,3,(3,2,1),.5,1.6)):
                m=Motion(0,10,half)
                for i,rate in enumerate((fast,)*4+tail,1):
                    dx=sign*rate*.008*NOMINAL_OMEGA
                    m.move(m.angle+dx,10+i*.008,dx,half)
                speed=sign*m.release(10+i*.008)
                self.assertGreater(speed,low)
                self.assertLess(speed,high)

    def test_rounded_pixel_lifts_across_the_record(self):
        from geometry import Geometry
        g=Geometry(overview_zoom=.17,zoom_compensation=False)
        for fast,tail,target,limit in ((6,(0,0,0),0,0),(6,(1,.5,.1),0,0),
                                        (6,(.5,)*3,.5,.36),(6,(1,)*3,1,.21),
                                        (3,(2.5,1.5,.5),0,1.0),(3,(3,2,1),.5,1.0)):
            errors=[]
            for k in range(120):
                angle=math.tau*k/120
                for j,rate in enumerate((0,)+(fast,)*4+tail):
                    angle+=rate*.008*NOMINAL_OMEGA
                    x,y=g.overview_project(75*math.cos(angle),75*math.sin(angle))
                    contact,noise=g.quantized_sample(round(x),round(y),0,(1,1))
                    half=noise[1]*NOMINAL_OMEGA/48000
                    if j==0:m=Motion(contact[0],0,half)
                    else:m.move(contact[0],j*.008,half_width=half)
                speed=m.release(.056,guard_lift=True)
                self.assertGreaterEqual(speed,0)
                errors.append(abs(speed-target))
            self.assertLessEqual(sum(errors)/len(errors),limit,tail)

    def test_two_confirmed_speed_drops_continue_braking_until_lift(self):
        for sign in (-1,1):
            for epoch in (0.,86400.,1.e7):
                for intervals in ((.008,)*3,(.006,.010,.008)):
                    for final in (0.,.5):
                        m=Motion(0,epoch);t=0.
                        for dt in (.008,)*4+intervals:
                            rate=3 if t<.032 else final+125*(.032+sum(intervals)-t-dt/2)
                            t+=dt
                            dx=sign*rate*dt*NOMINAL_OMEGA
                            m.move(m.angle+dx,epoch+t,dx)
                        before=tuple(m.samples),m.travel,m.path_velocity
                        previous=math.inf
                        for gap in (0.,.002,.004,.006):
                            for guard in (True,False):
                                actual=m.release(epoch+t+gap,guard_lift=guard)
                                self.assertGreaterEqual(sign*actual,0)
                                self.assertLessEqual(sign*actual,previous+1e-8)
                                if gap<=.002 or not final:
                                    self.assertAlmostEqual(actual,sign*max(0,final-125*gap),delta=.00001)
                                previous=sign*actual
                        self.assertEqual((tuple(m.samples),m.travel,m.path_velocity),before)

    def test_quantized_braking_from_steady_speed_uses_midpoint_times(self):
        for sign in (-1,1):
            for tail in ((.008,)*3,(.006,.010,.008),(.010,.006,.008)):
                for final in (0.,.5):
                    m=Motion(0.,100.,.009);t=0.
                    for dt in (.008,)*4+tail:
                        rate=3 if t<.032 else final+125*(.032+sum(tail)-t-dt/2)
                        t+=dt
                        dx=sign*rate*dt*NOMINAL_OMEGA
                        m.move(m.angle+dx,100+t,dx,.009)
                    previous=final+.33
                    for gap in (0.,.002,.006,.009):
                        speed=sign*m.release(100+t+gap,guard_lift=True)
                        self.assertGreaterEqual(speed,0)
                        self.assertLessEqual(speed,previous+1e-8)
                        previous=speed
                    self.assertEqual(m.release(100+t+.04),0)

    def test_rounded_brake_with_unresolved_final_step(self):
        # Synthetic 75 mm radius-locked arcs at combined zoom. Speeds
        # and cell half-widths relative to nominal travel in 8 ms.
        for rates,widths in (
            ((3.087,2.6225,3.1355,3.2713,2.1156,1.6304,.7000),
             (.2602,.2824,.2996,.3180,.3346,.3438,.3500,.3525)),
            ((3.0878,3.1338,3.1346,2.7785,2.5955,1.1609,.6986),
             (.2602,.2809,.3014,.3195,.3336,.3448,.3493,.3518))):
            for sign in (-1,1):
                scale=.008*NOMINAL_OMEGA
                m=Motion(0,10,widths[0]*scale)
                for j,rate in enumerate(rates,1):
                    dx=sign*rate*scale
                    m.move(m.angle+dx,10+j*.008,dx,widths[j]*scale)
                previous=.5
                for gap in (0,.002,.006,.010,.016,.040):
                    value=sign*m.release(10.056+gap,guard_lift=True)
                    self.assertGreaterEqual(value,0)
                    self.assertLessEqual(value,previous+1e-8)
                    previous=value
                self.assertAlmostEqual(previous,0)

    def test_easing_brake_keeps_the_glide_after_a_fast_drop(self):
        for sign in (-1,1):
            for cell in (0.,.003,.009):
                m=Motion(0.,10,cell/2)
                for j in range(1,7):
                    t=.012*j
                    # Four steady intervals, then ease exponentially toward 1x.
                    tail=max(0.,t-.048)
                    travel=4*min(t,.048)+tail+.018*(1-math.exp(-tail/.006))
                    angle=sign*travel*NOMINAL_OMEGA
                    if cell:angle=round(angle/cell)*cell
                    m.move(angle,10+t,half_width=cell/2)
                expected=1+3*math.exp(-.030/.006)
                speed=sign*m.release(10.078)
                self.assertGreaterEqual(speed,expected)
                self.assertAlmostEqual(speed,sign*(m.velocity+m.acceleration*.006))

    def test_single_drop_or_uncertain_deceleration_does_not_force_braking(self):
        for sign in (-1,1):
            for half,tail in ((.014,(3,2,1)),(0,(3,3,1)),(0,(2,1,1.5))):
                m=Motion(0,10,half)
                for i,rate in enumerate((3,3,3,3,*tail),1):
                    dx=sign*rate*.008*NOMINAL_OMEGA
                    m.move(m.angle+dx,10+i*.008,dx,half)
                self.assertAlmostEqual(m.release(10+i*.008),m.velocity)

    def test_uneven_acceleration_keeps_fitted_lift_prediction(self):
        for sign in (-1,1):
            for accel in (5,30,120):
                m=Motion(0,10)
                t=0.
                for dt in (.006,.009,.012,.008,.01):
                    t+=dt
                    m.move(sign*(t+.5*accel*t*t)*NOMINAL_OMEGA,10+t)
                velocity,acceleration=m.fit(list(m.samples))
                for gap in (0.,.004,.008):
                    self.assertAlmostEqual(m.release(10+t+gap),velocity+gap*acceleration)

    def test_accelerating_push(self):
        m=self.gesture(.5,12)
        self.assertGreater(m.acceleration,5)
        self.assertGreater(m.release(10.06),1)
    def test_stale_movement_cannot_fling(self):self.assertEqual(self.gesture(3).release(10.2),0)
    def test_wrap_does_not_reverse(self):
        m=Motion(3.1,10)
        self.assertAlmostEqual(m.move(-3.1,10.02),math.tau-6.2)
    def test_source_interval_is_independent_of_call_arrival(self):
        m=Motion(0,10);m.move(.1,10.016)
        self.assertAlmostEqual(m.interval,.016)
        m.move(.2,10.032);self.assertAlmostEqual(m.interval,.016)
    def test_spindle_crossing_cannot_fling_or_jump(self):
        m=self.gesture(2);m.suspend(2,10.07)
        self.assertEqual(m.release(10.075),0)
        self.assertEqual(m.move(-2,10.08),0)
        self.assertEqual(m.release(10.08),0)
        self.assertAlmostEqual(m.move(-1.9,10.096),.1)
    def test_reordered_source_frame_cannot_create_release_spin(self):
        m=self.gesture(2);m.move(.8,10.05)
        self.assertEqual(m.release(10.065),0)
    def test_long_hold_does_not_slow_the_next_stroke(self):
        m=self.gesture(2);old=m.angle
        m.move(old+.02,11)
        self.assertGreater(m.interval,.004);self.assertLess(m.interval,.025)
        self.assertLess(len(m.samples),3)
        self.assertEqual(m.release(11.001),0)
        for i in range(1,5):m.move(old+.02+i*.012*.5*NOMINAL_OMEGA,11+i*.012)
        self.assertAlmostEqual(m.release(11.048),.5,delta=.1)
    def test_stationary_reports_cannot_invent_release_momentum(self):
        for speed in (-2,-1,1,2):
            for count in (1,2,3):
                m=self.gesture(speed)
                for i in range(count):m.move(m.angle,10.06+(i+1)*.012)
                self.assertEqual(m.release(10.06+count*.012),0)
    def test_unreported_hold_reduces_stale_momentum_continuously(self):
        for speed in (-2,-1,1,2):
            m=self.gesture(speed)
            for intervals,weight in ((.5,1),(1,1),(1.25,.84375),(1.5,.5),(1.75,.15625),(2,0),(3,0)):
                self.assertAlmostEqual(m.release(10.06+m.cadence*intervals),speed*weight,places=6)
            self.assertEqual(m.release(10.059),0)
    def test_new_stroke_after_stationary_reports_restores_signed_momentum(self):
        m=self.gesture(1)
        for i in range(3):m.move(m.angle,10.06+(i+1)*.012)
        for i in range(6):m.move(m.angle-.012*NOMINAL_OMEGA,10.096+(i+1)*.012)
        self.assertAlmostEqual(m.release(10.168),-1,delta=.1)
    def test_restart_uses_only_travel_since_last_explicit_stop(self):
        for old in (-1.9,-1.,.2,1.9):
            for new in (-1.9,-1.,-.2,.2,1.,1.9):
                for dt in (.008,.010,.012):
                    m=self.gesture(old)
                    m.move(m.angle,10.07,half_width=.002)
                    for n in (1,2,3):
                        stamp=10.07+n*dt
                        m.move(m.angle+new*dt*NOMINAL_OMEGA,stamp,half_width=.002)
                        for guard in (True,False):
                            self.assertAlmostEqual(m.release(stamp,guard_lift=guard),new,places=7)

    def test_expired_spin_stays_stopped_on_a_cell_scale_lift(self):
        for origin in (10.,1e6):
            for old in (-6,6):
                for gap in (.021,.035,.050):
                    for wobble in (-.004,-.001,.001,.004):
                        for new in (-.75,.75):
                            m=Motion(0,origin,.002)
                            for i in range(1,9):
                                m.move(i*.008*NOMINAL_OMEGA*old,origin+i*.008,half_width=.002)
                            now=origin+.064+gap
                            self.assertEqual(m.release(now),0)
                            before=m.travel
                            m.move(m.angle+wobble,now,half_width=.002)
                            self.assertAlmostEqual(m.travel,before+wobble)
                            path=list(m.samples)
                            self.assertEqual(m.release(now),0)
                            self.assertEqual(m.release(now,guard_lift=True),0)
                            self.assertFalse(m.accepts_lift(old*.008*NOMINAL_OMEGA,now+.008))
                            self.assertEqual(list(m.samples),path)
                            for i in range(1,4):
                                m.move(m.angle+new*.008*NOMINAL_OMEGA,now+i*.008,half_width=.002)
                                self.assertAlmostEqual(m.release(now+i*.008,guard_lift=True),new,places=7)

    def test_quiet_report_uses_final_grip_position_and_preserves_sparse_travel(self):
        from multi_grip import GripMotion
        m=GripMotion(0,10,.002)
        for i in range(1,9):m.move(i*.008*NOMINAL_OMEGA,10+i*.008,half_width=.002)
        m.move(m.angle+.001,10.09,half_width=.002)
        self.assertEqual(m.release(10.09),0)
        m.move(m.angle-.027,10.09,half_width=.002)
        self.assertAlmostEqual(m.release(10.09),-1/NOMINAL_OMEGA)
        slow=Motion(0,10,.002)
        for i in range(1,6):slow.move(i*.003,10+i*.025,half_width=.002)
        self.assertAlmostEqual(slow.release(10.125),.003/.025/NOMINAL_OMEGA)

    def test_delayed_restart_keeps_the_last_confirmed_pause(self):
        from multi_grip import GripMotion
        for origin in (10.,1e6):
            for old in (-6.,6.):
                for new in (-1.,-.25,.25,1.):
                    m=GripMotion(0,origin,.002)
                    for i in range(1,9):
                        m.move(i*.008*NOMINAL_OMEGA*old,origin+i*.008,half_width=.002)
                    m.move(m.angle+.001,origin+.085,half_width=.002)
                    m.move(m.angle+.008*NOMINAL_OMEGA*new,origin+.093,half_width=.002)
                    # First finger suggests a second pause. Its peer
                    # completes the moving endpoint at the same timestamp.
                    stamp=origin+.117
                    m.move(m.angle+.001,stamp,half_width=.002)
                    self.assertEqual(m.release(stamp),0)
                    m.move(m.angle-.001+.024*NOMINAL_OMEGA*new,stamp,half_width=.002)
                    for guard in (True,False):
                        self.assertAlmostEqual(m.release(stamp,guard_lift=guard),new,places=7)
                    m.suspend(m.angle,stamp)
                    self.assertEqual(m.release(stamp),0)

    def test_pixel_jitter_has_bounded_release(self):
        m=Motion(0,10)
        for i in range(1,7):m.move((1 if i%2 else -1)*.001,10+i*.01)
        self.assertLess(abs(m.release(10.06)),.1)
    def test_release_uses_fresh_reversal_instead_of_previous_stroke(self):
        for sign in (-1,1):
            for count in (1,2,3):
                m=self.gesture(sign);angle=m.angle
                for i in range(1,count+1):m.move(angle-sign*.01*i*NOMINAL_OMEGA,10.06+i*.01)
                self.assertAlmostEqual(m.release(10.06+count*.01),-sign,places=6)
    def test_encoded_cell_wobble_does_not_confirm_a_reversal(self):
        half=.002;m=Motion(0,10,half)
        for i in range(1,7):m.move(i*.01*NOMINAL_OMEGA,10+i*.01,half_width=half)
        m.move(m.angle-.001,10.07,half_width=half)
        points,direction=m.release_run();self.assertEqual(direction,1);self.assertEqual(len(points),len(m.samples))
        self.assertGreater(m.release(10.07),0)
        m=Motion(0,10,half)
        for i in range(1,7):m.move((1 if i%2 else -1)*half/2,10+i*.01,half_width=half)
        self.assertEqual(m.release(10.06),0)
    def test_stop_requires_new_travel_outside_cell_before_releasing(self):
        for sign in (-1,1):
            for turn in (-1,1):
                m=self.gesture(sign)
                m.move(m.angle,10.062,half_width=.002)
                for i in range(1,5):
                    m.move(m.angle+turn*.001,10.062+i*.002,half_width=.002)
                    self.assertEqual(m.release(10.062+i*.002),0)
                # Five individually ambiguous steps establish a fresh stroke.
                m.move(m.angle+turn*.001,10.072,half_width=.002)
                self.assertGreater(m.release(10.072)*turn,0)
                m.move(m.angle,10.074,half_width=.003)
                m.move(m.angle+turn*.004,10.076,half_width=.001)
                self.assertEqual(m.release(10.076),0)
                m.move(m.angle+sign*.2,10.077,half_width=.001)
                self.assertEqual(m.release(10.077,guard_lift=True),0)

    def test_acceleration_cannot_predict_an_unreported_reverse_flick(self):
        for sign in (-1,1):
            m=self.gesture(sign,-sign*16)
            self.assertEqual(m.release(10.07),0)
    def test_release_bounds_stay_aligned_across_resets_and_long_history(self):
        m=Motion(0,10,.001)
        for i in range(1,100):
            m.move(i*.01,10+i*.01,half_width=.001)
            self.assertEqual(len(m.samples),len(m.halves))
        m.move(m.angle+.1,12,half_width=.002);self.assertEqual(len(m.samples),len(m.halves))
        m.move(m.angle+.01,11.9,half_width=.003);self.assertEqual(len(m.samples),1);self.assertEqual(list(m.halves),[.003])
        m.suspend(m.angle,13,.004);self.assertEqual(list(m.halves),[.004])
        m.move(m.angle+.1,13.01,half_width=.005);self.assertEqual(list(m.halves),[.005])
        self.assertEqual(m.release(13.01),0)
if __name__=='__main__':unittest.main()
