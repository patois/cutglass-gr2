# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Raw angular motion and release estimation in source time."""
from collections import deque
import math
from statistics import median
import time

NOMINAL_OMEGA=math.tau/1.8

class Motion:
    def __init__(self,angle,stamp=None,half_width=0):
        self.projection_key=None;self.projection=None;self._quiet_reports=()
        self.angle=angle;self.travel=0;self.samples=deque(maxlen=32);self.fit_path=True
        # Bounds share the mapped angular units of the travel samples.
        self.halves=deque([self.bound(half_width)],maxlen=32)
        self.samples.append((self.stamp(stamp),0));self.last_motion=self.samples[-1][0];self.last_step=0
        self._full_estimate=(0,0);self.path_velocity=0;self.interval=.008;self.cadence=.012;self.suspended=False
    @staticmethod
    def stamp(value):
        return float(value) if type(value) in (float,int) and math.isfinite(value) else time.monotonic()
    @staticmethod
    def bound(value):
        return float(value) if type(value) in (float,int) and math.isfinite(value) and value>=0 else 0
    def move(self,angle,stamp=None,delta_override=None,half_width=0):
        t=self.stamp(stamp);half=self.bound(half_width)
        if self.suspended:
            self.angle=angle;self.samples.clear();self.samples.append((t,self.travel));self.suspended=False
            self.halves.clear();self.halves.append(half)
            self._full_estimate=(0,0);self.path_velocity=0;self.last_step=0;self.last_motion=t
            return 0
        delta=math.atan2(math.sin(angle-self.angle),math.cos(angle-self.angle)) if delta_override is None else delta_override
        elapsed=t-self.samples[-1][0]
        # Change-only coordinates can legitimately be hundreds of milliseconds
        # apart at sub-cell speeds. Preserve source time; never manufacture a
        # short movement interval after a quiet contact.
        # A source report exactly on a window boundary can round to
        # either side as the absolute clock grows. Allow for the two
        # timestamp roundings, without quantizing the measured interval.
        tolerance=2*math.ulp(t)
        if elapsed>.05+tolerance and (half+self.halves[-1]<=0 or abs(delta)>4*(half+self.halves[-1])):
            # A large new stroke after a held pause is not a sub-cell step.
            previous_half=self.halves[-1];self.samples.clear();self.samples.append((t-self.cadence,self.travel))
            self.halves.clear();self.halves.append(previous_half);elapsed=self.cadence
        # Record the pause against the cadence *before* this report. A
        # multi-finger report can still revise the endpoint at the same time.
        # Near the label, even a steady stroke can advance less than
        # one cell per report. A doubled interval also signals a pause,
        # without treating an unchanged sparse report rate as a stop.
        if (elapsed+tolerance>=2*self.cadence and len(self.samples)>1 and
                (elapsed+tolerance>=2*self.interval or
                 abs(self.last_step)>self.halves[-2]+self.halves[-1]+1e-10)):
            # A later long interval can contain real movement. Keep earlier
            # pause candidates until their endpoints leave the fit window.
            # Immutable timestamps also survive copying into a shared grip.
            oldest=self.samples[0][0]
            self._quiet_reports=(t,)+tuple(q for q in self._quiet_reports if q>oldest)
        elif elapsed<=0:self._quiet_reports=()
        if 0<elapsed<=.025+tolerance:self.cadence=max(.004,min(.02,self.cadence*.9+elapsed*.1))
        if elapsed>0:self.interval=max(.002,min(1.,elapsed))
        self.angle=angle;self.travel+=delta;self.last_step=delta
        if abs(delta)>1e-10:self.last_motion=t
        if t>self.samples[-1][0]:self.samples.append((t,self.travel));self.halves.append(half)
        else:
            self.samples.clear();self.samples.append((t,self.travel));self._full_estimate=(0,0);self.path_velocity=0
            self.halves.clear();self.halves.append(half)
        while len(self.samples)>2 and t-self.samples[0][0]>.065+tolerance:self.samples.popleft();self.halves.popleft()
        self.estimate()
        return delta
    def suspend(self,angle,stamp=None,half_width=0):
        self._quiet_reports=()
        self.angle=angle;self.samples.clear();self.samples.append((self.stamp(stamp),self.travel))
        self.halves.clear();self.halves.append(self.bound(half_width))
        self._full_estimate=(0,0);self.path_velocity=0;self.suspended=True;self.last_step=0;self.last_motion=self.samples[-1][0]
    @staticmethod
    def fit(samples,minimum_curve_samples=4,curvature_prior=.01):
        n=len(samples)
        if n<2:return 0,0
        end=samples[-1][0];span=end-samples[0][0]
        if span<.006 and (span<=0 or span<.006-2*math.ulp(end)):return 0,0
        # A two-point linear fit reduces to the measured secant. This is
        # common on the first drag and sparse coordinate-change reports.
        if n==2 and minimum_curve_samples>2:
            return (samples[-1][1]-samples[0][1])/span/NOMINAL_OMEGA,0.
        # Local quadratic least squares estimates end velocity and acceleration.
        # Normalize time to avoid ill-conditioning in sub-second touch windows.
        # A small curvature prior prevents pixel noise becoming a release flick.
        degree=3 if n>=minimum_curve_samples else 2
        # Form the same normalized normal equations in one source traversal.
        # Avoid repeated powers, generators and temporary sample tuples on
        # the input thread; retain the intercept and curvature regularizer.
        sx=sxx=sxxx=sxxxx=sy=sxy=sxxy=0.
        last=samples[-1][1]
        for t,y in samples:
            x=(t-end)/span;y-=last;xx=x*x
            sx+=x;sxx+=xx;sy+=y;sxy+=x*y
            if degree==3:sxxx+=xx*x;sxxxx+=xx*xx;sxxy+=xx*y
        # Eliminate the intercept, then solve the remaining symmetric
        # system directly. This runs for every active record report.
        xx=sxx-sx*sx/n
        xy=sxy-sx*sy/n
        if xx<1e-10:return 0,0
        curve=0.
        if degree==3:
            cross=sxxx-sx*sxx/n
            residual=sxxxx+curvature_prior-sxx*sxx/n-cross*cross/xx
            if residual<1e-10:return 0,0
            curve=(sxxy-sxx*sy/n-cross*xy/xx)/residual
            xy-=cross*curve
        return xy/xx/span/NOMINAL_OMEGA,2*curve/span**2/NOMINAL_OMEGA
    def estimate(self):
        if not self.fit_path:
            # Multi-contact anchors still keep position/time/uncertainty; only
            # the combined grip publishes a trajectory derivative.
            self._full_estimate=None;return
        # Playback uses the path fit below; release() fits its own signed run.
        # Keep the full-window derivative API without fitting unused values on
        # every input report.
        self._full_estimate=None
        recent=self.samples
        if len(recent)>2:
            horizon=self.interval*2.5
            if horizon<.035:horizon=.035
            elif horizon>.08:horizon=.08
            end=recent[-1][0]
            cutoff=end-horizon-2*math.ulp(end)
            recent=[s for s in recent if s[0]>=cutoff]
            if len(recent)<2:recent=(self.samples[-2],self.samples[-1])
        velocity,_=self.fit(recent,3,.001);self.path_velocity=max(-64,min(64,velocity))
    def _full_derivatives(self):
        if self._full_estimate is None:
            velocity,acceleration=self.fit(list(self.samples))
            self._full_estimate=(max(-12,min(12,velocity)),max(-150,min(150,acceleration)))
        return self._full_estimate
    @property
    def velocity(self):return self._full_derivatives()[0]
    @property
    def acceleration(self):return self._full_derivatives()[1]
    @staticmethod
    def lift_prefix(points,bounds):
        # Release-only policy: an isolated >2x terminal interval must be
        # supported by recent movement. Three coherent fast intervals qualify;
        # one or two lift-centroid spikes cannot establish a fast spin.
        end=len(points)
        while end>1:
            dt=points[end-1][0]-points[end-2][0]
            delta=points[end-1][1]-points[end-2][1]
            if dt<=0:
                end-=1;continue
            # Compare the slowest possible last interval to the fastest
            # supported history within clock rounding. Exactly 2x must not
            # alternate between a reversal and the preceding stroke.
            rounding=2*math.ulp(points[end-1][0])
            speed=abs(delta)/(dt+rounding)/NOMINAL_OMEGA
            # A supported stroke can only raise the minimum speed limit.
            if speed<=2:break
            direction=1 if delta>0 else -1
            # Walk back from the last measured point. A stroke before a
            # confirmed reversal cannot support a jump back on lift. Compare
            # cumulative movement so individual cell jitters do not split it.
            rates=[];extreme=end-2
            for i in range(end-2,max(0,end-6),-1):
                elapsed=points[i][0]-points[i-1][0]
                movement=points[i][1]-points[i-1][1]
                if abs(movement)<=1e-10:break
                back=direction*(points[i-1][1]-points[extreme][1])
                if back>bounds[i-1]+bounds[extreme]+1e-10:break
                if back<=0:extreme=i-1
                if elapsed>0:
                    interval=elapsed-rounding if elapsed>rounding else elapsed
                    rates.append(max(0,direction*movement/interval/NOMINAL_OMEGA))
            support=median(rates) if len(rates)>=2 else 0
            if len(rates)==2:
                # The median of just two speeds is their mean. A single
                # unsupported jump can otherwise validate a second one.
                previous=direction*(points[end-2][1]-points[end-3][1])
                duration=points[end-2][0]-points[end-3][0]+rounding
                if previous>max(2,3*rates[1])*duration*NOMINAL_OMEGA:support=0
            if speed<=3*support:break
            end-=1
        return end
    def _release_start(self):
        # A report within the last coordinate cell after momentum expired
        # cannot revive the old stroke. Preserve the actual drag history.
        quiet=self._quiet_reports
        if quiet and quiet[0]>self.samples[0][0]:
            for i in range(len(self.samples)-1,0,-1):
                if (self.samples[i][0] in quiet and
                        abs(self.samples[i][1]-self.samples[i-1][1])<=self.halves[i]+self.halves[i-1]+1e-10):
                    return i
        return 0
    def accepts_lift(self,delta,stamp):
        points=list(self.samples)
        start=self._release_start()
        if start:del points[:start]
        points.append((self.stamp(stamp),self.travel+delta))
        bounds=list(self.halves)[start:] if start else self.halves
        return self.lift_prefix(points,bounds)==len(points)
    def release_run(self,points=None,bounds=None):
        # A reversal must move beyond both endpoint cells before replacing
        # the previous direction. The bounds describe encoded coordinates,
        # not calibrated fingertip noise. Without metadata this reduces to
        # signed measured movement. No playback position is filtered here.
        points=list(self.samples) if points is None else points
        bounds=list(self.halves) if bounds is None else bounds
        # After an explicit stop, a lift still inside the stopped coordinate
        # cell cannot restore the preceding spin. Compare cumulative travel
        # from rest so small deliberate steps can still leave the cell.
        # Fit only the fresh stroke, even when resuming in the same direction.
        start=extreme=direction=0
        for i in range(1,len(points)):
            position=points[i][1]
            if abs(position-points[i-1][1])<=1e-10:
                start=extreme=i
                direction=0
                continue
            delta=position-points[extreme][1]
            if not direction:
                if abs(delta)>bounds[i]+bounds[extreme]+1e-10:
                    direction=1 if delta>0 else -1;extreme=i
            elif delta*direction>=0:extreme=i
            elif -delta*direction>bounds[i]+bounds[extreme]+1e-10:
                start=extreme;direction=-direction;extreme=i
        return points[start:],direction
    @staticmethod
    def _glide_floor(recent,bounds,direction,first,middle,last,error,glide):
        # A fast stroke before a sharp slowdown can swamp the fitted
        # velocity. Internal errors cancel over the whole glide.
        (tp,p),(ta,a),(tb,b),(tc,c),(td,d)=recent[-5:]
        u,v,w,x=bounds[-4:]
        prior=(direction*(a-p)-bounds[-5]-u)/(ta-tp)
        peak=max(first,middle,last)
        if prior<=peak+error+(peak-min(first,middle,last)):return 0
        fb=(tb-ta)/(td-ta);fc=(tc-ta)/(td-ta)
        if (abs(b-a-fb*(d-a))>v+(1-fb)*u+fb*x or
            abs(c-a-fc*(d-a))>w+(1-fc)*u+fc*x):return 0
        if direction*(d-c)>w+x+1e-10:return glide

        # A sub-cell final step can look slower solely from rounding.
        # Require a second fast interval before the glide, and no loss
        # larger than the RMS difference for independent uniform cells.
        if len(recent)<6 or direction*(d-a)<=1.5*(u+x):return 0
        tq,q=recent[-6]
        earlier=(direction*(p-q)-bounds[-6]-bounds[-5])/(tp-tq)
        if earlier<=peak+error or not glide<=min(first,middle)<=1.5*last:return 0
        spread=math.hypot(u/(tb-ta),v/(tb-ta),w/(td-tc),x/(td-tc))/math.sqrt(3)
        return min(glide,last) if first-last<=spread else 0

    @staticmethod
    def _brake_after_cruise(recent,bounds,direction,first,middle,last,e0,e1,e2,current):
        # A steady approach supplies an independent speed before braking.
        (tp,p),(tq,q),(tr,r),(ta,a),(tb,_),(tc,_),(td,d)=recent[-7:]
        h,i,j,u,v,w,x=bounds[-7:]
        prior=direction*(a-p)/(ta-tp)
        approach=prior-(h+u)/(ta-tp)
        if approach<=last+e2 or prior<first-e0:return current
        for time,position,half in ((tq,q,i),(tr,r,j)):
            fraction=(time-tp)/(ta-tp)
            if abs(position-p-fraction*(a-p))>half+(1-fraction)*h+fraction*u:return current

        # Half the deceleration from the two outer midpoint speeds.
        # Check the measured middle and the start against that ramp.
        slope=(first-last)/((td-tb)+(tc-ta))
        if abs(middle-first+slope*(tc-ta))>e1:return current
        if approach>first+e0+slope*(tb-ta):return current
        # The net speed is at the centre of the braking window. Project
        # to its end only. Combine shared endpoint coefficients before
        # propagating rounding error through the linear estimate.
        duration=td-ta
        projected=direction*(d-a)/duration-slope*duration
        k=duration/((td-tb)+(tc-ta))
        ab=k/(tb-ta);cd=k/(td-tc);inv=1/duration
        rms=math.hypot((ab-inv)*u,ab*v,cd*w,(inv+cd)*x)/math.sqrt(3)
        # A hand easing into a glide may stop braking before lift.
        loss=approach-last-e2
        limit=projected+rms
        if last<=e2 and first<approach:
            # A final step within one cell might be a stop. For a linear
            # brake the mean speed is halfway between entry and release.
            # Cross-check using the whole approach and the net travel.
            inv_entry=1/(ta-tp)
            terminal=2*direction*(d-a)*inv-prior
            # The join at a contributes to both measured speeds.
            uncertainty=math.hypot(inv_entry*h,(2*inv+inv_entry)*u,2*inv*x)/math.sqrt(3)
            # A negative projection is also evidence of disagreement.
            # Keep the new cap within one RMS error of the last step.
            limit=min(limit,max(projected,abs(terminal)+uncertainty,last-uncertainty))
        return min(current,max(0,limit,last-e2,current-loss))

    def release(self,stamp=None,*,guard_lift=False):
        if self.suspended or len(self.samples)<3 or abs(self.last_step)<=1e-10:return 0
        now=self.stamp(stamp)
        # Filtering lift spikes can only make the last usable movement
        # older. Skip the history copy once momentum has fully faded.
        if now-self.last_motion>=2*self.cadence:return 0
        start=self._release_start()
        if start==len(self.samples)-1:return 0
        points=list(self.samples);bounds=list(self.halves)
        if start:
            del points[:start];del bounds[:start]
        if guard_lift:
            # A rejected MOVE still sets the latest observed source time.
            if now<points[-1][0]:return 0
            end=self.lift_prefix(points,bounds)
            if end<len(points):
                # Test the retained endpoint for an explicit stop. last_step
                # describes the rejected movement and can hide that stop.
                if end<3 or abs(points[end-1][1]-points[end-2][1])<=1e-10:return 0
                points=points[:end];bounds=bounds[:end]
        gap=now-min(self.last_motion,points[-1][0])
        if gap<0 or gap>=2*self.cadence:return 0
        # Coordinate-change feeds omit stationary frames. A fresh lift can
        # retain momentum; missing more than one recent report interval makes
        # the old derivative progressively less credible. Two intervals with
        # no angular movement mean stop, not an extrapolated backward flick.
        # Explicit radial/stationary reports already set last_step to zero.
        freshness=max(0,min(1,(2*self.cadence-gap)/self.cadence))
        freshness=freshness*freshness*(3-2*freshness)
        recent,direction=self.release_run(points,bounds)
        if not direction:return 0
        velocity,acceleration=self.fit(recent)
        velocity=max(-12,min(12,velocity));acceleration=max(-150,min(150,acceleration))
        horizon=max(0,min(.01,now-points[-1][0]))
        predicted=velocity+acceleration*horizon
        if len(recent)>=4:
            # At constant acceleration each secant measures its midpoint
            # speed. Use twice the time from the last midpoint to lift.
            (ta,a),(tb,b),(tc,c),(td,d)=recent[-4:]
            first=direction*(b-a)/(tb-ta)
            middle=direction*(c-b)/(tc-tb)
            last=direction*(d-c)/(td-tc)
            lead=(td-tc)+2*horizon
            estimate=predicted*direction*NOMINAL_OMEGA
            if len(recent)>=5:
                # Earlier acceleration or braking can bend the full fit
                # even after three steady intervals.
                peak=max(first,middle,last)
                slow=min(first,middle,last)
                span=(td-tb)+(tc-ta)
                allowance=(peak-slow)*lead/span
                limit=peak+allowance
                if 0<limit<estimate:
                    predicted=direction*limit/NOMINAL_OMEGA
                elif slow>0 and td-recent[0][0]>=.006-2*math.ulp(td):
                    # Equal cell steps can hide genuine braking. Allow for
                    # endpoint uncertainty in both speed and extrapolation.
                    u,v,w,x=bounds[-4:]
                    error=max((u+v)/(tb-ta),(v+w)/(tc-tb),(w+x)/(td-tc))
                    floor=slow-allowance-error*(1+2*lead/span)
                    glide=(direction*(d-a)-u-x)/(td-ta)
                    if u+x>0 and glide>max(0,floor,estimate):
                        supported=self._glide_floor(recent,bounds,direction,first,middle,last,error,glide)
                        floor=max(floor,supported)
                    if floor>0 and estimate<floor:
                        predicted=direction*floor/NOMINAL_OMEGA
            if first>middle>last>0:
                # Two successive speed drops. The first and last intervals
                # may resolve a decline even when neither pair alone can.
                u,v,w,x=bounds[-4:]
                rounding=2*math.ulp(td)
                e0=(u+v+first*rounding+1e-10)/(tb-ta)
                e1=(v+w+middle*rounding+1e-10)/(tc-tb)
                e2=(w+x+last*rounding+1e-10)/(td-tc)
                trend=min((first-middle-e0-e1)/(tc-ta),(middle-last-e1-e2)/(td-tb))
                easing=max(0,(first-middle)/(tc-ta)-(middle-last)/(td-tb))
                if u+v+w+x>0:
                    overall=(first-last-e0-e2)/((tc-ta)+(td-tb))
                    trend=max(trend,min((first-middle)/(tc-ta),(middle-last)/(td-tb),
                                        overall-easing))
                if trend>0:
                    # Near the noise threshold let the correction shrink
                    # with the supported speed loss across this window.
                    current=predicted*direction*NOMINAL_OMEGA
                    # Limit extrapolation to the excess speed already
                    # present at the last report. If the brake is easing,
                    # reserve half the change in slope over this window.
                    ceiling=last+e2
                    excess=direction*velocity*NOMINAL_OMEGA-ceiling-easing*(td-ta)
                    cap=max(0,ceiling-min(trend*lead,excess),current-trend*2*(td-ta))
                    if current>cap:predicted=direction*cap/NOMINAL_OMEGA
                if len(recent)>=7 and u+x>0 and first-last>e0+e2:
                    current=predicted*direction*NOMINAL_OMEGA
                    cap=self._brake_after_cruise(recent,bounds,direction,first,middle,last,e0,e1,e2,current)
                    if current>cap:predicted=direction*cap/NOMINAL_OMEGA
        # Never invent a reversal between the last measured point and lift.
        if predicted*direction<0:return 0
        return freshness*max(-12,min(12,predicted))
