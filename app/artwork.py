# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Original procedural deck artwork, uploaded once and reused by SDL."""
import ctypes as C
import math
import struct
from functools import lru_cache
import time
from display import glyph_rectangles,Vertex,clipped_texture_polygon
from deck_scene import BASE
from geometry import Geometry,overview_transform
from labels import PRESSINGS,label_key,label_pixels,pressing_colors,paper_radius
from vinyl_colors import VINYL_COLORS
from scratch_markers import draw_scratch_markers
from palette import PALETTES,NOIR_CHASSIS
from theme_layouts import layout as theme_layout
from loading import report as boot_progress
from theme_art import ART_THEMES,PHOTO_THEMES,ART_STYLES,CONTROL_SIZES,load as load_art

INK=(11,15,18)

def rgba(r,g,b,a=255):return (a<<24)|(int(r)<<16)|(int(g)<<8)|int(b)

def lettering(pixels,width,height,x,y,text,color,scale=1):
    value=rgba(*color)
    for char in text:
        for gx,gy in glyph_rectangles(char,scale):
            for yy in range(scale):
                for xx in range(scale):
                    px,py=x+gx+xx,y+gy+yy
                    if 0<=px<width and 0<=py<height:pixels[py*width+px]=value
        x+=6*scale

def centered_lettering(pixels,width,height,y,text,color,scale=1):
    occupied=[i*6*scale+x for i,char in enumerate(text) for x,_ in glyph_rectangles(char,scale)]
    if occupied:
        left=round((width-1-min(occupied)-max(occupied)-(scale-1))/2)
        lettering(pixels,width,height,left,y,text,color,scale)

def silver_wordmark(pixels,size=216,color=(241,228,196),stroke=.48):
    """Original continuous lowercase strokes, baked into silver and noir sleeves."""
    def arc(x,y,rx,ry,start=0,end=math.tau):
        return [(x+rx*math.cos(start+(end-start)*i/28),y+ry*math.sin(start+(end-start)*i/28)) for i in range(29)]
    glyphs={
        'c':(8,[arc(4,6.5,3,3.5,.55,math.tau-.55)]),
        'u':(9,[[(1,3),(1,7)],arc(4,7,3,3,math.pi,0),[(7,3),(7,10),(8,10)]]),
        't':(7,[[(3,0),(3,8.5)],arc(4.5,8.5,1.5,1.5,math.pi,0),[(.5,3),(6,3)]]),
        'g':(9,[arc(4,6.5,3,3.5),[(7,3),(7,10.5)],arc(4,10.5,3,3,0,math.pi)]),
        'l':(5,[[(0,0),(2,0),(2,10)],[(0,10),(4,10)]]),
        'a':(9,[arc(4,6.5,3,3.5),[(7,3),(7,10),(8,10)]]),
        's':(8,[[ (6.4,3.7),(5.2,3.1),(3,3),(1.3,3.8),(1,4.7),(1.8,5.7),(5.5,7.2),(6.5,8.1),(6.1,9.2),(4.5,10),(2.3,9.9),(1,9.1) ]]),
    }
    scale=2.35*size/216;offset=(size-sum(glyphs[ch][0] for ch in 'cutglass')*scale)/2
    ink=color;radius=scale*stroke
    for ch in 'cutglass':
        width,paths=glyphs[ch]
        for path in paths:
            points=[(offset+x*scale,(70*size/216)+y*scale) for x,y in path]
            for (x0,y0),(x1,y1) in zip(points,points[1:]):
                dx,dy=x1-x0,y1-y0;length=max(1e-12,dx*dx+dy*dy)
                for y in range(max(0,math.floor(min(y0,y1)-radius)),min(size,math.ceil(max(y0,y1)+radius+1))):
                    for x in range(max(0,math.floor(min(x0,x1)-radius)),min(size,math.ceil(max(x0,x1)+radius+1))):
                        t=max(0,min(1,((x+.5-x0)*dx+(y+.5-y0)*dy)/length))
                        alpha=max(0,min(1,radius+.5-math.hypot(x+.5-x0-t*dx,y+.5-y0-t*dy)))
                        if alpha:
                            prior=pixels[y*size+x]
                            if not prior>>24:continue
                            rgb=((prior>>16)&255,(prior>>8)&255,prior&255)
                            pixels[y*size+x]=rgba(*(round(a*(1-alpha)+b*alpha) for a,b in zip(rgb,ink)))
        offset+=width*scale

