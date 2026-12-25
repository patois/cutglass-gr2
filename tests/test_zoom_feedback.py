# SPDX-License-Identifier: MIT
from contextlib import contextmanager
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry
from settings_ui import draw_encoder_popup
from palette import deck_palette
from session_controls import SessionControls
from test_controls import Audio

class Drawing:
    def __init__(self):self.words=[];self.rects=[];self.fades=[]
    @contextmanager
    def opacity(self,amount):self.fades.append(amount);yield
    def alpha_rect(self,*args):self.rects.append(args)
    def text(self,x,y,label,color,scale):self.words.append((x,y,label,scale))

class Tests(unittest.TestCase):
    def make(self):
        c=Controls(Audio(),lambda _:None);c.deck_index=1
        return c,Drawing(),deck_palette(c.theme,1)
    def test_compact_feedback_and_fade_then_expiry_without_audio_or_capture_changes(self):
        c,d,p=self.make()
        with patch('controls.time.monotonic',return_value=100):c.request_zoom_compensation(False)
        self.assertEqual(c.encoder_popup[2],101.1);native=list(c.audio.calls);contacts=dict(c.contacts)
        with patch('settings_ui.time.monotonic',return_value=100.1):draw_encoder_popup(d,c,p)
        self.assertEqual(len(d.words),1);self.assertEqual(d.words[0][2],'D2 ZOOM-INDEPENDENT TRAVEL OFF')
        self.assertEqual(d.rects[0][3],30);self.assertLess(d.rects[0][2],400);self.assertEqual(d.fades,[1])
        with patch('settings_ui.time.monotonic',return_value=101):draw_encoder_popup(d,c,p)
        self.assertAlmostEqual(d.fades[-1],.4)
        with patch('settings_ui.time.monotonic',return_value=102):draw_encoder_popup(d,c,p)
        self.assertEqual(len(d.words),2);self.assertEqual(c.audio.calls,native);self.assertEqual(c.contacts,contacts)
    def test_combined_travel_stays_below_an_expiring_button_result(self):
        c,d,p=self.make();c.scene_view=2
        c.button_popup=('ENV','45 RPM',100.5)
        with patch('controls.time.monotonic',return_value=100):c.request_zoom_compensation(False)
        for now in (100.1,100.8):
            with patch('settings_ui.time.monotonic',return_value=now):draw_encoder_popup(d,c,p)
        self.assertEqual([r[1] for r in d.rects],[172,172])
        with patch('controls.time.monotonic',return_value=101):c.request_zoom_compensation(True)
        with patch('settings_ui.time.monotonic',return_value=101.2):draw_encoder_popup(d,c,p)
        self.assertEqual(d.rects[-1][1],78)

    def test_active_and_pending_feedback_cancellation_and_led_follow_the_current_grip(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs);c=cs[0]
        point=c.geometry.overview_project(65,0)
        c.touch(['down',1,*point],10)
        with patch('controls.time.monotonic',return_value=100):c.request_zoom_compensation(False)
        d=Drawing();p=deck_palette(c.theme)
        with patch('settings_ui.time.monotonic',return_value=100.1):draw_encoder_popup(d,c,p)
        self.assertIn('ON > OFF / NEXT GRAB',d.words[-1][2]);self.assertTrue(r.led_state()['MOD'])
        with patch('controls.time.monotonic',return_value=100.2):c.request_zoom_compensation(True)
        with patch('settings_ui.time.monotonic',return_value=100.3):draw_encoder_popup(d,c,p)
        self.assertIsNone(c.pending_zoom_compensation);self.assertEqual(d.words[-1][2],'D1 ZOOM-INDEPENDENT TRAVEL ON')
        c.request_zoom_compensation(False);c.touch(['up',1,*point],10.01);c.apply_pending_compensation()
        self.assertFalse(r.led_state()['MOD']);self.assertFalse(c.geometry.compensates_zoom)
    def test_feedback_is_independent_of_marker_and_other_popup_visibility(self):
        c,d,p=self.make();c.scratch_guide=False;c.button_popups=False
        with patch('controls.time.monotonic',return_value=100):c.request_zoom_compensation(False)
        with patch('settings_ui.time.monotonic',return_value=100.2):draw_encoder_popup(d,c,p)
        self.assertEqual(len(d.words),1)
        for view in (2,3):
            c.view=view
            with patch('settings_ui.time.monotonic',return_value=100.3):draw_encoder_popup(d,c,p)
        self.assertEqual(len(d.words),1)
    def test_toast_has_no_touch_region_and_both_decks_keep_their_contacts(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls(cs);r.choose_view(2)
        from deck_scene import geometries
        gs=geometries(cs,0)
        for i,g in enumerate(gs):
            p=g.overview_project(65,0);r.message(dict(type='touch_contact',event=['down',10+i,*p],timestamp=10))
        owners=dict(r.contact_owners)
        with patch('controls.time.monotonic',return_value=100):cs[0].request_zoom_compensation(False)
        d=Drawing()
        with patch('settings_ui.time.monotonic',return_value=100.1):draw_encoder_popup(d,cs[0],deck_palette(cs[0].theme))
        self.assertEqual(r.contact_owners,owners)
        for i,g in enumerate(gs):
            p=g.overview_project(65,5);r.message(dict(type='touch_contact',event=['move',10+i,*p],timestamp=10.01))
        self.assertEqual(r.contact_owners,owners);self.assertTrue(all(c.record_members() for c in cs))

if __name__=='__main__':unittest.main()
