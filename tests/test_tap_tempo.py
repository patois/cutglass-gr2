# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from contextlib import nullcontext
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tap_tempo import TapTempo
from tempo_ui import badge_rect,TAP,APPLY,AUTO,RESTART,CLOSE,draw_badge,draw_popup
from controls import Controls
from session_controls import SessionControls
from geometry import MONITOR_LAYOUTS,inside,monitor_rects
from palette import THEMES,deck_palette
from test_controls import Audio

class ModelTests(unittest.TestCase):
    def model(self):
        m=TapTempo();m.sync(('live','usb'),1.)
        return m
    def test_running_estimate_and_explicit_commit(self):
        m=self.model();m.tap(10);self.assertEqual(m.estimate(),(None,False,0))
        m.tap(10.5);self.assertEqual(m.estimate()[:2],(120,False))
        self.assertFalse(m.apply());self.assertEqual(m.value((98,.8)),(98,.8))
        m.tap(11);m.tap(11.5);self.assertTrue(m.apply());self.assertEqual(m.value((98,.8)),(120,1.))
    def test_bounce_missed_beat_outlier_and_pause(self):
        m=self.model()
        for t in (10,10.5,11,12,12.5,13):m.tap(t)
        self.assertEqual(m.estimate()[:2],(120,True))
        self.assertFalse(m.tap(13.01));self.assertFalse(m.tap(12.9));self.assertFalse(m.tap(float('nan')))
        m.tap(13.7);m.tap(14)
        self.assertAlmostEqual(m.estimate()[0],120)
        m.tap(20);self.assertEqual(m.count,1);self.assertIsNone(m.estimate()[0])
    def test_fractional_clock_and_source_bound_manual_speed_scaling(self):
        m=self.model();period=60/123.45
        for k in range(10):m.tap(10+k*period)
        self.assertTrue(m.apply());self.assertAlmostEqual(m.value((None,0))[0],123.45)
        m.sync(('live','usb'),1.08);self.assertAlmostEqual(m.value((None,0))[0],123.45*1.08)
        self.assertEqual(m.count,0)
        m.sync(('live','analog'),1.08);self.assertEqual(m.value((90,.8)),(90,.8))
    def test_clock_rounding_at_tap_and_tempo_boundaries(self):
        for start in (0.,10.,1000.,36000.,1.e7,1.e9):
            m=self.model()
            self.assertTrue(m.tap(start))
            self.assertFalse(m.tap(start+.15999))
            self.assertTrue(m.tap(start+.16))
            self.assertTrue(m.tap(start+3.16))
            self.assertEqual(m.count,3)
            for bpm in (30,300):
                m.restart()
                for i in range(20):
                    self.assertTrue(m.tap(start+i*60/bpm))
                    if i:
                        tempo,ready,_=m.estimate()
                        self.assertAlmostEqual(tempo,bpm,delta=.0001)
                        self.assertEqual(ready,i>=3)
    def test_clean_run_fits_all_taps_and_rejects_an_isolated_bad_beat(self):
        m=self.model()
        for i in range(13):m.tap(100+i*.5+(.024 if i==12 else 0))
        # Regression slope against beat number, with a late final tap.
        period=.5+.024*6/sum(i*i for i in range(-6,7))
        self.assertAlmostEqual(m.estimate()[0],60/period)
        m.restart()
        for t in (0,.5,1,1.5,2.2,2.5,3):m.tap(t)
        self.assertEqual(m.estimate(),(120,True,4))
    def test_out_of_range_prompt_waits_for_four_consistent_taps(self):
        from tempo_ui import tap_prompt
        for period,advice in ((.19,'ABOVE 300 BPM / TAP SLOWER'),(2.1,'BELOW 30 BPM / TAP FASTER')):
            m=self.model()
            for i in range(3):m.tap(i*period)
            self.assertIsNone(m.snapshot()['outside'])
            m.tap(3*period)
            self.assertFalse(m.apply())
            self.assertEqual(tap_prompt(m.snapshot()),'4 TAPS / '+advice)
            m.restart()
            self.assertIsNone(m.snapshot()['outside'])
    def test_jitter_rejection_and_bounded_history(self):
        m=self.model()
        for t in (0,.21,1.51,1.85,3.8):m.tap(t)
        self.assertFalse(m.estimate()[1])
        m.restart()
        for k in range(1000):m.tap(10+k*.5)
        self.assertEqual(m.count,1000);self.assertLessEqual(len(m.times),13);self.assertEqual(m.estimate()[0],120)

