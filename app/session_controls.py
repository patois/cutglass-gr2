# SPDX-License-Identifier: MIT
"""Selected-deck event routing with contact and press-time deck ownership."""
from collections import deque
import time
from deck_scene import geometries,record_hit,visible,badge_rect,ui_reserved,corner_rects
from geometry import inside

class SessionControls:
    SHARED=('fader_curve','output_latency_us','visuals_linked')
    SHARED_VALUES=('mix','cut_lag')
    VISUAL=('label','theme','monitor_layout','transport_bar','fader_bar','beats')
    VISUAL_VALUES=('scope_opacity','scope_gain','scope_time')
    CAMERA=('zoom','overview_zoom','pan_x','pan_y','focus','orientation')
    def __init__(self,controllers,selected=0):
        if len(controllers)!=2 or selected not in (0,1):raise ValueError('Two deck controllers required')
        self.controllers=tuple(controllers);self.selected=selected
        self.contact_owners={};self.scene_contacts={};self.badge_contacts={};self.nudge_contacts={};self.button_owners={};self.recovery=set();self.win_down=False
        self.input_trace=deque(maxlen=4096)
        self.sync_shared(selected)
    @property
    def current(self):return self.controllers[self.selected]
    @property
    def contacts(self):return {ident:contact for c in self.controllers for ident,contact in c.contacts.items()}
    def sync_shared(self,index):
        source=self.controllers[index];other=self.controllers[1-index]
        for name in self.SHARED:setattr(other,name,getattr(source,name))
        for key in self.SHARED_VALUES:other.values[key]=source.values[key]
        # The physical fader has one pickup state regardless of selected deck.
        for name in ('previous','applied','pickup'):setattr(other,name,getattr(source,name))
        if source.visuals_linked:self.sync_visuals(index)
        self.refresh_scene_contacts()
    def sync_visuals(self,index):
        source=self.controllers[index];other=self.controllers[1-index]
        changed=False;camera_changed=False
        for name in self.VISUAL:
            value=getattr(source,name)
            if getattr(other,name)!=value:setattr(other,name,value);changed=True
        for key in self.VISUAL_VALUES:
            if other.values[key]!=source.values[key]:other.values[key]=source.values[key];changed=True
        for name in self.CAMERA:
            value=getattr(source.geometry,name)
            if getattr(other.geometry,name)!=value:
                setattr(other.geometry,name,value);camera_changed=True
        if camera_changed:other.reanchor_camera_contacts()
        if changed or camera_changed:other.preferences_dirty=True
    def select(self,index):
        if index not in (0,1):raise ValueError('Invalid deck')
        if index==self.selected:return
        old=self.current
        # Keep held vinyl contacts owned by their original deck. An invisible
        # button/setting capture must not commit after changing decks.
        old.contacts={ident:contact if contact[0] in ('disk','nudge') else ('blocked',) for ident,contact in old.contacts.items()}
        self.selected=index
        for controller in self.controllers:controller.acceleration.history.clear()
        self.current.notice='DECK '+str(index+1);self.current.preferences_dirty=True
        self.refresh_scene_contacts()
    def update_nudge(self,owner):
        c=self.controllers[owner]
        c.audio.set(28,int(any(contact[0]=='nudge' for contact in c.contacts.values())))
    def release_nudge(self,ident):
        owner,_,_=self.nudge_contacts.pop(ident)
        self.controllers[owner].contacts.pop(ident,None);self.update_nudge(owner)
    def refresh_nudges(self):
        if not self.nudge_contacts:return
        c=self.current;scene=geometries(self.controllers,self.selected)
        changed=set()
        for ident,(owner,pad,point) in self.nudge_contacts.items():
            target=self.controllers[owner]
            if target.contacts.get(ident,('blocked',))[0]!='nudge':continue
            rect=dict(corner_rects(scene[owner],c)).get(pad)
            if c.view!=0 or c.help or c.calibrating or not rect or not inside(rect,*point):
                target.contacts[ident]=('blocked',);changed.add(owner)
        for owner in changed:self.update_nudge(owner)
    def refresh_scene_contacts(self):
        self.refresh_nudges()
        if self.current.view!=0 or self.current.help or self.current.calibrating:return
        scene=geometries(self.controllers,self.selected);changed=set()
        for ident,prior in tuple(self.scene_contacts.items()):
            owner=self.contact_owners.get(ident)
            if owner is None:continue
            geometry=scene[owner];contact=self.controllers[owner].contacts.get(ident)
            if contact and contact[0]=='disk' and geometry.cache_key!=prior.cache_key:
                contact[1].angle=geometry.contact(contact[2],contact[3],0)[0];changed.add(owner)
            self.scene_contacts[ident]=geometry
        for owner in changed:self.controllers[owner].audio.set(22,1)
    def reset_input(self):
        for c in self.controllers:c.reset_input()
        self.contact_owners.clear();self.scene_contacts.clear();self.badge_contacts.clear();self.nudge_contacts.clear();self.button_owners.clear();self.recovery.clear();self.win_down=False
    def message(self,msg):
        kind=msg.get('type')
        if kind in ('panel','touch_contact'):
            self.input_trace.append(dict(arrived=time.monotonic(),timestamp=msg.get('timestamp'),type=kind,event=msg.get('event'),precise=msg.get('precise'),quantum=msg.get('quantum')))
        index=self.selected
        if kind=='touch_contact':
            phase,ident,x,y=msg['event']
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
                    if phase=='up' and inside(rect,x,y):self.select(owner)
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
                        for pad,rect in corner_rects(scene[target],c):
                            if inside(rect,x,y):
                                self.nudge_contacts[ident]=(target,pad,(x,y))
                                self.controllers[target].contacts[ident]=('nudge',pad)
                                self.update_nudge(target);return
                    for target in (index,1-index):
                        if record_hit(scene[target],x,y):index=target;self.scene_contacts[ident]=scene[target];break
                self.contact_owners[ident]=index
            else:
                index=self.contact_owners.get(ident)
                if index is None:return
            geometry=self.scene_contacts.get(ident)
            self.controllers[index].message(msg,geometry=geometry,record_only=geometry is not None)
            if phase in ('up','cancel'):self.contact_owners.pop(ident,None);self.scene_contacts.pop(ident,None)
        elif kind=='panel' and msg['event'][0]=='button':
            _,name,down=msg['event']
            if name=='SHIFT':
                for c in self.controllers:c.message(msg)
                return
            if name=='WIN':
                if down and not self.win_down:
                    self.win_down=True
                    if self.current.shift:self.current.reset_camera()
                    else:self.select(1-self.selected)
                elif not down:self.win_down=False
                self.sync_shared(self.selected);return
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
            self.controllers[index].message(msg)
            if down and name in ('PLAY','PRESET') and all(button in self.button_owners for button in ('PLAY','PRESET')):
                self.recovery={'PLAY','PRESET'}
                for button in self.recovery:self.controllers[self.button_owners[button]].pressed[button]=None
            if not down:self.recovery.discard(name)
        else:self.current.message(msg)
        self.sync_shared(index)
