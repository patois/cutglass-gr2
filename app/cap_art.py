# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Owner-approved complete control assemblies and their shared draw/hit bounds."""
import ctypes as C
from functools import lru_cache
import os
from pathlib import Path
import zlib
from theme_layouts import layout

@lru_cache(maxsize=36)
def bounds(theme,index=0):
 pair=[layout(theme,i) for i in (0,1)]
 ys=[sum(p['buttons'][n][1] for p in pair)/2 for n in (0,1)] if pair[0] else [-72.,-17.]
 height=38. if theme in ('SUGAR','RISOGRAPH','ORBITAL') else 36. if theme in ('ARCADE','8BIT') else 34.
 return tuple((176.,y,78.,height) for y in ys)

def _load(theme,index):
 root=Path(os.environ.get('CUTGLASS_THEME_ART_PATH') or Path(__file__).with_name('theme-art'))
 decoder=zlib.decompressobj();raw=decoder.decompress((root/f'approved-{("silver" if theme=="TECHNO" else theme.lower())}-{(1 if theme=="TECHNO" else index+1)}.argb.z').read_bytes(),224*112*4+1)
 if len(raw)!=224*112*4 or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:raise ValueError('Invalid approved control artwork')
 return (C.c_uint32*(224*112)).from_buffer_copy(raw)

def _rgb(color):return ((color>>16)&255,(color>>8)&255,color&255)
def _color(rgb):return 0xff000000|(int(rgb[0])<<16)|(int(rgb[1])<<8)|int(rgb[2])

def _clean(pixels,theme,index,box):
 record=layout(theme,index);bx,by,bw,bh=box
 if theme=='ARCADE':
  source=(C.c_uint32*len(pixels)).from_buffer_copy(pixels);old=record['buttons']
  left=min(p[0] for p in old)-9;right=max(p[0]+p[2] for p in old)+12
  top=min(p[1] for p in old)-10;bottom=max(p[1]+p[3] for p in old)+11
  l=round((left-bx)*1024/bw);r=min(1020,round((right-bx)*1024/bw));t=round((top-by)*600/bh);b=round((bottom-by)*600/bh)
  for yy in range(t,b):
   paint=_rgb(source[yy*1024+min(1023,r+2)])
   for xx in range(l,r):
    blend=min(1.,(xx-l)/5,(r-1-xx)/5,(yy-t)/5,(b-1-yy)/5);oldrgb=_rgb(source[yy*1024+xx])
    pixels[yy*1024+xx]=_color([oldrgb[c]*(1-blend)+paint[c]*blend for c in range(3)])
 elif not record or theme=='8BIT':
  for x,y,w,h in (record['buttons'] if record else ((184,-70,62,45),(184,-15,62,45))):
   l=max(0,round((x-bx-4)*1024/bw));r=min(1024,round((x+w-bx+5)*1024/bw));t=round((y-by-4)*600/bh);b=round((y+h-by+5)*600/bh)
   for yy in range(t,b):
    left=_rgb(pixels[yy*1024+l-2]);right=_rgb(pixels[yy*1024+min(1023,r+2)])
    for xx in range(l,r):
     f=(xx-l)/max(1,r-l-1);pixels[yy*1024+xx]=_color([left[c]*(1-f)+right[c]*f for c in range(3)])

def prepare(display,pixels,theme,index=0,box=(-190.,-170.,453.,360.)):
 _clean(pixels,theme,index,box);board=_load(theme,index)
 for n,rect in enumerate(bounds(theme,index)):
  for down in (0,1):
   px,py=400+down*120,220+n*64
   for row in range(56):
    start=(py+row)*1024+px;source=(n*56+row)*224+down*112
    for col in range(112):pixels[start+col]=board[source+col]
 register(display,theme,index)
 return pixels


def register(display,theme,index=0):
 """Register the unchanged cap mesh without repeating pixel composition."""
 spec=[]
 for n,rect in enumerate(bounds(theme,index)):
  spec.extend(rect)
  for down in (0,1):
   px,py=400+down*120,220+n*64
   spec.extend(((px+.5)/1024,(py+.5)/600,(px+111.5)/1024,(py+55.5)/600))
 display.audio.prepare_theme_chassis();display.audio.prepare_theme_controls(theme,index,spec)
 display.legacy_controls_ready=True
 if hasattr(display,'renderer_info'):display.renderer_info['approved_controls']=True
