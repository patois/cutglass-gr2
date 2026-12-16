#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Second isolated study: retained source pressings under one shared scene light."""
import ctypes as C
import os
from pathlib import Path
import sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'demos/appearance-redesign'))
import render as original_viewer

class Renderer(original_viewer.Renderer):
 def __init__(self,assets,cache,library):
  base=ROOT/'build/appearance-prototype';cache=ROOT/'build/approved-theme-art'
  super().__init__(base/'assets',cache if cache.is_dir() else base/'theme-art',base/'lighting.dylib')
  self.style_assets=ROOT/'build/vinyl-lighting-v2/assets'
  self.style=C.CDLL(str(base/'style-lighting.dylib'))
  self.fn=self.style.style_surface;self.fn.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4;self.fn.restype=C.c_int
  prep=self.style.style_prepare;prep.argtypes=[C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
  for ti,theme in enumerate(original_viewer.THEMES):
   for deck in (0,1):
    for black in (0,1):
     im=Image.open(self.style_assets/f'{theme.lower()}-{deck+1}-{black}-light.png')
     pixels=original_viewer.image_array(im)
     if not prep((ti*2+deck)*2+black,pixels,248):raise RuntimeError('Invalid retained-style light field')
  self.style.style_cache_bytes.restype=C.c_size_t
  self.stats.update(native_lighting_cache_bytes=self.style.style_cache_bytes(),performance_surface_vertices=3486,full_surface_vertices=9246,material_source='actual preceding renderer; no synthetic replacement grooves')
 def load(self,theme):
  if theme==self.theme:return
  super().load(theme)
  for deck in (0,1):
   self.d.drop_texture(self.textures['material',deck])
   self.textures['material',deck]=self.upload(Image.open(self.style_assets/f'{theme.lower()}-{deck+1}-material.png'),theme in ('ARCADE','8BIT'))

class ProductionRenderer(Renderer):
 """The real startup atlas and real native production vertex path, without audio."""
 def __init__(self,assets,cache,library):
  super().__init__(assets,cache,library)
  from pressing_light import Pressings
  original=self.a.lib
  self.a.lib=self.style
  os.environ['CUTGLASS_THEME_ART_PATH']=str(ROOT/'build/approved-theme-art')
  self.pressings=Pressings(self.d);self.a.lib=original
  self.fn=self.pressings.fn
  self.stats.update(production_atlas=True,pressing_atlas_bytes=4096*4096*4)
 def load(self,theme):
  if theme==self.theme:return
  for deck in (0,1):self.textures.pop(('material',deck),None)
  super().load(theme)
  for deck in (0,1):
   self.d.drop_texture(self.textures['material',deck]);self.textures['material',deck]=self.pressings.texture
  pixel=theme in ('ARCADE','8BIT')
  self.d.s.SDL_SetTextureScaleMode(self.pressings.texture,0 if pixel else 1);self.pressings.pixel=pixel

if __name__=='__main__':
 if '--root' not in sys.argv:sys.argv.extend(('--root',str(ROOT/'build/vinyl-lighting-v2')))
 production='--production' in sys.argv
 if production:sys.argv.remove('--production')
 original_viewer.Renderer=ProductionRenderer if production else Renderer
 original_viewer.__file__=__file__
 original_viewer.main()