def record_quad(project,extent,angle=0):
    co,si=math.cos(angle),math.sin(angle)
    return [project(x*co-y*si,x*si+y*co) for x,y in ((-extent,-extent),(extent,-extent),(extent,extent),(-extent,extent))]

def overview_paper(transform,extent,angle):
    # Rotate the two half-axes once. Opposite corners share the same
    # distances about the spindle, even with separate calibrated X/Y scales.
    cx,cy,sx,sy=transform
    co,si=extent*math.cos(angle),extent*math.sin(angle)
    a=co-si;b=co+si
    return ((cx-a*sx,cy-b*sy),(cx+b*sx,cy-a*sy),
            (cx+a*sx,cy+b*sy),(cx-b*sx,cy+a*sy))


# Every paper vertex is opaque white. Pack a whole triangle or quad using
# the same 20-byte SDL layout as Vertex, including all four color bytes.
_PAPER_QUAD=struct.Struct('='+'ffIff'*6)
_PAPER_TRIANGLE=struct.Struct('='+'ffIff'*3)
_WHITE=0xffffffff

def draw_paper(display,texture,points):
    buffer=getattr(display,'paper_vertices',None)
    if buffer is None or points[0][1]==points[1][1]:
        return display.textured_quad(texture,points)
    bounds=getattr(display,'clip_region',None) or (0,0,1024,600)
    x,y,w,h=bounds;right=x+w;bottom=y+h
    (ax,ay),(bx,by),(cx,cy),(dx,dy)=points
    if (x<=ax<=right and y<=ay<=bottom and x<=bx<=right and y<=by<=bottom and
        x<=cx<=right and y<=cy<=bottom and x<=dx<=right and y<=dy<=bottom):
        _PAPER_QUAD.pack_into(buffer,0,ax,ay,_WHITE,0,0,bx,by,_WHITE,1,0,cx,cy,_WHITE,1,1,
                                     ax,ay,_WHITE,0,0,cx,cy,_WHITE,1,1,dx,dy,_WHITE,0,1)
        return display.textured_vertices(texture,buffer,6)
    # A clipped convex quad has at most eight corners. Keep the adapter's
    # clipping and triangle order without allocating a new SDL array.
    polygon=clipped_texture_polygon(points,bounds)
    if len(polygon)<3:return True
    count=(len(polygon)-2)*3
    if count>len(buffer):return display.textured_quad(texture,points)
    ax,ay,au,av=polygon[0];bx,by,bu,bv=polygon[1]
    for i in range(2,len(polygon)):
        cx,cy,cu,cv=polygon[i]
        _PAPER_TRIANGLE.pack_into(buffer,(i-2)*_PAPER_TRIANGLE.size,
            ax,ay,_WHITE,au,av,bx,by,_WHITE,bu,bv,cx,cy,_WHITE,cu,cv)
        bx,by,bu,bv=cx,cy,cu,cv
    return display.textured_vertices(texture,buffer,count)


