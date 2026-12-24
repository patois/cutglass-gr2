# SPDX-License-Identifier: MIT
"""Default SDL surface pixels; no audio, input or hardware-performance claims."""
import ctypes as C
import math
import os
from pathlib import Path
import sys
from unittest.mock import patch


def main(runtime):
    sys.path.insert(0,str(runtime))
    os.environ['CUTGLASS_THEME_ART_PATH']=str(runtime/'theme-art')
    from display import Display
    from audio import Audio
    from artwork import PhysicalArtwork
    from geometry import Geometry
    from palette import THEMES
    from labels import vinyl_color
    from vinyl_colors import VINYL_COLORS
    d=Display()
    try:
        a=Audio.__new__(Audio);a.lib=C.CDLL(str(runtime/'libcutglass.so'));d.audio=a
        for name,args in (('deck_metal',[C.c_void_p,C.c_int,C.c_int]),('deck_artwork',[C.c_void_p]+[C.c_int]*3+[C.c_double]*5),('deck_vinyl',[C.c_void_p,C.c_int,C.c_double])):
            fn=getattr(a.lib,name);fn.argtypes=args;fn.restype=None
        art=PhysicalArtwork(d,Geometry())
        assert d.pressings.shared and not hasattr(d.pressings,'gpu')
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
                for side in (1,2):
                    for size,angle in ((7,-1.426),(10,0.),(12,.713)):
                        g=Geometry(size=size,overview_zoom=.65)
                        reference=image(g,f'TECHNO/{side}',angle)
                        # Keep the photographic reference independent. Compare
                        # black diffuse grooves under each matching light.
                        with patch.object(d,'saver_reflection',d.saver_studio):
                            studio=image(g,f'TECHNO/{side}',angle)
                        cx,cy=g.overview_project(0,0);zoom=g.actual_zoom(0)
                        mask=[]
                        for y in range(600):
                            for x in range(1024):
                                r=math.hypot((x+.5-cx)/(g.px*zoom*g.radius),(y+.5-cy)/(g.py*zoom*g.radius))
                                if .44<r<.94:mask.append(y*1024+x)
                        assert len(mask)>1000
                        assert any(reference[i]!=studio[i] for i in mask)
                        for theme in THEMES:
                            first=image(g,f'{theme}/{side}',angle)
                            # Compare the native two-layer quad against the
                            # scalar reference on the same renderer and target.
                            with patch.object(d,'record_quads',None):
                                quality=image(g,f'{theme}/{side}',angle,False,True)
                            assert bytes(first)==bytes(quality),(theme,side,size,'quality changed the shared material')
                            second=image(g,f'{theme}/{side}',angle,True,True)
                            # BLACK retains the exact TECHNO groove pixels. Color
                            # uses the same structure with the original palette.
                            expected=reference if theme=='TECHNO' else studio
                            assert all(second[i]==expected[i] for i in mask),(theme,side,size,'black override')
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
                            d.clear();art.draw(d,Geometry(size=size,overview_zoom=.65),-.713,.4,overview=True,base=True,label=f'{theme}/{side}',vinyl_color=vinyl_color(theme,side-1),visual_quality='FULL')
                            d.flush();cases+=1
            d.s.SDL_SetRenderTarget(d.renderer,None);d.s.SDL_DestroyTexture(target)
        print(f'PASS: {cases} shared-vinyl pixel/full-assembly cases on {d.renderer_info["name"]}; exact BLACK annulus, original palette colors, shared modes, both targets, sizes, sides and all schemes.',flush=True)
    finally:d.close()

if __name__=='__main__':main(Path(sys.argv[1]).resolve())
