# SPDX-License-Identifier: MIT
"""Original procedural deck artwork, uploaded once and reused by SDL."""
import ctypes as C
import math
from display import glyph_rectangles
from deck_scene import BASE
from labels import PRESSINGS,label_key,label_pixels
from vinyl_colors import VINYL_COLORS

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

def silver_wordmark(pixels,size=216):
    """Original continuous lowercase strokes, baked only into silver sleeves."""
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
    ink=(241,228,196);radius=scale*.48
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

def silver_chassis(pixels):
    """Stamp fixed lettering into the existing, shared 1024x600 metal asset."""
    def word(x,y,text,scale=1,center=False):
        left=round(x*1024/453)-(len(text)*6*scale//2 if center else 0)
        lettering(pixels,1024,600,left,round(y*600/360),text,(40,48,47),scale)
    word(405,22,'CUTGLASS',3,True)
    word(405,45,'DIRECT DRIVE',1,True)
    word(405,54,'TURNTABLE SYSTEM',1,True)
    for y,name in ((117,'FWD'),(172,'REV')):
        word(405,y,name,2,True);word(405,y+16,'HOLD',1,True)
    word(405,215,'PITCH',1,True)
    for y,name in ((249,'+8'),(262,'+4'),(275,'0'),(288,'-4'),(301,'-8')):word(391,y,name,1,True)
    word(14,294,'STROBE')
    word(405,327,'QUARTZ',1,True)
    word(405,339,'DIRECT DRIVE',1,True)
    return pixels

class PhysicalArtwork:
    def __init__(self,display,geometry):
        self.key=geometry.size
        if not hasattr(display,'metal_texture'):
            display.metal_texture=display.texture(1024,600,silver_chassis(display.audio.metal_artwork()),linear=True)
        self.texture=display.texture(2048,2048,display.audio.world_artwork(geometry.radius),linear=True)
        self.vinyl_texture=display.texture(2048,2048,display.audio.vinyl_artwork(geometry.radius),linear=True)
        if not hasattr(display,'vinyl_preview_base'):
            display.vinyl_preview_base=display.texture(128,128,display.audio.world_artwork(150.8,128),linear=True)
            display.vinyl_preview_tint=display.texture(128,128,display.audio.vinyl_artwork(150.8,128),linear=True)
        if not hasattr(display,'record_labels'):
            display.record_labels={};size=216
            for theme,(paper,ink,ornament,materials,titles) in PRESSINGS.items():
                for index,title in enumerate(titles):
                    pixels=label_pixels(theme,index,size)
                    centered_lettering(pixels,size,size,43,title,ink)
                    if theme=='SILVER':silver_wordmark(pixels,size)
                    else:centered_lettering(pixels,size,size,65,'CUTGLASS',ink,2)
                    centered_lettering(pixels,size,size,142,theme+' / '+('A' if index==0 else 'B'),ink)
                    centered_lettering(pixels,size,size,159,'DECK '+str(index+1),ink)
                    display.record_labels[label_key(theme,index)]=display.texture(size,size,pixels,linear=True)
    def draw(self,display,g,angle,platter_angle,bottom=600,overview=False,base=False,label='SILVER/1',record_lines=1,vinyl_color='BLACK',deck_color=None,pitch=0):
        project=g.overview_project if overview else g.project
        silver=label.startswith('SILVER/')
        if base:
            x,y=project(BASE[0],BASE[1]);right,lower=project(BASE[0]+BASE[2],BASE[1]+BASE[3])
            display.rect(x+3,y+4,right-x,lower-y,(3,6,8))
            if silver:
                vertices,count=display.audio.chassis_vertices(g,overview)
                if not display.textured_chassis(display.metal_texture,vertices,count):display.blit(display.metal_texture,x,y,right-x,lower-y)
            elif deck_color is None:display.blit(display.metal_texture,x,y,right-x,lower-y)
            else:display.rect(x,y,right-x,lower-y,deck_color)
            display.line([(x,y),(right,y),(right,lower),(x,lower),(x,y)],(70,78,80))
        elif silver or deck_color is None:display.blit(display.metal_texture,0,0,1024,600)
        else:display.rect(0,0,1024,600,deck_color)
        x,y=project(-180,-180);right,lower=project(180,180)
        if not display.textured_quad(self.texture,record_quad(project,180)):
            display.blit(self.texture,x,y,right-x,lower-y)
        tint=VINYL_COLORS.get(vinyl_color)
        if tint is not None:
            if not display.textured_quad(self.vinyl_texture,record_quad(project,180),tint):
                display.blit(self.vinyl_texture,x,y,right-x,lower-y,color=tint)
        # Rotate all world-sized platter markers in one native/GPU batch.
        vertices,count=display.audio.strobe_vertices(g,platter_angle,bottom,overview)
        display.colored_vertices(vertices,count)
        texture=display.record_labels.get(label,display.record_labels['CLUB/1'])
        # The 216-pixel texture has a 104-pixel printed radius and padding.
        r=min(50,g.radius*.5)*108/104
        corners=record_quad(project,r,angle)
        if not display.textured_quad(texture,corners):
            x,y=project(-r,-r);right,lower=project(r,r)
            display.blit(texture,x,y,right-x,lower-y,math.degrees(angle))
        for marker in range(record_lines):
            a=angle-math.pi/2+marker*math.tau/record_lines
            display.line([project(g.radius*.38*math.cos(a),g.radius*.38*math.sin(a)),project(g.radius*.95*math.cos(a),g.radius*.95*math.sin(a))],(137,137,123))
        if silver:
            # Read-only pitch feedback follows the same camera as the chassis.
            y=278-max(-.08,min(.08,pitch))/.08*26
            for dx,dy,w,h,color in ((212,y-170-5,18,11,(91,107,82)),(212,y-170-5,18,8,(190,204,177)),(214,y-170-3,14,1,(235,239,221))):
                x0,y0=project(dx,dy);x1,y1=project(dx+w,dy+h)
                display.rect(x0,y0,x1-x0,y1-y0,color)
            x,y=project(193,62);display.text(x,y,f'{pitch*100:+.2f}%',(40,48,47),1)
