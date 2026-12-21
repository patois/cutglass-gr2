# SPDX-License-Identifier: MIT
"""Compare complete generated/cached texture pixels and native draw vertices."""
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace


def capture(runtime,uncached):
    sys.path.insert(0,str(runtime))
    # Exercise retained graphics beneath any separately packaged review overlay.
    os.environ['CUTGLASS_VISUAL_REVIEW']='0'
    import startup_cache
    if uncached:startup_cache.ROOT=runtime/'no-startup-cache-for-comparison'
    from audio import Audio
    from artwork import PhysicalArtwork
    from geometry import Geometry
    from palette import RETAINED_THEMES as THEMES
    audio=Audio.__new__(Audio);audio.lib=C.CDLL(str(runtime/'libcutglass.so'))
    for name,args in (
            ('deck_metal',[C.c_void_p,C.c_int,C.c_int]),
            ('deck_artwork',[C.c_void_p]+[C.c_int]*3+[C.c_double]*5),
            ('deck_vinyl',[C.c_void_p,C.c_int,C.c_double])):
        fn=getattr(audio.lib,name);fn.argtypes=args;fn.restype=None
    textures=[]
    def texture(w,h,pixels,linear=True):
        textures.append((w,h,linear,hashlib.sha256(bytes(pixels)).hexdigest()))
        return len(textures)
    display=SimpleNamespace(audio=audio,renderer_info={},geometry_text=True,texture=texture,
                            flush=lambda:None,s=SimpleNamespace(SDL_SetTextureScaleMode=lambda *a:0))
    for size in (7,10,12):PhysicalArtwork(display,Geometry(size=size))
    vertices=hashlib.sha256();cases=0
    display.textured_vertices=lambda texture,buffer,count:(vertices.update(C.string_at(buffer,count*20)) or True)
    import techno_art
    techno_art.time.monotonic=lambda:12.5
    for theme in THEMES:
        for side in (1,2):
            for radius in (87.3,125.4,150.8):
                for black in (False,True):
                    for full in (False,True):
                        for angle in (0.,.713,-1.426):
                            geometry=Geometry(size={87.3:7,125.4:10,150.8:12}[radius],overview_zoom=.65)
                            display.pressings.draw(geometry,f'{theme}/{side}',angle,black,full);cases+=1
            for held in (0,1,2,3):
                data,count=audio.custom_chassis_vertices(Geometry(),theme,side-1,True,held)
                vertices.update(C.string_at(data,count*20));cases+=1
    for side in (0,1):
        for held in (0,1,2,3):
            data,count=audio.custom_chassis_vertices(Geometry(),'TECHNO',side,True,held)
            vertices.update(C.string_at(data,count*20));cases+=1
    return dict(textures=textures,vertices=vertices.hexdigest(),cases=cases,renderer=display.renderer_info)


if __name__=='__main__':
    runtime=Path(sys.argv[1]).resolve()
    if len(sys.argv)>2:
        print(json.dumps(capture(runtime,sys.argv[2]=='uncached'),sort_keys=True))
    else:
        # Separate processes ensure cached startup cannot inherit the original
        # library's prepared normals or native control/illumination state.
        results=[]
        for mode in ('uncached','cached'):
            output=subprocess.check_output([sys.executable,__file__,str(runtime),mode],text=True)
            results.append(json.loads(output))
        if results[0]!=results[1]:raise AssertionError('Cached graphics differ from original generation')
        print(f"PASS: {len(results[0]['textures'])} complete texture uploads and {results[0]['cases']} native draw cases byte-identical across uncached/cached processes.")
