# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Selected-deck event routing with contact and press-time deck ownership."""
from tap_tempo import source_key,speed
from tempo_ui import available as tempo_available,badge_rect as tempo_badge,hit as tempo_hit
from input_trace import InputTrace
from menu_transition import MenuMotion,panel
from popup_time import duration as popup_duration
import time
import math
from view_transition import ViewSlide
from motion import Motion
from device_lights import DeviceLights,LIGHT_RANGES
from screen_saver import ScreenSaver
from saver_lighting import SaverLighting
from deck_scene import geometries,record_hit,visible,badge_rect,ui_reserved,pad_rects,rim_hit,rim_polar,rim_half_width,pitch_rect,pitch_from_y
from geometry import numeric_pair,inside,SETTINGS_KEYS,settings_keys,GLOBAL_PAGES,SETTINGS_AREAS
from settings_scope import ATTRIBUTES,VALUES,LEGACY_ATTRIBUTES,GlobalSettings

class SessionControls:
    SHARED=tuple(ATTRIBUTES.values())
    SHARED_VALUES=('mix',*VALUES,*LIGHT_RANGES)
    CAMERA=('zoom','overview_zoom','pan_x','pan_y')
    def __init__(self,controllers,selected=0,scene_view=None,*,global_ready=True):
        if len(controllers)!=2 or selected not in (0,1):raise ValueError('Two deck controllers required')
        self.controllers=tuple(controllers);self.selected=selected
        self.global_ready=global_ready;self.migration=None;self.globals=GlobalSettings(controllers[selected]);self.settings_tabs={}
        self.saver=ScreenSaver();self.saver_lighting=SaverLighting()
        self.lights=DeviceLights()
        detents=self.controllers[0].detents
        for c in self.controllers:c.lights=self.lights;c.detents=detents
        for index,c in enumerate(self.controllers):
            c.global_scope=global_ready;c.deck_index=index;c.theme_decks=self.controllers;c.guide_navigate=self.guide_navigate;c.camera_refresh=self.refresh_scene_contacts
        self.contact_owners={};self.scene_contacts={};self.badge_contacts={};self.nudge_contacts={};self.rim_contacts={};self.button_owners={};self.recovery=set();self.win_down=False
        self.browser_close_pending=self.mac_unshifted=self.mix_unshifted=False
        # Retain one immutable history across both decks. Per-deck copies
        # would keep the mutable event and coordinate lists alive for GC.
        self.input_trace=InputTrace()
        self.scene_view=2 if scene_view==2 else selected;self.view_buttons=set();self.view_slide=None
        for c in self.controllers:c.view_slide=None
        self.pitch_contacts={}
        self.tempo_owner=None;self.tempo_contacts={};self.tempo_buttons={}
        self.menu_motion=MenuMotion(self.presentation_view,enabled=False)
        self.publish_view()
        self.sync_shared(selected)
    def publish_view(self):
        for c in self.controllers:c.scene_view=self.scene_view
    def cancel_view_slide(self):
        self.view_slide=None
        for c in self.controllers:c.view_slide=None
    def advance_view_slide(self,now):
        if self.view_slide is None:return
        if self.current.view!=0 or self.current.help or self.view_slide.advance(now):self.cancel_view_slide()
        self.refresh_scene_contacts()
    def choose_view(self,view,*,animate=False):
        self.close_tempo()
        if animate and view==self.scene_view and self.current.view==0 and not self.current.help:return
        before=geometries(self.controllers,self.selected) if animate and view!=self.scene_view and self.current.view==0 and not self.current.help else None
        self.cancel_view_slide()
        if view in (0,1):self.select(view)
        self.scene_view=view;self.publish_view()
        if self.current.view!=0:self.current.change_view(0)
        self.current.help=False;self.current.preferences_dirty=True
        if before is not None:
            self.view_slide=ViewSlide(before,time.monotonic())
            for c in self.controllers:c.view_slide=self.view_slide
        self.refresh_scene_contacts()
    def deck_chord(self,name):
        target=('WIN','FIL').index(name)
        c=self.current
        if c.load_question is not None or c.calibrating or c.marker_picker is not None:return False
        if c.view==0 and self.scene_view==2 and 'MIX' in self.view_buttons and self.mix_unshifted:
            self.select(target)
            self.button_feedback(name,self.selected,True)
            return True
        if not c.shift and 'SETTINGS' in self.button_owners:
            owner=self.controllers[self.button_owners['SETTINGS']]
            if owner.pressed.get('SETTINGS') is False:
                from last_setting import clear
                clear(owner)
                owner.settings_hold_used=True
                if c.view!=2:c.toggle_settings()
                if c.settings_page in GLOBAL_PAGES:self.settings_area(target)
                else:self.select_settings_deck(target)
                return True
        if c.view==3 and 'MAC' in self.button_owners and self.mac_unshifted:
            self.browser_close_pending=False
            self.select_browser_deck(target)
            return True
        return False
    def view_button(self,name,shifted=False):
        if name=='MIX' and shifted:
            if self.current.load_question is not None:return
            if self.current.view!=0:self.current.change_view(0)
            self.current.activate('HELP');self.refresh_scene_contacts();return
        if name in ('WIN','FIL') and shifted and self.current.view==3:self.select_browser_deck(('WIN','FIL').index(name))
        elif name in ('WIN','FIL') and shifted and self.current.view==2:self.select_settings_deck(('WIN','FIL').index(name))
        elif name in ('WIN','FIL') and shifted and self.scene_view==2:return False
        elif name in ('WIN','FIL') and shifted:
            target=('WIN','FIL').index(name)
            if self.scene_view!=target or self.selected!=target:self.choose_view(target,animate=True)
            self.current.reset_camera()
        else:self.choose_view(('WIN','FIL','MIX').index(name),animate=True)
    def guide_navigate(self,name,shifted=False):
        if name=='MAC':
            if shifted and not self.current.guide_live:return
            self.current.help=False
            if shifted:self.current.cycle_track_mode()
            else:self.current.open_browser()
        elif name=='SETTINGS':
            self.current.help=False;self.current.toggle_settings()
        elif name in ('WIN','FIL','MIX'):
            if name in ('WIN','FIL') and shifted and self.scene_view!=2 and not self.current.guide_live:return
            self.view_button(name,shifted)
        self.sync_shared(self.selected)
    def button_feedback(self,name,owner,shifted=False):
        from button_feedback import result
        if name=='MAC':
            for c in self.controllers:c.button_popup=None
            return
        if not self.current.button_popups:return
        feedback=result(self.controllers[owner],name,shifted,self.scene_view)
        if feedback is None:return
        title,label=feedback
        popup=(title,label,time.monotonic()+popup_duration(self.current))
        for controller in self.controllers:controller.button_popup=popup
    def select_settings_deck(self,index):
        if index==self.selected:return
        old=self.current;page=old.settings_page;level=old.settings_level;cursor=old.settings_index;focus=old.focus
        self.select(index)
        target=self.current
        target.change_view(2)
        target.calibrating=False;target.settings_category(page,level=level)
        target.settings_index=cursor
        if focus in settings_keys(target):target.focus=focus
        self.refresh_scene_contacts()
    def select_browser_deck(self,index):
        if index not in (0,1):raise ValueError('Invalid deck')
        if index==self.selected:return True
        old=self.current;target=self.controllers[index]
        if old.view!=3 or not old.browser or not target.browser:return False
        if not target.browser.copy_navigation_from(old.browser):return False
        old.browser.set_selection(())
        old.cancel_browser_gestures()
        # Browser confirms/loads must not become performance actions on release.
        for controller in (old,target):
            controller.browser_op_press=None
            for name in ('OP_PUSH','PRESET','SETTINGS'):
                if name in controller.pressed:controller.pressed[name]=None
        self.button_owners.pop('SETTINGS',None)
        old.change_view(old.browser_return)
        self.select(index)
        target.browser_return=target.view if target.view!=3 else target.browser_return
        target.change_view(3)
        for c in self.controllers:
            c.button_popup=c.encoder_popup=c.quick_setting_popup=None;c.settings_popup_after=0
            c.settings_hold_used=False;c.settings_hold_target=None
        self.sync_shared(self.selected)
        return True
    def toggle_browser_deck(self):return self.select_browser_deck(1-self.selected)
    @property
    def presentation_view(self):
        return panel(self.current)
    @property
    def current(self):return self.controllers[self.selected]
    @property
    def contacts(self):return {ident:contact for c in self.controllers for ident,contact in c.contacts.items()}
    def sync_shared(self,index):
        source=self.controllers[index];other=self.controllers[1-index]
        if self.global_ready:
            self.globals.capture(source);self.globals.apply(other)
        else:
            for name in LEGACY_ATTRIBUTES:setattr(other,name,getattr(source,name))
            for key in ('cut_lag','scope_opacity'):other.values[key]=source.values[key]
        if not source.button_popups:source.button_popup=other.button_popup=None
        for key in ('mix',*LIGHT_RANGES):other.values[key]=source.values[key]
        # The physical fader has one pickup state regardless of selected deck.
        for name in ('previous','applied','pickup'):setattr(other,name,getattr(source,name))
        self.sync_monitors(index)
        if source.visuals_linked and not (source.view==2 and source.settings_page==5):self.sync_camera(index)
        self.refresh_scene_contacts()
    def adopt_globals(self,settings):
        self.reset_input();self.globals.data=settings;self.global_ready=True
        for c in self.controllers:
            c.global_scope=True;self.globals.apply(c);c.preferences_dirty=True;c.settings_migration=None
        self.migration=None
        self.refresh_scene_contacts()
    def settings_area(self,index):
        c=self.current
        if index is None:
            c.settings_category(c.settings_global_page);return
        page=c.settings_deck_page if c.settings_page in GLOBAL_PAGES else c.settings_page
        self.select_settings_deck(index)
        self.current.settings_category(page)
    def sync_monitors(self,index):
        source=self.controllers[index];other=self.controllers[1-index]
        for flag,key in (('link_scope_gain','scope_gain'),('link_scope_window','scope_time')):
            if getattr(source,flag) and other.values[key]!=source.values[key]:
                other.values[key]=source.values[key];other.preferences_dirty=True
    def sync_camera(self,index):
        source=self.controllers[index];other=self.controllers[1-index]
        camera_changed=False
        combined=source.combined_camera_active
        source_camera,other_camera=(source,other) if combined else (source.geometry,other.geometry)
        keys=('combined_zoom','combined_pan_x','combined_pan_y') if combined else self.CAMERA
        for name in keys:
            value=getattr(source_camera,name)
            if getattr(other_camera,name)!=value:
                setattr(other_camera,name,value);camera_changed=True
        if camera_changed:other.reanchor_camera_contacts()
        if camera_changed:other.preferences_dirty=True
    def select(self,index,*,animate=False):
        if index not in (0,1):raise ValueError('Invalid deck')
        if index==self.selected:return
        self.close_tempo()
        old=self.current
        if animate and self.scene_view!=2 and old.view==0 and not old.help:
            self.view_slide=ViewSlide(geometries(self.controllers,self.selected),time.monotonic())
            for c in self.controllers:c.view_slide=self.view_slide
        elif self.scene_view!=2 or old.view!=0 or old.help:self.cancel_view_slide()
        old.cancel_manual_source()
        old.settings_help_interaction();self.controllers[index].settings_help_interaction()
        if old.load_question is not None or old.marker_picker is not None:
            old.load_question=None;old.vinyl_copy_review=None;old.marker_picker=None;old.pressed={key:None for key in old.pressed}
        # Keep held vinyl contacts owned by their original deck. An invisible
        # button/setting capture must not commit after changing decks.
        old.contacts={ident:contact if contact[0] in ('disk','nudge','rim','pitch_touch') else ('blocked',) for ident,contact in old.contacts.items()}
        self.selected=index
        if self.scene_view==2 and old.view==0:
            self.current.view=0;self.current.help=False
        if self.scene_view!=2:self.scene_view=index;self.publish_view()
        for controller in self.controllers:controller.acceleration.history.clear();controller.detents.clear()
        self.current.notice='DECK '+str(index+1);self.current.preferences_dirty=True
        self.refresh_scene_contacts()
    def update_nudge(self,owner):
        c=self.controllers[owner]
        pads=[contact[1] for contact in c.contacts.values() if contact[0]=='nudge']
        c.audio.set(29,max(-1,min(1,int(4 in pads)-int(5 in pads))))
        c.audio.set(28,int(any(pad<4 for pad in pads)))
    def release_nudge(self,ident):
        owner,_,_=self.nudge_contacts.pop(ident)
        self.controllers[owner].contacts.pop(ident,None);self.update_nudge(owner)
    def refresh_nudges(self,scene=None):
        if not self.nudge_contacts:return
        c=self.current
        if scene is None:scene=geometries(self.controllers,self.selected)
        changed=set()
        for ident,(owner,pad,point) in self.nudge_contacts.items():
            target=self.controllers[owner]
            if target.contacts.get(ident,('blocked',))[0]!='nudge':continue
            rect=dict(pad_rects(scene[owner],c)).get(pad)
            if c.view!=0 or c.help or c.calibrating or not rect or not inside(rect,*point):
                target.contacts[ident]=('blocked',);changed.add(owner)
        for owner in changed:self.update_nudge(owner)
    def refresh_rims(self,scene):
        if not self.rim_contacts:return
        c=self.current;reset=set()
        for ident,(owner,motion,point,prior) in tuple(self.rim_contacts.items()):
            target=self.controllers[owner]
            if target.contacts.get(ident,('blocked',))[0]!='rim':continue
            if c.view!=0 or c.help or c.calibrating:
                target.contacts[ident]=('blocked',);target.audio.set(30,0);continue
            geometry=scene[owner]
            if geometry.cache_key!=prior.cache_key:
                motion.suspend(rim_polar(geometry,*point)[0]);reset.add(owner)
            self.rim_contacts[ident]=(owner,motion,point,geometry)
        for owner in reset:self.controllers[owner].audio.set(30,1)
    def rim_touch(self,phase,ident,point,timestamp,quantum=None):
        owner,motion,prior,geometry=self.rim_contacts[ident];c=self.controllers[owner]
        active=c.contacts.get(ident,('blocked',))[0]=='rim'
        leader=next((key for key,contact in c.contacts.items() if contact[0]=='rim'),None)
        angle,radius=rim_polar(geometry,*point);half=rim_half_width(geometry,*point,quantum)
        if active and phase in ('move','up'):
            if radius<4:motion.suspend(angle,timestamp,half)
            elif leader==ident:
                change=math.atan2(math.sin(angle-motion.angle),math.cos(angle-motion.angle))
                if phase=='move' or abs(change)>1e-8:
                    delta=motion.move(angle,timestamp,half_width=half)
                    c.audio.platter_drag(delta,motion.interval,motion.path_velocity)
            else:motion.angle=angle
        self.rim_contacts[ident]=(owner,motion,point,geometry)
        if phase in ('up','cancel'):
            self.rim_contacts.pop(ident);c.contacts.pop(ident,None)
            others=[key for key,contact in c.contacts.items() if contact[0]=='rim']
            if active and not others:
                if phase=='up':c.audio.set(31,motion.release(timestamp) if radius>=4 else 0)
                else:c.audio.set(30,0)
            elif active and leader==ident:
                successor=others[0];o,m,p,g=self.rim_contacts[successor]
                self.rim_contacts[successor]=(o,Motion(m.angle,timestamp,m.halves[-1]),p,g);c.audio.set(30,1)
    def refresh_pitch_contacts(self,scene):
        if not self.pitch_contacts:return
        for ident,(owner,g,limit) in self.pitch_contacts.items():
            if self.current.view!=0 or self.current.help or self.current.calibrating or scene[owner].cache_key!=g.cache_key or self.controllers[owner].pitch_range!=limit:
                self.controllers[owner].contacts[ident]=('blocked',)
    def pitch_touch(self,phase,ident,x,y):
        owner,g,limit=self.pitch_contacts[ident];c=self.controllers[owner]
        active=c.contacts.get(ident,('blocked',))[0]=='pitch_touch'
        leader=next((key for key,(target,_,_) in self.pitch_contacts.items() if target==owner and c.contacts.get(key,('blocked',))[0]=='pitch_touch'),None)
        if not math.isfinite(x) or not math.isfinite(y):c.contacts[ident]=('blocked',);active=False
        if active and ident==leader and phase in ('down','move','up'):c.set('pitch',pitch_from_y(g,y,limit))
        if phase in ('up','cancel'):
            self.pitch_contacts.pop(ident,None);c.contacts.pop(ident,None)
    def refresh_scene_contacts(self,force=False):
        # All held controls see the same camera at this instant. Avoid
        # projecting either deck when no visible contact needs it.
        records=self.scene_contacts and (force or (self.current.view==0 and not self.current.help and not self.current.calibrating))
        scene=None
        if records or self.nudge_contacts or self.rim_contacts or self.pitch_contacts:
            scene=geometries(self.controllers,self.selected)
        self.refresh_nudges(scene);self.refresh_rims(scene);self.refresh_pitch_contacts(scene)
        if not records:return
        changed=set()
        for ident,prior in tuple(self.scene_contacts.items()):
            owner=self.contact_owners.get(ident)
            if owner is None:continue
            geometry=scene[owner];contact=self.controllers[owner].contacts.get(ident)
            if contact and contact[0]=='disk' and geometry.cache_key!=prior.cache_key:
                self.controllers[owner].reproject_record_contact(contact,geometry,0);changed.add(owner)
            self.scene_contacts[ident]=geometry
        for owner in changed:
            self.controllers[owner].reanchor_grip(scene[owner]);self.controllers[owner].audio.set(22,1)
    def flush_grips(self):
        for c in self.controllers:c.flush_grip(force=False)
    def grip_wait(self):return min(.02,*(c.grip_wait() for c in self.controllers))
    def led_state(self):
        c=self.current;s=getattr(c.audio,'panel_status',c.audio.status)()
        return dict(WIN=self.scene_view==0 or (self.scene_view==2 and self.selected==0),FIL=self.scene_view==1 or (self.scene_view==2 and self.selected==1),MIX=self.scene_view==2 or (c.view==0 and c.help),
            SETTINGS=c.view==2,MAC=c.view==3,PRESET=c.view==3,
            PLAY=bool(s.playing),REC=bool(s.cue_valid),SHIFT=c.shift,
            ENV=c.values['pitch']!=0,MOD=c.geometry.compensates_zoom,
            EFX=c.visuals_linked,PEQ=c.encoder_bank=='DJ EQ')
    def close_tempo(self):
        owner=self.tempo_owner
        if owner is not None:
            self.controllers[owner].tempo_popup=False;self.controllers[owner].tap_tempo.restart()
        self.tempo_owner=None
        # Already captured fingers stay consumed until their own release.
        for ident,(index,action,rect) in tuple(self.tempo_contacts.items()):
            self.tempo_contacts[ident]=(index,'BLOCK',rect)
    def update_tempos(self,automatic=None,*,opening=None,hints=None):
        if automatic is None:automatic=getattr(self.current,'automatic_beat_values',((None,0),(None,0)))
        # Automatic readings already follow the audible source. Only a
        # manual draft or override needs a fresh identity under the input
        # lock. Always bind the selected source before accepting the first tap.
        for i,c in enumerate(self.controllers):
            if self.tempo_owner!=i and opening!=i and c.tap_tempo.base is None and not c.tap_tempo.count:continue
            changed=c.tap_tempo.sync(source_key(c),speed(c))
            if self.tempo_owner==i and (changed or i!=self.selected or not tempo_available(c) or not c.tempo_popup):self.close_tempo()
        values=tuple(c.tap_tempo.value(automatic[i]) for i,c in enumerate(self.controllers))
        for i,c in enumerate(self.controllers):
            c.automatic_beat_values=automatic;c.beat_values=values
            if hints is not None:c.tempo_hint=hints[i]
        return values
    def open_tempo(self):
        self.update_tempos(opening=self.selected)
        if not tempo_available(self.current):return
        self.close_tempo();self.tempo_owner=self.selected
        c=self.current;c.tempo_popup=True;c.tap_tempo.restart();c.cancel_manual_source()
        c.source_pending=c.source_cursor=None;c.source_preview_error='';c.source_manual=False
        for controller in self.controllers:
            controller.contacts={ident:contact if contact[0] in ('disk','nudge','rim','pitch_touch','tempo_ui') else ('blocked',) for ident,contact in controller.contacts.items()}
        if 'SETTINGS' in c.pressed:c.pressed['SETTINGS']=None
        c.button_popup=c.encoder_popup=c.quick_setting_popup=None
        # A previously held confirm must not apply a source after this popup.
        if 'OP_PUSH' in c.pressed:c.pressed['OP_PUSH']=None
    def tempo_touch(self,msg):
        phase,ident,x,y=msg['event']
        if ident in self.tempo_contacts:
            if phase=='down':return True
            owner,action,rect=self.tempo_contacts[ident]
            if phase in ('up','cancel'):
                self.tempo_contacts.pop(ident,None);self.controllers[owner].contacts.pop(ident,None)
                if phase=='up' and owner==self.selected and inside(rect,x,y):
                    if action=='OPEN':self.open_tempo()
                    elif self.tempo_owner==owner:
                        model=self.current.tap_tempo
                        if action=='CLOSE':self.close_tempo()
                        elif action=='RESTART':model.restart()
                        elif action=='AUTO':model.automatic();self.close_tempo()
                        elif action=='APPLY' and model.apply():self.close_tempo()
                        self.update_tempos()
            elif phase=='move' and not inside(rect,x,y) and action not in ('TAP','BLOCK'):
                self.tempo_contacts[ident]=(owner,'BLOCK',rect)
            return True
        if phase!='down':return False
        # Keep pre-existing vinyl, pitch and rim fingers independently owned.
        if ident in self.contact_owners or ident in self.pitch_contacts or ident in self.rim_contacts or ident in self.nudge_contacts:return False
        c=self.current
        if self.tempo_owner is not None:
            action,rect=tempo_hit(x,y)
        elif tempo_available(c) and inside(tempo_badge(c),x,y):action,rect='OPEN',tempo_badge(c)
        else:return False
        self.tempo_contacts[ident]=(self.selected,action,rect);c.contacts[ident]=('tempo_ui',action)
        if action=='TAP':c.tap_tempo.tap(msg.get('timestamp',time.monotonic()))
        return True
    def tempo_panel(self,msg):
        if msg.get('type')!='panel':return False
        event=msg['event']
        if event[0]=='turn' and event[1]=='OP' and self.tempo_owner is not None:return True
        if event[0]!='button':return False
        _,name,down=event
        if name!='OP_PUSH':return False
        if down and name in self.tempo_buttons:return True
        if not down and name in self.tempo_buttons:
            owner,action=self.tempo_buttons.pop(name)
            if owner==self.tempo_owner and action=='CLOSE':self.close_tempo()
            return True
        if self.tempo_owner is None or not down:return False
        self.tempo_buttons[name]=(self.selected,'CLOSE' if self.current.shift else 'TAP')
        if not self.current.shift:self.current.tap_tempo.tap(msg.get('timestamp',time.monotonic()))
        return True
    def reset_input(self):
        self.menu_motion.reset()
        self.close_tempo();self.tempo_contacts.clear();self.tempo_buttons.clear()
        self.saver.reset()
        self.cancel_view_slide();self.settings_tabs.clear()
        if self.migration is not None:self.migration.reset()
        for c in self.controllers:c.reset_input()
        self.contact_owners.clear();self.scene_contacts.clear();self.badge_contacts.clear();self.nudge_contacts.clear();self.rim_contacts.clear();self.pitch_contacts.clear();self.view_buttons.clear();self.button_owners.clear();self.recovery.clear();self.win_down=False
        self.browser_close_pending=self.mac_unshifted=self.mix_unshifted=False
    def has_contact(self,ident):
        return ident in self.controllers[0].contacts or ident in self.controllers[1].contacts
    def message(self,msg):
        # Input and frame selection share the session lock. Only a change
        # of target needs sync. gate and snapshot sample ongoing slides.
        menu=self.menu_motion
        view=self.presentation_view
        if menu.target!=view:menu.sync(view)
        # ADC reports may wake the display, but cannot open or close a panel.
        if msg.get('type')=='analog':return self.route_message(msg)
        if msg.get('type')=='touch_contact':
            event=msg['event']
            if event[0]=='down' and event[1] in self.saver.contacts:
                # A replacement may be blocked until a menu lands. End the
                # previous capture first or its release will be swallowed.
                self.route_message(dict(type='touch_contact',event=['cancel',*event[1:]],
                                        timestamp=msg.get('timestamp')),replacement=True)
            if menu.gate(event,self.has_contact):return
        try:return self.route_message(msg)
        finally:
            view=self.presentation_view
            if menu.target!=view:menu.sync(view)
    def route_message(self,msg,*,replacement=False):
        if msg.get('type')=='screen_saver':self.saver_lighting.receive(msg);return
        if msg.get('type')=='brightness':
            self.lights.receive(msg)
            for c in self.controllers:
                c.values.update(self.lights.values);c.preferences_dirty=True
            return
        kind=msg.get('type')
        if self.saver.message(msg):
            if kind=='analog' and self.saver.fader_wake is not None:
                # The wake movement cannot count as crossing the saved mix.
                # A duplicate ADC packet must not apply that movement either.
                v=self.current.fader_value(self.saver.fader_wake)
                for c in self.controllers:
                    c.previous=c.applied=c.guide_fader_seen=v
                    c.pickup=True
            return
        if self.migration is not None:
            self.migration.message(msg);return
        if self.input_trace is not None and not replacement and kind in ('panel','touch_contact'):
            self.input_trace.append(dict(arrived=time.monotonic(),timestamp=msg.get('timestamp'),type=kind,event=msg.get('event'),precise=msg.get('precise'),quantum=msg.get('quantum')))
        index=self.selected
        if kind=='panel' and self.current.guide_preview(msg['event']):
            if msg['event'][0]=='button' and not msg['event'][2]:
                self.button_owners.pop(msg['event'][1],None);self.view_buttons.discard(msg['event'][1]);self.recovery.discard(msg['event'][1])
            return
        if kind=='analog':
            # ADC packets can arrive several times per video frame. Only
            # fader state changes here. Avoid rebuilding camera and settings.
            source=self.controllers[index]
            if source.analog(msg.get('values',{})):
                other=self.controllers[1-index]
                other.values['mix']=source.values['mix']
                other.previous,other.applied,other.pickup=source.previous,source.applied,source.pickup
            return
        if kind=='touch_contact' and msg['event'][0]=='move':
            # A captured record has one owner until release or cancellation.
            # Menu, saver, migration and tracing have already seen the event.
            ident=msg['event'][1]
            geometry=self.scene_contacts.get(ident)
            if geometry is not None:
                current=self.current
                if current.help and current.view==0 and not current.guide_live:return
                owner=self.contact_owners.get(ident)
                if owner is not None:self.controllers[owner].message(msg,geometry=geometry,record_only=True)
                return
        else:self.update_tempos()
        if kind=='panel' and self.tempo_panel(msg):return
        if kind=='panel' and msg['event'][0]=='button' and msg['event'][2] and msg['event'][1] in ('WIN','FIL','MIX','MAC','SETTINGS'):self.close_tempo()
        if kind=='touch_contact' and self.tempo_touch(msg):return
        if kind=='touch_contact':
            phase,ident,x,y=msg['event']
            if ident in self.settings_tabs:
                area,rect,owner=self.settings_tabs[ident]
                if phase in ('up','cancel'):
                    self.settings_tabs.pop(ident,None);self.controllers[owner].contacts.pop(ident,None)
                    if phase=='up' and self.current.view==2 and self.current.load_question is None and inside(rect,x,y):self.settings_area(area)
                return
            if phase=='down' and self.current.view==2 and self.current.load_question is None and self.current.marker_picker is None and not self.current.calibrating:
                for area,rect in zip((None,0,1),SETTINGS_AREAS):
                    if inside(rect,x,y):
                        self.settings_tabs[ident]=(area,rect,self.selected);self.current.contacts[ident]=('settings_tab',);return
            guarded=self.current.help and self.current.view==0 and not self.current.guide_live
            if guarded and (ident in self.scene_contacts or ident in self.pitch_contacts or
                            ident in self.rim_contacts or ident in self.nudge_contacts):
                if phase=='move':return
                if phase=='up':phase='cancel';msg=dict(msg,event=[phase,ident,x,y])
            if ident in self.pitch_contacts:
                self.pitch_touch('cancel' if phase=='down' else phase,ident,x,y)
                # Pitch is local to the captured deck. Leave the other
                # deck’s camera, linked settings and fader pickup alone.
                if phase!='down':return
            if ident in self.rim_contacts:
                point=msg.get('precise')
                if not (isinstance(point,(tuple,list)) and len(point)==2 and all(type(v) in (float,int) and math.isfinite(v) for v in point) and 0<=point[0]<1024 and 0<=point[1]<600):point=(x,y)
                self.rim_touch('cancel' if phase=='down' else phase,ident,tuple(point),msg.get('timestamp'),msg.get('quantum'))
                if phase!='down':return
            if ident in self.nudge_contacts:
                if phase in ('up','cancel','down'):self.release_nudge(ident)
                elif phase=='move':
                    owner,pad,_=self.nudge_contacts[ident]
                    self.nudge_contacts[ident]=(owner,pad,(x,y));self.refresh_nudges()
                if phase!='down':return
            if ident in self.badge_contacts:
                owner,rect=self.badge_contacts[ident]
                if phase in ('up','cancel','down'):
                    self.controllers[owner].contacts.pop(ident,None);self.badge_contacts.pop(ident,None)
                    if phase=='up' and inside(rect,x,y):self.select(owner,animate=True)
                if phase!='down':return
            if phase=='down':
                # A replacement tracking ID cancels its old capture first.
                if ident in self.contact_owners:
                    old=self.contact_owners[ident]
                    prior=self.scene_contacts.get(ident)
                    self.controllers[old].touch(('cancel',ident,x,y),msg.get('timestamp'),geometry=prior,record_only=prior is not None)
                    self.contact_owners.pop(ident,None)
                self.scene_contacts.pop(ident,None)
                c=self.current
                if c.view==0 and not c.help and not c.calibrating and not ui_reserved(c,x,y):
                    scene=geometries(self.controllers,self.selected)
                    for target in (index,1-index):
                        if not visible(scene[target]):continue
                        badge=badge_rect(scene[target],c)
                        if badge and inside(badge,x,y):
                            self.badge_contacts[ident]=(target,badge);self.controllers[target].contacts[ident]=('scene_badge',)
                            return
                    for target in (index,1-index):
                        rect=pitch_rect(scene[target],c)
                        if rect and inside(rect,x,y):
                            self.pitch_contacts[ident]=(target,scene[target],self.controllers[target].pitch_range)
                            self.controllers[target].contacts[ident]=('pitch_touch',)
                            self.pitch_touch('down',ident,x,y);return
                    for target in (index,1-index):
                        for pad,rect in pad_rects(scene[target],c):
                            if inside(rect,x,y):
                                self.nudge_contacts[ident]=(target,pad,(x,y))
                                self.controllers[target].contacts[ident]=('nudge',pad)
                                self.update_nudge(target);return
                    for target in (index,1-index):
                        if rim_hit(scene[target],x,y):
                            first=not any(contact[0]=='rim' for contact in self.controllers[target].contacts.values())
                            precise=msg.get('precise');point=(x,y)
                            if numeric_pair(precise) and 0<=precise[0]<1024 and 0<=precise[1]<600:point=tuple(precise)
                            self.rim_contacts[ident]=(target,Motion(rim_polar(scene[target],*point)[0],msg.get('timestamp'),rim_half_width(scene[target],*point,msg.get('quantum'))),point,scene[target])
                            self.controllers[target].contacts[ident]=('rim',)
                            if first:self.controllers[target].audio.set(30,1)
                            return
                    for target in (index,1-index):
                        if record_hit(scene[target],x,y):index=target;self.scene_contacts[ident]=scene[target];break
                    else:
                        # Only a down on a visible record starts a scratch.
                        # Captured moves retain their owner outside its bounds.
                        return
                self.contact_owners[ident]=index
            else:
                index=self.contact_owners.get(ident)
                if index is None:return
            geometry=self.scene_contacts.get(ident)
            self.controllers[index].message(msg,geometry=geometry,record_only=geometry is not None)
            if phase in ('up','cancel'):
                self.contact_owners.pop(ident,None);self.scene_contacts.pop(ident,None)
            # Record-only dispatch cannot edit shared settings. Rebuilding
            # both cameras here also risks copying an inactive deck's state
            # over an edit when a finger lands or lifts on that deck.
            if geometry is not None:return
        elif kind=='panel' and msg['event'][0]=='button':
            _,name,down=msg['event']
            if name=='SHIFT':
                for c in self.controllers:c.message(msg)
                return
            if name in ('WIN','FIL','MIX'):
                if down and name not in self.view_buttons:
                    self.view_buttons.add(name)
                    if name in ('WIN','FIL') and self.deck_chord(name):
                        self.sync_shared(self.selected);return
                    shifted=self.current.shift
                    if name=='MIX':self.mix_unshifted=not shifted
                    if self.view_button(name,shifted) is not False:
                        self.button_feedback(name,self.selected,shifted)
                elif not down:self.view_buttons.discard(name)
                self.sync_shared(self.selected);return
            if name=='MAC':
                if down:
                    if name in self.button_owners:return
                    self.mac_unshifted=not self.current.shift and self.current.load_question is None
                    self.browser_close_pending=self.mac_unshifted and self.current.view==3
                    if self.browser_close_pending:
                        self.button_owners[name]=index
                        return
                elif self.browser_close_pending:
                    self.browser_close_pending=False
                    if self.button_owners.pop(name,None)==index and self.current.view==3 and self.current.load_question is None:
                        self.current.open_browser()
                        self.sync_shared(index)
                    return
            if name=='OP_PUSH' and 'SETTINGS' in self.button_owners:index=self.button_owners['SETTINGS']
            if down:
                if name in self.recovery:
                    for button in self.recovery:
                        owner=self.button_owners.pop(button,None)
                        if owner is not None:self.controllers[owner].pressed.pop(button,None)
                    self.recovery.clear()
                index=self.button_owners.setdefault(name,index)
            else:
                index=self.button_owners.pop(name,None)
                if index is None:return
            controller=self.controllers[index]
            pressed=controller.pressed.get(name)
            fresh=name not in controller.pressed
            allowed=controller.load_question is None
            tempo_preset=name=='PRESET' and (controller.tempo_popup or name in self.tempo_buttons)
            if tempo_preset:
                if down:self.tempo_buttons[name]=(index,'CLOSE');controller.pressed[name]=None
                else:
                    captured=self.tempo_buttons.pop(name,None);controller.pressed.pop(name,None)
                    if captured and name not in self.recovery:self.close_tempo()
            else:controller.message(msg)
            if allowed and ((name=='MAC' and down and fresh) or (name in ('ENV','MOD','EFX','PEQ') and not down and pressed is not None)):
                self.button_feedback(name,index,controller.shift if down else pressed)
            if down and name in ('PLAY','PRESET') and all(button in self.button_owners for button in ('PLAY','PRESET')):
                self.recovery={'PLAY','PRESET'}
                for button in self.recovery:self.controllers[self.button_owners[button]].pressed[button]=None
            if not down:self.recovery.discard(name)
        elif kind=='panel' and msg['event'][0]=='turn' and msg['event'][1]=='OP' and 'SETTINGS' in self.button_owners:
            index=self.button_owners['SETTINGS'];self.controllers[index].message(msg)
        elif kind=='panel' and msg['event'][0]=='turn' and msg['event'][1].startswith('RIGHT') and self.current.encoder_bank=='DJ EQ' and self.current.marker_picker is None and self.current.load_question is None:
            self.current.settings_help_interaction();self.current.cancel_track_preview()
            name=msg['event'][1];number=int(name[5:])-1
            if number not in range(8):return
            if self.current.help and self.current.view==0:self.current.guide_selected=name
            target=self.controllers[number%2];key=('eq_high','eq_mid','eq_low','eq_trim')[number//2]
            shifted=target.shift;target.shift=self.current.shift
            try:target.turn(name,msg['event'][2],msg.get('timestamp'),key_override=key)
            finally:target.shift=shifted
            self.current.encoder_popup=('DECK'+str(number%2+1),key,time.monotonic()+popup_duration(self.current))
        else:self.current.message(msg)
        self.sync_shared(index)
