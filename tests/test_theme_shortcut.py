# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from palette import THEMES
from session_controls import SessionControls
from last_setting import validate,popup_content,ELIGIBLE
from test_controls import Audio


class Tests(unittest.TestCase):
    def setUp(self):
        self.cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        self.r=SessionControls(self.cs)
    def button(self,name,down):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def turn(self,delta):self.r.message(dict(type='panel',event=['turn','OP',delta],timestamp=10.1))
    def remember(self,key,deck=0):
        c=self.cs[deck];c.change_view(2);c.remember_setting(key);c.change_view(0)
        self.r.sync_shared(deck)
    def chord(self,delta):
        self.button('SETTINGS',True);self.turn(delta);self.button('SETTINGS',False)
    def test_pickup_shortcut_wraps_both_directions_on_saved_deck(self):
        self.remember('cartridge',1)
        self.chord(1);self.assertEqual(self.cs[1].cartridge,'PHONO III')
        self.chord(-2);self.assertEqual(self.cs[1].cartridge,'PHONO')
        self.assertEqual(self.cs[0].cartridge,'DIGITAL')
    def test_press_shows_current_then_turns_cycle_default_theme(self):
        self.button('SETTINGS',True)
        self.assertEqual(self.cs[0].theme,'SILVER');self.assertEqual(self.cs[0].quick_setting_popup['key'],'theme')
        self.assertEqual(popup_content(self.cs[0],self.cs[0].quick_setting_popup),('SCHEME','SILVER','GLOBAL / CHOICE'))
        self.turn(-1);self.assertEqual([c.theme for c in self.cs],[THEMES[1]]*2)
        self.turn(1);self.assertEqual([c.theme for c in self.cs],['SILVER']*2)
        self.turn(1);self.assertEqual([c.theme for c in self.cs],[THEMES[-1]]*2)
        self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,0)
        self.assertFalse(self.cs[0].settings_hold_used)
    def test_normal_press_and_shift_export_retain_press_time_ownership(self):
        self.button('SETTINGS',True);self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,2)
        self.assertIsNone(self.cs[0].quick_setting_popup)
        self.button('SETTINGS',True);self.button('SETTINGS',False);self.assertEqual(self.cs[0].view,0)
        called=[];self.cs[0].activate=lambda action:called.append(action)
        self.button('SHIFT',True);self.button('SETTINGS',True);self.button('SHIFT',False)
        self.turn(-1);self.assertEqual(self.cs[0].theme,'SILVER')
        self.button('SETTINGS',False);self.assertEqual(called,['SAVE'])
    def test_settings_cursor_and_draft_survive(self):
        c=self.cs[0];c.change_view(2);c.settings_category(3);c.open_marker_picker();c.marker_picker=3
        context=(c.view,c.settings_page,c.settings_level,c.settings_index,c.focus,c.marker_picker)
        self.chord(-2)
        self.assertEqual((c.view,c.settings_page,c.settings_level,c.settings_index,c.focus,c.marker_picker),context)
        self.assertEqual(c.theme,THEMES[2])
    def test_binding_and_press_owner_survive_focus_change(self):
        self.remember('tracking',1);before=self.cs[0].tracking
        self.button('SETTINGS',True);self.r.select(1);self.turn(-1);self.button('SETTINGS',False)
        self.assertEqual(self.cs[0].tracking,before);self.assertEqual(self.cs[1].tracking,not before)
        title,value,kind=popup_content(self.cs[0],self.cs[0].quick_setting_popup)
        self.assertEqual((value,kind),('DIRECT','DECK 2 / TOGGLE'))
        self.assertTrue(title)
    def test_input_loss_cancels(self):
        self.button('SETTINGS',True);self.r.reset_input();self.turn(-1);self.button('SETTINGS',False)
        self.assertEqual([c.theme for c in self.cs],['SILVER']*2)
        self.assertIsNone(self.cs[0].quick_setting_popup)
    def test_load_dialog_and_guide_inspection_do_not_adjust(self):
        c=self.cs[0];c.load_question=('fixture',)
        self.button('SETTINGS',True);self.turn(-1);self.assertEqual(c.theme,'SILVER')
        self.r.reset_input();c.help=True;c.guide_live=False
        self.chord(-1);self.assertEqual(c.theme,'SILVER')
    def test_performance_edits_and_actions_do_not_replace_last_item(self):
        self.remember('black_vinyl');c=self.cs[0]
        c.turn('TOP1',1,12);self.assertEqual(c.last_setting['key'],'black_vinyl')
        c.change_view(2)
        for key in ('copy_vinyl','reset_all','camera_d1_reset','calibration'):c.remember_setting(key)
        self.assertEqual(c.last_setting['key'],'black_vinyl')
        c.change_view(0);self.chord(-1)
        self.assertTrue(c.black_vinyl);self.assertTrue(self.cs[1].black_vinyl)
        self.assertEqual(popup_content(c,c.quick_setting_popup)[1:],('ON','GLOBAL / TOGGLE'))
        self.chord(1);self.assertFalse(c.black_vinyl)
    def test_camera_family_choice_changes_and_shares(self):
        self.remember('camera_family');self.chord(-1)
        self.assertEqual([c.camera_family for c in self.cs],['TWO DECKS']*2)
        self.assertEqual(popup_content(self.cs[0],self.cs[0].quick_setting_popup)[1],'TWO DECKS')
        self.chord(1);self.assertEqual(self.cs[0].camera_family,'SINGLE')
    def test_linked_monitor_value_uses_remembered_deck_as_edit_source(self):
        self.remember('scope_gain',1)
        for c in self.cs:c.link_scope_gain=True
        before=self.cs[1].values['scope_gain'];self.chord(-1)
        self.assertGreater(self.cs[1].values['scope_gain'],before)
        self.assertEqual(self.cs[0].values['scope_gain'],self.cs[1].values['scope_gain'])
    def test_linked_camera_retains_saved_family_when_performance_family_differs(self):
        c=self.cs[1];c.camera_family='SINGLE';self.remember('camera_d2_zoom',1)
        for deck in self.cs:deck.visuals_linked=True;deck.camera_family='TWO DECKS'
        self.r.scene_view=2;self.r.publish_view()
        before=c.geometry.overview_zoom;combined=c.combined_zoom
        self.chord(-1)
        self.assertGreater(c.geometry.overview_zoom,before)
        self.assertEqual(self.cs[0].geometry.overview_zoom,c.geometry.overview_zoom)
        self.assertEqual(c.combined_zoom,combined);self.assertEqual(c.camera_family,'TWO DECKS')
    def test_numeric_changes_owning_deck_with_live_popup_value(self):
        self.remember('mass',1);c=self.cs[1];old=c.values['mass']
        self.chord(-1);self.assertGreater(c.values['mass'],old)
        self.assertNotEqual(c.values['mass'],self.cs[0].values['mass'])
        title,value,kind=popup_content(self.cs[0],self.cs[0].quick_setting_popup)
        self.assertIn('MASS',title);self.assertEqual(kind,'DECK 2 / VALUE');self.assertIn('G',value)
    def test_actual_setting_edits_remember_and_push_does_not_change_live_mode(self):
        c=self.cs[0];c.change_view(2);c.setting('black_vinyl');c.change_view(0)
        self.assertEqual(c.last_setting['key'],'black_vinyl')
        called=[];c.action=lambda name:called.append(name)
        self.button('SETTINGS',True);self.button('OP_PUSH',True);self.button('OP_PUSH',False);self.button('SETTINGS',False)
        self.assertNotIn('file_mode',called);self.assertEqual(c.view,0)
    def test_all_adjustable_keys_have_feedback_and_safe_edit_path(self):
        for key in sorted(ELIGIBLE):
            with self.subTest(key=key):
                self.setUp();self.remember(key);self.chord(-1)
                if key!='source':
                    title,value,detail=popup_content(self.cs[0],self.cs[0].quick_setting_popup)
                    self.assertTrue(title);self.assertIsInstance(value,str);self.assertIn(' / ',detail)
    def test_corrupt_saved_binding_falls_back_and_restore_keeps_valid_binding(self):
        for bad in (None,[],{'key':[]},{'key':'reset_all'},{'key':False}):self.assertEqual(validate(bad)['key'],'theme')
        c=self.cs[0];c.change_view(2)
        c.restore(dict(last_setting=dict(key='mass',deck=1,camera_family='TWO DECKS'),values=dict(mass=.2)))
        self.assertEqual(c.last_setting,dict(key='mass',deck=1,camera_family='TWO DECKS'))
    def test_unselected_source_target_retains_preview_timeout(self):
        from test_source_preview import Tests as SourceTests
        fixture=SourceTests();fixture.setUp();session=fixture.s
        a,b=session.controllers;b.change_view(2);b.remember_setting('source');b.change_view(0)
        session.router.sync_shared(1);session.router.select(0)
        b.source_cursor='other';b.source_pending='other'
        session.router.message(dict(type='panel',event=['button','SETTINGS',True],timestamp=9))
        self.assertIsNone(b.source_pending);self.assertIsNone(b.source_cursor)
        self.assertEqual(a.encoder_popup[:2],('DECK2','source'))
        for event in (['turn','OP',-1],['button','SETTINGS',False]):
            session.router.message(dict(type='panel',event=event,timestamp=10))
        self.assertEqual(b.source_pending,'usb');self.assertEqual(b.source,'analog')
        self.assertEqual(a.encoder_popup[0],'DECK2')
        session.poll_sources(b.encoder_popup[2]-.01);self.assertEqual(b.source,'analog')
        session.poll_sources(b.encoder_popup[2]+.01);self.assertEqual(b.source,'usb')
    def test_feedback_draws_name_new_value_and_scope_type(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from settings_ui import draw_encoder_popup
        from palette import PALETTES
        self.remember('black_vinyl');self.chord(-1);texts=[]
        d=SimpleNamespace(opacity=lambda _:nullcontext(),alpha_rect=lambda *args:None,
                          text=lambda x,y,label,*args:texts.append(label))
        draw_encoder_popup(d,self.cs[0],PALETTES[self.cs[0].theme])
        self.assertIn('ON',texts);self.assertIn('GLOBAL / TOGGLE',texts)
        self.assertEqual(texts[0],popup_content(self.cs[0],self.cs[0].quick_setting_popup)[0])
    def test_popup_release_between_visibility_check_and_draw_uses_snapshot(self):
        from contextlib import contextmanager
        from types import SimpleNamespace
        from settings_ui import draw_encoder_popup
        from palette import PALETTES
        self.remember('black_vinyl');self.chord(-1);c=self.cs[0];texts=[]
        @contextmanager
        def opacity(_):
            c.quick_setting_popup=None
            yield
        d=SimpleNamespace(opacity=opacity,alpha_rect=lambda *args:None,
                          text=lambda x,y,label,*args:texts.append(label))
        draw_encoder_popup(d,c,PALETTES[c.theme]);self.assertIn('ON',texts)
    def test_hold_hint_waits_400ms_for_regular_and_source_targets(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from settings_ui import draw_encoder_popup
        from palette import PALETTES
        for key in ('theme','source'):
            with self.subTest(key=key):
                self.setUp();self.remember(key);c=self.cs[0]
                d=SimpleNamespace(opacity=lambda _:nullcontext())
                with patch('last_setting.time.monotonic',return_value=100):
                    self.button('SETTINGS',True)
                with patch('settings_ui.draw_last_setting_popup') as quick,patch('settings_ui._draw_encoder_popup') as route:
                    for stamp in (100,100.399):
                        with patch('settings_ui.time.monotonic',return_value=stamp):draw_encoder_popup(d,c,PALETTES[c.theme])
                    quick.assert_not_called();route.assert_not_called()
                    with patch('settings_ui.time.monotonic',return_value=100.4):draw_encoder_popup(d,c,PALETTES[c.theme])
                    self.assertEqual(quick.call_count+route.call_count,1)
    def test_shown_hold_hint_consumes_release_without_operator_turn(self):
        from unittest.mock import patch
        for key in ('theme','source'):
            for duration in (.4,.8,3.):
                with self.subTest(key=key,duration=duration):
                    self.setUp();self.remember(key);c=self.cs[0];before=c.theme,c.source
                    with patch('last_setting.time.monotonic',return_value=100):self.button('SETTINGS',True)
                    with patch('last_setting.time.monotonic',return_value=100+duration):self.button('SETTINGS',False)
                    self.assertEqual(c.view,0);self.assertEqual((c.theme,c.source),before)
                    self.assertFalse(c.settings_hold_used)
                    self.assertNotIn('SETTINGS',c.pressed)
                    with patch('last_setting.time.monotonic',return_value=110):self.button('SETTINGS',True)
                    with patch('last_setting.time.monotonic',return_value=110.1):self.button('SETTINGS',False)
                    self.assertEqual(c.view,2)

    def test_quick_press_cancels_hint_and_turn_bypasses_delay(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from settings_ui import draw_encoder_popup
        from palette import PALETTES
        c=self.cs[0];d=SimpleNamespace(opacity=lambda _:nullcontext())
        with patch('last_setting.time.monotonic',return_value=100):self.button('SETTINGS',True)
        with patch('last_setting.time.monotonic',return_value=100.1):self.button('SETTINGS',False)
        with patch('settings_ui.draw_last_setting_popup') as draw,patch('settings_ui.time.monotonic',return_value=101):
            draw_encoder_popup(d,c,PALETTES[c.theme]);draw.assert_not_called()
        self.assertEqual(c.view,2);c.change_view(0)
        with patch('last_setting.time.monotonic',return_value=200):self.button('SETTINGS',True)
        with patch('last_setting.time.monotonic',return_value=200.1):self.turn(-1)
        with patch('settings_ui.draw_last_setting_popup') as draw,patch('settings_ui.time.monotonic',return_value=200.1):
            draw_encoder_popup(d,c,PALETTES[c.theme]);draw.assert_called_once()
        self.assertEqual(c.theme,THEMES[1]);self.assertEqual(c.settings_popup_after,0)
    def test_shortcut_hints_and_change_feedback_are_hidden_inside_settings(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from settings_ui import draw_encoder_popup
        from palette import PALETTES
        for key in ('theme','source'):
            with self.subTest(key=key):
                self.setUp();self.remember(key);c=self.cs[0];c.change_view(2)
                d=SimpleNamespace(opacity=lambda _:nullcontext())
                self.button('SETTINGS',True)
                self.assertIsNone(c.quick_setting_popup);self.assertIsNone(c.encoder_popup)
                self.turn(-1)
                if key=='source':c.encoder_popup=('DECK1','source',float('inf'))
                with patch('settings_ui.draw_last_setting_popup') as quick,patch('settings_ui._draw_encoder_popup') as route:
                    draw_encoder_popup(d,c,PALETTES[c.theme]);quick.assert_not_called();route.assert_not_called()
                self.button('SETTINGS',False);self.assertEqual(c.view,2)
        self.assertEqual(self.cs[0].settings_popup_after,0)
    def test_global_preference_round_trip(self):
        from test_settings_scope import Tests as ScopeTests
        from session_app import normalize_preferences
        session=ScopeTests().make();a,b=session.controllers
        b.change_view(2);b.remember_setting('mass');session.router.sync_shared(1)
        prefs=session.preference_value();self.assertEqual(prefs['global_settings']['last_setting']['deck'],1)
        self.assertTrue(all('last_setting' not in d for d in prefs['decks']))
        for deck in normalize_preferences(prefs)[1]:
            c=Controls(Audio(),lambda _:None);c.restore(deck);self.assertEqual(c.last_setting['key'],'mass');self.assertEqual(c.last_setting['deck'],1)

if __name__=='__main__':unittest.main()
