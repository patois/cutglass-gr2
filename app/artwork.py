# SPDX-License-Identifier: MIT
"""Original procedural deck artwork, uploaded once and reused by SDL."""
import ctypes as C
import math
from display import glyph_rectangles
from deck_scene import BASE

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

class PhysicalArtwork:
    def __init__(self,display,geometry):
        self.key=geometry.size
        if not hasattr(display,'metal_texture'):
            display.metal_texture=display.texture(1024,600,display.audio.metal_artwork())
        self.texture=display.texture(2048,2048,display.audio.world_artwork(geometry.radius),linear=True)
    def draw(self,display,g,angle,platter_angle,bottom=600,overview=False,base=False):
        project=g.overview_project if overview else g.project
        if base:
            x,y=project(BASE[0],BASE[1]);right,lower=project(BASE[0]+BASE[2],BASE[1]+BASE[3])
            display.rect(x+3,y+4,right-x,lower-y,(3,6,8))
            display.blit(display.metal_texture,x,y,right-x,lower-y)
            display.line([(x,y),(right,y),(right,lower),(x,lower),(x,y)],(70,78,80))
        else:display.blit(display.metal_texture,0,0,1024,600)
        x,y=project(-180,-180);right,lower=project(180,180)
        display.blit(self.texture,x,y,right-x,lower-y)
        # Rotate all world-sized platter markers in one native/GPU batch.
        vertices,count=display.audio.strobe_vertices(g,platter_angle,bottom,overview)
        display.colored_vertices(vertices,count)
        if not hasattr(display,'record_label'):
            size=216;pixels=display.audio.label(size)
            lettering(pixels,size,size,60,65,'CUTGLASS',INK,2)
            lettering(pixels,size,size,78,139,'CONTINUOUS',INK)
            lettering(pixels,size,size,75,157,'SIDE A / 33',INK)
            lettering(pixels,size,size,78,41,'DIRECT DRIVE',(100,59,38))
            display.record_label=display.texture(size,size,pixels)
        r=min(50,g.radius*.5);co,si=math.cos(angle),math.sin(angle)
        corners=[project(x*co-y*si,x*si+y*co) for x,y in ((-r,-r),(r,-r),(r,r),(-r,r))]
        if not display.textured_quad(display.record_label,corners):
            x,y=project(-r,-r);right,lower=project(r,r)
            display.blit(display.record_label,x,y,right-x,lower-y,math.degrees(angle))
        a=angle-math.pi/2
        display.line([project(g.radius*.38*math.cos(a),g.radius*.38*math.sin(a)),project(g.radius*.95*math.cos(a),g.radius*.95*math.sin(a))],(137,137,123))
