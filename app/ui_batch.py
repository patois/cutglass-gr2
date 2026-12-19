# SPDX-License-Identifier: MIT
"""Bounded, ordered UI triangles using the font atlas's opaque white patch."""
import ctypes as C
from functools import lru_cache
import struct

# SDL_Vertex is 20 scalar bytes. No Python pointers enter the draw buffer.
VERTEX_BYTES=20
CAPACITY=8190                         # Whole quads; 163,800 bytes per display.
QUAD=struct.Struct('='+'ffBBBBff'*6)
RECT=struct.Struct('=iiii')
WHITE_U=94/96
WHITE_V=46/48


@lru_cache(maxsize=512)
def rectangle(x,y,w,h,color):
    rgb=tuple(channel&255 for channel in color)
    a=(x,y,*rgb,255,WHITE_U,WHITE_V)
    b=(x+w,y,*rgb,255,WHITE_U,WHITE_V)
    c=(x+w,y+h,*rgb,255,WHITE_U,WHITE_V)
    d=(x,y+h,*rgb,255,WHITE_U,WHITE_V)
    return QUAD.pack(*a,*b,*c,*a,*c,*d)


class UiBatch:
    def __init__(self,display,capacity=CAPACITY):
        self.display=display;self.capacity=capacity;self.count=0;self.commands=[];self.rect_runs=[]
        self.storage=C.create_string_buffer(capacity*VERTEX_BYTES)
        self.bytes=memoryview(self.storage).cast('B')
    def discard(self):
        self.count=0;self.commands.clear();self.rect_runs=[]
    def fallback(self,commands):
        d=self.display;d.ui_batch=None;d.geometry_text=None
        for name,args in commands:getattr(d,name)(*args)
        d.flush()
    def add_rect(self,x,y,w,h,color):
        if self.rect_runs is None:return self.add(rectangle(x,y,w,h,color),('rect',(x,y,w,h,color)))
        index=self.count//6
        if (index+1)*RECT.size>len(self.bytes):
            self.flush();index=0
        RECT.pack_into(self.storage,index*RECT.size,x,y,w,h)
        if self.rect_runs and self.rect_runs[-1][0]==color:self.rect_runs[-1][2]+=1
        else:self.rect_runs.append([color,index,1])
        self.count+=6;self.commands.append(('rect',(x,y,w,h,color)));return True
    def promote_rectangles(self):
        if self.rect_runs is None:return
        # Delay expansion until text actually shares the stream. Large solid
        # runs (including idle cells) keep SDL's smaller integer-rectangle path.
        for index,(_,args) in enumerate(self.commands):
            start=index*QUAD.size;self.bytes[start:start+QUAD.size]=rectangle(*args)
        self.rect_runs=None
    def add(self,vertices,command):
        raw=memoryview(vertices).cast('B');count=len(raw)//VERTEX_BYTES
        if not count:return True
        if self.count+count>self.capacity:self.flush()
        d=self.display
        if d.ui_batch is not self:return False
        if count>self.capacity:
            # Very long text retains the existing single-call path, bounded
            # batching never clips/truncates it or splits fractional spacing.
            if d.geometry_text(d.renderer,d.font_texture,C.cast(vertices,d.vertex_pointer),count,None,0):
                self.fallback((command,))
            return True
        self.promote_rectangles()
        offset=self.count*VERTEX_BYTES;self.bytes[offset:offset+len(raw)]=raw
        self.count+=count;self.commands.append(command);return True
    def flush(self):
        if not self.count:return
        d=self.display;count=self.count;commands=self.commands;runs=self.rect_runs
        self.count=0;self.commands=[];self.rect_runs=[]
        if runs is not None:
            for color,start,length in runs:
                d.color(color)
                d.s.SDL_RenderFillRects(d.renderer,C.cast(C.byref(self.storage,start*RECT.size),d.rect_pointer),length)
            return
        if d.geometry_text(d.renderer,d.font_texture,C.cast(self.storage,d.vertex_pointer),count,None,0):
            self.fallback(commands)
