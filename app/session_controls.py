# SPDX-License-Identifier: MIT
"""Selected-deck event routing with contact and press-time deck ownership."""
from collections import deque
import time

class SessionControls:
    SHARED=('theme','monitor_layout','transport_bar','fader_bar','beats','fader_curve','output_latency_us')
    SHARED_VALUES=('mix','cut_lag','scope_opacity','scope_gain','scope_time')
    def __init__(self,controllers,selected=0):
        if len(controllers)!=2 or selected not in (0,1):raise ValueError('Two deck controllers required')
        self.controllers=tuple(controllers);self.selected=selected
        self.contact_owners={};self.button_owners={};self.recovery=set();self.win_down=False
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
    def select(self,index):
        if index not in (0,1):raise ValueError('Invalid deck')
        if index==self.selected:return
        old=self.current
        # Keep held vinyl contacts owned by their original deck. An invisible
        # button/setting capture must not commit after changing decks.
        old.contacts={ident:contact if contact[0]=='disk' else ('blocked',) for ident,contact in old.contacts.items()}
        self.selected=index
        for controller in self.controllers:controller.acceleration.history.clear()
        self.current.notice='DECK '+str(index+1);self.current.preferences_dirty=True
    def reset_input(self):
        for c in self.controllers:c.reset_input()
        self.contact_owners.clear();self.button_owners.clear();self.recovery.clear();self.win_down=False
    def message(self,msg):
        kind=msg.get('type')
        if kind in ('panel','touch_contact'):
            self.input_trace.append(dict(arrived=time.monotonic(),timestamp=msg.get('timestamp'),type=kind,event=msg.get('event'),precise=msg.get('precise'),quantum=msg.get('quantum')))
        index=self.selected
        if kind=='touch_contact':
            phase,ident,x,y=msg['event']
            if phase=='down':
                # A replacement tracking ID cancels its old capture first.
                if ident in self.contact_owners:
                    old=self.contact_owners[ident]
                    self.controllers[old].touch(('cancel',ident,x,y),msg.get('timestamp'))
                self.contact_owners[ident]=index
            else:
                index=self.contact_owners.get(ident)
                if index is None:return
            self.controllers[index].message(msg)
            if phase in ('up','cancel'):self.contact_owners.pop(ident,None)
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
