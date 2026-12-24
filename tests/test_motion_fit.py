# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from motion import Motion,NOMINAL_OMEGA


class Tests(unittest.TestCase):
    def test_clock_origin_preserves_window_edges_and_turns(self):
        reference=None
        for epoch in (10.,100.,1e3,1e4,1e5,1e6,1e7):
            m=Motion(0,epoch);rates=[]
            for i in range(1,201):
                t=i*.005
                m.move(.25*math.sin(math.tau*7*t),epoch+t)
                if i>=13:self.assertEqual(len(m.samples),14)
                rates.append(m.path_velocity)
            if reference is None:reference=rates
            self.assertLess(max(abs(a-b) for a,b in zip(reference,rates)),.000002)
            for period,expected in ((.05,.05),(.050001,.012)):
                m=Motion(0,epoch);m.move(.2,epoch+period)
                self.assertAlmostEqual(m.interval,expected,places=8)
            for sign in (-1,1):
                for interval,expected in ((.006,-sign),(.005999,0)):
                    m=Motion(0,epoch)
                    for i in range(1,7):m.move(sign*NOMINAL_OMEGA*.01*i,epoch+.01*i)
                    m.move(m.angle-sign*NOMINAL_OMEGA*interval,epoch+.06+interval)
                    self.assertAlmostEqual(m.release(epoch+.068),expected,places=6)

    def test_lift_guard_preserves_exact_speed_thresholds(self):
        for epoch in (10.,100.,1e3,1e4,1e5,1e6,1e7):
            for sign in (-1,1):
                m=Motion(0,epoch)
                for i in range(1,7):m.move(sign*NOMINAL_OMEGA*.01*i,epoch+.01*i)
                for limit in (-2,3):
                    delta=sign*limit*NOMINAL_OMEGA*.01
                    self.assertTrue(m.accepts_lift(delta,epoch+.07))
                    self.assertFalse(m.accepts_lift(delta*1.00001,epoch+.07))
                m.move(m.angle-sign*2*NOMINAL_OMEGA*.01,epoch+.07)
                self.assertAlmostEqual(m.release(epoch+.072,guard_lift=True),-2*sign,places=6)

    def test_derivative_properties_refresh_on_motion_suspend_and_resume(self):
        m=Motion(0,10)
        self.assertEqual((m.velocity,m.acceleration),(0,0))
        for i in range(1,8):m.move(i*.02,10+i*.01)
        self.assertAlmostEqual(m.velocity,2/NOMINAL_OMEGA,places=9)
        self.assertAlmostEqual(m.acceleration,0,places=8)
        m.suspend(.14,10.08)
        self.assertEqual((m.acceleration,m.velocity),(0,0))
        m.move(.12,10.09)
        self.assertEqual((m.velocity,m.acceleration),(0,0))
        for i in range(1,8):m.move(.12-i*.03,10.09+i*.01)
        self.assertAlmostEqual(m.acceleration,0,places=8)
        self.assertAlmostEqual(m.velocity,-3/NOMINAL_OMEGA,places=9)
        m.move(-.2,10.09)
        self.assertEqual((m.velocity,m.acceleration),(0,0))

    def test_nonuniform_polynomial_derivatives_in_source_time(self):
        for epoch in (10.,174000.,1000000.):
            for sign in (-1,1):
                times=[0,.007,.019,.027,.043,.061]
                samples=[(epoch+t,sign*(.2+1.7*t+3.1*t*t)) for t in times]
                velocity,acceleration=Motion.fit(samples,curvature_prior=0)
                self.assertAlmostEqual(velocity,sign*(1.7+6.2*times[-1])/NOMINAL_OMEGA,places=7)
                self.assertAlmostEqual(acceleration,sign*6.2/NOMINAL_OMEGA,places=6)
        velocity,acceleration=Motion.fit([(10,.2),(10.012,.224)])
        self.assertAlmostEqual(velocity,2/NOMINAL_OMEGA)
        self.assertEqual(acceleration,0)

    def test_regularized_fit_satisfies_independent_residual_equations(self):
        for n in (3,8,16,32):
            for prior in (.001,.01):
                for sign in (-1,1):
                    samples=[(10+i*.008+(i%3)*.0004,sign*(.3*math.sin(i*.27)+.002*math.cos(i*2.7))) for i in range(n)]
                    velocity,acceleration=Motion.fit(samples,minimum_curve_samples=3,curvature_prior=prior)
                    span=samples[-1][0]-samples[0][0]
                    points=[((t-samples[-1][0])/span,y-samples[-1][1]) for t,y in samples]
                    b1=velocity*span*NOMINAL_OMEGA
                    b2=acceleration*span*span*NOMINAL_OMEGA/2
                    b0=sum(y-b1*x-b2*x*x for x,y in points)/n
                    residuals=[(x,b0+b1*x+b2*x*x-y) for x,y in points]
                    self.assertLess(abs(sum(r for x,r in residuals)),1e-10)
                    self.assertLess(abs(sum(x*r for x,r in residuals)),1e-10)
                    self.assertLess(abs(sum(x*x*r for x,r in residuals)+prior*b2),1e-10)
