# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded transport readouts and small opaque batches on accelerated SDL."""
import ctypes as C
from functools import lru_cache

from ui_batch import UiBatch,CAPACITY


@lru_cache(maxsize=512)
def transport_glyph(x,y,char,color):
    from display import text_vertices
    return bytes(text_vertices(x,y,char,2,color))


@lru_cache(maxsize=64)
def transport_vertices(x,y,text,color):
    # Only the clock and speed fields use this fixed 12-pixel advance.
    # A new velocity changes a few glyphs, leaving the suffix untouched.
    return b''.join(transport_glyph(x+i*12,y,char,color) for i,char in enumerate(text))


def transport_text(display,x,y,text,color):
    batch=getattr(display,'ui_batch',None)
    if isinstance(batch,UiBatch) and len(text)<=16:
        vertices=transport_vertices(int(x),int(y),text.upper(),tuple(color))
        if batch.add(vertices,('text_run',(x,y,text,color,2))):return
    display.text(x,y,text,color,2)


class PerformanceBatch(UiBatch):
    def __init__(self,display,capacity=CAPACITY):
        super().__init__(display,capacity)
        self.vertices=C.cast(C.byref(self.storage),display.vertex_pointer)
    def flush(self):
        if not self.count:return
        runs=self.rect_runs
        # Avoid a color change and fill for each narrow monitor border.
        # Up to 64 rectangles, averaging at most three per color run.
        if not runs or len(runs)<2 or self.count>min(self.capacity,18*len(runs),384):
            return super().flush()
        self.promote_rectangles()
        d=self.display
        if d.geometry_text(d.renderer,None,self.vertices,self.count,None,0):
            commands=tuple(self.commands)
            self.discard()
            self.fallback(commands)
        else:self.discard()


def prepare(display):
    batch=getattr(display,'ui_batch',None)
    if type(batch) is UiBatch:
        display.flush()
        if display.ui_batch is batch:
            display.ui_batch=PerformanceBatch(display,batch.capacity)
