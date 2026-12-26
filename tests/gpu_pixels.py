# SPDX-License-Identifier: MIT
"""CPU/GPU render-target comparisons. Software checks imply no hardware FPS."""
import ctypes as C
import json
import os
from pathlib import Path
import sys


def compare(d,cases=None,*,target_texture=True):
    p=d.pressings;gpu=getattr(p,'gpu',None)
    if gpu is None:raise RuntimeError('GPU path unavailable: '+str(d.renderer_info.get('gpu_vinyl')))
    function=gpu.lib.cg_gpu_compare
    function.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p];function.restype=None
    from geometry import Geometry
    rows=[];old_target=d.s.SDL_GetRenderTarget(d.renderer)
    target=d.s.SDL_CreateTexture(d.renderer,0x16362004,2,1024,600) if target_texture else None
    assert (target or not target_texture) and d.s.SDL_SetRenderTarget(d.renderer,target)==0
    left=(C.c_uint32*(1024*600))();right=(C.c_uint32*(1024*600))();stats=(C.c_ulonglong*4)()
    from palette import RETAINED_THEMES
    cases=cases or [(theme,side,full,size,angle,black) for theme in RETAINED_THEMES for side in (1,2) for full in (False,True) for size,angle,black in ((12,.713,False),(7,-1.426,True),(10,0.,False))]
    try:
        for theme,side,full,size,angle,black in cases:
            g=Geometry(size=size,overview_zoom=.65,pan_x=7.25,pan_y=-13.5)
            for enabled,raw in ((False,left),(True,right)):
                gpu.enabled=enabled;d.profile.update(surface_prepare_ms=0,surface_submit_ms=0,gpu_upload_ms=0)
                d.palette['background']=(32,49,61);d.clear()
                with d.clip((17,43,971,519)):
                    p.draw(g,theme+'/'+str(side),angle,black,full)
                    # SDL commands after raw GLES must retain target, clip,
                    # texture, attributes and blend state exactly.
                    d.rect(34,70,23,19,(170,30,90));d.text(49,87,'GPU / SDL',scale=2)
                d.flush();assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
            function(left,right,1024*600,stats)
            row=dict(target='texture' if target_texture else 'window',theme=theme,side=side,full=full,size=size,angle=angle,black=black,
                     changed_pixels=stats[0],large_pixels=stats[1],mean_channel_error=stats[2]/(1024*600*3),max_channel_error=stats[3])
            rows.append(row);print(json.dumps(row),flush=True)
    finally:
        gpu.enabled=True;d.flush();d.s.SDL_SetRenderTarget(d.renderer,old_target)
        if target:d.s.SDL_DestroyTexture(target)
    return rows


def check_paper_pixels(d):
    from artwork import draw_paper,record_quad
    from display import clipped_texture_polygon
    old=d.s.SDL_GetRenderTarget(d.renderer)
    target=d.s.SDL_CreateTexture(d.renderer,0x16362004,2,1024,600)
    assert target
    assert len(d.paper_vertices)==18
    cases=0
    try:
        for destination in (None,target):
            assert d.s.SDL_SetRenderTarget(d.renderer,destination)==0
            for side,x in ((1,0),(2,512)):
                clip=(x,0,512,600)
                texture=d.record_labels['SILVER/'+str(side)]
                for radius,dx,angle in ((84,0,.91),(120,230,-.6),(170,-210,2.4),(216,120,0.),(249,0,.7853981633974483)):
                    points=record_quad(lambda u,v:(x+256+dx+u,300+v),radius,angle)
                    if radius==249:assert len(clipped_texture_polygon(points,clip))==8
                    images=[]
                    for fast in (False,True):
                        d.clear()
                        with d.clip(clip):
                            ok=draw_paper(d,texture,points) if fast else d.textured_quad(texture,points)
                            assert ok
                        d.flush()
                        raw=(C.c_uint32*(1024*600))()
                        assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,raw,4096)==0
                        images.append(bytes(raw))
                    assert images[0]==images[1],(side,radius,dx,angle)
                    cases+=1
        print('PASS: GLES paper label pixels',cases)
    finally:
        d.flush();d.s.SDL_SetRenderTarget(d.renderer,old);d.s.SDL_DestroyTexture(target)


