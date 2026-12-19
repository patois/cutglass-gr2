#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Count original versus batched UI draw submissions using actual UI functions.

Uses SDL dummy/software for resource setup and a recording submission backend.
No audio/input devices, GPU timing or instrument FPS are measured. Native record
meshes and waveform reduction are deliberately outside this UI-only count.
"""
import argparse
from collections import Counter
import ctypes.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))


def count(paint,batched):
    from display import Display
    from ui_batch import UiBatch
    d=Display();calls=Counter();s=d.s
    draw_calls={'SDL_RenderClear','SDL_RenderFillRect','SDL_RenderFillRects','SDL_RenderCopy','SDL_RenderCopyF','SDL_RenderCopyEx','SDL_RenderDrawLines'}
    def record(name):
        def submit(*args):calls[name]+=1;return 0
        return submit
    class Recorder:
        def __getattr__(self,name):return record(name) if name in draw_calls else getattr(s,name)
    d.s=Recorder();d.geometry_text=record('SDL_RenderGeometry');d.ui_batch=UiBatch(d) if batched else None
    try:paint(d);d.flush();return dict(calls)
    finally:d.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    library=ctypes.util.find_library('SDL2-2.0')
    if not library:parser.error('Install SDL2 in the builder')
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library)
    from controls import Controls
    from session_controls import SessionControls
    from audio import Status
    from palette import deck_palette
    from cutglass import draw,draw_readouts
    from dj_eq import draw_bank
    from tempo_ui import draw_popup
    from screen_saver_visuals import SaverVisuals,Life
    from file_browser import FileBrowser,draw_browser
    class Audio:
        def set(self,*args):pass
    c=Controls(Audio(),lambda _:None);SessionControls([c,Controls(Audio(),lambda _:None)])
    c.monitor_layout='OFF';c.values['scope_opacity']=.45
    t=deck_palette(c.theme);s=Status();s.playing=1;s.velocity=1
    rows=[]
    def measure(name,paint):
        old=count(paint,False);new=count(paint,True);a=sum(old.values());b=sum(new.values())
        rows.append(dict(mode=name,immediate_draws=a,batched_draws=b,reduction_percent=(1-b/a)*100 if a else 0,immediate=old,batched=new))
    measure('performance readouts / monitors OFF',lambda d:draw_readouts(d,c,s,t))
    for bank in ('DJ EQ','UTILITY'):
        c.encoder_bank=bank;measure(bank+' overlay',lambda d:draw_bank(d,c,t))
    c.view=2
    for page,name in ((2,'mixer cards'),(8,'live audio settings')):
        c.settings_category(page,'EDIT');measure(name,lambda d:draw(d,c,s,0))
    c.view=0;c.help=True;measure('control guide',lambda d:draw(d,c,s,0));c.help=False
    c.tempo_popup=True;measure('tap tempo popup',lambda d:draw_popup(d,c,t));c.tempo_popup=False
    # Stable generated generation: simulation cadence is tested separately.
    saver=SaverVisuals();saver.kind='GAME OF LIFE';saver.session=0;saver.life=Life(seed=12);saver.started=saver.seeded=0;saver.next_step=1;saver.restart_at=None
    c.screen_saver_type='GAME OF LIFE';measure('game of life generation',lambda d:saver.draw(d,c,0,0))
    c.screen_saver_type='BLANK';measure('blank saver',lambda d:SaverVisuals().draw(d,c,0,0))
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        for i in range(12):(root/f'{i:02}-fixture.wav').write_bytes(b'fixture')
        browser=FileBrowser(root,root=root)
        try:
            browser.open();deadline=time.monotonic()+5
            while browser.snapshot()['loading']:
                if time.monotonic()>deadline:raise RuntimeError('Fixture scan timed out')
                time.sleep(.005)
            measure('file browser',lambda d:draw_browser(d,browser,t))
        finally:browser.close()
    report=dict(scope='UI-only recording backend; counts, not instrument FPS/timing; no audio/input devices',rows=rows)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
