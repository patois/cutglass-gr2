# SPDX-License-Identifier: MIT
"""Original procedural deck artwork, uploaded once and reused by SDL."""
import ctypes as C
import math
from display import glyph_rectangles
from deck_scene import BASE
from labels import LABELS,LABEL_INKS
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

def record_quad(project,extent,angle=0):
    co,si=math.cos(angle),math.sin(angle)
    return [project(x*co-y*si,x*si+y*co) for x,y in ((-extent,-extent),(extent,-extent),(extent,extent),(-extent,extent))]

class PhysicalArtwork:
    def __init__(self,display,geometry):
        self.key=geometry.size
        if not hasattr(display,'metal_texture'):
            display.metal_texture=display.texture(1024,600,display.audio.metal_artwork())
        self.texture=display.texture(2048,2048,display.audio.world_artwork(geometry.radius),linear=True)
        self.vinyl_texture=display.texture(2048,2048,display.audio.vinyl_artwork(geometry.radius),linear=True)
        if not hasattr(display,'vinyl_preview_base'):
            display.vinyl_preview_base=display.texture(128,128,display.audio.world_artwork(150.8,128),linear=True)
            display.vinyl_preview_tint=display.texture(128,128,display.audio.vinyl_artwork(150.8,128),linear=True)
        if not hasattr(display,'record_labels'):
            display.record_labels={};size=216
            subtitles=('DIRECT DRIVE','SOUND SYSTEM','AFTER HOURS','TEST PRESS','MIDNIGHT CUTS')
            catalog=('CG / 001','DUB / 002','ACID / 003','WHITE / 004','NIGHT / 005')
            for index,name in enumerate(LABELS):
                pixels=display.audio.label(size,index);ink=LABEL_INKS[index]
                centered_lettering(pixels,size,size,41,subtitles[index],ink)
                centered_lettering(pixels,size,size,65,'CUTGLASS',ink,2)
                centered_lettering(pixels,size,size,143,catalog[index],ink)
                centered_lettering(pixels,size,size,160,'CONTINUOUS',ink)
                display.record_labels[name]=display.texture(size,size,pixels,linear=True)
    def draw(self,display,g,angle,platter_angle,bottom=600,overview=False,base=False,label='SEPIA',record_lines=1,vinyl_color='BLACK'):
        project=g.overview_project if overview else g.project
        if base:
            x,y=project(BASE[0],BASE[1]);right,lower=project(BASE[0]+BASE[2],BASE[1]+BASE[3])
            display.rect(x+3,y+4,right-x,lower-y,(3,6,8))
            display.blit(display.metal_texture,x,y,right-x,lower-y)
            display.line([(x,y),(right,y),(right,lower),(x,lower),(x,y)],(70,78,80))
        else:display.blit(display.metal_texture,0,0,1024,600)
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
        texture=display.record_labels.get(label,display.record_labels['SEPIA'])
        # The 216-pixel texture has a 104-pixel printed radius and padding.
        r=min(50,g.radius*.5)*108/104
        corners=record_quad(project,r,angle)
        if not display.textured_quad(texture,corners):
            x,y=project(-r,-r);right,lower=project(r,r)
            display.blit(texture,x,y,right-x,lower-y,math.degrees(angle))
        for marker in range(record_lines):
            a=angle-math.pi/2+marker*math.tau/record_lines
            display.line([project(g.radius*.38*math.cos(a),g.radius*.38*math.sin(a)),project(g.radius*.95*math.cos(a),g.radius*.95*math.sin(a))],(137,137,123))
