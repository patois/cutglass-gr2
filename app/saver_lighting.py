# SPDX-License-Identifier: MIT
"""Leased temporary lighting; only the launcher ever writes hardware attributes."""
import time

class SaverLighting:
    def __init__(self):
        self.requested=None;self.active=False;self.error=None;self.values={};self.sent=0;self.pending=False
        self.last_sent=0.;self.last_reply=0.
    def commands(self,active,display_off,dim_leds,idle_since,supported,now=None):
        now=time.monotonic() if now is None else now
        config=(bool(active),bool(display_off) if active else False,dim_leds if active else 'DISABLED')
        if not supported:
            if active:self.error='Update launcher for saver lighting'
            return ()
        if not active and self.requested is None:return ()
        changed=config!=self.requested
        if not changed and (not active and not self.pending or now-self.last_sent<1):return ()
        if changed:self.last_reply=now
        if self.pending and now-self.last_reply>3:self.error='No launcher lighting confirmation'
        self.requested=config;self.sent+=1;self.last_sent=now;self.pending=True
        return (dict(type='screen_saver',id=self.sent,active=config[0],display_off=config[1],dim_leds=config[2],idle_since=idle_since),)
    def receive(self,message,now=None):
        if message.get('id')!=self.sent or type(message.get('active')) is not bool:return
        self.active=message['active'];self.error=str(message['error']) if message.get('error') else None
        self.values=message.get('values',{}) if isinstance(message.get('values'),dict) else {}
        self.pending=False;self.last_reply=time.monotonic() if now is None else now
    def state(self):return dict(active=self.active,error=self.error,values=dict(self.values))
