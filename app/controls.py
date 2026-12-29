# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
from tap_tempo import TapTempo
from pickup_names import PICKUPS,normalize as normalize_pickup,code as pickup_code

from popup_time import duration as popup_duration
from contextlib import nullcontext
import importlib.util
import json
import math
import os
import socket
import secrets
import time
from encoder_response import Acceleration
from motion import Motion
from multi_grip import MultiGrip
from record_angle import hold_contact
from device_lights import LIGHT_RANGES
from screen_saver import TIMEOUTS,TYPES,DIM_LEDS
from crossfader import FADER_CURVES,curve_code,crossfade_gains
from file_browser import ROW_RECTS as FILE_ROWS
from palette import THEMES
from labels import label_key,vinyl_color
from file_timeline import REPEATS,ORDERS,TRACK_MODES,track_mode,track_policy
from scratch_markers import MARKER_POSITIONS,MARKER_STYLES,MARKER_CARDS,MARKER_BACK
from geometry import valid_quantum,numeric_pair,LOAD_CONFIRM_BUTTONS,Geometry,settings_keys,SCRATCH_RESPONSES,inside,SIZE_BUTTONS,FOCUS_BUTTONS,ORIENTATION_BUTTON,CALIBRATE_BUTTON,SIDE_TOP,SIDE_STEP,SIDE_HEIGHT,FOCUS_FRACTIONS,ORIENTATIONS,TOP_HEIGHT,OVERVIEW_TOP,VINYL_TOP,SETTINGS_TABS,SETTINGS_KEYS,settings_rows,settings_help_rect,settings_pages,settings_tabs,settings_parent,SETTINGS_PARENTS,SETTINGS_SUBPAGE_BAR,GLOBAL_PAGES,MONITOR_LAYOUTS,monitor_rects,performance_bottom,performance_bounds

