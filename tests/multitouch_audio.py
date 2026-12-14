# SPDX-License-Identifier: MIT
"""Synthetic native PCM comparison of rigid grips and moving handoffs."""
import math
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry
from controls import Controls
from controller_audio import Audio,FRAME,RATE

def commands(count,handoff,sign):
    g=Geometry(overview_zoom=.3,record_angle=True);a=Audio();c=Controls(a,lambda _:None,g);c.tracking=False
    def theta(frame):return sign*2200*math.sin(math.tau*3*frame/RATE)*math.tau/86400
    def touch(phase,ident,frame):
        angle=theta(frame)+ident*1.1;x,y=g.overview_project(45*math.cos(angle),45*math.sin(angle))
        c.touch([phase,ident,x,y],10+frame/RATE,geometry=g,record_only=True)
    active={0} if handoff else set(range(count))
    for ident in sorted(active):touch('down',ident,0)
    for step in range(1,181):
        frame=step*384;a.arrival=frame
        if handoff and step==40:
            # New contacts arrive before the first finger's same-report move.
            for ident in range(1,count):touch('down',ident,frame);active.add(ident)
        if handoff and step==100:
            # Old finger departs before the survivors' same-report moves.
            touch('up',0,frame);active.remove(0)
        for ident in sorted(active):touch('move',ident,frame)
    return a.commands

def rendered(executable,rows,tracking,previous):
    body=''.join(' '.join(map(str,row))+'\n' for row in rows)
    result=subprocess.run([str(executable),'1000',str(int(tracking)),str(int(previous))],input=body.encode(),capture_output=True,check=True)
    return list(FRAME.iter_unpack(result.stdout))

def check(executable):
    maximum_position=maximum_pcm=0
    for tracking in (False,True):
        for previous in (False,True):
            for sign in (-1,1):
                base=commands(1,False,sign);reference=rendered(executable,base,tracking,previous)
                for count,handoff in ((2,False),(5,False),(2,True),(5,True)):
                    rows=commands(count,handoff,sign)
                    assert abs(sum(r[1] for r in rows)-sum(r[1] for r in base))<1e-6
                    output=rendered(executable,rows,tracking,previous);assert len(reference)==len(output)
                    position=max(abs(a[0]-b[0]) for a,b in zip(reference,output));pcm=max(abs(a[5]-b[5]) for a,b in zip(reference,output))
                    maximum_position=max(maximum_position,position);maximum_pcm=max(maximum_pcm,pcm)
                    assert position<1e-5,(tracking,previous,sign,count,handoff,position)
                    assert pcm<=1,(tracking,previous,sign,count,handoff,pcm)
    print(f'PASS: 32 native multi-contact/handoff comparisons, both interpolation policies and trackers; maximum position error {maximum_position:.9g} frames, PCM {maximum_pcm} LSB')

if __name__=='__main__':check(Path(sys.argv[1]))
