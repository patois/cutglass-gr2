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

class DeckArtwork:
    def __init__(self,display):
        width,height=1024,561
        pixels=display.audio.artwork()
        self.deck=display.texture(width,height,pixels)
        size=216;pixels=display.audio.label(size)
        lettering(pixels,size,size,60,65,'CUTGLASS',INK,2)
        lettering(pixels,size,size,78,139,'CONTINUOUS',INK)
        lettering(pixels,size,size,75,157,'SIDE A / 33',INK)
        lettering(pixels,size,size,78,41,'DIRECT DRIVE',(100,59,38))
        self.label=display.texture(size,size,pixels)
    def draw(self,display,angle):
        display.blit(self.deck,0,0,1024,561)
        display.blit(self.label,404,282,216,216,math.degrees(angle))

class PhysicalArtwork:
    def __init__(self,display,geometry):
        from geometry import Geometry
        self.geometry=g=Geometry(geometry.width_mm,geometry.height_mm,geometry.size,geometry.focus,geometry.orientation)
        self.key=g.cache_key
        width,height=1024,561;pixels=display.audio.artwork(g)
        self.texture=display.texture(width,height,pixels)
    def draw(self,display,angle,platter_angle,bottom=449):
        display.blit(self.texture,0,0,1024,561)
        g=self.geometry
        # Four staggered strobe rows belong to the platter, not the vinyl.
        for row in range(4):
            radius=160.2+row*1.35
            for i in range(220):
                a=platter_angle+i*math.tau/220+(row%2)*math.pi/220
                x,y=g.project(radius*math.cos(a),radius*math.sin(a))
                if 0<x<1024 and 101<=y<bottom:display.rect(x-1,y-1,3,2,(209,214,211) if row==1 else (133,142,137))
        a=angle-math.pi/2
        display.line([g.project(g.radius*.38*math.cos(a),g.radius*.38*math.sin(a)),g.project(g.radius*.95*math.cos(a),g.radius*.95*math.sin(a))],(137,137,123))
