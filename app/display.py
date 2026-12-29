# SPDX-License-Identifier: MIT
"""Batched SDL2 rendering at the panel's native 1024x600 resolution."""
import ctypes as C
from contextlib import contextmanager
import os
import sys
import math
import struct
from functools import lru_cache
from deck_labels import deck_spans

# Original 5x7 font, encoded as seven 5-bit rows per character.
GLYPHS = {
'!':'04040404040004','"':'0A0A0A00000000','#':'0A0A1F0A1F0A0A',
'$':'040F140E051E04','&':'0C12140815120D','*':'000A041F040A00',
'@':'0E11171517100E','\\':'10080402010000','^':'040A1100000000',
'`':'08040200000000','{':'03040408040403','|':'04040404040404',
'}':'18040402040418','~':'00000916000000',

'A':'0E11111F111111','B':'1E11111E11111E','C':'0F10101010100F',
'D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010',
'G':'0F10101711110F','H':'1111111F111111','I':'0E04040404040E',
'J':'0702020212120C','K':'11121418141211','L':'1010101010101F',
'M':'111B1515111111','N':'11191513111111','O':'0E11111111110E',
'P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211',
'S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E',
'V':'11111111110A04','W':'11111115151B11','X':'11110A040A1111',
'Y':'11110A04040404','Z':'1F01020408101F',
'0':'0E11131519110E','1':'040C040404040E','2':'0E11010204081F',
'3':'1E01010601011E','4':'02060A121F0202','5':'1F10101E01011E',
'6':'0E10101E11110E','7':'1F010204080808','8':'0E11110E11110E',
'9':'0E11110F01010E','.':'00000000000C0C',':':'000C0C000C0C00',
'-':'0000001F000000','+':'0004041F040400','/':'01010204081010',
'=':'00001F001F0000','%':'19190204081313','_':'0000000000001F',
'(':'02040808080402',')':'08040202020408','?':'0E110204040004',
'>':'10080402040810','<':'01020408040201','[':'0E08080808080E',
']':'0E02020202020E',' ':'00000000000000',
"'":'0C0C0800000000',',':'000000000C0C08',';':'000C0C000C0C08',
}
BG=(12,18,26); GRID=(32,49,61); TEXT=(193,211,219)
CYAN=(61,222,211); GOLD=(255,190,88); MUTED=(109,139,155); RED=(255,88,103)


@lru_cache(maxsize=256)
def glyph_rectangles(char,scale):
    glyph=GLYPHS.get(char,GLYPHS['?'])
    return tuple((col*scale,row*scale) for row in range(7) for col in range(5)
                 if int(glyph[row*2:row*2+2],16)&(1<<(4-col)))


class Point(C.Structure):
    _fields_=[('x',C.c_int),('y',C.c_int)]


@lru_cache(maxsize=256)
def line_points(points):
    return (Point*len(points))(*(Point(int(x),int(y)) for x,y in points))

@lru_cache(maxsize=1024)
def text_spans(text,color,colors):
    return tuple(deck_spans(text,color,colors))


class Rect(C.Structure):
    _fields_=[('x',C.c_int),('y',C.c_int),('w',C.c_int),('h',C.c_int)]

class FloatRect(C.Structure):
    _fields_=[('x',C.c_float),('y',C.c_float),('w',C.c_float),('h',C.c_float)]

def clipped_texture_polygon(points,bounds):
    """Clip an affine textured quad without changing its world-to-UV mapping."""
    polygon=[(*p,*uv) for p,uv in zip(points,((0.,0.),(1.,0.),(1.,1.),(0.,1.)))]
    x,y,w,h=bounds
    for axis,edge,minimum in ((0,x,True),(0,x+w,False),(1,y,True),(1,y+h,False)):
        output=[]
        if not polygon:break
        prior=polygon[-1];prior_in=prior[axis]>=edge if minimum else prior[axis]<=edge
        for current in polygon:
            current_in=current[axis]>=edge if minimum else current[axis]<=edge
            if current_in!=prior_in:
                t=(edge-prior[axis])/(current[axis]-prior[axis])
                output.append(tuple(a+(b-a)*t for a,b in zip(prior,current)))
            if current_in:output.append(current)
            prior,prior_in=current,current_in
        polygon=output
    return polygon


