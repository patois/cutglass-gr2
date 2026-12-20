# SPDX-License-Identifier: MIT
import copy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import SETTINGS_KEYS,settings_rows
from palette import deck_palette
from scratch_markers import MARKER_STYLES,MARKER_CARDS,MARKER_BACK,draw_marker_picker
from session_controls import SessionControls
from session_app import PerformanceSession
from test_controls import Audio


class Tests(unittest.TestCase):
    def setUp(self):
        self.audio=Audio();self.c=Controls(self.audio,lambda _:None)
        self.c.change_view(2);self.c.settings_category(3);self.audio.calls.clear()
    def push(self,shift=False):
        self.c.button('SHIFT',shift);self.c.button('OP_PUSH',True)
        self.c.button('SHIFT',False);self.c.button('OP_PUSH',False)
    def tap(self,rect,ident=1,cancel=False):
        x,y,w,h=rect;self.c.touch(['down',ident,x+w/2,y+h/2],10)
        self.c.touch(['cancel' if cancel else 'up',ident,x+w/2,y+h/2],10.1)
    def test_position_touch_operator_global_restore_and_audio_independence(self):
        from scratch_markers import MARKER_POSITIONS,marker_radii
        rect=dict(settings_rows(3))['marker_position'];before=copy.deepcopy(self.c.values)
        self.assertEqual(self.c.marker_position,'OUTER')
        for expected in ('INNER','LABEL','OUTER'):
            self.tap(rect);self.assertEqual(self.c.marker_position,expected)
        self.c.focus='marker_position';self.c.settings_level='EDIT'
        self.c.turn('OP',-1,12);self.assertEqual(self.c.marker_position,'INNER')
        self.c.turn('OP',-8,13);self.assertEqual(self.c.marker_position,'LABEL')
        self.c.turn('OP',1,14);self.assertEqual(self.c.marker_position,'INNER')
        self.c.button('SHIFT',True);self.c.turn('OP',1,15);self.c.button('SHIFT',False)
        self.assertEqual(self.c.marker_position,'OUTER')
        other=Controls(Audio(),lambda _:None);router=SessionControls((self.c,other))
        self.c.marker_position='LABEL';router.sync_shared(0);self.assertEqual(other.marker_position,'LABEL')
        session=PerformanceSession.__new__(PerformanceSession);session.controllers=(self.c,other);session.router=router;session.deferred_routes=None
        session.audio=SimpleNamespace(mix=.5);session.browsers=[SimpleNamespace(snapshot=lambda:{'path':Path('/tmp')})]*2
        saved=session.preference_value();decks=__import__('session_app').normalize_preferences(saved)[1]
        restored=Controls(Audio(),lambda _:None);restored.restore(decks[0]);self.assertEqual(restored.marker_position,'LABEL')
        restored.restore({'marker_position':'INVALID'});self.assertEqual(restored.marker_position,'OUTER')
        self.assertEqual(self.c.values,before);self.assertFalse(self.audio.calls)
        from theme_layouts import layout
        from palette import PALETTES
        for theme in PALETTES:
            for side in (0,1):
                spec=layout(theme,side)
                for radius in (87.3,125.4,150.8):
                    from labels import paper_radius
                    label=paper_radius(radius)
                    bounds={p:marker_radii(radius,label,p) for p in MARKER_POSITIONS}
                    self.assertLess(bounds['LABEL'][1],label)
                    self.assertGreater(bounds['INNER'][0],label)
                    self.assertLess(bounds['INNER'][1],bounds['OUTER'][0])
                    self.assertLess(bounds['OUTER'][1],radius)

    def test_renamed_card_opens_five_previews_and_touch_commits_without_audio_edits(self):
        from settings_ui import NAMES
        self.assertEqual(NAMES['marker_style'],'SCRATCH MARKER');self.assertEqual(len(MARKER_STYLES),5)
        original=(copy.deepcopy(self.c.values),copy.deepcopy(self.c.geometry.__dict__))
        rect=dict(settings_rows(3))['marker_style']
        for i,name in enumerate(MARKER_STYLES):
            self.tap(rect);self.assertIsNotNone(self.c.marker_picker)
            self.tap(MARKER_CARDS[i]);self.assertEqual(self.c.marker_style,name);self.assertIsNone(self.c.marker_picker)
        self.assertEqual((self.c.values,self.c.geometry.__dict__),original);self.assertFalse(self.audio.calls)
    def test_operator_draft_cancel_and_press_time_shift(self):
        self.c.settings_index=SETTINGS_KEYS[3].index('marker_style');self.push()
        self.assertEqual(self.c.marker_picker,0)
        self.c.turn('OP',-3,10);self.assertEqual(self.c.marker_picker,3);self.assertEqual(self.c.marker_style,'LINE')
        self.push(True);self.assertIsNone(self.c.marker_picker);self.assertEqual(self.c.marker_style,'LINE')
        self.c.open_marker_picker();self.c.turn('OP',-2,11);self.push()
        self.assertEqual(self.c.marker_style,'ARROW');self.assertFalse(self.audio.calls)
    def test_cancelled_contacts_back_and_input_loss_do_not_apply_draft(self):
        self.c.open_marker_picker();self.tap(MARKER_CARDS[4],cancel=True)
        self.assertIsNotNone(self.c.marker_picker);self.assertEqual(self.c.marker_style,'LINE')
        self.tap(MARKER_BACK);self.assertIsNone(self.c.marker_picker)
        self.c.open_marker_picker();self.c.turn('OP',-4,10);self.c.reset_input()
        self.assertIsNone(self.c.marker_picker);self.assertEqual(self.c.marker_style,'LINE')
    def test_one_cancelled_contact_does_not_cancel_another_choice(self):
        self.c.open_marker_picker()
        def event(phase,ident,card):
            x,y,w,h=MARKER_CARDS[card];self.c.touch([phase,ident,x+w/2,y+h/2],10)
        event('down',1,1);event('down',2,4);event('cancel',1,1)
        self.assertIn(2,self.c.contacts);event('up',2,4)
        self.assertEqual(self.c.marker_style,'TAPE')
    def test_deck_switch_cancels_pending_modal_and_delayed_confirm(self):
        other=Controls(Audio(),lambda _:None);r=SessionControls((self.c,other))
        self.c.open_marker_picker();self.c.turn('OP',-3,10);self.c.button('OP_PUSH',True)
        r.select_settings_deck(1);self.c.button('OP_PUSH',False)
        self.assertIsNone(self.c.marker_picker);self.assertEqual((self.c.marker_style,other.marker_style),('LINE','LINE'))
    def test_visual_scope_and_persistence_keep_count_and_nonvisual_state(self):
        other=Controls(Audio(),lambda _:None);r=SessionControls((self.c,other))
        self.c.marker_style='DOT';r.sync_shared(0);self.assertEqual(other.marker_style,'DOT')
        self.c.visuals_linked=True;r.sync_shared(0);self.assertEqual(other.marker_style,'DOT')
        self.c.values['record_lines']=0;self.c.file_info.update(repeat='OFF',order='FORWARD',seed=42)
        other.file_info.update(repeat='OFF',order='FORWARD',seed=42)
        session=PerformanceSession.__new__(PerformanceSession);session.controllers=(self.c,other);session.router=r;session.deferred_routes=None
        session.audio=SimpleNamespace(mix=.5);session.browsers=[SimpleNamespace(snapshot=lambda:{'path':Path('/tmp')})]*2
        r.sync_shared(0);saved=session.preference_value();restored=Controls(Audio(),lambda _:None);restored.restore(__import__('session_app').normalize_preferences(saved)[1][0])
        self.assertEqual(restored.marker_style,'DOT');self.assertEqual(restored.values['record_lines'],0)
        restored.restore({'marker_style':'INVALID','values':{'record_lines':4}})
        self.assertEqual(restored.marker_style,'LINE');self.assertEqual(restored.values['record_lines'],4)
    def test_picker_previews_use_each_real_style_and_current_label(self):
        class Drawing:
            vinyl_preview_base=object();vinyl_preview_tint=object()
            record_labels={'SILVER/1':object()}
            def __init__(self):self.audio=self;self.styles=[];self.labels=[]
            def text(self,*args):pass
            def rect(self,*args):pass
            def blit(self,texture,*args,**kwargs):
                if texture is self.record_labels['SILVER/1']:self.labels.append(texture)
            def scratch_marker_vertices(self,*args):self.styles.append(args[-1]);return None,6
            def colored_vertices(self,*args):pass
        self.c.open_marker_picker();d=Drawing();draw_marker_picker(d,self.c,deck_palette(self.c.theme))
        self.assertEqual(d.styles,list(MARKER_STYLES));self.assertEqual(len(d.labels),5)


if __name__=='__main__':unittest.main()
