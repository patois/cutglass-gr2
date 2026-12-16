#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Geometry, one-light camera registration and deterministic offline checks."""
import json,math
import numpy as np
import render
import sequence
mi=render.mi
result={'physical_validation':False,'engine':mi.__version__};maximum=0.;maximum_slope=0.;cases=0
emitter_matrices=[]
for side in (0,1):
 for strength in (0.,1.,2.):
  base=None
  for angle in (0.,.713,-.713,math.tau):
   scene=render.scene(side,angle,strength,64);assert len(scene.emitters())==1
   params=mi.traverse(scene);positions=np.array(params['vinyl.vertex_positions']).reshape(-1,3);normals=np.array(params['vinyl.vertex_normals']).reshape(-1,3)
   center=(side-.5)*.5;x=positions[:,0]-center;y=positions[:,1];r=np.hypot(x,y);lift=positions[:,2]-.002
   assert np.all(np.isfinite(positions)) and np.all(np.isfinite(normals))
   assert abs(r.max()-render.RADIUS)<1e-7
   assert lift.min()>-1e-8 and lift.max()<(.002 if side==0 else .001)+1e-7
   assert np.max(np.abs(lift[r<.061]))<1e-8
   assert np.max(np.abs(np.linalg.norm(normals,axis=1)-1))<2e-6
   if strength==0:assert np.max(np.abs(lift))<1e-8 and np.min(normals[:,2])>.999999
   if base is None:base=positions
   else:assert np.max(np.abs(base[:,2]-positions[:,2]))<1e-8
   maximum=max(maximum,float(lift.max()*1000));maximum_slope=max(maximum_slope,float(np.degrees(np.arccos(normals[:,2].min()))));cases+=1
   emitter_matrices.append(np.array(scene.emitters()[0].world_transform().matrix))
   for uv,dx,dy in (([.25,.5],-.085,0),([.5,.25],0,-.085),([.5,.5],0,0)):
    ray,_=scene.sensors()[0].sample_ray(0,0,uv,[.5,.5]);assert abs(ray.o.x-center-dx)<1e-6 and abs(ray.o.y-dy)<1e-6
assert all(np.array_equal(emitter_matrices[0],m) for m in emitter_matrices)
s=render.scene(0,.713,2.,64);a=np.array(mi.render(s,seed=41,spp=8));b=np.array(mi.render(s,seed=41,spp=8));assert np.array_equal(a,b)
# Existing labels, controls, chassis and rim are never resampled or recolored.
base=sequence.native(0);composite=sequence.composite(base,[render.Image.new('RGB',(384,384),(1,2,3)) for _ in (0,1)]);a=np.asarray(base);b=np.asarray(composite);yy,xx=np.mgrid[:600,:1024];protected=np.ones((600,1024),dtype=bool)
for side in (0,1):
 reg=sequence.registration(side);r=np.hypot((xx+.5-reg['cx'])/reg['sx'],(yy+.5-reg['cy'])/reg['sy']);annulus=(r<150.8)&(r>reg['label_radius']+1.25)&(xx>=side*512)&(xx<(side+1)*512);protected[annulus]=False
assert np.array_equal(a[protected],b[protected]);assert np.count_nonzero(np.any(a!=b,axis=-1))==np.count_nonzero(~protected)
result.update(geometry_cases=cases,maximum_mesh_lift_mm=maximum,maximum_vertex_normal_slope_degrees=maximum_slope,one_fixed_emitter=True,projection_registered=True,label_and_assembly_pixels_exact=True,stopped_ray_trace_exact=True)
render.OUT.mkdir(parents=True,exist_ok=True);(render.OUT/'checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
