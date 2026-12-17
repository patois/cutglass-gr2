# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Conservative periodic-onset BPM estimation, separate from audio rendering."""
import math
import threading


def estimate(features):
    """Return BPM and confidence from at most eight seconds at 100 Hz.

    This is a periodicity estimate, with the usual half/double-tempo ambiguity.
    Scratching, silence and insufficient periodic evidence can yield no result.
    """
    data=list(features[-800:])
    if len(data)<400 or max(data[-200:],default=0)<.015:return None,0
    # Spread a single-hop onset over neighboring bins so fractional periods
    # do not lose to an exactly aligned double-period lag.
    data=[.25*data[max(0,i-1)]+.5*x+.25*data[min(len(data)-1,i+1)] for i,x in enumerate(data)]
    mean=sum(data)/len(data);signal=[x-mean for x in data]
    energy=sum(x*x for x in signal)
    if energy<.02:return None,0
    def correlation(lag):
        a=signal[lag:];b=signal[:-lag]
        den=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
        return sum(x*y for x,y in zip(a,b))/den if den>1e-12 else 0
    corr={lag:correlation(lag) for lag in range(29,203)}
    scores={lag:.7*corr[lag]+.3*corr[lag*2] for lag in range(30,101)}
    best=max(scores,key=scores.get);confidence=scores[best]
    # Prefer the fundamental within the range if a shorter strong period also
    # explains its multiples. No fixed 120 BPM preference is imposed.
    for lag in range(30,best):
        if abs(best/lag-round(best/lag))<.04 and scores[lag]>=confidence*.85:
            best=lag;confidence=scores[lag];break
    if confidence<.32:return None,max(0,confidence)
    left,center,right=corr[best-1],corr[best],corr[best+1]
    den=left-2*center+right
    offset=max(-.5,min(.5,.5*(left-right)/den)) if abs(den)>1e-10 else 0
    return 6000/(best+offset),min(1,confidence)


class BeatCounters:
    def __init__(self,audio,enabled):
        self.audio=audio;self.enabled=enabled;self.values=((None,0),(None,0))
        self.stop=threading.Event();self.worker=threading.Thread(target=self.run,daemon=True);self.worker.start()
    def run(self):
        while not self.stop.is_set():
            if self.enabled():self.values=tuple(self.audio.tempo(vinyl) for vinyl in (False,True))
            else:self.values=((None,0),(None,0))
            self.stop.wait(.5)
    def close(self):self.stop.set();self.worker.join()