def check_guide_pixels(d):
    from types import SimpleNamespace
    from controls import Controls
    from cutglass import draw
    from menu_transition import MenuMotion,MenuPresentation,SETTINGS,FILES,GUIDE,guide_signature
    from control_guide import draw as draw_guide
    from palette import RETAINED_THEMES
    from session_controls import SessionControls
    audio=SimpleNamespace(set=lambda *args:None)
    pair=[Controls(audio,lambda _:None) for _ in range(2)]
    SessionControls(pair,scene_view=2)
    presentation=MenuPresentation(d,MenuMotion(GUIDE))
    assert presentation.available and presentation.capture
    presentation.prepare_guide(pair[0])
    assert GUIDE in presentation.ready and not presentation.window_guide
    pixels=(C.c_uint32*(1024*600))()
    def frame(c,presenter):
        d.menu_presentation=presenter
        d.palette['background']=(0,0,0);d.clear()
        draw(d,c,SimpleNamespace(),0);d.flush()
        assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096)==0
        return bytes(pixels)
    def slide(c,partial):
        key=guide_signature(c)
        paint=lambda target:draw_guide(d,target)
        update=presentation._guide_update(c,key,paint,False) if partial else lambda:paint(c)
        assert presentation._paint(GUIDE,update)
        presentation.guide_key=key
        d.clear()
        assert presentation._copy(GUIDE)
        d.flush()
        assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096)==0
        return bytes(pixels)
    try:
        for i,theme in enumerate(RETAINED_THEMES):
            for side,c in enumerate(pair):
                c.view=0;c.help=True;c.theme=theme;c.guide_selected=('WIN','TOP1','RIGHT3','PLAY')[i%4]
                c.shift=bool(side);c.guide_live=bool(i%2);c.values['mix']=(i+1)/24
                plain=frame(c,None)
                assert frame(c,presentation)==plain,(theme,side,'paint')
                assert frame(c,presentation)==plain,(theme,side,'reuse')
                for selection,mix in (('REC',0.),('OP',1.),('FADER',.5)):
                    c.guide_selected=selection;c.shift=not c.shift;c.values['mix']=mix
                    plain=frame(c,None)
                    assert frame(c,presentation)==plain,(theme,side,selection,'update')
                    assert frame(c,presentation)==plain,(theme,side,selection,'reuse')
        assert d.renderer_info['guide_transition_cache_hits']==len(RETAINED_THEMES)*8
        assert d.renderer_info['guide_transition_cache_misses']==len(RETAINED_THEMES)*8
        for side,c in enumerate(pair):
            presentation.prepare_guide(c)
            for selection in ('TOP2','OP','BPM','RIGHT5','WIN'):
                c.guide_selected=selection;c.shift=not c.shift
                assert slide(c,True)==slide(c,False),(side,selection,'slide')
        from unittest.mock import patch
        from control_guide import knob
        def check_solid(view,ink):
            assert presentation._copy(view)
            d.flush()
            assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096)==0
            assert all(px&0xffffff==ink for px in pixels)
        storage=len(d.textures)
        for side,c in enumerate(pair):
            c.theme='SUGAR';c.guide_selected='WIN';c.guide_live=c.shift=False
            presentation.prepare_guide(c,unpublished=True)
            assert presentation.spare_key==guide_signature(c)
            if side:c.guide_selected='PLAY';c.values['mix']=.21
            plain=frame(c,None)
            with patch('control_guide.knob',wraps=knob) as paint:
                assert frame(c,presentation)==plain
                assert not paint.call_count
            assert presentation.window_guide and presentation.spare_key.shifted
            assert frame(c,presentation)==plain
            # Reopen while holding Shift, then release during the slide.
            c.shift=True
            with patch.object(presentation.motion,'snapshot',return_value=(GUIDE,((GUIDE,.25),),True,.75)):
                def paint(target):draw_guide(d,target)
                assert presentation.draw(c,paint,lambda _:d.clear(),guide_key=guide_signature)
                assert not presentation.window_guide and presentation.spare_key is not None
                c.shift=False
                assert presentation.draw(c,paint,lambda _:d.clear(),guide_key=guide_signature)
            with patch('control_guide.knob',wraps=knob) as paint:
                assert frame(c,presentation)==plain and not paint.call_count
        # Open each menu from the decks. Reuse the hidden target while
        # retaining both Guide images, including through menu reversals.
        for view,hidden,rgb,ink in ((FILES,SETTINGS,(10,40,130),0x0a2882),
                                   (SETTINGS,FILES,(183,14,9),0xb70e09)):
            c.view=view;c.help=False
            if hidden==FILES:presentation.files_key=('prior rows',)
            with patch.object(presentation.motion,'snapshot',
                              return_value=(view,((view,.5),(hidden,1.),(GUIDE,1.)),True,.5)):
                assert presentation.draw(c,lambda _:d.rect(0,0,1024,600,rgb),lambda _:d.clear())
            assert presentation.spare_slot==hidden and presentation.spare_key is not None
            assert presentation.files_key is None
            assert view in presentation.ready and hidden not in presentation.ready
            check_solid(view,ink)
            c.view=0;c.help=True;c.shift=True
            with patch.object(presentation.motion,'snapshot',return_value=(GUIDE,((GUIDE,.25),),True,.75)):
                assert presentation.draw(c,lambda target:draw_guide(d,target),lambda _:d.clear(),guide_key=guide_signature)
            c.shift=False
            with patch('control_guide.knob',wraps=knob) as paint:
                assert frame(c,presentation)==plain and not paint.call_count
        # With both menus visible the outgoing target must remain intact.
        presentation._reserve_menu(FILES,((SETTINGS,.25),(FILES,.5),(GUIDE,1.)))
        assert presentation.spare_slot==FILES
        presentation.files_key=('prior rows',)
        presentation.prepare_guide(c,unpublished=True)
        assert presentation.files_key is None
        assert presentation.spare_key is not None
        assert presentation._paint(FILES,lambda:d.rect(0,0,1024,600,(10,40,130)))
        assert presentation.spare_key is None
        assert frame(c,presentation)==frame(c,None)
        check_solid(SETTINGS,0xb70e09)
        check_solid(FILES,0x0a2882)
        assert len(d.textures)==storage
        print('PASS: GLES guide window and reused RGB on both decks across all palettes')
    finally:d.menu_presentation=None


