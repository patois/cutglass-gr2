# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import math
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls,crossfade_gains
class Audio:
    def __init__(self):self.calls=[]
    def set(self,k,v):self.calls.append((k,v))
    def drag(self,frames,seconds,velocity,sigma=0,half=0,*,source_time=None):self.calls.append((11,frames));self.interval=seconds;self.noise=(sigma,half);self.source_time=source_time
    def scopes(self,*args,**kwargs):return None,None,SimpleNamespace(cue_valid=False,file_mode=0,file_epoch=0,cue_position=0,vinyl_head=0)
    def status(self):return SimpleNamespace(playing=False,recording=False,cue_valid=False)
class Tests(unittest.TestCase):
    def setUp(self):self.a=Audio();self.c=Controls(self.a,lambda _:None)
    def location(self,key):
        from geometry import settings_rows,SETTINGS_KEYS
        if key not in SETTINGS_KEYS[self.c.settings_page]:self.c.settings_category(next(i for i,keys in enumerate(SETTINGS_KEYS) if key in keys))
        rect=next(rect for k,rect in settings_rows(self.c.settings_page) if k==key)
        x,y,w,h=rect;return x+w/2,y+h/2
    def tap_setting(self,key,stamp=10):
        x,y=self.location(key)
        self.c.touch(['down',1,x,y],stamp);self.c.touch(['up',1,x,y],stamp+.001)

    def test_split_vertical_layout_keeps_deck_order_and_saved_choice(self):
        from geometry import monitor_rects,performance_bounds,performance_bottom,physical_control_rect
        for fader in (False,True):
            for transport in (False,True):
                left,right=monitor_rects('VERTICAL L/R',fader,transport)
                self.assertEqual((left[0],left[2],right[0],right[2]),(0,60,964,60))
                self.assertEqual(left[1:],right[1:])
                self.assertEqual(left[1]+left[3],performance_bottom('VERTICAL L/R',fader,transport))
        self.assertEqual(performance_bounds('VERTICAL L/R'),(60,964))
        self.c.restore(dict(monitor_layout='VERTICAL L/R'))
        self.assertEqual(self.c.monitor_layout,'VERTICAL L/R')
        self.assertEqual(self.c.content_bounds,(60,964))
        self.c.change_view(2);self.assertEqual(self.c.content_bounds,(0,1024))

    def test_stacked_horizontal_lanes_preserve_deck_order_and_clear_both_bars(self):
        from geometry import monitor_rects,performance_bounds,performance_bottom,lower_bars_top
        from settings_ui import value
        self.c.restore(dict(monitor_layout='HORIZONTAL'))
        self.assertEqual(value(self.c,'monitors'),'HORIZONTAL L/R')
        self.c.restore(dict(monitor_layout='HORIZONTAL STACKED'))
        self.assertEqual(value(self.c,'monitors'),'HORIZONTAL STACKED')
        for fader in (False,True):
            for transport in (False,True):
                top,bottom=monitor_rects('HORIZONTAL STACKED',fader,transport)
                # Half-width stack centered on the screen; heights stay unchanged.
                self.assertEqual((top[0],top[2],bottom[0],bottom[2]),(264,496,264,496))
                self.assertEqual(top[0]+top[2]/2,512)
                self.assertEqual(top[3]+bottom[3],77)
                self.assertEqual(top[1],monitor_rects('HORIZONTAL',fader,transport)[0][1])
                self.assertEqual(top[1]+top[3],bottom[1])
                self.assertLessEqual(bottom[1]+bottom[3],lower_bars_top(fader,transport))
                status=performance_bottom('HORIZONTAL STACKED',fader,transport)
                self.assertEqual(status,top[1])
                self.assertEqual(performance_bounds('HORIZONTAL STACKED'),(0,1024))

    def test_monitor_layout_persistence_and_visible_touch_routing(self):
        for layout,point in (('HORIZONTAL',(100,540)),('VERTICAL LEFT',(100,240)),('VERTICAL RIGHT',(950,300))):
            self.c.restore(dict(monitor_layout=layout));self.assertEqual(self.c.monitor_layout,layout)
            self.c.touch(['down',1,*point],10);self.assertEqual(self.c.contacts[1][0],'disk')
            self.c.touch(['cancel',1,*point],10.01)
        self.c.restore(dict(monitor_layout='OFF'))
        self.c.touch(['down',1,700,510],11);self.assertEqual(self.c.contacts[1][0],'disk')
        self.c.touch(['cancel',1,700,510],11.01)
        self.c.restore(dict(monitor_layout='invalid'));self.assertEqual(self.c.monitor_layout,'HORIZONTAL')
    def test_independent_status_bars_restore_space_and_preserve_panel_fader(self):
        from geometry import performance_bottom,monitor_rects
        for fader in (False,True):
            for transport in (False,True):
                self.c.restore(dict(fader_bar=fader,transport_bar=transport,monitor_layout='OFF'))
                self.assertEqual(self.c.fader_bar,fader);self.assertEqual(self.c.transport_bar,transport)
                self.assertEqual(performance_bottom('OFF',fader,transport),(561 if fader else 600)-(31 if transport else 0))
                rect=monitor_rects('VERTICAL LEFT',fader,transport)[0]
                self.assertEqual(rect[1],34);self.assertEqual(rect[1]+rect[3],performance_bottom("VERTICAL LEFT",fader,transport))
                self.assertEqual(rect[2],60)
        self.c.restore(dict(fader_bar=False,transport_bar=False,monitor_layout='OFF'))
        self.c.touch(['down',1,700,580],10);self.assertEqual(self.c.contacts[1][0],'disk')
        self.c.touch(['cancel',1,700,580],10.1)
        for value in (65535,0):self.c.message(dict(type='analog',values={'2':value}))
        self.assertEqual(self.c.values['mix'],0)
        self.c.restore(dict(fader_bar='false',transport_bar=0))
        self.assertTrue(self.c.fader_bar);self.assertTrue(self.c.transport_bar)
    def test_edge_monitor_does_not_cover_moved_vinyl_controls_or_fader_input(self):
        self.c.set_monitor_layout('VERTICAL LEFT');self.c.change_view(1)
        before=self.c.values['mix']
        self.c.touch(['down',1,100,240],10);self.assertEqual(self.c.contacts[1][0],'disk')
        self.c.touch(['cancel',1,100,240],10.01);self.assertEqual(self.c.values['mix'],before)
        x0,x1=self.c.fader_track
        self.c.touch(['down',1,(x0+x1)/2,582],10.1)
        self.assertEqual(self.c.contacts[1][0],'disk');self.assertEqual(self.c.values['mix'],before)
        self.c.touch(['up',1,(x0+x1)/2,582],10.2)
        self.c.touch(['down',1,160,50],10.3);self.c.touch(['up',1,160,50],10.4)
        self.assertEqual(self.c.geometry.size,12)
        self.c.change_view(2);self.c.settings_category(5);self.tap_setting('size');self.assertEqual(self.c.geometry.size,7)
        self.assertEqual(self.c.fader_track,self.c.geometry.fader_track)
    def test_monitor_touches_leave_display_values_unchanged(self):
        self.c.set_monitor_layout('VERTICAL LEFT');self.c.change_view(1);before=dict(self.c.values)
        self.c.touch(['down',1,100,240],10);self.c.touch(['move',1,100,200],10.1)
        self.assertEqual(self.c.values,before);self.assertEqual(self.c.contacts[1][0],'disk')
        self.c.touch(['move',1,30,220],10.2);self.assertEqual(self.c.values,before)
    def test_monitor_opacity_has_encoder_settings_and_saved_value(self):
        self.c.shift=True;self.c.turn('RIGHT7',-1,10);self.c.shift=False;self.assertAlmostEqual(self.c.values['scope_opacity'],.99)
        self.assertEqual(self.c.values['level'],.8)
        self.c.restore(dict(values=dict(scope_opacity=.3)))
        self.assertEqual(self.c.values['scope_opacity'],.3)
        self.c.change_view(2);self.c.settings_category(4)
        x,y=self.location('scope_opacity')
        self.c.touch(['down',1,x,y],11);self.assertEqual(self.c.contacts[1][1],'scope_opacity')
        self.c.touch(['move',1,x+210,y],11.1);self.assertAlmostEqual(self.c.values['scope_opacity'],.8)
    def test_settings_page_change_cancels_hidden_drag_and_has_no_mix(self):
        from geometry import SETTINGS_KEYS
        self.assertTrue(all('mix' not in keys for keys in SETTINGS_KEYS))
        self.c.change_view(2);x,y=self.location('input_gain');self.c.touch(['down',1,x,y],10)
        self.assertEqual(self.c.contacts[1][0],'setting_param')
        before=self.c.values['input_gain'];self.c.settings_category(3)
        self.c.touch(['move',1,900,160],10.1);self.assertEqual(self.c.values['input_gain'],before)
        self.c.touch(['down',2,100,540],10.2);self.assertNotEqual(self.c.contacts.get(2,('none',))[0],'scope')
    def test_settings_keeps_performance_encoders_stable_and_shows_right_context(self):
        from geometry import SETTINGS_PAGES
        self.c.change_view(2)
        for page in range(len(SETTINGS_PAGES)):
            self.c.settings_category(page);self.c.set('pitch',0)
            self.c.turn('TOP1',1,10);self.assertAlmostEqual(self.c.values['pitch'],.0008)
            before=self.c.values['level'];self.c.set('scope_opacity',.8)
            self.c.shift=True;self.c.turn('RIGHT7',-1,11);self.c.shift=False;self.assertAlmostEqual(self.c.values['scope_opacity'],.79)
            self.assertEqual(self.c.values['level'],before)
            self.assertEqual(self.c.encoder_popup[:2],('RIGHT7','scope_opacity'))
    def test_encoder_popup_does_not_capture_record_touch(self):
        self.c.turn('RIGHT5',1,10);before=dict(self.c.values)
        self.c.touch(['down',1,512,250],10.1)
        self.assertEqual(self.c.contacts[1][0],'disk');self.assertEqual(self.c.values,before)
    def test_env_toggles_rpm_once_on_release_with_or_without_shift(self):
        for shifted in (False,True):
            self.c.shift=shifted;self.c.set('rpm',100/3)
            self.c.shift=True;self.c.button('ENV',True);self.c.button('ENV',True)
            self.assertAlmostEqual(self.c.values['rpm'],100/3)
            self.c.button('ENV',False);self.assertEqual(self.c.values['rpm'],45)
            self.c.button('ENV',False);self.assertEqual(self.c.values['rpm'],45)
            self.c.button('ENV',True);self.c.button('ENV',False)
            self.assertAlmostEqual(self.c.values['rpm'],100/3)
    def test_pan_axes_zoom_and_shift_trim_source_have_distinct_ownership(self):
        x,y,z=self.c.camera_pan('pan_x'),self.c.camera_pan('pan_y'),self.c.zoom_value
        self.c.turn('RIGHT3',1,10)
        self.assertNotEqual(self.c.camera_pan('pan_x'),x);self.assertEqual(self.c.camera_pan('pan_y'),y)
        x=self.c.camera_pan('pan_x');self.c.shift=True;self.c.turn('RIGHT3',1,11)
        self.assertEqual(self.c.camera_pan('pan_x'),x);self.assertNotEqual(self.c.camera_pan('pan_y'),y)
        self.c.shift=False;self.c.turn('RIGHT4',1,12);self.assertNotEqual(self.c.zoom_value,z)
        gain=self.c.values['input_gain'];trim=self.c.values['level'];self.c.turn('RIGHT1',1,13)
        self.assertEqual(self.c.cue_source,'DECK 1');self.assertEqual(self.c.values['level'],trim);self.assertEqual(self.c.values['input_gain'],gain)
        actions=[];self.c.action=actions.append;self.c.shift=True;self.c.turn('RIGHT1',1,14)
        self.assertEqual(self.c.values['input_gain'],gain);self.assertEqual(actions,[])
        self.assertFalse(hasattr(self.c,'source_steps'))
    def test_capture_gain_settings_only_and_trim_available_for_live_and_file(self):
        for file in (False,True):
            c=Controls(Audio(),lambda _:None);c.file_info['mode']=file
            original=c.values['input_gain'];c.set('level',.4)
            c.turn('RIGHT1',1,10);self.assertEqual(c.values['level'],.4);self.assertEqual(c.cue_source,'DECK 1')
            self.assertEqual(c.values['input_gain'],original)
            c.turn('RIGHT1',1,11,key_override='input_gain');self.assertEqual(c.values['input_gain'],original)
            c.set('level',.4);c.shift=True;c.turn('TOP5',1,12)
            self.assertGreater(c.values['level'],.4);self.assertLess(c.values['level'],.42)
            c.shift=False;c.change_view(2);c.settings_category(0);c.focus='input_gain';c.settings_level='EDIT'
            c.turn('OP',-1,13);self.assertGreater(c.values['input_gain'],original)
            self.assertEqual(c.focus,'input_gain')

    def test_slip_is_live_and_fine_and_right2_selects_the_shared_curve(self):
        old=self.c.values['slip'];self.c.turn('RIGHT8',1,10)
        changed=self.c.values['slip'];self.assertGreater(changed,old)
        self.assertIn((17,changed),self.a.calls)
        self.c.set('slip',old);self.c.shift=True;self.c.turn('RIGHT8',1,11)
        self.assertAlmostEqual(self.c.values['slip']-old,(changed-old)/2)
        before=dict(self.c.values);self.c.turn('RIGHT2',1,12)
        self.assertEqual(self.c.values,before);self.assertEqual(self.c.fader_curve,'SHARP')
        self.assertEqual(self.a.calls[-1],(23,1))
        self.c.turn('RIGHT2',1,13);self.assertEqual(self.c.fader_curve,'EQUAL POWER')
        self.c.turn('RIGHT2',1,14);self.assertEqual(self.c.fader_curve,'LINEAR')
        self.c.turn('RIGHT2',-1,15);self.assertEqual(self.c.fader_curve,'EQUAL POWER')

    def test_camera_encoders_preserve_grip_and_do_not_change_mass_slip_or_audio(self):
        self.c.change_view(0);g=self.c.geometry;point=g.overview_project(g.radius*.9,0)
        self.c.touch(['down',1,*point],10)
        mass,slip=self.c.values['mass'],self.c.values['slip'];self.a.calls.clear()
        for name in ('RIGHT3','RIGHT4'):self.c.turn(name,1,10.01)
        self.c.shift=True;self.c.turn('RIGHT3',1,10.02);self.c.shift=False
        self.assertEqual(self.c.contacts[1][0],'disk')
        self.assertFalse(any(key in (10,11,16,17) for key,value in self.a.calls))
        self.assertEqual((self.c.values['mass'],self.c.values['slip']),(mass,slip))
        self.c.touch(['move',1,*point],10.03);self.assertAlmostEqual(self.a.calls[-1][1],0)
        self.c.reset_camera();self.assertEqual((g.zoom,g.pan_x,g.pan_y),(1,0,0))
        self.c.touch(['move',1,*point],10.04);self.assertAlmostEqual(self.a.calls[-1][1],0)
        self.c.touch(['cancel',1,*point],10.05)
        self.c.focus='mass';self.c.turn('OP',-1,11);self.assertEqual(self.c.values['mass'],mass)
        self.c.change_view(2);self.c.settings_level='EDIT';self.c.focus='mass';self.c.turn('OP',-1,11.1)
        self.assertNotEqual(self.c.values['mass'],mass)
    def test_win_resets_only_view_once_per_gesture(self):
        self.c.set('zoom',1);self.c.button('WIN',True)
        self.assertEqual(self.c.view,0);self.assertAlmostEqual(self.c.zoom_value,self.c.geometry.overview_fit)
        self.c.set('zoom',.5);self.c.button('WIN',True);self.assertEqual(self.c.zoom_value,.5)
        self.c.button('WIN',False);self.assertEqual(self.c.zoom_value,.5)
        self.c.button('WIN',True);self.assertAlmostEqual(self.c.zoom_value,self.c.geometry.overview_fit)
        self.c.button('WIN',False);self.c.change_view(1);self.assertEqual(self.c.view,0)
    def test_win_closes_calibration_when_switching_view(self):
        self.c.change_view(1);self.c.calibrating=True
        self.c.button('WIN',True);self.assertFalse(self.c.calibrating);self.assertEqual(self.c.view,0)
        self.c.button('WIN',False);self.assertEqual(self.c.view,0)
    def test_shift_mix_toggles_guide_on_press_with_safe_modifier_release(self):
        for view in (0,2,3):
            self.c.change_view(view);self.c.button('SHIFT',True)
            self.c.button('MIX',True);self.assertEqual(self.c.view,0);self.assertTrue(self.c.help)
            self.c.button('MIX',True);self.assertTrue(self.c.help)
            self.c.button('SHIFT',False);self.c.button('MIX',False);self.assertTrue(self.c.help)
            self.c.button('SHIFT',True);self.c.button('MIX',True);self.assertFalse(self.c.help)
            self.c.button('SHIFT',False);self.c.button('MIX',False)
            self.c.button('SETTINGS',True);self.c.button('SETTINGS',False);self.assertEqual(self.c.view,2)
            self.c.button('SETTINGS',True);self.c.button('SETTINGS',False);self.assertEqual(self.c.view,0)
    def test_touch_button_press_feedback_and_drag_away_cancellation(self):
        self.c.change_view(2)
        self.c.touch(['down',1,100,208],10);self.assertTrue(self.c.contacts[1][3])
        self.c.touch(['move',1,300,190],10.01);self.assertFalse(self.c.contacts[1][3])
        self.c.touch(['up',1,300,190],10.02);self.assertEqual(self.c.settings_page,0)
        self.c.touch(['down',1,100,208],10.03);self.c.touch(['move',1,300,190],10.04)
        self.c.touch(['move',1,100,208],10.05);self.assertTrue(self.c.contacts[1][3])
        self.c.touch(['up',1,100,208],10.06);self.assertEqual(self.c.settings_page,1)
        self.c.touch(['down',1,100,208],11);self.c.touch(['down',2,100,308],11)
        self.c.touch(['cancel',1,100,208],11.01);self.assertTrue(self.c.contacts[2][3])
        self.c.touch(['cancel',2,100,308],11.02);self.assertFalse(self.c.contacts)
    def test_tracking_metadata_requires_valid_grid_and_precise_position(self):
        self.c.view=1;g=self.c.geometry;point=g.project(g.radius*.9,0)
        self.c.touch(['down',1,*map(round,point)],10,point,[1023/799,599/479])
        moved=g.project(g.radius*.9*math.cos(.02),g.radius*.9*math.sin(.02))
        self.c.touch(['move',1,*map(round,moved)],10.012,moved,[1023/799,599/479])
        self.assertGreater(self.a.noise[0],0);self.assertGreater(self.a.noise[1],self.a.noise[0])
        self.assertEqual(self.c.touch_quantum,(1023/799,599/479))
        for grid in (None,[0,1],[1],['1',1],[float('nan'),1],[True,1]):
            self.c.touch(['move',1,*map(round,moved)],10.024,moved,grid)
            self.assertEqual(self.a.noise,(0,0))
        self.c.touch(['move',1,*map(round,moved)],10.036,None,[1023/799,599/479])
        self.assertEqual(self.a.noise,(0,0))
    def test_tracking_choice_and_contact_handoff(self):
        self.c.change_view(2);self.c.settings_category(1)
        self.tap_setting('tracking')
        self.assertFalse(self.c.tracking);self.assertEqual(self.a.calls[-1],(21,False))
        self.c.turn('OP',-1,10.1);self.assertTrue(self.c.tracking)
        self.tap_setting('tracking',10.2);self.assertFalse(self.c.tracking)
        self.c.restore(dict(tracking=True));self.assertTrue(self.c.tracking)
        self.c.restore(dict(tracking='invalid'));self.assertTrue(self.c.tracking)
        self.c.change_view(0);self.c.touch(['down',1,700,300],11);self.c.touch(['down',2,710,310],11)
        self.c.touch(['up',1,700,300],11.1)
        self.assertEqual(self.a.calls[-1],(22,1));self.assertEqual(self.c.contacts[2][0],'disk')
        self.c.setting('tracking');self.assertEqual(self.c.contacts[2][0],'blocked');self.assertIn((10,0),self.a.calls)
    def test_sound_settings_page_and_cartridge_controls(self):
        self.c.change_view(2);self.a.calls.clear()
        for phase in ('down','up'):self.c.touch([phase,1,100,208],10)
        self.assertEqual(self.c.view,2);self.assertEqual(self.c.settings_page,1)
        self.assertEqual(self.c.focus,'vinyl_advanced')
        self.tap_setting('cartridge',10.1)
        self.assertEqual(self.c.cartridge,'PHONO');self.assertEqual(self.a.calls[-1],(20,True))
        self.c.turn('OP',1,10.2);self.assertEqual(self.c.cartridge,'DIGITAL')
        self.tap_setting('cartridge',10.25)
        self.assertEqual(self.c.cartridge,'PHONO')
        for phase in ('down','up'):self.c.touch([phase,1,100,138],10.3)
        self.assertEqual(self.c.settings_page,0);self.assertEqual(self.c.focus,'source')
        self.assertEqual(self.c.cartridge,'PHONO')
    def test_cartridge_restore_is_safe_and_does_not_change_live_mix(self):
        self.c.restore(dict(cartridge='PHONO',settings_page=1))
        self.assertEqual(self.c.cartridge,'PHONO');self.assertEqual(self.c.settings_page,1)
        self.assertIn((20,True),self.a.calls);self.assertEqual(self.c.values['mix'],1)
        self.c.restore(dict(cartridge='invalid',settings_page='1'))
        self.assertEqual(self.c.cartridge,'DIGITAL');self.assertEqual(self.c.settings_page,0)
        self.assertIn((20,False),self.a.calls)
    def test_accurate_pickup_touch_operator_restore_and_deck_copy(self):
        self.c.restore(dict(cartridge='ACCURATE'))
        self.assertEqual(self.c.cartridge,'PHONO II');self.assertIn((20,2),self.a.calls)
        self.c.setting('cartridge');self.assertEqual(self.c.cartridge,'PHONO III')
        self.assertEqual(self.a.calls[-1],(20,3))
        self.c.setting('cartridge');self.assertEqual(self.c.cartridge,'DIGITAL')
        self.c.setting('cartridge');self.assertEqual(self.c.cartridge,'PHONO')
        self.c.setting('cartridge');self.assertEqual(self.c.cartridge,'PHONO II')
        self.c.edit_setting('OP','cartridge',-1,10);self.assertEqual(self.c.cartridge,'PHONO')
        self.c.edit_setting('OP','cartridge',1,10);self.assertEqual(self.c.cartridge,'PHONO II')
        self.c.edit_setting('OP','cartridge',1,10);self.assertEqual(self.c.cartridge,'PHONO III')
        self.c.edit_setting('OP','cartridge',1,10);self.assertEqual(self.c.cartridge,'PHONO III')
        self.c.restore(dict(cartridge='PHONO III'))
        from vinyl_config import capture_config,apply_config
        config=capture_config(self.c);self.c.setting('cartridge');apply_config(self.c,config)
        self.assertEqual(self.c.cartridge,'PHONO III');self.assertEqual(self.a.calls[-1],(20,3))
    def test_precise_contact_avoids_display_pixel_rounding(self):
        self.c.view=1;g=self.c.geometry
        points=[g.project(g.radius*.9,offset) for offset in (0,1.234)]
        for phase,stamp,point in zip(('down','move'),(10,10.012),points):
            self.c.message(dict(type='touch_contact',event=[phase,1,*[round(v) for v in point]],precise=point,timestamp=stamp))
        expected=(g.polar(*points[1])[0]-g.polar(*points[0])[0])*48000*1.8/(2*3.141592653589793)
        self.assertAlmostEqual(self.a.calls[-1][1],expected);self.assertTrue(self.c.precise_touch)
    def test_invalid_precise_coordinates_fall_back_to_legacy(self):
        for precise in ([float('nan'),300],[1],[2000,300],[True,1],[1,10**400],[1,float('inf')],None,'invalid'):
            self.c.touch(['down',1,700,390],10,precise)
            self.c.touch(['move',1,700,400],10.012,precise)
            self.assertFalse(self.c.precise_touch);self.assertEqual(self.a.calls[-1][0],11)
            self.c.reset_input()
    def test_saved_audio_buffer_choice_is_discrete_and_deferred(self):
        self.c.change_view(2);self.a.calls.clear()
        self.tap_setting('latency')
        self.assertEqual(self.c.output_latency_us,12000);self.assertEqual(self.c.applied_latency_us,6000)
        self.assertFalse(self.a.calls)
        self.c.turn('OP',-1,10.02);self.assertEqual(self.c.output_latency_us,20000)
        self.c.turn('OP',1,10.03);self.assertEqual(self.c.output_latency_us,12000)
        self.c.restore(dict(output_latency_us=32000));self.c.focus='latency'
        self.c.turn('OP',-1,10.04);self.assertEqual(self.c.output_latency_us,32000)
        self.c.turn('OP',1,10.05);self.assertEqual(self.c.output_latency_us,20000)
        self.c.restore(dict(output_latency_us=8000));self.assertEqual(self.c.output_latency_us,8000)
        for value in (0,40001,float('nan'),'6000',True):
            self.c.restore(dict(output_latency_us=value));self.assertEqual(self.c.output_latency_us,8000)
    def test_radial_stop_then_lift_does_not_fling_the_record(self):
        import math
        self.c.view=1;g=self.c.geometry
        def point(radius,angle):return g.project(radius*math.cos(angle),radius*math.sin(angle))
        self.c.touch(['down',1,*point(120,0)],10)
        for i in range(1,7):self.c.touch(['move',1,*point(120,i*.01)],10+i*.012)
        self.c.touch(['move',1,*point(100,.06)],10.084)
        self.c.touch(['up',1,*point(100,.06)],10.088)
        self.assertEqual(self.a.calls[-1],(13,0));self.assertEqual(self.c.last_release['speed'],0)
    def test_independent_contacts(self):
        for i in range(5):self.c.touch(['down',i,350+i*10,240])
        self.assertEqual(len(self.c.contacts),5)
        self.c.touch(['up',0,350,240]);self.assertEqual(len(self.c.contacts),4)
        self.assertNotEqual(self.a.calls[-1],(10,0))
        self.c.touch(['move',1,400,240]);self.c.flush_grip();self.assertEqual(self.a.calls[-1][0],11)
        for i in range(1,5):self.c.touch(['cancel',i,0,0])
        self.assertEqual(self.a.calls[-1],(10,0))
    def test_recovery_and_fresh_gesture(self):
        self.c.button('PLAY',True);self.c.button('PRESET',True);self.c.button('PLAY',False);self.c.button('PRESET',False)
        self.assertFalse(self.a.calls)
        self.c.button('PLAY',True);self.c.button('PLAY',False);self.assertEqual(self.a.calls[-1],(0,True))
    def test_consumed_chord_without_releases_allows_fresh_play(self):
        self.c.button('PLAY',True);self.c.button('PRESET',True)
        self.c.button('PLAY',True);self.c.button('PLAY',False)
        self.assertEqual(self.a.calls,[(0,True)])
    def test_shift_play_jumps_live_after_shift_released_first(self):
        self.c.button('SHIFT',True);self.c.button('PLAY',True)
        self.c.button('SHIFT',False);self.c.button('PLAY',False)
        self.assertEqual(self.a.calls,[(14,1)])
    def test_shift_recovery_chord_suppresses_live_jump(self):
        self.c.button('SHIFT',True);self.c.button('PLAY',True);self.c.button('PRESET',True)
        self.c.button('SHIFT',False);self.c.button('PLAY',False);self.c.button('PRESET',False)
        self.assertFalse(self.a.calls)
    def test_fine_encoder_lands_on_zero_from_touch_offsets_and_leaves_it(self):
        for initial in (.00003,.0003,.0007,-.00003,-.0003,-.0007):
            self.c.set('pitch',initial);self.c.shift=True
            direction=-1 if initial>0 else 1
            for index in range(3):
                self.c.turn('TOP1',direction,10+index*.001)
                if self.c.values['pitch']==0:break
            self.assertEqual(self.c.values['pitch'],0.0)
            for stamp in (10.01,10.02):
                self.c.turn('TOP1',direction,stamp);self.assertEqual(self.c.values['pitch'],0.0)
            self.c.turn('TOP1',direction,10.03)
            self.assertAlmostEqual(self.c.values['pitch'],direction*.0004)
        self.c.set('pitch',.0007);self.c.turn('TOP1',-3,11)
        grouped=self.c.values['pitch'];self.c.set('pitch',.0007)
        for i in range(3):self.c.turn('TOP1',-1,12+i*.01)
        self.assertEqual(self.c.values['pitch'],grouped)
    def test_fine_unity_center_and_logarithmic_controls_are_reachable(self):
        self.c.shift=True;self.c.change_view(2);self.c.settings_level='EDIT'
        for key,encoder,value,direction,target in (('input_gain','OP',.99,-1,1),('mix','OP',.499,-1,.5),('scope_gain','RIGHT5',.99,1,1),('scope_time','RIGHT6',2040,1,2048),('level','TOP5',.0003,-1,0)):
            self.c.set(key,value);self.c.turn(encoder,direction,10)
            self.assertEqual(self.c.values[key],target)
        before=self.c.values['pitch'];self.c.turn('TOP1',0,11);self.assertEqual(self.c.values['pitch'],before)
    def test_operator_and_fine(self):
        self.c.change_view(2);self.c.settings_level='EDIT'
        self.c.turn('OP',-1,1);self.assertGreater(self.c.values['pitch'],0)
        self.c.set('pitch',0);self.c.shift=True;self.c.turn('TOP1',1,2)
        self.assertAlmostEqual(self.c.values['pitch'],.0004)
    def test_slow_fader_accumulates(self):
        def adc(x):self.c.message(dict(type='analog',values={'2':x}))
        adc(65535);adc(65535)
        for value in range(65534,65000,-1):adc(value)
        self.assertLess(self.c.values['mix'],.995)
        self.c.set('mix',.25);self.assertTrue(self.c.pickup)
    def test_touch_ramp_uses_source_time(self):
        self.c.touch(['down',1,700,390],10)
        self.c.touch(['move',1,700,400],10.016)
        self.assertAlmostEqual(self.a.interval,.016)
    def test_crossing_spindle_does_not_jump(self):
        self.c.touch(['down',1,700,390],10)
        self.c.touch(['move',1,512,390],10.016)
        self.c.touch(['move',1,324,390],10.032)
        self.assertEqual(self.a.calls[-1],(11,0))
        self.c.touch(['up',1,512,390],10.048)
        self.assertEqual(self.a.calls[-1],(13,0))
    def test_two_contacts_through_scopes_preserve_vinyl_hold_and_values(self):
        before=dict(self.c.values)
        self.c.touch(['down',1,100,540]);self.c.touch(['down',2,100,2900])
        self.c.touch(['move',2,500,540]);self.assertEqual(self.c.values,before)
        self.c.touch(['up',2,500,540]);self.assertIn(1,self.c.contacts)
        self.c.touch(['move',1,50,530]);self.assertEqual(self.c.values,before)
        self.assertEqual(self.c.contacts[1][0],'disk')
    def test_settings_toggle_and_saved_action(self):
        self.c.button('SETTINGS',True);self.c.button('SETTINGS',False);self.assertEqual(self.c.view,2)
        self.c.settings_category(4)
        self.tap_setting('beats');self.assertFalse(self.c.beats)
        self.c.turn('OP',-1,10);self.assertTrue(self.c.beats)
    def test_fader_crossfade_pickup_and_endpoints(self):
        def adc(x):self.c.message(dict(type='analog',values={'2':x}))
        adc(30000);adc(32000);self.assertTrue(self.c.pickup)
        adc(65535);self.assertFalse(self.c.pickup);self.assertEqual(self.c.values['mix'],1)
        adc(0);self.assertEqual(self.c.values['mix'],0)
        adc(32768);self.assertAlmostEqual(self.c.values['mix'],.5,places=4)
        self.assertEqual(self.c.values['pitch'],0)
        self.c.touch(['down',1,700,390]);self.assertFalse(self.c.pickup)
    def test_legacy_fader_settings_migrate_to_audible_crossfade(self):
        self.c.restore(dict(fader_mode='CUT',values=dict(cut=0,monitor=0,pitch=.02)))
        self.assertEqual(self.c.values['cut'],1);self.assertEqual(self.c.values['monitor'],1)
        self.assertEqual(self.c.values['mix'],1);self.assertEqual(self.c.values['pitch'],.02)
        self.assertEqual(self.c.fader_mode,'MIX')
    def test_saved_mixer_values_remain_intact(self):
        self.c.restore(dict(mix_schema=1,values=dict(mix=.25,monitor=.4,cut=.6)))
        self.assertEqual(self.c.values['mix'],.25);self.assertEqual(self.c.values['monitor'],.4)
        self.assertEqual(self.c.values['cut'],1);self.assertAlmostEqual(self.c.values['level'],.8*.6)
    def test_center_full_crossfade_curve(self):
        for position,expected in ((0,(1,0)),(.25,(1,.5)),(.5,(1,1)),(.75,(.5,1)),(1,(0,1))):
            self.assertEqual(crossfade_gains(position),expected)
    def test_sharp_contour_and_cut_lag_editing(self):
        self.c.change_view(2);self.c.settings_category(8)
        self.tap_setting('fader_curve')
        self.assertEqual(self.c.fader_curve,'SHARP');self.assertEqual(self.a.calls[-1],(23,True))
        self.c.turn('OP',1,10.1);self.assertEqual(self.c.fader_curve,'BLEND')
        self.tap_setting('fader_curve',10.15);self.assertEqual(self.c.fader_curve,'SHARP')
        self.tap_setting('cut_lag',10.2);self.assertEqual(self.c.focus,'cut_lag')
        self.c.turn('OP',-1,11);self.assertAlmostEqual(self.c.values['cut_lag'],1.1)
        self.c.shift=True;self.c.turn('OP',-1,12);self.assertAlmostEqual(self.c.values['cut_lag'],1.15)
        self.assertEqual(self.c.values['mix'],1);self.assertEqual(self.c.values['pitch'],0)
        for mm,gains in ((0,(1,0)),(1,(1,0)),(1.5,(1,.5)),(2,(1,1)),(50,(1,1)),(98.5,(.5,1)),(99,(0,1)),(100,(0,1))):
            actual=crossfade_gains(mm/100,'SHARP',1)
            for a,b in zip(actual,gains):self.assertAlmostEqual(a,b)
    def test_fader_preferences_validation_and_legacy_default(self):
        self.c.restore(dict(fader_curve='SHARP',mix_schema=1,values=dict(cut_lag=2.5,mix=.5)))
        self.assertEqual(self.c.fader_curve,'SHARP');self.assertEqual(self.c.values['cut_lag'],2.5)
        self.assertIn((23,True),self.a.calls);self.assertIn((24,2.5),self.a.calls)
        self.assertEqual(crossfade_gains(.5,self.c.fader_curve,2.5),(1,1))
        self.c.restore(dict(fader_curve='bad',values=dict(cut_lag=float('nan'))))
        self.assertEqual(self.c.fader_curve,'BLEND');self.assertEqual(self.c.values['cut_lag'],1)
        self.c.set('cut_lag',100);self.assertEqual(self.c.values['cut_lag'],5)
        self.c.restore({});self.assertEqual(self.c.fader_curve,'BLEND');self.assertEqual(self.c.values['cut_lag'],1)
    def test_visual_fader_is_read_only_and_touches_reach_vinyl(self):
        x0,x1=self.c.geometry.fader_track;before=dict(self.c.values);self.c.pickup=False
        self.c.touch(['down',1,(x0+x1)/2,583]);self.assertEqual(self.c.values,before)
        self.assertEqual(self.c.contacts[1][0],'disk');self.assertFalse(self.c.pickup)
        self.c.touch(['move',1,x1,583]);self.assertEqual(self.c.values,before)
        self.c.touch(['up',1,x1,583]);self.assertNotIn(1,self.c.contacts)
    def test_input_loss_cancels(self):
        self.c.touch(['down',1,350,240]);self.c.reset_input();self.assertEqual(self.a.calls[-1],(10,0));self.assertFalse(self.c.contacts)
    def test_source_to_live_and_visual_scope_settings_are_boolean_and_restore(self):
        self.assertFalse(self.c.source_to_live);self.assertFalse(self.c.visuals_linked)
        self.c.change_view(2);self.c.settings_category(0);self.tap_setting('source_to_live')
        self.assertTrue(self.c.source_to_live)
        self.c.focus='source_to_live';self.c.turn('OP',1,10)
        self.assertFalse(self.c.source_to_live);self.assertIn((26,0),self.a.calls)
        self.c.settings_category(9);self.tap_setting('visuals_linked')
        self.assertTrue(self.c.visuals_linked)
        self.c.restore(dict(source_to_live=True,visuals_linked=True))
        self.assertTrue(self.c.source_to_live);self.assertTrue(self.c.visuals_linked)
        self.c.restore(dict(source_to_live='yes',visuals_linked=1))
        self.assertFalse(self.c.source_to_live);self.assertFalse(self.c.visuals_linked)

    def test_motion_passes_source_event_time_to_audio(self):
        a=Audio();c=Controls(a,lambda _:None)
        point=c.geometry.overview_project(100,0)
        c.message(dict(type='touch_contact',event=['down',1,*map(round,point)],precise=point,timestamp=123.25))
        point=c.geometry.overview_project(99,10)
        c.message(dict(type='touch_contact',event=['move',1,*map(round,point)],precise=point,timestamp=123.258))
        self.assertEqual(a.source_time,123.258)

if __name__=='__main__':unittest.main()
