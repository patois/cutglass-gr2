#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""All-theme physical lift, fixed emitter and signed-angle visual checks."""
import ctypes as C,json,math,os,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app'))
os.environ['CUTGLASS_THEME_ART_PATH']=str(ROOT/'build/approved-theme-art')
from pressing_light import load
from palette import RETAINED_THEMES as THEMES
study='--groove-study' in sys.argv
lib=C.CDLL(str(ROOT/'build/appearance-prototype'/('groove-lighting.dylib' if study else 'option4-lighting.dylib')))
surface='option3_groove_surface' if study else 'option4_surface'
args=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4
for name in (surface,'deck_pressing_surface_vertices'):
 fn=getattr(lib,name);fn.argtypes=args;fn.restype=C.c_int
prep=getattr(lib,'option3_study_prepare' if study else 'option4_prepare');prep.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
for ti,theme in enumerate(THEMES):
 for deck in (0,1):
  for black in (0,1):assert prep(ti,deck,black,load(f'{theme.lower()}-{deck+1}-{black}-light',248),248)
lib.option4_flat.argtypes=[C.c_int]
fn=getattr(lib,'option3_study_height' if study else 'option4_height');fn.argtypes=[C.c_int,C.c_int]+[C.c_double]*3;fn.restype=C.c_double
arrays=[np.zeros((9246,20),dtype=np.uint8) for _ in range(3)];a,b,base=arrays
cases=0;maximum=0;measurements=[]
for ti,theme in enumerate(THEMES):
 for deck in (0,1):
  for black in (0,1):
   for radius in (87.3,125.4,150.8):
    for full in (0,1):
     for angle in (0.,.713,-.713,2.1,4.7):
      call=(9246,512.,300.,1.3,1.1,radius,angle,ti,deck,full,black)
      n=getattr(lib,surface)(a.ctypes.data,*call);assert n==(9246 if full else 3486)
      assert n==getattr(lib,surface)(b.ctypes.data,*call);assert np.array_equal(a[:n],b[:n])
      assert n==lib.deck_pressing_surface_vertices(base.ctypes.data,*call)
      assert np.array_equal(a[:n,:8],base[:n,:8]) and np.array_equal(a[:n,11:],base[:n,11:])
      maximum=max(maximum,int(np.max(np.abs(a[:n,8:11].astype(int)-base[:n,8:11].astype(int)))))
      wrapped=list(call);wrapped[6]=angle+math.tau;assert n==getattr(lib,surface)(b.ctypes.data,*wrapped)
      assert np.max(np.abs(a[:n,8:11].astype(int)-b[:n,8:11].astype(int)))<=1
      other=list(call);other[6]=-angle-1.7;getattr(lib,surface)(b.ctypes.data,*other)
      assert n==getattr(lib,surface)(b.ctypes.data,*call);assert np.array_equal(a[:n],b[:n])
      lib.option4_flat(1);getattr(lib,surface)(b.ctypes.data,*call);assert np.array_equal(base[:n],b[:n]);lib.option4_flat(0)
      cases+=1
  max_h=max_slope=max_acc=0.
  for radius in (87.3,125.4,150.8):
   for r in np.linspace(0,radius,48):
    for j in range(120):
     angle=j*math.tau/120;x=r*math.cos(angle);y=r*math.sin(angle);z=fn(ti,deck,radius,x,y);assert -.000001<=z<=1.00001
     step=.01;gx=(fn(ti,deck,radius,x+step,y)-fn(ti,deck,radius,x-step,y))/(2*step);gy=(fn(ti,deck,radius,x,y+step)-fn(ti,deck,radius,x,y-step))/(2*step)
     max_h=max(max_h,z);max_slope=max(max_slope,math.hypot(gx,gy));da=.001
     za=fn(ti,deck,radius,r*math.cos(angle+da),r*math.sin(angle+da));zb=fn(ti,deck,radius,r*math.cos(angle-da),r*math.sin(angle-da))
     max_acc=max(max_acc,abs(za-2*z+zb)/da**2*(45*math.tau/60)**2)
  assert fn(ti,deck,150.8,0,0)==0 and fn(ti,deck,150.8,40,0)==0 and max_slope<.06
  measurements.append(dict(theme=theme,deck=deck+1,peak_lift_mm=max_h,max_slope_degrees=math.degrees(math.atan(max_slope)),max_vertical_acceleration_mm_s2_at_45rpm=max_acc))
 print('Checked',theme,flush=True)
lib.option4_cache_bytes.restype=C.c_size_t
result=dict(cases=cases,schemes=18,identities=36,max_illumination_channel_difference=maximum,additional_native_cache_bytes=lib.option4_cache_bytes(),profiles=measurements,flat_reference_exact=True,geometry_uv_alpha_unchanged=True,stopped_determinism=True,signed_angle_reversibility=True,physical_validation=False)
out=ROOT/'build/vinyl-lighting-v4';out.mkdir(exist_ok=True,parents=True);(out/('groove-study-native-checks.json' if study else 'native-checks.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='profiles'}))
