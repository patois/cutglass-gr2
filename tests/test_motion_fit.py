# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from motion import Motion,NOMINAL_OMEGA


class Tests(unittest.TestCase):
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