path=os.environ.get('GR2_ENCODER_RESPONSE_PATH')
if path:
    try:
        spec=importlib.util.spec_from_file_location('shared_encoder',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        if module.API_VERSION==2:Acceleration=module.Acceleration
    except (OSError,ImportError,AttributeError):pass

TOP=['pitch','bend','torque','brake','level']
RIGHT=['cue_source','fader_curve','pan_x','zoom','scope_gain','scope_time','scope_opacity','slip']
RANGES=dict(record_lines=(0,8),warning_lead=(1,120),zoom=(.05,1),pan_x=(-360,360),pan_y=(-360,360),scope_opacity=(0,1),cut_lag=(0,5),pitch=(-.10,.10),torque=(.1,2),brake=(.05,2),level=(0,1),input_gain=(0,4),monitor=(0,1),mix=(0,1),cut=(0,1),scope_gain=(.25,8),scope_time=(128,65536),width_mm=(100,220),height_mm=(50,150),mass=(.035,.25),slip=(.01,.35))
RANGES.update(LIGHT_RANGES)
RANGES.update(eq_low=(-1,1),eq_mid=(-1,1),eq_high=(-1,1),eq_trim=(0,2))
KEYS=dict(cut_lag=24,pitch=2,rpm=3,torque=4,brake=5,level=6,input_gain=7,monitor=8,cut=9,mass=16,slip=17,mix=19)
DEFAULTS=dict(record_lines=1,warning_lead=15,scope_opacity=1,cut_lag=1,pitch=0,rpm=100/3,torque=.7,brake=.3,level=.8,input_gain=1,monitor=1,mix=1,cut=1,scope_gain=1,scope_time=2048,mass=.14,slip=.16)
DEFAULTS.update(eq_low=0,eq_mid=0,eq_high=0,eq_trim=1)
KEYS.update(eq_low=32,eq_mid=33,eq_high=34,eq_trim=35)
BUTTON_ACTIONS=dict(ENV='QUARTZ',EFX='CAMERA LINK',PEQ='BANK')

# Only meaningful interior points need a hold; endpoints already clamp naturally.
# Slipmat friction intentionally has no anchor during this owner trial.
DETENT_ANCHORS=dict(pitch=(0.,),torque=(.7,),brake=(.3,),level=(.8,),
                    eq_low=(0.,),eq_mid=(0.,),eq_high=(0.,),eq_trim=(1.,),
                    input_gain=(1.,),mix=(.5,),mass=(.14,),cut_lag=(1.,),warning_lead=(15.,),
                    scope_gain=(1.,),scope_time=(2048.,),pan_x=(0.,),pan_y=(0.,))

class EncoderDetents:
    """Shared, source-timed capture and two-click hold for continuous edits."""
    HOLD_CLICKS=2.
    PAUSE=.6
    def __init__(self):self.pending={};self.bindings={}
    def clear(self,target=None):
        if target is None:self.pending.clear();self.bindings.clear()
        else:self.pending.pop(target,None)
    def bind(self,encoder,target):
        old=self.bindings.get(encoder)
        if old!=target:
            if old is not None:self.clear(old)
            self.bindings[encoder]=target
    def adjust(self,target,encoder,current,delta,travel,anchors,timestamp,limits,logarithmic=False):
        self.bind(encoder,target)
        direction=1 if delta>0 else -1
        now=float(timestamp) if type(timestamp) in (int,float) and math.isfinite(timestamp) else time.monotonic()
        state=self.pending.pop(target,None)
        remaining=0.
        if state:
            anchor,previous_direction,remaining,stamp=state
            if current!=anchor or direction!=previous_direction or not 0<=now-stamp<=self.PAUSE:remaining=0.
        lo,hi=limits
        ordered=sorted((a for a in anchors if lo<a<hi),reverse=direction<0)
        motion=abs(delta)
        # Consume actual detents, including grouped/fractional source events.
        while motion>1e-12:
            if remaining>0:
                used=min(motion,remaining);motion-=used;remaining-=used
                continue
            portion=min(1.,motion);motion-=portion
            wanted=current*math.exp(direction*travel*portion) if logarithmic else current+direction*travel*portion
            tolerance=max(1e-12,abs(wanted-current)*1e-9)
            for anchor in ordered:
                crossed=(current<anchor and wanted>=anchor-tolerance) if direction>0 else (current>anchor and wanted<=anchor+tolerance)
                if crossed:
                    wanted=float(anchor);remaining=self.HOLD_CLICKS;break
            current=max(lo,min(hi,wanted))
            if current==(hi if direction>0 else lo):break
        if remaining>0:self.pending[target]=(current,direction,remaining,now)
        return current

class Controls:
    def __copy__(self):
        # Frame selection copies the layout under the shared input lock.
        # Nested objects stay shared until a specific view snapshots them.
        frame=object.__new__(type(self))
        frame.__dict__=self.__dict__.copy()
        return frame

    @property
    def scope_style(self):
        """Canonical legacy preference; detailed monitors have been retired."""
        return 'SIMPLE'

    @scope_style.setter
    def scope_style(self,value):
        pass

    def __init__(self,audio,action,geometry=None):
        self.audio=audio;self.action=action;self.values=dict(DEFAULTS);self.bend=0.;self.bend_until=0.;self.lights=None
        self.tap_tempo=TapTempo();self.tempo_popup=False;self.tempo_hint='';self.automatic_beat_values=((None,0),(None,0))
        self.values.update({key:0. for key in LIGHT_RANGES})
        self.last_release=None
        self.contacts={};self.grip=None;self.pressed={};self.settings_hold_used=False;self.settings_hold_target=None;self.quick_setting_popup=None;self.settings_popup_after=0;self.quick_setting_edit=False;self.last_setting=dict(key='theme',deck=0,camera_family='SINGLE');self.shift=False;self.focus='pitch';self.help=False
        self.radius_lock=False;self._locked_radius_mm=None
        self.guide_selected='WIN';self.guide_shift=False;self.guide_live=False;self.guide_fader_seen=None
        self.acceleration=Acceleration();self.detents=EncoderDetents();self.previous=None;self.applied=None;self.pickup=True
        self.combined_zoom=None;self.combined_pan_x=self.combined_pan_y=0.
        self.geometry=geometry or Geometry();self.view=0;self.performance_view=0;self.calibrating=False
        self.output_latency_us=self.applied_latency_us=getattr(audio,'output_latency_us',6000)
        self.track_preview_deadline=None;self.track_cancel_button=False
        self.transport_bar=True;self.fader_bar=True;self.fader_cut_cue=True;self.monitor_layout='HORIZONTAL';self.scope_style='SIMPLE';self.link_scope_layout=False;self.link_scope_gain=False;self.link_scope_window=False;self.fader_curve='BLEND';self.settings_page=0;self.settings_global_page=3;self.settings_deck_page=1;self.cartridge='DIGITAL';self.camera_family='SINGLE';self.pending_zoom_compensation=None;self.tracking=True;self.hand_follow=self.hand_follow_active="CURRENT";self.touch_quantum=None
        self.track_action='LOAD NOW';self.repeat='OFF';self.order='FORWARD';self.shuffle_seed=secrets.randbits(32);self.end_warning=True;self.precise_touch=False;self.theme='SILVER';self.black_vinyl=False;self.visual_quality='PERFORMANCE';self.beats=True;self.fader_mode='MIX';self.preferences_dirty=False
        self.browser=None;self.browser_op_press=None;self.file_deck=None;self.file_info=dict(queued_track=None,queued_ready=False,queued_name='',mode=False,loading=False,names=(),paths=(),selected=0,current=0,phase='EMPTY',error='',desired=False,frames=0,position=0,first=0,end=0)
        self.invert_pan=False;self.ask_load=True;self.load_question=None;self.load_yes=True;self.load_paths=None;self.load_append=False;self.question_kind='load';self.vinyl_copy_review=None
        self.browser_return=0;self.settings_level="CATEGORIES";self.settings_index=0
        self.marker_position='OUTER';self.marker_style='LINE';self.marker_picker=None;self.scratch_guide=True;self.cue_markers=[None,None];self.last_cue_action=None
        self.scratch_prediction=False;self.scratch_prediction_active=False;self.hf_limiter=False;self.pitch_range=8;self.eq_type='CLASSIC';self.encoder_bank='DJ EQ'
        self.cue_device='';self.cue_source='MAIN';self.cue_profile='FAST';self.cue_devices=[];self.cue_status='OFF'
        self.screen_saver=0;self.screen_saver_type='BLANK';self.screen_saver_leds='DISABLED'
        self.encoder_overlay=True;self.button_popups=True;self.popup_time='MEDIUM';self.button_popup=None
        self.settings_help=None
        self.source_cursor=None;self.source_pending=None;self.source_preview_error='';self.source_manual=False;self.op_source_press=None
        self.op_track_pending=None;self.op_track_press=None
        self.diagnostics_enabled=True
        self.operator_events=0;self.operator_steps=0;self.operator_travel=0
        self.source='analog';self.source_to_live=False;self.live_guard=True;self.visuals_linked=False;self.notice='CONTINUOUS RAM CAPTURE / TOUCH TO SCRATCH';self.running=True;self.encoder_popup=None
    @property
    def operator_input_popup(self):
        popup=self.encoder_popup
        return bool(popup and popup[1]=='source' and time.monotonic()<popup[2]
                    and (not popup[0] or not popup[0].startswith('DECK') or popup[0]=='DECK'+str(getattr(self,'deck_index',0)+1)))
    @property
    def locked_radius_mm(self):
        return self._locked_radius_mm if self.record_members() else None
    def contact_weight_radius(self,geometry,x,y,view=0):
        if self._locked_radius_mm is not None:return self._locked_radius_mm
        _,radius,_,limit=geometry.contact(x,y,view)
        return radius/limit*geometry.radius
    def contact_delta(self,contact,geometry,angle,radius,limit,view,prior=None):
        delta=geometry.scratch_delta(contact[1].angle,angle,view)
        if self._locked_radius_mm is not None:
            _,previous,_,old_limit=prior if prior is not None else geometry.contact(contact[2],contact[3],view)
            # Tangential travel / first-contact lever arm. Pure radial motion
            # remains silent; averaging endpoint radii is symmetric on reversal.
            delta*=geometry.radius*(previous/old_limit+radius/limit)/2/self._locked_radius_mm
        return delta
    @property
    def requested_zoom_compensation(self):
        return self.geometry.compensates_zoom if self.pending_zoom_compensation is None else self.pending_zoom_compensation
    def request_zoom_compensation(self,enabled):
        enabled=bool(enabled)
        if enabled==self.requested_zoom_compensation:return
        if enabled==self.geometry.compensates_zoom:self.pending_zoom_compensation=None
        elif self.record_members():self.pending_zoom_compensation=enabled
        else:self.geometry.zoom_compensation=enabled;self.pending_zoom_compensation=None
        self.encoder_popup=('MOD','zoom_compensation',time.monotonic()+popup_duration(self,'brief'))
        self.preferences_dirty=True;self.action('geometry')
    def apply_pending_compensation(self):
        if self.pending_zoom_compensation is not None and not self.record_members():
            self.geometry.zoom_compensation=self.pending_zoom_compensation;self.pending_zoom_compensation=None
            self.preferences_dirty=True
    def set_guide_live(self,enabled):
        self.guide_live=bool(enabled);self.guide_fader_seen=self.previous
        if not enabled:
            self.cancel_manual_source()
            self.source_pending=self.source_cursor=None;self.source_preview_error=''
            if self.encoder_popup and self.encoder_popup[1]=='source':self.encoder_popup=None
        # Never execute a button release that began in another guide mode.
        self.pressed={key:None for key in self.pressed}
        for c in getattr(self,'theme_decks',(self,)):
            c.pickup=True;c.applied=None
    def guide_preview(self,event):
        if not (self.help and self.view==0 and not self.guide_live):return False
        kind,name=event[:2]
        if kind=='turn':
            if event[2]:self.guide_selected=name
            return True
        if kind!='button' or name=='SHIFT':return False
        if name=='MIX' and self.shift:return False
        if event[2]:self.guide_selected='OP' if name=='OP_PUSH' else name
        else:self.pressed.pop(name,None)
        return True
    @staticmethod
    def fader_value(raw):
        v=int(raw)
        return 0 if v<256 else 65535 if v>65279 else v
    def guide_analog(self,values):
        if not (self.help and self.view==0 and not self.guide_live):return False
        if '2' in values:
            v=self.fader_value(values['2'])
            if self.guide_fader_seen is None:self.guide_fader_seen=v
            elif abs(v-self.guide_fader_seen)>=96:self.guide_selected='FADER';self.guide_fader_seen=v
            for c in getattr(self,'theme_decks',(self,)):
                c.previous=v;c.applied=None;c.pickup=True
        return True
    def settings_help_interaction(self):
        self.settings_help=None
    def settings_help_key(self):
        key='marker_style' if self.marker_picker is not None else self.focus
        eligible=self.view==2 and not self.calibrating and not self.help and self.load_question is None and (self.marker_picker is not None or self.settings_level!='CATEGORIES')
        if not eligible or self.settings_help!=key:self.settings_help=None
        return self.settings_help
    @property
    def content_bounds(self):return (0,1024) if self.view in (2,3) else performance_bounds(self.monitor_layout)
    @property
    def camera_view(self):return self.view if self.view in (0,1) else self.performance_view
    @property
    def zoom_value(self):
        if self.combined_camera_active:
            from deck_scene import combined_fit
            return self.combined_zoom if self.combined_zoom is not None else combined_fit(self)
        return self.geometry.actual_zoom(self.camera_view)
    @property
    def combined_camera_active(self):return getattr(self,'scene_view',0)==2 and self.camera_view==0
    def camera_pan(self,key):return getattr(self,'combined_'+key) if self.combined_camera_active else getattr(self.geometry,key)
    @property
    def fader_track(self):
        x0,x1=self.geometry.fader_track;shift=self.content_bounds[0]
        return x0+shift,x1+shift
    def restore(self,preferences):
        self.detents.clear()
        from usb_cue import restore
        restore(self,preferences)
        self.geometry.record_angle=preferences.get('record_angle') is True
        camera=preferences.get('combined_camera',{})
        if isinstance(camera,dict):
            for key in ('zoom','pan_x','pan_y'):
                value=camera.get(key)
                if type(value) in (float,int) and math.isfinite(value) and RANGES[key][0]<=value and (key=='zoom' or value<=RANGES[key][1]):setattr(self,'combined_'+key,min(1.,float(value)) if key=='zoom' else float(value))
        latency=preferences.get('output_latency_us')
        if type(latency) is int and 6000<=latency<=40000:self.output_latency_us=latency
        self.camera_family='TWO DECKS' if preferences.get('camera_family')=='TWO DECKS' else 'SINGLE'
        self.audio.set(38,False)
        self.hand_follow="OBSERVER" if preferences.get("hand_follow")=="OBSERVER" else "CURRENT"
        self.audio.set(41,self.hand_follow=="OBSERVER")
        self.cartridge=normalize_pickup(preferences.get('cartridge'))
        self.audio.set(20,PICKUPS.index(self.cartridge))
        self.encoder_bank='UTILITY' if preferences.get('encoder_bank')=='UTILITY' else 'DJ EQ'
        self.scratch_prediction=preferences.get('scratch_prediction') is True;self.audio.set(40,self.scratch_prediction)
        self.radius_lock=preferences.get('radius_lock') is True
        self.hf_limiter=preferences.get('hf_limiter') is True;self.audio.set(39,self.hf_limiter)
        self.eq_type='ISOLATOR' if preferences.get('eq_type')=='ISOLATOR' else 'CLASSIC';self.audio.set(36,self.eq_type=='ISOLATOR')
        self.fader_curve=preferences.get('fader_curve') if preferences.get('fader_curve') in FADER_CURVES else 'BLEND';self.audio.set(23,curve_code(self.fader_curve))
        self.set('cut_lag',DEFAULTS['cut_lag'])
        tracking=preferences.get('tracking',True);self.tracking=tracking if type(tracking) is bool else True;self.audio.set(21,self.tracking)
        page=preferences.get('settings_page');self.settings_page=page if type(page) is int and 0<=page<len(SETTINGS_KEYS) else 0
        for key in ('transport_bar','fader_bar','encoder_overlay','button_popups','scratch_guide','fader_cut_cue'):
            value=preferences.get(key,True);setattr(self,key,value if type(value) is bool else True)
        self.monitor_layout=preferences.get('monitor_layout') if preferences.get('monitor_layout') in MONITOR_LAYOUTS else 'HORIZONTAL'
        self.scope_style='SIMPLE'
        from popup_time import select
        self.popup_time=select(preferences.get('popup_time'))
        self.screen_saver_type=preferences.get('screen_saver_type') if preferences.get('screen_saver_type') in TYPES else 'BLANK'
        self.screen_saver_leds=preferences.get('screen_saver_leds') if preferences.get('screen_saver_leds') in DIM_LEDS else 'DISABLED'
        timeout=preferences.get('screen_saver')
        self.screen_saver=timeout if type(timeout) is int and timeout in TIMEOUTS else 0
        self.visual_quality=preferences.get('visual_quality') if preferences.get('visual_quality') in ('FULL','PERFORMANCE') else 'PERFORMANCE'
        self.black_vinyl=preferences.get('black_vinyl') is True
        self.theme=preferences.get('theme') if preferences.get('theme') in THEMES else 'SILVER'
        self.marker_position=preferences.get('marker_position') if preferences.get('marker_position') in MARKER_POSITIONS else 'OUTER'
        self.marker_style=preferences.get('marker_style') if preferences.get('marker_style') in MARKER_STYLES else 'LINE'
        self.marker_picker=None
        self.pitch_range=preferences.get('pitch_range') if type(preferences.get('pitch_range')) is int and preferences['pitch_range'] in (8,10) else 8
        self.track_action='QUEUE NEXT' if preferences.get('track_action')=='QUEUE NEXT' else 'LOAD NOW'
        self.repeat=preferences.get('repeat') if preferences.get('repeat') in REPEATS else 'OFF'
        self.order=preferences.get('order') if preferences.get('order') in ORDERS else 'FORWARD'
        seed=preferences.get('shuffle_seed')
        if type(seed) is int and 0<=seed<2**32:self.shuffle_seed=seed
        self.end_warning=preferences.get('end_warning',True) is True
        self.ask_load=preferences.get('ask_load',True) is not False
        self.invert_pan=preferences.get('invert_pan',False) is True
        self.beats=preferences.get('beats',True) is True;self.fader_mode='MIX'
        self.source_to_live=preferences.get('source_to_live',False) is True
        guard=preferences.get('live_guard',True);self.live_guard=guard if type(guard) is bool else True;self.audio.set(42,self.live_guard)
        self.visuals_linked=preferences.get('visuals_linked',False) is True
        for key in ('link_scope_layout','link_scope_gain','link_scope_window'):setattr(self,key,preferences.get(key,False) is True)
        modern=preferences.get('mix_schema')==1
        values=preferences.get('values',{})
        if isinstance(values,dict) and 'cut' in values and 'level' not in values:
            self.set('level',DEFAULTS['level'])
        for key,value in values.items() if isinstance(values,dict) else ():
            if not modern and (key in ('monitor','mix') or (key=='cut' and preferences.get('fader_mode')=='CUT')):continue
            if key in DEFAULTS and type(value) in (float,int) and math.isfinite(value):self.set(key,value)
        # Fold the retired second playback gain into its visible owner once.
        self.set('level',self.values['level']*self.values['cut'])
        self.set('cut',1.)
        last=preferences.get('performance_view',self.view)
        self.performance_view=0
        self.focus='pitch'
        from last_setting import validate
        self.last_setting=validate(preferences.get('last_setting'))
    def change_view(self,index=None):
        self.detents.clear()
        if self.browser:self.browser.clear_pressed()
        self.cancel_manual_source()
        self.settings_help_interaction()
        self.load_question=None;self.vinyl_copy_review=None
        self.marker_picker=None
        self.help=False
        if any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,0)
        if any(c[0]=='nudge' for c in self.contacts.values()):self.audio.set(28,0);self.audio.set(29,0)
        if any(c[0]=='rim' for c in self.contacts.values()):self.audio.set(30,0)
        self.contacts={k:('blocked',) for k in self.contacts};self.grip=None
        previous=self.view
        if previous==3 and index!=3 and self.browser:self.browser.leave()
        self.view=index if index in (2,3) else 0
        if self.view==2 and previous!=3:self.settings_level="CATEGORIES"
        if self.view in (0,1):
            self.performance_view=self.view
            if self.focus=='mass' or self.focus in LIGHT_RANGES:self.focus='pitch'
        self.action('geometry')
    def cancel_record_contacts(self):
        if any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,0)
        if any(c[0]=='nudge' for c in self.contacts.values()):self.audio.set(28,0);self.audio.set(29,0)
        if any(c[0]=='rim' for c in self.contacts.values()):self.audio.set(30,0)
        self.contacts={k:('blocked',) for k in self.contacts};self.grip=None
    def open_browser(self):
        if not self.browser:return
        if self.view==3:self.change_view(self.browser_return);return
        self.browser_return=self.view;self.change_view(3);self.browser.set_selection(())
        for c in getattr(self,'theme_decks',(self,)):c.button_popup=None;c.encoder_popup=None
        self.browser.open()
    def cancel_browser_gestures(self):
        self.browser.clear_pressed();self.browser_op_press=None
        self.contacts={ident:('blocked',) for ident in self.contacts}
        self.pressed={key:None for key in self.pressed}
    def request_bookmark_delete(self,path):
        if path is None or path not in self.browser.bookmarks.snapshot()[1]:return
        self.cancel_browser_gestures()
        self.load_question=(path,);self.load_yes=False;self.question_kind='bookmark_delete'
    @staticmethod
    def browser_push_target(state):
        # Footer actions have no current row. The highlighted bookmark can
        # change even if focus is back on the same action at release.
        return (state['draft'],state['query'],state['favourites'],state['path'],state['action'],state['current'],state['bookmark'])
    def browser_activate(self,entry=None,*,shifted=False):
        favourites=self.browser.snapshot()['favourites']
        if favourites and shifted:
            entry=entry or self.browser.current()
            if entry:self.request_bookmark_delete(entry.path)
            return
        self.browser.activate(entry)
        if favourites:self.cancel_browser_gestures()
    def browser_action(self,name,*,append=None):
        modified=self.shift if append is None else append
        state=self.browser.snapshot()
        if state['draft'] is not None:
            self.browser.key(name)
            if self.browser.snapshot()['draft'] is None:self.cancel_browser_gestures()
            return
        if name=='CANCEL SEARCH':
            if state['query'] and state['loading']:
                self.cancel_browser_gestures()
                self.browser.action('PARENT')
            return
        if name=='SEARCH':
            self.cancel_browser_gestures()
            self.browser.edit_search()
            return
        if state['query'] and name=='BOOKMARK':return
        if state['favourites'] and name in ('PARENT','SELECT ALL','CLEAR SELECTION','LOAD','CLOSE','BACK'):return
        if name=='DELETE BOOKMARK':
            if state['favourites']:self.request_bookmark_delete(state['bookmark'])
        elif name=='OPEN':
            if state['favourites'] and state['bookmark'] is not None:self.browser_activate(next((e for e in state['entries'] if e.path==state['bookmark']),None))
        elif name in ('FILES','BOOKMARKS','BOOKMARK'):
            state=self.browser.snapshot()
            if name=='BOOKMARK' and state['favourites']:return
            self.cancel_browser_gestures()
            if name=='BOOKMARK':
                if modified:self.request_bookmark_delete(state['path'])
                elif self.browser.bookmark():self.preferences_dirty=True
            elif name=='FILES':
                if state['favourites'] or state['query']:self.browser.open()
            elif modified and state['favourites']:
                self.request_bookmark_delete(state['bookmark'])
            elif not state['favourites']:self.browser.show_favourites()
        elif name in ('CLOSE','BACK'):self.browser.set_selection(());self.change_view(self.browser_return)
        elif name in ('CLEAR SELECTION','CLEAR PLAYLIST','CLEAR'):
            self.browser.set_selection(())
        elif name=='LOAD':
            append=modified
            selected=self.browser.snapshot()['selected']
            if not selected:self.notice='CHOOSE AT LEAST ONE AUDIO FILE';return
            if self.ask_load:
                self.browser.clear_pressed()
                self.load_question=tuple(selected);self.load_yes=True;self.question_kind='append' if append else 'load'
                self.contacts={ident:('blocked',) for ident in self.contacts};self.grip=None
                self.pressed={key:None for key in self.pressed}
            else:self.load_files(tuple(selected),append=append)
        else:self.browser.action(name)
    def load_files(self,paths,*,append=False):
        self.load_question=None;self.load_paths=paths;self.load_append=bool(append)
        try:self.action('file_load')
        finally:self.load_paths=None;self.load_append=False
        self.change_view(self.performance_view)
    def answer_load(self,yes):
        paths=self.load_question;kind=self.question_kind
        if kind=='vinyl_copy' and yes and self.action('vinyl_copy_apply') is False:return
        self.load_question=None;self.question_kind='load';self.vinyl_copy_review=None
        self.contacts={ident:('blocked',) for ident in self.contacts};self.grip=None
        self.pressed={key:None for key in self.pressed}
        if yes and paths is not None:
            if kind=='bookmark_delete':
                if paths and self.browser.bookmarks.remove(paths[0]):self.preferences_dirty=True
                self.browser.snapshot()
            elif kind=='reset':self.action('reset_all')
            elif kind!='vinyl_copy':self.load_files(paths,append=kind=='append')
    def load_question_touch(self,phase,ident,x,y):
        if phase=='down':
            for choice,rect in zip((True,False),LOAD_CONFIRM_BUTTONS):
                if inside(rect,x,y):
                    self.load_yes=choice;self.contacts[ident]=('load_confirm',choice,rect);return
            self.contacts[ident]=('blocked',)
        elif phase in ('up','cancel'):
            contact=self.contacts.pop(ident,None)
            if phase=='up' and contact and contact[0]=='load_confirm' and inside(contact[2],x,y):self.answer_load(contact[1])
    def browser_touch(self,phase,ident,x,y):
        if phase=='down':
            state=self.browser.snapshot()
            for i,rect in enumerate(FILE_ROWS if state['draft'] is None else ()):
                index=state['offset']+i
                if inside(rect,x,y) and index<len(state['entries']):
                    self.contacts[ident]=('file_row',state['entries'][index],rect,y,False,self.shift);self.browser.press(ident,state['entries'][index].path);return
            for a,b,w,h,name in state['actions']:
                if inside((a,b,w,h),x,y):self.contacts[ident]=('file_action',name,(a,b,w,h),self.shift,(state['favourites'],state['path'],state['bookmark'] if state['favourites'] else None));self.browser.press(ident,name);return
        elif phase=='move':
            old=self.contacts.get(ident)
            if old and old[0]=='file_action':
                self.browser.press(ident,old[1] if inside(old[2],x,y) else None)
            if old and old[0]=='file_row':
                dragging=old[4] or abs(y-old[3])>12
                self.browser.press(ident,old[1].path if not dragging and inside(old[2],x,y) else None)
                if dragging:
                    step=FILE_ROWS[1][1]-FILE_ROWS[0][1]
                    rows=round((old[3]-y)/step)
                    if rows:self.browser.move(rows)
                    self.contacts[ident]=(*old[:3],old[3]-rows*step,True,old[5])
        elif phase in ('up','cancel'):
            self.browser.press(ident)
            old=self.contacts.pop(ident,None)
            if phase=='up' and old and old[0] in ('file_row','file_action') and inside(old[2],x,y):
                if old[0]=='file_row' and not old[4]:
                    # Another finger or the encoder can scroll under a tap.
                    state=self.browser.snapshot()
                    index=state['offset']+FILE_ROWS.index(old[2])
                    if index<len(state['entries']) and state['entries'][index]==old[1]:
                        self.browser_activate(old[1],shifted=old[5])
                elif old[0]=='file_action':
                    state=self.browser.snapshot()
                    if state['draft'] is not None:
                        if not any(key==old[1] and (x0,y0,w,h)==old[2] for x0,y0,w,h,key in state['actions']):return
                    elif old[1] in ('FILES','BOOKMARKS','BOOKMARK','SEARCH','DELETE BOOKMARK','OPEN'):
                        if old[4]!=(state['favourites'],state['path'],state['bookmark'] if state['favourites'] else None):return
                    self.browser_action(old[1],append=old[3])
    def toggle_settings(self):
        for controller in getattr(self,'theme_decks',(self,)):controller.button_popup=None
        self.change_view(self.performance_view if self.view==2 else 2)
    @staticmethod
    def reproject_record_contact(contact,geometry,view):
        motion=contact[1]
        motion.angle,radius,_,limit=geometry.contact(contact[2],contact[3],view)
        motion.touch_radius=radius/limit*geometry.radius
    def reanchor_camera_contacts(self):
        active=False
        for contact in self.contacts.values():
            if contact[0]=='disk':
                self.reproject_record_contact(contact,self.geometry,self.view);active=True
        if active:self.reanchor_grip();self.audio.set(22,1)
    def reset_camera(self):
        self.detents.clear()
        if self.combined_camera_active:
            self.combined_zoom=None;self.combined_pan_x=self.combined_pan_y=0.;self.action('geometry');return
        setattr(self.geometry,'overview_zoom' if self.camera_view==0 else 'zoom',min(1.,self.geometry.overview_fit) if self.camera_view==0 else 1.)
        self.geometry.pan_x=self.geometry.pan_y=0.
        self.reanchor_camera_contacts();self.action('geometry')
    def geometry_change(self,key,value,*,encoder=False):
        if not encoder:
            if key in ('zoom','overview_zoom','pan_x','pan_y'):self.detents.clear(self.encoder_target('zoom' if key=='overview_zoom' else key))
            else:self.detents.clear()
        if self.combined_camera_active and key in ('zoom','overview_zoom','pan_x','pan_y'):
            setattr(self,'combined_'+('zoom' if key=='overview_zoom' else key),value);self.action('geometry');return
        if key in ('zoom','overview_zoom','pan_x','pan_y','focus','orientation'):
            setattr(self.geometry,key,value)
            if key in ('focus','orientation'):self.geometry.zoom=1.;self.geometry.overview_zoom=min(1.,self.geometry.overview_fit);self.geometry.pan_x=self.geometry.pan_y=0.
            self.reanchor_camera_contacts();self.action('geometry');return
        if any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,0)
        if any(c[0]=='nudge' for c in self.contacts.values()):self.audio.set(28,0);self.audio.set(29,0)
        if any(c[0]=='rim' for c in self.contacts.values()):self.audio.set(30,0)
        self.contacts={k:('blocked',) for k in self.contacts};self.grip=None
        setattr(self.geometry,key,value);self.geometry.__post_init__()
        if key=='size':
            self.geometry.zoom=1.;self.geometry.overview_zoom=min(1.,self.geometry.overview_fit);self.geometry.pan_x=self.geometry.pan_y=0.
            self.apply_record_model();self.focus='size'
        self.action('geometry')
    def apply_record_model(self):
        self.values['mass']=.14*(self.geometry.radius/150.8)**2
        self.audio.set(18,self.geometry.radius/1000);self.audio.set(16,self.values['mass']);self.audio.set(17,self.values['slip'])
    def close_calibration(self):
        self.calibrating=False;self.focus='pitch'
        if self.view==2:
            self.settings_level='ITEMS';self.focus=settings_keys(self)[self.settings_index]
        self.acceleration.history.clear();self.action('geometry')
    def parameter_range(self,key):
        from camera_settings import camera_field
        field=camera_field(key)
        if field in ('zoom','pan_x','pan_y'):return RANGES[field]
        return (-self.pitch_range/100,self.pitch_range/100) if key=='pitch' else RANGES[key]
    def set_pitch_range(self,value):
        self.detents.clear()
        limit=10 if value==10 else 8
        pitch=self.values['pitch']*limit/self.pitch_range
        self.pitch_range=limit;self.acceleration.history.clear()
        if pitch!=self.values['pitch']:self.set('pitch',pitch)
        self.focus='pitch_range'
        self.action('geometry')
    def remember_setting(self,key):
        from last_setting import remember
        remember(self,key)
    def encoder_target(self,key):
        return (id(self),key,'TWO DECKS' if self.combined_camera_active else 'SINGLE') if key in ('zoom','pan_x','pan_y') else (id(self),key)
    def encoder_value(self,name,key,current,delta,travel,timestamp,logarithmic=False):
        return self.detents.adjust(self.encoder_target(key),name,current,delta,travel,
                                   DETENT_ANCHORS.get(key,()),timestamp,self.parameter_range(key),logarithmic)
    def set(self,key,value,fader=False,*,encoder=False):
        if not encoder:self.detents.clear(self.encoder_target(key))
        if not fader:self.remember_setting(key)
        if key.startswith('camera_') and key!='camera_family':
            from camera_settings import change
            change(self,key,value,encoder=encoder);self.focus=key;return
        if key in LIGHT_RANGES:
            if self.view!=2 or self.lights is None or not self.lights.change(key,value):
                self.notice='BRIGHTNESS NOT AVAILABLE';return
            self.values[key]=self.lights.values[key];self.focus=key;self.settings_level='EDIT';self.action('geometry');return
        if self.view==2 and not fader:self.settings_level="EDIT"
        if key=='rpm':value=45 if value>40 else 100/3
        else:
            lo,hi=self.parameter_range(key);value=max(lo,min(hi,float(value)))
        if key in ('width_mm','height_mm','zoom','pan_x','pan_y'):
            self.geometry_change('overview_zoom' if key=='zoom' and self.camera_view==0 else key,value,encoder=encoder);self.focus=key;return
        if key=='warning_lead':value=round(value*2)/2
        if key=='record_lines':value=int(round(value))
        self.values[key]=value
        if key in KEYS:self.audio.set(KEYS[key],value)
        if not (fader and self.view==2):self.focus=key
        if key=='mix' and not fader:self.pickup=True;self.applied=None
        self.action('geometry')
    def settings_category(self,page,level="ITEMS"):
        self.settings_help_interaction()
        self.marker_picker=None
        self.settings_level=level;self.settings_index=0
        if page in GLOBAL_PAGES:self.settings_global_page=page
        else:self.settings_deck_page=page
        self.settings_page=page
        keys=settings_keys(self)
        if not keys:self.settings_level='CATEGORIES'
        self.focus=keys[0] if keys else 'about'
        self.acceleration=Acceleration()
        self.contacts={key:('blocked',) for key in self.contacts};self.grip=None
        self.action('geometry')
    def set_theme(self,theme):
        for c in getattr(self,'theme_decks',(self,)):
            c.theme=theme;c.preferences_dirty=True
    @property
    def label(self):return label_key(self.theme,getattr(self,'deck_index',0))
    @property
    def vinyl_color(self):return 'BLACK' if self.black_vinyl else vinyl_color(self.theme,getattr(self,'deck_index',0))
    def settings_parent(self):
        if self.settings_page not in SETTINGS_PARENTS:return
        from geometry import SETTINGS_SUBPAGES
        key=next(key for key,page in SETTINGS_SUBPAGES.items() if page==self.settings_page)
        self.settings_category(settings_parent(self.settings_page))
        self.focus=key;self.settings_index=settings_keys(self).index(self.focus)
    def settings_push(self,parent=False):
        if self.marker_picker is not None:
            self.close_marker_picker(not parent);return
        if parent:
            if self.settings_page in SETTINGS_PARENTS and self.settings_level!='EDIT':
                self.settings_parent();return
            if self.settings_level=='EDIT':self.settings_level='ITEMS'
            elif self.settings_level=='ITEMS':self.settings_level='CATEGORIES'
            else:self.change_view(self.performance_view)
        elif self.settings_level=='CATEGORIES':
            if not settings_keys(self):return
            self.settings_level='ITEMS';self.settings_index=0;self.focus=settings_keys(self)[0]
        elif self.settings_level=='ITEMS':
            self.focus=settings_keys(self)[self.settings_index]
            from geometry import SETTINGS_SUBPAGES
            if self.focus in SETTINGS_SUBPAGES:self.setting(self.focus);return
            if self.focus=='calibration':self.calibrating=True;self.focus='width_mm'
            elif self.focus=='marker_style':self.open_marker_picker()
            elif self.focus in ('reset_all','copy_vinyl') or self.focus.endswith(('_reset','_actual')):
                self.setting(self.focus)
                self.settings_level='ITEMS'
            else:self.settings_level='EDIT'
            self.remember_setting(self.focus)
        else:self.settings_level='ITEMS'
        if self.settings_level=='ITEMS' and not self.calibrating:self.focus=settings_keys(self)[self.settings_index]
        self.acceleration.history.clear()
    def set_monitor_layout(self,layout):
        if any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,0)
        if any(c[0]=='nudge' for c in self.contacts.values()):self.audio.set(28,0);self.audio.set(29,0)
        if any(c[0]=='rim' for c in self.contacts.values()):self.audio.set(30,0)
        self.monitor_layout=layout
        self.contacts={key:('blocked',) for key in self.contacts};self.grip=None
        self.action('geometry')
    def set_status_bar(self,key,visible):
        if any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,0)
        if any(c[0]=='nudge' for c in self.contacts.values()):self.audio.set(28,0);self.audio.set(29,0)
        if any(c[0]=='rim' for c in self.contacts.values()):self.audio.set(30,0)
        setattr(self,key,visible)
        self.contacts={key:('blocked',) for key in self.contacts};self.grip=None
        self.action('geometry')
    def setting(self,key):
        if key in ('cue_device','cue_source','cue_profile'):
            from usb_cue import change
            self.remember_setting(key);change(self,key,1);return
        self.remember_setting(key)
        from geometry import SETTINGS_SUBPAGES
        if key in SETTINGS_SUBPAGES:self.settings_category(SETTINGS_SUBPAGES[key]);return
        if key in ('cut','repeat','order','travel'):return
        if key=='scratch_prediction':
            self.scratch_prediction=not self.scratch_prediction;self.audio.set(40,self.scratch_prediction);self.focus=key;self.action('geometry');return
        if key=='hf_limiter':
            self.hf_limiter=not self.hf_limiter;self.audio.set(39,self.hf_limiter);self.focus=key;self.action('geometry');return
        if key=='track_action':
            self.track_action='QUEUE NEXT' if self.track_action=='LOAD NOW' else 'LOAD NOW';self.focus=key;self.action('geometry');return
        if key=='camera_family':
            self.camera_family='TWO DECKS' if self.camera_family=='SINGLE' else 'SINGLE';self.settings_help_interaction();self.action('geometry');return
        if key.startswith('camera_'):
            from camera_settings import change
            change(self,key,None);self.focus=key;return
        if key=='copy_vinyl':
            self.settings_help_interaction();self.action('vinyl_copy_review');return
        if key=='eq_type':
            self.eq_type='ISOLATOR' if self.eq_type=='CLASSIC' else 'CLASSIC';self.audio.set(36,self.eq_type=='ISOLATOR');self.action('geometry');return
        if self.view==2:self.settings_level="EDIT"
        if key in ('link_scope_gain','link_scope_window'):
            setattr(self,key,not getattr(self,key));self.focus=key;self.action('geometry');return
        if key=='marker_style':self.open_marker_picker();return
        if key=='pitch_range':self.set_pitch_range(10 if self.pitch_range==8 else 8);return
        if key=='playback_policy':
            self.playlist_choice(1);return
        if key=='reset_all':
            self.load_question=();self.load_yes=False;self.question_kind='reset'
            self.contacts={ident:('blocked',) for ident in self.contacts};self.grip=None;self.pressed={key:None for key in self.pressed}
            return
        if key in ('transport_bar','fader_bar'):self.set_status_bar(key,not getattr(self,key))
        elif key=='marker_position':self.marker_position=MARKER_POSITIONS[(MARKER_POSITIONS.index(self.marker_position)+1)%3]
        elif key=='screen_saver_leds':self.screen_saver_leds=DIM_LEDS[(DIM_LEDS.index(self.screen_saver_leds)+1)%len(DIM_LEDS)]
        elif key=='screen_saver_type':self.screen_saver_type=TYPES[(TYPES.index(self.screen_saver_type)+1)%len(TYPES)]
        elif key=='screen_saver':self.screen_saver=TIMEOUTS[(TIMEOUTS.index(self.screen_saver)+1)%len(TIMEOUTS)]
        elif key=='popup_time':
            from popup_time import CHOICES
            self.popup_time=CHOICES[(CHOICES.index(self.popup_time)+1)%3]
        elif key=='visual_quality':self.visual_quality='FULL' if self.visual_quality=='PERFORMANCE' else 'PERFORMANCE'
        elif key in ('encoder_overlay','button_popups','scratch_guide','fader_cut_cue','radius_lock'):
            setattr(self,key,not getattr(self,key))
            if key=='button_popups':self.button_popup=None
        elif key in ('size','focus','orientation'):
            choices=(7,10,12) if key=='size' else tuple(FOCUS_FRACTIONS) if key=='focus' else ORIENTATIONS
            self.geometry_change(key,choices[(choices.index(getattr(self.geometry,key))+1)%len(choices)]);self.focus=key;return
        elif key=='monitors':
            self.set_monitor_layout(MONITOR_LAYOUTS[(MONITOR_LAYOUTS.index(self.monitor_layout)+1)%len(MONITOR_LAYOUTS)])
        elif key=='fader_curve':
            self.fader_curve=FADER_CURVES[(curve_code(self.fader_curve)+1)%len(FADER_CURVES)];self.audio.set(23,curve_code(self.fader_curve))
        elif key=='hand_follow':
            self.hand_follow='OBSERVER' if self.hand_follow=='CURRENT' else 'CURRENT';self.audio.set(41,self.hand_follow=='OBSERVER')
        elif key=='tracking':
            if any(c[0]=='disk' for c in self.contacts.values()):
                self.audio.set(10,0);self.contacts={k:('blocked',) for k in self.contacts};self.grip=None
            self.tracking=not self.tracking;self.audio.set(21,self.tracking)
        elif key=='cartridge':
            self.cartridge=PICKUPS[(PICKUPS.index(self.cartridge)+1)%len(PICKUPS)];self.audio.set(20,PICKUPS.index(self.cartridge))
        elif key=='latency':self.output_latency_us=next((x for x in (6000,12000,20000) if x>self.output_latency_us),6000)
        elif key=='scratch_response':
            modes=SCRATCH_RESPONSES;self.geometry_change('scratch_response',modes[(modes.index(self.geometry.scratch_response)+1)%len(modes)])
        elif key=='zoom_compensation':
            self.request_zoom_compensation(not self.requested_zoom_compensation)
        elif key=='black_vinyl':self.black_vinyl=not self.black_vinyl
        elif key=='theme':self.set_theme(THEMES[(THEMES.index(self.theme)+1)%len(THEMES)])
        elif key=='live_guard':
            self.live_guard=not self.live_guard;self.audio.set(42,self.live_guard)
        elif key=='source_to_live':
            self.source_to_live=not self.source_to_live
            if not self.source_to_live:self.audio.set(26,0)
        elif key=='visuals_linked':
            from camera_settings import link
            link(self,not self.visuals_linked)
            self.settings_index=0;self.focus='visuals_linked';return
        elif key=='end_warning':self.end_warning=not self.end_warning
        elif key=='ask_load':self.ask_load=not self.ask_load
        elif key=='invert_pan':self.invert_pan=not self.invert_pan;self.acceleration.history.clear()
        elif key=='beats':self.beats=not self.beats
        elif key=='source':self.activate('INPUT');return
        elif key=='scope_time':
            choices=(128,512,2048,8192,32768,65536);current=self.values[key]
            self.set(key,next((x for x in choices if x>current),choices[0]));return
        self.focus=key;self.action('geometry')
    def playlist_choice(self,delta):
        mode=TRACK_MODES[(TRACK_MODES.index(track_mode(self.repeat,self.order))+int(delta))%len(TRACK_MODES)]
        previous=self.order;self.repeat,self.order=track_policy(mode)
        if previous!='RANDOM' and self.order=='RANDOM':self.shuffle_seed=secrets.randbits(32)
        self.focus='playback_policy';self.action('playlist_policy');self.preferences_dirty=True
    def cycle_track_mode(self):
        focus=self.focus;self.playlist_choice(1);self.focus=focus
        if self.view!=3:self.encoder_popup=('SHIFT+MAC','playback_policy',time.monotonic()+popup_duration(self))
    def activate(self,name):
        if name=='BANK':
            self.encoder_bank='UTILITY' if self.encoder_bank=='DJ EQ' else 'DJ EQ';self.acceleration.history.clear();self.encoder_popup=None;self.action('geometry');return
        s=self.audio.status()
        if name=='VIEW':
            if self.view!=0:self.change_view(0)
            self.reset_camera()
        elif name=='START':self.audio.set(0,not s.playing)
        elif name=='CUE':
            self.flush_grip()
            self.audio.set(1,1)
            from cue_marker import place
            placed=place(self)
            if not placed:self.cue_markers[int(bool(self.file_info['mode']))]=None
            self.notice='CUE SET AT FINGER' if placed else 'CUE SET / CAPTURE CONTINUES'
            self.cue_diagnostic('SET')
        elif name=='CLEAR CUE':
            self.audio.set(37,1);self.cue_markers[int(bool(self.file_info['mode']))]=None;self.notice='CUE CLEARED / PLAYBACK UNCHANGED';self.cue_diagnostic('CLEAR')
        elif name=='RPM TOGGLE':self.set('rpm',100/3 if self.values['rpm']>40 else 45)
        elif name=='QUARTZ':self.set('pitch',0)
        elif name=='INPUT':self.action('input')
        elif name=='CAMERA LINK':self.setting('visuals_linked')
        elif name=='LIVE':
            self.cancel_record_contacts()
            if self.action('live') is False:return
            self.audio.set(14,1);self.notice='RETURNED TO LIVE INPUT'
        elif name=='RECALL':
            if s.cue_valid:self.cancel_record_contacts()
            self.audio.set(15,1);self.notice='CUE RECALLED' if s.cue_valid else 'CUE EXPIRED OR NOT SET';self.cue_diagnostic('RECALL')
        elif name=='HELP':
            self.help=not self.help;self.guide_shift=False;self.set_guide_live(False)
        elif name=='SAVE':self.action('save')
    def cue_diagnostic(self,action):
        if not self.diagnostics_enabled:return
        from cue_marker import snapshot
        wave=snapshot(self.audio)
        self.last_cue_action=dict(action=action,timestamp=time.monotonic(),position=wave.vinyl_head,cue=wave.cue_position,valid=bool(wave.cue_valid),file=bool(wave.file_mode))
    def expire_track_preview(self,now=None):
        if self.track_preview_deadline is not None and (time.monotonic() if now is None else now)>=self.track_preview_deadline:self.cancel_track_preview()
    def cancel_track_preview(self):
        self.track_preview_deadline=None
        if (self.op_track_pending is not None or self.op_track_press is not None) and 'OP_PUSH' in self.pressed:self.pressed['OP_PUSH']=None
        self.op_track_pending=self.op_track_press=None
        if self.encoder_popup and self.encoder_popup[1]=='track':self.encoder_popup=None
    def cancel_manual_source(self):
        self.cancel_track_preview()
        if self.source_manual:
            self.source_pending=self.source_cursor=None;self.source_manual=False
            self.source_preview_error=''
            if self.encoder_popup and self.encoder_popup[1]=='source':self.encoder_popup=None
        self.op_source_press=None
    def pitch_bend(self,delta,timestamp):
        gain=self.acceleration.gain('TOP2',delta,self.shift,timestamp)
        limit=.04 if self.shift else .08
        self.bend=max(-limit,min(limit,delta*gain*(.01 if self.shift else .02)))
        self.bend_until=time.monotonic()+.160
        self.audio.set(43,self.bend)
    @property
    def bend_text(self):
        return f'{self.bend*100:+.1f}%' if time.monotonic()<self.bend_until else '0%'
    def reset_input(self):
        self.bend_until=0.
        self.audio.set(43,0)
        self.detents.clear()
        self.tempo_popup=False;self.tap_tempo.restart()
        if self.browser:self.browser.clear_pressed()
        self.cancel_manual_source()
        self.settings_help_interaction()
        self.source_pending=self.source_cursor=None
        self.load_question=None;self.vinyl_copy_review=None
        self.marker_picker=None
        self.guide_shift=False;self.guide_live=False;self.button_popup=None
        self.contacts.clear();self.grip=None;self.pressed.clear();self.browser_op_press=None;self.settings_hold_used=False;self.settings_hold_target=None;self.quick_setting_popup=None;self.settings_popup_after=0;self.shift=False;self.audio.set(29,0);self.audio.set(30,0);self.audio.set(28,0);self.audio.set(10,0)
        self.acceleration.history.clear();self.pickup=True;self.previous=self.applied=None
    def button(self,name,down):
        browser_state=None
        if self.view==3 and self.browser:
            target=None
            if down and name in ('OP_PUSH','PRESET','REC'):
                browser_state=self.browser.snapshot()
                if browser_state['draft'] is not None and name in ('PRESET','REC'):return
                action=browser_state['action']
                current=browser_state['current']
                if browser_state['draft'] is not None:target='CANCEL' if self.shift else 'SEARCH'
                elif name=='PRESET':
                    if not browser_state['favourites']:target='LOAD'
                elif name=='OP_PUSH' and self.shift and not browser_state['favourites'] and action not in ('LOAD','FILES','BOOKMARKS','SEARCH','CANCEL SEARCH','BOOKMARK'):
                    target='PARENT'
                elif name=='OP_PUSH' and action:target=action
                elif current:target=current.path
            self.browser.press(('panel',name),target)
        self.expire_track_preview()
        if down and name not in ('SHIFT','OP_PUSH','PRESET'):self.cancel_track_preview()
        if self.guide_preview(('button',name,down)):return
        if self.help and self.view==0 and down and name not in ('MAC','SHIFT'):self.guide_selected='OP' if name=='OP_PUSH' else name
        self.settings_help_interaction()
        if name=='SHIFT':self.shift=bool(down);self.acceleration.history.clear();return
        if self.load_question is not None and name not in ('OP_PUSH','PRESET','SETTINGS'):return
        if down:
            if name=='MIX' and self.shift:
                if name not in self.pressed:
                    self.pressed[name]=None
                    if self.view!=0:self.change_view(0)
                    self.activate('HELP')
                return
            if name=='REC' and self.load_question is None:
                if self.shift:self.activate('CLEAR CUE')
                elif self.view==3 and self.browser:
                    entry=browser_state['current']
                    if entry and not entry.directory:self.browser.toggle(entry.path)
                else:self.activate('CUE')
                return
            if name in ('WIN','MAC'):
                if name not in self.pressed:
                    self.pressed[name]=self.shift
                    if self.calibrating:self.close_calibration()
                    if name=='WIN':self.activate('VIEW')
                    elif self.shift:self.cycle_track_mode()
                    else:self.open_browser()
                return
            if name in self.pressed and self.pressed[name] is None:
                self.pressed={key:value for key,value in self.pressed.items() if value is not None}
            elif name in self.pressed:return
            self.pressed[name]=self.shift
            if name=='SETTINGS':
                from last_setting import validate,begin
                self.settings_hold_used=False;self.settings_hold_target=validate(self.last_setting)
                if not self.shift and self.load_question is None and not self.calibrating:begin(self,self.settings_hold_target)
            if name=='OP_PUSH' and self.pressed.get('SETTINGS') is False:
                self.pressed[name]=None;self.settings_hold_used=True;return
            if name=='PRESET':self.track_cancel_button=self.view in (0,1) and self.op_track_pending is not None
            if name=='OP_PUSH':
                self.browser_op_press=None
                if self.view==3 and self.browser:
                    self.browser_op_press=self.browser_push_target(browser_state)
                self.op_source_press=None
                if self.shift and self.view in (0,1) and not self.operator_input_popup:
                    self.source_steps=0;self.action('input_manual')
                    # Opening owns the whole push; release must not apply it.
                    self.op_source_press=(None,)
                elif self.operator_input_popup and self.view in (0,1):
                    owned=self.action('input_hold')
                    # Standalone controllers have no timed route owner. An
                    # expired chooser still consumes this press safely.
                    self.op_source_press=owned if isinstance(owned,tuple) else (self.source_pending if self.source_manual else None,)
                self.op_track_press=self.op_track_pending if self.view in (0,1) and self.file_info['mode'] else None
            if name in ('PLAY','PRESET') and all(k in self.pressed for k in ('PLAY','PRESET')):
                self.pressed['PLAY']=self.pressed['PRESET']=None
            return
        fine=self.pressed.pop(name,None)
        if name=='SETTINGS':
            # A displayed hold hint owns this gesture even without an edit.
            # Retain press-time Shift semantics for the separate export action.
            held_hint=fine is False and self.settings_popup_after>0 and time.monotonic()>=self.settings_popup_after
            if self.settings_hold_used or held_hint:
                self.settings_hold_used=False;self.settings_hold_target=None;return
        if fine is None:return
        if self.load_question is not None:
            if name in ('OP_PUSH','PRESET'):self.answer_load(False if fine else self.load_yes)
            elif name=='SETTINGS':self.answer_load(False)
            return
        if self.calibrating and name in ('PRESET','SETTINGS','OP_PUSH'):
            self.close_calibration();return
        if name=='PRESET' and self.track_cancel_button:
            self.track_cancel_button=False;self.cancel_track_preview();return
        if name=='OP_PUSH' and self.view==2:self.settings_push(fine);return
        if name=='OP_PUSH' and self.view==3 and self.browser:
            state=self.browser.snapshot();action=state['action']
            expected=self.browser_op_press;self.browser_op_press=None
            if expected!=self.browser_push_target(state):return
            if state['draft'] is not None:self.browser_action('CANCEL' if fine else 'SEARCH')
            elif state['favourites'] and not action:self.browser_activate(state['current'],shifted=fine)
            elif fine and action not in ('LOAD','FILES','BOOKMARKS','SEARCH','CANCEL SEARCH','BOOKMARK','DELETE BOOKMARK','OPEN'):self.browser.action('PARENT')
            elif action:self.browser_action(action,append=fine)
            elif state['current']:self.browser_activate(state['current'])
            return
        if name=='PLAY' and fine:
            if self.file_info['mode'] and self.file_deck:self.cancel_record_contacts();self.action('file_start')
            else:self.activate('LIVE')
            return
        if name=='OP_PUSH' and self.view in (0,1) and self.op_track_pending is not None:
            expected=self.op_track_press;self.op_track_press=None
            if expected==self.op_track_pending and self.file_info['mode'] and self.file_deck and self.file_deck.confirm_selected(self.track_action,expected=expected):
                if self.track_action!='QUEUE NEXT':self.cancel_record_contacts()
                self.op_track_pending=None;self.track_preview_deadline=None
                if self.track_action=='QUEUE NEXT':self.encoder_popup=('OP','queued_track',time.monotonic()+popup_duration(self,'detail'))
                elif self.encoder_popup and self.encoder_popup[1]=='track':self.encoder_popup=None
            return
        if name=='PRESET' and fine and self.view!=3:self.open_browser();return
        if self.view==3:
            if name=='OP_PUSH':self.browser_activate();return
            if name=='PRESET':
                if not self.browser.snapshot()['favourites']:self.browser_action('LOAD',append=fine)
                return
        if name=='OP_PUSH' and self.view in (0,1):
            if self.op_source_press is not None:
                candidate=self.op_source_press[0]
                if self.operator_input_popup and candidate==self.source_pending:
                    if candidate is not None:self.action('input_confirm')
                    else:self.encoder_popup=None
            elif not fine and not self.operator_input_popup and not (self.source_manual and self.source_pending is not None):
                self.cancel_record_contacts();self.action('file_mode')
            self.op_source_press=None
            return
        if name in ('WIN','MAC'):return
        if name=='SETTINGS':
            from last_setting import clear
            clear(self);self.settings_hold_target=None
            if fine:self.activate('SAVE')
            else:self.toggle_settings()
            return
        if name=='MOD':self.request_zoom_compensation(not self.requested_zoom_compensation);return
        if name=='ENV' and fine:self.activate('RPM TOGGLE');return
        if name in BUTTON_ACTIONS:self.activate(BUTTON_ACTIONS[name])
        else:
            action=dict(PLAY='START',PRESET='RECALL').get(name)
            if action:self.activate(action)
    def turn(self,name,delta,timestamp,*,key_override=None):
        quick_fine=name=='OP' and self.shift and self.view==2 and self.settings_level=='ITEMS' and self.focus in RANGES
        try:return self._turn(name,delta,timestamp,key_override=key_override)
        finally:
            if quick_fine and self.view==2 and self.load_question is None:self.settings_level='ITEMS'
    def _turn(self,name,delta,timestamp,*,key_override=None):
        self.expire_track_preview()
        if type(delta) not in (int,float) or not math.isfinite(delta) or not delta:return
        if self.diagnostics_enabled and name=='OP':self.operator_events+=1;self.operator_steps-=delta;self.operator_travel+=abs(delta)
        if name!='OP':self.cancel_track_preview()
        if self.guide_preview(('turn',name,delta)):return
        self.settings_help_interaction()
        if name=='OP' and self.pressed.get('SETTINGS') is False and self.load_question is None and not self.calibrating:
            from last_setting import adjust
            self.settings_hold_used=True;adjust(self,-delta,timestamp);return
        if self.help and self.view==0:self.guide_selected=name
        if self.marker_picker is not None:
            if name=='OP':self.marker_picker=(self.marker_picker-int(delta))%len(MARKER_STYLES)
            return
        if self.load_question is not None:
            if name=='OP':self.load_yes=max(0,min(1,(0 if self.load_yes else 1)-int(delta)))==0
            return
        if name=='OP':
            delta=-delta
            if self.view==2 and not self.calibrating and self.settings_level!='EDIT' and not (self.shift and self.settings_level=='ITEMS' and self.focus in RANGES):
                self.detents.bind(name,(id(self),'navigation'))
                if self.settings_level=='CATEGORIES':
                    pages=settings_pages(self.settings_page)
                    self.settings_category(pages[(pages.index(settings_parent(self.settings_page))+int(delta))%len(pages)],level='CATEGORIES')
                else:
                    keys=settings_keys(self)
                    self.settings_index=(self.settings_index+int(delta))%len(keys);self.focus=keys[self.settings_index]
                return
            if self.view==3 and self.browser:self.browser.navigate(int(delta));return
            if self.view in (0,1) and not self.calibrating:
                if 'OP_PUSH' in self.pressed:self.pressed['OP_PUSH']=None
                if self.shift or self.operator_input_popup:
                    if self.op_track_pending is not None:self.cancel_manual_source()
                    self.op_source_press=None;self.source_steps=int(delta);self.action('input_manual');return
                if self.file_info['mode'] and self.file_deck:
                    self.cancel_manual_source();self.source_pending=self.source_cursor=None;self.source_preview_error=''
                    self.op_track_pending=self.file_deck.select(delta)
                    self.track_preview_deadline=time.monotonic()+popup_duration(self,'track')
                    self.encoder_popup=('OP','track',self.track_preview_deadline)
                return
        top=TOP;right=RIGHT
        if self.calibrating and name.startswith('TOP'):
            keys=('width_mm','height_mm',None,None,None);key=keys[int(name[3:])-1]
            if key is None:return
        else:key=top[int(name[3:])-1] if name.startswith('TOP') else right[int(name[5:])-1] if name.startswith('RIGHT') else self.focus
        if key_override is not None:key=key_override
        elif name=='RIGHT1' and self.shift:return
        elif name=='RIGHT3' and self.shift:key='pan_y'
        if key is None:return
        if key=='bend':return self.pitch_bend(delta,timestamp)
        self.remember_setting(key)
        return self.edit_setting(name,key,delta,timestamp)
    def edit_setting(self,name,key,delta,timestamp):
        if not key.startswith('camera_') or key=='camera_family':self.detents.bind(name,self.encoder_target(key))
        if key in ('cue_device','cue_source','cue_profile'):
            from usb_cue import change
            change(self,key,int(delta))
            if self.view!=2:self.encoder_popup=(name,key,time.monotonic()+popup_duration(self))
            return
        from geometry import SETTINGS_SUBPAGES
        if key in SETTINGS_SUBPAGES or key in ('cut','repeat','order','travel'):return
        if key=='track_action':
            desired='QUEUE NEXT' if delta>0 else 'LOAD NOW'
            if self.track_action!=desired:self.setting(key)
            return
        if key=='camera_family':
            desired='TWO DECKS' if delta>0 else 'SINGLE'
            if self.camera_family!=desired:self.setting(key)
            return
        if key.startswith('camera_'):
            from camera_settings import turn
            turn(self,key,name,delta,timestamp);return
        if key in LIGHT_RANGES and (self.view!=2 or self.lights is None):return
        if key=='playback_policy':
            if self.view==2:self.playlist_choice(int(delta))
            return
        if key=='record_lines':
            self.set(key,self.values[key]+int(delta));return
        if key=='marker_position':
            self.marker_position=MARKER_POSITIONS[max(0,min(2,MARKER_POSITIONS.index(self.marker_position)+int(delta)))];self.action('geometry');return
        if key=='marker_style':
            self.marker_style=MARKER_STYLES[(MARKER_STYLES.index(self.marker_style)+int(delta))%len(MARKER_STYLES)];self.action('geometry');return
        if key=='pitch_range':
            self.set_pitch_range((8,10)[((0 if self.pitch_range==8 else 1)+int(delta))%2]);return
        if key=='warning_lead':
            self.set(key,self.encoder_value(name,key,self.values[key],delta,.5 if self.shift else 1,timestamp),encoder=True);return
        if key in ('reset_all','copy_vinyl'):return
        if key in ('mass','input_gain') and self.view!=2:return
        self.focus=key
        if name.startswith('RIGHT'):self.encoder_popup=(name,key,time.monotonic()+popup_duration(self))
        if key=='screen_saver_leds':
            self.screen_saver_leds=DIM_LEDS[(DIM_LEDS.index(self.screen_saver_leds)+int(delta))%len(DIM_LEDS)];self.action('geometry');return
        if key=='screen_saver_type':
            self.screen_saver_type=TYPES[(TYPES.index(self.screen_saver_type)+int(delta))%len(TYPES)];self.action('geometry');return
        if key=='screen_saver':
            self.screen_saver=TIMEOUTS[max(0,min(len(TIMEOUTS)-1,TIMEOUTS.index(self.screen_saver)+int(delta)))];self.action('geometry');return
        if key=='popup_time':
            from popup_time import CHOICES
            self.popup_time=CHOICES[(CHOICES.index(self.popup_time)+int(delta))%3];self.action('geometry');return
        if key=='visual_quality':
            self.visual_quality='FULL' if delta>0 else 'PERFORMANCE';self.action('geometry');return
        if key in ('encoder_overlay','button_popups','scratch_guide','fader_cut_cue','radius_lock'):
            setattr(self,key,delta>0)
            if key=='button_popups':self.button_popup=None
            self.action('geometry');return
        if key in ('transport_bar','fader_bar'):
            self.set_status_bar(key,delta>0);return
        if key=='monitors':
            self.set_monitor_layout(MONITOR_LAYOUTS[(MONITOR_LAYOUTS.index(self.monitor_layout)+(1 if delta>0 else -1))%len(MONITOR_LAYOUTS)]);return
        if key=='scratch_prediction':
            if self.scratch_prediction!=(delta>0):self.setting(key)
            return
        if key=='hf_limiter':
            if self.hf_limiter!=(delta>0):self.setting(key)
            return
        if key=='eq_type':
            desired='ISOLATOR' if delta>0 else 'CLASSIC'
            if self.eq_type!=desired:self.setting(key)
            return
        if key=='fader_curve':
            self.fader_curve=FADER_CURVES[(curve_code(self.fader_curve)+int(delta))%len(FADER_CURVES)]
            self.audio.set(23,curve_code(self.fader_curve));self.action('geometry');return
        if key=='hand_follow':
            wanted='OBSERVER' if delta>0 else 'CURRENT'
            if self.hand_follow!=wanted:self.setting(key)
            return
        if key=='tracking':
            if self.tracking!=(delta>0):self.setting(key)
            return
        if key=='cartridge':
            index=PICKUPS.index(self.cartridge)+int(delta)
            index=index%len(PICKUPS) if self.quick_setting_edit else max(0,min(len(PICKUPS)-1,index))
            self.cartridge=PICKUPS[index];self.audio.set(20,index);self.action('geometry')
            return
        if key=='latency':
            choices=(6000,12000,20000);current=self.output_latency_us
            self.output_latency_us=next((x for x in choices if x>current),current) if delta>0 else next((x for x in reversed(choices) if x<current),current)
            self.action('geometry');return
        if key=='scratch_response':
            modes=SCRATCH_RESPONSES;self.geometry_change('scratch_response',modes[(modes.index(self.geometry.scratch_response)+int(delta))%len(modes)])
            return
        if key=='zoom_compensation':
            self.request_zoom_compensation(delta>0);return
        if key=='black_vinyl':
            if self.black_vinyl!=(delta>0):self.setting(key)
            return
        if key=='theme':
            self.set_theme(THEMES[(THEMES.index(self.theme)+(1 if delta>0 else -1))%len(THEMES)]);self.action('geometry');return
        if key=='source':
            self.source_steps=int(delta);self.action('input_step');return
        if key in ('beats','live_guard','source_to_live','end_warning','ask_load','invert_pan','visuals_linked','link_scope_layout','link_scope_gain','link_scope_window'):
            if getattr(self,key)!=(delta>0):self.setting(key)
            return
        if key in ('size','focus','orientation'):
            choices=(7,10,12) if key=='size' else tuple(FOCUS_FRACTIONS) if key=='focus' else ORIENTATIONS
            index=(choices.index(getattr(self.geometry,key))+int(delta))%len(choices)
            self.geometry_change(key,choices[index]);self.focus=key;return
        if key=='rpm':self.set('rpm',45 if delta>0 else 100/3);return
        lo,hi=self.parameter_range(key)
        if key in ('scope_gain','scope_time','zoom'):
            gain=self.acceleration.gain(name,delta,self.shift,timestamp)
            travel=(.035*(1+(gain-1)/3) if key=='zoom' else .02*math.log(hi/lo)*gain)*(.5 if self.shift else 1)
            current=self.zoom_value if key=='zoom' else self.values[key]
            value=self.encoder_value(name,key,current,delta,travel,timestamp,True)
            self.set(key,value,encoder=True);return
        if key in ('pan_x','pan_y'):
            if self.invert_pan:delta=-delta
            fine=self.shift and not (name=='RIGHT3' and key=='pan_y')
            gain=1+(self.acceleration.gain(name,delta,fine,timestamp)-1)/3
            width,height=1024,600
            if self.combined_camera_active:
                from deck_scene import combined_slot
                _,_,width,height=combined_slot(self,0)
            extent=(width/self.geometry.px if key=='pan_x' else height/self.geometry.py)/self.zoom_value
            travel=.0125*extent*gain*(.5 if fine else 1);current=self.camera_pan(key)
            self.set(key,self.encoder_value(name,key,current,delta,travel,timestamp),encoder=True);return
        step=.1/(hi-lo) if key in ('width_mm','height_mm') else .005 if key=='pitch' else .02
        gain=self.acceleration.gain(name,delta,self.shift,timestamp)
        current=getattr(self.geometry,key) if key in ('width_mm','height_mm','zoom','pan_x','pan_y') else self.values[key]
        travel=step*(hi-lo)*gain*(.5 if self.shift else 1)
        self.set(key,self.encoder_value(name,key,current,delta,travel,timestamp),encoder=True)
    def drag(self,motion,delta,noise):
        frames=delta/math.tau*48000*1.8
        stamp=motion.samples[-1][0]
        if noise[0]>0:self.audio.drag(frames,motion.interval,motion.path_velocity,noise[0],noise[1],source_time=stamp)
        else:self.audio.drag(frames,motion.interval,motion.path_velocity,source_time=stamp)
    def record_members(self):return [c for c in self.contacts.values() if c[0]=='disk']
    def reanchor_grip(self,geometry=None):
        if self.grip is None:return
        if geometry is not None:
            for c in self.record_members():
                c[1].grip_radius=self.contact_weight_radius(geometry,*c[2:4])
        self.flush_grip();self.grip.reanchor()
    def flush_grip(self,*,force=True):
        grip=self.grip
        if grip is None or grip.pending is None or (not force and time.monotonic()<grip.due):return
        delta,noise=grip.flush()
        self.drag(grip.motion,delta,noise)
        if grip.check_hold:
            grip.check_hold=False
            self.check_grip_hold(self.record_members(),grip.flushed_stamp)
    def check_grip_hold(self,remaining,now):
        if remaining and not any(self.grip.weight(c[1])>0 and abs(c[1].last_step)>1e-10 and
                                 0<=now-c[1].last_motion<2*c[1].cadence for c in remaining):
            self.grip.reanchor(keep_report=True);self.audio.set(22,1)
    def grip_wait(self):
        return max(0,self.grip.due-time.monotonic()) if self.grip is not None and self.grip.pending is not None else .02
    def grip_drag(self,contact,delta,stamp,members=None):
        result=self.grip.move(contact,members if members is not None else self.record_members(),delta,stamp)
        if result is None:
            if not self.grip.motion.suspended:self.grip.pending=None;self.grip.suspend(stamp);self.audio.set(22,1)
        else:
            self.grip.queue(*result)
            if self.grip.complete:self.flush_grip()
    def release_grip(self,old,phase,sx,sy,angle,radius,deadzone,limit,geometry,view,timestamp,half_width,quantum,noise):
        self.grip.check_hold=False
        remaining=self.record_members()
        members=remaining+[old]
        motion=old[1]
        safe=not motion.suspended
        delta=None
        if phase=='up' and safe:
            if geometry.record_angle:
                safe=not hold_contact(geometry,old,sx,sy,angle,radius,deadzone,view,timestamp,half_width,quantum)
            elif radius<=deadzone:
                motion.suspend(angle,timestamp,half_width);safe=False
            if safe:
                change=math.atan2(math.sin(angle-motion.angle),math.cos(angle-motion.angle))
                if abs(change)<=1e-8:delta=0
                else:
                    turn=self.contact_delta(old,geometry,angle,radius,limit,view)
                    if geometry.compensates_zoom or motion.accepts_lift(turn,timestamp):
                        delta=motion.move(angle,timestamp,turn,half_width)
                if delta is not None:
                    motion.grip_radius=self._locked_radius_mm if self._locked_radius_mm is not None else radius/limit*geometry.radius
                    motion.grip_noise=noise
        # A radial lift or spindle crossing can change a partner's pending
        # rotation. A lift alone must not publish a stationary drag.
        if delta or self.grip.pending is not None:
            self.grip_drag(old,delta or 0,timestamp,members)
        else:
            self.grip.frame(members,timestamp)
            self.grip.observe(motion)
        if remaining:
            # Give a partner starting a stroke in this report the same
            # coalescing window as a partner already in motion.
            if self.grip.pending is not None:self.grip.check_hold=True
            else:self.check_grip_hold(remaining,Motion.stamp(timestamp))
            return
        self.flush_grip();motion=self.grip.motion
        if phase=='up':
            released=Motion.stamp(timestamp);speed=motion.release(released,guard_lift=not geometry.compensates_zoom) if radius>deadzone and safe else 0
            if self.diagnostics_enabled:self.last_release=dict(speed=speed,timestamp=released,motion_age=released-motion.last_motion,cadence=motion.cadence)
            self.audio.set(13,speed)
        else:self.audio.set(10,0)
        self.grip=None
    def hold_record(self,ident,x,y,angle,radius,deadzone,half_width,timestamp,*,geometry=None,quantum=None,view=0,noise=(0,0)):
        first=not self.record_members()
        if first:self.hand_follow_active=self.hand_follow;self.scratch_prediction_active=self.scratch_prediction;self.grip=None;self.audio.set(10,1)
        motion=Motion(angle,timestamp,half_width)
        if geometry is not None and geometry.record_angle:
            hold_contact(geometry,('disk',motion,x,y),x,y,angle,radius,deadzone,view,timestamp,half_width,quantum)
        elif radius<=deadzone:motion.suspend(angle,timestamp,half_width)
        actual=radius/(geometry.contact(x,y,view)[3])*geometry.radius if geometry is not None else radius
        motion.touch_radius=actual
        if first:self._locked_radius_mm=max(actual,getattr(motion,'guard_radius_mm',4)) if self.radius_lock else None
        motion.grip_radius=self._locked_radius_mm if self._locked_radius_mm is not None else actual
        motion.grip_noise=noise;motion.grip_id=ident;motion.grip_joined_stamp=Motion.stamp(timestamp)
        self.contacts[ident]=('disk',motion,x,y)
        members=self.record_members()
        if len(members)>1 and self.grip is None:
            seed=next((c[1] for c in members if not c[1].suspended),members[0][1])
            self.grip=MultiGrip(seed,members,timestamp)
        elif self.grip is not None:self.grip.frame(members,timestamp)
        if self.grip is not None:
            for contact in members:contact[1].fit_path=False
    def open_marker_picker(self):
        self.marker_picker=MARKER_STYLES.index(self.marker_style)
        self.encoder_popup=None;self.acceleration.history.clear()
        if 'marker_style' in settings_keys(self):self.settings_index=settings_keys(self).index('marker_style')
        self.focus='marker_style';self.settings_level='EDIT'
        self.contacts={key:('blocked',) for key in self.contacts};self.grip=None
        self.action('geometry')
    def close_marker_picker(self,apply=False):
        if apply and self.marker_picker is not None:
            self.marker_style=MARKER_STYLES[self.marker_picker];self.remember_setting('marker_style')
        self.marker_picker=None;self.settings_level='ITEMS';self.focus='marker_style'
        self.contacts={key:('blocked',) for key in self.contacts};self.grip=None
        self.action('geometry')
    def marker_picker_touch(self,phase,ident,x,y):
        if phase=='down':
            for i,rect in enumerate((*MARKER_CARDS,MARKER_BACK)):
                if inside(rect,x,y):self.contacts[ident]=('marker_choice',i,rect);return
        elif phase in ('up','cancel'):
            old=self.contacts.pop(ident,None)
            if phase=='up' and old and old[0]=='marker_choice' and inside(old[2],x,y):
                if old[1]<len(MARKER_STYLES):self.marker_picker=old[1];self.close_marker_picker(True)
                else:self.close_marker_picker()
    def touch(self,event,timestamp=None,precise=None,quantum=None,*,geometry=None,record_only=False):
        self.apply_pending_compensation()
        try:return self._touch(event,timestamp,precise,quantum,geometry=geometry,record_only=record_only)
        finally:self.apply_pending_compensation()
    def _touch(self,event,timestamp=None,precise=None,quantum=None,*,geometry=None,record_only=False):
        phase,ident,x,y=event
        timestamp=Motion.stamp(timestamp)
        if self.help and self.view==0 and not self.guide_live and self.contacts.get(ident,('',))[0]=='disk':
            if phase=='move':return
            if phase=='up':phase='cancel'
        if not record_only and ((self.help and self.view==0 and phase=='down') or self.contacts.get(ident,('',))[0]=='control_guide'):
            from control_guide import touch as guide_touch
            guide_touch(self,event);return
        if not record_only and self.view==2:
            showing=self.settings_help
            self.settings_help_interaction()
            if phase=='down' and showing and inside(settings_help_rect(self.settings_page,showing,self.marker_picker is not None,self),x,y):
                self.contacts[ident]=('blocked',);return
            if phase=='down' and not self.calibrating and self.marker_picker is None and self.load_question is None and not self.help:
                for key,(rx,ry,rw,rh) in settings_rows(self.settings_page,self):
                    if inside((rx+rw-40,ry+max(0,rh-32),32,28),x,y):
                        editing=self.focus==key and self.settings_level=='EDIT'
                        self.focus=key;self.settings_index=settings_keys(self).index(key);self.settings_level='EDIT' if editing else 'ITEMS'
                        self.settings_help=None if showing==key else key;self.contacts[ident]=('settings_help',self.settings_help);return
            if phase=='down' and self.marker_picker is not None and not self.help and inside((948,18,48,36),x,y):
                self.settings_help=None if showing=='marker_style' else 'marker_style';self.contacts[ident]=('settings_help',self.settings_help);return
            if self.contacts.get(ident,('',))[0]=='settings_help':
                old_help=self.contacts[ident]
                # The help button's own release must not dismiss its popup.
                if phase in ('up','cancel'):
                    self.contacts.pop(ident,None)
                    if phase=='up':self.settings_help=old_help[1]
                return
        view=0 if geometry is not None else self.view
        geometry=geometry or self.geometry
        if not record_only and self.load_question is not None:self.load_question_touch(phase,ident,x,y);return
        if not record_only and self.marker_picker is not None and self.help and phase=='down':self.help=False;return
        if not record_only and self.marker_picker is not None:self.marker_picker_touch(phase,ident,x,y);return
        if not record_only and self.view==3 and self.browser:self.browser_touch(phase,ident,x,y);return
        valid=numeric_pair(precise) and 0<=precise[0]<=1023 and 0<=precise[1]<=599
        sx,sy=precise if valid else (x,y)
        if valid:self.precise_touch=True
        if valid and valid_quantum(quantum):
            contact,noise=geometry.quantized_sample(sx,sy,view,quantum)
        else:
            quantum=None
            contact,noise=geometry.contact(sx,sy,view),(0,0)
        half_width=noise[1]*math.tau/(48000*1.8)
        if noise[0]>0:self.touch_quantum=tuple(quantum)
        angle,radius,deadzone,limit=contact
        # A captured record move already establishes an active member.
        # New touches still need to distinguish a stale lock after release.
        moving=self.contacts.get(ident) if phase=='move' else None
        # Resolve the prior report while its stationary partners are still
        # present and before this report changes their movement history.
        if self.grip is not None and self.grip.pending is not None and self.grip.pending[2]!=timestamp:
            if phase!='down' and self.contacts.get(ident,('',))[0]=='disk':self.flush_grip()
        touch_radius=radius/limit*geometry.radius
        if self._locked_radius_mm is not None and ((moving and moving[0]=='disk') or self.record_members()):
            scale=touch_radius/self._locked_radius_mm
            noise=(noise[0]*scale,noise[1]*scale);half_width*=scale
        if phase in ('up','cancel'):
            owner=next((k for k,v in self.contacts.items() if v[0]=='disk'),None)
            old=self.contacts.pop(ident,None)
            if old and old[0]=='setting_param' and phase=='up':self.remember_setting(old[1])
            if old and old[0]=='disk' and self.grip is not None:
                self.release_grip(old,phase,sx,sy,angle,radius,deadzone,limit,geometry,view,timestamp,half_width,quantum,noise);return
            if old and old[0]=='disk':
                safe=True
                if geometry.record_angle:
                    safe=not hold_contact(geometry,old,sx,sy,angle,radius,deadzone,view,timestamp,half_width,quantum) and not old[1].suspended
                if phase=='up' and safe and owner==ident and radius>deadzone:
                    change=math.atan2(math.sin(angle-old[1].angle),math.cos(angle-old[1].angle))
                    if abs(change)>1e-8:
                        delta=self.contact_delta(old,geometry,angle,radius,limit,view)
                        if geometry.compensates_zoom or old[1].accepts_lift(delta,timestamp):
                            delta=old[1].move(angle,timestamp,delta,half_width)
                            self.drag(old[1],delta,noise)
                if not any(c[0]=='disk' for c in self.contacts.values()):
                    if phase=='up':
                        released=Motion.stamp(timestamp);speed=old[1].release(released,guard_lift=not geometry.compensates_zoom) if radius>deadzone and safe else 0
                        if self.diagnostics_enabled:self.last_release=dict(speed=speed,timestamp=released,motion_age=released-old[1].last_motion,cadence=old[1].cadence)
                        self.audio.set(13,speed)
                    else:self.audio.set(10,0)
                elif owner==ident:
                    successor=next(k for k,v in self.contacts.items() if v[0]=='disk')
                    self.contacts[successor]=('disk',Motion(self.contacts[successor][1].angle,timestamp,self.contacts[successor][1].halves[-1]),*self.contacts[successor][2:]);self.audio.set(22,1)
                    if geometry.record_angle:
                        following=self.contacts[successor];a,r,d,_=geometry.contact(following[2],following[3],view)
                        if r<=d:following[1].suspend(a,timestamp,following[1].halves[-1])
            elif old and old[0]=='button' and phase=='up':
                if 746<=x<1010 and int((y-SIDE_TOP)//SIDE_STEP)==old[2] and (y-SIDE_TOP)%SIDE_STEP<SIDE_HEIGHT:self.activate(old[1])
            elif old and old[0]=='ui' and phase=='up' and inside(old[2],x,y):
                kind,value=old[1]
                if kind=='view':self.change_view(value)
                elif kind=='settings_category':self.settings_category(value)
                elif kind in ('size','focus','orientation'):self.geometry_change(kind,value)
                elif kind=='calibrate':self.calibrating=True;self.focus='width_mm'
                elif kind=='done':self.close_calibration()
                elif kind in ('width_mm','height_mm'):self.set(kind,getattr(self.geometry,kind)+value)
                elif kind=='target':self.focus=value
                elif kind=='setting':self.setting(value)
                elif kind=='settings_parent':self.settings_parent()
                elif kind=='settings_back':self.toggle_settings()
            elif old and old[0]=='setting_param' and old[1]=='record_lines' and phase=='up':
                if not old[6] and inside(old[5],x,y):self.set('record_lines',(self.values['record_lines']+1)%9)
            return
        if phase=='down':
            if record_only:
                if OVERVIEW_TOP<=y<600 and 0<=x<1024 and radius<limit:self.hold_record(ident,sx,sy,angle,radius,deadzone,half_width,timestamp,geometry=geometry,quantum=quantum,view=view,noise=noise)
                return
            if self.help:self.help=False;return
            if self.view!=2 and 0<=y<TOP_HEIGHT and 0<=x<1024:
                key=TOP[min(4,int(x//(1024/5)))];self.contacts[ident]=('param',key,y,self.values.get(key,0));self.focus=key;return
            regions=[]
            if self.calibrating:
                regions=[((96,210,210,48),('target','width_mm')),((96,280,210,48),('target','height_mm')),
                         ((326,210,80,48),('width_mm',-.1)),((420,210,80,48),('width_mm',.1)),
                         ((326,280,80,48),('height_mm',-.1)),((420,280,80,48),('height_mm',.1)),
                         ((548,280,140,48),('done',None))]
            elif self.view==2:
                rows=settings_rows(self.settings_page,self)
                for key,rect in rows:
                    if inside(rect,x,y):
                        self.focus=key;self.settings_index=settings_keys(self).index(key);self.settings_level='EDIT';break
                if self.settings_page in SETTINGS_PARENTS:regions.append((SETTINGS_SUBPAGE_BAR,('settings_parent',None)))
                regions += [(rect,('settings_category',i)) for i,rect in settings_tabs(self.settings_page)]
                regions += [(rect,('calibrate',None)) for key,rect in rows if key=='calibration']
                regions += [(rect,('setting',key)) for key,rect in rows if key in ('cue_device','cue_source','cue_profile','camera_family','track_action','visual_quality','marker_position','popup_time','screen_saver','screen_saver_type','screen_saver_leds','screen_saver_settings','vinyl_advanced','audio_advanced') or key.endswith(('_reset','_actual')) or key in ('pitch_range','marker_style','track','size','focus','orientation','transport_bar','fader_bar','encoder_overlay','button_popups','scratch_guide','fader_cut_cue','monitors','link_scope_layout','link_scope_gain','link_scope_window','beats','playback_policy','live_guard','source_to_live','end_warning','ask_load','invert_pan','visuals_linked','source','theme','black_vinyl','scratch_response','zoom_compensation','radius_lock','travel','latency','cartridge','tracking','hand_follow','eq_type','scratch_prediction','hf_limiter','fader_curve','reset_all','copy_vinyl')]
                for key,rect in rows:
                    if key not in ('cue_device','cue_source','cue_profile','camera_family','track_action','visual_quality','marker_position','popup_time','screen_saver','screen_saver_type','screen_saver_leds','screen_saver_settings','vinyl_advanced','audio_advanced') and not key.endswith(('_reset','_actual')) and key not in ('pitch_range','marker_style','track','size','focus','orientation','calibration','transport_bar','fader_bar','encoder_overlay','button_popups','scratch_guide','fader_cut_cue','monitors','link_scope_layout','link_scope_gain','link_scope_window','beats','playback_policy','live_guard','source_to_live','end_warning','ask_load','invert_pan','visuals_linked','source','theme','black_vinyl','scratch_response','zoom_compensation','radius_lock','travel','latency','cartridge','tracking','hand_follow','eq_type','scratch_prediction','hf_limiter','fader_curve','reset_all','copy_vinyl') and inside(rect,x,y):
                        value=__import__('camera_settings').value(self,key) if key.startswith('camera_') else self.zoom_value if key=='zoom' else self.camera_pan(key) if key in ('pan_x','pan_y') else getattr(self.geometry,key) if key in ('width_mm','height_mm') else self.values[key]
                        contact=('setting_param',key,x,value)
                        if key=='record_lines':contact+=((x,y),rect,False)
                        self.contacts[ident]=contact;self.focus=key;return
            for rect,action in regions:
                if inside(rect,x,y):self.contacts[ident]=('ui',action,rect,True);return
            if self.calibrating or self.view==2:return
            if OVERVIEW_TOP<=y<600 and 0<=x<1024 and radius<limit:
                self.hold_record(ident,sx,sy,angle,radius,deadzone,half_width,timestamp,geometry=geometry,quantum=quantum,view=view,noise=noise);return
            return
        if moving is not None:
            c=moving
            if c[0]=='ui':self.contacts[ident]=(*c[:3],inside(c[2],x,y))
            elif c[0]=='disk':
                # Cue placement follows the finger even when the lever arm
                # used for travel and multi-contact weighting stays locked.
                c[1].touch_radius=touch_radius
                c[1].grip_radius=self._locked_radius_mm if self._locked_radius_mm is not None else c[1].touch_radius
                c[1].grip_noise=noise
                # This finger's previous sample can serve both spindle
                # protection and radius lock until the camera changes.
                prior=None
                if geometry.record_angle or self._locked_radius_mm is not None:
                    key=(view,geometry.cache_key)
                    if c[1].projection_key==key:prior=c[1].projection
                    elif geometry.record_angle and self._locked_radius_mm is not None:
                        prior=geometry.contact(c[2],c[3],view)
                    c[1].projection_key=key
                    c[1].projection=contact
                else:c[1].projection_key=None
                if geometry.record_angle:
                    if hold_contact(geometry,c,sx,sy,angle,radius,deadzone,view,timestamp,half_width,quantum,prior):
                        self.contacts[ident]=('disk',c[1],sx,sy)
                        if self.grip is not None:self.grip_drag(c,0,timestamp)
                        return
                    if c[1].suspended and self.grip is None:self.audio.set(22,1)
                if radius<=deadzone:
                    c[1].suspend(angle,timestamp,half_width)
                    self.contacts[ident]=('disk',c[1],sx,sy)
                    if self.grip is not None:self.grip_drag(c,0,timestamp)
                    return
                # The first unambiguous point supplies an anchor only.
                # It must not dilute another finger in this same report.
                if self.grip is not None and c[1].suspended:c[1].grip_joined_stamp=timestamp
                delta=c[1].move(angle,timestamp,self.contact_delta(c,geometry,angle,radius,limit,view,prior),half_width)
                if self.grip is not None:self.grip_drag(c,delta,timestamp)
                elif radius>deadzone:self.drag(c[1],delta,noise)
                self.contacts[ident]=('disk',c[1],sx,sy)
            elif c[0]=='setting_param':
                key=c[1];lo,hi=self.parameter_range(key)
                if key=='record_lines' and math.hypot(x-c[4][0],y-c[4][1])>6:self.contacts[ident]=(*c[:6],True)
                if key in ('scope_gain','scope_time','zoom') or key.endswith('_zoom'):self.set(key,c[3]*math.exp((x-c[2])/420*math.log(hi/lo)))
                else:self.set(key,c[3]+(x-c[2])/420*(hi-lo))
            elif c[0]=='param':
                key=c[1]
                if key=='bend':
                    steps=math.trunc((c[2]-y)/8)
                    if steps:
                        self.pitch_bend(steps,timestamp)
                        self.contacts[ident]=('param',key,c[2]-steps*8,0)
                else:
                    lo,hi=self.parameter_range(key);self.set(key,c[3]+(c[2]-y)/300*(hi-lo))
    def message(self,msg,*,geometry=None,record_only=False):
        kind=msg.get('type')
        if kind=='panel':
            event=msg['event']
            if event[0]=='button':self.button(event[1],event[2])
            elif event[0]=='turn':self.turn(event[1],event[2],msg.get('timestamp'))
        elif kind=='touch_contact':
            if 'timestamp' not in msg:self.notice='TOUCH TIMING FALLBACK / UPDATE LAUNCHER'
            self.touch(msg['event'],msg.get('timestamp'),msg.get('precise'),msg.get('quantum'),geometry=geometry,record_only=record_only)
        elif kind=='analog':self.analog(msg.get('values',{}))

    def analog(self,values):
        # Return true only when the shared fader state needs mirroring.
        # Guide inspection owns its own pickup reset on both decks.
        if '2' not in values or self.guide_analog(values):return False
        v=self.fader_value(values['2'])
        target=self.values['mix']*65535
        if self.previous is not None:
            if abs(v-target)<768 or (self.previous-target)*(v-target)<=0:self.pickup=False
            if not self.pickup and (self.applied is None or abs(v-self.applied)>=96):
                self.settings_help_interaction();self.set('mix',v/65535,True);self.applied=v
        self.previous=v
        return True

def ready_reader(stream):
    """Keep the interpreter for one nonblocking local receive, never select."""
    import sys
    if sys.platform!='linux' or stream.family!=socket.AF_UNIX or stream.type!=socket.SOCK_STREAM:
        return None
    import ctypes as C
    import errno
    try:
        flags=socket.MSG_DONTWAIT
        recv=C.PyDLL(None,use_errno=True).recv
        recv.argtypes=[C.c_int,C.c_void_p,C.c_size_t,C.c_int]
        recv.restype=C.c_ssize_t
        buffer=C.create_string_buffer(65536)
    except (AttributeError,OSError,MemoryError):return None
    def read(sock):
        # The input thread owns the buffer. Copy only received bytes.
        n=recv(sock.fileno(),buffer,len(buffer),flags)
        if n>=0:return buffer[:n]
        code=C.get_errno()
        if code in (errno.EAGAIN,errno.EWOULDBLOCK):return None
        if code==errno.EINTR:return sock.recv(len(buffer))
        raise OSError(code,os.strerror(code))
    return read


class Feed:
    def __init__(self,controls):
        self.controls=controls;self.buffer=b'';self.leds=None;self.output=b''
        self.decode_object=json.JSONDecoder().raw_decode
        self.socket=socket.socket(fileno=int(os.environ['GR2_LAUNCHER_INPUT_FD']));self.socket.setblocking(False)
        self.read_ready=ready_reader(self.socket)
    def send_lights(self):
        try:
            count=self.socket.send(self.output);self.output=self.output[count:]
        except BlockingIOError:pass
    def update_leds(self):
        # Finish even a partially sent JSON line before sampling again.
        # Brightness edits coalesce in DeviceLights until the feed drains.
        if self.output:
            self.send_lights()
            if self.output:return
        lights=getattr(self.controls,'lights',None)
        if lights is not None:
            for message in lights.commands():self.output+=json.dumps(message).encode()+b'\n'
        lighting=getattr(self.controls,'saver_lighting',None)
        if lighting is not None:
            c=self.controls.current
            active=self.controls.saver.active and c.screen_saver_leds!='DISABLED'
            for message in lighting.commands(active,c.screen_saver_leds,self.controls.saver.last_activity,self.controls.lights.saver_supported):
                self.output+=json.dumps(message).encode()+b'\n'
            self.controls.lights.saver_error=lighting.error
        if not hasattr(self.controls,'led_state'):return
        state=self.controls.led_state()
        if state!=self.leds:
            self.output+=json.dumps(dict(type='leds',values=state)).encode()+b'\n';self.leds=state
        if self.output:self.send_lights()
    def poll(self,limit=None,*,event_lock=None,readable=True):
        # The input thread alone owns the stream. Never keep a frame waiting
        # on recv or JSON decoding. Dispatch each read before polling again.
        lock=event_lock if event_lock is not None else nullcontext()
        profile=getattr(self.controls,'input_trace',None) is not None
        self.lock_seconds=self.lights_seconds=0.
        if profile:
            self.read_seconds=self.decode_seconds=self.handler_seconds=0.
            self.message_count=0
        # The session releases its frame lock between bounded batches.
        # Drain buffered lines before reading again, even if the socket
        # is no longer readable. Preserve partial reports across batches.
        reads=0
        while True:
            if b'\n' in self.buffer:
                if profile:decode_start=time.perf_counter()
                lines=self.buffer.split(b'\n',-1 if limit is None else limit)
                self.buffer=lines.pop()
                for i,line in enumerate(lines):
                    try:
                        # The launcher emits one compact UTF-8 object per line.
                        # raw_decode stops at the first value. Reject extra
                        # input except the four whitespace characters JSON permits.
                        if line[:2]==b'{"':
                            text=line.decode('utf-8','surrogatepass')
                            msg,end=self.decode_object(text)
                            if end!=len(text) and text[end:].strip(' \t\r\n'):msg=None
                        else:msg=json.loads(line)
                        if isinstance(msg,dict):
                            kind=msg.get('type')
                            if kind=='analog' and not isinstance(msg.get('values',{}),dict):msg=None
                            elif kind=='touch_contact':
                                phase,_,x,y=msg['event']
                                if phase not in ('move','down','up','cancel') or not (math.isfinite(x) and math.isfinite(y)):msg=None
                        lines[i]=msg
                    except (ValueError,TypeError,KeyError,OverflowError,RecursionError):lines[i]=None
                if profile:
                    start=time.perf_counter()
                    self.decode_seconds+=start-decode_start
                    self.message_count+=len(lines)
                with lock:
                    if profile:
                        dispatch=time.perf_counter()
                        self.lock_seconds+=dispatch-start
                    for message in lines:
                        if not isinstance(message,dict):
                            self.controls.reset_input()
                            continue
                        try:self.controls.message(message)
                        except (ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError):self.controls.reset_input()
                    if profile:self.handler_seconds+=time.perf_counter()-dispatch
                if limit is not None:
                    limit-=len(lines)
                    if not limit and b'\n' in self.buffer:return True
                    if not limit:break
            if not readable or reads>=16:break
            if profile:read_start=time.perf_counter()
            try:
                if self.read_ready and type(self.socket) is socket.socket:
                    data=self.read_ready(self.socket)
                    if data is None:break
                else:data=self.socket.recv(65536)
            except BlockingIOError:break
            except OSError as error:
                with lock:self.controls.reset_input()
                raise RuntimeError('Launcher input disconnected') from error
            finally:
                # A nonblocking call can still wait to resume Python.
                if profile:self.read_seconds+=time.perf_counter()-read_start
            if not data or len(self.buffer)+len(data)>1048576:
                with lock:self.controls.reset_input()
                raise RuntimeError('Input feed overflow' if data else 'Launcher input disconnected')
            reads+=1;self.buffer+=data
        if profile:start=time.perf_counter()
        with lock:
            if profile:self.lock_seconds+=time.perf_counter()-start
            self.finish_poll()
    def finish_poll(self):
        flush=getattr(self.controls,'flush_grips',None)
        if flush is not None:flush()
        elif hasattr(self.controls,'flush_grip'):self.controls.flush_grip(force=False)
        # Finish due motion before sending the resulting lights once per drain.
        profile=getattr(self.controls,"input_trace",None) is not None
        if profile:started=time.perf_counter()
        self.update_leds()
        if profile:self.lights_seconds=time.perf_counter()-started
