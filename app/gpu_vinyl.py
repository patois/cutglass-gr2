# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded resident mesh/normal cache in the existing SDL GLES2 context."""
import ctypes as C
import math
import os
from pathlib import Path
import struct
import time
from collections import OrderedDict
from palette import RETAINED_THEMES

ROOT=Path(__file__).resolve().parent

class GpuVinyl:
    def __init__(self,pressings):
        self.pressings=pressings;self.d=pressings.display;self.handle=None;self.enabled=False
        self.cache=OrderedDict();self.bases=[None,None];self.lib=None
        self.d.renderer_info['gpu_vinyl']='CPU fallback'
        if os.environ.get('CUTGLASS_GPU_VINYL')=='0' or self.d.renderer_info.get('name')!='opengles2':return
        path=ROOT/'libcutglass-gpu.so'
        if not path.is_file():return
        lib=C.CDLL(str(path));p=C.c_void_p;i=C.c_int;d=C.c_double
        for name,args,result in (
                ('cg_gpu_open',[p,p,p,C.c_char_p,C.c_char_p,p,i],p),('cg_gpu_close',[p],None),
                ('cg_gpu_upload',[p,i,p,i,p],i),('cg_gpu_draw',[p,i]+[d]*6+[i]*5,i),
                ('cg_gpu_error',[p],C.c_char_p),('cg_gpu_uploads',[p],C.c_uint),('cg_gpu_draws',[p],C.c_uint)):
            fn=getattr(lib,name);fn.argtypes=args;fn.restype=result
        self.native=getattr(pressings,'curvature_library',self.d.audio.lib)
        self.mesh=getattr(self.native,'option4_gpu_mesh',self.native.deck_pressing_gpu_mesh)
        self.mesh.argtypes=[p,i,d,i,i,i];self.mesh.restype=i
        self.normals=getattr(self.native,'option4_gpu_normals',None)
        self.relief=getattr(self.native,'option4_gpu_relief',None)
        if self.normals:self.normals.argtypes=[d,i,i];self.normals.restype=p
        if self.relief:self.relief.argtypes=[i,i];self.relief.restype=i
        self.base=self.d.audio.lib.deck_pressing_base_vertices
        self.base.argtypes=[p,i]+[d]*5+[i]*2;self.base.restype=i
        error=C.create_string_buffer(512);self.lib=lib
        self.d.flush()
        self.handle=lib.cg_gpu_open(C.c_void_p(self.d.s._handle),self.d.renderer,pressings.texture,
            (ROOT/'gpu_vinyl.vert').read_bytes(),(ROOT/'gpu_vinyl.frag').read_bytes(),error,len(error))
        if not self.handle:
            self.d.renderer_info['gpu_vinyl']='CPU fallback: '+error.value.decode(errors='replace');return
        self.enabled=True;self.d.renderer_info.update(gpu_vinyl='resident GLES2 shader',gpu_vinyl_cache_slots=6,
            gpu_vinyl_index_bytes=(9216+3456)*2,gpu_vinyl_normal_storage='bounded six RGB32F fields; driver allocation may differ')
        self.vertices=(C.c_float*(1625*10))()
        try:
            for key,radius,black in getattr(self.d,'gpu_initial',()):self.slot(key,radius,black)
        except BaseException:
            self.close();raise
    def slot(self,key,radius,black):
        theme,side=key.split('/');theme=RETAINED_THEMES.index(theme);side=int(side)-1
        identity=(theme,side,float(radius),bool(black))
        if identity in self.cache:
            value=self.cache.pop(identity);self.cache[identity]=value;return value
        if len(self.cache)<6:slot=len(self.cache)
        else:_,(slot,_,_)=self.cache.popitem(last=False)
        started=time.perf_counter() if self.d.profile is not None else None;count=self.mesh(self.vertices,1625,radius,theme,side,int(black))
        if count!=1625:raise RuntimeError('Cannot prepare resident vinyl mesh')
        relief=bool(self.relief and self.relief(theme,side))
        normals=self.normals(radius,theme,side) if relief and self.normals else None
        self.d.flush()
        if not self.lib.cg_gpu_upload(self.handle,slot,self.vertices,count,normals):
            raise RuntimeError(self.lib.cg_gpu_error(self.handle).decode(errors='replace'))
        from pressing_light import CELLS
        tile=CELLS[(theme*2+side)*2+int(black)]
        value=(slot,tile,relief);self.cache[identity]=value
        if self.d.profile is not None:self.d.profile['gpu_upload_ms']=self.d.profile.get('gpu_upload_ms',0)+(time.perf_counter()-started)*1000
        return value
    def draw(self,g,key,angle,black,full,overview):
        d=self.d;started=time.perf_counter() if getattr(d,'profile',None) is not None else None;project=g.overview_project if overview else g.project
        cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1);sx=g.px*zoom;sy=g.py*zoom
        theme,side=key.split('/');index=int(side)-1;theme_index=RETAINED_THEMES.index(theme)
        base_key=struct.pack('=5d',cx,cy,sx,sy,g.radius)+key.encode()+bytes((bool(black),))
        cached=self.bases[index]
        if cached is None or cached[0]!=base_key:
            buffer=C.create_string_buffer(1182*20)
            n=self.base(buffer,1182,cx,cy,sx,sy,g.radius,theme_index,int(black))
            if n!=30:raise RuntimeError('Cannot prepare GPU platter')
            if hasattr(d,'append_lamp_native'):
                n=d.append_lamp_native(buffer,1182,n,cx,cy,sx,sy,theme_index*2+index)
            cached=(base_key,buffer,n);self.bases[index]=cached
        slot,tile,relief=self.slot(key,g.radius,black)
        if d.profile is not None:d.profile['surface_prepare_ms']+=(time.perf_counter()-started)*1000;started=time.perf_counter()
        if not d.textured_vertices(self.pressings.texture,cached[1],cached[2]):raise RuntimeError('Cannot draw GPU platter')
        d.flush()
        if not self.lib.cg_gpu_draw(self.handle,slot,cx,cy,sx,sy,g.radius,float(angle),tile[0],tile[1],int(black),int(full),int(relief)):
            raise RuntimeError(self.lib.cg_gpu_error(self.handle).decode(errors='replace'))
        if d.profile is not None:d.profile['surface_submit_ms']+=(time.perf_counter()-started)*1000
        if d.profile is not None:d.renderer_info.update(gpu_vinyl_uploads=self.lib.cg_gpu_uploads(self.handle),gpu_vinyl_draws=self.lib.cg_gpu_draws(self.handle))
    def close(self):
        if self.handle:self.d.flush();self.lib.cg_gpu_close(self.handle);self.handle=None

def prepare(pressings):
    d=pressings.display
    try:gpu=GpuVinyl(pressings)
    except (OSError,ValueError,RuntimeError,AttributeError) as error:
        d.renderer_info['gpu_vinyl']='CPU fallback: '+str(error);return
    if gpu.enabled:pressings.gpu=gpu
