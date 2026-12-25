# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Circular PVC material; fixed paired lighting, one bounded startup atlas."""
import time
import ctypes as C
import os
import struct
from pathlib import Path
import zlib
from palette import RETAINED_THEMES as THEMES
from loading import report as boot_progress

SIZE=4096
TILE=352
CELLS=tuple((x*360+4,y*360+4) for y in range(11) for x in range(11) if x>=6 or y>=6)

def load(name,size):
 root=Path(os.environ.get('CUTGLASS_THEME_ART_PATH') or Path(__file__).with_name('theme-art'))
 decoder=zlib.decompressobj();raw=decoder.decompress((root/('pressing-'+name+'.argb.z')).read_bytes(),size*size*4+1)
 if len(raw)!=size*size*4 or not decoder.eof or decoder.unconsumed_tail or decoder.unused_data:raise ValueError('Invalid approved pressing cache: '+name)
 return (C.c_uint32*(size*size)).from_buffer_copy(raw)

def light_pixels(lib,theme,index,black):
 from labels import vinyl_color
 from vinyl_colors import VINYL_COLORS
 color=None if black else VINYL_COLORS[vinyl_color(theme,index)]
 color=color or (18,20,23)
 data=(C.c_uint32*(248*248))()
 fn=lib.deck_pvc_light;fn.argtypes=[C.c_void_p]+[C.c_int]*5;fn.restype=C.c_int
 if not fn(data,248,index,*color):raise RuntimeError('Cannot prepare PVC illumination')
 return data

