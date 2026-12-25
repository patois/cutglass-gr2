# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""One measured angular trajectory for multiple contacts on a rigid record.

Radius-squared weights fit tangential displacement; they are not pressure or
measured skin/friction forces. Membership changes never add source travel.
"""
import math
import time
from motion import Motion

FRAME_SCALE=48000*1.8/math.tau

class GripMotion(Motion):
    def move(self,angle,stamp=None,delta_override=None,half_width=0):
        t=self.stamp(stamp)
        if not self.suspended and t==self.samples[-1][0]:
            # Contacts in one hardware report share a source timestamp. Replace
            # that endpoint rather than clearing the history between fingers.
            delta=delta_override if delta_override is not None else math.atan2(math.sin(angle-self.angle),math.cos(angle-self.angle))
            self.angle=angle;self.travel+=delta;self.last_step+=delta
            if abs(delta)>1e-10:self.last_motion=t
            self.samples[-1]=(t,self.travel);self.halves[-1]=self.bound(half_width)
            self.estimate();return delta
        return super().move(angle,t,delta_override,half_width)

class MultiGrip:
    def __init__(self,seed,members,stamp):
        self.motion=GripMotion.__new__(GripMotion)
        # Samples and cell widths are the only mutable motion history.
        # Their entries are numbers and immutable (time, travel) pairs.
        self.motion.__dict__=seed.__dict__.copy()
        self.motion.samples=seed.samples.copy()
        self.motion.halves=seed.halves.copy()
        self.motion.fit_path=True
        self.motion.angle=self.motion.travel;self.frame_stamp=None
        self.check_hold=False;self.pending=None;self.due=0;self.flushed_stamp=seed.samples[-1][0]
        self.frame(members,stamp)
    @staticmethod
    def weight(motion):
        return 0 if motion.suspended else getattr(motion,'grip_radius',0)**2
    def frame(self,members,stamp):
        t=Motion.stamp(stamp)
        if t==self.frame_stamp:return
        self.frame_stamp=t
        self.turns={};self.report_turn=0.
        # A finger arriving at this timestamp has no preceding movement in
        # this report. A departing finger still contributes until it ends.
        weights={};noises={};seen=set()
        for contact in members:
            motion=contact[1];ident=motion.grip_id
            weights[ident]=self.weight(motion) if motion.grip_joined_stamp<t else 0
            noises[ident]=getattr(motion,'grip_noise',(0,0))
            if motion.samples[-1][0]==t:seen.add(ident)
        self.weights=weights;self.noises=noises;self.seen=seen
    def observe(self,motion):
        ident=motion.grip_id;self.seen.add(ident)
        self.weights[ident]=self.weight(motion) if motion.grip_joined_stamp<self.frame_stamp else 0
        self.noises[ident]=getattr(motion,'grip_noise',(0,0))
    def move(self,contact,members,delta,stamp):
        self.frame(members,stamp);self.observe(contact[1])
        ident=contact[1].grip_id
        self.turns[ident]=self.turns.get(ident,0.)+delta
        # Sum in grip order for consistent rounding across event orders.
        total=weighted=variance=half=0.
        for finger,w in self.weights.items():
            sigma,bound=self.noises[finger]
            total+=w
            weighted+=w*self.turns.get(finger,0.)
            variance+=(w*sigma)**2
            half+=w*bound
        if total<=0:
            # When the entire grip leaves the spindle together there is
            # no weighted interval yet. Resume now for the next stroke.
            if all(c[1].suspended for c in members):return None
            return 0,(0,0)
        noise=(math.sqrt(variance)/total,half/total)
        # Refine the same endpoint rather than adding a second rotation.
        turn=weighted/total
        change=turn-self.report_turn;self.report_turn=turn
        return change,noise
    def queue(self,delta,noise):
        stamp=self.frame_stamp
        if stamp==self.flushed_stamp and abs(delta)<1e-10:return
        if self.pending is None:self.pending=(delta,noise,stamp);self.due=time.monotonic()+.002
        else:self.pending=(self.pending[0]+delta,noise,stamp)
    def flush(self):
        # Decide whether a pause starts a new stroke from the complete
        # report. A stationary finger may arrive before the moving one.
        delta,noise,stamp=self.pending
        self.pending=None;self.flushed_stamp=stamp
        delta=self.motion.move(self.motion.angle+delta,stamp,delta,noise[1]/FRAME_SCALE)
        return delta,noise
    @property
    def complete(self):return all(ident in self.seen for ident,weight in self.weights.items() if weight>0)
    def suspend(self,stamp):
        self.check_hold=False
        self.motion.suspend(self.motion.angle,stamp,self.motion.halves[-1])
    def reanchor(self,*,keep_report=False):
        # Camera edits retain the pose but cannot manufacture release momentum.
        old=self.motion;self.motion=GripMotion(old.angle,old.samples[-1][0],old.halves[-1])
        self.motion.travel=old.travel;self.motion.samples[-1]=(old.samples[-1][0],old.travel)
        # Another finger may still move at the timestamp of a lift.
        if not keep_report:self.frame_stamp=None
