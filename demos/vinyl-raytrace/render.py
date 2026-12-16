#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline Mitsuba path-traced vinyl study. Never loaded by the application."""
import argparse,hashlib,importlib.util,json,math,sys,time
from pathlib import Path
import numpy as np
from PIL import Image
import mitsuba as mi
import drjit as dr
dr.set_thread_count(6)
mi.set_variant('scalar_rgb')
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'build/vinyl-raytrace'
RADIUS=.1508
SECTORS=512
RINGS=144
PROFILES=json.loads((ROOT/'demos/vinyl-lighting-v4/profiles.json').read_text())['profiles']

def profile(side):return next(p for p in PROFILES if p['theme']=='RISOGRAPH' and p['deck']==side+1)
def angular(side,a):
 p=profile(side);identity=24+side;mix=.12+.08*(identity%4)
 return (1-mix)*(.5+.5*np.cos(a-p['axis_radians']))**(5 if side==0 else 3)+mix*(.5+.5*np.cos(2*a-p['second_phase']))**2
PEAKS=[float(np.max(angular(side,np.linspace(0,math.tau,16384,endpoint=False)))) for side in (0,1)]
def height(side,x,y,strength=1.):
 p=profile(side);r=np.hypot(x,y);t=np.clip((r-.082)/(RADIUS-.082),0,1);s=t**3*(10+t*(-15+6*t));radial=(1-p['radial_mix'])*s+p['radial_mix']*s*s
 return strength*p['peak_lift_mm']*.001*radial*angular(side,np.arctan2(y,x))/PEAKS[side]

def polar_albedo(side):
 """Only the approved glare-free albedo; no lighting map enters this scene."""
 source=np.asarray(Image.open(ROOT/f'app/theme_art/approved-pressings/risograph-{side+1}-0-albedo.png').convert('RGB'))
 # u is radial and v is azimuth, so the anisotropic tangent follows grooves.
 vv,uu=np.mgrid[:1024,:512];r=np.minimum(.955,(uu+.5)/512);theta=(vv+.5)/1024*math.tau
 x=r*np.cos(theta);y=r*np.sin(theta)
 ix=np.clip((x/2.08+.5)*352-.5,0,351);iy=np.clip((y/2.08+.5)*352-.5,0,351)
 x0=ix.astype(int);y0=iy.astype(int);x1=np.minimum(351,x0+1);y1=np.minimum(351,y0+1);fx=ix-x0;fy=iy-y0
 rgb=(source[y0,x0]*(1-fx[...,None])+source[y0,x1]*fx[...,None])*(1-fy[...,None])+(source[y1,x0]*(1-fx[...,None])+source[y1,x1]*fx[...,None])*fy[...,None]
 # Source finish/ink hue is preserved; dielectric substrate is deliberately dark.
 srgb=rgb/255;linear=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)*.35
 return mi.Bitmap(np.float32(linear))

def mesh(side,angle,strength):
 rr,aa=np.meshgrid(np.linspace(.0036,RADIUS,RINGS+1),np.linspace(0,math.tau,SECTORS+1),indexing='ij')
 x=rr*np.cos(aa);y=rr*np.sin(aa);z=height(side,x,y,strength)
 co=math.cos(angle);si=math.sin(angle);worldx=x*co-y*si+(side-.5)*.5;worldy=x*si+y*co
 positions=np.stack((worldx,worldy,z+.002),axis=-1).astype(np.float32)
 # The flat centre supports the unchanged label; normals are geometry-derived.
 row,col=np.mgrid[:RINGS,:SECTORS];a=(row*(SECTORS+1)+col).ravel();b=a+SECTORS+1
 faces=np.stack((np.stack((a,b,b+1),axis=-1),np.stack((a,b+1,a+1),axis=-1)),axis=1).reshape(-1,3).astype(np.uint32)
 texcoords=np.stack(((rr-.0036)/(RADIUS-.0036),aa/math.tau),axis=-1).astype(np.float32)
 # Correct radial UV convention includes the inner hole in source coordinates.
 texcoords[...,0]=rr/RADIUS
 material=mi.load_dict({'type':'principled','base_color':{'type':'bitmap','bitmap':polar_albedo(side),'raw':True,'wrap_mode':'repeat','filter_type':'bilinear'},'metallic':0.,'roughness':.39,'anisotropic':.98,'specular':.5,'spec_tint':.12,'clearcoat':0.,'spec_trans':0.})
 props=mi.Properties();props['bsdf']=material
 obj=mi.Mesh('risograph-'+str(side+1),positions.size//3,len(faces),props,has_vertex_normals=True,has_vertex_texcoords=True)
 params=mi.traverse(obj);params['vertex_positions']=positions.ravel();params['faces']=faces.ravel();params['vertex_texcoords']=texcoords.ravel();params.update()
 return obj

def scene(side,angle,strength,resolution):
 T=mi.ScalarTransform4f
 disc=mesh(side,angle,strength);center=(side-.5)*.5
 # One physical rectangle is shared in world coordinates by both render cameras.
 lamp=T.look_at(origin=[-.22,-1.8,2.2],target=[-.22,0,0],up=[0,0,1])@T.scale([.30,.08,1])
 # Orthographic +y screen convention matches the app's world-to-screen mapping.
 camera=T.look_at(origin=[center,0,1],target=[center,0,0],up=[0,-1,0])@T.scale([-.17,.17,1])
 return mi.load_dict({'type':'scene','integrator':{'type':'path','max_depth':4,'rr_depth':3},'sensor':{'type':'orthographic','to_world':camera,'sampler':{'type':'independent','sample_count':64},'film':{'type':'hdrfilm','width':resolution,'height':resolution,'pixel_format':'rgba','component_format':'float32','rfilter':{'type':'box'}}},'vinyl':disc,'light':{'type':'rectangle','to_world':lamp,'emitter':{'type':'area','radiance':{'type':'rgb','value':[140.,137.7,135.3]}}},'platter':{'type':'disk','to_world':T.translate([center,0,0])@T.scale([.167,.167,1]),'bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[.035,.037,.04]}}}})

def render_disc(side,angle,strength,resolution=512,spp=64):
 start=time.monotonic();s=scene(side,angle,strength,resolution);image=np.array(mi.render(s,seed=41,spp=spp));print(json.dumps(dict(side=side+1,strength=strength,angle=angle,seconds=round(time.monotonic()-start,3))),flush=True)
 rgb=np.clip(image[...,:3],0,None);rgb=rgb/(1+rgb);rgb=np.where(rgb<=.0031308,12.92*rgb,1.055*np.power(rgb,1/2.4)-.055)
 return Image.fromarray(np.uint8(np.clip(rgb,0,1)*255))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--angle',type=float,default=0);p.add_argument('--strength',type=float,default=2);p.add_argument('--spp',type=int,default=64);p.add_argument('--resolution',type=int,default=512);p.add_argument('--side',type=int,choices=(1,2),default=1);args=p.parse_args();OUT.mkdir(parents=True,exist_ok=True)
 render_disc(args.side-1,args.angle,args.strength,args.resolution,args.spp).save(OUT/'test.png')
if __name__=='__main__':main()
