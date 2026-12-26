# SPDX-License-Identifier: MIT
"""Default SDL surface pixels; no audio, input or hardware-performance claims."""
import ctypes as C
import math
import os
from pathlib import Path
import sys
from unittest.mock import patch


def check_group_errors(d):
    # Simulate SDL rejecting each layer. Never replay a translucent layer
    # already queued, and restore the blend mode even on geometry failure.
    from display import Vertex
    p=C.c_void_p
    vertices=(Vertex*12)()
    base=C.addressof(vertices)
    calls=[]
    @C.CFUNCTYPE(C.c_int,p,p,p,C.c_int,p,C.c_int)
    def draw(renderer,texture,buffer,count,indices,length):
        calls.append((texture,buffer,count))
        return -1 if len(calls)==fail else 0
    @C.CFUNCTYPE(C.c_int,p,C.c_int)
    def blend(renderer,mode):
        calls.append(mode)
        return 0
    from display import Point
    @C.CFUNCTYPE(C.c_int,p,C.POINTER(Point),C.c_int)
    def lines(renderer,points,count):
        calls.append(tuple((points[i].x,points[i].y) for i in range(count)))
        return -1 if len(calls)==fail else 0
    ring=((1,2),(3,4),(1,2))
    arc=(Point*2)(Point(5,6),Point(7,8))
    groups=[ring,((5,6),(7,8)),((-10,20),(31,-45),(-10,20))]
    assert d.single_guide
    with patch.object(d.s,'SDL_RenderDrawLines',lines):
        for fail in range(1,5):
            calls.clear()
            d.single_guide(ring,arc,(-10.8,20.2),31.9,-45.1,(200,210,220))
            assert calls==groups[:fail]+groups[fail-1:],(fail,calls)
    expected=[(10,base,12),(11,base,6),(12,base+6*C.sizeof(Vertex),6)]
    for fail in range(1,5):
        calls.clear()
        assert d.record_layers(draw,None,10,vertices,12,11,12,vertices)==(fail==4)
        assert calls==expected[:fail]
    for fail in (2,3):
        calls.clear()
        assert d._colored(draw,blend,None,vertices,12)==(fail==3)
        assert calls==[1,(None,base,12),0]


def guide_pixels(d,g):
    from types import SimpleNamespace
    from record_angle import draw_guide
    fingers={}
    c=SimpleNamespace(scratch_guide=True,locked_radius_mm=None,contacts=fingers)
    def paint():
        d.clear()
        draw_guide(d,c,g,(150,200,150))
        d.flush()
        raw=(C.c_uint32*(1024*600))()
        assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
        return bytes(raw)
    for count,lock in ((1,None),(1,62.75),(2,62.75),(5,None)):
        c.locked_radius_mm=lock
        for i in range(count):
            fingers[i]=('disk',SimpleNamespace(suspended=i==2),*g.overview_project(110*math.cos(i),110*math.sin(i)))
        native=paint()
        assert len(set(memoryview(native).cast('I')))>1
        with patch.object(d,'contact_arc',None),patch.object(d,'single_guide',None):
            assert native==paint(),(g.size,count,lock)


def strobe_pixels(d):
    from geometry import Geometry
    from lamp_light import strobes
    for pixel,theme in enumerate(('SILVER','ARCADE')):
        for zoom in (.18,.29,.45):
            g=Geometry(overview_zoom=zoom,pan_x=26)
            for left in (0,512):
                def paint(limited):
                    d.clear()
                    region=(left,34,512,566)
                    with d.clip(region):
                        # Keep the actual SDL scissor for both reference and
                        # clipped batches. Change only the CPU visibility hint.
                        with patch.object(d,'clip_region',region if limited else None):
                            vertices,n=strobes(d,g,-.713,600,theme+'/1',pixel)
                        d.colored_vertices(vertices,n)
                    d.flush()
                    raw=(C.c_uint32*(1024*600))()
                    assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
                    return n,bytes(raw)
                full,expected=paint(False)
                count,result=paint(True)
                assert 0<count<full and result==expected,(pixel,zoom,left,count,full)
                assert paint(False)==(full,expected)

