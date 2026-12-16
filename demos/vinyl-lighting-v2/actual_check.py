#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the actual application artwork path without opening audio."""
import sys,ctypes as C,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'demos/appearance-redesign'));sys.path.insert(0,str(ROOT/'app'))
import render
from artwork import PhysicalArtwork
from geometry import Geometry
from theme_layouts import layout
from palette import THEMES
from PIL import Image
r=render.Renderer(ROOT/'build/appearance-prototype/assets',ROOT/'build/approved-theme-art',ROOT/'build/appearance-prototype/lighting.dylib')
from audio import Audio
r.a=Audio.__new__(Audio);r.d.audio=r.a
r.a.lib=C.CDLL(str(ROOT/'build/appearance-prototype/style-lighting.dylib'));r.a.prepare_scratch_markers();r.a.prepare_pixel_surface();r.a.prepare_print_surface();r.a.prepare_pixel_strobes()
r.a.lib.deck_artwork.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]+[C.c_double]*5
r.a.lib.deck_vinyl.argtypes=[C.c_void_p,C.c_int,C.c_double]
os.environ['CUTGLASS_THEME_ART_PATH']=str(ROOT/'build/approved-theme-art')
art=PhysicalArtwork(r.d,Geometry());out=ROOT/'build/vinyl-lighting-v2/actual';out.mkdir(exist_ok=True)
cases=0
def reject_extra_sheen(*args):raise AssertionError('Approved pressing received an unrelated additive sheen')
r.d.additive_vertices=reject_extra_sheen
for theme in THEMES:
 for size in ((7,10,12) if '--matrix' in sys.argv else (12,)):
  for black in ((0,1) if '--matrix' in sys.argv else (0,)):
   for quality in ('PERFORMANCE','FULL'):
    for held in (0,3):
     r.d.clear()
     for deck in (0,1):
      g=r.geometry(theme,deck,size,'combined',1.,'OFF')
      with r.d.clip((deck*512,34,512,566)):
       art.draw(r.d,g,.713,.713,overview=True,base=True,label=theme+'/'+str(deck+1),vinyl_color='BLACK' if black else 'THEMED',record_lines=0,held_controls=held,visual_quality=quality)
      cases+=1
     r.d.present()
     pixels=(C.c_uint32*(1024*600))();r.d.s.SDL_RenderReadPixels.argtypes=[C.c_void_p,C.c_void_p,C.c_uint32,C.c_void_p,C.c_int]
     assert not r.d.s.SDL_RenderReadPixels(r.d.renderer,None,0x16362004,pixels,1024*4)
     render.array_image(pixels,(1024,600)).save(out/(theme.lower()+'-'+quality.lower()+'-'+str(held)+'-'+str(size)+'-'+str(black)+'.png'))
print(json.dumps(dict(actual_artwork_cases=cases,renderer=r.d.renderer_info,texture_bytes=sum(w*h*4 for w,h in r.d.texture_sizes.values()))))
