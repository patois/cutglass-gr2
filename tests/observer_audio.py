# SPDX-License-Identifier: MIT
"""Same declared trajectories and fixed latency for both hand-follow modes.

This is an experimental comparison: absolute motion gates apply to OBSERVER;
CURRENT retains its separate established fast/relative-stabilization gates.
Scores remain visible rather than asserting uniform improvement.
"""
import json,os,sys
from slow_audio import stroke
from controller_audio import gesture

if __name__=='__main__':
    exe=sys.argv[1];os.environ['CUTGLASS_TEST_HAND_FOLLOW']='1'
    for rate in (.005,.01,.025,.05,.1,.25,-.005,-.025,-.1):
        print(json.dumps(stroke(exe,rate,True,False)),flush=True)
    for f in (.25,.5,1,2,4):
        for rate in (.025,.05,.1,.25):
            for rest in (False,True):print(json.dumps(stroke(exe,rate,True,False,frequency=f,from_rest=rest)),flush=True)
    for sparse in (False,True):
        for case in ({},dict(sign=-1),dict(jitter=True),dict(frequency=2,tone=4000),dict(frequency=7,amplitude=1400,tone=250),dict(orientation='TOP',focus='INNER',size=7),dict(orientation='LEFT',cycle=(192,576,480)),dict(orientation='HORIZONTAL',frequency=3,size=10)):
            print(json.dumps(gesture(exe,quantized=True,stabilized=True,change_only=sparse,**case)),flush=True)