class Pressings:
 def __init__(self,display):
  self.display=display;lib=display.audio.lib
  self.fn=lib.deck_pressing_surface_vertices;self.fn.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4;self.fn.restype=C.c_int
  prep=lib.style_prepare;prep.argtypes=[C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
  self.buffer=C.create_string_buffer(11000*20)
  self.surface_buffers=[C.create_string_buffer(11000*20) for _ in range(2)]
  self.surface_slots=[None,None]
  boot_progress(.42,'PRESSING THE GROOVES')
  pixels=(C.c_uint32*(SIZE*SIZE))()
  # The stock metal platter is generated at its original 2048px resolution.
  # An empty mat replaces the hidden painted 12-inch disc in its base tile.
  platter=(C.c_uint32*(2048*2048*2))()
  fn=lib.deck_neutral_record_atlas if hasattr(lib,'deck_neutral_record_atlas') else lib.deck_record_atlas;fn.argtypes=[C.c_void_p,C.c_int,C.c_double];fn.restype=C.c_int
  if not fn(platter,2048,3.600001):raise RuntimeError('Cannot prepare original metal platter')
  for y in range(2048):C.memmove(C.addressof(pixels)+y*SIZE*4,C.addressof(platter)+y*4096*4,2048*4)
  del platter
  def tile(slot,data):
   x,y=CELLS[slot]
   for row in range(TILE):C.memmove(C.addressof(pixels)+((y+row)*SIZE+x)*4,C.addressof(data)+row*TILE*4,TILE*4)
  albedo=(C.c_uint32*(TILE*TILE))()
  material=getattr(display,'material_library',lib)
  fn=material.deck_pvc_albedo;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
  if not fn(albedo,TILE):raise RuntimeError('Cannot prepare circular PVC')
  for ti,theme in enumerate(THEMES):
   boot_progress(.45+.12*ti/len(THEMES),'POLISHING THE PLATTERS')
   for deck in (0,1):
    for black in (0,1):
     slot=(ti*2+deck)*2+black
     tile(slot,albedo)
     if not prep(slot,light_pixels(material,theme,deck,black),248):raise RuntimeError('Cannot prepare PVC illumination')
  if hasattr(lib,'deck_neutral_reference_platter'):
   neutral=lib.deck_neutral_reference_platter;neutral.argtypes=[C.c_void_p,C.c_int,C.c_int];neutral.restype=C.c_int
   for slot,pixel in ((72,0),(73,1)):
    data=(C.c_uint32*(TILE*TILE))()
    if not neutral(data,TILE,pixel):raise RuntimeError('Cannot prepare neutral platter')
    tile(slot,data)
   for yy in range(4092,4096):
    for xx in range(4092,4096):pixels[yy*SIZE+xx]=0xffffffff
  else:tile(72,load('print-platter',TILE));tile(73,load('pixel-platter',TILE))
  self.texture=display.texture(SIZE,SIZE,pixels,linear=True);self.pixel=False
  lib.style_cache_bytes.restype=C.c_size_t
  display.renderer_info.update(approved_pressings=False,circular_pvc=True,pressing_atlas_bytes=SIZE*SIZE*4,pressing_native_bytes=lib.style_cache_bytes(),pressing_surface_vertices=dict(PERFORMANCE=3486,FULL=9246),theme_material='circular PVC / one fixed scene emitter')
  display.renderer_info.update(pressing_geometry_cache_bytes=2*11000*20+2*5280*20,performance_surface='lit curved albedo / reduced mesh',pressing_surface_vertices=dict(PERFORMANCE=4638,FULL=10398))
  del pixels,albedo
  from lamp_light import prepare as prepare_lamps
  prepare_lamps(display)
  if hasattr(display,'assembly_lamp_ready'):display.renderer_info.update(lamp_reflection_vertices=1152)
  from curvature_review import prepare as prepare_curvature_review
  prepare_curvature_review(self,display)
  library=getattr(self,'curvature_library',lib)
  self.indexed_fn=getattr(library,'option4_surface_indexed' if hasattr(self,'curvature_library') else 'deck_pressing_surface_indexed',None)
  self.surface_indices={}
  if self.indexed_fn is not None:
   self.indexed_fn.argtypes=self.fn.argtypes;self.indexed_fn.restype=C.c_int
   indices=library.deck_pressing_surface_indices
   indices.argtypes=[C.c_void_p,C.c_int,C.c_int];indices.restype=C.c_int
   for full,corners in ((False,680),(True,1655)):
    data=(C.c_int*11000)();n=indices(data,len(data),int(full))
    if n!=(9246 if full else 3486):raise RuntimeError('Invalid pressing index stream')
    if hasattr(display,'assembly_lamp_ready'):
     for j in range(1152):data[n+j]=corners+j
     n+=1152
    self.surface_indices[full]=(data,n)
   display.renderer_info['indexed_pressings']=True
   display.renderer_info['pressing_unique_vertices']={'PERFORMANCE':1832,'FULL':2807}
   display.renderer_info['pressing_index_bytes']=2*11000*C.sizeof(C.c_int)
  if display.renderer_info.get('name')=='opengles2':
   from gpu_vinyl import prepare as prepare_gpu
   prepare_gpu(self)
 def vertices(self,cx,cy,sx,sy,radius,angle,key,black,full,*,indexed=False):
  theme,side=key.split('/');pixel=False
  if pixel!=self.pixel:
   self.display.flush()
   if self.display.s.SDL_SetTextureScaleMode(self.texture,0 if pixel else 1):raise RuntimeError('Cannot set pressing sampling')
   self.pixel=pixel
  # Exact last geometry per deck. Keep the public scratch buffer independent:
  # TECHNO writes it directly. Never quantize angles or retain unbounded meshes.
  index=int(side)-1;buffer=self.surface_buffers[index]
  fn=self.indexed_fn if indexed else self.fn
  key_bits=(fn,getattr(self.display,'append_lamp_native',None),
            struct.pack('=6d',cx,cy,sx,sy,radius,angle),key,black,full)
  slot=self.surface_slots[index]
  if slot is not None and slot[0]==key_bits:return buffer,slot[1]
  count=fn(buffer,11000,cx,cy,sx,sy,radius,angle,THEMES.index(theme),index,int(full),int(black))
  if hasattr(self.display,'assembly_lamp_ready'):
   count=self.display.append_lamp_native(buffer,11000,count,cx,cy,sx,sy,THEMES.index(theme)*2+index)
  if count<=0:raise RuntimeError('Invalid approved pressing surface')
  self.surface_slots[index]=(key_bits,count)
  return buffer,count
 def surface(self,g,key,angle,black,full,overview=True):
  project=g.overview_project if overview else g.project;cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1)
  return self.vertices(cx,cy,g.px*zoom,g.py*zoom,g.radius,float(angle),key,black,full)
 def draw(self,g,key,angle,black,full,overview=True):
  gpu=getattr(self,'gpu',None)
  if gpu is not None and gpu.enabled:
      try:return gpu.draw(g,key,angle,black,full,overview)
      except RuntimeError as error:
          # The native helper restores SDL state before reporting failure.
          # Keep the instrument usable if allocation/drawing fails later.
          gpu.enabled=False
          self.display.renderer_info['gpu_vinyl']='CPU fallback: '+str(error)
  d=self.display;started=time.perf_counter() if getattr(d,'profile',None) is not None else None
  indexed=bool(getattr(self,'indexed_fn',None) and getattr(d,'indexed_vertices',None))
  project=g.overview_project if overview else g.project;cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1)
  vertices,count=self.vertices(cx,cy,g.px*zoom,g.py*zoom,g.radius,float(angle),key,black,full,indexed=indexed)
  if d.profile is not None:d.profile['surface_prepare_ms']+=(time.perf_counter()-started)*1000
  started=time.perf_counter() if getattr(d,'profile',None) is not None else None
  if indexed:
   indices,n=self.surface_indices[bool(full)]
   drawn=d.indexed_vertices(self.texture,vertices,count,indices,n)
  else:drawn=d.textured_vertices(self.texture,vertices,count)
  if d.profile is not None:d.profile['surface_submit_ms']+=(time.perf_counter()-started)*1000
  if not drawn:raise RuntimeError('Cannot draw pressing surface')
 def preview(self,x,y,size,key,black,full):
  return self.vertices(x+size/2,y+size/2,size/360,size/360,150.8,0.,key,black,full)

def prepare(display):
 if not hasattr(display,'pressings'):display.pressings=Pressings(display)
 display.theme_materials={theme+'/'+str(side):display.pressings.texture for theme in THEMES for side in (1,2)}
