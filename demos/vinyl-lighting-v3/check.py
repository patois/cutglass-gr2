#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check option 3 against option 2 with the actual retained RISOGRAPH maps."""
import ctypes as C,hashlib,importlib.util,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app'))
from pressing_light import load
import os
os.environ['CUTGLASS_THEME_ART_PATH']=str(ROOT/'build/approved-theme-art')
lib=C.CDLL(str(ROOT/'build/appearance-prototype/option3-lighting.dylib'))
class Vertex(C.Structure):
 _fields_=[('x',C.c_float),('y',C.c_float),('r',C.c_uint8),('g',C.c_uint8),('b',C.c_uint8),('a',C.c_uint8),('u',C.c_float),('v',C.c_float)]
args=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4
for name in ('option3_surface','deck_pressing_surface_vertices'):
 fn=getattr(lib,name);fn.argtypes=args;fn.restype=C.c_int
prep=lib.option3_prepare;prep.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
assert not prep(-1,0,None,248)
for deck in (0,1):
 for black in (0,1):assert prep(deck,black,load(f'risograph-{deck+1}-{black}-light',248),248)
a=(Vertex*9246)();b=(Vertex*9246)();base=(Vertex*9246)();cases=0;changed=0;maximum=0
for deck in (0,1):
 for black in (0,1):
  for radius in (87.3,125.4,150.8):
   for full in (0,1):
    for angle in (0.,.713,-.713,2.1,4.7):
     call=(9246,512.,300.,1.3,1.1,radius,angle,12,deck,full,black)
     n=lib.option3_surface(a,*call);assert n==(9246 if full else 3486)
     assert n==lib.option3_surface(b,*call);assert bytes(a)[:n*20]==bytes(b)[:n*20]
     assert n==lib.deck_pressing_surface_vertices(base,*call)
     for i in range(n):
      assert (a[i].x,a[i].y,a[i].u,a[i].v,a[i].a)==(base[i].x,base[i].y,base[i].u,base[i].v,base[i].a)
      delta=max(abs(getattr(a[i],c)-getattr(base[i],c)) for c in ('r','g','b'));assert delta<=255
      changed+=delta>0;maximum=max(maximum,delta)
     wrapped=list(call);wrapped[6]=angle+math.tau
     assert n==lib.option3_surface(b,*wrapped)
     for i in range(n):assert max(abs(getattr(a[i],c)-getattr(b[i],c)) for c in ('r','g','b'))<=1
     # Traversing other angles and returning must exactly reproduce the frame.
     other=list(call);other[6]=-angle-1.7;lib.option3_surface(b,*other)
     assert n==lib.option3_surface(b,*call);assert bytes(a)[:n*20]==bytes(b)[:n*20]
     cases+=1
assert changed and maximum>1
# Flat curvature is exactly option 2, including every vertex/color.
lib.option3_flat.argtypes=[C.c_int];lib.option3_flat(1)
assert n==lib.option3_surface(a,*call);assert n==lib.deck_pressing_surface_vertices(b,*call)
assert bytes(a)[:n*20]==bytes(b)[:n*20];lib.option3_flat(0)
lib.option3_height.argtypes=[C.c_int]+[C.c_double]*3;lib.option3_height.restype=C.c_double
measurements=[]
for deck in (0,1):
 maximum_h=maximum_slope=maximum_accel=0.
 for radius in (87.3,125.4,150.8):
  for r in range(0,151,3):
   if r>radius:continue
   for j in range(180):
    angle=j*math.tau/180;x=r*math.cos(angle);y=r*math.sin(angle);fn=lib.option3_height
    z=fn(deck,radius,x,y);assert 0<=z<=.300001
    step=.01;gx=(fn(deck,radius,x+step,y)-fn(deck,radius,x-step,y))/(2*step);gy=(fn(deck,radius,x,y+step)-fn(deck,radius,x,y-step))/(2*step)
    maximum_h=max(maximum_h,z);maximum_slope=max(maximum_slope,math.hypot(gx,gy))
    da=.001;za=fn(deck,radius,r*math.cos(angle+da),r*math.sin(angle+da));zb=fn(deck,radius,r*math.cos(angle-da),r*math.sin(angle-da))
    maximum_accel=max(maximum_accel,abs(za-2*z+zb)/da**2*(45*math.tau/60)**2)
 assert fn(deck,150.8,0,0)==0 and fn(deck,150.8,40,0)==0
 assert maximum_slope<.01
 measurements.append(dict(deck=deck+1,max_height_mm=maximum_h,max_slope_degrees=math.degrees(math.atan(maximum_slope)),max_vertical_acceleration_mm_s2_at_45rpm=maximum_accel))
lib.option3_cache_bytes.restype=C.c_size_t
result=dict(cases=cases,changed_vertex_samples=changed,max_light_delta=maximum,additional_native_cache_bytes=lib.option3_cache_bytes(),physical_surface_envelope=measurements,flat_matches_option2=True,geometry_uv_alpha_unchanged=True,stopped_determinism=True,signed_angle_reversibility=True,physical_validation=False)
print(json.dumps(result));out=ROOT/'build/vinyl-lighting-v3';out.mkdir(exist_ok=True,parents=True);(out/'native-checks.json').write_text(json.dumps(result,indent=2)+'\n')
