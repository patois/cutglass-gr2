# SPDX-License-Identifier: MIT
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import json
import threading
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from geometry import Geometry,SETTINGS_KEYS,GLOBAL_PAGES,DECK_PAGES,SETTINGS_AREAS,settings_tabs,settings_pages,TRAVEL_MODES
from session_controls import SessionControls
from session_app import PerformanceSession,normalize_preferences
from settings_scope import ATTRIBUTES,VALUES,GEOMETRY,GLOBAL_KEYS,snapshot,scope
from settings_migration import Migration
from vinyl_config import capture_config,apply_config
from test_controls import Audio

class Tests(unittest.TestCase):
    def make(self):
        session=PerformanceSession.__new__(PerformanceSession)
        session.event_lock=threading.RLock()
        session.audio=SimpleNamespace(mix=.37,decks=[Audio(),Audio()])
        session.controllers=[Controls(a,lambda name,i=i:session.action(i,name)) for i,a in enumerate(session.audio.decks)]
        session.browsers=[SimpleNamespace(saved_path=lambda:Path('/tmp'))]*2
        session.deferred_routes=None;session.router=SessionControls(session.controllers)
        session.original_preferences={}
        return session
    def button(self,r,name):
        for down in (True,False):r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def test_global_snapshot_keeps_scalar_fields_and_independent_bindings(self):
        session=self.make();a,b=session.controllers
        a.last_setting=dict(key='pitch_range',deck=1,camera_family='TWO DECKS')
        session.router.sync_shared(0)
        data=session.router.globals.data
        scalars=(str,int,float,bool,type(None))
        for key,value in data.items():
            if key in ('last_setting','values','geometry'):
                for name,item in value.items():self.assertIsInstance(item,scalars,(key,name))
            else:self.assertIsInstance(value,scalars,key)
        self.assertEqual(data['last_setting'],b.last_setting)
        a.last_setting['deck']=0;b.last_setting['key']='theme'
        self.assertEqual(data['last_setting'],dict(key='pitch_range',deck=1,camera_family='TWO DECKS'))
        self.assertEqual(a.last_setting['key'],'pitch_range')
        self.assertEqual(b.last_setting['deck'],1)

    def test_fader_cut_cue_touch_operator_global_save_restore(self):
        from geometry import settings_rows
        from settings_ui import value,help_default,help_limits
        s=self.make();a,b=s.controllers
        self.assertTrue(a.fader_cut_cue);self.assertEqual(help_default(a,'fader_cut_cue'),'ON')
        self.assertEqual(help_limits(a,'fader_cut_cue'),'OFF / ON')
        a.change_view(2);a.settings_category(3)
        x,y,w,h=dict(settings_rows(3))['fader_cut_cue']
        a.touch(['down',8,x+40,y+30],10);a.touch(['up',8,x+40,y+30],10.1)
        self.assertFalse(a.fader_cut_cue);s.router.sync_shared(0)
        self.assertFalse(b.fader_cut_cue);self.assertEqual(value(b,'fader_cut_cue'),'OFF')
        saved=s.preference_value();self.assertIs(saved['global_settings']['fader_cut_cue'],False)
        self.assertTrue(all('fader_cut_cue' not in deck for deck in saved['decks']))
        for prefs in normalize_preferences(saved)[1]:
            restored=Controls(Audio(),lambda _:None);restored.restore(prefs)
            self.assertFalse(restored.fader_cut_cue)
        a.focus='fader_cut_cue';a.settings_level='EDIT';a.turn('OP',-1,11)
        self.assertTrue(a.fader_cut_cue);a.turn('OP',1,12);self.assertFalse(a.fader_cut_cue)
        for prefs in ({},{'fader_cut_cue':'false'}):
            a.restore(prefs);self.assertTrue(a.fader_cut_cue)

    def test_visual_quality_is_global_persistent_and_discrete_without_audio_edits(self):
        from geometry import settings_rows
        from settings_ui import value,help_default,help_limits,HINTS
        s=self.make();a,b=s.controllers
        self.assertEqual(a.visual_quality,'PERFORMANCE');self.assertEqual(help_default(a,'visual_quality'),'PERFORMANCE')
        self.assertEqual(help_limits(a,'visual_quality'),'PERFORMANCE / FULL');self.assertIn('same shared TECHNO vinyl',HINTS['visual_quality'])
        a.change_view(2);a.settings_category(3)
        x,y,w,h=dict(settings_rows(3))['visual_quality'];self.assertLess(y+h,548)
        native=[list(c.audio.calls) for c in (a,b)]
        for phase in ('down','up'):a.touch([phase,1,x+80,y+40],10)
        self.assertEqual(a.visual_quality,'FULL');s.router.sync_shared(0)
        self.assertEqual(b.visual_quality,'FULL');self.assertEqual(value(b,'visual_quality'),'FULL')
        saved=s.preference_value();self.assertEqual(saved['global_settings']['visual_quality'],'FULL')
        self.assertTrue(all('visual_quality' not in d for d in saved['decks']))
        for prefs in normalize_preferences(saved)[1]:
            c=Controls(Audio(),lambda _:None);c.restore(prefs);self.assertEqual(c.visual_quality,'FULL')
        a.focus='visual_quality';a.settings_level='EDIT';a.turn('OP',1,11)
        self.assertEqual(a.visual_quality,'PERFORMANCE');a.shift=True;a.turn('OP',-1,12);self.assertEqual(a.visual_quality,'FULL')
        a.shift=False
        self.assertEqual([list(c.audio.calls) for c in (a,b)],native)
        for prefs in ({},{'visual_quality':'invalid'},{'visual_quality':True}):
            a.restore(prefs);self.assertEqual(a.visual_quality,'PERFORMANCE')

    def test_global_and_deck_areas_have_no_mixed_scope_cards(self):
        self.assertEqual(set(GLOBAL_PAGES)|set(DECK_PAGES),set(range(len(SETTINGS_KEYS))))
        self.assertFalse(set(GLOBAL_PAGES)&set(DECK_PAGES))
        for page,keys in enumerate(SETTINGS_KEYS):
            for key in keys:self.assertEqual(key in GLOBAL_KEYS,page in GLOBAL_PAGES,(page,key))
            self.assertEqual([p for p,rect in settings_tabs(page)],list(settings_pages(page)))
        self.assertEqual(set(SETTINGS_KEYS[1]),{'vinyl_advanced','cartridge','scratch_response','zoom_compensation','pitch_range','copy_vinyl','size'})
        self.assertNotIn('cut',SETTINGS_KEYS[2]);self.assertIn('eq_trim',SETTINGS_KEYS[2]);self.assertNotIn('scratch_interpolation',SETTINGS_KEYS[8]);self.assertEqual(SETTINGS_KEYS[6],('playback_policy','track_action'))
    def test_display_preferences_follow_both_decks_without_linking_vinyl(self):
        s=self.make();a,b=s.controllers
        a.cartridge='PHONO';a.tracking=False;a.geometry.travel_mode='REAL MM';a.set('mass',.2);a.set('slip',.1)
        a.marker_style='TAPE';a.encoder_overlay=False;a.beats=False;a.values['record_lines']=4
        b.set('pitch',.03);before=capture_config(b);native=list(b.audio.calls)
        s.router.sync_shared(0)
        self.assertEqual(capture_config(b),before);self.assertEqual(b.audio.calls,native)
        self.assertEqual((b.marker_style,b.encoder_overlay,b.beats,b.values['record_lines']),('TAPE',False,False,4))
        s.router.select(1);s.router.sync_shared(1)
        self.assertEqual((a.geometry.travel_mode,a.tracking,a.values['mass']),('REAL MM',False,.2))
    def test_global_schema_stores_once_and_preserves_every_deck_setup(self):
        s=self.make();a,b=s.controllers
        for i,c in enumerate((a,b)):
            c.cartridge=('PHONO','DIGITAL')[i];c.tracking=bool(i);c.geometry.travel_mode=('REAL MM','RECORD ANGLE')[i]
            c.set('mass',.12+i*.07);c.set('slip',.08+i*.1);c.set_pitch_range((10,8)[i]);c.set('pitch',(.04,-.03)[i])
        s.router.sync_shared(1);saved=s.preference_value()
        self.assertEqual(saved['session_schema'],4)
        for deck in saved['decks']:
            self.assertFalse(set(ATTRIBUTES.values())&set(deck));self.assertFalse(set(VALUES)&set(deck['values']))
            self.assertFalse(set(GEOMETRY)&set(deck['geometry']));self.assertNotIn('mix',deck['values'])
        _,decks,selected,mix=normalize_preferences(saved)
        self.assertEqual(mix,.37)
        for c,prefs in zip((a,b),decks):
            restored=Controls(Audio(),lambda _:None,Geometry.from_preferences(prefs['geometry']));restored.restore(prefs)
            self.assertEqual(snapshot(restored),snapshot(c));self.assertEqual(capture_config(restored),capture_config(c))
            self.assertEqual(restored.values['pitch'],c.values['pitch'])
        corrupt=deepcopy(saved);corrupt['decks'][0]['theme']='EMBER';corrupt['decks'][0]['values']['record_lines']=8
        hydrated=normalize_preferences(corrupt)[1]
        self.assertEqual(hydrated[0]['theme'],saved['global_settings']['theme'])
        self.assertEqual(hydrated[0]['values']['record_lines'],saved['global_settings']['values']['record_lines'])
    def test_malformed_global_containers_are_bounded_by_existing_readers(self):
        for settings in (None,[],{'values':[],'geometry':[]}):
            _,decks,selected,mix=normalize_preferences(dict(session_schema=3,global_settings=settings,decks=[{'values':[],'geometry':[]},{}]))
            for p in decks:
                c=Controls(Audio(),lambda _:None,Geometry.from_preferences(p['geometry']));c.restore(p)
                self.assertEqual(c.geometry.travel_mode,'FIXED 100%')
    def test_header_tabs_target_deck_and_global_pages_explicitly(self):
        s=self.make();r=s.router;r.current.change_view(2);r.current.settings_category(1)
        for ident,area in enumerate((2,0,1)):
            x,y,w,h=SETTINGS_AREAS[area]
            for phase in ('down','up'):r.message(dict(type='touch_contact',event=[phase,ident,x+20,y+20],timestamp=10))
            if area==0:self.assertIn(r.current.settings_page,GLOBAL_PAGES)
            else:self.assertEqual(r.selected,area-1);self.assertEqual(r.current.settings_page,1)
            self.assertFalse(r.contacts);self.assertTrue(r.led_state()['SETTINGS'])
        x,y,w,h=SETTINGS_AREAS[2]
        r.message(dict(type='touch_contact',event=['down',50,x+20,y+20]));r.reset_input()
        r.message(dict(type='touch_contact',event=['up',50,x+20,y+20]));self.assertEqual(r.selected,0)
    def test_copy_both_directions_all_modes_preserves_performance_and_global_ab(self):
        for donor in (0,1):
            for mode in TRAVEL_MODES:
                s=self.make();a,b=s.controllers[donor],s.controllers[1-donor]
                a.cartridge='PHONO';a.tracking=False;a.geometry.travel_mode=mode;a.values.update(mass=.22,slip=.11);a.pitch_range=10
                b.values.update(pitch=.04,level=.37,cut=.63,input_gain=2,scope_gain=3,scope_time=4096)
                b.geometry.pan_x=20;b.geometry.size=7;b.source='other'
                before=deepcopy(b.values);camera=deepcopy(b.geometry.__dict__);native=list(b.audio.calls)
                config=capture_config(a);apply_config(b,config)
                self.assertEqual(capture_config(b),config);self.assertEqual(b.source,'other')
                for key in before:
                    if key not in ('pitch','mass','slip'):self.assertEqual(b.values[key],before[key],key)
                self.assertAlmostEqual(b.values['pitch'],.05)
                for key in camera:
                    if key not in ('overview_scale','fixed_zoom_travel','record_angle','zoom_compensation'):self.assertEqual(getattr(b.geometry,key),camera[key],key)
                self.assertFalse(any(k in (0,1,6,7,9,10,14,15,18,38) for k,v in b.audio.calls[len(native):]))
    def test_review_is_frozen_defaults_cancel_and_blocks_held_destination(self):
        s=self.make();a,b=s.controllers;a.geometry.travel_mode='REAL MM';a.values['mass']=.2
        a.setting('copy_vinyl');self.assertEqual(a.question_kind,'vinyl_copy');self.assertFalse(a.load_yes)
        frozen=deepcopy(a.vinyl_copy_review['config']);a.values['mass']=.23
        b.contacts[88]=('disk',None);before=capture_config(b);calls=list(b.audio.calls)
        a.answer_load(True);self.assertEqual(capture_config(b),before);self.assertEqual(b.audio.calls,calls)
        self.assertIsNotNone(a.load_question);self.assertIn('RELEASE',a.vinyl_copy_review['error'])
        b.contacts.clear();a.answer_load(True);self.assertIsNone(a.load_question);self.assertEqual(capture_config(b),frozen)
        before=capture_config(b);a.setting('copy_vinyl');a.answer_load(False);self.assertEqual(capture_config(b),before)
        a.setting('copy_vinyl');s.router.reset_input();self.assertIsNone(a.load_question);self.assertIsNone(a.vinyl_copy_review)
        a.setting('copy_vinyl');s.router.select(1);self.assertIsNone(a.load_question);self.assertIsNone(a.vinyl_copy_review)
    def test_legacy_conflict_review_only_lists_interface_changes_and_keeps_file_until_choice(self):
        s=self.make();a,b=s.controllers;a.encoder_overlay=False;b.encoder_overlay=True
        a.cartridge='PHONO';a.tracking=False;a.geometry.travel_mode='REAL MM';a.values['mass']=.2
        original=dict(session_schema=2,decks=[{'tracking':False},{'tracking':True}])
        with TemporaryDirectory() as td:
            s.root=Path(td);s.original_preferences=deepcopy(original);p=s.root/'geometry.json';p.write_text(json.dumps(original));before=p.read_bytes()
            r=SessionControls(s.controllers,global_ready=False);s.router=r
            m=Migration(s.controllers,0,s.accept_scope);r.migration=m
            for c in s.controllers:c.settings_migration=m
            self.assertEqual([row[0] for row in m.rows],['ENCODER OVERLAY'])
            vinyl=[capture_config(c) for c in s.controllers];s.save_preferences();self.assertEqual(p.read_bytes(),before)
            self.button(r,'FIL');self.assertFalse(r.global_ready);self.assertEqual(r.selected,0)
            self.button(r,'OP_PUSH');self.assertTrue(r.global_ready)
            self.assertTrue(all(c.encoder_overlay for c in s.controllers));self.assertEqual([capture_config(c) for c in s.controllers],vinyl)
            s.save_preferences();backups=list(s.root.glob('geometry-before-global-files-*.json'))
            self.assertEqual(len(backups),1);self.assertEqual(json.loads(backups[0].read_text()),original)
            self.assertEqual(json.loads(p.read_text())['session_schema'],4)
    def test_pending_upgrade_keeps_legacy_ab_projection_and_native_request_consistent(self):
        a,b=[Controls(Audio(),lambda _:None) for _ in range(2)]
        a.restore({'scratch_interpolation':'CURRENT'});b.restore({'scratch_interpolation':'PREVIOUS'})
        r=SessionControls((a,b),global_ready=False)
        self.assertFalse(hasattr(b,'scratch_interpolation'));self.assertIn((38,False),b.audio.calls)
    def test_migration_backup_failure_keeps_review_and_every_saved_value(self):
        s=self.make();s.controllers[0].encoder_overlay=False
        s.router=SessionControls(s.controllers,global_ready=False);m=Migration(s.controllers,0,s.accept_scope);s.router.migration=m
        before=[snapshot(c) for c in s.controllers]
        with patch.object(s,'backup_scope_preferences',side_effect=OSError):s.accept_scope(1)
        self.assertFalse(s.router.global_ready);self.assertEqual([snapshot(c) for c in s.controllers],before);self.assertIn('BACKUP FAILED',m.error)

if __name__=='__main__':unittest.main()
