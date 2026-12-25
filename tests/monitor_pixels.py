# SPDX-License-Identifier: MIT
"""Synthetic scrolling-pixel check in an existing SDL-owned context."""
import ctypes as C
import json
from pathlib import Path
import sys
from unittest.mock import patch


def compare_layers(d,vertices,count,before,after,left,top,width,height,vertical,frames):
    combined=d._ui_and_color
    assert combined
    for label in (False,True):
        def layered(out):
            d.clear()
            d.rect(left-5,top-5,width+10,height+10,(40,58,86))
            d.rect(left,top,width,3,(82,194,88))
            if label:d.text(left+2,top+8,'DECK1',(245,240,136),1)
            d.colored_vertices(vertices,count)
            d.text(left+3,top+20,'CUE',(240,110,220),1)
            d.flush()
            assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,out,4096)==0
        with patch.object(d,'_ui_and_color',None):layered(before)
        with patch.object(d,'_ui_and_color',wraps=combined) as submit:
            layered(after)
            submit.assert_called_once()
        assert bytes(before)==bytes(after),(vertical,frames,label,'panel and peaks')
        def panel_only(draw,blend,renderer,texture,ui,n,layer,m):
            assert draw(renderer,texture,ui,n,None,0)==0
            return 1
        with patch.object(d,'_ui_and_color',panel_only):layered(after)
        assert bytes(before)==bytes(after),(vertical,frames,label,'layer retry')
        if not label:
            # Rejection of the first draw disables geometry.
            # Compare with the direct rectangle fallback.
            with patch.object(d,'ui_batch',None),patch.object(d,'geometry_text',None):
                layered(before)
            with patch.object(d,'ui_batch',d.ui_batch),patch.object(d,'geometry_text',d.geometry_text),\
                 patch.object(d,'_ui_and_color',return_value=0) as reject:
                layered(after)
                reject.assert_called_once()
                assert d.geometry_text is None and d.ui_batch is None
            assert bytes(before)==bytes(after),(vertical,frames,'full retry')
            d.s.SDL_SetTextureColorMod(d.font_texture,255,255,255)


def compare(d,library):
    lib=C.CDLL(str(library));p=C.c_void_p;i=C.c_int
    scope='deck_scope_grid_software' if d.renderer_info['name']=='software' else 'deck_scope_grid'
    signatures=(('monitor_fixture_open',[],p),('monitor_fixture_close',[p],None),('monitor_fixture_position',[p,C.c_double],None),
        ('deck_waveform_grid_size',[],C.c_uint),('deck_waveform_grid',[p,i,i,p,p],i),
        (scope,[p]+[i]*4+[C.c_double]+[i]*4+[p,i],i),
        ('deck_waveform_mono',[p,i,i,p,p],i),('deck_scope_mono',[p]+[i]*5+[C.c_double,i,p],i),
        ('monitor_fixture_compare',[p,p]+[i]*6+[p],None))
    for name,args,result in signatures:
        f=getattr(lib,name);f.argtypes=args;f.restype=result
    from audio import scope_geometry_functions
    geometry=scope_geometry_functions(lib)[d.renderer_info['name']=='software']
    reference=C.create_string_buffer(6400*20)
    engine=lib.monitor_fixture_open();assert engine
    grid=C.create_string_buffer(lib.deck_waveform_grid_size());info=C.create_string_buffer(128)
    vertices=C.create_string_buffer(6400*20);peaks=(C.c_int32*256)();rects=(C.c_int32*1024)()
    before=(C.c_uint32*(1024*600))();after=(C.c_uint32*(1024*600))();stats=(C.c_ulonglong*3)()
    previous=d.s.SDL_GetRenderTarget(d.renderer);background=d.palette['background']
    target=d.s.SDL_CreateTexture(d.renderer,0x16362004,2,1024,600);assert target
    assert d.s.SDL_SetRenderTarget(d.renderer,target)==0
    rows=[]
    try:
        from performance_batch import prepare
        prepare(d)
        for vertical in (False,True):
            left,top,width,height=(20,64,52,408) if vertical else (140,180,480,80)
            columns=height if vertical else width
            for frames in (128,512,8192,50162,65536):
                for stable in (False,True):
                    def render(head,out):
                        lib.monitor_fixture_position(engine,head)
                        d.palette['background']=(15,21,30);d.clear()
                        if stable:
                            assert lib.deck_waveform_grid(engine,frames,columns,grid,info)>0
                            args=(grid,left,top,width,height,1.,int(vertical),61,222,211)
                            count=geometry(*args,vertices,6400)
                            assert count==getattr(lib,scope)(*args,reference,6400)
                            assert vertices[:20*count]==reference[:20*count]
                            assert count>0;d.colored_vertices(vertices,count)
                        else:
                            assert lib.deck_waveform_mono(engine,frames,columns,peaks,info)
                            count=lib.deck_scope_mono(peaks,columns,left,top,width,height,1,int(vertical),rects)
                            d.native_rects(C.cast(rects,d.rect_pointer),count,(61,222,211))
                        d.flush();assert d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,out,4096)==0
                        return count
                    count=render(64000.25,before)
                    if stable and d.renderer_info['name']!='software':
                        assert d._colored
                        with patch.object(d,'_colored',None):render(64000.25,after)
                        assert bytes(before)==bytes(after),(vertical,frames,'grouped waveform differs')
                        compare_layers(d,vertices,count,before,after,left,top,width,height,vertical,frames)
                        render(64000.25,before)
                    for shift in (-1,0,1):
                        render(64000.25+shift*frames/columns,after)
                        lib.monitor_fixture_compare(before,after,int(vertical),shift,left,top,width,height,stats)
                        row=dict(vertical=vertical,frames=frames,stable=stable,shift=shift,
                            changed_pixels=stats[0],absolute_error=stats[1],max_error=stats[2])
                        rows.append(row)
                        if stable:assert row['max_error']<=1,row
        assert sum(r['absolute_error'] for r in rows if not r['stable'])>0
        print(json.dumps(dict(cases=len(rows),stable_max=max(r['max_error'] for r in rows if r['stable']),
            legacy_changed=sum(r['changed_pixels'] for r in rows if not r['stable']),stable_changed=sum(r['changed_pixels'] for r in rows if r['stable']))),flush=True)
    finally:
        d.flush();d.s.SDL_SetRenderTarget(d.renderer,previous);d.s.SDL_DestroyTexture(target);lib.monitor_fixture_close(engine)
        d.palette['background']=background
    return rows


def main(runtime,library):
    import os
    sys.path.insert(0,str(runtime))
    os.environ.setdefault('SDL_VIDEODRIVER','offscreen');os.environ.setdefault('SDL_RENDER_DRIVER','opengles2')
    from performance_batch import PerformanceDisplay
    d=PerformanceDisplay()
    try:compare(d,library)
    finally:d.close()

if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
