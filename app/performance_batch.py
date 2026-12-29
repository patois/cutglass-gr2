# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded transport readouts and small opaque batches on accelerated SDL."""
import ctypes as C
import struct
from display import Display,GLYPHS,text_spans,line_points
from pathlib import Path
from functools import lru_cache

from ui_batch import UiBatch,CAPACITY,VERTEX_BYTES,rectangle


# Register US keyboard punctuation before Display creates the shared font atlas
# and before ink_table caches the accelerated text coordinates.
GLYPHS.update({
'!':'04040404040004','"':'0A0A0A00000000','#':'0A0A1F0A1F0A0A',
'$':'040F140E051E04','&':'0C12140815120D','*':'000A041F040A00',
'@':'0E11171517100E','\\':'10080402010000','^':'040A1100000000',
'`':'08040200000000','{':'03040408040403','|':'04040404040404',
'}':'18040402040418','~':'00000916000000',
})


class PerformanceDisplay(Display):
    """Keep the interpreter available to input during consecutive SDL calls."""
    record_layers=None
    _colored=None
    _ui_and_color=None
    single_guide=None

    def __init__(self):
        super().__init__()
        if not self.geometry_text or self.renderer_info['name']=='software':return
        try:
            # CDLL releases the interpreter for the entire SDL submission.
            lib=C.CDLL(str(Path(__file__).with_name('libcutglass-gpu.so')))
            record=lib.cg_record_layers
            colored=lib.cg_colored_vertices
        except (OSError,AttributeError):return
        p=C.c_void_p
        record.argtypes=[p,p,p,p,C.c_int,p,p,p];record.restype=C.c_int
        colored.argtypes=[p,p,p,p,C.c_int];colored.restype=C.c_int
        self.record_layers=record
        self._colored=colored
        lines=getattr(lib,'cg_guide_lines',None)
        if lines:
            lines.argtypes=[p,p,p,C.c_int,p]+[C.c_int]*5
            lines.restype=C.c_int
            self._guide_lines=lines
            self.single_guide=self._submit_guide
        combined=getattr(lib,'cg_ui_and_color',None)
        if combined:
            combined.argtypes=[p,p,p,p,p,C.c_int,p,C.c_int];combined.restype=C.c_int
            self._ui_and_color=combined

    def alpha_rect(self,x,y,w,h,color,alpha):
        # Popup backing and trim are opaque within the composited layer.
        if alpha==255 and isinstance(self.ui_batch,PerformanceBatch):
            return self.rect(x,y,w,h,color)
        return super().alpha_rect(x,y,w,h,color,alpha)

    def _submit_guide(self,guard,arc,center,x,y,color):
        self.flush()
        self.color(color)
        ring=line_points(guard)
        draw=self.s.SDL_RenderDrawLines
        cx,cy=center
        accepted=self._guide_lines(draw,self.renderer,ring,len(ring),arc,len(arc),
                                   int(cx),int(cy),int(x),int(y))
        if accepted==3:return
        if accepted<1:draw(self.renderer,ring,len(ring))
        if accepted<2:draw(self.renderer,arc,len(arc))
        self.line((center,(x,y),center),color)

    def colored_vertices(self,buffer,count):
        if count<=0:return
        if self._colored:
            batch=getattr(self,'ui_batch',None)
            if (self._ui_and_color and self.geometry_text and not self.pending and
                    isinstance(batch,PerformanceBatch) and batch.count and batch.use_geometry()):
                texture=batch.prepare_geometry()
                accepted=self._ui_and_color(self.geometry_text,self.s.SDL_SetRenderDrawBlendMode,
                    self.renderer,texture,batch.vertices,batch.count,buffer,count)
                batch.finish_geometry(accepted>0)
                if accepted==2:return
                return super().colored_vertices(buffer,count)
            self.flush()
            if self.geometry_text and self._colored(self.geometry_text,self.s.SDL_SetRenderDrawBlendMode,
                                                    self.renderer,buffer,count):return
        super().colored_vertices(buffer,count)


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


