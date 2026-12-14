# SPDX-License-Identifier: MIT
"""Known smooth source motion with one bounded batch-delivery delay.

This opens no devices. A declared mid-stroke window isolates continuation
recovery from startup/lift. The source curve and every command are unchanged;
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


def measure(executable,delay_ms):
    if not math.isfinite(delay_ms) or not 0<=delay_ms<=400:raise ValueError('Delay must be 0..400 ms')
    delay=delay_ms/1000;start=.504;commands=[];previous=0
    for n in range(1,241):
        frame=n*384;t=frame/RATE
        target=4800*math.sin(math.tau*5*t)
        velocity=math.tau*5*4800/RATE*math.cos(math.tau*5*t)
        arrival=round((start+delay)*RATE) if start<=t<start+delay else frame
        commands.append((arrival,target-previous,384/RATE,velocity));previous=target
    wire=''.join(' '.join(map(str,row))+'\n' for row in commands)
    result=subprocess.run([str(executable),'1000','0'],input=wire.encode(),capture_output=True,check=True)
    if not result.stdout or len(result.stdout)%FRAME.size:raise ValueError('Invalid native diagnostic stream')
    rows=list(FRAME.iter_unpack(result.stdout))
    first=round(.45*RATE);end=round(max(.8,start+delay+.2)*RATE)
    if len(rows)<end:raise ValueError('Incomplete mid-stroke observation window')
    window=rows[first:end]
    for i,row in enumerate(window):
        if not all(math.isfinite(value) for value in row[:5]):raise ValueError('Non-finite diagnostic tag')
        if i and abs(row[0]-window[i-1][0]-window[i-1][1])>1e-4:raise ValueError('Discontinuous source position')
    positive=sum(row[1]>.05 and row[2]>=.999 for row in window)
    negative=sum(row[1]<-.05 and row[2]>=.999 for row in window)
    if min(positive,negative)<500:raise ValueError('Insufficient full-gain bidirectional motion')
    speeds=[abs(row[1]) for row in window]
    return dict(delay_ms=delay_ms,commands=len(commands),command_source_peak=math.pi,
                observation_frames=len(window),positive_frames=positive,negative_frames=negative,maximum_rate=max(speeds),
                rates=speeds,trajectory=json.loads(result.stderr))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable',type=Path,help='Compiled tests/controller_audio.c harness')
    parser.add_argument('--delays-ms',type=float,nargs='+',default=(0,12,20,28,40,60))
    parser.add_argument('--maximum-rate',type=float,default=3.5)
    args=parser.parse_args()
    if not math.isfinite(args.maximum_rate) or args.maximum_rate<=0:parser.error('Positive finite maximum rate required')
    failed=False
    for delay in args.delays_ms:
        report=measure(args.executable.resolve(),delay);speeds=report.pop('rates')
        report.update(declared_maximum_rate=args.maximum_rate,
                      above_declared=sum(value>args.maximum_rate for value in speeds))
        report['pass']=report['above_declared']==0;failed|=not report['pass']
        print(json.dumps(report),flush=True)
    return int(failed)


if __name__=='__main__':sys.exit(main())