def chassis_letters(pixels,theme):
    """Stamp fixed lettering once, using readable ink for each chassis."""
    ink=(40,48,47) if theme=='SILVER' else PALETTES[theme]['text']
    def word(x,y,text,scale=1,center=False,color=None):
        left=round(x*1024/453)-(len(text)*6*scale//2 if center else 0)
        lettering(pixels,1024,600,left,round(y*600/360),text,color or ink,scale)
    word(405,22,'CUTGLASS',3,True)
    word(405,45,'DIRECT DRIVE',1,True)
    word(405,54,'TURNTABLE SYSTEM',1,True)
    for y,name in ((117,'FWD'),(172,'REV')):
        word(405,y,name,2,True,NOIR_CHASSIS['cap_ink'] if theme=='NOIR' else (40,48,47));word(405,y+16,'HOLD',1,True,NOIR_CHASSIS['cap_ink'] if theme=='NOIR' else (40,48,47))
    word(405,215,'PITCH',1,True)
    word(14,294,'STROBE')
    word(405,327,'QUARTZ',1,True)
    word(405,339,'DIRECT DRIVE',1,True)
    return pixels

def chassis_pixels(display,theme,index,master=None):
    """Original assembly path, also used to generate exact build-time caches."""
    from cap_art import prepare
    if theme in ART_THEMES+PHOTO_THEMES:
        pixels=load_art(theme,'skin' if index==0 else 'skin-b')
        return prepare(display,pixels,theme,index,theme_layout(theme,index)['box'])
    palette=PALETTES[theme]
    pixels=(C.c_uint32*(1024*600)).from_buffer_copy(master) if theme=='SILVER' else display.audio.chassis_palette(master,palette['panel'])
    if theme=='NOIR':pixels=display.audio.chassis_finish(master,NOIR_CHASSIS['color'],NOIR_CHASSIS['finish'])
    display.audio.pitch_track(pixels,theme=='SILVER' or sum(palette['panel'])>384)
    return prepare(display,chassis_letters(pixels,theme),theme)


def finished_label(theme,index,size=216):
    pixels=label_pixels(theme,index,size)
    if theme in ART_THEMES+PHOTO_THEMES:return pixels
    _,ink,_,_,titles=PRESSINGS[theme]
    if theme=='NOIR':_,ink,_=pressing_colors(theme,index)
    centered_lettering(pixels,size,size,43,titles[index],ink)
    if theme=='SILVER':silver_wordmark(pixels,size)
    elif theme=='NOIR':silver_wordmark(pixels,size,ink,.38)
    else:centered_lettering(pixels,size,size,65,'CUTGLASS',ink,2)
    centered_lettering(pixels,size,size,142,theme+' / '+('A' if index==0 else 'B'),ink)
    centered_lettering(pixels,size,size,159,'DECK '+str(index+1),ink)
    return pixels


def _finish_part(profile,key,start):
    # Total wall time across visible decks. Pressing includes surface
    # preparation and submission. SDL may defer work to a later call.
    now=time.perf_counter()
    profile[key]=profile.get(key,0)+(now-start)*1000
    return now


class PhysicalArtwork:
    def __init__(self,display,geometry):
        from marker_assets import prepare as prepare_markers
        prepare_markers(display)
        if getattr(display,'geometry_text',None) and not hasattr(display,'paper_vertices'):
            display.paper_vertices=(Vertex*18)()
        self.key=geometry.size
        if not hasattr(display,'chassis_textures'):
            from startup_cache import pixels as cached_pixels
            from cap_art import register as register_caps
            master=None;display.chassis_textures={}
            display.fader_thumbs={};display.theme_controls_ready=True
            for theme_number,theme in enumerate(PALETTES):
                boot_progress(.20+.20*theme_number/len(PALETTES),'LOADING CONTROL PANELS')
                if theme=='TECHNO':
                    pixels=cached_pixels('chassis-techno-1',1024,600,lambda:chassis_pixels(display,theme,0))
                    register_caps(display,theme,0);register_caps(display,theme,1)
                    texture=display.texture(1024,600,pixels,linear=True)
                    thumb=display.texture(128,64,load_art(theme,'thumb'),linear=True)
                    display.renderer_info['techno_texture_bytes']=1024*600*4+128*64*4+2*216*216*4
                    for key in ('TECHNO','TECHNO/1','TECHNO/2'):
                        display.chassis_textures[key]=texture;display.fader_thumbs[key]=thumb
                    continue
                for side in ((1,2) if theme in ART_THEMES else (1,)):
                    def generate(theme=theme,side=side):
                        nonlocal master
                        if theme not in ART_THEMES and master is None:master=display.audio.metal_artwork()
                        return chassis_pixels(display,theme,side-1,master)
                    pixels=cached_pixels(f'chassis-{theme.lower()}-{side}',1024,600,generate)
                    register_caps(display,theme,side-1)
                    key=theme+'/'+str(side) if theme in ART_THEMES else theme
                    display.chassis_textures[key]=display.texture(1024,600,pixels,linear=theme not in ('ARCADE','8BIT'))
                    if theme in ART_THEMES:
                        if side==1:display.chassis_textures[theme]=display.chassis_textures[key]
                        display.fader_thumbs[key]=display.texture(128,64,load_art(theme,'thumb'+('-b' if side==2 else '')),linear=theme not in ('ARCADE','8BIT'))
                        if side==1:display.fader_thumbs[theme]=display.fader_thumbs[key]
            display.metal_texture=display.chassis_textures['SILVER']
        if hasattr(display.audio,'pixel_material'):
            from pixel_material import prepare
            prepare(display)
        self.atlas=display.pressings.texture if hasattr(display,'pressings') else None
        if self.atlas is None and getattr(display,'record_atlas_supported',False) and not hasattr(display,'visual_review'):
            pixels=display.audio.record_atlas(geometry.radius)
            try:self.atlas=display.texture(4096,2048,pixels,linear=True)
            except RuntimeError:display.record_atlas_supported=False
            del pixels
        if self.atlas is None:
            self.texture=display.texture(2048,2048,display.audio.world_artwork(geometry.radius),linear=True)
            self.vinyl_texture=display.texture(2048,2048,display.audio.vinyl_artwork(geometry.radius),linear=True)
        if not hasattr(display,'vinyl_preview_base') and not getattr(getattr(display,'pressings',None),'shared',False):
            display.vinyl_preview_base=display.texture(128,128,display.audio.world_artwork(150.8,128),linear=True)
            display.vinyl_preview_tint=display.texture(128,128,display.audio.vinyl_artwork(150.8,128),linear=True)
        if not hasattr(display,'record_labels'):
            display.record_labels={};size=216
            for theme_number,(theme,(paper,ink,ornament,materials,titles)) in enumerate(PRESSINGS.items()):
                boot_progress(.77+.12*theme_number/len(PRESSINGS),'PRINTING THE LABELS')
                for index,title in enumerate(titles):
                    from startup_cache import pixels as cached_pixels
                    pixels=cached_pixels(f'label-{theme.lower()}-{index+1}',size,size,lambda:finished_label(theme,index,size))
                    display.record_labels[label_key(theme,index)]=display.texture(size,size,pixels,linear=theme not in ('ARCADE','8BIT'))
        from visual_review import REQUESTED,prepare as prepare_review
        if REQUESTED:
            if self.atlas is not None:display.drop_texture(self.atlas);self.atlas=None
            else:
                display.drop_texture(self.texture);display.drop_texture(self.vinyl_texture)
            prepare_review(display)
    def draw(self,display,g,angle,platter_angle,bottom=600,overview=False,base=False,label='SILVER/1',record_lines=1,vinyl_color='BLACK',deck_color=None,pitch=0,marker_style='LINE',pitch_range=8,held_controls=0,marker_angle=None,visual_quality='PERFORMANCE',marker_position='OUTER'):
        profile=getattr(display,'profile',None)
        if profile is not None:part_start=time.perf_counter()
        project=g.overview_project if overview else g.project
        theme=label.split('/')[0];textures=getattr(display,'chassis_textures',{});chassis=textures.get(label,textures.get(theme,display.metal_texture)) if theme in ART_THEMES else textures.get(theme,display.metal_texture)
        review=None if theme in PHOTO_THEMES else getattr(display,'visual_review',None)
        if review:chassis=textures[label]
        record=theme_layout(theme,0 if label.endswith('/1') else 1);box=record['box'] if record else BASE
        if base:
            x,y=project(box[0],box[1]);right,lower=project(box[0]+box[2],box[1]+box[3])
            display.rect(x+3,y+4,right-x,lower-y,(3,6,8))
            vertices,count=display.audio.custom_chassis_vertices(g,theme,0 if label.endswith('/1') else 1,overview,held_controls) if (record or getattr(display,'legacy_controls_ready',False)) and hasattr(display.audio,'custom_chassis_vertices') else display.audio.chassis_vertices(g,overview)
            if review:vertices,count=review.graphics.custom_chassis_vertices(g,theme,0 if label.endswith('/1') else 1,overview,held_controls)
            if not display.textured_chassis(chassis,vertices,count):display.blit(chassis,x,y,right-x,lower-y)
            if theme not in ART_THEMES+PHOTO_THEMES:display.line([(x,y),(right,y),(right,lower),(x,lower),(x,y)],(70,78,80))
        else:display.blit(chassis,0,0,1024,600)
        if profile is not None:part_start=_finish_part(profile,'chassis_ms',part_start)
        tint=VINYL_COLORS.get(vinyl_color)
        reference=record and hasattr(display,'theme_materials')
        pixel=theme in ('ARCADE','8BIT') and (hasattr(display,'pixel_material') or reference)
        printed=theme in ART_THEMES and theme not in ('ARCADE','8BIT') and hasattr(display,'print_material')
        if theme=='TECHNO':
            from techno_art import record as draw_techno_record
            draw_techno_record(display,g,label,angle,overview,performance=visual_quality=='PERFORMANCE')
        elif review:
            vertices,count=review.surface(g,label,angle,vinyl_color=='BLACK',visual_quality=='FULL',overview)
            if not display.textured_vertices(display.theme_materials[label],vertices,count):raise RuntimeError('Cannot draw visual review surface')
        elif hasattr(display,'pressings'):
            display.pressings.draw(g,label,angle,vinyl_color=='BLACK',visual_quality=='FULL',overview)
        elif reference:
            from theme_art import REFERENCE_MATERIAL_SIZE as tile
            black=vinyl_color=='BLACK' and PRESSINGS[theme][3][0 if label.endswith('/1') else 1]!='BLACK'
            material=display.theme_materials[label]
            from theme_art import LIGHTING_SLOTS
            moving=label in LIGHTING_SLOTS and hasattr(display,'reference_lighting') and not black
            started=time.perf_counter() if getattr(display,'profile',None) is not None else None
            if moving and visual_quality=='PERFORMANCE' and hasattr(display.audio,'reference_fast_native'):
                vertices,count=display.audio.reference_surface_vertices(g,black,overview,angle,LIGHTING_SLOTS[label],performance=True)
            elif moving and visual_quality=='FULL' and theme in ('RISOGRAPH','ORBITAL','SUGAR','8BIT'):
                vertices,count=display.audio.reference_surface_vertices(g,black,overview,angle,LIGHTING_SLOTS[label],relief=True)
            else:vertices,count=display.audio.reference_surface_vertices(g,black,overview,angle,LIGHTING_SLOTS[label]) if moving else display.audio.reference_surface_vertices(g,black,overview)
            profile=getattr(display,'profile',None)
            if profile is not None:profile['surface_prepare_ms']=profile.get('surface_prepare_ms',0)+(time.perf_counter()-started)*1000
            started=time.perf_counter() if getattr(display,'profile',None) is not None else None
            drawn=display.textured_vertices(material,vertices,count)
            if profile is not None:profile['surface_submit_ms']=profile.get('surface_submit_ms',0)+(time.perf_counter()-started)*1000
            if not drawn:
                if moving:raise RuntimeError('Cannot draw reference surface')
                x,y=project(-180,-180);right,lower=project(180,180)
                display.blit(material,x,y,right-x,lower-y,source=(0,0,tile,tile))
                extent=g.radius*1.04;x,y=project(-extent,-extent);right,lower=project(extent,extent)
                display.blit(material,x,y,right-x,lower-y,math.degrees(angle) if moving else 0,source=((2 if black else 1)*tile,0,tile,tile))
        elif pixel or printed:
            orbital=theme=='ORBITAL' and vinyl_color!='BLACK' and hasattr(display,'orbital_material')
            material=display.orbital_material if orbital else display.print_material if printed else display.pixel_material
            tint=(255,255,255) if orbital else (VINYL_COLORS.get(vinyl_color) or (30,32,34)) if printed else (255,255,255)
            tile=1024 if printed else 512
            vertices,count=display.audio.print_surface_vertices(g,tint,overview) if printed else display.audio.pixel_surface_vertices(g,overview)
            if not display.textured_vertices(material,vertices,count):
                x,y=project(-180,-180);right,lower=project(180,180)
                display.blit(material,x,y,right-x,lower-y,source=(0,0,tile,tile))
                extent=g.radius*1.04;x,y=project(-extent,-extent);right,lower=project(extent,extent)
                display.blit(material,x,y,right-x,lower-y,color=tint,source=(tile,0,tile,tile))
                x,y=project(-3.6,-3.6);right,lower=project(3.6,3.6);display.rect(x,y,right-x,lower-y,(187,203,208))
        elif getattr(self,'atlas',None) is not None:
            if hasattr(display.audio,'heritage_surface_vertices') and hasattr(display,'reference_lighting'):
                vertices,count=display.audio.heritage_surface_vertices(g,tint,angle,0 if label.endswith('/1') else 1,overview,full=visual_quality=='FULL')
            else:vertices,count=display.audio.record_surface_vertices(g,tint,overview)
            if not display.textured_vertices(self.atlas,vertices,count):raise RuntimeError('Cannot draw record surface')
        else:
            x,y=project(-180,-180);right,lower=project(180,180)
            if not display.textured_quad(self.texture,record_quad(project,180)):
                display.blit(self.texture,x,y,right-x,lower-y)
            if tint is not None:
                if not display.textured_quad(self.vinyl_texture,record_quad(project,180),tint):
                    display.blit(self.vinyl_texture,x,y,right-x,lower-y,color=tint)
        native_relief=bool(review) or hasattr(display,'pressings') or reference and moving and visual_quality=='FULL'
        if visual_quality=='FULL' and not native_relief and hasattr(display.audio,'vinyl_sheen_native') and hasattr(display,'additive_vertices'):
            vertices,count=display.audio.vinyl_sheen_vertices(g,angle,overview)
            display.additive_vertices(vertices,count)
        if profile is not None:part_start=_finish_part(profile,'pressing_ms',part_start)
        # Rotate all world-sized platter markers in one native/GPU batch.
        if hasattr(display,'assembly_lamp_ready'):
            from lamp_light import strobes
            vertices,count=strobes(display,g,platter_angle,bottom,label,pixel,overview)
        else:vertices,count=(display.audio.pixel_strobe_vertices if pixel else display.audio.strobe_vertices)(g,platter_angle,bottom,overview)
        if profile is not None:part_start=_finish_part(profile,'strobe_prepare_ms',part_start)
        display.colored_vertices(vertices,count)
        if profile is not None:part_start=_finish_part(profile,'strobe_submit_ms',part_start)
        transform=None
        if overview and type(g) is Geometry:
            transform=overview_transform(g.width_mm,g.height_mm,g.size,g.overview_zoom,g.pan_x,g.pan_y)
        r=paper_radius(g.radius)*108/104
        # TECHNO's full-record photograph already has a 50 mm label at 12in.
        # On smaller discs, overlay its existing cached paper artwork to retain
        # the same NOIR sizing rule without stretching the surrounding vinyl.
        if theme!='TECHNO' or paper_radius(g.radius)>50*g.radius/150.8+1e-6:
            texture=display.record_labels.get(label,display.record_labels['CLUB/1'])
            corners=overview_paper(transform,r,angle) if transform else record_quad(project,r,angle)
            if not draw_paper(display,texture,corners):
                x,y=project(-r,-r);right,lower=project(r,r)
                display.blit(texture,x,y,right-x,lower-y,math.degrees(angle))
        draw_scratch_markers(display,g,angle if marker_angle is None else marker_angle,record_lines,marker_style,overview,pixel=pixel,position=marker_position,label_radius=r*104/108)
        thumbs=getattr(display,'fader_thumbs',{});thumb=thumbs.get(label,thumbs.get(theme))
        if transform:
            # Preserve signed zero in the percentage. Never cache textures.
            commands=overview_pitch(transform,label,struct.pack('=d',pitch),pitch_range,pixel,thumb is not None)
        else:
            commands=pitch_commands(project,theme,record,pitch,pitch_range,pixel,thumb is not None)
        draw_pitch(display,thumb,commands)
        if profile is not None:_finish_part(profile,'deck_detail_ms',part_start)


@lru_cache(maxsize=4)
def pitch_panel(commands):
    # A textured thumb or a stack of rectangles precedes the scale labels.
    # Preserve Display's integer origins, fractional spacing and SDL handling
    # of thin marks that collapse to zero height at small zooms.
    rects=[];labels=[]
    for kind,args in commands:
        if kind=='rect':
            x,y,w,h,color=args
            rects.append((int(x),int(y),int(w),int(h),color))
        elif kind=='text':
            x,y,text,color,scale=args
            labels.append((int(x),int(y),text,color,scale))
    complete=all(w>0 and h>0 for _,_,w,h,_ in rects)
    return (tuple(rects) if complete else None),tuple(labels)


def draw_pitch(display,thumb,commands):
    if isinstance(commands,tuple):
        if commands[0][0]=='thumb':
            display.blit(thumb,*commands[0][1])
            if len(commands)==1:return
            commands=commands[1:]
        add=getattr(getattr(display,'ui_batch',None),'add_panel',None)
        if add:
            rects,labels=pitch_panel(commands)
            if rects is None:
                # Keep the original rectangle flushes at tiny zooms.
                first=len(commands)-len(labels)
                for _,args in commands[:first]:display.rect(*args)
                commands=commands[first:]
                rects=()
            if labels and add(rects,labels,single_ink=True):return
    for kind,args in commands:
        if kind=='text':display.text(*args)
        elif kind=='thumb':display.blit(thumb,*args)
        else:display.rect(*args)


@lru_cache(maxsize=4)
def overview_pitch(transform,label,packed_pitch,pitch_range,pixel,has_thumb):
    cx,cy,sx,sy=transform
    def project(x,y):return cx+x*sx,cy+y*sy
    theme=label.split('/')[0]
    record=theme_layout(theme,0 if label.endswith('/1') else 1)
    pitch,=struct.unpack('=d',packed_pitch)
    return tuple(pitch_commands(project,theme,record,pitch,pitch_range,pixel,has_thumb))


def pitch_commands(project,theme,record,pitch,pitch_range,pixel,has_thumb):
    limit=pitch_range/100;y=278-max(-limit,min(limit,pitch))/limit*26
    if has_thumb and record:
        tx,ty,tw,th=record['thumb'];sx,sy,sw,sh=record['slot']
        target=sy+th/2+(1-max(-limit,min(limit,pitch))/limit)/2*(sh-th)
        scale=max(tw/128,th/64);w,h=128*scale,64*scale
        x0,y0=project(tx+tw/2-w/2,target-h/2);x1,y1=project(tx+tw/2+w/2,target+h/2)
        yield 'thumb',(x0,y0,x1-x0,y1-y0)
    else:
        for dx,dy,w,h,color in ((212,y-175,18,11,(57,65,65)),(213,y-174,16,9,(202,207,203)),(213,y-167,16,2,(139,149,146)),(213,y-174,16,1,(241,244,237)),(220,y-173,2,6,(105,117,112))):
            x0,y0=project(dx,dy);x1,y1=project(dx+w,dy+h)
            yield 'rect',(x0,y0,x1-x0,y1-y0,color)
    ink=ART_STYLES[theme][0] if theme in ART_THEMES else (40,48,47) if theme=='SILVER' else PALETTES.get(theme,PALETTES['SILVER'])['text']
    if theme in ART_THEMES+PHOTO_THEMES and abs(project(60,0)[0]-project(0,0)[0])<36:return
    scale=max(1,round(abs(project(0,4.2)[1]-project(0,0)[1])/7))
    if theme in ART_THEMES+PHOTO_THEMES:scale=max(1.25,min(1.6,abs(project(60,0)[0]-project(0,0)[0])/42))
    if theme=='8BIT':scale=max(1,round(scale))
    if record:
        sx,sy,sw,sh=record['slot'];th=record['thumb'][3];xw=sx-10
        for text,wy in (('+'+str(pitch_range),sy+th/2),('0',sy+sh/2),('-'+str(pitch_range),sy+sh-th/2)):
            x,y=project(xw,wy);yield 'text',(x-len(text)*3*scale,y-3.5*scale,text,ink,scale)
        if theme not in ('SUGAR','8BIT'):
            x,y=project(sx-26,sy-(12 if theme=='TECHNO' else 19));yield 'text',(x,y,f'{pitch*100:+.2f}%',ink,scale)
        if pixel and theme!='8BIT':
            small=max(1,min(1.25,scale*.8))
            for text,wy in ((f'RANGE {pitch_range}%',sy+sh+7),(f'TARGET {pitch*100:+.2f}%',sy+sh+18)):
                x,y=project(sx+sw/2,wy);yield 'text',(x-len(text)*3*small,y,text,ink,small)
        return
    for text,wy in (('+'+str(pitch_range),82),('0',108),('-'+str(pitch_range),134)):
        x,y=project(201,wy);yield 'text',(x-len(text)*3*scale,y-3.5*scale,text,ink,scale)
    x,y=project(221 if pixel else 193,56 if pixel else 62);yield 'text',(x-(len(f'{pitch*100:+.2f}%')*3*scale if pixel else 0),y,f'{pitch*100:+.2f}%',ink,scale)
