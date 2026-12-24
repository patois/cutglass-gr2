# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Offline A/B review with the real two-deck renderer and synthetic UI state."""
import argparse
import base64
import io
import zlib
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import runpy
import tempfile
from unittest.mock import patch
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUTPUT=ROOT/'dist'/'studio-light'


def layers():
    from artwork import finished_label
    from saver_art import SIZE
    folder=Path(os.environ['CUTGLASS_SAVER_ART_PATH'])
    def atlas(name):return zlib.decompress((folder/(name+'.argb.z')).read_bytes())
    def encode(data,w,h):
        stream=io.BytesIO()
        Image.frombytes('RGBA',(w,h),bytes(data),'raw','BGRA').save(stream,'PNG')
        return 'data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode('ascii')
    return {'diffuse':encode(atlas('shared-vinyl'),SIZE*3,SIZE),
            'paper':encode(finished_label('SILVER',0),216,216),
            'retained':encode(atlas('reflection'),SIZE,SIZE),
            'proposed':encode(atlas('studio'),SIZE,SIZE)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gallery',action='store_true',help='Also render all schemes on both decks')
    options=parser.parse_args()
    helper=runpy.run_path(str(ROOT/'tools/manual-screens.py'))
    from controls import Controls
    from display import Display
    from session_controls import SessionControls
    from cutglass import draw
    library=ctypes.util.find_library('SDL2-2.0')
    if not library:raise SystemExit('SDL2 is required')
    os.environ.update(GR2_SDL_LIBRARY=library,SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software')
    OUTPUT.mkdir(parents=True,exist_ok=True)
    d=Display()
    def save(name):
        d.flush()
        pixels=(C.c_uint32*(1024*600))()
        if d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096):
            raise RuntimeError(d.s.SDL_GetError().decode())
        image=Image.frombytes('RGB',(1024,600),bytes(pixels),'raw','BGRX',4096)
        image.save(OUTPUT/(name+'.png'))
    def capture(name,region=None):
        if name!='both-decks':return
        if options.gallery:
            from palette import THEMES
            original_theme=c.theme
            cards=[]
            try:
                for theme in THEMES:
                    c.set_theme(theme)
                    draw(d,c,c.deck_states[0],0)
                    save(theme)
                    cards.append(f'<a href="{theme}.png">{theme}<img loading="lazy" src="{theme}.png" alt="{theme} decks 1 and 2" width="1024" height="600"></a>')
            finally:c.set_theme(original_theme)
            (OUTPUT/'gallery.html').write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cutglass • Studio vinyl</title>
<style>
body{background:#101514;color:#f2f1e8;margin:4vh auto;padding:0 20px;max-width:1600px;font:16px/1.5 system-ui}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(520px,100%),1fr));gap:22px}
a{color:#a5ddc9;text-decoration:none;letter-spacing:.08em}a:focus-visible,a:hover{color:#ffeab9}
img{display:block;width:100%;height:auto;margin-top:6px}
</style><h1>Studio vinyl</h1>
<p>Both decks in every scheme at the same light angle. Open a frame at 1024 × 600. Software renders with example tracks.</p>
<main>"""+''.join(cards)+'</main></html>')
        # The reference pass initialized the standard display assets.
        # Replace just the existing light texture in this offline display.
        original=d.saver_reflection
        candidate=d.saver_studio
        for view in ('mix','detail'):
            if view=='detail':
                router.choose_view(0)
                c.geometry.overview_zoom=.29
                c.geometry.pan_x=0
                c.geometry.pan_y=0
                c.monitor_layout='VERTICAL LEFT'
            for label,texture in (('current',original),('studio',candidate)):
                d.saver_studio=texture
                draw(d,c,c.deck_states[0],0)
                save(view+'-'+label)
        d.saver_studio=candidate
        router.choose_view(2)
    try:
        with tempfile.TemporaryDirectory() as folder,patch('techno_art.time.monotonic',return_value=12.5):
            helper['prepare_graphics'](d,Path(folder))
            atlas=layers()
            c=Controls(helper['SilentAudio'](),lambda _:None)
            router=SessionControls([c,Controls(helper['SilentAudio'](),lambda _:None)])
            helper['example_screens'](d,c,router,capture)
    finally:d.close()
    template=Path(__file__).with_name('compare.html').read_text()
    for view in ('mix','detail'):
        for label in ('current','studio'):
            name=view+'-'+label
            image=base64.b64encode((OUTPUT/(name+'.png')).read_bytes()).decode('ascii')
            template=template.replace('@'+name+'@','data:image/png;base64,'+image)
    for key,uri in atlas.items():template=template.replace('@'+key+'@',uri)
    (OUTPUT/'compare.html').write_text(template)


if __name__=='__main__':main()
