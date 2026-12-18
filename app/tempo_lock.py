# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Confidence/time hysteresis for source BPM; never used by audio rendering."""
from collections import deque
import math
from statistics import median

class TempoLock:
    def __init__(self):self.reset()
    def reset(self):
        self.key=None;self.value=None;self.confidence=0.;self.locked=False
        self.observations=deque(maxlen=65);self.candidate=deque(maxlen=65)
        self.last_good=None;self.last_time=None
        self.evidence={};self.evidence_mass=0.;self.evidence_time=None
        self.evidence_choice=None;self.evidence_since=None
    def observe(self,result,now,key):
        """Integrate candidate support in source time before scalar hysteresis.

        Overlapping windows are correlated: elapsed time controls decay, and
        duplicate candidates can contribute only once to a tempo neighbourhood.
        A historical winner cannot refresh a lock without current support.
        """
        if key!=self.key or self.last_time is not None and now<self.last_time:
            self.reset();self.key=key
        dt=max(0.,now-self.evidence_time) if self.evidence_time is not None else .5
        self.evidence_time=now
        decay=math.exp(-dt/4.);weight=1-math.exp(-min(dt,1.)/4.)
        self.evidence_mass*=decay
        for bin_id,row in list(self.evidence.items()):
            self.evidence[bin_id]=[value*decay for value in row]
            if self.evidence[bin_id][0]<1e-8:del self.evidence[bin_id]
        rows=[]
        for bpm,confidence,score in result.get('candidates',()):
            if all(isinstance(v,(int,float)) and math.isfinite(v) for v in (bpm,confidence,score)) and 40<=bpm<=240 and .25<=confidence<=1 and score>0:
                rows.append((bpm,confidence,min(8.,score)))
        if not rows:return self.update(None,0.,now,key)
        maximum=max(score for _,_,score in rows);self.evidence_mass+=weight*maximum
        current={}
        for bpm,confidence,score in rows:
            bin_id=round(math.log(bpm/40)/math.log(1.005))
            for k in range(bin_id-2,bin_id+3):
                if k not in current or score>current[k][2]:current[k]=(bpm,confidence,score)
        for k,(bpm,confidence,score) in current.items():
            row=self.evidence.setdefault(k,[0.,0.,0.,0.]);w=weight*score
            row[0]+=w;row[1]+=w*bpm;row[2]+=w*confidence
            row[3]+=weight*maximum
        best=max(self.evidence,key=lambda k:self.evidence[k][0]);score,total,confidence,hits=self.evidence[best]
        value=total/score
        rival=max((row[0] for row in self.evidence.values() if abs(row[1]/row[0]-value)>max(.8,value*.025)),default=0.)
        margin=max(0.,1-rival/score)
        if self.evidence_choice is None or abs(self.evidence_choice-value)>max(.8,value*.015):
            self.evidence_choice=value;self.evidence_since=now
        supported=any(abs(bpm-value)<=max(.8,value*.015) and q>=.32 and s>=maximum*.25 for bpm,q,s in rows)
        ready=(self.locked or now-self.evidence_since>=2.5) and margin>=.12 and hits>=self.evidence_mass*.6
        if not supported or not ready:return self.update(None,0.,now,key)
        return self.update(value,confidence/score*(.8+.2*margin),now,key)
    @staticmethod
    def coherent(rows,value,tolerance):return [row for row in rows if abs(row[1]-value)<=tolerance]
    def update(self,value,confidence,now,key):
        if key!=self.key or self.last_time is not None and now<self.last_time:
            self.reset();self.key=key
        dt=max(0,min(1,now-self.last_time)) if self.last_time is not None else .5
        self.last_time=now
        if self.last_good is not None and now-self.last_good>=30:self.reset();self.key=key;self.last_time=now
        valid=(isinstance(value,(int,float)) and math.isfinite(value) and 40<=value<=240 and isinstance(confidence,(int,float)) and math.isfinite(confidence) and confidence>=.32)
        if not valid:
            self.candidate.clear()
            return (self.value,max(.35,self.confidence*(1-(now-self.last_good)/30))) if self.locked else (None,0.)
        confidence=min(1.,confidence)
        if not self.locked:
            self.observations.append((now,value,confidence))
            while self.observations and now-self.observations[0][0]>4:self.observations.popleft()
            rows=self.coherent(self.observations,value,max(.6,value*.012))
            self.value=median(row[1] for row in rows);self.confidence=confidence;self.last_good=now
            strong=[row for row in rows if row[2]>=.55]
            if len(strong)>=4 and strong[-1][0]-strong[0][0]>=2.5:
                self.value=median(row[1] for row in strong);self.confidence=sum(row[2] for row in strong)/len(strong);self.locked=True
            return self.value,self.confidence
        tolerance=max(.6,self.value*.012)
        difference=abs(value-self.value)
        octave=abs(value*2-self.value)<=tolerance or abs(value/2-self.value)<=tolerance
        if difference<=tolerance:
            self.last_good=now;self.confidence=.9*self.confidence+.1*confidence
            self.observations.append((now,value,confidence))
            while self.observations and now-self.observations[0][0]>10:self.observations.popleft()
            self.candidate.clear()
            # Keep the established number through ordinary estimator jitter.
            # Only a consistent offset lasting eight seconds can slowly retune it.
            rows=[row for row in self.observations if row[2]>=.55]
            target=median(row[1] for row in rows) if rows else self.value
            consistent=[row for row in rows if abs(row[1]-target)<=.2 and abs(row[1]-self.value)>.15 and (row[1]-self.value)*(target-self.value)>0]
            if len(consistent)>=12 and consistent[-1][0]-consistent[0][0]>=8 and abs(target-self.value)>.15:
                self.value+=max(-.08*dt,min(.08*dt,target-self.value))
        elif confidence>=.60:
            if self.candidate and abs(value-median(row[1] for row in self.candidate))>max(.7,value*.01):self.candidate.clear()
            self.candidate.append((now,value,confidence))
            required=16 if octave else 5
            if len(self.candidate)>=8 and now-self.candidate[0][0]>=required:
                self.value=median(row[1] for row in self.candidate);self.confidence=sum(row[2] for row in self.candidate)/len(self.candidate)
                self.last_good=now;self.observations.clear();self.candidate.clear()
        else:self.candidate.clear()
        return self.value,max(.35,self.confidence)

def consensus(results):
    """Independent FILE windows; do not let an unrepresentative intro win."""
    valid=[(value,confidence) for value,confidence in results if value and math.isfinite(value) and confidence>=.32]
    if not valid:return None,0.
    groups=[[row for row in valid if abs(row[0]-anchor[0])<=max(.7,anchor[0]*.012)] for anchor in valid]
    best=max(groups,key=lambda rows:(len(rows),sum(row[1] for row in rows)))
    if len(valid)>1 and len(best)<2:return None,0.
    if len(valid)==1 and len(results)>1 and best[0][1]<.65:return None,0.
    return median(row[0] for row in best),sum(row[1] for row in best)/len(best)
