# SPDX-License-Identifier: MIT
"""Bounded frame intervals and work-stage distributions; no frame-path I/O."""
from collections import deque
from itertools import repeat
from operator import itemgetter
import math
import gc
import time


class RuntimeProfile:
    """Compare display CPU with wall time and completed process-wide GC pauses."""
    def __init__(self):
        self.started=None
        self.elapsed=self.previous=0.
        self.cpu=None
    def collection(self,phase,info):
        if phase=='start':
            self.started=time.perf_counter()
        elif phase=='stop' and self.started is not None:
            self.elapsed+=time.perf_counter()-self.started
            self.started=None
    def start(self):
        gc.callbacks.append(self.collection)
    def close(self):
        if self.collection in gc.callbacks:gc.callbacks.remove(self.collection)
    def sample(self,stages):
        cpu=time.thread_time()
        elapsed=self.elapsed
        stages['display_cpu_ms']=0. if self.cpu is None else (cpu-self.cpu)*1000
        stages['gc_ms']=(elapsed-self.previous)*1000
        self.previous=elapsed
        self.cpu=cpu


class InputProfile:
    """One input writer, one display reader. Charge completed batches only."""
    def __init__(self):
        self.total=self.previous=(0.,0.,0.,0.,0.,0.,0.,0,0)
        self.polls=self.messages=0
    def add(self,elapsed,cpu,lock,lights,read,decode,handlers,messages):
        a,b,c,d,e,f,g,h,i=self.total
        # A single immutable publication keeps counters and times in sync.
        self.total=(a+elapsed,b+cpu,c+lock,d+lights,e+read,f+decode,g+handlers,h+1,i+messages)
    def sample(self,stages):
        current=self.total
        a,b,c,d,e,f,g,h,i=self.previous
        stages['input_dispatch_ms']=(current[0]-a)*1000
        stages['input_cpu_ms']=(current[1]-b)*1000
        stages['input_lock_ms']=(current[2]-c)*1000
        stages['input_lights_ms']=(current[3]-d)*1000
        stages['input_read_ms']=(current[4]-e)*1000
        stages['input_decode_ms']=(current[5]-f)*1000
        stages['input_handlers_ms']=(current[6]-g)*1000
        self.polls=current[7]-h;self.messages=current[8]-i
        self.previous=current


class FrameProfile:
    def __init__(self,capacity=240):
        self.frames=deque(maxlen=capacity)
        self.total=self.over20=self.over33=0
    def add(self,interval,draw,present,stages):
        self.total+=1
        self.over20+=interval>.020
        self.over33+=interval>1/30
        self.frames.append((interval,draw,present,{k:v for k,v in stages.items() if k.endswith('_ms')}))
    @staticmethod
    def percentile(values,fraction):
        return values[max(0,math.ceil(len(values)*fraction)-1)]
    def snapshot(self):
        # Rows are detached on add and never mutated. Copy just references
        # so the state writer can sort them without racing the next frame.
        result=FrameProfile(self.frames.maxlen)
        result.frames.extend(self.frames)
        result.total,result.over20,result.over33=self.total,self.over20,self.over33
        return result
    def summary(self,*,checkpoint=None):
        if not self.frames:return {}
        frames=self.frames;intervals=sorted(row[0]*1000 for row in frames);count=len(frames)
        # Each frame owns a plain dict. Include zeros for absent stages
        # without running a Python generator for every stage and frame.
        samples=list(map(itemgetter(3),frames))
        stages=set().union(*samples)
        # A row as wide as the union contains every measured stage.
        dense=min(map(len,samples))==len(stages)
        distributions={}
        if checkpoint:checkpoint()
        for key in sorted(stages):
            if dense:values=sorted(map(itemgetter(key),samples))
            else:values=sorted(map(dict.get,samples,repeat(key),repeat(0)))
            distributions[key]=dict(mean=sum(values)/count,p95=self.percentile(values,.95),p99=self.percentile(values,.99),maximum=values[-1])
            if checkpoint:checkpoint()
        return dict(total_frames=self.total,total_over_20ms=self.over20,total_over_33ms=self.over33,
                    fps=count*1000/sum(intervals),p95_frame_ms=self.percentile(intervals,.95),
                    p99_frame_ms=self.percentile(intervals,.99),max_frame_ms=intervals[-1],
                    mean_draw_ms=sum(row[1] for row in frames)*1000/count,
                    mean_present_ms=sum(row[2] for row in frames)*1000/count,
                    frame_samples=count,frames_over_20ms=sum(v>20 for v in intervals),
                    frames_over_33ms=sum(v>1000/30 for v in intervals),stage_ms=distributions)


class SlowFrameTrace:
    """Immutable-after-record events; bounded, detached and free of file names."""
    def __init__(self,threshold_ms=25,capacity=32):
        self.threshold_ms=threshold_ms;self.events=deque(maxlen=capacity)
        self.total=0;self.published=0;self.peaks={}
    def record(self,interval,draw,present,stages,context,now):
        if interval*1000<=self.threshold_ms:return False
        from copy import deepcopy
        self.total+=1
        event=dict(sequence=self.total,monotonic=now,interval_ms=interval*1000,
            draw_ms=draw*1000,present_ms=present*1000,
            stages={k:v for k,v in stages.items() if k.endswith('_ms')},context=deepcopy(context()))
        self.events.append(event)
        # Keep a reference to at most one deck event per workload. The
        # rolling history can otherwise lose the first minute during a set.
        info=event['context']
        if (info.get('panel')==0 and not info.get('transition') and
                not info.get('saver') and not stages.get('screenshot_ms')):
            group='contact' if info.get('contacts') else ('first_minute' if info.get('early') else 'later')
            previous=self.peaks.get(group)
            if previous is None or previous['interval_ms']<event['interval_ms']:
                self.peaks[group]=event
        return True
    def take(self):
        if self.published==self.total:return None
        self.published=self.total
        # Only serialize extra rows once they leave the ring.
        oldest=self.events[0]['sequence'] if self.events else self.total+1
        peaks=[dict(row,group=key) for key,row in self.peaks.items() if row['sequence']<oldest]
        return dict(format=1,threshold_ms=self.threshold_ms,total=self.total,events=list(self.events),
                    peak_sequences={k:v['sequence'] for k,v in self.peaks.items()},archived_peaks=peaks)


class FramePacer:
    """Maintain a 60 Hz clock when presentation lacks vertical sync."""
    period=1/60
    def __init__(self):
        self.deadline=None
    def delay(self,start,now):
        # Absorb small wakeup errors without accumulating drift. Rebase
        # after a stall so there is no burst of catch-up frames.
        if self.deadline is None or start-self.deadline>self.period/2:
            self.deadline=start
        self.deadline+=self.period
        if now>=self.deadline:
            self.deadline=now
            return 0
        return self.deadline-now
