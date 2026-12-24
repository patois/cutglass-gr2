# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Preloaded dedicated record sprites; illumination stays in the light frame."""
import ctypes as C
import hashlib
import json
import math
import os
from pathlib import Path
import zlib

NAMES=('Cream / vintage','Silver / minimal','Ivory / navy')
SIZE=512

def prepare(display):
    if hasattr(display,'saver_records'):return
    selected=os.environ.get('CUTGLASS_SAVER_ART_PATH')
    theme_path=os.environ.get('CUTGLASS_THEME_ART_PATH')
    root=Path(selected) if selected else Path(theme_path).parent/'saver-art' if theme_path else Path(__file__).with_name('saver-art')
    info=json.loads((root/'manifest.json').read_text())
    for name,width in (('records',SIZE*3),('reflection',SIZE),('studio',SIZE),('techno-records',SIZE*3),('shared-vinyl',SIZE*3),('shared-vinyl-color',SIZE*3)):
        size=width*SIZE*4;row=info['files'][name]
        if row['bytes']!=size:raise ValueError('Invalid screensaver dimensions')
        decoder=zlib.decompressobj();raw=decoder.decompress((root/(name+'.argb.z')).read_bytes(),size+1)
        if len(raw)!=size or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('Invalid screensaver artwork')
        pixels=(C.c_uint32*(width*SIZE)).from_buffer_copy(raw)
        setattr(display,'saver_'+name.replace('-','_'),display.texture(width,SIZE,pixels,linear=True))
    display.renderer_info['studio_light_bytes']=SIZE*SIZE*4
    display.renderer_info['techno_circular_grooves']=True
    display.renderer_info['techno_groove_texture_bytes']=SIZE*SIZE*3*4

def light_angle(elapsed):
    # A slow +/-2.6 degree drift, unrelated to 33 RPM record phase. Aesthetic
    # light response, not a measured physical lighting or wobble simulation.
    return 2.6*math.sin(elapsed*.21)

def draw(display,index,x,y,size,angle,elapsed):
    display.blit(display.saver_records,x,y,size,size,angle=angle,source=(index*SIZE,0,SIZE,SIZE))
    display.blit(display.saver_reflection,x,y,size,size,angle=light_angle(elapsed))

def draw_circular(display,index,x,y,size,angle,elapsed):
    display.blit(display.saver_techno_records,x,y,size,size,angle=angle,source=(index*SIZE,0,SIZE,SIZE))
    display.blit(display.saver_reflection,x,y,size,size,angle=light_angle(elapsed))