@lru_cache(maxsize=512)
def text_quads(x,y,text,scale):
    result=[]
    for char in text:
        code=ord(char) if char in GLYPHS else ord('?')
        index=code-32
        result.append((Rect((index%16)*6,(index//16)*8,5,7),Rect(round(x),round(y),round(x+5*scale)-round(x),round(y+7*scale)-round(y))))
        x+=6*scale
    return tuple(result)


class RendererInfo(C.Structure):
    _fields_=[('name',C.c_char_p),('flags',C.c_uint32),('num_texture_formats',C.c_uint32),('texture_formats',C.c_uint32*16),('max_texture_width',C.c_int),('max_texture_height',C.c_int)]

class DisplayMode(C.Structure):
    _fields_=[('format',C.c_uint32),('w',C.c_int),('h',C.c_int),('refresh_rate',C.c_int),('driverdata',C.c_void_p)]

class Vertex(C.Structure):
    _fields_=[('x',C.c_float),('y',C.c_float),('r',C.c_uint8),('g',C.c_uint8),('b',C.c_uint8),('a',C.c_uint8),('u',C.c_float),('v',C.c_float)]

VERTEX_BYTES=struct.Struct('=ffBBBBff')

@lru_cache(maxsize=1024)
def text_vertices(x,y,text,scale,color):
    vertices=(Vertex*(len(text)*6))()
    rgb=tuple(C.c_uint8(channel).value for channel in color)
    for i,char in enumerate(text):
        code=ord(char) if char in GLYPHS else ord('?');index=code-32
        u,v=(index%16)*6/96,(index//16)*8/48
        x0,y0=x+i*6*scale,y;x1,y1=x0+5*scale,y0+7*scale
        for j,(xx,yy,uu,vv) in enumerate(((x0,y0,u,v),(x1,y0,u+5/96,v),(x1,y1,u+5/96,v+7/48),(x0,y0,u,v),(x1,y1,u+5/96,v+7/48),(x0,y1,u,v+7/48))):
            # Scalar vertices contain no Python pointers. Packing the owned
            # storage directly avoids ctypes retaining a dictionary for each
            # assigned structure throughout this frequently changing cache.
            VERTEX_BYTES.pack_into(vertices,(i*6+j)*VERTEX_BYTES.size,xx,yy,*rgb,255,uu,vv)
    return vertices

class Display:
    def __init__(self):
        self.s = C.CDLL(os.environ.get('GR2_SDL_LIBRARY', 'libSDL2-2.0.so.0'))
        p=C.c_void_p
        signatures={
            'SDL_GetRendererInfo':([p,C.POINTER(RendererInfo)],C.c_int),
            'SDL_GetCurrentDisplayMode':([C.c_int,C.POINTER(DisplayMode)],C.c_int),
            'SDL_GetWindowDisplayIndex':([p],C.c_int),
            'SDL_Init':([C.c_uint],C.c_int),
            'SDL_CreateWindow':([C.c_char_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_uint],p),
            'SDL_CreateRenderer':([p,C.c_int,C.c_uint],p),
            'SDL_SetRenderDrawBlendMode':([p,C.c_int],C.c_int),
            'SDL_SetRenderDrawColor':([p,C.c_uint8,C.c_uint8,C.c_uint8,C.c_uint8],C.c_int),
            'SDL_RenderClear':([p],C.c_int), 'SDL_RenderPresent':([p],None),
            'SDL_RenderSetClipRect':([p,C.POINTER(Rect)],C.c_int),
            'SDL_RenderGetClipRect':([p,C.POINTER(Rect)],None),
            'SDL_RenderIsClipEnabled':([p],C.c_int),
            'SDL_RenderFillRect':([p,C.POINTER(Rect)],C.c_int),
            'SDL_RenderFillRects':([p,C.POINTER(Rect),C.c_int],C.c_int),
            'SDL_RenderDrawLines':([p,C.POINTER(Point),C.c_int],C.c_int),
            'SDL_CreateTexture':([p,C.c_uint,C.c_int,C.c_int,C.c_int],p),
            'SDL_UpdateTexture':([p,p,p,C.c_int],C.c_int),
            'SDL_RenderCopy':([p,p,p,C.POINTER(Rect)],C.c_int),
            'SDL_RenderCopyF':([p,p,p,C.POINTER(FloatRect)],C.c_int),
            'SDL_RenderCopyEx':([p,p,p,C.POINTER(Rect),C.c_double,p,C.c_int],C.c_int),
            'SDL_DestroyTexture':([p],None),
            'SDL_SetTextureBlendMode':([p,C.c_int],C.c_int),
            'SDL_SetTextureAlphaMod':([p,C.c_uint8],C.c_int),
            'SDL_SetRenderTarget':([p,p],C.c_int),
            'SDL_GetRenderTarget':([p],p),
            'SDL_SetTextureColorMod':([p,C.c_uint8,C.c_uint8,C.c_uint8],C.c_int),
            'SDL_RenderSetLogicalSize':([p,C.c_int,C.c_int],C.c_int),
            'SDL_PollEvent':([p],C.c_int), 'SDL_GetError':([],C.c_char_p),
            'SDL_DestroyRenderer':([p],None),'SDL_DestroyWindow':([p],None),'SDL_Quit':([],None),
            'SDL_RenderReadPixels':([p,p,C.c_uint,p,C.c_int],C.c_int)}
        for name,(args,result) in signatures.items():
            fn=getattr(self.s,name);fn.argtypes=args;fn.restype=result
        if self.s.SDL_Init(32):raise RuntimeError(self.s.SDL_GetError().decode())
        self.window=self.s.SDL_CreateWindow(b'Cutglass',0,0,1024,600,1)
        self.renderer=self.s.SDL_CreateRenderer(self.window,-1,2|4)
        if not self.renderer:self.renderer=self.s.SDL_CreateRenderer(self.window,-1,1)
        if not self.renderer:raise RuntimeError(self.s.SDL_GetError().decode())
        info=RendererInfo();mode=DisplayMode()
        self.s.SDL_GetRendererInfo(self.renderer,C.byref(info))
        self.s.SDL_GetCurrentDisplayMode(self.s.SDL_GetWindowDisplayIndex(self.window),C.byref(mode))
        self.renderer_info=dict(name=info.name.decode() if info.name else 'unknown',flags=info.flags,refresh_hz=mode.refresh_rate)
        self.profile={}
        try:
            self.geometry_text=self.s.SDL_RenderGeometry
            self.geometry_text.argtypes=[p,p,C.POINTER(Vertex),C.c_int,p,C.c_int];self.geometry_text.restype=C.c_int
        except AttributeError:self.geometry_text=None
        self.record_atlas_supported=bool(self.geometry_text and self.renderer_info['name']!='software' and info.max_texture_width>=4096 and info.max_texture_height>=2048)
        self.s.SDL_RenderSetLogicalSize(self.renderer,1024,600)
        self.pending=[];self.pending_color=None
        self.textures=[];self.texture_sizes={};self.clip_region=None
        self.ui_batch=None;self.vertex_pointer=C.POINTER(Vertex);self.rect_pointer=C.POINTER(Rect)
        self.font_texture=self.s.SDL_CreateTexture(self.renderer,0x16362004,0,96,48)
        if not self.font_texture:raise RuntimeError(self.s.SDL_GetError().decode())
        atlas=(C.c_uint32*(96*48))()
        for char in GLYPHS:
            index=ord(char)-32;ox=(index%16)*6;oy=(index//16)*8
            for x,y in glyph_rectangles(char,1):atlas[(oy+y)*96+ox+x]=0xffffffff
        # Unreferenced by any glyph; constant UVs let opaque rectangles and
        # text share one ordered draw without changing the font's pixels.
        for yy in range(44,48):
            for xx in range(92,96):atlas[yy*96+xx]=0xffffffff
        self.s.SDL_UpdateTexture(self.font_texture,None,atlas,96*4)
        self.s.SDL_SetTextureBlendMode(self.font_texture,1)
        if self.geometry_text and self.renderer_info['name']!='software':
            from ui_batch import UiBatch,CAPACITY,VERTEX_BYTES as batch_vertex_bytes
            self.ui_batch=UiBatch(self)
            self.renderer_info['ui_batch_bytes']=CAPACITY*batch_vertex_bytes
        self.palette=dict(background=BG,grid=GRID,text=TEXT,left=CYAN,right=GOLD,
                          muted=MUTED,error=RED,panel=(19,30,40),active=(30,65,75),
                          inactive=(20,31,42),menu=(19,30,40))

    def texture(self,width,height,pixels,linear=False):
        texture=self.s.SDL_CreateTexture(self.renderer,0x16362004,0,width,height)
        if not texture:raise RuntimeError(self.s.SDL_GetError().decode())
        self.textures.append(texture)
        self.texture_sizes[texture]=(width,height)
        if self.s.SDL_UpdateTexture(texture,None,pixels,width*4):
            error=self.s.SDL_GetError().decode();self.drop_texture(texture);raise RuntimeError(error)
        self.s.SDL_SetTextureBlendMode(texture,1)
        try:
            scale=self.s.SDL_SetTextureScaleMode;scale.argtypes=[C.c_void_p,C.c_int];scale.restype=C.c_int;scale(texture,1 if linear else 0)
        except AttributeError:pass
        return texture
    def textured_quad(self,texture,points,color=(255,255,255)):
        bounds=getattr(self,'clip_region',None) or (0,0,1024,600)
        # Axis-aligned world artwork uses the floating-point copy path. This
        # preserves its camera coordinates even when corners leave the view.
        if (points[0][1]==points[1][1] and points[1][0]==points[2][0]
                and points[2][1]==points[3][1] and points[3][0]==points[0][0]
                and hasattr(self,'s')):
            x,y=points[0];w,h=points[2][0]-x,points[2][1]-y;source=None
            size=getattr(self,'texture_sizes',{}).get(texture)
            if size and w>0 and h>0:
                bx,by,bw,bh=bounds;left=max(x,bx);top=max(y,by);right=min(x+w,bx+bw);bottom=min(y+h,by+bh)
                if right<=left or bottom<=top:return True
                if left!=x or top!=y or right!=x+w or bottom!=y+h:
                    tw,th=size;sx=max(0,math.floor((left-x)/w*tw));sy=max(0,math.floor((top-y)/h*th))
                    ex=min(tw,math.ceil((right-x)/w*tw));ey=min(th,math.ceil((bottom-y)/h*th))
                    source=Rect(sx,sy,ex-sx,ey-sy)
                    x,y=x+sx/tw*w,y+sy/th*h;w,h=(ex-sx)/tw*w,(ey-sy)/th*h
            self.flush();target=FloatRect(x,y,w,h)
            if color!=(255,255,255):self.s.SDL_SetTextureColorMod(texture,*color)
            try:return self.s.SDL_RenderCopyF(self.renderer,texture,C.byref(source) if source is not None else None,C.byref(target))==0
            finally:
                if color!=(255,255,255):self.s.SDL_SetTextureColorMod(texture,255,255,255)
        if not self.geometry_text:return False
        bx,by,bw,bh=bounds
        if all(bx<=x<=bx+bw and by<=y<=by+bh for x,y in points):
            polygon=[(*p,*uv) for p,uv in zip(points,((0,0),(1,0),(1,1),(0,1)))]
        else:polygon=clipped_texture_polygon(points,bounds)
        if len(polygon)<3:return True
        self.flush()
        if not self.geometry_text:return False
        order=[i for k in range(1,len(polygon)-1) for i in (0,k,k+1)]
        vertices=(Vertex*len(order))(*(Vertex(*polygon[i][:2],*color,255,*polygon[i][2:]) for i in order))
        return self.geometry_text(self.renderer,texture,vertices,len(vertices),None,0)==0
    def textured_vertices(self,texture,buffer,count):
        if not self.geometry_text or count<=0:return False
        self.flush()
        if not self.geometry_text:return False
        return self.geometry_text(self.renderer,texture,C.cast(buffer,C.POINTER(Vertex)),count,None,0)==0
    def indexed_vertices(self,texture,buffer,count,indices,index_count):
        if not self.geometry_text or count<=0 or index_count<=0:return False
        self.flush()
        if not self.geometry_text:return False
        return self.geometry_text(self.renderer,texture,C.cast(buffer,C.POINTER(Vertex)),count,indices,index_count)==0
    def textured_chassis(self,texture,buffer,count):
        # Software rasterizers handle axis-aligned copies much more cheaply
        # than a curved mesh. Both paths omit a region hidden by the platter.
        size=getattr(self,'texture_sizes',{}).get(texture)
        if self.renderer_info['name']!='software' or not size or count!=216:
            return self.textured_vertices(texture,buffer,count)
        v=C.cast(buffer,C.POINTER(Vertex));width=(v[1].x-v[0].x)/(v[1].u-v[0].u);height=(v[2].y-v[1].y)/(v[2].v-v[1].v)
        if width<=0 or height<=0:return False
        left=v[0].x-v[0].u*width;top=v[0].y-v[0].v*height
        tw,th=size;hx0=round(tw*80/453);hx1=round(tw*300/453);hy0=round(th*60/360);hy1=round(th*280/360)
        # A screen-pixel overlap prevents fractional copy rounding from
        # exposing a seam between adjacent pieces of the same opaque metal.
        padx=math.ceil(tw/width)+1;pady=math.ceil(th/height)+1
        bx,by,bw,bh=self.clip_region or (0,0,1024,600)
        x0=math.floor((bx-left)/width*tw);x1=math.ceil((bx+bw-left)/width*tw)
        y0=math.floor((by-top)/height*th);y1=math.ceil((by+bh-top)/height*th)
        self.flush()
        for sx,sy,ex,ey in ((0,0,hx0+padx,th),(hx1-padx,0,tw,th),(hx0-padx,0,hx1+padx,hy0+pady),(hx0-padx,hy1-pady,hx1+padx,th)):
            sx=max(0,sx,x0);sy=max(0,sy,y0);ex=min(tw,ex,x1);ey=min(th,ey,y1)
            if ex<=sx or ey<=sy:continue
            source=Rect(sx,sy,ex-sx,ey-sy)
            target=FloatRect(left+sx/tw*width,top+sy/th*height,(ex-sx)/tw*width,(ey-sy)/th*height)
            if self.s.SDL_RenderCopyF(self.renderer,texture,C.byref(source),C.byref(target)):return False
        return True
    def colored_vertices(self,buffer,count):
        if count<=0:return
        self.flush()
        vertices=C.cast(buffer,C.POINTER(Vertex))
        if self.geometry_text:
            self.s.SDL_SetRenderDrawBlendMode(self.renderer,1)
            try:
                if self.geometry_text(self.renderer,None,vertices,count,None,0)==0:return
            finally:self.s.SDL_SetRenderDrawBlendMode(self.renderer,0)
        # Older SDL fallback; the target renderer supports batched geometry.
        for i in range(0,count,6):
            points=vertices[i:i+6];left=min(v.x for v in points);top=min(v.y for v in points)
            right=max(v.x for v in points);bottom=max(v.y for v in points);v=points[0]
            self.alpha_rect(left,top,right-left,bottom-top,(v.r,v.g,v.b),v.a)

    def additive_vertices(self,buffer,count):
        if count<=0 or not self.geometry_text:return
        self.flush()
        if not self.geometry_text:return
        self.s.SDL_SetRenderDrawBlendMode(self.renderer,2)
        try:return self.geometry_text(self.renderer,None,C.cast(buffer,C.POINTER(Vertex)),count,None,0)==0
        finally:self.s.SDL_SetRenderDrawBlendMode(self.renderer,0)

    @contextmanager
    def clip(self,rect=None):
        if rect is None:
            yield;return
        self.flush();previous=Rect();enabled=self.s.SDL_RenderIsClipEnabled(self.renderer)
        self.s.SDL_RenderGetClipRect(self.renderer,C.byref(previous))
        region=Rect(*(int(v) for v in rect));self.s.SDL_RenderSetClipRect(self.renderer,C.byref(region))
        previous_region=getattr(self,'clip_region',None);self.clip_region=(region.x,region.y,region.w,region.h)
        try:yield
        finally:
            self.flush();self.s.SDL_RenderSetClipRect(self.renderer,C.byref(previous) if enabled else None)
            self.clip_region=previous_region

    @contextmanager
    def opacity(self,amount,bounds=None,*,regions=None):
        """Composite a complete monitor layer once, including its background."""
        if amount>=1:
            yield;return
        self.flush()
        if not hasattr(self,'opacity_texture'):
            texture=self.s.SDL_CreateTexture(self.renderer,0x16362004,2,1024,600)
            if not texture:raise RuntimeError(self.s.SDL_GetError().decode())
            self.opacity_texture=texture;self.textures.append(texture)
            self.s.SDL_SetTextureBlendMode(texture,1)
        previous=self.s.SDL_GetRenderTarget(self.renderer)
        if self.s.SDL_SetRenderTarget(self.renderer,self.opacity_texture):raise RuntimeError(self.s.SDL_GetError().decode())
        self.color((0,0,0),0);self.s.SDL_RenderClear(self.renderer)
        try:yield
        finally:
            self.flush()
            self.s.SDL_SetRenderTarget(self.renderer,previous)
            self.s.SDL_SetTextureAlphaMod(self.opacity_texture,round(max(0,min(1,amount))*255))
            areas=regions if regions is not None else (bounds,)
            for bounds in areas:
                region=None
                if bounds is not None:
                    x,y,w,h=bounds;left=max(0,math.floor(x));top=max(0,math.floor(y))
                    right=min(1024,math.ceil(x+w));bottom=min(600,math.ceil(y+h))
                    region=Rect(left,top,max(0,right-left),max(0,bottom-top))
                if region is None or region.w and region.h:
                    pointer=C.byref(region) if region is not None else None
                    if self.s.SDL_RenderCopy(self.renderer,self.opacity_texture,pointer,pointer):raise RuntimeError(self.s.SDL_GetError().decode())

    def opacity_region(self,amount,bounds):
        """Composite a known panel's bounds without sampling unrelated pixels."""
        return self.opacity(amount,bounds)

    def readout_opacity(self,amount,c):
        """Copy disjoint monitor lanes and enabled bars without transparent gaps."""
        from geometry import monitor_rects,lower_bars_top
        areas=monitor_rects(c.monitor_layout,c.fader_bar,c.transport_bar)
        top=lower_bars_top(c.fader_bar,c.transport_bar)
        if top<600:areas=(*areas,(0,top,1024,600-top))
        return self.opacity(amount,regions=areas)

    def drop_texture(self,texture):
        self.s.SDL_DestroyTexture(texture);self.textures.remove(texture);self.texture_sizes.pop(texture,None)
    def blit(self,texture,x,y,width,height,angle=0,color=None,source=None):
        self.flush();target=Rect(int(x),int(y),int(width),int(height));area=Rect(*source) if source is not None else None
        if color is not None:self.s.SDL_SetTextureColorMod(texture,*color)
        try:
            if self.s.SDL_RenderCopyEx(self.renderer,texture,C.byref(area) if area is not None else None,C.byref(target),angle,None,0):raise RuntimeError(self.s.SDL_GetError().decode())
        finally:
            if color is not None:self.s.SDL_SetTextureColorMod(texture,255,255,255)
    def color(self,color,alpha=255):
        rgba=(*color,int(alpha))
        if getattr(self,'draw_color',None)!=rgba:
            self.s.SDL_SetRenderDrawColor(self.renderer,*rgba);self.draw_color=rgba
    def flush(self):
        if self.pending:
            self.color(self.pending_color)
            rects=(Rect*len(self.pending))(*self.pending)
            self.s.SDL_RenderFillRects(self.renderer,rects,len(rects))
            self.pending.clear()
        batch=getattr(self,'ui_batch',None)
        if batch is not None:batch.flush()
    def discard_pending(self):
        self.pending.clear()
        batch=getattr(self,'ui_batch',None)
        if batch is not None:batch.discard()
    def clear(self):
        self.flush();self.color(self.palette['background']);self.s.SDL_RenderClear(self.renderer)
    def rect(self,x,y,w,h,color):
        batch=getattr(self,'ui_batch',None)
        if batch is not None:
            x,y,w,h=int(x),int(y),int(w),int(h);color=tuple(color)
            if w>0 and h>0:
                if batch.add_rect(x,y,w,h,color):return
            else:
                # SDL versions differ on degenerate rectangles. Preserve
                # that backend's existing path rather than inventing pixels.
                self.flush()
        if color!=self.pending_color:self.flush();self.pending_color=color
        self.pending.append(Rect(int(x),int(y),int(w),int(h)))
    def alpha_rect(self,x,y,w,h,color,alpha):
        self.flush();self.s.SDL_SetRenderDrawBlendMode(self.renderer,1)
        self.color(color,alpha)
        rect=Rect(int(x),int(y),int(w),int(h))
        self.s.SDL_RenderFillRect(self.renderer,C.byref(rect))
        self.s.SDL_SetRenderDrawBlendMode(self.renderer,0)
    def line(self,points,color):
        if len(points)<2:return
        self.flush()
        self.color(color)
        pts=line_points(tuple(points))
        self.s.SDL_RenderDrawLines(self.renderer,pts,len(points))
    def native_line(self,points,count,color):
        if count<2:return
        self.flush();self.color(color)
        self.s.SDL_RenderDrawLines(self.renderer,points,count)
    def native_rects(self,rects,count,color):
        if count<1:return
        self.flush();self.color(color)
        self.s.SDL_RenderFillRects(self.renderer,rects,count)
    def fast_stable_scope(self,audio,grid,left,top,width,height,gain,color,vertical=False):
        vertices,count=audio.stable_scope_vertices(grid,left,top,width,height,gain,color,vertical)
        self.colored_vertices(vertices,count)
    def fast_mono_scope(self,audio,peaks,left,top,width,height,gain,color,vertical=False):
        rects,count=audio.mono_scope_rects(peaks,left,top,width,height,gain,vertical)
        self.native_rects(C.cast(rects,C.POINTER(Rect)),count,color)
    def fast_simple_scope(self,audio,peaks,left,top,width,height,gain,color,vertical=False):
        if not hasattr(audio,'scope_solid'):
            from monitors import simple_waveform
            return simple_waveform(self,peaks,left,top,width,height,gain,color,vertical)
        rects,count=audio.scope_solid(peaks,left,top,width,height,gain,vertical)
        self.native_rects(C.cast(rects,C.POINTER(Rect)),count,color)
    def fast_scope(self,audio,peaks,channel,left,baseline,gain,minimum,maximum,color,vertical=False):
        if not hasattr(audio,'scope_rects'):return self.scope(audio,peaks,channel,left,baseline,gain,minimum,maximum,color,vertical)
        rects,count=audio.scope_rects(peaks,channel,left,baseline,gain,minimum,maximum,vertical)
        self.native_rects(C.cast(rects,C.POINTER(Rect)),count,color)
    def scope(self,audio,peaks,channel,left,baseline,gain,minimum,maximum,color,vertical=False):
        points=audio.scope_points(peaks,channel,left,baseline,gain,minimum,maximum,vertical)
        self.native_line(C.cast(points,C.POINTER(Point)),len(peaks)//2,color)
    def text(self,x,y,text,color=TEXT,scale=2):
        for label,ink in text_spans(str(text).upper(),tuple(color),getattr(self,'deck_colors',None)):
            self.text_run(x,y,label,ink,scale);x+=len(label)*6*scale
    def text_run(self,x,y,text,color,scale):
        batch=getattr(self,'ui_batch',None)
        if batch is not None:
            vertices=text_vertices(int(x),int(y),str(text).upper(),scale,color)
            if batch.add(vertices,('text_run',(x,y,text,color,scale))):return
        self.flush()
        if self.geometry_text:
            vertices=text_vertices(int(x),int(y),str(text).upper(),scale,color)
            if self.geometry_text(self.renderer,self.font_texture,vertices,len(vertices),None,0)==0:return
            self.geometry_text=None
        self.s.SDL_SetTextureColorMod(self.font_texture,*color)
        for source,target in text_quads(int(x),int(y),str(text).upper(),scale):
            self.s.SDL_RenderCopy(self.renderer,self.font_texture,C.byref(source),C.byref(target))
    def grid(self):
        for x in range(32,833,80):self.line([(x,88),(x,440)],self.palette['grid'])
        for y in range(88,441,44):self.line([(32,y),(832,y)],self.palette['grid'])
    def events(self):
        self.keys=[]
        event=C.create_string_buffer(64)
        while self.s.SDL_PollEvent(event):
            kind=C.c_uint32.from_buffer(event).value
            if kind==0x100:return False
            if kind==0x300 and C.c_int32.from_buffer(event,20).value==27:return False
            if kind==0x300:self.keys.append(C.c_int32.from_buffer(event,20).value)
        return True
    def screenshot(self,path):
        self.flush()
        # RGB888 in native 32-bit words. Write a portable RGB PPM artifact.
        pixels=(C.c_uint32*(1024*600))()
        if self.s.SDL_RenderReadPixels(self.renderer,None,0x16161804,pixels,4096):
            raise RuntimeError(self.s.SDL_GetError().decode())
        packed=C.string_at(pixels,C.sizeof(pixels));rgb=bytearray(1024*600*3)
        offsets=(2,1,0) if sys.byteorder=='little' else (1,2,3)
        for channel,offset in enumerate(offsets):rgb[channel::3]=packed[offset::4]
        temporary=path.with_suffix('.tmp')
        with open(temporary,'wb') as out:
            out.write(b'P6\n1024 600\n255\n');out.write(rgb)
        temporary.replace(path)
    def present(self):self.flush();self.s.SDL_RenderPresent(self.renderer)
    def close(self):
        gpu=getattr(getattr(self,'pressings',None),'gpu',None)
        if gpu is not None:gpu.close()
        self.discard_pending()
        self.s.SDL_DestroyTexture(self.font_texture)
        for texture in self.textures:self.s.SDL_DestroyTexture(texture)
        self.s.SDL_DestroyRenderer(self.renderer);self.s.SDL_DestroyWindow(self.window);self.s.SDL_Quit()