def main(runtime):
    sys.path.insert(0,str(runtime))
    os.environ['CUTGLASS_THEME_ART_PATH']=str(runtime/'theme-art')
    from performance_batch import PerformanceDisplay
    from audio import Audio
    from artwork import PhysicalArtwork
    from geometry import Geometry
    from palette import THEMES
    from labels import vinyl_color
    from vinyl_colors import VINYL_COLORS
    d=PerformanceDisplay()
    try:
        accelerated=d.renderer_info['name']!='software'
        assert bool(d.record_layers)==bool(d._colored)==accelerated
        if accelerated:check_group_errors(d)
        a=Audio.__new__(Audio);a.lib=C.CDLL(str(runtime/'libcutglass.so'));d.audio=a
        for name,args in (('deck_metal',[C.c_void_p,C.c_int,C.c_int]),('deck_artwork',[C.c_void_p]+[C.c_int]*3+[C.c_double]*5),('deck_vinyl',[C.c_void_p,C.c_int,C.c_double])):
            fn=getattr(a.lib,name);fn.argtypes=args;fn.restype=None
        from record_angle import prepare_guide,_arc
        prepare_guide(d)
        for cx,cy,sx,sy in ((512.,300.,1.,1.),(-86.5,92.,1.37,.91),(268.,-35.,.87,1.3)):
            for radius in (4.,62.75,87.3,125.4,150.8,182.):
                for i in range(-96,97):
                    angle=i*math.pi/48
                    native=d.contact_arc(cx,cy,sx,sy,radius,angle)
                    assert bytes(native)==bytes(_arc(cx,cy,sx,sy,radius,angle,True))
        assert d.contact_arc.cache_info().currsize==8
        art=PhysicalArtwork(d,Geometry())
        assert d.pressings.shared and d.shared_support_native and not hasattr(d.pressings,'gpu')
        from scratch_markers import draw_scratch_markers,MARKER_POSITIONS,MARKER_STYLES
        assert d.sticker_quads and d.record_quads
        before=bytes(d.marker_vertices)
        for capacity,count in ((47,8),(48,0),(48,9)):
            assert d.sticker_quads(d.marker_vertices,capacity,count,*([1.]*12))==0
            assert bytes(d.marker_vertices)==before
        # Compare actual packed atlas vertices before rasterization, including
        # both triangles' shared corners, alpha, phase, scale and texture UVs.
        batches=[]
        def collect(texture,buffer,count):
            assert texture==d.marker_texture and count<=48
            batches.append(bytes(buffer)[:count*20])
            return True
        with patch.object(d,'textured_vertices',side_effect=collect):
            for size in (7,10,12):
                g=Geometry(size=size,overview_zoom=.65,pan_x=12.4,pan_y=-5.7)
                for style in MARKER_STYLES:
                    for position in MARKER_POSITIONS:
                        for count in range(1,9):
                            for angle in (-1.426,0.,.713,math.pi/2,math.tau):
                                batches.clear()
                                draw_scratch_markers(d,g,angle,count,style,position=position)
                                with patch.object(d,'sticker_quads',None):
                                    draw_scratch_markers(d,g,angle,count,style,position=position)
                                assert len(batches)==2 and len(batches[0])==count*120
                                assert batches[0]==batches[1],(size,style,position,count,angle)
        target=d.s.SDL_CreateTexture(d.renderer,0x16362004,2,1024,600)
        assert target
        cases=0
        def image(g,label,angle,black=False,full=False):
            d.profile.update(surface_prepare_ms=0,surface_submit_ms=0)
            d.palette['background']=(32,49,61);d.clear()
            d.pressings.draw(g,label,angle,black,full)
            # Commands after the surface must retain SDL clip/target state.
            with d.clip((17,43,971,519)):d.rect(34,70,23,19,(170,30,90))
            d.flush();raw=(C.c_uint32*(1024*600))()
            assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
            return raw
        with patch('techno_art.time.monotonic',return_value=12.5):
            for render_target in (None,target):
                assert d.s.SDL_SetRenderTarget(d.renderer,render_target)==0
                strobe_pixels(d)
                for size in (7,10,12):
                    guide_pixels(d,Geometry(size=size,overview_zoom=.24,pan_x=-86.5,pan_y=-20))
                for side in (1,2):
                    for size,angle in ((7,-1.426),(10,0.),(12,.713)):
                        g=Geometry(size=size,overview_zoom=.65)
                        reference=image(g,f'TECHNO/{side}',angle)
                        # A distinct legacy light must change actual groove pixels.
                        with patch.object(d,'saver_studio',d.saver_reflection):
                            old=image(g,f'TECHNO/{side}',angle)
                        cx,cy=g.overview_project(0,0);zoom=g.actual_zoom(0)
                        mask=[]
                        for y in range(600):
                            for x in range(1024):
                                r=math.hypot((x+.5-cx)/(g.px*zoom*g.radius),(y+.5-cy)/(g.py*zoom*g.radius))
                                if .44<r<.94:mask.append(y*1024+x)
                        assert len(mask)>1000
                        assert any(reference[i]!=old[i] for i in mask)
                        for theme in THEMES:
                            first=image(g,f'{theme}/{side}',angle)
                            # Compare both the support and two-layer quad with
                            # the scalar reference on the same renderer and target.
                            with patch.object(d,'record_quads',None),patch.object(d,'shared_support_native',None):
                                quality=image(g,f'{theme}/{side}',angle,False,True)
                            assert bytes(first)==bytes(quality),(theme,side,size,'quality changed the shared material')
                            second=image(g,f'{theme}/{side}',angle,True,True)
                            # BLACK retains the exact TECHNO groove pixels. Color
                            # uses the same structure with the original palette.
                            assert all(second[i]==reference[i] for i in mask),(theme,side,size,'black override')
                            tint=VINYL_COLORS[vinyl_color(theme,side-1)]
                            if tint is None:
                                assert bytes(first)==bytes(second),(theme,side,size,'original black')
                            else:
                                assert sum(first[i]!=second[i] for i in mask)>len(mask)*.9,(theme,side,size,'missing color')
                                means=[sum((first[i]>>shift)&255 for i in mask)/len(mask) for shift in (16,8,0)]
                                assert means.index(max(means))==tint.index(max(tint)),(theme,side,size,means,tint)
                            cases+=1
                # Exercise full chassis, separate labels, strobes and marker draws.
                for theme in THEMES:
                    for side in (1,2):
                        for size in (7,10,12):
                            d.profile.update(surface_prepare_ms=0,surface_submit_ms=0)
                            def assembly():
                                d.clear()
                                with d.clip((17,43,971,519)):
                                    art.draw(d,Geometry(size=size,overview_zoom=.65),-.713,.4,overview=True,base=True,
                                             label=f'{theme}/{side}',vinyl_color=vinyl_color(theme,side-1),visual_quality='FULL')
                                d.flush()
                                if accelerated:
                                    raw=(C.c_uint32*(1024*600))()
                                    assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
                                    return bytes(raw)
                            result=assembly()
                            if accelerated:
                                with patch.object(d,'_colored',None),patch.object(d,'record_layers',None):
                                    assert result==assembly(),(theme,side,size,'grouped draw differs')
                            cases+=1
            d.s.SDL_SetRenderTarget(d.renderer,None);d.s.SDL_DestroyTexture(target)
        print(f'PASS: {cases} shared-vinyl pixel/full-assembly cases on {d.renderer_info["name"]}; exact BLACK annulus, original palette colors, shared modes, both targets, sizes, sides and all schemes.',flush=True)
    finally:d.close()

if __name__=='__main__':main(Path(sys.argv[1]).resolve())
