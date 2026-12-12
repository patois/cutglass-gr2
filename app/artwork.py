# SPDX-License-Identifier: MIT
"""Original procedural deck artwork, uploaded once and reused by SDL."""
import ctypes as C
import math
from display import glyph_rectangles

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
    def draw(self,display,g,angle,platter_angle,bottom=600,overview=False):
        project=g.overview_project if overview else g.project
        display.blit(display.metal_texture,0,0,1024,600)
        x,y=project(-180,-180);right,lower=project(180,180)
        display.blit(self.texture,x,y,right-x,lower-y)
        # Platter markings use the same world-to-screen transform as the record.
        for row in range(4):
            radius=160.2+row*1.35
            for i in range(220):
                a=platter_angle+i*math.tau/220+(row%2)*math.pi/220
                x,y=project(radius*math.cos(a),radius*math.sin(a))
                if 0<x<1024 and 69<=y<bottom:display.rect(x-1,y-1,3,2,(209,214,211) if row==1 else (133,142,137))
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
