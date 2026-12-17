# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Brightness requests over the launcher's existing hardware-owner channel."""
import math
import time

LIGHT_DEFAULTS={'screen_brightness':1.,'led_brightness':1.}
LIGHT_RANGES={'screen_brightness':(.06,1.),'led_brightness':(.01,1.)}

class DeviceLights:
    def __init__(self):
        self.saver_supported=False;self.saver_error=None;self.values={};self.saved={};self.pending={};self.errors={}
        self.awaiting=False;self.last_request=None;self.sent=0;self.queried=False;self.to_restore={};self.changes=set()
    def restore(self,values):
        if isinstance(values,dict):
            self.saved={k:v for k,v in values.items() if k in LIGHT_RANGES and type(v) in (float,int) and math.isfinite(v) and LIGHT_RANGES[k][0]<=v<=1}
            self.to_restore=dict(self.saved)
    def change(self,key,value):
        if key not in LIGHT_RANGES or type(value) not in (int,float) or not math.isfinite(value):return False
        low,high=LIGHT_RANGES[key];value=max(low,min(high,float(value)))
        self.values[key]=value;self.pending[key]=value;self.saved[key]=value;self.changes.add(key)
        return True
    def commands(self,now=None):
        now=time.monotonic() if now is None else now
        # Re-query failed/missing capabilities, including a lost initial reply.
        retry=self.awaiting or self.errors or len(self.values)<len(LIGHT_RANGES)
        if self.queried and not self.pending and (not retry or now-self.last_request<2):return ()
        self.awaiting=True;self.last_request=now;self.queried=True;self.sent+=1;values=self.pending;self.pending={}
        return (dict(type='brightness',id=self.sent,values=values),)
    def receive(self,message):
        if message.get('id')!=self.sent:return
        values=message.get('values',{});errors=message.get('errors',{})
        if not isinstance(values,dict) or not isinstance(errors,dict):return
        self.awaiting=False
        self.saver_supported=message.get('saver_supported') is True
        self.errors={k:str(v) for k,v in errors.items() if k in LIGHT_RANGES}
        for key in LIGHT_RANGES:
            value=values.get(key)
            if key in self.pending:continue
            if type(value) in (float,int) and math.isfinite(value) and 0<=value<=1:
                self.values[key]=value
                if key in self.changes:
                    if key in self.errors:self.saved.pop(key,None)
                    else:self.saved[key]=value
            else:self.errors.setdefault(key,'Brightness readback unavailable')
            # Retain the last known level through temporary read failures so
            # the user can retry an edit. Errors still prevent a success label.
        for key,value in tuple(self.to_restore.items()):
            if key in self.changes:self.to_restore.pop(key)
            elif key in values and key not in self.errors:
                self.to_restore.pop(key);self.change(key,value)
