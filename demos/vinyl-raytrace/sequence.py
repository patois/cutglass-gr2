#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Prerender matched RISOGRAPH frames; hybrid ray-traced vinyl/native assembly."""
import argparse,hashlib,importlib.util,io,json,math,sys,time,urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
import render
ROOT=render.ROOT;OUT=render.OUT
sys.path.insert(0,str(ROOT/'app'))
from geometry import Geometry
from theme_layouts import layout
spec=importlib.util.spec_from_file_location('reference',ROOT/'demos/appearance-redesign/render.py');reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
N=108

def native(phase):
 path=OUT/'native'/f'{phase:03}.png'
 if not path.is_file():
  path.parent.mkdir(parents=True,exist_ok=True)
  data=urllib.request.urlopen('http://127.0.0.1:8776/frame.png?theme=RISOGRAPH&option=3&full=1&angle='+str(phase*math.tau/N),timeout=30).read();Image.open(io.BytesIO(data)).verify();temporary=path.with_suffix('.tmp');temporary.write_bytes(data);temporary.replace(path)
 return Image.open(path).convert('RGB')

def registration(side):
 g=reference.Renderer.geometry(None,'RISOGRAPH',side,12,'combined',1.,'OFF');cx,cy=g.overview_project(0,0)
 return dict(cx=cx,cy=cy,sx=g.px*g.overview_zoom,sy=g.py*g.overview_zoom,label_radius=layout('RISOGRAPH',side)['label_world'])

def composite(base,discs):
 out=np.asarray(base).copy();yy,xx=np.mgrid[:600,:1024]
 for side,disc in enumerate(discs):
  reg=registration(side);x=(xx+.5-reg['cx'])/reg['sx'];y=(yy+.5-reg['cy'])/reg['sy'];r=np.hypot(x,y)
  # Completely replace the record annulus. Preserve all label/assembly pixels.
  mask=(r<150.8)&(r>reg['label_radius']+1.25)
  mask &= (xx>=side*512)&(xx<(side+1)*512)
  rgb=np.asarray(disc);n=rgb.shape[0];u=np.clip((x/340+.5)*n-.5,0,n-1);v=np.clip((y/340+.5)*n-.5,0,n-1)
  x0=u.astype(int);y0=v.astype(int);x1=np.minimum(n-1,x0+1);y1=np.minimum(n-1,y0+1);fx=u-x0;fy=v-y0
  sample=(rgb[y0,x0]*(1-fx[...,None])+rgb[y0,x1]*fx[...,None])*(1-fy[...,None])+(rgb[y1,x0]*(1-fx[...,None])+rgb[y1,x1]*fx[...,None])*fy[...,None]
  out[mask]=np.uint8(np.clip(np.rint(sample[mask]),0,255))
 return Image.fromarray(out)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--strengths',type=float,nargs='+',default=[2,1,0]);p.add_argument('--frames',type=int,nargs='*');p.add_argument('--spp',type=int,default=96);p.add_argument('--resolution',type=int,default=384);args=p.parse_args()
 OUT.mkdir(parents=True,exist_ok=True);start=time.monotonic();done=0
 # Make one genuine static comparison available before the long motion bake.
 if args.frames is None:
  for strength in (1,0):
   target=OUT/('ray-'+str(strength));target.mkdir(exist_ok=True)
   output=target/'000.png'
   if not output.is_file():
    image=composite(native(0),[render.render_disc(side,0,strength,args.resolution,args.spp) for side in (0,1)])
    image.save(output,format='PNG',compress_level=1)
 for strength in args.strengths:
  target=OUT/('ray-'+str(int(strength)));target.mkdir(exist_ok=True)
  for phase in (args.frames if args.frames is not None else range(N)):
   assert 0<=phase<N
   output=target/f'{phase:03}.png'
   if output.is_file():continue
   base=native(phase);discs=[render.render_disc(side,phase*math.tau/N,strength,args.resolution,args.spp) for side in (0,1)]
   image=composite(base,discs);temporary=output.with_suffix('.tmp');image.save(temporary,format='PNG',compress_level=1);temporary.replace(output);done+=1
   print(json.dumps(dict(completed=done,strength=strength,phase=phase,elapsed_seconds=round(time.monotonic()-start,1))),flush=True)
 settings=dict(engine='Mitsuba',version=render.mi.__version__,variant='scalar_rgb',samples_per_pixel=args.spp,disc_resolution=args.resolution,angles=N,seconds_per_revolution=1.8,light_center_m=[-.22,-1.8,2.2],light_dimensions_m=[.6,.16],exposure='fixed / channel-wise Reinhard then sRGB',hybrid=True,native_labels_and_assembly=True,physical_device_changed=False,rendered_strengths=args.strengths)
 (OUT/'render-settings.json').write_text(json.dumps(settings,indent=2)+'\n')
if __name__=='__main__':main()
