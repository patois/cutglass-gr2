# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Optional owner-requested physical visual review, never design acceptance.

Only explicitly prepared review packages enable this path. Audio, preferences,
transport and contact ownership retain the application's normal implementation.
"""
import ctypes as C
import json
import os
from pathlib import Path
import zlib
from palette import RETAINED_THEMES as THEMES

ROOT=Path(__file__).resolve().parent
choice=os.environ.get('CUTGLASS_VISUAL_REVIEW')
REQUESTED=choice=='1' if choice is not None else (ROOT/'review-art/ENABLED').is_file()
_config=None


def button_bounds(theme,index):
    if not REQUESTED:return None
    if _config is None:raise RuntimeError('Visual review assets must be prepared before input')
    return _config[theme+'/'+str(index+1)]['buttons']


def load(name,size):
    decoder=zlib.decompressobj();raw=decoder.decompress((ROOT/'review-art'/name).read_bytes(),size[0]*size[1]*4+1)
    if len(raw)!=size[0]*size[1]*4 or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:raise ValueError('Invalid review pixel cache')
    return (C.c_uint32*(size[0]*size[1])).from_buffer_copy(raw)


class Review:
    def __init__(self,display):
        from audio import Audio
        self.graphics=Audio.__new__(Audio);self.graphics.lib=C.CDLL(str(ROOT/'libcutglass-review.so'))
        self.graphics.prepare_theme_chassis()
        self.fn=self.graphics.lib.design_surface;self.fn.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4;self.fn.restype=C.c_int
        self.graphics.lib.design_prepare.restype=C.c_int
        if not self.graphics.lib.design_prepare():raise RuntimeError('Cannot prepare visual review lighting')
        self.buffer=C.create_string_buffer(13854*20)
        global _config
        _config=json.loads((ROOT/'review-art/controls.json').read_text())
        for theme in THEMES:
            for index in (0,1):self.graphics.prepare_theme_controls(theme,index,_config[theme+'/'+str(index+1)]['spec'])
        display.renderer_info.update(visual_review=True,visual_review_accepted=False,visual_review_native_bytes=11523600,visual_review_surface_vertices=dict(PERFORMANCE=5214,FULL=13854))

    def surface(self,g,label,angle,black,full,overview=True):
        project=g.overview_project if overview else g.project;cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1)
        theme,side=label.split('/')
        count=self.fn(self.buffer,13854,cx,cy,g.px*zoom,g.py*zoom,g.radius,float(angle),THEMES.index(theme),int(side)-1,int(full),int(black))
        if count<=0:raise RuntimeError('Invalid visual review surface')
        return self.buffer,count

    def preview(self,x,y,size,label,black,full):
        theme,side=label.split('/')
        count=self.fn(self.buffer,13854,x+size/2,y+size/2,size/360,size/360,150.8,0.,THEMES.index(theme),int(side)-1,int(full),int(black))
        return self.buffer,count


def prepare(display):
    if not hasattr(display,'visual_review'):
        review=Review(display)
        # Drop replaced textures rather than retain both complete visual sets.
        for field in ('chassis_textures','theme_materials'):
            for texture in set(getattr(display,field,{}).values()):display.drop_texture(texture)
        display.chassis_textures={};display.theme_materials={}
        for theme in THEMES:
            for index in (0,1):
                key=theme+'/'+str(index+1);pixel=theme in ('ARCADE','8BIT')
                for part,field,size in (('skin',display.chassis_textures,(1024,600)),('material',display.theme_materials,(1056,352))):
                    field[key]=display.texture(*size,load(f'{theme.lower()}-{index+1}-{part}.argb.z',size),linear=not pixel)
                display.chassis_textures[theme]=display.chassis_textures[theme+'/1']
        display.metal_texture=display.chassis_textures['SILVER/1'];display.visual_review=review
    display.renderer_info['visual_review_total_texture_bytes']=sum(w*h*4 for w,h in display.texture_sizes.values())
