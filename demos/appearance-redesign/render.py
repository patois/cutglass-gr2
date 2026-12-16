#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Render the candidate through SDL's actual native textured triangle path.

No audio devices, input feeds, preferences or production source are touched.
The HTTP review server renders exact requested frames, with a bounded cache.
"""
import argparse
import ctypes as C
import ctypes.util
from functools import lru_cache
import io
import json
import math
import os
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'))
from audio import Audio
from display import Display
from artwork import chassis_letters,centered_lettering,silver_wordmark
from palette import THEMES,PALETTES,NOIR_CHASSIS
from labels import PRESSINGS,label_pixels
from theme_art import ART_THEMES,ART_STYLES
from theme_layouts import layout
from deck_scene import BASE
from geometry import Geometry


def controls(theme,deck):
    if theme in ART_THEMES:
        pair=[layout(theme,i) for i in (0,1)]
        ys=[sum(p['buttons'][n][1] for p in pair)/2 for n in (0,1)]
    else:ys=[-72.,-17.]
    h=38. if theme in ('SUGAR','RISOGRAPH','ORBITAL') else 34. if theme not in ('ARCADE','8BIT') else 36.
    return tuple((176.,y,78.,h) for y in ys)


def material_key(theme,deck,n):
    if theme=='BAUHAUS':return 'BAUHAUS-BLUE' if n else 'BAUHAUS-RED'
    if theme=='ARCADE':return 'ARCADE-B' if deck else 'ARCADE-A'
    return theme if theme in ('NOIR','DUB','RISOGRAPH','ORBITAL','INDUSTRIAL','SUGAR','8BIT') else 'SILVER'


def array_image(pixels,size):
    return Image.frombytes('RGBA',size,C.string_at(pixels,C.sizeof(pixels)),'raw','BGRA')


def image_array(image):
    data=image.convert('RGBA').tobytes('raw','BGRA');return (C.c_uint32*(len(data)//4)).from_buffer_copy(data)


class Renderer:
    def __init__(self,assets,cache,library):
        self.assets=assets;self.cache=cache
        os.environ['GR2_SDL_LIBRARY']=os.environ.get('GR2_SDL_LIBRARY') or ctypes.util.find_library('SDL2-2.0') or ('/opt/homebrew/lib/libSDL2-2.0.dylib' if sys.platform=='darwin' else 'libSDL2-2.0.so.0')
        os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_RENDER_DRIVER']='software'
        self.d=Display();self.a=Audio.__new__(Audio);self.a.lib=C.CDLL(str(library.resolve()))
        self.d.audio=self.a;self.a.prepare_theme_chassis();self.a.prepare_reference_surface()
        self.fn=self.a.lib.design_surface;self.fn.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*6+[C.c_int]*4;self.fn.restype=C.c_int
        self.a.lib.design_prepare.restype=C.c_int;assert self.a.lib.design_prepare()
        self.a.lib.design_cache_bytes.restype=C.c_size_t
        self.buffer=C.create_string_buffer(13854*20)
        self.master=self.a.metal_artwork();self.theme=None;self.textures={};self.frames=0
        self.stats=dict(native_lighting_cache_bytes=self.a.lib.design_cache_bytes(),performance_surface_vertices=5214,full_surface_vertices=13854,surface_draw_calls_per_deck=1,audio_opened=False)

    def upload(self,image,pixel=False):return self.d.texture(*image.size,image_array(image),linear=not pixel)

    def load(self,theme):
        if theme==self.theme:return
        for texture in self.textures.values():self.d.drop_texture(texture)
        self.textures={};self.theme=theme
        os.environ['CUTGLASS_THEME_ART_PATH']=str(self.cache)
        pixel=theme in ('ARCADE','8BIT')
        from theme_art import load
        for deck in (0,1):
            record=layout(theme,deck);box=record['box'] if record else BASE
            if record:skin=array_image(load(theme,'skin'+('-b' if deck else '')),(1024,600))
            else:
                p=(C.c_uint32*(1024*600)).from_buffer_copy(self.master) if theme=='SILVER' else self.a.chassis_palette(self.master,PALETTES[theme]['panel'])
                if theme=='NOIR':p=self.a.chassis_finish(self.master,NOIR_CHASSIS['color'],NOIR_CHASSIS['finish'])
                self.a.pitch_track(p,theme in ('SILVER','PAPER'));p=chassis_letters(p,theme);skin=array_image(p,(1024,600))
            # Cached illustrated skins are prepared underlays except 8BIT; remove
            # its old assembly (and the original caps) before fitting new faces.
            if not record or theme=='8BIT':
                skin=self.clean_old_caps(skin,record,box)
            elif theme=='ARCADE':
                skin=self.clean_pixel_mounts(skin,record,box)
            # Both full faces use the existing unused chassis hole, sharing its
            # batch. Complete sprites have registered bounds; no alpha fitting.
            spec=[];bx,by,bw,bh=box
            for n,rect in enumerate(controls(theme,deck)):
                key=material_key(theme,deck,n);spec.extend(rect)
                for down in (0,1):
                    face=Image.open(self.assets/f'{key.lower()}-{"rev" if n else "fwd"}-{down}.png').convert('RGBA')
                    if theme=='8BIT' and deck:
                        # Deck 2 remains its own blue resin. Transform the complete
                        # generated ruby material; its cream print stays cream.
                        data=np.asarray(face).copy();rgb=data[:,:,:3].astype(float)
                        colored=(rgb[:,:,0]>rgb[:,:,1]*1.3)&(rgb[:,:,0]>rgb[:,:,2]*1.05)
                        v=rgb[colored].copy();rgb[colored]=np.column_stack((v[:,0]*.15+v[:,1]*.15,v[:,0]*.32+v[:,1]*.35,v[:,0]*.95+v[:,2]*.05));data[:,:,:3]=np.uint8(rgb);face=Image.fromarray(data)
                    face=face.resize((112,56),Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS)
                    px,py=400+down*120,220+n*64
                    # Blend translucent external shadow with this scheme's own
                    # underlay, sampled at the exact proposed world rectangle.
                    x,y,w,h=rect
                    crop=skin.crop((round((x-bx)*1024/bw),round((y-by)*600/bh),round((x+w-bx)*1024/bw),round((y+h-by)*600/bh))).resize((112,56))
                    crop.alpha_composite(face);skin.paste(crop,(px,py))
                    spec.extend(((px+.5)/1024,(py+.5)/600,(px+111.5)/1024,(py+55.5)/600))
            self.a.prepare_theme_controls(theme,deck,spec)
            self.textures['skin',deck]=self.upload(skin,pixel)
            self.textures['material',deck]=self.upload(Image.open(self.assets/f'{theme.lower()}-{deck+1}-material.png'),pixel)
            p=label_pixels(theme,deck)
            if theme not in ART_THEMES:
                paper,ink,ornament=PRESSINGS[theme][:3]
                centered_lettering(p,216,216,43,PRESSINGS[theme][4][deck],ink)
                if theme=='SILVER':silver_wordmark(p)
                elif theme=='NOIR':silver_wordmark(p,color=ink,stroke=.38)
                else:centered_lettering(p,216,216,65,'CUTGLASS',ink,2)
                centered_lettering(p,216,216,142,theme+' / '+('B' if deck else 'A'),ink)
                centered_lettering(p,216,216,159,'DECK '+str(deck+1),ink)
            self.textures['label',deck]=self.upload(array_image(p,(216,216)),pixel)
            if record:self.textures['thumb',deck]=self.upload(array_image(load(theme,'thumb'+('-b' if deck else '')),(128,64)),pixel)
        self.stats['active_texture_bytes']=sum(w*h*4 for texture,(w,h) in self.d.texture_sizes.items() if texture in self.textures.values())

    def clean_pixel_mounts(self,skin,record,box):
        # The source skin retains oversized old flat backplates. Continue the
        # adjacent painted chassis through that retired hardware column before
        # fitting the complete stepped assembly, rather than hiding a backplate
        # with a dim rectangle. Its row-sampled paint/gradient is source artwork.
        a=np.asarray(skin).copy();original=a.copy();bx,by,bw,bh=box
        old=record['buttons'];left=min(p[0] for p in old)-9;right=max(p[0]+p[2] for p in old)+12
        top=min(p[1] for p in old)-10;bottom=max(p[1]+p[3] for p in old)+11
        l=round((left-bx)*1024/bw);r=min(1020,round((right-bx)*1024/bw))
        t=round((top-by)*600/bh);b=round((bottom-by)*600/bh)
        for yy in range(t,b):
            paint=original[yy,min(1023,r+2),:3].astype(float)
            for xx in range(l,r):
                blend=min(1.,(xx-l)/5,(r-1-xx)/5,(yy-t)/5,(b-1-yy)/5)
                a[yy,xx,:3]=np.uint8(original[yy,xx,:3]*(1-blend)+paint*blend)
        return Image.fromarray(a)

    def clean_old_caps(self,skin,record,box):
        a=np.asarray(skin).copy();bx,by,bw,bh=box
        old=record['buttons'] if record else ((184,-70,62,45),(184,-15,62,45))
        for x,y,w,h in old:
            l=max(0,round((x-bx-4)*1024/bw));r=min(1024,round((x+w-bx+5)*1024/bw));t=round((y-by-4)*600/bh);b=round((y+h-by+5)*600/bh)
            # Horizontal brushed/enamel continuation from both quiet edges;
            # this repairs only the retired assembly, not its surrounding art.
            for yy in range(t,b):
                left=a[yy,l-2,:3].astype(float);right=a[yy,min(1023,r+2),:3].astype(float)
                for xx in range(l,r):
                    f=(xx-l)/max(1,r-l-1);a[yy,xx,:3]=np.uint8(left*(1-f)+right*f)
        return Image.fromarray(a)

    def geometry(self,theme,deck,size,view,zoom,monitor):
        g=Geometry(size=size);g.art_theme=theme;g.art_index=deck
        box=(layout(theme,deck) or {'box':BASE})['box'];bx,by,bw,bh=box
        if view=='detail':
            scale=2.2;target=(512,300);anchor=(190,-35)
        else:
            width=512 if view=='combined' else 1024
            height=440 if monitor in ('HORIZONTAL L/R','HORIZONTAL STACKED') else 515
            if monitor.startswith('VERTICAL'):width-=60 if view=='combined' else 120
            scale=min((width-28)/bw,(height-28)/bh)*zoom
            target=((256+512*deck) if view=='combined' else 512,310)
            anchor=(bx+bw/2,by+bh/2)
        g.overview_zoom=scale/math.sqrt(g.px*g.py)
        current=g.overview_project(*anchor)
        g.pan_x+=(target[0]-current[0])/(g.px*g.overview_zoom);g.pan_y+=(target[1]-current[1])/(g.py*g.overview_zoom)
        return g

    def frame(self,theme='SILVER',angle=0.,full=0,black=0,size=12,held=0,view='combined',deck=0,zoom=1.,monitor='OFF'):
        self.load(theme);d=self.d;d.palette['background']=(15,17,21);d.clear()
        for index in ((0,1) if view=='combined' else (deck,)):
            g=self.geometry(theme,index,size,view,zoom,monitor)
            clip=(index*512,34,512,566) if view=='combined' else (0,34,1024,566)
            with d.clip(clip):
                vertices,count=self.a.custom_chassis_vertices(g,theme,index,True,held)
                assert d.textured_vertices(self.textures['skin',index],vertices,count)
                cx,cy=g.overview_project(0,0)
                count=self.fn(self.buffer,13854,cx,cy,g.px*g.overview_zoom,g.py*g.overview_zoom,g.radius,float(angle),THEMES.index(theme),index,int(full),int(black))
                assert count>30 and d.textured_vertices(self.textures['material',index],self.buffer,count)
                vertices,count=(self.a.pixel_strobe_vertices if theme in ('8BIT','ARCADE') else self.a.strobe_vertices)(g,float(angle),600,True)
                d.colored_vertices(vertices,count)
                record=layout(theme,index);r=min(record['label_world'] if record else 50,g.radius*.5)*108/104
                co,si=math.cos(angle),math.sin(angle)
                points=[g.overview_project(x*co-y*si,x*si+y*co) for x,y in ((-r,-r),(r,-r),(r,r),(-r,r))]
                assert d.textured_quad(self.textures['label',index],points)
                if record:
                    tx,ty,tw,th=record['thumb'];sx,sy,sw,sh=record['slot'];center=sy+sh/2
                    x,y=g.overview_project(tx,center-th/2);right,bottom=g.overview_project(tx+tw,center+th/2)
                    d.blit(self.textures['thumb',index],x,y,right-x,bottom-y)
                else:
                    for dx,dy,w,h,color in ((212,103,18,11,(57,65,65)),(213,104,16,9,(202,207,203)),(213,111,16,2,(139,149,146)),(213,104,16,1,(241,244,237)),(220,105,2,6,(105,117,112))):
                        x,y=g.overview_project(dx,dy);right,bottom=g.overview_project(dx+w,dy+h)
                        d.rect(x,y,right-x,bottom-y,color)
                self.pitch_labels(theme,g,record)
        d.rect(0,0,1024,33,(15,17,21));d.text(14,11,theme+' / '+('FULL' if full else 'PERFORMANCE')+(' / BLACK' if black else ''),(225,222,212),1)
        self.draw_monitors(monitor)
        d.flush();raw=(C.c_uint32*(1024*600))()
        if d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,raw,4096):raise RuntimeError(d.s.SDL_GetError().decode())
        image=Image.frombytes('RGB',(1024,600),C.string_at(raw,C.sizeof(raw)),'raw','BGRX')
        self.frames+=1;return image

    def pitch_labels(self,theme,g,record):
        # Same dynamic markings/positions as PhysicalArtwork.draw at zero pitch.
        # Source underlays intentionally omit those numerals; retain context.
        d=self.d;project=g.overview_project;pixel=theme in ('ARCADE','8BIT')
        ink=ART_STYLES[theme][0] if theme in ART_THEMES else (40,48,47) if theme=='SILVER' else PALETTES[theme]['text']
        if theme in ART_THEMES and abs(project(60,0)[0]-project(0,0)[0])<36:return
        scale=max(1,round(abs(project(0,4.2)[1]-project(0,0)[1])/7))
        if theme in ART_THEMES:scale=max(1.25,min(1.6,abs(project(60,0)[0]-project(0,0)[0])/42))
        if theme=='8BIT':scale=max(1,round(scale))
        if record:
            sx,sy,sw,sh=record['slot'];th=record['thumb'][3];xw=sx-10
            for text,wy in (('+8',sy+th/2),('0',sy+sh/2),('-8',sy+sh-th/2)):
                x,y=project(xw,wy);d.text(x-len(text)*3*scale,y-3.5*scale,text,ink,scale)
            if theme not in ('SUGAR','8BIT'):
                x,y=project(sx-26,sy-19);d.text(x,y,'+0.00%',ink,scale)
            if pixel and theme!='8BIT':
                small=max(1,min(1.25,scale*.8))
                for text,wy in (('RANGE 8%',sy+sh+7),('TARGET +0.00%',sy+sh+18)):
                    x,y=project(sx+sw/2,wy);d.text(x-len(text)*3*small,y,text,ink,small)
        else:
            for text,wy in (('+8',82),('0',108),('-8',134)):
                x,y=project(201,wy);d.text(x-len(text)*3*scale,y-3.5*scale,text,ink,scale)
            x,y=project(193,62);d.text(x,y,'+0.00%',ink,scale)

    def draw_monitors(self,monitor):
        d=self.d
        if monitor in ('HORIZONTAL L/R','HORIZONTAL STACKED'):
            rects=((0,509,512,66),(512,509,512,66)) if monitor=='HORIZONTAL L/R' else ((264,497,496,38),(264,535,496,38))
        elif monitor.startswith('VERTICAL'):
            rects=((0,34,60,540),(60,34,60,540)) if monitor=='VERTICAL LEFT' else ((904,34,60,540),(964,34,60,540)) if monitor=='VERTICAL RIGHT' else ((0,34,60,540),(964,34,60,540))
        else:return
        for i,(x,y,w,h) in enumerate(rects):
            color=(141,199,177) if i==0 else (224,172,119)
            d.alpha_rect(x,y,w,h,(12,19,21),200)
            # Explicitly illustrative quiet monitor guide; no synthetic audio
            # or physical behavior is implied by these visual layout overlays.
            d.line([(x+3,y+h/2),(x+w-3,y+h/2)],color)

    def close(self):self.d.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'build/appearance-prototype');p.add_argument('--gallery',action='store_true');p.add_argument('--port',type=int,default=8772)
    a=p.parse_args();renderer=Renderer(a.root/'assets',a.root/'theme-art',a.root/'lighting.dylib')
    if a.gallery:
        gallery=a.root/'review';gallery.mkdir(exist_ok=True)
        for theme in THEMES:
            renderer.frame(theme).save(gallery/(theme.lower()+'.png'))
            renderer.frame(theme,held=3).save(gallery/(theme.lower()+'-held.png'))
            for deck in (0,1):
                pair=Image.new('RGB',(2048,600))
                for down in (0,1):pair.paste(renderer.frame(theme,held=3 if down else 0,view='detail',deck=deck),(down*1024,0))
                pair.save(gallery/f'{theme.lower()}-{deck+1}-buttons.png')
            print(theme,flush=True)
        (gallery/'render-cost.json').write_text(json.dumps(renderer.stats,indent=2)+'\n');renderer.close();return
    from http.server import BaseHTTPRequestHandler,HTTPServer
    from urllib.parse import urlparse,parse_qs
    @lru_cache(maxsize=24)
    def frame(query):
        q={k:v[0] for k,v in parse_qs(query).items()};allowed={'theme','angle','full','black','size','held','view','deck','zoom','monitor'}
        if q.keys()-allowed:raise ValueError('Unknown frame argument')
        for name in ('full','black','size','held','deck'):
            if name in q:q[name]=int(q[name])
        for name in ('angle','zoom'):
            if name in q:q[name]=float(q[name])
        if q.get('full',0) not in (0,1) or q.get('black',0) not in (0,1) or q.get('held',0) not in (0,1,2,3):raise ValueError('Invalid state')
        if q.get('theme','SILVER') not in THEMES or q.get('size',12) not in (7,10,12) or q.get('view','combined') not in ('combined','single','detail') or q.get('deck',0) not in (0,1):raise ValueError('Invalid frame')
        if not math.isfinite(q.get('angle',0)) or not .1<=q.get('zoom',1)<=4:raise ValueError('Invalid camera')
        im=renderer.frame(**q);out=io.BytesIO();im.save(out,format='PNG');return out.getvalue()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            url=urlparse(self.path)
            try:
                if url.path=='/frame.png':data=frame(url.query);kind='image/png'
                elif url.path=='/stats.json':data=json.dumps(renderer.stats).encode();kind='application/json'
                elif url.path in ('/','/index.html'):data=Path(__file__).with_name('index.html').read_bytes();kind='text/html'
                elif url.path.startswith('/studies/'):
                    name=url.path.split('/')[-1]
                    if name not in ('held-controls-v2.png','held-controls-originals-v2.png'):raise ValueError('Unknown study')
                    data=(ROOT/'demos/theme-concepts'/name).read_bytes();kind='image/png'
                elif url.path.startswith('/review/'):
                    name=url.path.split('/')[-1]
                    if not name.endswith('.png') or '..' in name:raise ValueError('Invalid image')
                    data=(a.root/'review'/name).read_bytes();kind='image/png'
                else:raise ValueError('Unknown path')
                self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            except (ValueError,FileNotFoundError) as e:self.send_error(400,str(e))
    print(f'Isolated actual-renderer prototype: http://127.0.0.1:{a.port}',flush=True)
    try:HTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
    except KeyboardInterrupt:pass
    finally:renderer.close()
if __name__=='__main__':main()
