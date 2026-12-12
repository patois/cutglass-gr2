# SPDX-License-Identifier: MIT
"""Angular motion estimation in source time; audio displacement stays unfiltered."""
from collections import deque
import math
import time

NOMINAL_OMEGA=math.tau/1.8

class Motion:
    def __init__(self,angle,stamp=None):
        self.angle=angle;self.travel=0;self.samples=deque(maxlen=32)
        self.samples.append((self.stamp(stamp),0));self.last_motion=self.samples[-1][0];self.last_step=0
        self.velocity=0;self.acceleration=0;self.path_velocity=0;self.interval=.008;self.cadence=.012;self.suspended=False
    @staticmethod
    def stamp(value):
        return float(value) if type(value) in (float,int) and math.isfinite(value) else time.monotonic()
    def move(self,angle,stamp=None,delta_override=None):
        t=self.stamp(stamp)
        if self.suspended:
            self.angle=angle;self.samples.clear();self.samples.append((t,self.travel));self.suspended=False
            self.velocity=self.acceleration=self.path_velocity=0;self.last_step=0;self.last_motion=t
            return 0
        elapsed=t-self.samples[-1][0]
        if elapsed>.05:
            # The feed reports coordinate changes, not repeated stationary
            # samples. A held gap is not the duration of the next movement.
            self.samples.clear();self.samples.append((t-self.cadence,self.travel))
            elapsed=self.cadence
        elif 0<elapsed<=.025:self.cadence=max(.004,min(.02,self.cadence*.9+elapsed*.1))
        if elapsed>0:self.interval=max(.002,min(.05,elapsed))
        delta=math.atan2(math.sin(angle-self.angle),math.cos(angle-self.angle)) if delta_override is None else delta_override
        self.angle=angle;self.travel+=delta;self.last_step=delta
        if abs(delta)>1e-10:self.last_motion=t
        if t>self.samples[-1][0]:self.samples.append((t,self.travel))
        else:
            self.samples.clear();self.samples.append((t,self.travel));self.velocity=self.acceleration=self.path_velocity=0
        while len(self.samples)>2 and t-self.samples[0][0]>.065:self.samples.popleft()
        self.estimate()
        return delta
    def suspend(self,angle,stamp=None):
        self.angle=angle;self.samples.clear();self.samples.append((self.stamp(stamp),self.travel))
        self.velocity=self.acceleration=self.path_velocity=0;self.suspended=True;self.last_step=0;self.last_motion=self.samples[-1][0]
    @staticmethod
    def fit(samples,minimum_curve_samples=4,curvature_prior=.01):
        if len(samples)<2:return 0,0
        end=samples[-1][0];span=end-samples[0][0]
        if span<.006:return 0,0
        # Local quadratic least squares estimates end velocity and acceleration.
        # Normalize time to avoid ill-conditioning in sub-second touch windows.
        # A small curvature prior prevents pixel noise becoming a release flick.
        rows=[((t-end)/span,y-samples[-1][1]) for t,y in samples]
        degree=3 if len(rows)>=minimum_curve_samples else 2
        matrix=[[sum(x**(i+j) for x,_ in rows) for j in range(degree)]+[sum(y*x**i for x,y in rows)] for i in range(degree)]
        if degree==3:matrix[2][2]+=curvature_prior
        for i in range(degree):
            pivot=max(range(i,degree),key=lambda j:abs(matrix[j][i]));matrix[i],matrix[pivot]=matrix[pivot],matrix[i]
            scale=matrix[i][i]
            if abs(scale)<1e-10:return 0,0
            matrix[i]=[x/scale for x in matrix[i]]
            for j in range(degree):
                if j!=i:
                    scale=matrix[j][i];matrix[j]=[a-scale*b for a,b in zip(matrix[j],matrix[i])]
        return matrix[1][-1]/span/NOMINAL_OMEGA,2*matrix[2][-1]/span**2/NOMINAL_OMEGA if degree==3 else 0
    def estimate(self):
        velocity,acceleration=self.fit(list(self.samples))
        self.velocity=max(-12,min(12,velocity));self.acceleration=max(-150,min(150,acceleration))
        horizon=max(.035,min(.08,self.interval*2.5))
        recent=[s for s in self.samples if s[0]>=self.samples[-1][0]-horizon]
        if len(recent)<2:recent=list(self.samples)[-2:]
        velocity,_=self.fit(recent,3,.001);self.path_velocity=max(-64,min(64,velocity))
    def release(self,stamp=None):
        now=self.stamp(stamp)
        gap=now-self.last_motion
        if self.suspended or len(self.samples)<3 or abs(self.last_step)<=1e-10 or gap<0:return 0
        # Coordinate-change feeds omit stationary frames. A fresh lift can
        # retain momentum; missing more than one recent report interval makes
        # the old derivative progressively less credible. Two intervals with
        # no angular movement mean stop, not an extrapolated backward flick.
        # Explicit radial/stationary reports already set last_step to zero.
        freshness=max(0,min(1,(2*self.cadence-gap)/self.cadence))
        freshness=freshness*freshness*(3-2*freshness)
        predicted=self.velocity+self.acceleration*max(0,min(.01,now-self.samples[-1][0]))
        return freshness*max(-12,min(12,predicted))
