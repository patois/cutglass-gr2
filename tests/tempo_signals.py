# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Audio Station contributors. See LICENSES/Audio-Station-MIT.txt.
"""Deterministic metrology signals. Stereo S16 at the device sample rate."""
from array import array
import math
import random

RATE=48000


def impulses(bpm,seconds,*,division=2,offset=.17,hats=.32,accent=.56,swing=0.,syncopated=True,
             polarity=1,jitter=0.,seed=160,drop=0,extra_bass=()):
    """Independent low, mid and high impulses at specified grid positions.

    Low bursts and filtered mid noise alternate, with optional displaced
    low bursts. The treble train alone has two or four times the test rate.
    No samples, encoded music or external audio files are used.
    """
    rng=random.Random(seed)
    n=round(seconds*RATE)
    result=array('f',[0])*n
    low,mid,high=[],[],[]
    last=band=0.
    for i in range(6500):
        t=i/RATE
        white=rng.uniform(-1,1)
        band+=.27*(white-band)
        low.append(math.sin(math.tau*(62*t+1.35*(1-math.exp(-74*t))))*math.exp(-t*24))
        mid.append((1.3*band+.55*math.sin(math.tau*225*t))*math.exp(-t*35))
        if i<1600:high.append((white-last)*math.exp(-t*133))
        last=white

    def hit(beat,wave,gain):
        start=round(RATE*(offset+beat*60/bpm+rng.uniform(-jitter,jitter)))
        for i in range(max(0,-start),min(len(wave),n-start)):
            result[start+i]+=gain*wave[i]

    for i in range(1+math.ceil(seconds*bpm/60)):
        if not drop or (i+1)%drop:
            beat=i+.5 if syncopated and i%4==2 else i
            hit(beat,mid if i%2 else low,accent)
        if i%4 in extra_bass:hit(i+.5,low,accent*.78)
        for k in range(division):
            hit(i+(k+swing*(k%2))/division,high,hats*(1-.18*(k%2)))
    out=array('h')
    for sample in result:
        value=max(-32767,min(32767,round(sample*32767)))
        out.extend((value,polarity*value))
    return out.tobytes()
