#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Export checked pixel caches for the optional, unapproved device review.

Run after demos/appearance-redesign/build.py, in a workstation/native builder.
No runtime code, audio inputs or owner preferences are consumed.
"""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys
import zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'demos/appearance-redesign'))
from render import Renderer,THEMES,controls


def prepare(root,output):
    output.mkdir(exist_ok=True,parents=True)
    renderer=Renderer(root/'assets',root/'theme-art',root/'lighting.dylib')
    images={};specs={};upload=renderer.upload;register=renderer.a.prepare_theme_controls
    def capture(image,pixel=False):
        texture=upload(image,pixel);images[texture]=(image.size,image.convert('RGBA').tobytes('raw','BGRA'));return texture
    def register_spec(theme,deck,spec):
        specs[theme+'/'+str(deck+1)]=dict(spec=spec,buttons=controls(theme,deck));register(theme,deck,spec)
    renderer.upload=capture;renderer.a.prepare_theme_controls=register_spec
    files={}
    for theme in THEMES:
        images.clear();renderer.load(theme)
        for deck in (0,1):
            for kind in ('skin','material'):
                texture=renderer.textures[kind,deck];(width,height),raw=images[texture]
                name=f'{theme.lower()}-{deck+1}-{kind}.argb.z'
                data=zlib.compress(raw,9);(output/name).write_bytes(data)
                files[name]=dict(width=width,height=height,sha256=hashlib.sha256(data).hexdigest(),pixel_sha256=hashlib.sha256(raw).hexdigest())
    renderer.close()
    (output/'controls.json').write_text(json.dumps(specs,sort_keys=True)+'\n')
    files['controls.json']=dict(sha256=hashlib.sha256((output/'controls.json').read_bytes()).hexdigest())
    paths=[p for p in (ROOT/'demos/appearance-redesign').rglob('*') if p.is_file() and p.suffix in ('.py','.c','.h','.png') and '__pycache__' not in p.parts]
    paths += [ROOT/'app'/name for name in ('graphics.h','theme_layouts.py','palette.py','artwork.py','labels.py','theme_art.py','audio.py','display.py')]
    # Integration hooks do not affect the cache's source artwork. Track only
    # generator/artwork source here; the runtime source lock covers app modules.
    paths=[p for p in paths if p.parent!=ROOT/'app' or p.name in ('graphics.h','theme_layouts.py','palette.py','labels.py','theme_art.py')]
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    sources['tools/prepare-visual-review.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    manifest=dict(format=1,design_accepted=False,files=files,sources=sources,texture_bytes=36*(1024*600+1056*352)*4)
    (output/'provenance.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Prepared checked source-derived review caches for 36 pressings and paired chassis.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'build/appearance-prototype');p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare(a.root,a.output)
