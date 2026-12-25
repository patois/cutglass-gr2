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

def quad(display,texture,project,extent,angle,source=(0.,0.,1.,1.),color=(255,255,255)):
    co,si=math.cos(angle),math.sin(angle);u0,v0,u1,v1=source
    if getattr(display,'renderer_info',{}).get('name')=='software':
        # Bound triangle spans at high zoom in the fixed-point software
        # rasterizer; huge clipped quads fail deterministic pixel comparisons.
        from display import clipped_texture_polygon
        bounds=getattr(display,'clip_region',None) or (0,0,1024,600)
        vertices=[];cells=8
        for row in range(cells):
            for col in range(cells):
                left=col/cells;top=row/cells;right=(col+1)/cells;bottom=(row+1)/cells
                points=[]
                for u,v in ((left,top),(right,top),(right,bottom),(left,bottom)):
                    x,y=(u*2-1)*extent,(v*2-1)*extent
                    points.append(project(x*co-y*si,x*si+y*co))
                polygon=clipped_texture_polygon(points,bounds)
                for k in range(1,len(polygon)-1):
                    for j in (0,k,k+1):
                        x,y,u,v=polygon[j]
                        u=left+u/cells;v=top+v/cells
                        vertices.append(Vertex(x,y,*color,255,u0+u*(u1-u0),v0+v*(v1-v0)))
        if not vertices:return
        buffer=(Vertex*len(vertices))(*vertices);count=len(vertices)
    else:
        uv=((u0,v0),(u1,v0),(u1,v1),(u0,v1));buffer=(Vertex*6)()
        corners=((-extent,-extent),(extent,-extent),(extent,extent),(-extent,extent))
        for i,j in enumerate((0,1,2,0,2,3)):
            x,y=corners[j];x,y=project(x*co-y*si,x*si+y*co)
            VERTEX_BYTES.pack_into(buffer,i*VERTEX_BYTES.size,x,y,*color,255,*uv[j])
        count=6
    if not display.textured_vertices(texture,buffer,count):raise RuntimeError('Cannot draw complete TECHNO record')

def record(display,g,label,angle,overview=True,performance=False,tint=None):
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
    shared=getattr(display.pressings,'shared',False)
    native=getattr(display,'shared_support_native',None) if shared else None
    # The projector belongs to the display. Switching the focused audio
    # handle alone should leave both projected platters intact.
    backend=native if native else (display.audio.record_surface_vertices,getattr(display,'append_lamp_native',None),shared)
    key=(backend,struct.pack('=5d',cx,cy,g.px*zoom,g.py*zoom,g.radius),label,overview)
    cached=display.techno_bases[index]
    if cached is None or cached[0]!=key:
        buffer=C.create_string_buffer(1182*20)
        if native:
            from palette import THEMES
            slot=THEMES.index(label.split('/')[0])*2+index
            count=native(buffer,1182,cx,cy,g.px*zoom,g.py*zoom,g.radius,slot)
            if count!=1182:raise RuntimeError('Invalid shared platter')
        else:
            source,_=display.audio.record_surface_vertices(g,(255,255,255),overview)
            C.memmove(buffer,source,30*20)
            vertices=C.cast(buffer,C.POINTER(Vertex))
            for i in range(30):
                if shared:vertices[i].u*=2
                else:vertices[i].v*=.5
            count=30
            if hasattr(display,'append_lamp_native'):
                from palette import THEMES
                count=display.append_lamp_native(buffer,1182,30,cx,cy,g.px*zoom,g.py*zoom,THEMES.index(label.split('/')[0])*2+index)
                if count<30 or count>1182:raise RuntimeError('Invalid TECHNO platter')
                if shared:
                    for i in range(30,count):vertices[i].u=vertices[i].v=2046.5/2048
        display.techno_bases[index]=(key,buffer,count)
    else:_,buffer,count=cached
    native=getattr(display,'record_quads',None) if overview and getattr(display,'renderer_info',{}).get('name')!='software' else None
    submit=getattr(display,'record_layers',None) if native else None
    if not submit and not display.textured_vertices(display.pressings.texture,buffer,count):
        raise RuntimeError('Cannot draw TECHNO platter')
    index=RECORDS[int(label[-1])-1];extent=g.radius*SIZE/(SIZE-4)
    photographic=label.startswith('TECHNO/')
    texture=display.saver_techno_records if photographic else display.saver_shared_vinyl_color if tint is not None else display.saver_shared_vinyl
    color=tint if tint is not None and not photographic else (255,255,255)
    light=display.saver_studio
    reflection=math.radians(light_angle(time.monotonic()))
    if native:
        buf=display.record_buffer
        if native(buf,12,cx,cy,g.px*zoom,g.py*zoom,extent,angle,reflection,index,*color)!=12:
            raise RuntimeError('Invalid record geometry')
        if submit:
            display.flush()
            if not display.geometry_text or not submit(display.geometry_text,display.renderer,display.pressings.texture,
                                                       buffer,count,texture,light,buf):
                raise RuntimeError('Cannot draw record layers')
            return
        if not display.textured_vertices(texture,buf,6) or not display.textured_vertices(light,C.byref(buf,6*C.sizeof(Vertex)),6):
            raise RuntimeError('Cannot draw record layers')
        return
    quad(display,texture,project,extent,angle,(index/3,0.,(index+1)/3,1.),color=color)
    quad(display,light,project,extent,reflection)

def preview(display,index,x,y,size):
    from saver_art import draw_circular as draw
    extent=150.8*SIZE/(SIZE-4);span=size*extent/180
    draw(display,RECORDS[index],x+(size-span)/2,y+(size-span)/2,span,0.,0.)
