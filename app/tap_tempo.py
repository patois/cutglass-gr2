# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Per-source manual tempo and a bounded, robust series of human beat taps."""
from collections import deque
import math
from statistics import median


def speed(c):
    return c.values['rpm']/(100/3)*(1+c.values['pitch'])


def source_key(c,visited=()):
    file=getattr(c,'file_deck',None)
    if file is not None and hasattr(file,'tempo_track'):
        mode,track,_=file.tempo_track()
        if mode:return ('file',str(track.path),track.fingerprint) if track else ('file',None)
    info=c.file_info
    if info.get('mode'):
        paths=info.get('paths',());index=info.get('current',0)
        return ('file',str(paths[index]) if 0<=index<len(paths) else None)
    peers=getattr(c,'theme_decks',())
    if c.source=='other' and len(peers)==2 and id(c) not in visited:
        peer=peers[1-c.deck_index]
        return ('live','other',source_key(peer,(*visited,id(c))),speed(peer))
    return ('live',c.source)


class TapTempo:
    def __init__(self):
        self.key=None;self.speed=1.;self.base=None;self.times=deque(maxlen=13);self.count=0
    def restart(self):
        self.times.clear();self.count=0
    def sync(self,key,scale):
        changed=key!=self.key
        if changed:self.base=None;self.restart();self.key=key
        if scale!=self.speed:self.restart();self.speed=scale
        return changed
    def tap(self,stamp):
        if type(stamp) not in (int,float) or not math.isfinite(stamp):return False
        if self.times:
            gap=stamp-self.times[-1]
            rounding=math.ulp(stamp)+math.ulp(self.times[-1])
            if gap<=0 or gap<.16-rounding:return False  # bounce / simultaneous fingers, no clock advance
            if gap>3+rounding:self.restart()
        self.times.append(stamp);self.count+=1
        return True
    def estimate(self):
        stamps=tuple(self.times)
        if len(stamps)<2:return None,False,0
        intervals=[b-a for a,b in zip(stamps,stamps[1:])]
        center=median(intervals)
        # An isolated missed beat should not halve the tapped pulse. Work from
        # the raw median each time so a sustained new pulse can still take over.
        normalized=[]
        for interval in intervals:
            multiple=round(interval/center)
            if 2<=multiple<=4 and abs(interval/multiple-center)<=center*.12:interval/=multiple
            normalized.append(interval)
        center=median(normalized)
        kept=[v for v in normalized if abs(v-center)<=max(.025,center*.15)]
        if not kept:return None,False,0
        period=sum(kept)/len(kept)
        tolerance=2*max(math.ulp(stamps[0]),math.ulp(stamps[-1]))
        if period<.2-tolerance or period>2+tolerance:return None,False,0
        jitter=median(abs(v-period) for v in kept)/period
        ready=len(kept)>=3 and len(kept)>=len(intervals)*.6 and jitter<=.10
        # For an uninterrupted run fit tap time against beat number. The
        # equivalent interval weights avoid large clock values and
        # reduce the influence of a single early first or late last tap.
        # Keep the robust mean across skipped beats or rejected outliers.
        if len(kept)>=3 and kept==intervals:
            n=len(kept)
            fitted=sum((i+1)*(n-i)*v for i,v in enumerate(kept))/(n*(n+1)*(n+2)/6)
            if .2<=fitted<=2:period=fitted
        return 60/max(.2,min(2.,period)),ready,len(kept)
    def apply(self):
        bpm,ready,_=self.estimate()
        if not ready:return False
        self.base=bpm/self.speed
        return True
    def automatic(self):self.base=None
    def value(self,automatic):return (self.base*self.speed,1.) if self.base is not None else automatic
    def snapshot(self):
        bpm,ready,used=self.estimate()
        outside=None
        if bpm is None and len(self.times)>=4:
            gaps=[b-a for a,b in zip(self.times,tuple(self.times)[1:])]
            if max(gaps)<.2:outside='fast'
            elif min(gaps)>2:outside='slow'
        return dict(mode='TAP' if self.base is not None else 'AUTO',bpm=self.base*self.speed if self.base is not None else None,
                    draft=bpm,ready=ready,taps=self.count,intervals=used,outside=outside)
