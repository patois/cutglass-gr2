#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Decompose retained rendered pressings, preserving their actual groove artwork."""
import argparse
import json
import math
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'))
from palette import THEMES


def main(root,output):
 output.mkdir(exist_ok=True,parents=True);n=352;yy,xx=np.mgrid[:n,:n];x=(xx+.5)*2.08/n-1.04;y=(yy+.5)*2.08/n-1.04;r=np.hypot(x,y);theta=np.arctan2(y,x)
 metadata={};lamp=(-220.,-1800.,2200.)
 for ti,theme in enumerate(THEMES):
  for deck in (0,1):
   materials=[];pixel=theme in ('ARCADE','8BIT')
   for black in (0,1):
    name=f'{theme.lower()}-{deck+1}-{black}'
    source=Image.open(root/'originals'/f'{name}.png').convert('RGB');rgb=np.asarray(source).astype(float)
    if black:rgb[:]=rgb.mean(2)[:,:,None]
    # Extend the pressing edge before low-pass separation so no metal rim,
    # spindle or background can become a reflection in the vinyl material.
    ex=x*np.minimum(1,.965/np.maximum(r,.0001));ey=y*np.minimum(1,.965/np.maximum(r,.0001))
    ex=(np.clip((ex/2.08+.5)*n-.5,0,n-1)).astype(int);ey=(np.clip((ey/2.08+.5)*n-.5,0,n-1)).astype(int)
    padded=rgb[ey,ex].copy();inner=r<.055
    padded[inner]=np.median(rgb[(r>.08)&(r<.12)],axis=0)
    smooth=np.asarray(Image.fromarray(np.uint8(padded)).filter(ImageFilter.GaussianBlur(3.2))).astype(float)
    material=np.minimum(255,np.maximum(12,np.max(smooth[(r>.08)&(r<.97)],axis=0)*1.2))
    illumination=np.maximum(3,np.minimum(255,smooth/material[None,None,:]*255))
    albedo=np.uint8(np.clip(rgb/illumination*255,0,255))
    if black:albedo[:]=albedo.mean(2).astype(np.uint8)[:,:,None]
    # Estimate the original anisotropic light axis, removing radial groove
    # density from its weight. Preserve each material's own broad lobe shape.
    mask=(r>.43)&(r<.94)
    luminance=smooth.mean(2);angles=((theta+math.pi)/math.tau*360).astype(int)%360
    scores=np.bincount(angles[mask],weights=luminance[mask],minlength=360)/np.maximum(1,np.bincount(angles[mask],minlength=360))
    scores=sum(np.roll(scores,j) for j in range(-5,6))/11
    axis=(int(np.argmax(scores))+.5)*math.tau/360-math.pi
    desired=math.atan2(lamp[1],lamp[0]-(-250 if deck==0 else 250));rotation=desired-axis
    co,si=math.cos(rotation),math.sin(rotation)
    u=(x*co+y*si)/2.08+.5;v=(-x*si+y*co)/2.08+.5
    gx=np.clip(u*n-.5,0,n-1);gy=np.clip(v*n-.5,0,n-1)
    x0=gx.astype(int);y0=gy.astype(int);x1=np.minimum(n-1,x0+1);y1=np.minimum(n-1,y0+1);fx=gx-x0;fy=gy-y0
    if pixel:field=illumination[np.rint(gy).astype(int),np.rint(gx).astype(int)]
    else:field=(illumination[y0,x0]*(1-fx[:,:,None])+illumination[y0,x1]*fx[:,:,None])*(1-fy[:,:,None])+(illumination[y1,x0]*(1-fx[:,:,None])+illumination[y1,x1]*fx[:,:,None])*fy[:,:,None]
    light=Image.fromarray(np.uint8(field)).convert('RGBA').resize((248,248),Image.Resampling.NEAREST if pixel else Image.Resampling.BILINEAR)
    light.save(output/f'{name}-light.png')
    alpha=np.uint8(np.clip((1-r)*n/2.08,0,1)*255)
    if pixel:
     # Retain strict source pixel sampling, including its stepped outer edge.
     im=Image.fromarray(albedo).resize((128,128),Image.Resampling.NEAREST).resize((n,n),Image.Resampling.NEAREST);albedo=np.asarray(im)
     alpha=np.asarray(Image.fromarray(alpha).resize((128,128),Image.Resampling.NEAREST).resize((n,n),Image.Resampling.NEAREST))
    rgba=np.concatenate((albedo,alpha[:,:,None]),2);materials.append(Image.fromarray(rgba))
    reconstructed=albedo.astype(float)*illumination/255
    error=float(np.mean(np.abs(reconstructed[mask]-rgb[mask])))
    metadata[name]=dict(source='originals/'+name+'.png',source_axis_degrees=axis*180/math.pi,lamp_axis_degrees=desired*180/math.pi,rotation_degrees=rotation*180/math.pi,original_reconstruction_mean_error=error,procedural_groove_replacement=False)
   platter=Image.open(ROOT/'build/appearance-prototype/assets'/f'{theme.lower()}-{deck+1}-material.png').crop((0,0,n,n))
   atlas=Image.new('RGBA',(n*3,n));atlas.paste(platter,(0,0));atlas.paste(materials[0],(n,0));atlas.paste(materials[1],(n*2,0));atlas.save(output/f'{theme.lower()}-{deck+1}-material.png')
 (output/'provenance.json').write_text(json.dumps(dict(scene_lamp=lamp,deck_spindles=[(-250,0),(250,0)],materials=metadata),indent=2)+'\n')
 print('Prepared 72 source-retaining material/light pairs under one scene lamp.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'build/vinyl-lighting-v2');p.add_argument('--output',type=Path,default=ROOT/'build/vinyl-lighting-v2/assets');a=p.parse_args();main(a.root,a.output)