def main(runtime):
    sys.path.insert(0,str(runtime))
    os.environ.setdefault('SDL_VIDEODRIVER','offscreen');os.environ.setdefault('SDL_RENDER_DRIVER','opengles2')
    os.environ['CUTGLASS_THEME_ART_PATH']=str(runtime/'theme-art')
    from display import Display
    from audio import Audio
    from artwork import PhysicalArtwork
    from geometry import Geometry
    d=Display()
    try:
        a=Audio.__new__(Audio);a.lib=C.CDLL(str(runtime/'libcutglass.so'));d.audio=a
        for name,args in (('deck_metal',[C.c_void_p,C.c_int,C.c_int]),('deck_artwork',[C.c_void_p]+[C.c_int]*3+[C.c_double]*5),('deck_vinyl',[C.c_void_p,C.c_int,C.c_double])):
            f=getattr(a.lib,name);f.argtypes=args;f.restype=None
        for name in ('prepare_scratch_markers','prepare_reference_surface','prepare_pixel_surface','prepare_pixel_strobes','prepare_print_surface','prepare_theme_chassis'):getattr(a,name)()
        if d.record_atlas_supported:a.prepare_record_surface()
        from pressing_light import prepare as prepare_legacy
        prepare_legacy(d)
        PhysicalArtwork(d,Geometry())
        print(json.dumps(d.renderer_info),flush=True)
        check_guide_pixels(d)
        check_paper_pixels(d)
        rows=compare(d)
        rows+=compare(d,[('ORBITAL',1,True,12,.713,False),('PAPER',2,False,7,-1.426,True)],target_texture=False)
        assert max(r['mean_channel_error'] for r in rows)<.02 and max(r['large_pixels'] for r in rows)<=64,rows
        print(json.dumps(dict(cases=len(rows),max_mean=max(r['mean_channel_error'] for r in rows),max_large=max(r['large_pixels'] for r in rows))),flush=True)
    finally:d.close()

if __name__=='__main__':main(Path(sys.argv[1]).resolve())
