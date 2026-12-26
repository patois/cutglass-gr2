# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def setUp(self):
        self.audio=[Audio(),Audio()];self.actions=[[],[]]
        self.c=[Controls(a,actions.append) for a,actions in zip(self.audio,self.actions)]
        self.router=SessionControls(self.c);self.c[0].encoder_bank=self.c[1].encoder_bank='UTILITY'
    def button(self,name,down):self.router.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def touch(self,phase,ident):self.router.message(dict(type='touch_contact',event=[phase,ident,600,300],timestamp=10))
    def switch(self):
        name='FIL' if self.router.selected==0 else 'WIN'
        self.button(name,True);self.button(name,False)
        if self.router.view_slide:self.router.advance_view_slide(self.router.view_slide.started+1)
    def test_empty_record_capture_refresh_keeps_other_contact_checks_without_projection(self):
        from unittest.mock import patch
        router=self.router
        with patch.object(router,'refresh_nudges') as nudge,patch.object(router,'refresh_rims') as rim,patch.object(router,'refresh_pitch_contacts') as pitch:
            with patch('session_controls.geometries',side_effect=AssertionError('Unused projection')):
                router.refresh_scene_contacts();router.refresh_scene_contacts(force=True)
            self.assertEqual(nudge.call_count,2);self.assertEqual(rim.call_count,2);self.assertEqual(pitch.call_count,2)

    def test_shift_browser_button_cycles_once_and_preserves_target_and_selection(self):
        import tempfile
        from file_browser import FileBrowser,Entry
        with tempfile.TemporaryDirectory() as td:
            browsers=[FileBrowser(td,root=td),FileBrowser(td,root=td)]
            try:
                for c,b in zip(self.c,browsers):c.browser=b
                path=Path(td).resolve()/'beat.wav';path.touch()
                with browsers[0].lock:browsers[0].entries=(Entry(path,False),)
                self.c[0].view=3;self.c[0].browser_return=0
                browsers[0].set_selection([path]);browsers[0].press(10,'LOAD')
                self.button('SHIFT',True);self.button('MAC',True)
                self.assertEqual(self.router.selected,0);self.assertEqual(self.c[0].view,3)
                self.assertEqual(self.c[0].order,'REVERSE')
                self.assertEqual(browsers[0].snapshot()['selected'],(path,))
                self.assertFalse(browsers[1].snapshot()['selected'])
                self.button('MAC',True);self.assertEqual(self.router.selected,0);self.assertEqual(self.c[0].order,'REVERSE')
                self.button('SHIFT',False);self.button('MAC',False)
                self.assertEqual(self.c[0].view,3)
                self.c[0].ask_load=False;self.c[0].browser_action('LOAD')
                self.assertIn('file_load',self.actions[0]);self.assertNotIn('file_load',self.actions[1])
                self.assertEqual(self.c[0].view,0)
            finally:
                for b in browsers:b.close()
    def test_shift_browser_button_outside_browser_cycles_without_opening_it(self):
        from unittest.mock import Mock
        self.c[0].open_browser=Mock()
        self.button('SHIFT',True);self.button('MAC',True);self.button('MAC',False);self.button('SHIFT',False)
        self.assertEqual(self.router.selected,0);self.c[0].open_browser.assert_not_called();self.assertEqual(self.c[0].order,'REVERSE')

    def test_settings_and_guide_shortcut_are_independent(self):
        def tap(name):self.button(name,True);self.button(name,False)
        tap('SETTINGS');self.assertTrue(self.router.led_state()['SETTINGS'])
        self.button('SHIFT',True);tap('MIX');self.button('SHIFT',False)
        self.assertTrue(self.router.current.help);self.assertEqual(self.router.current.view,0)
        self.assertFalse(self.router.led_state()['SETTINGS']);self.assertFalse(self.router.led_state()['MAC'])
        self.button('SHIFT',True);tap('MIX');self.button('SHIFT',False)
        self.assertFalse(self.router.current.help)
    def test_independent_held_contacts_survive_switch_and_release(self):
        self.touch('down',1);self.touch('down',2);self.switch()
        for ident in (3,4,5):self.touch('down',ident)
        self.assertEqual(len(self.router.contacts),5)
        self.assertEqual(set(self.c[0].contacts),{1,2});self.assertEqual(set(self.c[1].contacts),{3,4,5})
        self.audio[1].calls.clear();self.touch('up',1)
        self.assertEqual(self.audio[1].calls,[]);self.assertEqual(set(self.c[0].contacts),{2})
        self.touch('cancel',2);self.assertEqual(self.audio[0].calls[-1],(10,0))
        self.assertIn(3,self.c[1].contacts)
        for ident in (3,4,5):self.touch('cancel',ident)
        self.assertEqual(self.audio[1].calls[-1],(10,0))
    def test_shift_record_clears_on_press_without_releasing_held_contacts(self):
        self.touch('down',1);self.audio[0].calls.clear()
        self.button('REC',True);self.button('REC',False)
        self.assertEqual(self.audio[0].calls,[(1,1)])
        self.button('SHIFT',True);self.button('REC',True)
        self.assertEqual(self.audio[0].calls[-1],(37,1));self.assertIn(1,self.c[0].contacts)
        self.button('SHIFT',False);self.switch();self.button('REC',False)
        self.assertEqual([call for call in self.audio[0].calls if call[0] in (1,37)],[(1,1),(37,1)])
        self.assertNotIn((10,0),self.audio[0].calls)
        self.assertFalse(any(key in (1,37) for key,value in self.audio[1].calls))
    def test_only_mix_chord_changes_combined_focus_without_releasing_records(self):
        self.button('MIX',True);self.button('MIX',False)
        self.assertEqual((self.router.scene_view,self.router.selected),(2,0))
        from motion import Motion
        self.c[0].contacts[10]=('disk',Motion(0,10),0,0)
        self.audio[0].calls.clear()
        self.button('SHIFT',True);self.switch();self.button('SHIFT',False)
        self.assertEqual((self.router.scene_view,self.router.selected),(2,0))
        for selected in (1,0,1):
            self.button('MIX',True);self.button('MIX',False)
            self.assertEqual(self.router.selected,1-selected)
            self.button('MIX',True);self.switch()
            self.button('MIX',True);self.button('MIX',True);self.button('MIX',False)
            self.assertEqual((self.router.scene_view,self.router.selected),(2,selected))
            self.assertIn(10,self.c[0].contacts)
        self.assertNotIn((10,0),self.audio[0].calls)
        self.c[1].change_view(2);self.button('MIX',True);self.button('MIX',False)
        self.assertEqual((self.router.scene_view,self.router.selected,self.router.current.view),(2,1,0))
    def test_settings_chord_preserves_page_and_consumes_release(self):
        self.button('SETTINGS',True);self.switch()
        self.assertEqual((self.router.selected,self.router.current.view),(1,2))
        self.router.current.settings_category(1,level='EDIT')
        self.switch();self.button('SETTINGS',False)
        c=self.router.current
        self.assertEqual((self.router.selected,c.view,c.settings_page,c.settings_level),(0,2,1,'EDIT'))
        self.assertFalse(c.settings_popup_after)
        self.button('SETTINGS',True);self.switch();self.button('SETTINGS',False)
        self.assertEqual((self.router.selected,self.router.current.view),(1,2))

    def test_bend_is_transient_and_separate_from_pitch_and_rpm(self):
        c=self.router.current
        c.set('pitch',.03)
        c.turn('TOP2',1,10)
        self.assertEqual(self.audio[0].calls[-1],(43,.02))
        self.button('SHIFT',True);c.turn('TOP2',-1,10.01)
        self.assertEqual(self.audio[0].calls[-1],(43,-.01))
        self.assertEqual((c.values['pitch'],c.values['rpm']),(.03,100/3))
        self.router.reset_input()
        self.assertEqual(c.bend_text,'0%')
        self.assertIn((43,0),self.audio[0].calls)

    def test_mod_light_means_pitch_offset_of_selected_deck(self):
        self.assertFalse(self.router.led_state()['ENV'])
        for pitch in (-.03,.03):
            self.c[0].set('pitch',pitch);self.assertTrue(self.router.led_state()['ENV'])
            self.button('ENV',True);self.button('ENV',False);self.assertFalse(self.router.led_state()['ENV'])
        self.c[1].set('pitch',.01);self.switch();self.assertTrue(self.router.led_state()['ENV'])
    def test_bottom_left_edits_opacity_without_changing_zoom_or_slipmat(self):
        c=self.c[0];zoom=c.zoom_value;before=dict(c.values)
        self.button('SHIFT',True);self.router.message(dict(type='panel',event=['turn','RIGHT7',-1],timestamp=10));self.button('SHIFT',False)
        self.assertEqual(c.zoom_value,zoom);self.assertAlmostEqual(c.values['scope_opacity'],.99)
        changed=dict(c.values);self.router.message(dict(type='panel',event=['turn','RIGHT7',5],timestamp=11))
        self.assertGreater(c.values['scope_opacity'],changed['scope_opacity']);self.assertEqual(c.values['slip'],before['slip'])
        self.button('MOD',True);self.button('MOD',False)
        self.assertFalse(c.requested_zoom_compensation);self.assertEqual(c.zoom_value,zoom)
    def test_utility_bottom_rows_keep_scope_and_slipmat_ownership_and_fine_mode(self):
        assignments=(('RIGHT5','scope_gain',1.3),('RIGHT6','scope_time',3000),
                     ('RIGHT7','scope_opacity',.6),('RIGHT8','slip',.15))
        for selected in (0,1):
            self.router.select(selected);c=self.c[selected];other=self.c[1-selected]
            for name,key,initial in assignments:
                for direction in (-1,1):
                    changes=[]
                    for shifted in (False,True):
                        c.set(key,initial);self.router.sync_shared(selected)
                        before=dict(c.values);peer=dict(other.values);zoom=c.zoom_value
                        self.button('SHIFT',shifted)
                        self.router.message(dict(type='panel',event=['turn',name,direction],timestamp=10+len(changes)*2))
                        self.button('SHIFT',False)
                        changes.append(abs(c.values[key]-initial))
                        self.assertGreater((c.values[key]-initial)*direction,0,(selected,name,shifted))
                        self.assertEqual({k:v for k,v in c.values.items() if k!=key},{k:v for k,v in before.items() if k!=key})
                        self.assertEqual(c.zoom_value,zoom)
                        self.assertEqual(c.encoder_popup[:2],(name,key))
                        if key=='scope_opacity':peer[key]=c.values[key]
                        self.assertEqual(other.values,peer,(selected,name,shifted))
                    self.assertLess(changes[1],changes[0],(selected,name))
    def test_press_time_deck_and_modifier_are_retained(self):
        self.button('OP_PUSH',True);self.button('SHIFT',True)
        self.switch();self.button('OP_PUSH',False);self.button('SHIFT',False)
        self.assertIn('file_mode',self.actions[0]);self.assertNotIn('file_mode',self.actions[1])
    def test_cross_deck_transport_chord_and_consumed_releases(self):
        self.button('PLAY',True);self.switch();self.button('PRESET',True)
        for c in self.c:c.audio.calls.clear()
        self.button('PLAY',False);self.button('PRESET',False)
        self.assertFalse(any(self.audio[i].calls for i in range(2)))
        self.assertFalse(any(c.pressed for c in self.c))
        # A consumed chord may omit release events. A fresh press must work.
        self.button('PLAY',True);self.button('PRESET',True)
        self.button('PLAY',True);self.button('PLAY',False)
        self.assertIn((0,True),self.audio[1].calls)
        self.button('PRESET',False)
        self.assertFalse(self.router.button_owners)
    def test_adc_does_not_rebuild_shared_settings_or_refresh_geometry(self):
        from unittest.mock import patch
        with patch.object(self.router,'sync_shared') as sync:
            for v in (32768,32800,33000,65535):
                self.router.message(dict(type='analog',values={'2':v}))
                self.assertEqual(self.c[1].previous,self.c[0].previous)
                self.assertEqual(self.c[1].values['mix'],self.c[0].values['mix'])
            sync.assert_not_called()

    def test_fader_dispatch_once_after_wake_and_across_slow_steps(self):
        from unittest.mock import patch
        a,b=self.c
        for c in self.c:c.values['mix']=.5
        def adc(value):
            self.router.message(dict(type='analog',values={'2':value,'3':100,'4':200}))
            self.assertEqual((a.previous,a.applied,a.pickup,a.values['mix']),
                             (b.previous,b.applied,b.pickup,b.values['mix']))
        with patch.object(a,'guide_analog',wraps=a.guide_analog) as inspect:
            adc(31000)
            self.router.saver.active=True
            adc(32000)
            self.assertFalse(self.router.saver.active)
            self.assertEqual((a.previous,a.pickup,a.values['mix']),(32000,True,.5))
            adc(32768)
            self.assertFalse(a.pickup)
            for i in range(1,96):adc(32768+i)
            self.assertEqual(a.applied,32768)
            adc(32864)
            self.assertEqual(a.applied,32864)
            adc(-5);self.assertEqual(a.values['mix'],0)
            adc(70000);self.assertEqual(a.values['mix'],1)
            self.assertEqual(inspect.call_count,100)
            self.router.message(dict(type='analog',values={'3':100,'4':200}))
            self.assertEqual(inspect.call_count,100)

    def test_hidden_ui_touch_cannot_commit_and_fader_pickup_is_global(self):
        self.c[0].contacts[7]=('ui',('setting','beats'),(0,0,1024,600),True)
        self.router.contact_owners[7]=0;self.switch()
        self.router.message(dict(type='touch_contact',event=['up',7,600,300],timestamp=10))
        self.assertTrue(self.c[0].beats)
        self.c[1].set('mix',.5)
        self.router.message(dict(type='analog',values={'2':32768}))
        self.router.message(dict(type='analog',values={'2':33000}))
        self.assertEqual(self.c[0].values['mix'],self.c[1].values['mix'])
        self.assertEqual(self.c[0].applied,self.c[1].applied)
        self.assertFalse(self.c[0].pickup)
    def test_shift_win_resets_only_selected_camera_and_loss_cancels_both(self):
        for c in self.c:c.geometry.pan_x=20
        self.button('SHIFT',True);self.button('WIN',True);self.button('WIN',False)
        self.assertEqual(self.router.selected,0);self.assertEqual(self.c[0].geometry.pan_x,0);self.assertEqual(self.c[1].geometry.pan_x,20)
        self.touch('down',1);self.router.select(1);self.touch('down',2);self.router.reset_input()
        self.assertFalse(self.router.contacts);self.assertFalse(self.router.contact_owners)
        self.assertTrue(all(not c.shift and not c.pressed for c in self.c))
    def test_encoder_keeps_source_timestamp_and_affects_selected_deck(self):
        self.switch();self.router.message(dict(type='panel',event=['turn','TOP1',1],timestamp=123.456))
        self.assertEqual(self.c[0].values['pitch'],0);self.assertGreater(self.c[1].values['pitch'],0)
        self.assertEqual(self.c[1].acceleration.history['TOP1'][0],123.456)
    def test_camera_link_preserves_scope_sound_and_held_contacts(self):
        self.router.select(1);self.touch('down',9);self.router.select(0)
        first,other=self.c;first.geometry.pan_x=40;first.geometry.overview_zoom=.8
        first.theme='EMBER';first.values['scope_gain']=2
        other.geometry.size=7;other.geometry.travel_mode='REAL MM';other.values['pitch']=-.03
        first.source_to_live=True;self.audio[1].calls.clear()
        first.visuals_linked=True
        self.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=10))
        self.assertTrue(other.visuals_linked);self.assertEqual(other.theme,'EMBER')
        self.assertEqual(other.label,'EMBER/2')
        self.assertEqual(other.geometry.pan_x,first.geometry.pan_x)
        self.assertEqual(other.geometry.overview_zoom,.8);self.assertEqual(other.values['scope_gain'],1)
        self.assertEqual(other.monitor_layout,'HORIZONTAL');self.assertIn(9,other.contacts)
        self.assertEqual(other.contacts[9][0],'disk');self.assertIn((22,1),self.audio[1].calls)
        self.assertFalse(any(key in (11,13,10) for key,value in self.audio[1].calls))
        self.assertEqual(other.geometry.size,7);self.assertTrue(other.geometry.overview_scale)
        self.assertEqual(other.values['pitch'],-.03);self.assertFalse(other.source_to_live)
        first.visuals_linked=False;old_pan=other.geometry.pan_x
        self.router.message(dict(type='panel',event=['turn','RIGHT3',1],timestamp=11))
        self.assertFalse(other.visuals_linked);self.assertEqual(other.geometry.pan_x,old_pan)
        self.assertNotEqual(first.geometry.pan_x,old_pan)
    def test_palette_is_shared_with_or_without_view_link(self):
        from palette import THEMES
        from geometry import settings_rows
        x,y,w,h=dict(settings_rows(3))['theme']
        for linked in (False,True):
            for selected in (0,1):
                self.router.select(selected)
                first,other=self.c[selected],self.c[1-selected]
                first.visuals_linked=linked
                first.change_view(2);first.settings_category(3)
                first.focus='theme';first.settings_level='EDIT'
                for theme in THEMES:
                    first.set_theme(theme)
                    before=[dict(c.values) for c in self.c]
                    for phase in ('down','up'):
                        self.router.message(dict(type='touch_contact',event=[phase,90,x+20,y+h/2],timestamp=10))
                    self.assertEqual(self.c[0].theme,self.c[1].theme)
                    self.assertNotEqual(first.theme,theme)
                    self.router.message(dict(type='panel',event=['turn','OP',1],timestamp=10))
                    self.assertEqual([c.theme for c in self.c],[theme,theme])
                    self.assertEqual([c.label for c in self.c],[theme+'/1',theme+'/2'])
                    self.assertEqual([c.values for c in self.c],before)
                    self.router.sync_shared(selected)
                self.router.select(1-selected)
                self.assertEqual(self.c[0].theme,self.c[1].theme)


    def test_camera_link_keeps_deck_setup_and_monitor_adjustments_independent(self):
        for scene in (0,1,2):
            for selected in (0,1) if scene==2 else (scene,):
                cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
                r=SessionControls(cs,selected,scene_view=scene);a,b=cs[selected],cs[1-selected]
                b.geometry.focus='INNER';b.geometry.orientation='TOP';b.geometry.travel_mode='REAL MM'
                b.values.update(scope_gain=3,scope_time=8192,mass=.2,slip=.12,pitch=.03)
                before=(b.geometry.focus,b.geometry.orientation,b.geometry.travel_mode,dict(b.values))
                a.geometry.overview_zoom=.3;a.geometry.pan_x=25;a.combined_zoom=.18;a.combined_pan_x=35
                a.visuals_linked=True;r.sync_shared(selected)
                self.assertEqual((b.geometry.focus,b.geometry.orientation,b.geometry.travel_mode,dict(b.values)),before)
                self.assertEqual(b.combined_pan_x if scene==2 else b.geometry.pan_x,35 if scene==2 else 25)
                a.marker_style='ARROW';a.beats=False;a.values['record_lines']=5;r.sync_shared(selected)
                self.assertEqual((b.marker_style,b.beats,b.values['record_lines']),('ARROW',False,5))

    def test_monitor_links_are_independent_of_camera_link_and_each_other(self):
        from itertools import product
        for selected,fx,gain,window in product((0,1),repeat=4):
            cs=[Controls(Audio(),lambda _:None) for _ in range(2)]
            r=SessionControls(cs,selected);a,b=cs[selected],cs[1-selected]
            a.visuals_linked=bool(fx)
            a.monitor_layout='VERTICAL RIGHT';a.values.update(scope_gain=3,scope_time=4096,scope_opacity=.4)
            a.scope_style='SIMPLE'
            for key,enabled in (('link_scope_gain',gain),('link_scope_window',window)):
                if enabled:a.setting(key)
            r.sync_shared(selected)
            self.assertEqual(b.monitor_layout,'VERTICAL RIGHT')
            self.assertEqual(b.values['scope_gain'],3 if gain else 1)
            self.assertEqual(b.values['scope_time'],4096 if window else 2048)
            self.assertEqual(b.scope_style,'SIMPLE');self.assertEqual(b.values['scope_opacity'],.4)
            self.assertEqual(tuple(getattr(b,k) for k in ('link_scope_gain','link_scope_window')),(bool(gain),bool(window)))
            # Edits from either focused deck follow only their own link switch.
            r.select(1-selected);b.set('scope_gain',.5);b.set('scope_time',8192)
            b.set_monitor_layout('OFF');r.sync_shared(1-selected)
            self.assertEqual(a.values['scope_gain'],.5 if gain else 3)
            self.assertEqual(a.values['scope_time'],8192 if window else 4096)
            self.assertEqual(a.monitor_layout,'OFF')

    def test_monitor_link_touch_and_operator_edit_and_restore(self):
        from geometry import settings_rows
        c=self.c[0];c.change_view(2);c.settings_category(4)
        for key in ('link_scope_gain','link_scope_window'):
            x,y,w,h=dict(settings_rows(4))[key]
            for phase in ('down','up'):self.router.message(dict(type='touch_contact',event=[phase,94,x+20,y+20],timestamp=10))
            self.assertTrue(getattr(c,key));self.assertTrue(getattr(self.c[1],key))
            c.focus=key;c.settings_level='EDIT'
            self.router.message(dict(type='panel',event=['turn','OP',1],timestamp=11))
            self.assertFalse(getattr(c,key));self.assertFalse(getattr(self.c[1],key))
            restored=Controls(Audio(),lambda _:None);restored.restore({key:True})
            self.assertTrue(getattr(restored,key))
            restored.restore({key:'true'});self.assertFalse(getattr(restored,key))

    def test_individual_visual_preferences_survive_deck_selection(self):
        first,other=self.c;first.theme='EMBER';other.theme='CLASSIC'
        first.values['scope_gain']=2;other.values['scope_gain']=.5
        first.monitor_layout='VERTICAL LEFT';other.monitor_layout='OFF'
        self.switch();self.switch()
        self.assertEqual((first.theme,other.theme),('CLASSIC','CLASSIC'))
        self.assertEqual((first.label,other.label),('CLASSIC/1','CLASSIC/2'))
        self.assertEqual((first.values['scope_gain'],other.values['scope_gain']),(2,.5))
        self.assertEqual((first.monitor_layout,other.monitor_layout),('OFF','OFF'))
    def test_legacy_label_and_material_preferences_cannot_override_theme(self):
        c=self.c[0]
        for old in ('WHITE','unknown',None):
            c.restore(dict(theme='PAPER',label=old,vinyl_color='JADE',label_target=2))
            self.assertEqual(c.label,'PAPER/1');self.assertEqual(c.vinyl_color,'BLACK')
        c.restore(dict(theme='unknown'));self.assertEqual(c.label,'SILVER/1')

if __name__=='__main__':unittest.main()
