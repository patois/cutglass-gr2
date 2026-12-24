# SPDX-License-Identifier: MIT
"""Declared slow finger trajectories through change-only quantized touch.

Quality gates compare to intended speed, independently of delivered head tags.
These are finite software fixtures, not a sensor calibration or listening test.
"""
import json,math,os,subprocess,sys
from controller_audio import Audio,FRAME,RATE
from controls import Controls
from geometry import Geometry

def stroke(executable,rate,tracking,prediction,zoom=.25,frequency=0,from_rest=False):
    g=Geometry(width_mm=154,height_mm=86);g.overview_zoom=zoom
    cx,cy=g.center;g.pan_x=cx-512/g.px;g.pan_y=cy-300/g.py
    x,y=g.overview_project(0,0)
    g.pan_x+=(512-x)/(g.px*g.overview_zoom);g.pan_y+=(300-y)/(g.py*g.overview_zoom)
    def truth(t):
        if not frequency:return rate*t*RATE
        phase=math.tau*frequency*t
        return rate*RATE/(math.tau*frequency)*((1-math.cos(phase)) if from_rest else math.sin(phase))
    audio=Audio();c=Controls(audio,lambda _:None,g);c.view=0;c.radius_lock=True;c.tracking=tracking
    last=None;times=[]
    for n in range(241):
        t=n*.01;angle=.4+truth(t)*math.tau/(RATE*1.8)/g.actual_zoom(0)
        x,y=g.overview_project(65*math.cos(angle),65*math.sin(angle))
        x=round(x/1023*799)/799*1023;y=round(y/599*479)/479*599
        assert 0<=x<=1023 and 36<y<=599,(x,y)
        cell=round(x),round(y)
        if n and cell==last:continue
        last=cell;times.append(t);audio.arrival=round(t*RATE)+72
        c.message(dict(type='touch_contact',event=['down' if n==0 else 'move',1,*cell],precise=[x,y],quantum=[1023/799,599/479],timestamp=10+t),geometry=g,record_only=True)
    wire=''.join(' '.join(map(str,row))+'\n' for row in audio.commands)
    env=dict(os.environ)
    if prediction:env['CUTGLASS_TEST_PREDICTION']='1'
    else:env.pop('CUTGLASS_TEST_PREDICTION',None)
    replay=subprocess.run([executable,'1000',str(int(tracking))],input=wire.encode(),capture_output=True,check=True,env=env)
    rows=list(FRAME.iter_unpack(replay.stdout));velocity=[r[1] for r in rows[RATE//2:int(RATE*2.15)]]
    if frequency:
        start=RATE//2;delay=RATE*.028+64+72
        expected=[truth((n+1-delay)/RATE)-truth((n-delay)/RATE) for n in range(start,start+len(velocity))]
        rms=math.sqrt(sum((a-b)**2 for a,b in zip(velocity,expected))/len(velocity))
        position_rms=math.sqrt(sum((row[0]-RATE*4-truth((n-delay)/RATE))**2 for n,row in enumerate(rows[start:start+len(velocity)],start))/len(velocity))
        half=max(v[5] for v in audio.commands)
        report=dict(rate=rate,frequency=frequency,from_rest=from_rest,tracking=tracking,prediction=prediction,rate_rms=rms,position_rms=position_rms,cell_half=half)
        assert position_rms<half*1.2 and rms<2*half/(RATE*.028)+abs(rate)*.05,report
    else:
        rms=math.sqrt(sum((v-rate)**2 for v in velocity)/len(velocity));idle=sum(abs(v)<abs(rate)*.01 for v in velocity)/len(velocity)
        report=dict(rate=rate,tracking=tracking,prediction=prediction,zoom=zoom,rate_rms=rms,idle_fraction=idle,min_rate=min(velocity),max_rate=max(velocity),max_report_gap=max(b-a for a,b in zip(times,times[1:])))
        assert rms<abs(rate)*.7,report
        assert idle<.02 and all(v*rate>=0 for v in velocity),report
    # Source positions must remain continuous, with the matching signed speed.
    assert max(abs(b[0]-a[0]-a[1]) for a,b in zip(rows[64:],rows[65:]))<1e-5,report
    return report

if __name__=='__main__':
    for tracking in (False,True):
        for rate in (.005,.01,.025,.05,.1,.25,-.005,-.025,-.1):
            off=stroke(sys.argv[1],rate,tracking,False)
            on=stroke(sys.argv[1],rate,tracking,True)
            assert abs(off['rate_rms']-on['rate_rms'])<1e-10,(off,on)
            if abs(rate)==.005:assert on['rate_rms']<abs(rate)*.30,on
            print(json.dumps(on),flush=True)

    for tracking in (False,True):
        for frequency in (.25,.5,1,2,4):
            for rate in (.025,.05,.1,.25):
                for from_rest in (False,True):
                    off=stroke(sys.argv[1],rate,tracking,False,frequency=frequency,from_rest=from_rest)
                    on=stroke(sys.argv[1],rate,tracking,True,frequency=frequency,from_rest=from_rest)
                    assert abs(off['rate_rms']-on['rate_rms'])<1e-10,(off,on)
                    print(json.dumps(on),flush=True)
