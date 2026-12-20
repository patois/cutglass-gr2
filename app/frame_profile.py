# SPDX-License-Identifier: MIT
"""Bounded frame intervals and work-stage distributions; no frame-path I/O."""
from collections import deque
import math


class FrameProfile:
    def __init__(self,capacity=240):
        self.frames=deque(maxlen=capacity)
    def add(self,interval,draw,present,stages):
        self.frames.append((interval,draw,present,{k:v for k,v in stages.items() if k.endswith('_ms')}))
    @staticmethod
    def percentile(values,fraction):
        return values[max(0,math.ceil(len(values)*fraction)-1)]
    def summary(self):
        if not self.frames:return {}
        frames=self.frames;intervals=sorted(row[0]*1000 for row in frames);count=len(frames)
        stages={key for row in frames for key in row[3]}
        distributions={}
        for key in sorted(stages):
            values=sorted(row[3].get(key,0) for row in frames)
            distributions[key]=dict(mean=sum(values)/count,p95=self.percentile(values,.95),p99=self.percentile(values,.99),maximum=values[-1])
        return dict(fps=count*1000/sum(intervals),p95_frame_ms=self.percentile(intervals,.95),
                    p99_frame_ms=self.percentile(intervals,.99),max_frame_ms=intervals[-1],
                    mean_draw_ms=sum(row[1] for row in frames)*1000/count,
                    mean_present_ms=sum(row[2] for row in frames)*1000/count,
                    frame_samples=count,frames_over_20ms=sum(v>20 for v in intervals),
                    frames_over_33ms=sum(v>1000/30 for v in intervals),stage_ms=distributions)
