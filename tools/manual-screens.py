#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Capture real UI drawing with synthetic state; no audio or device inputs."""
import ctypes.util
import hashlib
import math
import subprocess
import tempfile
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))


class SilentAudio:
    def set(self,*args):pass
    def scopes(self,*args,**kwargs):
        return None,None,SimpleNamespace(cue_valid=False,file_mode=0,file_epoch=0,cue_position=0,vinyl_head=0)


def prepare_graphics(d,folder):
    """Use only the graphics entry points. Never open an audio session."""
    from audio import Audio
    lib=folder/'graphics.so'
    subprocess.run(['cc','-O2','-fPIC','-shared',str(ROOT/'app/engine.c'),'-lm','-ldl','-pthread','-o',str(lib)],check=True)
    art=folder/'theme-art'
    if not os.environ.get('CUTGLASS_THEME_ART_PATH'):
        subprocess.run([sys.executable,str(ROOT/'tools/prepare-theme-art.py'),'--output',str(art)],check=True)
        os.environ['CUTGLASS_THEME_ART_PATH']=str(art)
    if not os.environ.get('CUTGLASS_SAVER_ART_PATH'):
        subprocess.run([sys.executable,str(ROOT/'tools/prepare-saver-art.py'),str(folder/'saver-art')],check=True)
        os.environ['CUTGLASS_SAVER_ART_PATH']=str(folder/'saver-art')
    a=Audio.__new__(Audio);a.lib=ctypes.CDLL(str(lib));d.audio=a
    p,i,f=ctypes.c_void_p,ctypes.c_int,ctypes.c_double
    for name,args in [('deck_metal',[p,i,i]),('deck_artwork',[p,i,i,i,f,f,f,f,f]),('deck_vinyl',[p,i,f])]:
        fn=getattr(a.lib,name);fn.argtypes=args;fn.restype=None
    a.prepare_scratch_markers();a.prepare_pixel_strobes();a.prepare_theme_chassis()
    if d.record_atlas_supported:a.prepare_record_surface()


