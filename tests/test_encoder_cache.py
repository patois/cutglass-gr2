# SPDX-License-Identifier: MIT
"""Exact legend pixels across cache hits, edits and failure paths."""
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from display import Display
from dj_eq import draw_bank
from menu_cache import OverlayCache
from palette import THEMES,deck_palette
from test_controls import Audio


class CacheFixture(unittest.TestCase):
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
    def setUp(self):
        self.d=Display();self.addCleanup(self.d.close);self.cache=OverlayCache(self.d,opaque=True)
        if not self.cache.texture:self.skipTest('SDL target texture unavailable')
        self.c=Controls(Audio(),lambda _:None)
        self.c.theme_decks=(self.c,Controls(Audio(),lambda _:None))
    def frame(self,cached=True):
        d=self.d;d.encoder_cache=self.cache if cached else None
        d.palette['background']=(41,83,127);d.clear()
        d.rect(700,50,220,210,(200,140,90))
        draw_bank(d,self.c,deck_palette(self.c.theme,getattr(self.c,'deck_index',0)));d.flush()
        pixels=(C.c_uint32*(1024*600))()
        self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,pixels,4096),0)
        return bytes(pixels)
    def equal(self):
        plain=self.frame(False)
        self.assertEqual(plain,self.frame(True));self.assertEqual(plain,self.frame(True))

class Tests(CacheFixture):
    def test_all_palettes_banks_modifiers_and_opacities_preserve_pixels(self):
        c=self.c
        for theme in THEMES:
            c.theme=theme
            for bank in ('UTILITY','DJ EQ'):
                c.encoder_bank=bank
                for opacity in (.01,.4449072297567816,.5,.99,1):
                    c.values['scope_opacity']=opacity;self.equal()
            c.shift=True;self.equal();c.shift=False
    def test_cache_hit_skips_paint_and_edits_invalidate(self):
        c=self.c;c.encoder_bank='DJ EQ';c.values['scope_opacity']=.45
        self.equal();misses=self.cache.misses
        with patch('dj_eq.paint_bank',side_effect=AssertionError('repainted stable legend')):
            self.frame(True)
        for change in (lambda:c.values.update(eq_high=.31),
                       lambda:c.theme_decks[1].values.update(eq_trim=.72),
                       lambda:setattr(c,'eq_type','ISOLATOR'),
                       lambda:setattr(c,'encoder_bank','UTILITY'),
                       lambda:setattr(c,'cue_source','DECK 2'),
                       lambda:setattr(c,'shift',True),
                       lambda:setattr(c,'monitor_layout','VERTICAL RIGHT')):
            change();self.equal();self.assertGreater(self.cache.misses,misses);misses=self.cache.misses
        # Utility includes the visible opacity percentage. A fractional
        # change within the same displayed percent reuses the legend.
        c.values['scope_opacity']=.2;self.equal();self.assertEqual(self.cache.misses,misses+1)
        c.values['scope_opacity']=.201;self.equal();self.assertEqual(self.cache.misses,misses+1)
        for key in ('encoder_overlay',):
            setattr(c,key,False);self.equal();setattr(c,key,True);self.equal()
        c.values['scope_opacity']=0;self.equal()
    def test_full_opacity_legend_uses_cache_without_repainting(self):
        self.c.values['scope_opacity']=1;self.equal();misses=self.cache.misses
        with patch('dj_eq.paint_bank',side_effect=AssertionError('repainted opaque legend')):
            self.frame(True)
        self.assertEqual(self.cache.misses,misses)
    def test_unavailable_target_clip_and_failed_paint_restore_drawing(self):
        self.c.values['scope_opacity']=.45;self.equal()
        previous=self.d.s.SDL_GetRenderTarget(self.d.renderer)
        def fail():
            self.d.rect(1,1,15,15,(255,0,0));raise ValueError('paint failure')
        with self.assertRaises(ValueError):self.cache.draw(('new',),(1,1,15,15),.45,fail)
        self.assertEqual(self.d.s.SDL_GetRenderTarget(self.d.renderer),previous)
        self.assertIsNone(self.cache.key);self.equal()
        with self.d.clip((720,70,260,150)):self.equal()
        self.cache.texture=None;self.equal()

class BatchTests(CacheFixture):
    def test_opaque_batch_avoids_target_changes_until_detents_settle(self):
        from performance_batch import PerformanceBatch
        d=self.d;c=self.c
        if not d.geometry_text:self.skipTest('SDL geometry unavailable')
        d.deck_colors=((220,40,60),(30,155,250))
        c.encoder_overlay=True;c.values['scope_opacity']=1
        batch=PerformanceBatch(d)
        for bank in ('DJ EQ','UTILITY'):
            c.encoder_bank=bank
            misses=self.cache.misses
            for i in range(10):
                c.values.update(eq_high=-i*.05,slip=i*.02)
                d.ui_batch=None
                reference=self.frame(False)
                d.ui_batch=batch
                self.assertEqual(self.frame(True),reference)
                self.assertEqual(self.cache.misses,misses)
            self.assertEqual(self.frame(True),reference)
            self.assertEqual(self.cache.misses,misses+1)
            with patch('dj_eq.paint_bank',side_effect=AssertionError('repainted stable legend')):
                self.assertEqual(self.frame(True),reference)
            c.values['scope_opacity']=.44
            c.values.update(eq_high=-.8,slip=.8)
            self.equal()
            self.assertEqual(self.cache.misses,misses+2)
            c.values['scope_opacity']=1

class HeaderTests(Tests):
    def test_full_opacity_legend_uses_cache_without_repainting(self):
        self.equal();misses=self.cache.misses
        with patch('cutglass.draw_header',side_effect=AssertionError('repainted opaque header')):
            self.frame(True)
        self.assertEqual(self.cache.misses,misses)
    def setUp(self):
        super().setUp();self.cache=OverlayCache(self.d,name='header',opaque=True)
    def frame(self,cached=True):
        from cutglass import draw_header
        from types import SimpleNamespace
        from live_edge import feedback
        d=self.d;c=self.c;s=SimpleNamespace(live_guard_active=False)
        t=deck_palette(c.theme)
        d.palette['background']=(41,83,127);d.clear()
        paint=lambda:draw_header(d,c,s,t)
        key=(tuple(t.items()),getattr(c,'deck_index',None),getattr(c,'scene_view',None),c.focus,
             tuple(c.values[k] for k in ('pitch','rpm','torque','brake','level')),feedback(s))
        if cached:self.cache.draw(key,(0,0,1024,32),1,paint)
        else:paint()
        d.flush();pixels=(C.c_uint32*(1024*600))()
        self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,pixels,4096),0)
        return bytes(pixels)
    def test_all_palettes_banks_modifiers_and_opacities_preserve_pixels(self):
        for theme in THEMES:
            self.c.theme=theme
            for deck in (0,1):
                self.c.deck_index=deck
                for scene in (0,1,2):
                    self.c.scene_view=scene;self.equal()
        for key in ('pitch','rpm','torque','brake','level'):
            self.c.values[key]+=.01;self.c.focus=key;self.equal()
    def test_cache_hit_skips_paint_and_edits_invalidate(self):
        self.equal();misses=self.cache.misses
        with patch('cutglass.draw_header',side_effect=AssertionError('repainted stable header')):
            self.frame(True)
        self.c.values['pitch']+=.01;self.frame(True);self.assertEqual(self.cache.misses,misses+1)
