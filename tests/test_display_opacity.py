# SPDX-License-Identifier: MIT
"""Numerical SDL software compositing; no instrument/audio devices are opened."""
import ctypes.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Display

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable; native builder installs the software test dependency')
        cls.previous={k:os.environ.get(k) for k in ('SDL_VIDEODRIVER','SDL_RENDER_DRIVER','GR2_SDL_LIBRARY')}
        os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library)
    @classmethod
    def tearDownClass(cls):
        for key,value in cls.previous.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    def test_settings_renders_readable_cards_without_performance_bars(self):
        from controls import Controls
        from cutglass import draw
        from types import SimpleNamespace
        class Audio:
            def set(self,*args):pass
        d=Display();c=Controls(Audio(),lambda _:None);c.change_view(2)
        seen=[];original=d.text
        def text(x,y,value,*args):seen.append(str(value));return original(x,y,value,*args)
        d.text=text
        try:
            draw(d,c,SimpleNamespace(),0)
            self.assertIn('INPUT SOURCE',seen);self.assertIn('INPUT GAIN',seen)
            self.assertFalse(any(value in ('TOP1','TOP2','RIGHT1','RIGHT2') for value in seen))
            self.assertFalse(any(value.startswith(('PCH','XFADE','MOTOR ON')) for value in seen))
        finally:d.close()
    def test_global_files_renders_only_policy_cards(self):
        from controls import Controls
        from cutglass import draw
        from types import SimpleNamespace
        from test_controls import Audio
        from geometry import settings_rows
        d=Display();c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(6)
        c.file_info.update(names=('A PRIVATE TRACK NAME.wav',),selected=0)
        seen=[];original=d.text
        def text(x,y,value,*args):seen.append(str(value));return original(x,y,value,*args)
        d.text=text
        try:
            draw(d,c,SimpleNamespace(),0)
            self.assertEqual(set(dict(settings_rows(6))),{'playback_policy','track_action'})
            for label in ('PLAYBACK POLICY','TRACK SELECT ACTION','LOAD NOW'):self.assertIn(label,seen)
            self.assertFalse(any('PRIVATE TRACK' in item or item in ('PLAYLIST','SELECTED TRACK') for item in seen))
        finally:d.close()
    def test_scene_clip_matches_pixels_and_restores_after_nested_draws(self):
        d=Display()
        try:
            d.palette['background']=(0,0,0);d.clear()
            with d.clip((0,0,20,20)):
                d.rect(0,0,40,40,(200,0,0))
                with d.clip((5,5,5,5)):d.rect(0,0,40,40,(0,0,200))
                d.rect(15,15,2,2,(0,200,0))
            with self.assertRaises(ValueError):
                with d.clip((0,0,1,1)):raise ValueError('Interrupted scene')
            d.rect(30,30,2,2,(200,200,200))
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/'clip.ppm';d.screenshot(path);raw=path.read_bytes().split(b'\n255\n',1)[1]
                def pixel(x,y):return tuple(raw[(y*1024+x)*3:(y*1024+x)*3+3])
                self.assertEqual(pixel(1,1),(200,0,0));self.assertEqual(pixel(6,6),(0,0,200))
                self.assertEqual(pixel(16,16),(0,200,0));self.assertEqual(pixel(25,25),(0,0,0))
                self.assertEqual(pixel(31,31),(200,200,200))
        finally:d.close()

    def test_combined_overlays_reveal_each_deck_instead_of_empty_reserved_space(self):
        from controls import Controls
        from session_controls import SessionControls
        from cutglass import draw
        from types import SimpleNamespace
        from unittest.mock import patch
        class Audio:
            def set(self,*args):pass
        colors=((190,120,60),(70,140,210));overlay=(30,50,70)
        class Artwork:
            def draw(self,d,g,*args,**kwargs):
                index=int(kwargs['label'].rsplit('/',1)[1])-1
                d.rect(0,64,1024,536,colors[index])
        d=Display()
        controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
        router=SessionControls(controllers);router.choose_view(2)
        state=SimpleNamespace(rotation=0,platter_rotation=0)
        d.artwork_cache={c.geometry.size:Artwork() for c in controllers}
        try:
            for layout in ('HORIZONTAL','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R','OFF'):
                for c in controllers:
                    c.monitor_layout=layout;c.monitor_decks=controllers;c.deck_states=(state,state)
                split=512
                # The bottom readouts and side/horizontal monitor lanes are
                # touch-through overlays, including at the former clip edges.
                points=[(20,590),(990,590),(511,300),(513,300)]
                if layout.startswith('HORIZONTAL'):points += [(20,500),(990,500)]
                if layout=='VERTICAL L/R':points += [(20,300),(990,300)]
                elif layout.startswith('VERTICAL'):
                    points += [(20 if layout.endswith('LEFT') else 990,300)]
                from geometry import monitor_rects,lower_bars_top,inside
                regions=(*monitor_rects(layout), (0,lower_bars_top(),1024,600-lower_bars_top()))
                def readouts(display,*_):
                    # The fixture occupies the same lanes/bars as the real
                    # painter; the new whole-frame checks cover its contents.
                    for region in regions:display.rect(*region,overlay)
                for amount in (0,.5,1):
                    with self.subTest(layout=layout,opacity=amount):
                        controllers[0].values['scope_opacity']=amount
                        with patch('cutglass.draw_readouts',side_effect=readouts), patch.object(d,'alpha_rect',wraps=d.alpha_rect) as alpha:
                            draw(d,controllers[0],state,0)
                        dividers=[call.args for call in alpha.call_args_list if call.args[2]==1]
                        self.assertTrue(any(args[0]==512 for args in dividers),dividers)
                        with tempfile.TemporaryDirectory() as root:
                            path=Path(root)/'combined.ppm';d.screenshot(path)
                            raw=path.read_bytes().split(b'\n255\n',1)[1]
                        for x,y in points:
                            actual=tuple(raw[(y*1024+x)*3:(y*1024+x)*3+3])
                            base=colors[int(x>=split)]
                            strength=amount if any(inside(region,x,y) for region in regions) else 0
                            expected=tuple(round(a*(1-strength)+b*strength) for a,b in zip(base,overlay))
                            self.assertTrue(all(abs(a-b)<=1 for a,b in zip(actual,expected)),(x,y,actual,expected))
        finally:d.close()

    def test_lower_readouts_use_full_width_and_fit_below_every_monitor_dock(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from controls import Controls
        from cutglass import draw_readouts
        from geometry import MONITOR_LAYOUTS,performance_bottom,lower_bars_top
        from palette import deck_palette
        class Audio:
            def set(self,*args):pass
        class Draw:
            def __init__(self):self.rects=[];self.texts=[];self.profile={}
            def rect(self,*args):self.rects.append(args)
            def line(self,points,color):
                assert all(0<=x<1024 and 0<=y<600 for x,y in points)
            def text(self,x,y,text,color,scale=2):
                self.texts.append((x,y,text,scale));self.assert_bounds(x,y,text,scale)
            def assert_bounds(self,x,y,text,scale):
                assert x>=0 and x+len(text)*6*scale<=1024,(x,text,scale)
                assert y>=0 and y+7*scale<=600,(y,text,scale)
        state=SimpleNamespace(held=False,platter_held=False,playing=False,lag_seconds=0,velocity=0,error=b'',boundary=0,clipping=False,limiting=False,reduction_db=0)
        c=Controls(Audio(),lambda _:None)
        for layout in MONITOR_LAYOUTS:
            for fader in (False,True):
                for transport in (False,True):
                    c.monitor_layout=layout;c.fader_bar=fader;c.transport_bar=transport;d=Draw()
                    with patch('monitors.draw_monitors'):draw_readouts(d,c,state,deck_palette(c.theme))
                    if transport:self.assertIn((0,569,1024,31),[r[:4] for r in d.rects])
                    for x,y,text,scale in d.texts:
                        if ' IN / ' in text:self.assertLessEqual(y+7*scale,performance_bottom(layout,fader,transport))
                    if fader:self.assertIn((0,lower_bars_top(fader,transport),1024,39),[r[:4] for r in d.rects])

    def test_encoder_panel_fades_background_text_and_values_and_can_hide(self):
        from controls import Controls
        from session_controls import SessionControls
        from dj_eq import bank_rect,bank_rows,draw_bank,paint_bank
        from palette import deck_palette
        class Audio:
            def set(self,*args):pass
        d=Display();controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
        SessionControls(controllers);c=controllers[0];background=(177,91,43)
        left,top,width,height=bank_rect(c)
        def snapshot(path):
            d.screenshot(path);raw=path.read_bytes().split(b'\n255\n',1)[1]
            self.assertEqual(tuple(raw[(40*1024+30)*3:(40*1024+30)*3+3]),(255,255,255))
            return b''.join(raw[((top+y)*1024+left)*3:((top+y)*1024+left+width)*3] for y in range(height))
        try:
            with tempfile.TemporaryDirectory() as root:
                for theme in ('SILVER','PAPER'):
                    c.theme=theme;t=deck_palette(theme,0)
                    for bank in ('DJ EQ','UTILITY'):
                        c.encoder_bank=bank;images={}
                        for amount in (0,.5,1):
                            c.values['scope_opacity']=amount;d.palette['background']=background;d.clear()
                            draw_bank(d,c,t);d.rect(30,40,4,4,(255,255,255))
                            images[amount]=snapshot(Path(root)/'panel.ppm')
                        base=bytes(background)*(width*height)
                        self.assertEqual(images[0],base);self.assertNotEqual(images[1],base)
                        # The utility readout itself changes from 50% to
                        # 100%. Blend against the same content painted opaque.
                        c.values['scope_opacity']=.5;d.clear()
                        paint_bank(d,c,t,left,top,width,height,bank_rows(c))
                        d.rect(30,40,4,4,(255,255,255))
                        opaque=snapshot(Path(root)/'opaque.ppm')
                        if bank=='DJ EQ':self.assertEqual(opaque,images[1])
                        else:self.assertNotEqual(opaque,images[1])
                        self.assertTrue(all(abs(v-(a+b)/2)<=2 for v,a,b in zip(images[.5],base,opaque)))
                        c.encoder_overlay=False;d.clear();draw_bank(d,c,t);d.rect(30,40,4,4,(255,255,255))
                        self.assertEqual(snapshot(Path(root)/'hidden.ppm'),base)
                        c.encoder_overlay=True
        finally:d.close()

    def test_group_opacity_is_uniform_and_restores_canvas_after_exception(self):
        d=Display()
        try:
            d.palette['background']=(10,20,30);d.clear()
            with d.opacity(.5):
                d.rect(0,0,100,100,(210,100,50))
                d.rect(20,20,20,20,(210,100,50))
            # Overlap must not apply opacity twice. An unrelated canvas pixel
            # must remain unchanged, and an aborted layer must restore drawing.
            with self.assertRaises(ValueError):
                with d.opacity(.25):raise ValueError('Interrupted monitor draw')
            d.rect(200,200,2,2,(70,80,90))
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/'screen.ppm';d.screenshot(path)
                data=path.read_bytes().split(b'\n',3)[3]
                pixel=lambda x,y:tuple(data[(y*1024+x)*3:(y*1024+x)*3+3])
                for position in ((5,5),(25,25)):
                    self.assertTrue(all(abs(a-b)<=1 for a,b in zip(pixel(*position),(110,60,40))))
                self.assertEqual(pixel(150,150),(10,20,30))
                self.assertEqual(pixel(200,200),(70,80,90))
        finally:d.close()

    def test_speed_and_travel_popups_preserve_all_ember_deck_two_badge_pixels(self):
        from unittest.mock import patch
        from controls import Controls
        from test_controls import Audio
        from palette import deck_palette
        from tempo_ui import draw_badge,badge_rect
        from button_feedback import draw
        from settings_ui import draw_compensation_feedback
        c=Controls(Audio(),lambda _:None)
        c.deck_index=1;c.scene_view=2;c.monitor_layout='VERTICAL LEFT';c.beats=True
        c.pending_zoom_compensation=False;c.values['scope_opacity']=1
        t=deck_palette('EMBER',1);d=Display()
        try:
            with tempfile.TemporaryDirectory() as root,patch('time.monotonic',return_value=100):
                path=Path(root)/'tempo.ppm'
                def pixels():
                    d.screenshot(path)
                    return path.read_bytes().split(b'\n255\n',1)[1]
                for bpm,rpm in ((87.7,'33.33'),(118.4,'45.00')):
                    c.beat_values=((None,0),(bpm,1))
                    c.button_popup=('ENV / SPEED / DECK 2',rpm+' RPM',200)
                    d.clear();draw_badge(d,c,t);before=pixels()
                    draw(d,c,t)
                    c.button_popup=None
                    draw_compensation_feedback(d,c,t,200);after=pixels()
                    self.assertNotEqual(before,after)
                    x,y,w,h=badge_rect(c)
                    for row in range(y,y+h):
                        start=(1024*row+x)*3
                        self.assertEqual(before[start:start+3*w],after[start:start+3*w])
        finally:d.close()

    def test_performance_popups_composite_every_element_with_shared_opacity(self):
        from controls import Controls
        from test_controls import Audio
        from palette import deck_palette
        from settings_ui import draw_encoder_popup
        from button_feedback import draw as draw_button
        from unittest.mock import patch
        c=Controls(Audio(),lambda _:None);t=deck_palette(c.theme)
        c.file_info.update(names=('FIRST','SECOND','THIRD'),selected=1,current=0)
        c.button_popup=('ENV / QUARTZ','PITCH 0.00%',200)
        d=Display();base=(90,120,160)
        try:
            with tempfile.TemporaryDirectory() as root:
                def render(kind,opacity):
                    c.values['scope_opacity']=opacity;d.palette['background']=base;d.clear()
                    if kind=='button':draw_button(d,c,t)
                    else:
                        c.encoder_popup=('OP',kind,200);draw_encoder_popup(d,c,t)
                    path=Path(root)/'popup.ppm';d.screenshot(path)
                    return path.read_bytes().split(b'\n255\n',1)[1]
                for kind in ('button','pitch','source','fader_curve','track','zoom_compensation'):
                    with patch('settings_ui.time.monotonic',return_value=100),patch('button_feedback.time.monotonic',return_value=100):
                        full=render(kind,1);hidden=render(kind,0);half=render(kind,.5)
                    self.assertEqual(hidden,bytes(base)*(1024*600),kind)
                    changed=[i for i,(a,b) in enumerate(zip(full,hidden)) if a!=b]
                    self.assertGreater(len(changed),100,kind)
                    # Text, choice cards, backing and accents all fade once.
                    for i in changed[::max(1,len(changed)//1000)]:
                        error=abs(half[i]-(full[i]+hidden[i])/2)
                        if kind=='fader_curve' and error>2:
                            # SDL's software line rasterizer can shift a graph
                            # edge one pixel between window and texture targets.
                            pixel=i//3;x=pixel%1024;y=pixel//1024;channel=i%3
                            neighbors=[((y+dy)*1024+x+dx)*3+channel for dy in (-1,0,1) for dx in (-1,0,1)]
                            self.assertTrue(any(abs(half[i]-(full[j]+hidden[i])/2)<=2 for j in neighbors),(kind,i))
                        else:self.assertLessEqual(error,2,(kind,i))
        finally:d.close()

    def test_gain_cue_keeps_a_clear_empty_shape_over_bright_art_at_half_opacity(self):
        from crossfader import draw_gain_lane,draw_gain_readout,gain_cue
        d=Display()
        try:
            d.palette['background']=(240,220,200);d.clear()
            with d.opacity(.5):
                shade,label=gain_cue(0,(144,198,179))
                draw_gain_readout(d,40,40,'DECK 1 '+label,shade,0,True)
                draw_gain_lane(d,40,70,200,(144,198,179),0,True,(12,20,16))
                draw_gain_lane(d,40,100,200,(144,198,179),.1,True,(12,20,16))
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/'cue.ppm';d.screenshot(path);raw=path.read_bytes().split(b'\n255\n',1)[1]
                def pixel(x,y):return tuple(raw[(y*1024+x)*3:(y*1024+x)*3+3])
                self.assertGreater(sum(pixel(50,68))-sum(pixel(50,71)),250)
                self.assertGreater(sum(pixel(50,101))-sum(pixel(200,101)),100)
                self.assertEqual(pixel(300,71),(240,220,200))
        finally:d.close()