def example_screens(d,c,router,capture):
    from audio import Status
    from cutglass import draw
    from file_browser import Entry,visible_actions
    from geometry import monitor_rects,lower_bars_top
    from tempo_ui import PANEL,badge_rect
    from dj_eq import bank_rect
    folder=Path('/media/USB/Practice')
    entries=(Entry(folder.parent,True,True),*(Entry(folder/name,False) for name in
             ('Break.wav','Intro.wav','Loop.wav','Outro.wav','Voice - Corner Sessions - Morning Light - Original Session Recording - Instrumental Mix.wav')))
    order=(entries[2].path,)
    state=dict(path=folder,entries=entries,offset=0,cursor=2,selected=order,
               selection={path:i+1 for i,path in enumerate(order)},pressed=(),loading=False,
               error='',favourites=False,bookmark=None,bookmarked=False,bookmark_count=0,
               actions=visible_actions(False),action=None)
    c.help=False;c.view=3;c.browser=SimpleNamespace(snapshot=lambda:state)
    draw(d,c,Status(),0);capture('browser')
    c.browser=None;c.view=0
    router.choose_view(2)
    states=[Status(),Status()]
    for i,deck in enumerate(router.controllers):
        deck.monitor_decks=router.controllers;deck.deck_states=states
        deck.monitor_layout='HORIZONTAL';deck.beats=True;deck.encoder_overlay=True
        deck.values['scope_time']=65536;deck.values['scope_opacity']=1
        deck.beat_values=deck.automatic_beat_values=((120.,1.),(124.,1.))
        status=states[i];status.playing=1;status.velocity=1;status.rotation=.04+i*.12
        status.platter_rotation=status.rotation;status.mix=.5
        status.fader_live=status.fader_vinyl=1
        head=(3072000,1104000)[i]
        deck.file_info.update(mode=True,desired=True,epoch=5,names=(('INTRO.WAV','BREAK.WAV') if not i else ('LOOP.WAV',)),
            current=0,logical_position=head,position=head,track_start=0,track_end=4800000,
            end=4800000,frames=4800000,has_next=not i)
        wave=SimpleNamespace(written=0,file_mode=True,file_epoch=5,vinyl_head=head,
                             cue_valid=not i,cue_position=head-16000)
        def scopes(count,columns,*,wave=wave,i=i,**kwargs):
            peaks=[int(26000*(.17+.77*math.exp(-((n+33*i)%109)/35))*(.8+.2*math.cos(.23*n)))
                   for n in range(columns) for _ in range(4)]
            return None,peaks,wave
        deck.audio.scopes=scopes
    c.values['mix']=.5;c.pickup=False;c.previous=32768
    draw(d,c,states[0],0);capture('both-decks')
    capture('motor',(0,569,438,31))
    capture('waveform',monitor_rects(c.monitor_layout,c.fader_bar,c.transport_bar)[0])
    capture('eq',bank_rect(c))
    c.encoder_bank='UTILITY'
    draw(d,c,states[0],0);capture('utility',bank_rect(c))
    c.encoder_popup=('RIGHT1','cue_source',float('inf'))
    c.cue_source='DECK 2'
    draw(d,c,states[0],0);capture('phones-source',(302,190,420,114))
    c.cue_source='MAIN';c.encoder_popup=('RIGHT2','fader_curve',float('inf'))
    c.fader_curve='SHARP'
    draw(d,c,states[0],0);capture('fade-curves',(312,271,400,111))
    c.fader_curve='BLEND';c.encoder_popup=None
    c.encoder_bank='DJ EQ';c.encoder_overlay=False
    router.controllers[1].values['pitch']=.04
    draw(d,c,states[0],0);capture('pitch-slider',(787,298,192,95))
    router.controllers[1].values['pitch']=0.
    for ident,x in enumerate((119,322)):
        c.contacts[ident]=('disk',SimpleNamespace(suspended=False,guard_radius_mm=4),x,245)
    draw(d,c,states[0],0);capture('two-fingers',(71,215,299,60))
    c.contacts.clear()
    c.contacts[1]=('disk',SimpleNamespace(suspended=False,guard_radius_mm=4),130,171)
    draw(d,c,states[0],0);capture('scratch',(48,121,420,154))
    c.contacts.clear()
    states[0].playing=0;states[0].held=states[0].platter_held=1;states[0].velocity=0
    draw(d,c,states[0],0);capture('rim-hold',(0,569,638,31))
    states[0].playing=1;states[0].held=states[0].platter_held=0;states[0].velocity=1
    # On recall the head is at the cue. Show the real ring on the
    # same radial line as the first scratch marker.
    old_count,old_style=c.values['record_lines'],c.marker_style
    c.values['record_lines']=1;c.marker_style='ARROW'
    c.audio.wave_info=lambda:SimpleNamespace(cue_valid=True,file_mode=1,file_epoch=5,
                                              cue_position=3056000,vinyl_head=3056000)
    c.cue_markers[1]=(5,3056000,-2.36,88.)
    draw(d,c,states[0],0);capture('cue-ring',(69,116,304,205))
    del c.audio.wave_info
    c.cue_markers[1]=None
    c.view=2;c.settings_category(3);c.marker_picker=4
    draw(d,c,states[0],0);capture('marker-styles',(34,144,956,288))
    c.marker_picker=None;c.view=0
    c.values['record_lines']=old_count;c.marker_style=old_style
    c.pickup=True;c.previous=13107
    draw(d,c,states[0],0);capture('pickup',(0,lower_bars_top(True,True),1024,39))
    c.pickup=False;c.previous=32768
    c.file_info.update(selected=1,names=('INTRO.WAV','BREAK.WAV','VOICE.WAV','OUTRO.WAV'))
    c.track_action='QUEUE NEXT';c.encoder_popup=('OP','track',float('inf'))
    draw(d,c,states[0],0);capture('tracks',(232,150,560,264))
    c.encoder_popup=None
    saved=c.beat_values
    c.tempo_hint='SCANNING'
    states[0].playing=0
    c.beat_values=c.automatic_beat_values=((120.,.9),(124.,1.))
    draw(d,c,states[0],0);capture('tempo-scan',badge_rect(c))
    c.beat_values=c.automatic_beat_values=((None,0),(124.,1.))
    draw(d,c,states[0],0)
    x,y,w,h=monitor_rects(c.monitor_layout,c.fader_bar,c.transport_bar)[0]
    capture('tempo-lane',(x,y,w,42))
    states[0].playing=1;c.tempo_hint='';c.beat_values=saved
    c.tempo_popup=True;c.automatic_beat_values=((60.,1.),(124.,1.))
    for n in range(6):
        c.tap_tempo.tap(1+n*.5)
        if n==1:
            draw(d,c,states[0],0);capture('tempo-progress',(350,319,324,28))
    draw(d,c,states[0],0);capture('tempo',PANEL)
    c.tempo_popup=False;c.file_info.update(mode=False,desired=False);c.source='analog'
    c.source_manual=True;c.source_pending='usb';c.encoder_popup=('OP','source',float('inf'))
    draw(d,c,states[0],0);capture('source',(302,190,420,214))

    c.source_manual=False;c.source_pending=None;c.encoder_popup=None
    c.values['pitch']=.06
    states[0].live_guard_enabled=states[0].live_guard_active=1
    states[0].live_requested_rate=1.06;states[0].live_effective_rate=1.
    draw(d,c,states[0],0);capture('live-limit',(0,0,410,32))

    # Show the same 120 BPM practice loop on both decks. The lower
    # playhead starts 80 ms behind, then catches up to the upper one.
    router.select(1)
    right=router.current
    for deck,status in zip(router.controllers,states):
        deck.values['pitch']=0.
        deck.monitor_layout='HORIZONTAL STACKED'
        deck.beat_values=deck.automatic_beat_values=((120.,1.),(120.,1.))
        deck.file_info.update(mode=True,desired=True,names=('LOOP.WAV',),selected=0,has_next=False)
        status.live_guard_active=0
    (x,y,w,h),(_,_,_,h2)=monitor_rects(right.monitor_layout,right.fader_bar,right.transport_bar)
    for name,offset in (('behind',3840),('together',0)):
        for deck,head in zip(router.controllers,(48000*20-5760,48000*20-5760-offset)):
            deck.file_info.update(logical_position=head,position=head)
            def practice(count,columns,*,head=head,**kwargs):
                wave=SimpleNamespace(written=0,file_mode=True,file_epoch=5,vinyl_head=head,cue_valid=False,cue_position=0)
                peaks=[]
                for n in range(columns):
                    t=(head+(n-columns/2)*count/columns)%24000
                    level=math.exp(-t/2100)*(.8+.18*math.cos(.002*t))+.34*math.exp(-(t%12000)/700)
                    peaks.extend([int(27000*level)]*4)
                return None,peaks,wave
            deck.audio.scopes=practice
        draw(d,right,states[1],0)
        capture(name,(x,y,w,h+h2))
        if offset:capture('bend',(0,0,409,32))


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
    regions={}
    def capture(name,region=(0,0,1024,600)):
        d.flush()
        x,y,w,h=region
        pixels=(ctypes.c_uint32*(1024*600))()
        if d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096):
            raise RuntimeError(d.s.SDL_GetError().decode())
        image=Image.frombytes('RGB',(w,h),bytes(pixels)[y*4096+x*4:],'raw','BGRX' if sys.byteorder=='little' else 'XRGB',4096)
        image.save(target/(name+'.png'))
        regions[name+'.png']=region
    try:
        for name,page in (('panel',None),('vinyl',1),('audio',8),('vinyl-advanced',12),('audio-advanced',13),('files',6),('mixer',2),('monitors',4)):
            c.help=name=='panel'
            if name=='panel':c.view=0;c.guide_selected='TOP1'
            else:
                c.view=2;c.settings_level='ITEMS'
                c.settings_category(page)
            draw(d,c,SimpleNamespace(),0)
            if name in ('files','monitors','mixer','audio-advanced'):capture(name,(216,82,788,144))
            else:capture(name)
            if name=='audio':capture('buffer',(224,90,376,104))
        from geometry import SETTINGS_PAGES
        c.settings_category(SETTINGS_PAGES.index('ABOUT'))
        c.last_deck_stats=(59.94,2,240)
        c.main_stats=(True,288,0)
        draw(d,c,SimpleNamespace(),0)
        capture('about-stats',(224,416,772,110))
        del c.last_deck_stats,c.main_stats
        with tempfile.TemporaryDirectory() as folder:
            prepare_graphics(d,Path(folder))
            # Freeze the independent vinyl reflection for reproducible figures.
            with patch('techno_art.time.monotonic',return_value=12.5):
                example_screens(d,c,router,capture)
    finally:d.close()
    inputs=[Path(__file__),ROOT/'app/engine.c',ROOT/'tools/prepare-saver-art.py',
            *(ROOT/'app').glob('*.py'),*(ROOT/'app').glob('*.h'),
            *(ROOT/'app/saver_art').glob('*.*'),*(ROOT/'app/theme_art').rglob('*.png'),
            *(ROOT/'tools').glob('prepare-theme-art.*'),*(ROOT/'tools').glob('*_build.py')]
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(inputs)}
    screens={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (target/name for name in regions)}
    (target/'provenance.json').write_text(json.dumps(dict(method='Source-rendered SDL UI, synthetic examples; not a physical capture',
        dimensions=[1024,600],regions=regions,sources=sources,screens=screens),indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
