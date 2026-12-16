#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Capture the retained pressing renderer, without labels or new surface synthesis."""
import argparse
import ctypes as C
import math
from pathlib import Path
import sys
import os
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
os.environ['CUTGLASS_VISUAL_REVIEW']='0'
sys.path.insert(0,str(ROOT/'demos/appearance-redesign'))
from render import Renderer,THEMES
from artwork import PhysicalArtwork
from geometry import Geometry
from labels import PRESSINGS

def main(root,out):
 out.mkdir(exist_ok=True,parents=True)
 renderer=Renderer(root/'assets',root/'theme-art',root/'lighting.dylib');d=renderer.d;a=renderer.a
 d.renderer_info['name']='retained-renderer-capture';d.record_atlas_supported=True
 a.lib.deck_artwork.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]+[C.c_double]*5
 a.lib.deck_vinyl.argtypes=[C.c_void_p,C.c_int,C.c_double]
 a.prepare_record_surface();a.prepare_scratch_markers()
 g=Geometry(width_mm=154,height_mm=154*600/1024,size=12);g.overview_zoom=1.7/g.px
 cy=g.overview_project(0,0)[1];g.pan_y+=(300-cy)/1.7
 art=PhysicalArtwork(d,g)
 # Keep the actual native surface path and its old light/texture pairing. Only
 # chrome, lettering and markers are excluded from the material capture.
 d.blit=lambda *args,**kwargs:None;d.textured_quad=lambda *args,**kwargs:True;d.colored_vertices=lambda *args,**kwargs:None
 d.palette['background']=(0,0,0)
 for theme in THEMES:
  for deck in (0,1):
   for black in (0,1):
    d.clear();art.draw(d,g,0.,0.,base=False,overview=True,label=f'{theme}/{deck+1}',record_lines=0,vinyl_color='BLACK' if black else PRESSINGS[theme][3][deck],visual_quality='PERFORMANCE')
    d.flush();raw=(C.c_uint32*(1024*600))()
    if d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,raw,4096):raise RuntimeError(d.s.SDL_GetError().decode())
    im=Image.frombytes('RGB',(1024,600),C.string_at(raw,C.sizeof(raw)),'raw','BGRX')
    im.crop((244,32,780,568)).resize((352,352),Image.Resampling.NEAREST if theme in ('ARCADE','8BIT') else Image.Resampling.LANCZOS).save(out/f'{theme.lower()}-{deck+1}-{black}.png')
  print(theme,flush=True)
 renderer.close()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'build/appearance-prototype');p.add_argument('--output',type=Path,default=ROOT/'build/vinyl-lighting-v2/originals');a=p.parse_args();main(a.root,a.output)
