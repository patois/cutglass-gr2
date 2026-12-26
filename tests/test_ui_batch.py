# SPDX-License-Identifier: MIT
"""Exact offscreen SDL pixels, order, bounded storage and renderer fallback."""
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import random
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Display,text_vertices
from ui_batch import CAPACITY,VERTEX_BYTES
from performance_batch import PerformanceBatch as UiBatch


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable')
        cls.environment=patch.dict(os.environ,dict(
            SDL_VIDEODRIVER=os.environ.get('CUTGLASS_TEST_VIDEO_DRIVER','dummy'),
            SDL_RENDER_DRIVER=os.environ.get('CUTGLASS_TEST_RENDERER','software'),
            GR2_SDL_LIBRARY=library))
        cls.environment.start()
    @classmethod
    def tearDownClass(cls):cls.environment.stop()
    def image(self,paint,batch=True,capacity=CAPACITY,fail=False,display_type=Display):
        d=display_type()
        d.ui_batch=None
        if batch:
            if not d.geometry_text:d.close();self.skipTest('SDL geometry unavailable')
            d.ui_batch=UiBatch(d,capacity)
        seen=[];geometry=d.geometry_text
        if fail and batch:
            def reject(*args):seen.append(True);return -1
            d.geometry_text=reject
        elif fail:d.geometry_text=None
        try:
            d.palette['background']=(37,71,109);d.clear();paint(d);d.flush()
            output=(C.c_uint32*(1024*600))()
            self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,output,4096),0)
            if fail and batch:self.assertTrue(seen);self.assertIsNone(d.ui_batch);self.assertIsNone(d.geometry_text)
            return bytes(output)
        finally:d.close()
    def same(self,paint,**kwargs):
        self.assertEqual(self.image(paint,False,fail=kwargs.get('fail',False)),self.image(paint,True,**kwargs))
    def test_guide_label_vertices_and_fallback(self):
        from display import GLYPHS
        from performance_batch import guide_text,ink_table,label_vertices
        for color in ((14,255,90),(-1,511,260)):
            for scale in (1,1.5,2):
                args=(-12,103,''.join(GLYPHS)+'☀',scale,color)
                self.assertEqual(label_vertices(*args),bytes(text_vertices(*args)))
        for i in range(600):label_vertices(i,25,'?',1,(i,30,90))
        self.assertLessEqual(label_vertices.cache_info().currsize,512)
        self.assertLessEqual(ink_table.cache_info().currsize,16)
        def paint(d):
            d.deck_colors=((220,45,177),(121,208,92))
            for i,scale in enumerate((1,1.5,2)):
                guide_text(d,30.5,40+i*24,'focus deck 2 / deck 1 / BPM',(235,242,242),scale)
        self.same(paint)
        self.same(paint,capacity=36)
        self.same(paint,capacity=36,fail=True)

    def test_projected_pitch_matches_separate_marks_and_readouts(self):
        import struct
        from artwork import draw_pitch,overview_pitch,pitch_panel
        from palette import THEMES
        def paint(d,reference=False):
            d.deck_colors=((220,45,177),(121,208,92))
            for i,theme in enumerate(THEMES):
                for side in range(2):
                    x,y=106+202*(i%5),12+150*(i//5)
                    scale=.47 if side else 1.18
                    transform=(x-210*scale-88*side+.6,y-37*scale+.8,scale,scale)
                    pitch=-.0 if side else .083
                    commands=overview_pitch(transform,f'{theme}/{side+1}',struct.pack('=d',pitch),
                                            10 if not side else 8,theme in ('ARCADE','8BIT'),True)
                    # Use the same contrasting shape in place of a texture.
                    d.blit=lambda thumb,*bounds:d.rect(*bounds,(200,210,220))
                    draw_pitch(d,None,iter(commands) if reference else commands)
        for fail in (False,True):
            expected=self.image(lambda d:paint(d,True),False,fail=fail)
            for capacity in (CAPACITY,60):
                self.assertEqual(self.image(paint,capacity=capacity,fail=fail),expected)
        self.assertLessEqual(pitch_panel.cache_info().currsize,4)

    def test_badges_preserve_single_ink_for_every_palette(self):
        from cutglass import mix_badge,badge_commands
        from palette import THEMES,deck_palette
        def paint(d,reference=False):
            for row,theme in enumerate(THEMES):
                for col in range(8):
                    index,selected,limited=col%2,(col//2)%2,col>=4
                    active=index==selected
                    t=deck_palette(theme,selected)
                    d.deck_colors=(t['live'],t['vinyl'])
                    x,y=6+col*100,4+row*28
                    if reference:
                        ink=d.deck_colors[index]
                        d.rect(x,y,78,26,ink if active else t['panel'])
                        if not active:d.rect(x,y+24,78,2,ink)
                        text=f'D{index+1} LIMIT' if limited else f'DECK {index+1}'
                        scale=2 if active and not limited else 1
                        d.text_run(x+(78-len(text)*6*scale+scale)//2,y+(26-7*scale)//2,
                                   text,t['ink'] if active else ink,scale)
                    else:mix_badge(d,(x+.7,y+.1,78,26),index,selected,t,limited)
        expected=self.image(lambda d:paint(d,True),False)
        for capacity in (CAPACITY,60,30):
            self.assertEqual(self.image(paint,capacity=capacity),expected)
        self.assertLessEqual(badge_commands.cache_info().currsize,32)

    def test_mix_focus_matches_opaque_pixels_with_clipping_and_fallback(self):
        from cutglass import mix_badge,mix_focus
        from palette import deck_palette
        def paint(d):
            for i,theme in enumerate(('PAPER','SUGAR')):
                t=deck_palette(theme,i)
                d.deck_colors=(t['live'],t['vinyl'])
                mix_focus(d,i,60,964,569,t)
                for n in range(4):
                    mix_badge(d,(212.75+512*i,44+n*30,78,26),i,n%2,t,n>=2)
        self.same(paint)
        self.same(paint,capacity=60)
        self.same(paint,fail=True)
        pixels=self.image(paint)
        def rgb(x,y):
            start=(1024*y+x)*4
            return tuple(reversed(pixels[start:start+3]))
        for i,theme in enumerate(('PAPER','SUGAR')):
            t=deck_palette(theme,i)
            edge=62 if not i else 961
            self.assertEqual(rgb(edge,36),t['accent'])
            self.assertEqual(rgb(edge,566),t['accent'])
            self.assertEqual(rgb(edge,300),(37,71,109))
            self.assertEqual(rgb(213+512*i,45+30*i),t['accent'])
            self.assertEqual(rgb(213+512*i,45+30*(1-i)),t['panel'])
            inks={rgb(x,y) for x in range(212+512*i,290+512*i) for y in range(44+30*i,70+30*i)}
            self.assertEqual(inks,{t['accent'],t['ink']})

    def test_tempo_panel_matches_direct_lines_and_text_through_flush_and_failure(self):
        from tempo_ui import draw_badge
        from controls import Controls
        from test_controls import Audio
        from palette import deck_palette
        c=Controls(Audio(),lambda _:None);c.beats=True
        def paint(d,second='ORBITAL'):
            for i,theme in enumerate(('SILVER',second)):
                c.deck_index=i;c.scene_view=2
                t=deck_palette(theme,i);d.deck_colors=(t['live'],t['vinyl'])
                c.tap_tempo.base=120 if i else None
                c.beat_values=((None,0),(123.4,1))
                d.text(i*512,38,'UNDERLAY',(122,137,19),2)
                draw_badge(d,c,t)
                d.rect(30+i*512,57,9,10,(67,20,180))
        self.same(lambda d:paint(d,'PAPER'))
        self.same(paint)
        self.same(paint,capacity=270)
        self.same(paint,capacity=30)
        self.same(paint,fail=True)
        def clipped(d):
            with d.clip((17,44,551,66)):paint(d)
        self.same(clipped)

    def test_monitor_heads_and_badge_rules_include_endpoints_on_window_and_target(self):
        from performance_batch import labeled_line
        ink=(237,204,21)
        def paint(d):
            d.deck_colors=((180,91,145),(213,175,79))
            def group():
                d.rect(0,0,800,400,(14,65,194))
                labeled_line(d,4,272,56,272,ink,((6,277,'0',ink,1),(4,370,'128.0 BPM',ink,1)))
                labeled_line(d,512.,51,512.,91,ink,((303,88,'-112.3 MS',ink,1),))
                labeled_line(d,665.75,90.25,743.75,90.25,ink,((672,73,'DECK 2',ink,1),))
                d.text(501,120,'AFTER',(126,167,241),1)
            group()
            with d.opacity(.47):group()
            with d.clip((5,77,717,197)):group()
        self.same(paint)
        self.same(paint,capacity=96)
        self.same(paint,capacity=12)
        self.same(paint,fail=True)

    def test_interleaved_colors_text_lines_clipping_opacity_and_clears(self):
        def paint(d):
            for i in range(20):
                d.rect(i*7-20,13+i*5,170-i,19,((i*71)%256,(i*19)%256,90))
                d.text(i*7,15+i*5,'DECK 1 / DECK 2 +123.4%',(245,190,115),1.5 if i%2 else 1)
            with d.clip((17,20,183,117)):
                d.rect(0,0,500,500,(60,110,170))
                d.text(9,49,'CLIPPED / MIX',(255,250,240),2)
                with d.clip((50,50,53,24)):d.rect(0,0,500,500,(150,80,40))
                d.line(((0,0),(190,140)),(255,255,255))
            with d.opacity(.47):
                d.rect(33,71,200,90,(100,130,160));d.text(27,101,'OPAQUE + ALPHA',(251,190,220),2)
                d.alpha_rect(71,81,91,51,(70,90,110),113)
            d.text(14,290,'AFTER TARGET RESTORE',(173,234,211),2)
        self.same(paint)
    def test_random_rectangles_degenerate_sizes_and_every_glyph(self):
        def paint(d):
            rng=random.Random(741)
            for i in range(200):
                d.rect(rng.uniform(-20,1010),rng.uniform(-20,590),rng.randrange(-5,120),rng.randrange(-5,80),tuple(rng.randrange(256)for _ in range(3)))
                if i%13==0:d.text(11,i*2,'0123456789 / ABCDEFGHIJKLMNOPQRSTUVWXYZ',(193,211,219),1)
        self.same(paint)
    def test_capacity_flush_and_oversized_text_keep_all_pixels(self):
        def paint(d):
            for i in range(120):
                d.rect(i*7,8,7,30,(20,i,100));d.text(i*7,41,str(i),(210,230,250),1)
            d.text(-50,100,'LONG TEXT / '*80,(250,220,180),1.5)
        self.same(paint,capacity=30)
    def test_failed_geometry_replays_every_queued_primitive_in_order(self):
        def paint(d):
            d.rect(7,11,190,60,(110,70,30));d.text(7,11,'FALLBACK',(245,250,230),2)
            d.rect(21,27,42,19,(20,80,160));d.text(21,27,'OK',(255,255,255),1)
        self.same(paint,fail=True)
    def test_empty_text_and_exception_discard_keep_queue_bounded(self):
        d=Display();d.ui_batch=UiBatch(d,30)
        try:
            for _ in range(1000):d.text(0,0,'',(0,0,0),1)
            self.assertEqual(d.ui_batch.count,0);self.assertFalse(d.ui_batch.commands)
            d.text(20,40,'DISCARD',(255,255,255),2);d.rect(10,20,30,40,(20,30,40))
            d.discard_pending();self.assertEqual(d.ui_batch.count,0);self.assertFalse(d.ui_batch.commands)
            self.assertEqual(C.sizeof(d.ui_batch.storage),30*VERTEX_BYTES)
        finally:d.close()
    def test_ui_failure_during_mesh_flush_preserves_the_mesh_fallback(self):
        for kind in ('vertices','quad','additive'):
            def paint(d):
                d.rect(7,11,190,60,(110,70,30));d.text(7,11,'FALLBACK',(245,250,230),2)
                vertices=text_vertices(20,30,'X',2,(230,240,250))
                if kind=='vertices':self.assertFalse(d.textured_vertices(None,vertices,6))
                elif kind=='quad':self.assertFalse(d.textured_quad(None,((20,20),(70,25),(65,60),(15,55))))
                else:self.assertIsNone(d.additive_vertices(vertices,6))
            with self.subTest(kind=kind):self.same(paint,fail=True)
    def test_compatible_ui_commands_need_one_submission(self):
        d=Display();d.ui_batch=UiBatch(d);calls=[];original=d.geometry_text
        def record(*args):calls.append(args[3]);return original(*args)
        d.geometry_text=record
        try:
            for i in range(30):
                d.rect(5,5+i*12,60,10,(30+i,80,110));d.text(70,5+i*12,'ACTIVE '+str(i),(220,245,250),1)
            self.assertFalse(calls);d.flush();self.assertEqual(len(calls),1)
            self.assertLessEqual(C.sizeof(d.ui_batch.storage),163800)
        finally:d.close()
    def test_settings_and_control_guide_keep_their_complete_pixels(self):
        from controls import Controls
        from cutglass import draw
        from geometry import SETTINGS_KEYS
        from test_controls import Audio
        c=Controls(Audio(),lambda _:None)
        from session_controls import SessionControls
        SessionControls([c,Controls(Audio(),lambda _:None)])
        for theme in ('SILVER','PAPER','8BIT','TECHNO'):
            c.theme=theme;c.change_view(2)
            for page in range(len(SETTINGS_KEYS)):
                for level in ('CATEGORIES','ITEMS','EDIT'):
                    with self.subTest(theme=theme,page=page,level=level):
                        c.settings_category(page,level);self.same(lambda d:draw(d,c,SimpleNamespace(),0))
            c.change_view(0);c.help=True
            self.same(lambda d:draw(d,c,SimpleNamespace(),0));c.help=False
    def test_transport_panel_keeps_source_colors_and_replays_on_failure(self):
        from controls import Controls
        from cutglass import draw_readouts
        from palette import deck_palette
        from test_controls import Audio
        c=Controls(Audio(),lambda _:None)
        c.fader_bar=False;c.transport_bar=True;c.values['scope_opacity']=0
        c.source='other';c.pickup=True
        state=SimpleNamespace(held=False,platter_held=True,lag_seconds=123.,velocity=-64.)
        def paint(d):
            d.deck_colors=((170,70,30),(10,240,40))
            draw_readouts(d,c,state,deck_palette(c.theme))
        self.same(paint)
        self.same(paint,fail=True)
        self.same(paint,capacity=30)

    def test_variable_transport_fields_match_scalar_glyphs_and_replay(self):
        from performance_batch import transport_vertices,transport_text,transport_glyph
        for n in range(-64000,64001,113):
            text=f'{n/10:+.1f}% SPEED'
            ink=(240,230,220)
            self.assertEqual(transport_vertices(466,578,text,ink),bytes(text_vertices(466,578,text,2,ink)))
        self.assertLessEqual(transport_vertices.cache_info().currsize,64)
        self.assertLessEqual(transport_glyph.cache_info().currsize,512)
        def paint(d):
            d.deck_colors=((170,70,30),(10,240,40))
            for i,text in enumerate(('FILE 9999:59:59','FILE 4:32.7','-0.18 S','-237.4% SPEED','+0.0% SPEED')):
                transport_text(d,270,30+i*18,text,(199,210,210))
        self.same(paint)
        self.same(paint,fail=True)
        self.same(paint,capacity=30)

    def test_startup_keeps_direct_fallback_and_existing_batch_limits(self):
        from ui_batch import UiBatch as Original
        from performance_batch import prepare
        d=Display()
        try:
            d.ui_batch=None
            prepare(d)
            self.assertIsNone(d.ui_batch)
            d.ui_batch=Original(d,60)
            d.rect(0,0,10,10,(30,40,50))
            previous=d.ui_batch
            prepare(d)
            self.assertEqual(previous.count,0)
            self.assertIsInstance(d.ui_batch,UiBatch)
            self.assertEqual(d.ui_batch.capacity,60)
            current=d.ui_batch
            prepare(d)
            self.assertIs(d.ui_batch,current)
        finally:d.close()

    def test_short_mixed_rectangles_are_one_untextured_submission(self):
        def paint(d):
            with d.clip((6,11,330,490)):
                d.rect(-20,5,120,402,(40,20,10))
                d.rect(-20,5,120,18,(225,144,31))
                d.rect(30,18,40,120,(120,90,8))
                d.rect(55,20,19,45,(225,144,31))
        self.same(paint)
        self.same(paint,fail=True)
        self.same(paint,capacity=18)
        d=Display();d.ui_batch=UiBatch(d);calls=[];geometry=d.geometry_text
        def submit(*args):
            calls.append((args[1],args[3]))
            return geometry(*args)
        d.geometry_text=submit
        try:
            paint(d)
            self.assertEqual(calls,[(None,24)])
        finally:d.close()

    def test_large_solid_runs_keep_the_compact_integer_path(self):
        d=Display();d.ui_batch=UiBatch(d);calls=[];geometry=d.geometry_text;fill=d.s.SDL_RenderFillRects
        def triangles(*args):calls.append(('triangles',args[3]));return geometry(*args)
        def rectangles(*args):calls.append(('rectangles',args[2]));return fill(*args)
        d.geometry_text=triangles;d.s.SDL_RenderFillRects=rectangles
        try:
            for i in range(9600):d.rect(i%128*8,i//128*8,6,6,(78,145,116))
            d.text(30,40,'AFTER SOLID RUN',(245,250,230),1);d.flush()
            self.assertEqual(calls,[('rectangles',9600),('triangles',len('AFTER SOLID RUN')*6)])
        finally:d.close()
    def test_popup_bounds_and_opaque_batches_match_full_layer(self):
        from controls import Controls
        from settings_ui import draw_encoder_popup
        from button_feedback import draw as draw_button
        from palette import deck_palette
        from test_controls import Audio
        from performance_batch import PerformanceDisplay
        c=Controls(Audio(),lambda _:None)
        c.deck_index=1;c.scene_view=2;c.monitor_layout='VERTICAL LEFT';c.beats=True
        c.file_info.update(names=('A','B','C'*100,'D','E'),selected=2,current=0,queued_track=4)
        c.button_popup=('ENV / SPEED / DECK 2','33.33 RPM',float('inf'))
        c.button_popups=True;c.route_error='BLOCKED '*10
        t=deck_palette('EMBER',1)
        for key in ('button','pitch','source','route_error','fader_curve','zoom_compensation','track','queued_track','quick'):
            c.source_preview_error=c.route_error if key=='route_error' else ''
            c.file_info['queued_track']=2 if key=='queued_track' else 4
            c.quick_setting_popup=dict(key='black_vinyl',deadline=float('inf')) if key=='quick' else None
            c.encoder_popup=('OP',key,float('inf'))
            paint=draw_button if key=='button' else draw_encoder_popup
            for opacity in (.445,1.):
                c.values['scope_opacity']=opacity
                def reference(d):
                    d.opacity_region=lambda amount,bounds:d.opacity(amount)
                    paint(d,c,t)
                with self.subTest(key=key,opacity=opacity):
                    expected=self.image(reference,False)
                    actual=self.image(lambda d:paint(d,c,t),display_type=PerformanceDisplay)
                    self.assertTrue(expected==actual)

    def test_bounded_panel_opacity_matches_full_canvas_compositing(self):
        from controls import Controls
        from session_controls import SessionControls
        from dj_eq import draw_bank
        from palette import deck_palette
        from test_controls import Audio
        c=Controls(Audio(),lambda _:None);SessionControls([c,Controls(Audio(),lambda _:None)])
        for theme in ('SILVER','PAPER','8BIT','TECHNO'):
            c.theme=theme
            for bank in ('DJ EQ','UTILITY'):
                c.encoder_bank=bank
                for kind in ('CLASSIC','ISOLATOR'):
                    c.eq_type=kind;c.shift=kind=='ISOLATOR'
                    for amount in (0.,.445,1.):
                        c.values['scope_opacity']=amount
                        def reference(d):
                            d.opacity_region=lambda opacity,bounds:d.opacity(opacity)
                            draw_bank(d,c,deck_palette(theme))
                        with self.subTest(theme=theme,bank=bank,kind=kind,opacity=amount):
                            self.assertEqual(self.image(reference,False),self.image(lambda d:draw_bank(d,c,deck_palette(theme)),True))
    def test_offscreen_opacity_region_preserves_exception_and_canvas(self):
        def paint(d):
            with self.assertRaises(ValueError):
                with d.opacity_region(.4,(2000,2000,20,20)):raise ValueError('aborted layer')
            d.rect(30,40,50,60,(110,150,210))
        self.same(paint)
    def test_idle_animations_keep_pixels_and_generation_progress(self):
        from screen_saver_visuals import SaverVisuals,Life
        for kind in ('BLANK','GAME OF LIFE','BOUNCING VINYL'):
            def paint(d):
                pixels=(C.c_uint32*16)(*([0xff306080]*16));texture=d.texture(4,4,pixels)
                saver=SaverVisuals();c=SimpleNamespace(screen_saver_type=kind)
                def record(display,index,x,y,size,angle,elapsed):display.blit(texture,x,y,size,size,angle)
                with patch('screen_saver_visuals.Life',side_effect=lambda:Life(seed=12)),patch('screen_saver_visuals.random.randrange',return_value=1),patch('saver_art.draw',side_effect=record):
                    for now in (0.,.25,.5,1.25,2.):saver.draw(d,c,now,0.)
                if kind=='GAME OF LIFE':self.assertEqual(saver.life.generation,4)
            with self.subTest(kind=kind):self.same(paint)


if __name__=='__main__':unittest.main()
