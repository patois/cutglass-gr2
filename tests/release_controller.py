# SPDX-License-Identifier: MIT
"""Synthetic release gestures through Controls/Geometry/Motion/native audio.

Checks direction and nominal source-rate units; encoded cells are modeled
uncertainty, not measured fingertip precision or physical release acceptance.
"""
from pathlib import Path
import json
import math
import struct
import subprocess
import sys
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry

RATE=48000
FRAME=struct.Struct('<dffffhhI')
class Audio:
    def __init__(self):self.arrival=0;self.commands=[]
    def set(self,key,value):self.commands.append(f'{self.arrival} S {key} {float(value):.17g}')
    def drag(self,delta,seconds,velocity,sigma=0,half=0,*,source_time=None):
        self.commands.append(f'{self.arrival} D {delta:.17g} {seconds:.17g} {velocity:.17g} {sigma:.17g} {half:.17g} {max(0,self.arrival/RATE-(source_time-10)) if source_time is not None else 0:.17g}')
    def status(self):return SimpleNamespace(playing=True,recording=True,cue_valid=True)

def gesture(executable,sign=1,speed=1,period=.01,reverse_reports=1,quantized=False,final_on_up=False,orientation='VERTICAL',size=12,hold=0,restart=None,delayed=False,settle=None,brake=False):
    g=Geometry(size=size,focus='INNER',orientation=orientation);audio=Audio();c=Controls(audio,lambda _:None,g);c.view=0;c.apply_record_model()
    # Position the sole Overview camera at life size on the same world region
    # as the independent calibrated projection, retaining comparable fixtures.
    cx,cy=g.center;g.overview_zoom=1
    g.pan_x=cx-512/g.px;g.pan_y=cy-(300+90/g.overview_fit)/g.py
    origin=dict(VERTICAL=0,HORIZONTAL=math.pi/2,LEFT=math.pi,TOP=-math.pi/2)[orientation]
    angle=origin;stamp=10;halves=[]
    def contact(phase):
        x,y=g.overview_project(40*math.cos(angle),40*math.sin(angle))
        if quantized:x=round(x/1023*799)/799*1023;y=round(y/599*479)/479*599
        assert 0<=x<=1023 and 0<=y<=599,(x,y,orientation,size)
        half=g.touch_noise(x,y,0,[1023/799,599/479])[1] if quantized else 0;halves.append(half)
        audio.arrival=round((stamp-10)*RATE)
        c.touch([phase,1,round(x),round(y)],stamp,[x,y],[1023/799,599/479] if quantized else [1,1] if delayed else None)
    contact('down');assert c.contacts[1][0]=='disk'
    for i in range(6):
        angle+=sign*speed*period*math.tau/1.8;stamp+=period;contact('move')
    if restart is not None:
        if delayed:
            angle+=sign*.001;stamp+=.021
        else:stamp+=period
        contact('move')
    next_speed=-sign*speed if restart is None else sign*restart
    if settle is not None:next_speed=sign*settle
    for i in range(reverse_reports):
        elapsed=.024 if delayed and i==1 else period
        # A linear brake of 125×/s, measured at interval midpoints.
        step=sign*(settle+2.5-i) if brake else next_speed
        angle+=step*elapsed*math.tau/1.8;stamp+=elapsed
        if final_on_up and i==reverse_reports-1:contact('up')
        else:contact('move')
    if not final_on_up:stamp+=hold if hold else .002;contact('up')
    assert not c.contacts
    result=subprocess.run([executable],input=('\n'.join(audio.commands)+'\n').encode(),capture_output=True,check=True)
    report=json.loads(result.stderr);expected=0 if hold else next_speed
    if brake and not final_on_up:expected=sign*max(0,settle-.25)
    # Two endpoint-cell bounds provide a finite synthetic secant-error budget.
    # The existing curvature prior and quantized sampling add a small margin.
    bound=2*max(halves)/(RATE*period)+.025 if quantized else .00001
    assert abs(report['speed']-expected)<bound,(report,expected,bound)
    assert report['handoff_speed']==report['speed']
    assert len(result.stdout)%FRAME.size==0
    error=0;count=0
    for position,velocity,gain,raw_l,raw_r,left,right,reserved in FRAME.iter_unpack(result.stdout):
        assert left==right and math.isfinite(position) and math.isfinite(velocity)
        if position:
            reference=.4*math.sin(math.tau*1000*position/RATE)*gain
            error+=(left/32768-reference)**2;count+=1
    rms=math.sqrt(error/count);assert rms<.00006,(report,rms)
    report.update(sign=sign,speed_truth=speed,period=period,reverse_reports=reverse_reports,quantized=quantized,final_on_up=final_on_up,orientation=orientation,size=size,hold=hold,pcm_rms=rms,error_bound=bound)
    return report

