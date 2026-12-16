# SPDX-License-Identifier: MIT
"""Visible short arcs across travel options; fixed source-time reference.

Synthetic coordinate cells and declared gestures do not measure sensor or
finger accuracy. Pickup transfer is covered separately by native/device tests.
"""
import json,math,os,subprocess,sys
from controller_audio import Audio,FRAME,RATE,BASE,LEAD,GUARD
from controls import Controls
from geometry import Geometry,SCRATCH_RESPONSES

def run(exe,zoom,comp,response,radius,frequency,observer,tracking,prediction):
    g=Geometry(width_mm=154,height_mm=86,overview_zoom=zoom)
    g.scratch_response=response;g.zoom_compensation=comp
    # Pan a reachable tangent patch to screen centre, including at high zoom.
    x,y=g.overview_project(radius,0)
    g.pan_x+=(512-x)/(g.px*zoom);g.pan_y+=(300-y)/(g.py*zoom)
    amplitude=min(.25,48/(g.py*zoom*radius))
    factor=zoom if comp else 1
    def angle(t):return amplitude*math.sin(math.tau*frequency*t)
    def truth(t):
        a=angle(t)
        if response=='LEGACY ANGLE':a=math.atan2(g.py*math.sin(a),g.px*math.cos(a))
        return a*factor*RATE*1.8/math.tau
    audio=Audio();c=Controls(audio,lambda _:None,g);c.view=0;c.radius_lock=True;c.tracking=tracking
    previous=None;bounds=[];coordinates=[]
    for n in range(241):
        t=n*.01;a=angle(t);x,y=g.overview_project(radius*math.cos(a),radius*math.sin(a))
        x=round(x/1023*799)/799*1023;y=round(y/599*479)/479*599
        assert 32<x<992 and 70<y<560,(zoom,response,radius,x,y)
        coordinates.append((x,y));cell=round(x),round(y)
        if n and cell==previous:continue
        previous=cell;audio.arrival=round(t*RATE)+72
        c.message(dict(type='touch_contact',event=['down' if n==0 else 'move',1,*cell],precise=[x,y],quantum=[1023/799,599/479],timestamp=10+t),geometry=g,record_only=True)
        bounds.append(g.touch_noise(x,y,0,[1023/799,599/479])[1])
    assert audio.held and len(audio.commands)>20
    env=dict(os.environ)
    for key,enabled in (('CUTGLASS_TEST_HAND_FOLLOW',observer),('CUTGLASS_TEST_PREDICTION',prediction)):
        if enabled:env[key]='1'
        else:env.pop(key,None)
    wire=''.join(' '.join(map(str,row))+'\n' for row in audio.commands)
    replay=subprocess.run([exe,'1000',str(int(tracking))],input=wire.encode(),capture_output=True,check=True,env=env)
    rows=list(FRAME.iter_unpack(replay.stdout));delay=LEAD+GUARD+72
    errors=[row[0]-BASE-truth((n-delay)/RATE) for n,row in enumerate(rows) if RATE*.3<n<RATE*2.2]
    rms=math.sqrt(sum(e*e for e in errors)/len(errors));span=max(truth(n*.001) for n in range(1000))
    # Report a comparison budget, not a perceptual acceptance gate: the
    # fastest cases are useful precisely when they expose limitations.
    # Quantization bounds plus a declared finite reconstruction allowance for
    # 31 ms quarter-strokes. No fitted phase or extra latency compensation.
    limit=max(5*max(bounds)+10,.15*span)
    assert math.isfinite(rms) and max(abs(r[1]) for r in rows)<64
    assert max(abs(b[0]-a[0]-a[1]) for a,b in zip(rows[64:],rows[65:]))<1e-5
    return dict(zoom=zoom,compensation=comp,response=response,radius=radius,frequency=frequency,hand_follow='OBSERVER' if observer else 'CURRENT',tracking=tracking,prediction=prediction,quarter_stroke_ms=250/frequency,screen_span_px=max(y for x,y in coordinates)-min(y for x,y in coordinates),position_rms=rms,comparison_budget=limit,within_budget=rms<limit)

if __name__=='__main__':
    # Pair travel/geometry combinations exhaustively; alternate tracker and
    # prediction to cover each state without pretending every cross-product
    # has been measured on the physical instrument.
    index=0
    for zoom in (.25,1,2):
        for comp in (False,True):
            for response in SCRATCH_RESPONSES:
                for radius in (40,100):
                    for frequency in (2,4,8):
                        for observer in (False,True):
                            print(json.dumps(run(sys.argv[1],zoom,comp,response,radius,frequency,observer,bool(index%2),bool((index//2)%2))),flush=True)
                        index+=1