@lru_cache(maxsize=32)
def panel_geometry(rectangles,labels,colors):
    """Integer rectangles and text in the same order as direct drawing."""
    from display import text_spans,text_vertices
    chunks=[rectangle(*args) for args in rectangles]
    commands=[('rect',args) for args in rectangles]
    for x,y,text,color,scale in labels:
        for label,ink in text_spans(text.upper(),color,colors):
            chunks.append(bytes(text_vertices(x,y,label,scale,ink)))
            commands.append(('text_run',(x,y,label,ink,scale)))
            x+=len(label)*6*scale
    return b''.join(chunks),tuple(commands)


def labeled_line(display,x,y,x1,y1,color,labels):
    """Ascending horizontal or vertical SDL line, including both endpoints."""
    add=getattr(getattr(display,'ui_batch',None),'add_panel',None)
    if add:
        rect=(int(x),int(y),int(x1)-int(x)+1,int(y1)-int(y)+1,color)
        if add((rect,),labels):return
    display.line([(x,y),(x1,y1)],color)
    for label in labels:display.text(*label)


class PerformanceBatch(UiBatch):
    def __init__(self,display,capacity=CAPACITY):
        super().__init__(display,capacity)
        self.vertices=C.cast(C.byref(self.storage),display.vertex_pointer)
    def add_panel(self,rectangles,labels,*,single_ink=False):
        vertices,commands=panel_geometry(rectangles,labels,None if single_ink else getattr(self.display,'deck_colors',None))
        # Never submit an oversized group directly. A fallback needs every
        # component, in order, even after an intervening capacity flush.
        if len(vertices)>self.capacity*VERTEX_BYTES:return False
        if not self.add(vertices,commands[0]):return False
        self.commands.extend(commands[1:])
        return True
    def use_geometry(self):
        runs=self.rect_runs
        # Avoid a color change and fill for each narrow monitor border.
        # Up to 64 rectangles, averaging at most three per color run.
        return runs is None or (len(runs)>=2 and self.count<=min(self.capacity,18*len(runs),384))
    def prepare_geometry(self):
        if self.rect_runs is None:return self.display.font_texture
        self.promote_rectangles()
        return None
    def finish_geometry(self,accepted):
        if not accepted:
            commands=tuple(self.commands)
            self.discard()
            self.fallback(commands)
        else:self.discard()
    def flush(self):
        if not self.count:return
        if not self.use_geometry():return super().flush()
        d=self.display
        texture=self.prepare_geometry()
        self.finish_geometry(d.geometry_text(d.renderer,texture,self.vertices,self.count,None,0)==0)


def prepare(display):
    batch=getattr(display,'ui_batch',None)
    if type(batch) is UiBatch:
        display.flush()
        if display.ui_batch is batch:
            display.ui_batch=PerformanceBatch(display,batch.capacity)


# Each glyph has four fixed atlas corners. Pack the ink and texture
# coordinates once per color, leaving only screen positions per label.
QUAD=struct.Struct('='+'ff12s'*6)
INK=struct.Struct('=BBBBff')


@lru_cache(maxsize=16)
def ink_table(color):
    rgb=tuple(c&255 for c in color)
    entries={}
    for char in GLYPHS:
        index=ord(char)-32
        u,v=index%16*6/96,index//16*8/48
        entries[char]=(INK.pack(*rgb,255,u,v),INK.pack(*rgb,255,u+5/96,v),
                       INK.pack(*rgb,255,u+5/96,v+7/48),INK.pack(*rgb,255,u,v+7/48))
    return entries


@lru_cache(maxsize=512)
def label_vertices(x,y,text,scale,color):
    table=ink_table(color)
    fallback=table['?']
    out=bytearray(len(text)*QUAD.size)
    y1=y+7*scale
    for i,char in enumerate(text):
        a,b,c,d=table.get(char,fallback)
        left=x+i*6*scale;right=left+5*scale
        QUAD.pack_into(out,i*QUAD.size,left,y,a,right,y,b,right,y1,c,
                       left,y,a,right,y1,c,left,y1,d)
    return bytes(out)


def guide_text(display,x,y,text,color,scale):
    batch=getattr(display,'ui_batch',None)
    if not isinstance(batch,UiBatch):return display.text(x,y,text,color,scale)
    for label,ink in text_spans(text.upper(),tuple(color),getattr(display,'deck_colors',None)):
        if display.ui_batch is None or not batch.add(label_vertices(int(x),int(y),label,scale,ink),
                                                      ('text_run',(x,y,label,ink,scale))):
            display.text_run(x,y,label,ink,scale)
        x+=len(label)*6*scale
