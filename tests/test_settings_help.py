# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import textwrap
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import SETTINGS_KEYS,settings_rows,settings_help_rect
from settings_ui import HINTS,help_limits,help_default,draw_settings_help
from palette import deck_palette
from test_controls import Audio
from session_controls import SessionControls

class Drawing:
    def __init__(self):self.words=[];self.scales=[]
    def rect(self,*args):pass
    def text(self,x,y,s,color,scale):self.words.append(s);self.scales.append(scale)

class Tests(unittest.TestCase):
    def setUp(self):
        self.clock=patch('controls.time.monotonic',return_value=100);self.now=self.clock.start();self.addCleanup(self.clock.stop)
        self.c=Controls(Audio(),lambda _:None);self.c.change_view(2);self.c.settings_category(1)
    def tap(self,p,ident=1,cancel=False):
        self.c.touch(['down',ident,*p],10)
        self.c.touch(['cancel' if cancel else 'up',ident,*p],10.1)
    def open_help(self,key):
        x,y,w,h=dict(settings_rows(self.c.settings_page))[key];self.tap((x+w-24,y+h-18))
    def test_marker_count_tap_cycles_once_and_preserves_drag_and_help(self):
        c=self.c;c.settings_category(3);x,y,w,h=dict(settings_rows(3))['record_lines'];point=(x+80,y+40)
        for start in range(9):
            c.set('record_lines',start);self.tap(point);self.assertEqual(c.values['record_lines'],(start+1)%9)
        old=c.values['record_lines'];self.tap(point,cancel=True);self.assertEqual(c.values['record_lines'],old)
        self.open_help('record_lines');self.assertEqual(c.values['record_lines'],old)
        self.assertEqual(c.settings_help_key(),'record_lines');c.reset_input()
        c.touch(['down',1,*point],10);c.touch(['move',1,point[0]+105,point[1]],10.1)
        changed=c.values['record_lines'];c.touch(['up',1,point[0]+105,point[1]],10.2)
        self.assertEqual(changed,old+2);self.assertEqual(c.values['record_lines'],changed)
        c.touch(['down',1,*point],11);c.touch(['up',1,x+w+10,y+40],11.1)
        self.assertEqual(c.values['record_lines'],changed)
    def test_idle_never_opens_help_for_any_setting(self):
        c=self.c
        for page,keys in enumerate(SETTINGS_KEYS):
            c.settings_category(page)
            for key in keys:
                c.focus=key
                for now in (100,106,10000):
                    self.now.return_value=now
                    self.assertIsNone(c.settings_help_key())
    def test_explicit_help_persists_until_interaction_without_changing_value(self):
        c=self.c;original=dict(c.values);self.open_help('pitch_range')
        self.assertEqual(c.settings_help_key(),'pitch_range');self.now.return_value=10000
        self.assertEqual(c.settings_help_key(),'pitch_range');self.assertEqual(c.values,original)
        x,y,_,_=settings_help_rect(1,'pitch_range');self.tap((x+20,y+20))
        self.assertIsNone(c.settings_help_key());self.assertEqual(c.values,original);self.assertEqual(c.pitch_range,8)
    def test_encoder_dismisses_help_and_continues_existing_edit(self):
        c=self.c;c.focus='mass';c.settings_level='EDIT';old=c.values['mass']
        self.open_help('mass');self.assertEqual(c.settings_level,'EDIT')
        c.turn('OP',-1,10)
        self.assertIsNone(c.settings_help_key());self.assertGreater(c.values['mass'],old)
    def test_dismissed_help_stays_closed_after_revisits_and_deck_changes(self):
        c=self.c;other=Controls(Audio(),lambda _:None);router=SessionControls((c,other))
        self.open_help('pitch_range');c.button('SHIFT',True);c.button('SHIFT',False)
        c.settings_category(3);c.settings_category(1);c.focus='pitch_range'
        self.now.return_value=100000;self.assertIsNone(c.settings_help_key())
        c.change_view(0);c.change_view(2);c.settings_category(1);c.focus='pitch_range'
        self.assertIsNone(c.settings_help_key())
        router.select(1);other.change_view(2);other.settings_category(1);other.focus='pitch_range'
        self.assertIsNone(other.settings_help_key())
    def test_explicit_help_can_reopen_and_cancel_does_not_leave_popup(self):
        for _ in range(2):
            self.open_help('pitch_range');self.assertEqual(self.c.settings_help_key(),'pitch_range')
            self.c.reset_input();self.assertIsNone(self.c.settings_help_key())
        x,y,w,h=dict(settings_rows(1))['pitch_range'];self.tap((x+w-24,y+h-18),cancel=True)
        self.assertIsNone(self.c.settings_help_key())
    def test_help_is_suppressed_outside_settings_and_in_other_modals(self):
        c=self.c
        for change in (lambda:c.change_view(0),lambda:c.change_view(3),lambda:setattr(c,'calibrating',True),lambda:setattr(c,'load_question',('question',))):
            c.change_view(2);c.calibrating=False;self.open_help('pitch_range');change()
            self.assertIsNone(c.settings_help_key())
    def test_every_setting_has_help_values_and_meaningful_defaults_in_compact_font(self):
        c=self.c
        for page,keys in enumerate(SETTINGS_KEYS):
            for key in keys:
                self.assertTrue(HINTS[key],key);self.assertTrue(help_limits(c,key),key)
                c.settings_category(page);self.open_help(key)
                d=Drawing();draw_settings_help(d,c,deck_palette(c.theme))
                self.assertTrue(any('Now:' in s for s in d.words),key)
                self.assertTrue(any('Values:' in s for s in d.words),key)
                self.assertEqual(any('Default:' in s for s in d.words),help_default(c,key) is not None,key)
                self.assertTrue(all(scale in (1.5,2) for scale in d.scales))
    def test_marker_chooser_question_mark_shows_pending_style_without_applying_it(self):
        c=self.c;c.open_marker_picker();c.turn('OP',-2,10)
        self.assertIsNone(c.settings_help_key());self.tap((972,36))
        self.assertEqual(c.settings_help_key(),'marker_style')
        d=Drawing();draw_settings_help(d,c,deck_palette(c.theme))
        self.assertTrue(any('ARROW PREVIEW / SAVED LINE' in s for s in d.words))
        self.assertEqual(c.marker_style,'LINE');c.reset_input();self.assertIsNone(c.settings_help_key())
    def test_defaults_are_factory_values_and_actions_have_no_invented_defaults(self):
        c=self.c;c.pitch_range=10;c.values['level']=.2
        self.assertEqual(help_default(c,'pitch_range'),'+/- 8%');self.assertEqual(help_default(c,'level'),'80%')
        self.assertEqual(help_default(c,'mass'),'140.0G');self.assertEqual(help_default(c,'source'),'ANALOG')
        c.deck_index=1;self.assertEqual(help_default(c,'source'),'USB')
        for key in ('playlist','track','calibration','reset_camera','actual_size'):
            self.assertIsNone(help_default(c,key))
    def test_help_centers_on_settings_cards_and_fits_its_text(self):
        for page,keys in enumerate(SETTINGS_KEYS):
            for key in keys:
                x,y,w,h=settings_help_rect(page,key);cx,cy,cw,ch=dict(settings_rows(page))[key]
                self.assertLess(w*h,180000);self.assertGreaterEqual(x,0);self.assertLessEqual(x+w,1024)
                self.assertGreaterEqual(y,0);self.assertLessEqual(y+h,600)
                rows=[rect for _,rect in settings_rows(page)]
                left=min(rx for rx,ry,rw,rh in rows);right=max(996,max(rx+rw for rx,ry,rw,rh in rows))
                top=min(ry for rx,ry,rw,rh in rows);bottom=max(ry+rh for rx,ry,rw,rh in rows)
                self.assertEqual(x+w/2,(left+right)/2);self.assertEqual(y+h/2,(top+bottom)/2)
                self.assertGreaterEqual(x,224)
                self.assertLessEqual(len(textwrap.wrap(HINTS[key],40)),5,key)
                self.assertLessEqual(len(textwrap.wrap('Values: '+help_limits(self.c,key),40)),3,key)

    def test_view_link_card_explains_scope_and_exclusions_in_camera(self):
        from settings_ui import draw_settings
        self.assertNotIn('visuals_linked',SETTINGS_KEYS[3]);self.assertIn('visuals_linked',SETTINGS_KEYS[5])
        c=self.c;c.settings_category(5);c.focus='visuals_linked';d=Drawing()
        draw_settings(d,c,deck_palette(c.theme))
        for label in ('VIEW LINK','ZOOM / PAN / MARKERS / BPM','SCOPE STYLE / GAIN / WINDOW'):
            self.assertIn(label,d.words)
        self.assertIn('PER DECK: PALETTE / MONITOR LAYOUT / OPACITY / ENCODER PANEL / BARS',d.words)
        self.open_help('visuals_linked');self.assertEqual(c.settings_help_key(),'visuals_linked')

    def test_question_mark_toggles_open_help_closed_on_press_and_release(self):
        self.open_help('pitch_range');self.assertEqual(self.c.settings_help_key(),'pitch_range')
        self.open_help('pitch_range');self.assertIsNone(self.c.settings_help_key())
        self.open_help('pitch_range');self.assertEqual(self.c.settings_help_key(),'pitch_range')
        self.c.open_marker_picker();self.tap((972,36));self.assertEqual(self.c.settings_help_key(),'marker_style')
        self.tap((972,36));self.assertIsNone(self.c.settings_help_key())
    def test_fractional_font_fallback_rounds_rectangles_without_changing_spacing(self):
        from display import text_quads,text_vertices
        quads=text_quads(10,20,'AB',1.5);self.assertEqual(quads[1][1].x-quads[0][1].x,9)
        vertices=text_vertices(10,20,'AB',1.5,(255,255,255))
        self.assertEqual(len(vertices),12);self.assertAlmostEqual(vertices[1].x,17.5)

    def test_help_copy_has_supported_punctuation_in_the_bitmap_font(self):
        from display import GLYPHS
        for key,text in HINTS.items():
            self.assertFalse(set(text.upper())-GLYPHS.keys(),key)
