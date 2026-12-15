# SPDX-License-Identifier: MIT
"""Original restrained ribbon prints, prepared once with the deck textures."""
import math


def ribbon(pixels,width,height,cx,cy,scale=1,ink=(171,40,91)):
    """Two folded loops, a knot and short tails; no borrowed character artwork."""
    for y in range(max(0,math.floor(cy-13*scale)),min(height,math.ceil(cy+18*scale))):
        for x in range(max(0,math.floor(cx-26*scale)),min(width,math.ceil(cx+26*scale))):
            xx=(x+.5-cx)/scale;yy=(y+.5-cy)/scale
            loop=((abs(xx)-13)/12)**2+((yy+2)/10)**2<1 and abs(xx)>3
            knot=(xx/5)**2+(yy/6)**2<1
            tail=5<yy<17 and abs(abs(xx)-(4+yy*.45))<3.5
            if not (loop or knot or tail):continue
            crease=loop and abs(yy-(abs(xx)-5)*.24)<.8
            color=tuple(min(255,v+30) for v in ink) if crease else ink
            pixels[y*width+x]=(255<<24)|(color[0]<<16)|(color[1]<<8)|color[2]


def chassis_print(pixels):
    ribbon(pixels,1024,600,916,124,1.05)
    # Sparse corner rules suggest luxury stationery rather than an all-over print.
    color=(255<<24)|(181<<16)|(64<<8)|110
    for y in (20,579):
        for x in range(40,110):pixels[y*1024+x]=color
    for y in range(24,56):pixels[y*1024+40]=color
    for y in range(544,576):pixels[y*1024+40]=color


def label_print(pixels,size,index):
    ribbon(pixels,size,size,size/2,120*size/216,.48*size/216,
           (171,40,91) if index==0 else (118,43,86))
