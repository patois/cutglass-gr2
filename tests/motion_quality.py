# SPDX-License-Identifier: MIT
"""Exercise the production motion estimator and native read-head together."""
from pathlib import Path
import math
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from motion import Motion

def trace(quantized,precise=False):
    m=Motion(math.pi/2 if quantized else 0,10);elapsed=0;rows=[]
    for i in range(100):
        count=(384,480,576)[i%3];elapsed+=count
        angle=2400*math.sin(math.tau*4*elapsed/48000)*math.tau/(48000*1.8)
        if quantized:
            px,py=1024/154,600/86;radius=140;cy=325-radius*py
            x,y=320-radius*px*math.sin(angle),cy+radius*py*math.cos(angle)
            x=round(x/1023*799)/799*1023;y=round(y/599*479)/479*599
            if not precise:x=round(x);y=round(y)
            angle=math.atan2((y-cy)/py,(x-320)/px)
        m.move(angle,10+elapsed/48000)
        position=32768+m.travel/math.tau*48000*1.8
        rows.append(f'{count} {position:.15f} {m.path_velocity:.15f}')
    return '\n'.join(rows)+'\n'

if __name__=='__main__':
    for quantized,precise in ((False,False),(True,False),(True,True)):
        print('Production estimator / '+('sensor fractions' if precise else 'rounded display coordinates' if quantized else 'continuous coordinates'),flush=True)
        subprocess.run([sys.argv[1],'--trace'],input=trace(quantized,precise),text=True,check=True)