def stopped_lift(executable,sign,wobble,rim,*,gap=None,lever=75):
    # A stopped motor leaves the platter free to turn under the record.
    # Holding the rim isolates the record's release from this back-drive.
    g=Geometry(overview_zoom=.133,zoom_compensation=True)
    g.scratch_response='SPINDLE GUARD'
    audio=Audio();c=Controls(audio,lambda _:None,g);c.radius_lock=True;c.apply_record_model()
    if rim:audio.set(30,1)
    last=9 if gap else 8
    for k in range(last+1):
        if gap:
            angle=sign*(min(k,8)*.023+(wobble if k==last else 0))
            radius=lever
            audio.arrival=384*min(k,8)+(round(gap*RATE) if k==last else 0)
        else:
            angle=sign*(min(k,6)*.03+(wobble if k==last else 0))
            radius=75 if k<=6 else 73
            audio.arrival=480*min(k,6)+192*max(0,k-6)
        x,y=g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
        phase='down' if k==0 else 'up' if k==last else 'move'
        c.touch([phase,1,round(x),round(y)],10+audio.arrival/RATE,[x,y],[1,1])
    assert not c.contacts
    result=subprocess.run([executable,'--unpowered'],input=('\n'.join(audio.commands)+'\n').encode(),capture_output=True,check=True)
    report=json.loads(result.stderr)
    assert report['speed']==report['handoff_speed']==0,report
    expected=sign*(.184+wobble if gap else .18+wobble*73/75)*g.actual_zoom(0)*RATE*1.8/math.tau
    requested=sum(float(row.split()[2]) for row in audio.commands if row.split()[1]=='D')
    assert abs(requested-expected)<1e-6,(requested,expected)
    travel=report['handoff_position']-4*RATE
    # A change-only pause can leave the tracking endpoint anywhere
    # inside its encoded cell. Check the release speed separately above.
    tolerance=g.touch_noise(x,y,0,[1,1])[1] if gap else .01
    assert abs(travel-expected)<tolerance,(report,travel,expected)
    position,velocity=FRAME.unpack_from(result.stdout,-FRAME.size)[:2]
    drift=position-report['handoff_position']
    if rim:
        assert velocity==0 and abs(drift)<1e-6,(report,drift,velocity)
    else:
        assert velocity*sign>0 and drift*sign>0,(report,drift,velocity)
    return travel,drift

if __name__=='__main__':
    total=0;worst=0
    for quantized in (False,True):
        for final_on_up in (False,True):
            for sign in (-1,1):
                for index,speed in enumerate((.5,1,2)):
                    for n,period in enumerate((.008,.01,.016)):
                        report=gesture(sys.argv[1],sign,speed,period,1+index,quantized,final_on_up,('VERTICAL','HORIZONTAL','LEFT','TOP')[(index+n)%4],7 if n%2 else 12)
                        worst=max(worst,report['pcm_rms']);total+=1;print(json.dumps(report),flush=True)
    for sign in (-1,1):
        for quantized in (False,True):
            report=gesture(sys.argv[1],sign=sign,quantized=quantized,hold=.04)
            total+=1;worst=max(worst,report['pcm_rms']);print(json.dumps(report),flush=True)
    for sign in (-1,1):
        for final_on_up in (False,True):
            for restart in (.25,1.,1.75,-1.):
                for count in (1,2,3):
                    report=gesture(sys.argv[1],sign=sign,speed=1.,reverse_reports=count,quantized=count==2,final_on_up=final_on_up,restart=restart)
                    worst=max(worst,report['pcm_rms']);total+=1
    for sign in (-1,1):
        for final_on_up in (False,True):
            for restart in (.5,1.,-1.):
                report=gesture(sys.argv[1],sign=sign,speed=1.,period=.008,reverse_reports=2,
                               final_on_up=final_on_up,restart=restart,delayed=True)
                worst=max(worst,report['pcm_rms']);total+=1
    for sign in (-1,1):
        for final_on_up in (False,True):
            for settle in (.5,1,1.5):
                report=gesture(sys.argv[1],sign=sign,speed=6,period=.008,reverse_reports=3,
                               final_on_up=final_on_up,settle=settle)
                worst=max(worst,report['pcm_rms']);total+=1
    for sign in (-1,1):
        for final_on_up in (False,True):
            for settle in (0.,.5):
                report=gesture(sys.argv[1],sign=sign,speed=3,period=.008,reverse_reports=3,
                               final_on_up=final_on_up,settle=settle,brake=True)
                worst=max(worst,report['pcm_rms']);total+=1
    for sign in (-1,1):
        for wobble in (0,-.0005,.0005):
            held=stopped_lift(sys.argv[1],sign,wobble,True)
            free=stopped_lift(sys.argv[1],sign,wobble,False)
            assert abs(held[0]-free[0])<1e-6,(held,free)
    for sign in (-1,1):
        for gap in (.021,.050):
            for lever in (75,55,105):
                held=stopped_lift(sys.argv[1],sign,.001,True,gap=gap,lever=lever)
                free=stopped_lift(sys.argv[1],sign,.001,False,gap=gap,lever=lever)
                assert abs(held[0]-free[0])<1e-6,(held,free)
    print('PASS: 24 paused lifts with held and free platter, three radii and both signs')
    print('PASS: 12 unpowered lifts, zero handoff with independent rim hold and signed free-platter coast')
    print(f'PASS: {total} full-controller releases, exact native momentum handoff, worst PCM RMS {worst:.9f}',flush=True)