class RouterTests(unittest.TestCase):
    def setUp(self):
        self.c=[Controls(Audio(),lambda _:None) for _ in range(2)];self.r=SessionControls(self.c)
        self.r.update_tempos(((98,.8),(144,.9)))
    def touch(self,phase,ident,rect,stamp=10,point=None):
        x,y,w,h=rect;point=point or (x+w/2,y+h/2)
        self.r.message(dict(type='touch_contact',event=[phase,ident,*point],timestamp=stamp))
    def click(self,rect,stamp=10,ident=70):
        self.touch('down',ident,rect,stamp);self.touch('up',ident,rect,stamp+.04)
    def open(self):self.click(badge_rect(self.r.current));self.assertTrue(self.r.current.tempo_popup)
    def taps(self,bpm=120):
        for k in range(4):self.click(TAP,20+k*60/bpm,ident=k+100)
    def button(self,name,down,stamp=30):self.r.message(dict(type='panel',event=['button',name,down],timestamp=stamp))
    def test_first_number_keeps_scan_label_until_final(self):
        from unittest.mock import Mock
        c=self.r.current;d=Mock();d.ui_batch=None
        palette=deck_palette(c.theme,0);c.beats=True
        self.r.update_tempos(((123.,.8),(None,0)),hints=('SCANNING',''))
        draw_badge(d,c,palette)
        self.assertEqual(d.text.call_args_list[0].args[2],'DECK 1 / AUTO / SCANNING')
        self.assertEqual(d.text.call_args_list[1].args[2],'123.0')
        self.open();d.reset_mock();draw_popup(d,c,palette)
        self.assertIn('AUTO 123.0 BPM / STILL SCANNING',[call.args[2] for call in d.text.call_args_list])
        self.click(CLOSE)
        self.r.update_tempos(((124.,.9),(None,0)),hints=('',''))
        d.reset_mock();draw_badge(d,c,palette)
        self.assertEqual(d.text.call_args_list[0].args[2],'DECK 1 / AUTO')

    def test_status_matches_deck_without_overwriting_manual_tempo(self):
        from tempo_ui import AUTO_HELP
        from unittest.mock import Mock
        c=self.r.current;d=Mock();d.ui_batch=None
        t=deck_palette(c.theme,0);c.beats=True
        for hint,detail in AUTO_HELP.items():
            self.r.update_tempos(((None,0),(None,0)),hints=(hint,'WAITING'))
            d.reset_mock();draw_badge(d,c,t)
            label=d.text.call_args_list[0].args[2]
            self.assertEqual(label,'DECK 1 / AUTO / '+hint)
            self.assertLessEqual(len(label)*6+20,badge_rect(c)[2])
            self.open();d.reset_mock();draw_popup(d,c,t)
            self.assertIn('AUTO / '+detail,[call.args[2] for call in d.text.call_args_list])
            self.assertLessEqual(len('AUTO / '+detail)*12,624)
            self.click(CLOSE)
        self.open();self.taps();self.click(APPLY)
        d.reset_mock();draw_badge(d,c,t)
        self.assertEqual(d.text.call_args_list[0].args[2],'DECK 1 / TAP')
        self.assertEqual(d.text.call_args_list[1].args[2],'120.0')

    def test_auto_frames_skip_file_reads_and_open_binds_latest_identity(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        track=SimpleNamespace(path='current.wav',fingerprint=(1,2,3,4))
        for c in self.c:c.file_deck=SimpleNamespace(tempo_track=Mock(return_value=(True,track,False)))
        for i in range(60):
            self.assertEqual(self.r.update_tempos(((100+i,.8),(144,.9)))[0],(100+i,.8))
        for c in self.c:c.file_deck.tempo_track.assert_not_called()
        self.c[0].values['pitch']=.05
        self.open()
        self.assertEqual(self.c[0].tap_tempo.key,('file','current.wav',track.fingerprint))
        self.assertEqual(self.c[0].tap_tempo.speed,1.05)
        self.taps();self.click(APPLY)
        self.assertAlmostEqual(self.c[0].beat_values[0][0],120)
        self.c[1].file_deck.tempo_track.assert_not_called()
        track.fingerprint=(1,2,3,5)
        self.r.update_tempos()
        self.assertIsNone(self.c[0].tap_tempo.base)
        self.assertEqual(self.c[0].beat_values[0],(159,.8))

    def test_only_selected_deck_changes_and_auto_is_explicit(self):
        self.open();self.taps();self.assertEqual(self.r.current.beat_values,((98,.8),(144,.9)))
        self.click(APPLY);self.assertFalse(self.c[0].tempo_popup)
        self.assertEqual(self.c[0].beat_values,((120,1.),(144,.9)))
        self.r.select(1);self.open();self.taps(150);self.click(APPLY)
        self.assertAlmostEqual(self.r.current.beat_values[1][0],150)
        self.r.select(0);self.open();self.click(AUTO)
        self.assertEqual(self.r.current.beat_values[0],(98,.8));self.assertAlmostEqual(self.r.current.beat_values[1][0],150)
    def test_close_restart_navigation_and_source_change(self):
        self.open();self.taps();self.click(APPLY);self.open();self.taps(150)
        self.click(RESTART);self.assertEqual(self.c[0].tap_tempo.count,0);self.assertEqual(self.r.current.beat_values[0][0],120)
        self.taps(150);self.click(CLOSE);self.assertEqual(self.r.current.beat_values[0][0],120)
        self.open();self.taps();self.r.select(1)
        self.assertIsNone(self.r.tempo_owner);self.assertEqual(self.c[0].tap_tempo.count,0)
        self.c[0].source='usb';self.r.update_tempos();self.assertIsNone(self.c[0].tap_tempo.base)
    def test_source_change_with_held_apply_cannot_apply_stale_draft(self):
        self.open();self.taps();self.touch('down',10,APPLY,22)
        self.c[0].source='usb';self.r.update_tempos()
        self.touch('up',10,APPLY,23)
        self.assertIsNone(self.r.tempo_owner);self.assertIsNone(self.c[0].tap_tempo.base);self.assertFalse(self.r.contacts)
    def test_file_track_changes_clear_only_its_manual_override(self):
        for i in range(2):
            c=self.c[i];c.file_info.update(mode=True,paths=('a.wav','b.wav'),current=0)
        self.r.update_tempos()
        for i in range(2):self.r.select(i);self.open();self.taps();self.click(APPLY)
        self.c[0].file_info['current']=1;self.r.update_tempos()
        self.assertIsNone(self.c[0].tap_tempo.base);self.assertIsNotNone(self.c[1].tap_tempo.base)
    def test_manual_value_is_not_saved_in_session_preferences(self):
        import json
        from test_settings_scope import Tests as ScopeTests
        session=ScopeTests().make();session.controllers[0].tap_tempo.base=120
        saved=json.dumps(session.preference_value())
        self.assertNotIn('tap_tempo',saved);self.assertNotIn('manual_tempo',saved)
    def test_other_deck_manual_value_does_not_change_peer_detection_and_tracks_its_source_identity(self):
        self.c[0].source='other';self.r.update_tempos();self.open();self.taps();self.click(APPLY)
        self.assertEqual(self.r.current.beat_values[1],(144,.9))
        self.c[1].source='usb';self.r.update_tempos();self.assertIsNone(self.c[0].tap_tempo.base)
    def test_open_release_owned_by_pressed_deck(self):
        rect=badge_rect(self.c[0]);self.touch('down',10,rect)
        self.r.select(1);self.touch('up',10,rect)
        self.assertIsNone(self.r.tempo_owner);self.assertFalse(self.r.contacts)
    def test_navigation_cancels_pending_open_even_after_returning_to_the_same_view(self):
        rect=badge_rect(self.c[0]);self.touch('down',10,rect)
        self.button('SETTINGS',True);self.button('SETTINGS',False)
        self.button('SETTINGS',True);self.button('SETTINGS',False)
        self.touch('up',10,rect)
        self.assertIsNone(self.r.tempo_owner);self.assertFalse(self.r.contacts)
    def test_popup_contacts_are_independent_and_existing_vinyl_finger_survives(self):
        self.r.message(dict(type='touch_contact',event=['down',1,600,300],timestamp=10))
        self.assertEqual(self.c[0].contacts[1][0],'disk')
        self.open()
        for ident in (2,3,4,5):self.touch('down',ident,TAP,11)
        self.assertEqual(self.c[0].tap_tempo.count,1);self.assertEqual(len(self.r.contacts),5)
        self.touch('cancel',2,TAP,11.1);self.assertEqual(len(self.r.contacts),4)
        self.assertIn(1,self.c[0].contacts)
        for ident in (3,4,5):self.touch('up',ident,TAP,11.1)
        self.r.message(dict(type='touch_contact',event=['up',1,600,300],timestamp=11.2))
        self.assertFalse(self.r.contacts)
    def test_input_loss_and_cancelled_apply_do_not_commit(self):
        self.open();self.taps();self.touch('down',10,APPLY,22);self.touch('cancel',10,APPLY,22.1)
        self.assertIsNone(self.c[0].tap_tempo.base)
        self.touch('down',11,APPLY,23);self.r.reset_input();self.touch('up',11,APPLY,24)
        self.assertIsNone(self.c[0].tap_tempo.base);self.assertIsNone(self.r.tempo_owner)
    def test_open_cancels_timed_source_preview_and_pending_ui_but_keeps_audio_gestures(self):
        c=self.c[0];c.source_pending=c.source_cursor='usb';c.source_manual=False
        c.contacts[9]=('ui',('setting','beats'),(0,0,1024,600),True);self.r.contact_owners[9]=0
        self.open();self.assertIsNone(c.source_pending);self.assertEqual(c.contacts[9],('blocked',))
        self.r.message(dict(type='touch_contact',event=['up',9,600,300],timestamp=11))
        self.assertTrue(c.beats);self.assertTrue(c.tempo_popup)
    def test_operator_push_uses_press_time_and_shift_close_does_not_change_source(self):
        self.open()
        for k in range(4):self.button('OP_PUSH',True,20+k*.5);self.button('OP_PUSH',False,20.2+k*.5)
        self.assertEqual(self.c[0].tap_tempo.estimate()[0],120)
        self.r.message(dict(type='panel',event=['turn','OP',1],timestamp=24));self.assertIsNone(self.c[0].source_pending)
        self.button('SHIFT',True);self.button('OP_PUSH',True);self.button('SHIFT',False);self.button('OP_PUSH',False)
        self.assertIsNone(self.r.tempo_owner);self.assertIsNone(self.c[0].source_pending)
    def test_preset_close_and_aborted_recovery_chord_do_not_cue_or_toggle_play(self):
        self.open();self.c[0].audio.calls.clear()
        self.button('PLAY',True);self.button('PRESET',True);self.button('PRESET',False);self.button('PLAY',False)
        self.assertFalse(any(k in (0,1,18,37) for k,v in self.c[0].audio.calls))
        self.assertTrue(self.c[0].tempo_popup)
        self.button('PRESET',True);self.button('PRESET',False);self.assertFalse(self.c[0].tempo_popup)
    def test_hidden_counter_and_settings_do_not_capture_badge_touches(self):
        self.c[0].beats=False;self.click(badge_rect(self.c[0]));self.assertIsNone(self.r.tempo_owner)
        self.c[0].beats=True;self.c[0].change_view(2);self.click(badge_rect(self.c[0]));self.assertIsNone(self.r.tempo_owner)

class LayoutTests(unittest.TestCase):
    def test_tap_prompt_counts_down_without_promising_a_valid_tempo(self):
        from tempo_ui import tap_prompt
        m=TapTempo()
        expected=('TAP AT LEAST 4 STEADY BEATS','1 TAP / AT LEAST 3 MORE',
                  '2 TAPS / AT LEAST 2 MORE','3 TAPS / AT LEAST 1 MORE')
        for i,prompt in enumerate(expected):
            self.assertEqual(tap_prompt(m.snapshot()),prompt)
            m.tap(10+i*.5)
        self.assertEqual(tap_prompt(m.snapshot()),'4 TAPS / READY TO USE')
        m.restart()
        for t in (10,10.3,11,12.2):m.tap(t)
        self.assertEqual(tap_prompt(m.snapshot()),'4 TAPS / KEEP A STEADY BEAT')

    def test_deck_text_contrast_including_pressed_tap_surface(self):
        from tempo_ui import tempo_inks
        from palette import tint
        def luminance(rgb):
            def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
            return sum(w*linear(v/255) for w,v in zip((.2126,.7152,.0722),rgb))
        def check(fg,bg):
            a,b=sorted((luminance(fg),luminance(bg)))
            self.assertGreaterEqual((b+.05)/(a+.05),4.5,(theme,i,fg,bg))
        for theme in THEMES:
            for i in (0,1):
                t=deck_palette(theme,i)
                bg,text,dim,alpha=tempo_inks(t)
                for ink in (text,dim,t['accent']):check(ink,bg)
                pressed=tint(bg,t['accent'],alpha/255)
                for ink in (text,t['accent']):check(ink,pressed)


    def test_selected_card_and_popup_text_fit_all_palettes_and_monitor_layouts(self):
        class Drawing:
            def rect(self,x,y,w,h,*args):assert 0<=x<=x+w<=1024 and 0<=y<=y+h<=600
            def line(self,*args):pass
            def alpha_rect(self,*args):self.rect(*args)
            def text(self,x,y,word,color,scale=2):assert 0<=x<=x+len(word)*6*scale<=1024 and 0<=y<=y+7*scale<=600,(x,y,word,scale)
        c=Controls(Audio(),lambda _:None);d=Drawing();c.beat_values=((123.4,1),(98.7,1))
        for theme in THEMES:
            c.theme=theme
            for i in (0,1):
                c.deck_index=i;c.tempo_popup=True
                for layout in MONITOR_LAYOUTS:
                    c.monitor_layout=layout
                    for combined in (False,True):
                        c.scene_view=2 if combined else i
                        x,y,w,h=badge_rect(c)
                        self.assertTrue(0<=x<x+w<=1024)
                        for mx,my,mw,mh in monitor_rects(layout):self.assertFalse(x<mx+mw and x+w>mx and y<my+mh and y+h>my)
                        draw_badge(d,c,deck_palette(theme,i));draw_popup(d,c,deck_palette(theme,i))
