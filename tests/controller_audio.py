# SPDX-License-Identifier: MIT
"""Known gestures through actual Controls/Geometry/Motion/native queued rendering.

Physical sensor-grid quantization is synthetic here. This measures a software
transfer path, not human feel or the accuracy/latency of an actual instrument.
The declared 28 ms source timeline and 64-frame output guard are accounted
for explicitly; no correlation search chooses a flattering phase alignment.
"""
from pathlib import Path
import math
import json
import struct
import subprocess
import sys
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,FOCUS_FRACTIONS
RATE=48000
BASE=RATE*4
FRAME=struct.Struct('<dffffhhI')
LEAD=RATE*28//1000
GUARD=64

class Audio:
    def __init__(self):self.commands=[];self.arrival=0;self.held=False
    def set(self,key,value):
        if key==10:self.held=bool(value)
    def drag(self,delta,seconds,velocity,sigma=0,half=0,*,source_time=None):self.commands.append((self.arrival,delta,seconds,velocity,sigma,half,max(0,self.arrival/RATE-(source_time-10)) if source_time is not None else 0))
    def status(self):return SimpleNamespace(playing=True,recording=True)

def quality_failures(report,minimum_interval):
    """Existing finite quality bounds, shared with the queue comparison probe."""
    failures=[]
    def require(condition,name):
        if not condition:failures.append(name)
    if not report['quantized']:
        require(report['position_rms']<1.2,'position')
        require(report['pcm_rms']<.06,'pcm')
        require(report['opposite_rate_fraction']<.001,'direction')
    else:
        sigma=report['grid_sigma_frames']
        require(report['position_rms']<3*sigma+1.2,'position')
        require(report['modulation_rms']<((1.6*sigma+2) if report['change_only'] else (1.1*sigma+1.2)),'modulation')
        require(report['rate_rms']<4*sigma/minimum_interval+.005,'rate')
    return failures

def gesture(executable,frequency=4,amplitude=2200,tone=1000,quantized=False,orientation='VERTICAL',focus='OUTER',size=12,jitter=False,sign=1,cycle=(384,480,576),validate=True,change_only=False,stabilized=False,tracking=True):
    g=Geometry(size=size,focus=focus,orientation=orientation)
    audio=Audio();c=Controls(audio,lambda _:None,g);c.view=0;c.tracking=tracking
    # Position the sole Overview camera at life size on the same world region
    # as the independent calibrated projection, retaining comparable fixtures.
    cx,cy=g.center;g.overview_zoom=1
    g.pan_x=cx-512/g.px;g.pan_y=cy-(300+90/g.overview_fit)/g.py
    r=g.radius*FOCUS_FRACTIONS[focus];origin=dict(VERTICAL=0,HORIZONTAL=math.pi/2,LEFT=math.pi,TOP=-math.pi/2)[orientation]
    def truth(t):return sign*amplitude*math.sin(math.tau*frequency*t/RATE)
    def point(t):
        a=origin+truth(t)*math.tau/(RATE*1.8);x,y=g.overview_project(r*math.cos(a),r*math.sin(a))
        if quantized:x=round(x/1023*799)/799*1023;y=round(y/599*479)/479*599
        return x,y
    last=None
    def contact(phase,t):
        nonlocal last
        x,y=point(t);integer=(round(x),round(y))
        if phase=='move' and change_only and integer==last:return
        last=integer
        c.message(dict(type='touch_contact',event=[phase,1,round(x),round(y)],precise=[x,y],quantum=[1023/799,599/479] if stabilized else None,timestamp=10+t/RATE))
    contact('down',0);assert audio.held
    elapsed=0
    for i in range(200):
        elapsed+=cycle[i%len(cycle)]
        audio.arrival=elapsed+((192 if i%2 else -192) if jitter and i else 0)
        contact('move',elapsed)
    assert 20<len(audio.commands)<=200
    command=''.join(' '.join(map(str,row))+'\n' for row in audio.commands)
    result=subprocess.run([executable,str(tone),'1' if tracking else '0'],input=command.encode(),capture_output=True,check=True)
    assert len(result.stdout)%FRAME.size==0
    positions=[];audio_error=0;rate_error=0;direction=0
    for t,(position,velocity,gain,raw_l,raw_r,left,right,reserved) in enumerate(FRAME.iter_unpack(result.stdout)):
        assert left==right
        if t<GUARD:assert position==0 and left==0
        elif t<LEAD+GUARD:assert position==BASE
        source=t-LEAD-GUARD
        if t<RATE*.2 or t>elapsed-RATE*.04:continue
        reference=BASE+truth(source);expected=.5*math.sin(math.tau*tone*reference/RATE)
        exact_rate=truth(source+1)-truth(source)
        positions.append(position-reference);audio_error+=(left/32768-expected)**2;rate_error+=(velocity-exact_rate)**2
        if velocity*exact_rate<0 and abs(exact_rate)>.05:direction+=1
    n=len(positions);bias=sum(positions)/n
    trajectory=json.loads(result.stderr)
    report=dict(stabilized=stabilized,tracking=tracking,trajectory=trajectory,change_only=change_only,events=len(audio.commands),max_interval_ms=max(v[2] for v in audio.commands)*1000,quantized=quantized,frequency=frequency,amplitude=amplitude,tone=tone,orientation=orientation,focus=focus,size=size,jitter=jitter,sign=sign,
                position_rms=math.sqrt(sum(v*v for v in positions)/n),modulation_rms=math.sqrt(sum((v-bias)**2 for v in positions)/n),bias=bias,
                rate_rms=math.sqrt(rate_error/n),pcm_rms=math.sqrt(audio_error/n),opposite_rate_fraction=direction/n)
    # These are finite software quality gates, not perceptual acceptance bounds.
    # Uniform quantization variance propagated through the local polar Jacobian.
    # This is a declared synthetic noise scale, not measured sensor accuracy.
    step_x=1023/799/g.px;step_y=599/479/g.py
    sigma=RATE*1.8/math.tau/r*math.hypot(step_x*math.sin(origin),step_y*math.cos(origin))/math.sqrt(12)
    report['grid_sigma_frames']=sigma
    if validate:assert not quality_failures(report,min(cycle)),report
    return report

if __name__=='__main__':
    import json
    cases=[{},dict(sign=-1),dict(jitter=True),dict(frequency=2,tone=4000),dict(frequency=7,amplitude=1400,tone=250),dict(orientation='TOP',focus='INNER',size=7),dict(orientation='LEFT',cycle=(192,576,480)),dict(orientation='HORIZONTAL',frequency=3,size=10)]
    baseline={}
    for quantized in (False,True):
        for index,case in enumerate(cases):
            report=gesture(sys.argv[1],quantized=quantized,**case);baseline[(quantized,False,index)]=report;print(json.dumps(report),flush=True)
    for index,case in enumerate(cases):
        report=gesture(sys.argv[1],quantized=True,change_only=True,**case);baseline[(True,True,index)]=report;print(json.dumps(report),flush=True)

    for sparse in (False,True):
        for index,case in enumerate(cases):
            report=gesture(sys.argv[1],quantized=True,stabilized=True,change_only=sparse,**case);direct=baseline[(True,sparse,index)]
            assert report['position_rms']<direct['position_rms']*.95,(report,direct)
            assert report['pcm_rms']<direct['pcm_rms']*.995,(report,direct)
            assert report['trajectory']['tracked']>0 and report['trajectory']['failures']==0,report
            print(json.dumps(report),flush=True)
