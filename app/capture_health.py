# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Observe real capture progress separately from allocated history capacity."""
from typing import NamedTuple


class Observation(NamedTuple):
    frames:int
    active:bool
    last_progress:float
    started:bool
    stalled:bool


class CaptureHealth:
    def __init__(self):
        self.previous={}
        self.gaps={name:dict(stalls=0,resumptions=0,last_gap_seconds=None)
                   for name in ('analog','usb')}
    def update(self,streams,now):
        health={}
        for name in ('analog','usb'):
            stream=streams[name];frames=stream['frames'];active=bool(stream['active'])
            prior=self.previous.get(name)
            if prior is None or frames!=prior.frames or active!=prior.active:last=now
            else:last=prior.last_progress
            age=max(0,now-last)
            # A host pause and a receiver fault both stop frame progress.
            # Only count an interruption after observing a running stream.
            progressing=bool(prior and prior.active and active and frames>prior.frames)
            started=progressing or bool(prior and prior.started and active and frames==prior.frames)
            stalled=started and age>=1.5
            gaps=self.gaps[name]
            if stalled and not prior.stalled:gaps['stalls']+=1
            if progressing and prior.stalled:
                gaps['resumptions']+=1
                gaps['last_gap_seconds']=max(0,now-prior.last_progress)
            self.previous[name]=Observation(frames,active,last,started,stalled)
            health[name]=dict(waiting=not active or age>=1.5,stalled=stalled,
                              data_age_seconds=age,frames=frames,error=stream['error'],**gaps)
        return health

def waiting_source(c):
    if c.file_info['mode'] or c.source not in ('analog','usb'):return ''
    return c.source.upper() if getattr(c,'capture_health',{}).get(c.source,{}).get('waiting',False) else ''
