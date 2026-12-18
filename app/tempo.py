# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded onset-periodicity / beat-grid analysis, outside audio rendering.

Python reference for tempo.h. Features are nonnegative 100 Hz onset strengths.
No fixed preferred BPM is imposed; metrically indistinguishable rhythms retain
half/double ambiguity. Confidence measures periodic evidence, not probability.
"""
import math
import threading

HISTORY = 1600


def estimate(features):
    data = list(features[-HISTORY:])
    count = len(data)
    if count < 400 or any(not math.isfinite(x) or x < 0 for x in data):
        return None, 0.
    if max(data[-200:], default=0) < .015:
        return None, 0.
    # Local floor removal rejects slow level changes. Compress isolated accents
    # so a loud first beat cannot dominate the underlying pulse train.
    prefix = [0.]
    for x in data:
        prefix.append(prefix[-1] + x)
    onset = [math.sqrt(max(0., x - (prefix[min(count, i+21)] - prefix[max(0, i-20)]) /
                          (min(count, i+21)-max(0, i-20)))) for i, x in enumerate(data)]
    smooth = [.25*onset[max(0, i-1)] + .5*x + .25*onset[min(count-1, i+1)] for i, x in enumerate(onset)]
    mean = sum(smooth)/count
    signal = [x-mean for x in smooth]
    if sum(x*x for x in signal) < .02:
        return None, 0.
    corr = [0.]*455
    for lag in range(24, min(454, count-1)+1):
        a = b = cross = 0.
        for i in range(lag, count):
            x, y = signal[i], signal[i-lag]
            a += x*x; b += y*y; cross += x*y
        corr[lag] = cross/math.sqrt(a*b) if a*b > 1e-24 else 0.
    def correlation_at(position):
        i = round(position); f = position-i
        return max(-1., min(1., corr[i] + .5*f*(corr[i+1]-corr[i-1]) +
                            .5*f*f*(corr[i-1]-2*corr[i]+corr[i+1])))
    scores = [0.]*152
    for lag in range(25, 151):
        scores[lag] = max(.55*correlation_at(p) + .3*correlation_at(2*p) + .15*correlation_at(3*p)
                          for p in (lag+j*.1 for j in range(-5, 6)))
    candidates = [p for p in range(25, 151) if scores[p] >= scores[p-1] and scores[p] >= scores[p+1]]
    if not candidates:
        return None, 0.
    best = max(candidates, key=lambda p: scores[p])
    # Resolve redundant integer multiples toward the shortest supported pulse,
    # but never promote a weak subdivision solely because it is faster.
    for p in candidates:
        ratio = best/p
        if p < best and abs(ratio-round(ratio)) < .04*max(1, round(ratio)) and scores[p] >= scores[best]*.88:
            best = p
            break
    confidence = max(0., min(1., scores[best]))
    rival = max((scores[p] for p in candidates if abs(p-best) > 3 and
                 abs(p/best-round(p/best)) > .06*max(1, round(p/best)) and abs(best/p-round(best/p)) > .06*max(1, round(best/p))), default=0.)
    if rival > scores[best]*.94:
        confidence *= .6
    if confidence < .32:
        return None, confidence
    # Refine the fundamental using several autocorrelation peaks. Longer lags
    # supply a finer tempo ruler than parabolic interpolation of one 10ms bin.
    periods = []
    for multiple in (1, 2, 3):
        center = best*multiple
        peak = max(range(max(25, center-multiple), min(451, center+multiple)+1), key=lambda p: corr[p])
        left, middle, right = corr[peak-1:peak+2]
        den = left-2*middle+right
        offset = max(-.5, min(.5, .5*(left-right)/den)) if abs(den) > 1e-10 else 0.
        if corr[peak] > .1:
            periods.append(((peak+offset)/multiple, multiple*corr[peak]))
    period = sum(p*w for p, w in periods)/sum(w for p, w in periods)
    def sample(position):
        i = int(position); f = position-i
        return smooth[i]*(1-f)+smooth[min(count-1, i+1)]*f
    # Explicit beat-grid support: periodic texture alone is insufficient. Search
    # phase, then regress nearby onset peaks across the complete window.
    phase = max(range(math.ceil(period)), key=lambda phase: sum(sample(t) for t in grid(phase, period, count)) /
                len(grid(phase, period, count)))
    points = []
    radius = min(8, max(2, round(period*.12)))
    expected = grid(phase, period, count)
    for beat, t in enumerate(expected):
        lo, hi = max(1, round(t)-radius), min(count-2, round(t)+radius)
        if lo > hi:
            continue
        peak = max(range(lo, hi+1), key=lambda i: smooth[i])
        if smooth[peak] < mean*1.2:
            continue
        den = smooth[peak-1]-2*smooth[peak]+smooth[peak+1]
        offset = max(-.5, min(.5, .5*(smooth[peak-1]-smooth[peak+1])/den)) if abs(den) > 1e-10 else 0.
        points.append((beat, peak+offset))
    support = len(points)/len(expected)
    if len(points) < 5 or support < .55:
        return None, min(.31, confidence*support)
    mx = sum(x for x, y in points)/len(points); my = sum(y for x, y in points)/len(points)
    fitted = sum((x-mx)*(y-my) for x, y in points)/sum((x-mx)**2 for x, y in points)
    residual = math.sqrt(sum((y-my-fitted*(x-mx))**2 for x, y in points)/len(points))
    if abs(fitted-period) < period*.025 and residual < max(1.5, period*.06):
        period = fitted
    bpm = 6000/period
    if bpm < 39.5 or bpm > 240.5:
        return None, 0.
    return max(40., min(240., bpm)), confidence


def grid(phase, period, count):
    return [phase+i*period for i in range(math.ceil((count-phase)/period))]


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
