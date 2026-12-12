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
        width,height=730,480
        pixels=(C.c_uint32*(width*height))()
        for y in range(height):
            for x in range(width):
                dx,dy=x-320,y-325;r=math.hypot(dx,dy)
                color=rgba(*INK)
                if r<=365:
                    shine=abs((dx+dy)/(max(1,r)*math.sqrt(2)))**24
                    if r>=343:
                        value=55+shine*65+10*math.cos(r*math.pi)
                        color=rgba(value,value+4,value+5)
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
        display.blit(self.deck,0,0,730,480)
        display.blit(self.label,212,217,216,216,math.degrees(angle))
