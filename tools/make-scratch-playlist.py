#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate original dry transient/beat material; no downloads or personal audio."""
import argparse,math,random,struct,wave
from pathlib import Path
RATE=48000

def hit(kind,length,seed):
    rng=random.Random(seed);previous=0.;result=[];phase=0.
    for n in range(round(length*RATE)):
        t=n/RATE;attack=min(1,t/.001);attack=attack*attack*(3-2*attack)
        noise=rng.uniform(-1,1);high=noise-previous;previous=noise
        if kind=='kick':
            phase+=math.tau*(44+105*math.exp(-t*45))/RATE
            sample=math.sin(phase)*math.exp(-t*15)+.12*high*math.exp(-t*180)
        elif kind=='snare':sample=.8*high*math.exp(-t*23)+.35*math.sin(math.tau*185*t)*math.exp(-t*32)
        elif kind=='hat':sample=high*math.exp(-t*90)
        else:sample=(high+.25*math.sin(math.tau*900*t))*math.exp(-t*35)
        result.append(sample*attack)
    return result

def write(path,seconds,events):
    data=[0.]*round(seconds*RATE)
    for index,(time,kind,gain) in enumerate(events):
        start=round(time*RATE)
        for n,value in enumerate(hit(kind,.5,index+31)):
            if start+n<len(data):data[start+n]+=value*gain
    peak=max(map(abs,data),default=1);scale=.35/max(peak,1e-12)
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        for start in range(0,len(data),RATE):
            out.writeframes(b''.join(struct.pack('<hh',v,v) for x in data[start:start+RATE] for v in [round(x*scale*32767)]))

def generate(destination):
    destination.mkdir(parents=True,exist_ok=True);paths=[]
    for number,bpm in enumerate((90,110,130),1):
        beat=60/bpm;events=[]
        for step in range(32):
            t=step*beat/2
            events.append((t,'hat',.25 if step%2 else .35))
            if step%8 in (0,5):events.append((t,'kick',1))
            if step%8 in (2,6):events.append((t,'snare',.7))
        path=destination/f'{number:02d}_Dry_Break_{bpm}bpm.wav';write(path,16*beat,events);paths.append(path)
    for number,kind in enumerate(('kick','snare','hat'),4):
        path=destination/f'{number:02d}_Isolated_{kind.title()}s.wav'
        write(path,8,[(float(n),kind,1) for n in range(8)]);paths.append(path)
    return paths

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('destination',type=Path)
    for path in generate(parser.parse_args().destination):print(path)
