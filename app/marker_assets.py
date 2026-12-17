# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Original cue-sticker atlas, uploaded at startup and drawn in one batch."""
import ctypes as C
import math
import os
from pathlib import Path
import zlib
from display import Vertex,VERTEX_BYTES

SIZE=(640,256)
TEXTURE_BYTES=SIZE[0]*SIZE[1]*4
# Original styles' world-space proportions; all placements share their angle.
PROPORTIONS={'LINE':(.014,.57),'STRIPE':(.052,.57),'ARROW':(.166,.52),
             'DOT':(.096,.096),'TAPE':(.15,.18)}


def prepare(display):
    if hasattr(display,'marker_texture') or not getattr(display,'geometry_text',None):return
    root=Path(os.environ.get('CUTGLASS_THEME_ART_PATH') or Path(__file__).with_name('theme-art'))
    decoder=zlib.decompressobj();raw=decoder.decompress((root/'scratch-markers.argb.z').read_bytes(),TEXTURE_BYTES+1)
    if len(raw)!=TEXTURE_BYTES or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError('Invalid scratch marker atlas')
    # Stored little-endian ARGB, independent of builder byte order.
    import array
    values=array.array('I',raw)
    if __import__('sys').byteorder!='little':values.byteswap()
    pixels=(C.c_uint32*len(values))(*values)
    display.marker_texture=display.texture(*SIZE,pixels,linear=True)
    display.marker_vertices=(Vertex*48)()


def corners(radius,inner,outer,style,angle):
    width,length=PROPORTIONS[style];scale=min(1,(outer-inner)/(radius*length))
    half=radius*width*scale/2;height=radius*length*scale
    center=(inner+outer)/2
    # Enclose the complete sticker, including its width, within the outer radius.
    radial_outer=math.sqrt(max(0,outer*outer-half*half))
    height=min(height,radial_outer-inner)
    center=min(max(center,inner+height/2),radial_outer-height/2)
    co,si=math.cos(angle),math.sin(angle)
    return tuple((x*co-y*si,x*si+y*co) for x,y in
                 ((-half,-center-height/2),(half,-center-height/2),
                  (half,-center+height/2),(-half,-center+height/2)))


def draw(display,project,radius,inner,outer,angle,count,style):
    if not hasattr(display,'marker_texture'):return False
    if not 0<=count<=8 or style not in PROPORTIONS:raise ValueError('Invalid scratch marker')
    index=tuple(PROPORTIONS).index(style);buffer=display.marker_vertices
    # UVs cover only the opaque-art rectangle, leaving the atlas gutters unused.
    left=(index*128+2.5)/640;right=(index*128+125.5)/640
    top=2.5/256;bottom=253.5/256;uv=((left,top),(right,top),(right,bottom),(left,bottom))
    for marker in range(count):
        points=[project(x,y) for x,y in corners(radius,inner,outer,style,angle+marker*math.tau/count)]
        for n,j in enumerate((0,1,2,0,2,3)):
            VERTEX_BYTES.pack_into(buffer,(marker*6+n)*VERTEX_BYTES.size,*points[j],255,255,255,255,*uv[j])
    if count and not display.textured_vertices(display.marker_texture,buffer,count*6):
        raise RuntimeError('Cannot draw scratch marker artwork')
    return True
