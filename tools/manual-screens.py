#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Capture real UI drawing with synthetic state; no audio or device inputs."""
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))


class SilentAudio:
    def set(self,*args):pass
    def scopes(self,*args,**kwargs):
        return None,None,SimpleNamespace(cue_valid=False,file_mode=0,file_epoch=0,cue_position=0,vinyl_head=0)


def main():
    from PIL import Image
    from controls import Controls
    from display import Display
    from session_controls import SessionControls
    from cutglass import draw
    library=ctypes.util.find_library('SDL2-2.0')
    if not library:raise SystemExit('Install SDL2 in the authoring environment')
    os.environ.update(GR2_SDL_LIBRARY=library,SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software')
    target=ROOT/'docs/manual/assets';target.mkdir(parents=True,exist_ok=True)
    c=Controls(SilentAudio(),lambda _:None)
    router=SessionControls([c,Controls(SilentAudio(),lambda _:None)])
    d=Display()
    try:
        for name,page in (('panel',None),('vinyl',1),('audio',8),('vinyl-advanced',12),('audio-advanced',13),('files',6),('mixer',2)):
            c.help=name=='panel'
            if name=='panel':c.view=0;c.guide_selected='TOP1'
            else:
                c.view=2;c.settings_level='ITEMS'
                c.settings_category(page)
            draw(d,c,SimpleNamespace(),0)
            raw=target/(name+'.ppm');d.screenshot(raw)
            with Image.open(raw) as image:image.save(target/(name+'.png'))
            raw.unlink()
    finally:d.close()
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((ROOT/'app').glob('*.py'))}
    screens={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(target.glob('*.png'))}
    (target/'provenance.json').write_text(json.dumps(dict(method='Source-rendered SDL UI, synthetic idle state; not a physical capture',
        dimensions=[1024,600],sources=sources,screens=screens),indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
