# SPDX-License-Identifier: MIT
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,settings_keys,settings_rows,GLOBAL_PAGES,DECK_PAGES
from session_controls import SessionControls
from session_app import normalize_preferences
from settings_scope import scope
from test_controls import Audio
import test_settings_scope
from test_file_controls import Deck

class Tests(unittest.TestCase):
    def make(self):
        cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
        return cs,SessionControls(cs)
    def press(self,r,name,shift=False):
        if shift:r.message(dict(type='panel',event=['button','SHIFT',True]))
        r.message(dict(type='panel',event=['button',name,True]))
        if shift:r.message(dict(type='panel',event=['button','SHIFT',False]))
        r.message(dict(type='panel',event=['button',name,False]))
    def test_dynamic_global_camera_columns_and_explicit_family(self):
        cs,r=self.make();a,b=cs;a.change_view(2);a.settings_category(5)
        self.assertIn(5,GLOBAL_PAGES);self.assertNotIn(5,DECK_PAGES)
        keys=settings_keys(a);self.assertEqual(len(keys),13)
        for key in ('camera_d1_zoom','camera_d2_zoom'):self.assertIn(key,keys)
        self.assertEqual(scope('camera_d2_zoom',a),'DECK 2 CAMERA')
        before=[deepcopy(c.values) for c in cs];single=b.geometry.overview_zoom
        a.set('camera_d1_zoom',.6);self.assertEqual(a.geometry.overview_zoom,.6);self.assertEqual(b.geometry.overview_zoom,single)
        a.camera_family='TWO DECKS';a.set('camera_d2_pan_y',50)
        self.assertEqual(b.combined_pan_y,50);self.assertEqual(a.combined_pan_y,0);self.assertEqual(b.geometry.pan_y,0)
        a.setting('visuals_linked');r.sync_shared(0)
        self.assertEqual(len(settings_keys(a)),8);self.assertIn('camera_both_zoom',settings_keys(a))
        a.set('camera_both_zoom',.5);self.assertEqual([c.combined_zoom for c in cs],[.5,.5])
        self.assertEqual([c.geometry.overview_zoom for c in cs],[.6,.6])
        a.camera_family='SINGLE';a.set('camera_both_zoom',10)
        self.assertEqual([c.geometry.overview_zoom for c in cs],[1,1]);self.assertEqual([c.combined_zoom for c in cs],[.5,.5])
        self.assertEqual([c.values for c in cs],before)
        for linked in (False,True):
            a.visuals_linked=linked
            rows=settings_rows(5,a);self.assertEqual([k for k,_ in rows],list(settings_keys(a)))
            for k,(x,y,w,h) in rows:self.assertTrue(x>=224 and x+w<=1024 and y+h<=540,k)
    def test_zoom_cap_restores_legacy_camera_and_clamps_both_edit_paths(self):
        g=Geometry.from_preferences(dict(zoom=4,overview_zoom=3));self.assertEqual((g.zoom,g.overview_zoom),(1,1))
        cs,r=self.make();c=cs[0];c.restore(dict(combined_camera=dict(zoom=5)))
        self.assertEqual(c.combined_zoom,1);c.set('zoom',2);self.assertEqual(c.zoom_value,1)
        r.choose_view(2);c.set('zoom',2);self.assertEqual(c.zoom_value,1)
    def test_mod_compensation_led_and_deferred_two_contact_grip(self):
        cs,r=self.make();c=cs[0];r.choose_view(0)
        point=c.geometry.overview_project(90,0)
        for ident in (1,2):r.message(dict(type='touch_contact',event=['down',ident,*point],timestamp=10))
        self.assertTrue(r.led_state()['MOD']);self.press(r,'MOD')
        self.assertTrue(r.led_state()['MOD']);self.assertFalse(c.pending_zoom_compensation)
        self.assertEqual(c.encoder_popup[1],'zoom_compensation')
        r.message(dict(type='touch_contact',event=['up',1,*point],timestamp=11));self.assertTrue(c.geometry.compensates_zoom)
        r.message(dict(type='touch_contact',event=['up',2,*point],timestamp=11.1));self.assertFalse(r.led_state()['MOD'])
        other=cs[1].geometry.compensates_zoom;self.press(r,'MOD');self.assertTrue(r.led_state()['MOD']);self.assertEqual(cs[1].geometry.compensates_zoom,other)
    def test_env_owns_press_modifier_and_mod_does_not_change_pitch(self):
        cs,r=self.make();cs[0].set('pitch',.03);self.press(r,'ENV')
        self.assertEqual(cs[0].values['pitch'],0);self.assertFalse(r.led_state()['ENV'])
        self.press(r,'ENV',True);self.assertEqual(cs[0].values['rpm'],45)
        cs[0].set('pitch',.03);self.press(r,'MOD');self.assertEqual(cs[0].values['pitch'],.03)
    def test_queue_confirm_keeps_held_record_and_tracks_global_action(self):
        c=Controls(Audio(),lambda _:None);c.file_deck=Deck();c.file_info.update(mode=True,names=('a','b'))
        c.track_action='QUEUE NEXT';point=c.geometry.overview_project(90,0)
        c.touch(['down',1,*point],10);c.shift=False;c.turn('OP',-1,10.1)
        c.button('OP_PUSH',True);c.button('OP_PUSH',False)
        self.assertEqual(c.file_deck.action,'QUEUE NEXT');self.assertEqual(c.contacts[1][0],'disk')
        self.assertTrue(c.record_members())
    def test_global_files_and_eq_persist_without_mixer_cards(self):
        from geometry import SETTINGS_KEYS
        s=test_settings_scope.Tests().make();a,b=s.controllers
        a.track_action='QUEUE NEXT';a.repeat='ALL';a.order='REVERSE';a.eq_type='ISOLATOR';s.router.sync_shared(0)
        self.assertEqual((b.track_action,b.repeat,b.order,b.eq_type),('QUEUE NEXT','ALL','REVERSE','ISOLATOR'))
        self.assertEqual(SETTINGS_KEYS[2],('level','eq_trim'))
        for i,c in enumerate((a,b)):
            for n,key in enumerate(('eq_high','eq_mid','eq_low','eq_trim')):c.set(key,(n+i+1)*.1)
            c.file_info.update(paths=(f'/track-{i}.flac',),selected=i,current=0,queued_track=None)
        saved=s.preference_value();self.assertEqual(saved['global_settings']['track_action'],'QUEUE NEXT')
        for d in saved['decks']:self.assertNotIn('repeat',d);self.assertNotIn('order',d);self.assertNotIn('track_action',d)
        _,decks,_,_=normalize_preferences(saved)
        for old,prefs in zip((a,b),decks):
            c=Controls(Audio(),lambda _:None);c.restore(prefs)
            for key in ('eq_high','eq_mid','eq_low','eq_trim'):self.assertEqual(c.values[key],old.values[key])
            self.assertEqual(c.eq_type,'ISOLATOR');self.assertEqual(prefs['selected_track'],old.file_info['selected']);self.assertEqual(prefs['playlist_paths'],list(old.file_info['paths']))

    def test_track_preview_center_fade_timeout_cancel_and_expired_push_safety(self):
        from unittest.mock import patch
        from settings_ui import draw_track_preview
        from palette import deck_palette
        c=Controls(Audio(),lambda _:None);c.file_deck=Deck();c.file_info.update(mode=True,names=tuple('Track '+str(i) for i in range(9)),selected=4,current=3,queued_track=5)
        seen=[];d=SimpleNamespace(alpha_rect=lambda *a:None,text=lambda x,y,text,color,scale:seen.append((y,text,color,scale)))
        draw_track_preview(d,c,deck_palette(c.theme))
        rows=[item for item in seen if item[1][0].isdigit()]
        self.assertEqual([text.split(':')[0] for _,text,_,_ in rows],['3','4','5','6','7'])
        self.assertEqual(rows[2][3],2);self.assertEqual(rows[0][2],rows[4][2]);self.assertEqual(rows[1][2],rows[3][2]);self.assertNotEqual(rows[2][2],rows[1][2])
        with patch('controls.time.monotonic',return_value=100) as now:
            c.shift=False;c.turn('OP',-1,10)
            self.assertEqual(c.track_preview_deadline,105)
            c.button('OP_PUSH',True);now.return_value=106;c.expire_track_preview()
            self.assertIsNone(c.op_track_pending);self.assertIsNone(c.encoder_popup)
            c.button('OP_PUSH',False);self.assertEqual(c.file_deck.seeks,0)
            c.shift=False;c.turn('OP',-1,11)
            c.button('PRESET',True);c.button('PRESET',False)
            self.assertIsNone(c.op_track_pending);self.assertEqual(c.file_deck.seeks,0)
    def test_other_control_cancels_the_hidden_track_confirmation(self):
        cs,r=self.make();c=cs[0];c.file_deck=Deck();c.file_info.update(mode=True,names=('a','b'))
        for control in ('TOP1','RIGHT2'):
            r.message(dict(type='panel',event=['turn','OP',-1],timestamp=10))
            self.assertIsNotNone(c.op_track_pending)
            r.message(dict(type='panel',event=['turn',control,1],timestamp=11))
            self.assertIsNone(c.op_track_pending)
            self.press(r,'OP_PUSH');self.assertEqual(c.file_deck.seeks,0)

    def test_autosave_skips_unchanged_shuffle_and_preserves_pending_order(self):
        from unittest.mock import patch
        from file_timeline import ordered_indices
        s=test_settings_scope.Tests().make()
        for c in s.controllers:
            c.order='RANDOM';c.shuffle_seed=51
            c.file_info.update(paths=tuple(map(str,range(512))),order='RANDOM',seed=51,
                               selected=511,current=3,queued_track=7)
        keys=('selected_track','current_track','queued_track')
        with patch('file_timeline.ordered_indices',side_effect=AssertionError('redundant shuffle')):
            saved=s.preference_value()
        for d in saved['decks']:self.assertEqual(tuple(d[k] for k in keys),(511,3,7))
        saved['decks'][0]['playlist_paths'].clear()
        self.assertEqual(len(s.controllers[0].file_info['paths']),512)
        s.controllers[0].shuffle_seed=52
        s.controllers[1].order='REVERSE'
        saved=s.preference_value()
        old=ordered_indices(512,'RANDOM',51)
        for c,d in zip(s.controllers,saved['decks']):
            new=ordered_indices(512,c.order,c.shuffle_seed)
            self.assertEqual(tuple(new[d[k]] for k in keys),tuple(old[i] for i in (511,3,7)))

    def test_save_uses_active_indices_and_shares_only_matching_target_orders(self):
        from file_timeline import ordered_indices
        from unittest.mock import patch
        s=test_settings_scope.Tests().make()
        for i,c in enumerate(s.controllers):
            c.order='RANDOM';c.shuffle_seed=72
            c.file_info.update(paths=tuple(map(str,range(512))),order='RANDOM',seed=51+i,
                               indices=ordered_indices(512,'RANDOM',51+i),selected=0,current=3,queued_track=7)
        with patch('file_timeline.ordered_indices',wraps=ordered_indices) as sort:
            value=s.preference_value()
            sort.assert_called_once_with(512,'RANDOM',72)
            self.assertTrue(all('indices' not in deck for deck in value['decks']))
            s.controllers[1].shuffle_seed=73
            sort.reset_mock();s.preference_value()
            self.assertEqual(sort.call_count,2)
            for c in s.controllers:c.order='REVERSE'
            sort.reset_mock();s.preference_value();sort.assert_not_called()

    def test_early_restart_save_keeps_track_cursor_current_and_queue_during_load(self):
        s=test_settings_scope.Tests().make()
        s.selection_restored=[False,False];s.selected_restore=[2,1];s.current_restore=[1,0];s.queued_restore=[0,None]
        for c in s.controllers:c.file_info.update(phase='LOADING',names=(),paths=(),selected=0,current=0,queued_track=None)
        saved=s.preference_value()
        self.assertEqual([d['selected_track'] for d in saved['decks']],[2,1])
        self.assertEqual([d['current_track'] for d in saved['decks']],[1,0])
        self.assertEqual([d['queued_track'] for d in saved['decks']],[0,None])

    def test_migration_remaps_track_cursor_when_deck_orders_become_global(self):
        original=dict(session_schema=3,selected_deck=0,global_settings={},decks=[dict(order='FORWARD',repeat='ALL',playlist_paths=['a','b','c'],selected_track=0),dict(order='REVERSE',repeat='OFF',playlist_paths=['d','e','f'],selected_track=0,current_track=1)])
        _,decks,_,_=normalize_preferences(original)
        self.assertEqual([d['order'] for d in decks],['FORWARD','FORWARD'])
        self.assertEqual([d['repeat'] for d in decks],['ALL','ALL'])
        self.assertEqual(decks[1]['selected_track'],2);self.assertEqual(decks[1]['current_track'],1)
        self.assertEqual(original['decks'][1]['order'],'REVERSE')

if __name__=='__main__':unittest.main()
