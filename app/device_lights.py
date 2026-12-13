# SPDX-License-Identifier: MIT
"""Brightness requests over the launcher's existing hardware-owner channel."""
import math

LIGHT_DEFAULTS={'screen_brightness':1.,'led_brightness':1.}
LIGHT_RANGES={'screen_brightness':(.06,1.),'led_brightness':(.01,1.)}

class DeviceLights:
    def __init__(self):
        self.values={};self.saved={};self.pending={};self.errors={}
        self.sent=0;self.queried=False;self.restored=False;self.changes=set()
    def restore(self,values):
        if isinstance(values,dict):
            self.saved={k:v for k,v in values.items() if k in LIGHT_RANGES and type(v) in (float,int) and math.isfinite(v) and LIGHT_RANGES[k][0]<=v<=1}
    def change(self,key,value):
        if key not in LIGHT_RANGES or key not in self.values or type(value) not in (int,float) or not math.isfinite(value):return False
        low,high=LIGHT_RANGES[key];value=max(low,min(high,float(value)))
        self.values[key]=value;self.pending[key]=value;self.saved[key]=value;self.changes.add(key)
        return True
    def commands(self):
        if self.queried and not self.pending:return ()
        self.queried=True;self.sent+=1;values=self.pending;self.pending={}
        return (dict(type='brightness',id=self.sent,values=values),)
    def receive(self,message):
        if message.get('id')!=self.sent:return
        values=message.get('values',{});errors=message.get('errors',{})
        if not isinstance(values,dict) or not isinstance(errors,dict):return
        self.errors={k:str(v) for k,v in errors.items() if k in LIGHT_RANGES}
        for key in LIGHT_RANGES:
            value=values.get(key)
            if key in self.pending:continue
            if type(value) in (float,int) and math.isfinite(value) and 0<=value<=1:
                self.values[key]=value
                if key in self.changes:
                    if key in self.errors:self.saved.pop(key,None)
                    else:self.saved[key]=value
            else:self.values.pop(key,None)
        if not self.restored:
            self.restored=True
            for key,value in tuple(self.saved.items()):self.change(key,value)
