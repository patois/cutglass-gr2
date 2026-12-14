# SPDX-License-Identifier: MIT
"""Known smooth source motion with one bounded batch-delivery delay.

This opens no devices. The required whole-gesture mode includes onset and the
held stop; the historical mid-stroke mode isolates continuation recovery.
The source curve and every command are unchanged;
only arrival times differ. A failing rate bound is a failure, not a phase fit.
"""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
from output_probe import FRAME

RATE=48000


def measure(executable,delay_ms,*,phase=None,whole=False,base_age_ms=None):
    if not math.isfinite(delay_ms) or not 0<=delay_ms<=400:raise ValueError('Delay must be 0..400 ms')
    delay=delay_ms/1000;start=.504;commands=[];previous=0
    for n in range(1,241):
        frame=n*384;t=frame/RATE
        target=4800*math.sin(math.tau*5*t)
        velocity=math.tau*5*4800/RATE*math.cos(math.tau*5*t)
        arrival=round((start+delay)*RATE) if start<=t<start+delay else frame
        commands.append((arrival,target-previous,384/RATE,velocity,0,0,(arrival-frame)/RATE));previous=target
    base=0 if base_age_ms is None else round(base_age_ms*RATE/1000)
    commands=[(a+base,*rest[:-1],rest[-1]+base/RATE) for a,*rest in commands]
    tracking=phase is not None
    if tracking:
        from controller_audio import Audio
        from controls import Controls
        from deck_scene import geometries
        from session_controls import SessionControls
        audios=[Audio(),Audio()];controllers=[Controls(a,lambda _:None) for a in audios]
        for c in controllers:
            c.geometry.travel_mode='REAL MM';c.monitor_layout='HORIZONTAL STACKED';c.fader_bar=c.transport_bar=True
        router=SessionControls(controllers);router.choose_view(2)
        deck=round(phase/(math.tau/16))%2;audio=audios[deck];g=geometries(controllers,router.selected)[deck]
        for n in range(241):
            frame=n*384;t=frame/RATE
            # A synthetic calibrated circle, not measured fingertip behavior.
            angle=-1.3+4800*math.sin(math.tau*5*t+phase)*math.tau/(RATE*1.8)
            x,y=g.overview_project(100*math.cos(angle),100*math.sin(angle))
            jitter=(0,144,-144,72,-72)[n%5]
            arrival=frame+(240 if base_age_ms is None else base)+jitter
            if start<=t<start+delay:arrival=round((start+delay)*RATE)+(240 if base_age_ms is None else base)
            audio.arrival=max(audio.arrival,arrival)
            router.message(dict(type='touch_contact',event=['down' if n==0 else 'move',1,round(x),round(y)],
                timestamp=10+t,precise=[x,y],quantum=[1023/799,599/479]))
        commands=audio.commands
    wire=''.join(' '.join(map(str,row))+'\n' for row in commands)
    result=subprocess.run([str(executable),'1000','1' if tracking else '0'],input=wire.encode(),capture_output=True,check=True)
    if not result.stdout or len(result.stdout)%FRAME.size:raise ValueError('Invalid native diagnostic stream')
    rows=list(FRAME.iter_unpack(result.stdout))
    first=64 if whole else round(.45*RATE);end=len(rows) if whole else round(max(.8,start+delay+.2)*RATE)
    if len(rows)<end:raise ValueError('Incomplete mid-stroke observation window')
    window=rows[first:end]
    if whole and any(any(value!=0 for value in row) for row in rows[:64]):raise ValueError('Nonzero initial output guard')
    for i,row in enumerate(window):
        if not all(math.isfinite(value) for value in row[:5]):raise ValueError('Non-finite diagnostic tag')
        if i and abs(row[0]-window[i-1][0]-window[i-1][1])>1e-4:raise ValueError('Discontinuous source position')
    positive=sum(row[1]>.05 and row[2]>=.999 for row in window)
    negative=sum(row[1]<-.05 and row[2]>=.999 for row in window)
    if min(positive,negative)<500:raise ValueError('Insufficient full-gain bidirectional motion')
    speeds=[abs(row[1]) for row in window]
    peak_error=max(abs(row[5]/32768-.5*math.sin(math.tau*1000*row[0]/RATE)*row[2]) for row in window)
    if peak_error>1e-4:raise ValueError('Continuous-window PCM does not match delivered source positions/gain')
    lags=[]
    if not tracking:
        # Match every ordered zero crossing to its known source crossing. No
        # correlation search, per-window phase choice or missing-cycle waiver.
        anchor=RATE*4
        for i in range(65,len(rows)):
            a=rows[i-1][0]-anchor;b=rows[i][0]-anchor
            if (a>0 and b<=0) or (a<0 and b>=0):
                cross=i-1+abs(a)/(abs(a)+abs(b));n=len(lags)+1
                lags.append((cross-64-n*RATE/10)/RATE*1000)
        if len(lags)!=19:raise ValueError('Missing or additional source crossings')
        if abs(lags[0]-(28+base/RATE*1000))>.1:raise ValueError('Nominal startup timeline changed')
        # One sample for deadline rounding, one for crossing measurement.
        if max(lags)>base/RATE*1000+max(28,delay_ms+12)+2*1000/RATE:raise ValueError('Recovery exceeds declared source-crossing delay bound')
    return dict(delay_ms=delay_ms,base_age_ms=base_age_ms,mapped_phase=phase,mapped_view='COMBINED' if tracking else None,mapped_deck=deck+1 if tracking else None,pcm_peak_error=peak_error,source_crossing_lag_ms=lags,commands=len(commands),command_source_peak=math.pi,
                observation_frames=len(window),positive_frames=positive,negative_frames=negative,maximum_rate=max(speeds),
                rates=speeds,trajectory=json.loads(result.stderr))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable',type=Path,help='Compiled tests/controller_audio.c harness')
    parser.add_argument('--delays-ms',type=float,nargs='+',default=(0,12,20,28,40,60))
    parser.add_argument('--whole-gesture',action='store_true',help='Include onset, all motion and final held stop, after the fixed 64-frame initial guard')
    parser.add_argument('--mapped',action='store_true',help='Also exercise Controls/Geometry/Motion/tracking with 16 phases and delivery jitter')
    parser.add_argument('--maximum-rate',type=float,default=3.5)
    args=parser.parse_args()
    if not math.isfinite(args.maximum_rate) or args.maximum_rate<=0:parser.error('Positive finite maximum rate required')
    failed=False
    cases=[(delay,None,None) for delay in args.delays_ms]
    cases.extend((0,None,base) for base in (12,35))
    if args.mapped:cases.extend((delay,n*math.tau/16,None) for n in range(16) for delay in (0,20,40,60))
    for delay,phase,base in cases:
        report=measure(args.executable.resolve(),delay,phase=phase,whole=args.whole_gesture,base_age_ms=base);speeds=report.pop('rates')
        report.update(declared_maximum_rate=args.maximum_rate,
                      above_declared=sum(value>args.maximum_rate for value in speeds))
        report['pass']=report['above_declared']==0;failed|=not report['pass']
        print(json.dumps(report),flush=True)
    return int(failed)


if __name__=='__main__':sys.exit(main())
