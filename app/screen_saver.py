# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Display-only idle blanking; input ownership and audio stay with the launcher."""
import time

TYPES=('BLANK','BOUNCING VINYL','GAME OF LIFE')
DIM_LEDS=('DISABLED','OFF','LOW INTENSITY','MEDIUM INTENSITY')
TIMEOUTS=(0,30,60,180,300,600,900,1200,1800)

class ScreenSaver:
    def __init__(self):
        self.active=False;self.last_activity=time.monotonic();self.timeout=0;self.fader_wake=None
        self.buttons=set();self.contacts=set();self.blocked_buttons=set();self.blocked_contacts=set();self.analog={}
    def reset(self):
        self.active=False;self.last_activity=time.monotonic()
        self.buttons.clear();self.contacts.clear();self.blocked_buttons.clear();self.blocked_contacts.clear();self.analog.clear();self.fader_wake=None
    def update(self,timeout,now=None):
        now=time.monotonic() if now is None else now
        if timeout!=self.timeout:
            self.timeout=timeout;self.last_activity=now;self.active=False
        if self.buttons or self.contacts:self.last_activity=now
        self.active=bool(timeout and now-self.last_activity>=timeout)
        return self.active
    def message(self,msg,now=None):
        now=time.monotonic() if now is None else now
        kind=msg.get('type');activity=False;consume=False
        if kind=='panel':
            action,name,value=msg['event'];activity=True
            if action=='button':
                consume=name in self.blocked_buttons or self.active
                if value:
                    self.buttons.add(name)
                    if consume:self.blocked_buttons.add(name)
                else:
                    self.buttons.discard(name);self.blocked_buttons.discard(name)
        elif kind=='touch_contact':
            phase,ident,_,_=msg['event'];activity=True
            consume=ident in self.blocked_contacts or self.active
            if phase=='down':
                self.contacts.add(ident)
                if consume:self.blocked_contacts.add(ident)
            elif phase in ('up','cancel'):
                self.contacts.discard(ident);self.blocked_contacts.discard(ident)
        elif kind=='analog':
            # A quiet packet can exceed fader hysteresis without waking
            # the display. Keep the mix fixed until a fresh awake report.
            consume=self.active
            self.fader_wake=None
            # Compare against the last meaningful sample; slow motion accumulates.
            for key,raw in msg.get('values',{}).items():
                if key not in ('2','3','4'):continue
                value=int(raw);old=self.analog.setdefault(key,value)
                if abs(value-old)>=256:
                    self.analog[key]=value;activity=True
                    if consume and key=='2':self.fader_wake=value
        if activity:
            consume=consume or self.active
            self.active=False;self.last_activity=now
        return consume
