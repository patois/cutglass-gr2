# SPDX-License-Identifier: MIT
"""Exact SDL software pixels and cache invalidation; no hardware claims."""
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from cutglass import draw
from display import Display
from file_browser import FileBrowser
from menu_cache import MenuCache,settings_key,settings_snapshot
from palette import deck_palette
from test_controls import Audio


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable')
        cls.previous={k:os.environ.get(k) for k in ('SDL_VIDEODRIVER','SDL_RENDER_DRIVER','GR2_SDL_LIBRARY')}
        os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library)
    @classmethod
    def tearDownClass(cls):
        for key,value in cls.previous.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    def setUp(self):
        self.d=Display();self.addCleanup(self.d.close)
        self.cache=MenuCache(self.d)
        if not self.cache.texture:self.skipTest('SDL renderer lacks target textures')
        self.c=Controls(Audio(),lambda _:None);self.c.change_view(2)
    def frame(self,cached=True):
        self.d.menu_cache=self.cache if cached else None
        draw(self.d,self.c,SimpleNamespace(),0);self.d.flush()
        pixels=(C.c_uint32*(1024*600))()
        self.assertEqual(self.d.s.SDL_RenderReadPixels(self.d.renderer,None,0x16161804,pixels,4096),0)
        raw=C.string_at(pixels,C.sizeof(pixels))
        return b''.join(raw[i::4] for i in ((0,1,2) if sys.byteorder=='little' else (1,2,3)))
    def equal(self):
        plain=self.frame(False);self.assertTrue(self.frame(True)==plain,'Cached RGB differs from uncached RGB')
        self.assertTrue(self.frame(True)==plain,'Repeated cached RGB differs from uncached RGB')
    def test_all_settings_pages_match_uncached_pixels_and_reuse_one_target(self):
        from geometry import SETTINGS_KEYS
        initial=len(self.d.textures)
        for page in range(len(SETTINGS_KEYS)):
            for level in ('CATEGORIES','ITEMS','EDIT'):
                self.c.settings_category(page,level);self.equal()
        self.assertEqual(len(self.d.textures),initial)
        self.assertGreater(self.cache.hits,0)
        self.assertEqual(self.d.renderer_info['menu_cache_bytes'],1024*600*4)
    def test_about_deck_history_and_output_changes_refresh_only_when_needed(self):
        from geometry import SETTINGS_PAGES
        self.c.settings_category(SETTINGS_PAGES.index('ABOUT'))
        self.equal()
        for name,value in [('last_deck_stats',(59.94,1,240)),('main_stats',(True,288,0)),
                           ('main_stats',(True,288,1)),('main_stats',(False,0,12)),
                           ('main_stats',(True,0,2**64-1))]:
            before=self.cache.misses
            setattr(self.c,name,value)
            self.equal()
            self.assertEqual(self.cache.misses,before+1)

    def test_live_values_focus_cameras_deck_and_palette_invalidate(self):
        c=self.c;c.settings_category(2);self.equal();misses=self.cache.misses
        c.set('level',.37);self.equal();self.assertGreater(self.cache.misses,misses)
        for change in (lambda:setattr(c,'focus','eq_trim'),lambda:setattr(c,'deck_index',1),
                       lambda:setattr(c,'theme','PAPER')):
            misses=self.cache.misses;change();self.equal();self.assertGreater(self.cache.misses,misses)
        c.settings_category(5);self.equal();misses=self.cache.misses
        c.geometry.pan_x=27;c.geometry.overview_zoom=.42
        self.equal();self.assertGreater(self.cache.misses,misses)
    def test_input_limit_usb_status_and_saver_errors_remain_live(self):
        c=self.c;c.settings_category(0);self.equal()
        c.deck_states=(SimpleNamespace(live_guard_active=True,live_requested_rate=1.1,live_effective_rate=1),)
        self.equal();misses=self.cache.misses
        c.deck_states[0].live_effective_rate=1.01;self.equal();self.assertGreater(self.cache.misses,misses)
        c.settings_category(8);self.equal();misses=self.cache.misses
        c.cue_status='DISCONNECTED';self.equal();self.assertIsNone(self.cache.key)
        c.values['mix']=.72;self.equal();self.assertIsNone(self.cache.key)
        c.settings_category(11);self.equal();misses=self.cache.misses
        c.lights=SimpleNamespace(values={},errors={},changes={},saver_supported=True,saver_error='fixture failure')
        self.equal();self.assertGreater(self.cache.misses,misses)
    def test_help_and_marker_bypass_cache_but_techno_preview_is_static(self):
        c=self.c;c.settings_category(1);c.settings_help=c.focus;self.equal()
        self.assertIsNone(self.cache.key)
        c.settings_help=None;c.marker_picker=1;self.equal();self.assertIsNone(self.cache.key)
        c.marker_picker=None;c.settings_category(3);c.theme='TECHNO'
        key=settings_key(settings_snapshot(c),deck_palette(c.theme))
        self.assertIsNotNone(key)
        self.equal();hits=self.cache.hits
        self.equal();self.assertGreater(self.cache.hits,hits)
        c.theme='SILVER'
        self.assertNotEqual(key,settings_key(settings_snapshot(c),deck_palette(c.theme)))

    def test_slide_shares_frozen_browser_index_and_survives_draft_edits(self):
        from menu_transition import menu_snapshot
        with tempfile.TemporaryDirectory() as name:
            c=self.c;c.view=3;c.browser=FileBrowser(name,root=name)
            self.addCleanup(c.browser.close)
            files=[Path(name).resolve()/f'{i}.wav' for i in range(32)]
            c.browser.set_selection(files)
            frozen=menu_snapshot(c).browser.snapshot()
            self.assertIs(frozen['selection'],c.browser.selection)
            with self.assertRaises(TypeError):frozen['selection'][files[0]]=99
            c.browser.toggle(files[0])
            self.assertEqual(frozen['selection'][files[1]],2)
            self.assertEqual(c.browser.snapshot()['selection'][files[1]],1)
            self.assertEqual(frozen['selected'],tuple(files))

    def test_moving_files_reuses_only_unchanged_pixels_and_keeps_backdrop_live(self):
        from menu_transition import MenuMotion,MenuPresentation,FILES
        from cutglass import draw_scene
        c=self.c;c.view=FILES;c.deck_index=0
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name).resolve()
            c.browser=FileBrowser(folder,root=folder)
            self.addCleanup(c.browser.close)
            browser=c.browser
            from file_browser import Entry
            row=Entry(folder/'mix.wav',False)
            browser.loading=True
            motion=MenuMotion();self.d.menu_cache=self.cache
            p=self.d.menu_presentation=MenuPresentation(self.d,motion)
            motion.sync(FILES,10)
            backgrounds=[]
            def paint(d,frame,*args):
                if frame.view==0:
                    backgrounds.append(True)
                    d.rect(0,0,1024,600,(3,4,5))
                else:draw_scene(d,frame,*args)
            def compare(cacheable=True):
                with patch('menu_transition.time.monotonic',return_value=10.14),patch('cutglass.draw_scene',side_effect=paint):
                    with patch.object(p,'_paint',wraps=p._paint) as targets:
                        changed=self.frame()
                        self.assertEqual(targets.call_count,1)
                        again=self.frame()
                        self.assertEqual(targets.call_count,1 if cacheable else 2)
                    p.ready.discard(FILES)
                    reference=self.frame()
                self.assertTrue(changed==again==reference)
            compare()
            browser.entries+=row,;browser.loading=False
            compare()
            browser.navigate(1);compare()
            browser.toggle(row.path);compare()
            browser.press('finger',row.path);compare()
            browser.press('finger');c.shift=True;compare()
            c.deck_index=1;compare()
            c.repeat='ALL';compare()
            c.button_popup=('TITLE','VALUE',11);compare(False)
            c.button_popup=None;compare()
            self.assertEqual(len(backgrounds),30)

    def test_files_exit_checks_last_displayed_rows_before_reusing_slide(self):
        from menu_transition import MenuMotion,MenuPresentation,FILES
        from cutglass import draw_scene
        from file_browser import Entry
        c=self.c;c.deck_index=0
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name).resolve()
            browser=c.browser=FileBrowser(folder,root=folder)
            self.addCleanup(browser.close)
            row=Entry(folder/'mix.wav',False)
            def paint(d,frame,*args):
                if frame.view==0:d.rect(0,0,1024,600,(3,4,5))
                else:draw_scene(d,frame,*args)
            motion=MenuMotion();self.d.menu_cache=self.cache
            p=self.d.menu_presentation=MenuPresentation(self.d,motion)
            def frame(now):
                with patch('menu_transition.time.monotonic',return_value=now),patch('cutglass.draw_scene',side_effect=paint):
                    return self.frame()
            for i,change in enumerate(('none','scan','selection','overlay','deck','reclaimed')):
                with self.subTest(change=change):
                    start=10+i
                    browser.entries=(browser.parent_entry(),row)
                    browser.loading=False;browser.set_selection(())
                    c.view=FILES;c.button_popup=None;c.deck_index=0
                    motion.sync(FILES,start);frame(start+.12)
                    if change=='scan':browser.entries+=(Entry(folder/'new.wav',False),)
                    if change=='selection':browser.toggle(row.path)
                    if change=='overlay':c.button_popup=('TITLE','VALUE',start+1)
                    if change=='deck':c.deck_index=1
                    frame(start+.25)
                    if change=='reclaimed':
                        p._paint(FILES,lambda:self.d.rect(0,0,1024,600,(255,0,0)))
                        p.ready.discard(FILES)
                    # The worker may finish another scan after the last
                    # displayed frame. Exit still shows that frozen frame.
                    browser.entries=(browser.parent_entry(),)
                    c.view=0;motion.sync(0,start+.3)
                    with patch.object(p,'_paint',wraps=p._paint) as targets:
                        actual=frame(start+.34)
                        self.assertEqual(targets.call_count,int(change!='none'))
                        self.assertTrue(frame(start+.34)==actual)
                        self.assertEqual(targets.call_count,int(change!='none'))
                    p.ready.discard(FILES);p.files_key=None
                    self.assertTrue(frame(start+.34)==actual)
                    frame(start+.55)

    def test_presented_settings_snapshot_is_taken_once_per_frame(self):
        from menu_transition import MenuMotion,MenuPresentation
        self.d.menu_cache=self.cache
        self.d.menu_presentation=MenuPresentation(self.d,MenuMotion(2))
        with patch('menu_cache.settings_snapshot',wraps=settings_snapshot) as freeze:
            self.frame()
            self.assertEqual(freeze.call_count,1)
    def test_transient_overlay_expiry_does_not_leave_cached_pixels(self):
        c=self.c;c.settings_category(2)
        baseline=self.frame(True);misses=self.cache.misses
        c.encoder_popup=('TOP1','pitch',101.)
        with patch('settings_ui.time.monotonic',return_value=100.8):self.equal()
        self.assertEqual(self.cache.misses,misses)
        with patch('settings_ui.time.monotonic',return_value=102.):self.assertEqual(self.frame(True),baseline)
    def test_browser_scan_selection_scroll_held_feedback_modifier_and_policy(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name)
            for i in range(10):(root/f'{i:02}.wav').write_bytes(b'fixture')
            browser=FileBrowser(root,root=root);self.addCleanup(browser.close);browser.open()
            deadline=time.monotonic()+2
            while browser.snapshot()['loading']:
                if time.monotonic()>deadline:self.fail('Browser scan timed out')
                time.sleep(.001)
            c=self.c;c.view=3;c.browser=browser;self.equal()
            entry=browser.snapshot()['entries'][1]
            for change in (lambda:browser.toggle(entry.path),lambda:browser.press('finger',entry.path),
                           lambda:browser.press('finger'),lambda:browser.move(8),
                           lambda:setattr(c,'shift',True),lambda:setattr(c,'repeat','ALL'),
                           lambda:browser.show_favourites()):
                misses=self.cache.misses;change();self.equal();self.assertGreater(self.cache.misses,misses)
    def test_settings_snapshot_is_detached_from_later_edits(self):
        c=self.c;c.settings_category(2);frozen=settings_snapshot(c)
        key=settings_key(frozen,deck_palette(c.theme));c.values['level']=.2;c.geometry.pan_x=99
        self.assertEqual(settings_key(frozen,deck_palette(frozen.theme)),key)
        self.assertNotEqual(frozen.values['level'],c.values['level'])
        self.assertNotEqual(frozen.geometry.pan_x,c.geometry.pan_x)
    def test_two_deck_camera_snapshot_survives_later_other_deck_edits(self):
        c=self.c;other=Controls(Audio(),lambda _:None)
        c.theme_decks=(c,other);c.visuals_linked=False;c.settings_category(5)
        frozen=settings_snapshot(c);key=settings_key(frozen,deck_palette(c.theme))
        c.geometry.pan_x=20;other.geometry.pan_x=42
        self.assertEqual(settings_key(frozen,deck_palette(c.theme)),key)
        self.assertNotEqual(frozen.theme_decks[1].geometry.pan_x,other.geometry.pan_x)

    def test_discarded_menu_frames_release_both_decks_without_cyclic_gc(self):
        import gc,weakref
        from menu_transition import menu_snapshot,guide_signature
        from session_controls import SessionControls
        pair=(self.c,Controls(Audio(),lambda _:None))
        SessionControls(pair,scene_view=2)
        enabled=gc.isenabled()
        try:
            gc.disable()
            for i,c in enumerate(pair):
                c.encoder_bank='DJ EQ'
                for c.view in (0,2,3):
                    c.help=c.view==0
                    frozen=menu_snapshot(c)
                    signature=guide_signature(frozen)
                    pair[1-i].values['eq_high']+=.1
                    self.assertEqual(guide_signature(frozen),signature)
                    self.assertNotEqual(guide_signature(c),signature)
                    refs=[weakref.ref(x) for x in (frozen,*frozen.theme_decks)]
                    del frozen
                    self.assertTrue(all(ref() is None for ref in refs))
        finally:
            if enabled:gc.enable()

    def test_settled_menu_compositor_preserves_actual_settings_and_browser_pixels(self):
        from menu_transition import MenuMotion,MenuPresentation
        for theme in ('SILVER','PAPER','RISOGRAPH'):
            self.c.theme=theme
            for page in (0,3,5,8,11):
                self.c.settings_category(page)
                self.d.menu_presentation=None;plain=self.frame(True)
                self.d.menu_presentation=MenuPresentation(self.d,MenuMotion(2))
                self.assertEqual(self.frame(True),plain,(theme,page))
        with tempfile.TemporaryDirectory() as td:
            self.c.browser=FileBrowser(td);self.c.view=3
            self.d.menu_presentation=None;plain=self.frame(True)
            self.d.menu_presentation=MenuPresentation(self.d,MenuMotion(3))
            self.assertEqual(self.frame(True),plain)

    def test_settled_guide_pixels_preserve_the_original_window_path(self):
        from menu_transition import MenuMotion,MenuPresentation,GUIDE
        from session_controls import SessionControls
        SessionControls((self.c,Controls(Audio(),lambda _:None)))
        self.c.view=0;self.c.help=True
        for theme in ('SILVER','PAPER','RISOGRAPH'):
            self.c.theme=theme
            self.d.menu_presentation=None;plain=self.frame(True)
            self.d.menu_presentation=MenuPresentation(self.d,MenuMotion(GUIDE))
            self.assertEqual(self.frame(True),plain,theme)
            self.d.clear()
            self.assertEqual(self.frame(True),plain,theme)
            self.assertEqual(self.d.renderer_info['guide_transition_cache_hits'],1)

    def test_guide_changes_match_full_redraw_without_repainting_every_knob(self):
        from menu_transition import MenuMotion,MenuPresentation,GUIDE
        from session_controls import SessionControls
        from control_guide import controls,knob
        c=self.c;SessionControls((c,Controls(Audio(),lambda _:None)))
        c.view=0;c.help=True;c.theme='SUGAR'
        presenter=MenuPresentation(self.d,MenuMotion(GUIDE))
        def compare():
            self.d.menu_presentation=None
            expected=self.frame()
            self.d.menu_presentation=presenter
            with patch('control_guide.knob',wraps=knob) as paint:
                self.assertTrue(self.frame()==expected,(c.guide_selected,c.shift,c.values['mix']))
                return paint.call_count
        self.assertEqual(compare(),16)
        c.guide_selected='PLAY'
        self.assertEqual(compare(),0)
        for item in controls(c):
            c.guide_selected=item.ident
            self.assertLessEqual(compare(),2)
        for i,mix in enumerate((0,.0001,.735,1,.5)):
            c.values.update(mix=mix,pitch=.012*i)
            c.shift=bool(i%2);c.guide_live=bool(i%3)
            c.encoder_bank='UTILITY' if i%2 else 'DJ EQ'
            c.file_info.update(mode=bool(i%2),selected=i)
            c.beat_values=((120+i,.88),(None,0))
            compare()
        c.theme='SILVER'
        self.assertEqual(compare(),16)

    def test_prepared_guide_is_invisible_and_rechecked_on_open(self):
        from menu_transition import MenuMotion,MenuPresentation,GUIDE,guide_signature
        from session_controls import SessionControls
        router=SessionControls((self.c,Controls(Audio(),lambda _:None)))
        c=self.c;c.view=0;c.help=False
        before=(dict(c.values),list(c.audio.calls),c.guide_live,c.guide_selected)
        d=self.d;d.menu_cache=self.cache;motion=MenuMotion()
        d.menu_presentation=p=MenuPresentation(d,motion)
        d.palette['background']=(32,70,90);d.clear()
        pixels=(C.c_uint32*(1024*600))()
        def screen():
            d.flush()
            self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16161804,pixels,4096),0)
            return bytes(pixels)
        window=screen();storage=len(d.textures)
        p.prepare_guide(c)
        self.assertEqual(screen(),window)
        self.assertIn(GUIDE,p.ready)
        self.assertEqual((motion.target,c.view,c.help),(0,0,False))
        self.assertEqual((c.values,c.audio.calls,c.guide_live,c.guide_selected),before)
        self.assertEqual(len(d.textures),storage)
        self.assertFalse(c.shift)
        for name in ('SHIFT','MIX'):
            router.message(dict(type='panel',event=['button',name,True],timestamp=1))
        self.assertTrue(c.help and c.shift)
        motion.sync(GUIDE,1)
        with patch('menu_transition.time.monotonic',return_value=1.1):
            p.draw(c,self.fail,lambda _:d.clear(),guide_key=guide_signature)
        self.assertEqual(d.renderer_info['guide_transition_cache_hits'],1)
        c.values['pitch']=.05
        with patch('menu_transition.time.monotonic',return_value=1.14):
            p.draw(c,lambda _:d.clear(),lambda _:d.clear(),guide_key=guide_signature)
        self.assertEqual(d.renderer_info['guide_transition_cache_misses'],1)
        router.message(dict(type='panel',event=['button','SHIFT',False],timestamp=1.15))
        with patch('menu_transition.time.monotonic',return_value=1.16):
            p.draw(c,self.fail,lambda _:d.clear(),guide_key=guide_signature)
        self.assertEqual(d.renderer_info['guide_transition_cache_misses'],2)
        self.assertFalse(p.guide_key.shifted)

    def test_guide_signature_tracks_visible_content_and_inspection_state(self):
        from menu_transition import guide_signature
        from session_controls import SessionControls
        from copy import copy
        SessionControls((self.c,Controls(Audio(),lambda _:None)))
        self.c.view=0;self.c.help=True;before=guide_signature(self.c)
        for field,value in (('guide_selected','PLAY'),('guide_live',True),('shift',True),('theme','PAPER')):
            changed=copy(self.c);setattr(changed,field,value)
            self.assertNotEqual(guide_signature(changed),before,field)
        changed=copy(self.c);changed.values=dict(self.c.values,pitch=.05)
        self.assertNotEqual(guide_signature(changed),before)
        changed.values=dict(self.c.values,mix=self.c.values['mix']+.0001)
        self.assertNotEqual(guide_signature(changed),before)

    def test_paint_exception_restores_target_and_cannot_reuse_partial_frame(self):
        self.frame(True);previous=self.d.s.SDL_GetRenderTarget(self.d.renderer)
        def fail():
            self.d.rect(1,1,15,15,(255,0,0));raise ValueError('fixture paint error')
        with self.assertRaises(ValueError):self.cache.draw(('new',),fail)
        self.assertEqual(self.d.s.SDL_GetRenderTarget(self.d.renderer),previous)
        self.assertIsNone(self.cache.key);self.equal()

    def test_unavailable_target_and_outer_clip_use_direct_drawing(self):
        self.c.settings_category(2);plain=self.frame(False)
        self.cache.texture=None
        self.assertTrue(self.frame(True)==plain);self.assertIsNone(self.cache.key)
        with self.d.clip((0,0,1024,600)):
            self.assertTrue(self.frame(True)==plain);self.assertIsNone(self.cache.key)
