# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Photographed labels and circular grooves in the calibrated deck plane."""
import ctypes as C
import math
import time
import struct
from display import Vertex,VERTEX_BYTES
from saver_art import SIZE,light_angle

RECORDS=(0,2)

def label_radius(g):
    from labels import paper_radius
    return paper_radius(g.radius)

def quad(display,texture,project,extent,angle,source=(0.,0.,1.,1.)):
    co,si=math.cos(angle),math.sin(angle);u0,v0,u1,v1=source
    uv=((u0,v0),(u1,v0),(u1,v1),(u0,v1));buffer=(Vertex*6)()
    corners=((-extent,-extent),(extent,-extent),(extent,extent),(-extent,extent))
    for i,j in enumerate((0,1,2,0,2,3)):
        x,y=corners[j];x,y=project(x*co-y*si,x*si+y*co)
        VERTEX_BYTES.pack_into(buffer,i*VERTEX_BYTES.size,x,y,255,255,255,255,*uv[j])
    if not display.textured_vertices(texture,buffer,6):raise RuntimeError('Cannot draw complete TECHNO record')

def record(display,g,label,angle,overview=True,performance=False):
    project=g.overview_project if overview else g.project
    if getattr(display.pressings,'pixel',False):
        display.flush()
        if display.s.SDL_SetTextureScaleMode(display.pressings.texture,1):raise RuntimeError('Cannot restore photographic platter sampling')
        display.pressings.pixel=False
    # Keep the original neutral metal platter, spindle/rim and registered lamp
    # response. Only the first 30 base vertices are used, never a hidden disc.
    if not hasattr(display,'techno_bases'):
        display.techno_bases=[None,None]
        if hasattr(display,'renderer_info'):display.renderer_info['techno_base_cache_bytes']=2*1182*20
    cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1);index=int(label[-1])-1
    key=(display.audio.record_surface_vertices,getattr(display,'append_lamp_native',None),
         struct.pack('=5d',cx,cy,g.px*zoom,g.py*zoom,g.radius),label,overview)
    cached=display.techno_bases[index]
    if cached is None or cached[0]!=key:
        source,_=display.audio.record_surface_vertices(g,(255,255,255),overview)
        buffer=C.create_string_buffer(1182*20);C.memmove(buffer,source,30*20)
        vertices=C.cast(buffer,C.POINTER(Vertex))
        for i in range(30):vertices[i].v*=.5
        count=30
        if hasattr(display,'append_lamp_native'):
            from palette import THEMES
            count=display.append_lamp_native(buffer,1182,30,cx,cy,g.px*zoom,g.py*zoom,THEMES.index('TECHNO')*2+index)
            if count<30 or count>1182:raise RuntimeError('Invalid TECHNO platter')
        display.techno_bases[index]=(key,buffer,count)
    else:_,buffer,count=cached
    if not display.textured_vertices(display.pressings.texture,buffer,count):raise RuntimeError('Cannot draw TECHNO platter')
    index=RECORDS[int(label[-1])-1];extent=g.radius*SIZE/(SIZE-4)
    quad(display,display.saver_techno_records,project,extent,angle,(index/3,0.,(index+1)/3,1.))
    quad(display,display.saver_reflection,project,extent,math.radians(light_angle(time.monotonic())))

def preview(display,index,x,y,size):
    from saver_art import draw_circular as draw
    extent=150.8*SIZE/(SIZE-4);span=size*extent/180
    draw(display,RECORDS[index],x+(size-span)/2,y+(size-span)/2,span,0.,time.monotonic())
