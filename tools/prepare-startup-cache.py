# SPDX-License-Identifier: MIT
"""Generate and verify exact graphics caches in the native source builder."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import zlib


def main(runtime):
    sys.path.insert(0,str(runtime))
    from audio import Audio
    from artwork import chassis_pixels,finished_label
    from palette import THEMES,RETAINED_THEMES
    from theme_art import ART_THEMES
    import startup_cache
    if sys.byteorder!='little':raise RuntimeError('Build startup caches on little-endian ARM64')
    root=runtime/'startup-cache';root.mkdir()
    rows={}
    def store(name,data):
        raw=bytes(data)
        (root/(name+'.bin.z')).write_bytes(zlib.compress(raw,1))
        rows[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    # Graphics methods do not need an audio session, capture or output device.
    audio=Audio.__new__(Audio);audio.lib=C.CDLL(str(runtime/'libcutglass.so'))
    audio.lib.deck_metal.argtypes=[C.c_void_p,C.c_int,C.c_int];audio.lib.deck_metal.restype=None
    display=SimpleNamespace(audio=audio,renderer_info={})
    master=audio.metal_artwork()
    for theme in THEMES:
        for side in ((1,2) if theme in ART_THEMES else (1,)):
            store(f'chassis-{theme.lower()}-{side}',chassis_pixels(display,theme,side-1,master))
        for side in (1,2):store(f'label-{theme.lower()}-{side}',finished_label(theme,side-1))
    from shared_vinyl import support_pixels
    store('support-platter',support_pixels(audio.lib))
    curvature=runtime/'libcutglass-curvature.so'
    if (runtime/'curvature-review/ENABLED').is_file():
        lib=C.CDLL(str(curvature))
        from pressing_light import load
        prep=lib.option4_prepare;prep.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
        for ti,theme in enumerate(RETAINED_THEMES):
            for deck in (0,1):
                for black in (0,1):
                    if not prep(ti,deck,black,load(f'{theme.lower()}-{deck+1}-{black}-light',248),248):
                        raise RuntimeError('Cannot generate curvature normals')
        lib.option4_normals_size.restype=C.c_size_t
        size=lib.option4_normals_size();data=C.create_string_buffer(size)
        export=lib.option4_normals_export;export.argtypes=[C.c_void_p,C.c_size_t];export.restype=C.c_int
        if not export(data,size):raise RuntimeError('Cannot export curvature normals')
        store('curvature-normals',data)
        del data
    info=dict(format=1,byteorder=sys.byteorder,files=rows)
    (root/'manifest.json').write_text(json.dumps(info,sort_keys=True,indent=2)+'\n')
    startup_cache.manifest.cache_clear()
    # Every file must pass the same bounded decoder/hash path used at startup.
    for name,row in rows.items():
        if startup_cache.load(name,row['bytes']) is None:raise RuntimeError('Cache verification failed')
    print(f'PASS: {len(rows)} exact startup graphics caches generated and verified; '+
          f'{sum(p.stat().st_size for p in root.iterdir())} packaged bytes.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runtime',type=Path)
    main(parser.parse_args().runtime.resolve())
