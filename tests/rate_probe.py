# SPDX-License-Identifier: MIT
"""Short, unwrapped constant-rate fixture; no instrument devices or timing claims.

The 48-ms stroke fits inside the controller helper's retained history at every
requested rate. Analyze its declared 16..32-ms steady source interval, including
the fixed 28-ms scheduling lead and 64-frame output guard, without phase search.
"""
from pathlib import Path
import json
import math
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry
from deck_scene import record_hit
from controller_audio import Audio,BASE,FRAME,LEAD,GUARD,RATE


def points(geometry,rate,frames=2304,period=192,radius=9):
    """Keep every angular step below 0.8π, accounting for FIXED 100% travel."""
    if not math.isfinite(rate) or not 0<abs(rate)<64:raise ValueError('Rate needs headroom below the reconstruction limit')
    if type(frames) is not int or type(period) is not int or frames<=0 or period<96 or period>960 or frames%period:raise ValueError('Use whole 2..20-ms source intervals and complete steps')
    if not math.isfinite(radius) or not 4<radius<geometry.radius:raise ValueError('Contact must stay on the playable record')
    if geometry.travel_mode not in ('REAL MM','FIXED 100%'):raise ValueError('Use calibrated angular travel for this fixture')
    scale=geometry.overview_zoom if geometry.fixed_zoom_travel else 1
    if not math.isfinite(scale) or scale<=0:raise ValueError('Invalid camera zoom')
    step=abs(rate)*period/RATE*math.tau/1.8/scale
    if step>=math.pi*.8:raise ValueError('Angular step can wrap; increase zoom or shorten the source interval')
    result=[]
    for frame in range(0,frames+1,period):
        angle=rate*frame/RATE*math.tau/1.8/scale
        x,y=geometry.overview_project(radius*math.cos(angle),radius*math.sin(angle))
        if not record_hit(geometry,x,y):raise ValueError('Contact leaves its visible deck viewport')
        result.append((frame,x,y))
    return result


def centered_geometry(zoom=1,travel='REAL MM'):
    g=Geometry();g.overview_zoom=zoom;g.pan_x=0;g.pan_y=-90/(g.overview_fit*g.py);g.travel_mode=travel
    return g


def commands(geometry,rate):
    audio=Audio();c=Controls(audio,lambda _:None,geometry);c.tracking=False
    path=points(geometry,rate)
    for index,(frame,x,y) in enumerate(path):
        audio.arrival=frame
        c.message(dict(type='touch_contact',event=['move' if index else 'down',1,round(x),round(y)],precise=[x,y],timestamp=10+frame/RATE))
        if not audio.held:raise AssertionError('Fixture did not hold the record')
    displacement=sum(row[1] for row in audio.commands);expected=rate*path[-1][0]
    if abs(displacement-expected)>1e-6:raise AssertionError((displacement,expected))
    return audio.commands


def probe(executable,rate):
    rows=commands(centered_geometry(),rate)
    wire=''.join(' '.join(map(str,row))+'\n' for row in rows)
    result=subprocess.run([executable,'100','0'],input=wire.encode(),capture_output=True,check=True)
    frames=list(FRAME.iter_unpack(result.stdout))
    window=[(t,f) for t,f in enumerate(frames) if 768<=t-LEAD-GUARD<=1536]
    assert len(window)==769
    errors=[];samples=[];positions=[];rates=[];gains=[]
    for t,f in window:
        position,velocity,gain,raw_l,raw_r,left,right,reserved=f
        assert all(math.isfinite(v) for v in f[:5]) and left==right
        reference=BASE+rate*(t-LEAD-GUARD)
        positions.append(abs(position-reference));rates.append(velocity);gains.append(gain);samples.append(left/32768)
        errors.append(left/32768-.5*math.sin(math.tau*100*reference/RATE))
    report=dict(requested_rate=rate,events=len(rows),stroke_ms=48,interval_ms=4,
                max_position_error=max(positions),rate_min=min(rates),rate_max=max(rates),gain_min=min(gains),
                output_rms=math.sqrt(sum(v*v for v in samples)/len(samples)),pcm_rms_error=math.sqrt(sum(v*v for v in errors)/len(errors)))
    assert report['max_position_error']<.001 and max(abs(v-rate) for v in rates)<.0001,report
    assert report['gain_min']>.999 and report['output_rms']>.1 and report['pcm_rms_error']<.0001,report
    return report


if __name__=='__main__':
    for rate in (1,3.83,11.73,31.71,63.83):
        for sign in (-1,1):print(json.dumps(probe(sys.argv[1],sign*rate)),flush=True)
    print('PASS: ten signed steady-rate controller probes, unwrapped source travel, full-gain retained audio and phase-aligned PCM',flush=True)
