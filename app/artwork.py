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
        width,height=1024,480
        pixels=(C.c_uint32*(width*height))()
        for y in range(height):
            for x in range(width):
                dx,dy=x-512,y-390;r=math.hypot(dx,dy)
                grain=((x*7+y*3)%9)-4
                metal=166+grain+10*math.sin(y*.003)
                color=rgba(metal,metal+3,metal+1)
                if r<=505:
                    shine=abs((dx+dy)/(max(1,r)*math.sqrt(2)))**24
                    if r>=481:
                        value=55+shine*65+10*math.cos(r*math.pi)
                        color=rgba(value,value+4,value+5)
                    elif r>459:
                        value=19+(5 if r%4<1 else 0);color=rgba(value,value+1,value)
                    else:
                        groove=4 if r%3.8<.8 else 0
                        value=17+shine*19+groove+1.5*math.sin(r*.18)
                        color=rgba(value,value+3,value+4)
                pixels[y*width+x]=color
        self.deck=display.texture(width,height,pixels)
        size=216;pixels=(C.c_uint32*(size*size))()
        for y in range(size):
            for x in range(size):
                r=math.hypot(x-108,y-108)
                if 7<r<=104:
                    shade=-25 if 99<r<101 or 35<r<36 else 0
                    # Very slight paper grain; deterministic, no external assets.
                    grain=((x*13+y*19)%7)-3
                    pixels[y*size+x]=rgba(222+shade+grain,137+shade+grain,89+shade+grain,min(255,int((104-r)*255)))
        lettering(pixels,size,size,60,65,'CUTGLASS',INK,2)
        lettering(pixels,size,size,78,139,'CONTINUOUS',INK)
        lettering(pixels,size,size,75,157,'SIDE A / 33',INK)
        lettering(pixels,size,size,78,41,'DIRECT DRIVE',(100,59,38))
        self.label=display.texture(size,size,pixels)
    def draw(self,display,angle):
        display.blit(self.deck,0,0,1024,480)
        display.blit(self.label,404,282,216,216,math.degrees(angle))

class PhysicalArtwork:
    def __init__(self,display,geometry):
        from geometry import Geometry
        self.geometry=g=Geometry(geometry.width_mm,geometry.height_mm,geometry.size,geometry.focus,geometry.orientation)
        self.key=g.cache_key
        width,height=1024,480;pixels=(C.c_uint32*(width*height))()
        for y in range(height):
            for x in range(width):
                dx,dy=g.point(x,y);r=math.hypot(dx,dy)
                grain=((x*7+y*3)%9)-4;metal=166+grain+10*math.sin(y*.003)
                color=rgba(metal,metal+3,metal+1)
                if r<166:
                    shine=abs((dx+dy)/(max(1,r)*math.sqrt(2)))**24
                    if r>159:
                        value=42+shine*50+4*math.cos(r*math.pi*3)
                        color=rgba(value,value+4,value+5)
                    elif r>g.radius:
                        value=19+(5 if r%.9<.2 else 0);color=rgba(value,value+1,value)
                    elif r<min(50,g.radius*.5):
                        grain=((x*13+y*19)%7)-3;color=rgba(222+grain,137+grain,89+grain)
                    else:
                        groove=4 if r%.35<.07 else 0
                        value=17+shine*19+groove+1.5*math.sin(r*.8)
                        color=rgba(value,value+3,value+4)
                pixels[y*width+x]=color
        self.texture=display.texture(width,height,pixels)
    def draw(self,display,angle,platter_angle):
        display.blit(self.texture,0,0,1024,480)
        g=self.geometry
        # Four staggered strobe rows belong to the platter, not the vinyl.
        for row in range(4):
            radius=160.2+row*1.35
            for i in range(220):
                a=platter_angle+i*math.tau/220+(row%2)*math.pi/220
                x,y=g.project(radius*math.cos(a),radius*math.sin(a))
                if 0<x<1024 and 149<y<449:display.rect(x-1,y-1,3,2,(209,214,211) if row==1 else (133,142,137))
        a=angle-math.pi/2
        display.line([g.project(g.radius*.38*math.cos(a),g.radius*.38*math.sin(a)),g.project(g.radius*.95*math.cos(a),g.radius*.95*math.sin(a))],(137,137,123))
