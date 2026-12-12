# SPDX-License-Identifier: MIT
import importlib.util
import json
import math
import os
import socket
from encoder_response import Acceleration
from motion import Motion

path=os.environ.get('GR2_ENCODER_RESPONSE_PATH')
if path:
    try:
        spec=importlib.util.spec_from_file_location('shared_encoder',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        if module.API_VERSION==2:Acceleration=module.Acceleration
    except (OSError,ImportError,AttributeError):pass

TOP=['pitch','rpm','torque','brake','level']
RIGHT=['input_gain','monitor','torque','brake','level','cut','scope_gain','scope_time']
RANGES=dict(pitch=(-.08,.08),torque=(.1,2),brake=(.05,2),level=(0,1),input_gain=(0,4),monitor=(0,1),cut=(0,1),scope_gain=(.25,8),scope_time=(128,4096))
KEYS=dict(pitch=2,rpm=3,torque=4,brake=5,level=6,input_gain=7,monitor=8,cut=9)
DEFAULTS=dict(pitch=0,rpm=100/3,torque=.7,brake=.3,level=.8,input_gain=1,monitor=0,cut=1,scope_gain=1,scope_time=2048)
ACTIONS=['START','CUE','33 RPM','45 RPM','QUARTZ','INPUT','LIVE','HELP']

class Controls:
    def __init__(self,audio,action):
        self.audio=audio;self.action=action;self.values=dict(DEFAULTS)
        self.contacts={};self.pressed={};self.shift=False;self.focus='pitch';self.help=False
        self.acceleration=Acceleration();self.previous=None;self.applied=None;self.pickup=True
        self.source='analog';self.notice='CONTINUOUS RAM CAPTURE / TOUCH TO SCRATCH';self.running=True
    def set(self,key,value,fader=False):
        if key=='rpm':value=45 if value>40 else 100/3
        else:
            lo,hi=RANGES[key];value=max(lo,min(hi,float(value)))
        self.values[key]=value
        if key in KEYS:self.audio.set(KEYS[key],value)
        self.focus=key
        if key=='pitch' and not fader:self.pickup=True;self.applied=None
    def activate(self,name):
        s=self.audio.status()
        if name=='START':self.audio.set(0,not s.playing)
        elif name in ('CUE','RECORD'):
            self.audio.set(1,1);self.notice='CUE SET / CAPTURE CONTINUES'
        elif name=='33 RPM':self.set('rpm',100/3)
        elif name=='45 RPM':self.set('rpm',45)
        elif name=='QUARTZ':self.set('pitch',0)
        elif name=='INPUT':self.action('input')
        elif name=='MONITOR':self.set('monitor',0 if self.values['monitor'] else .5)
        elif name=='LIVE':self.audio.set(14,1);self.notice='RETURNED TO LIVE INPUT'
        elif name=='RECALL':self.audio.set(15,1);self.notice='CUE RECALLED' if s.cue_valid else 'CUE EXPIRED OR NOT SET'
        elif name=='HELP':self.help=not self.help
        elif name=='SAVE':self.action('save')
    def reset_input(self):
        self.contacts.clear();self.pressed.clear();self.shift=False;self.audio.set(10,0)
        self.acceleration.history.clear();self.pickup=True;self.previous=self.applied=None
    def button(self,name,down):
        if name=='SHIFT':self.shift=bool(down);self.acceleration.history.clear();return
        if down:
            if name=='REC':self.activate('CUE');return
            if name in self.pressed and self.pressed[name] is None:
                self.pressed={key:value for key,value in self.pressed.items() if value is not None}
            self.pressed[name]=self.shift
            if name in ('PLAY','PRESET') and all(k in self.pressed for k in ('PLAY','PRESET')):
                self.pressed['PLAY']=self.pressed['PRESET']=None
            return
        fine=self.pressed.pop(name,None)
        if fine is None:return
        if name in ('WIN','FIL','MIX','ENV','MOD','EFX','PEQ','MAC'):
            self.activate(ACTIONS[('WIN','FIL','MIX','ENV','MOD','EFX','PEQ','MAC').index(name)])
        else:
            action=dict(PLAY='START',REC='RECORD',PRESET='RECALL',SETTINGS='SAVE',OP_PUSH='QUARTZ').get(name)
            if action:self.activate(action)
    def turn(self,name,delta,timestamp):
        key=TOP[int(name[3:])-1] if name.startswith('TOP') else RIGHT[int(name[5:])-1] if name.startswith('RIGHT') else self.focus
        if name=='OP':delta=-delta
        if key=='rpm':self.set('rpm',45 if delta>0 else 100/3);return
        lo,hi=RANGES[key]
        step=.005 if key=='pitch' else .02
        gain=self.acceleration.gain(name,delta,self.shift,timestamp)
        self.set(key,self.values[key]+delta*step*(hi-lo)*gain*(.5 if self.shift else 1))
    def touch(self,event,timestamp=None):
        phase,ident,x,y=event
        if phase in ('up','cancel'):
            owner=next((k for k,v in self.contacts.items() if v[0]=='disk'),None)
            old=self.contacts.pop(ident,None)
            if old and old[0]=='disk':
                if phase=='up' and owner==ident and math.hypot(x-320,y-325)>35:
                    angle=math.atan2(y-325,x-320)
                    change=math.atan2(math.sin(angle-old[1].angle),math.cos(angle-old[1].angle))
                    if abs(change)>1e-8:
                        delta=old[1].move(angle,timestamp)
                        self.audio.drag(delta/(2*math.pi)*48000*1.8,old[1].interval)
                if not any(c[0]=='disk' for c in self.contacts.values()):
                    if phase=='up':self.audio.set(13,old[1].release(timestamp) if math.hypot(x-320,y-325)>35 else 0)
                    else:self.audio.set(10,0)
                elif owner==ident:
                    successor=next(k for k,v in self.contacts.items() if v[0]=='disk')
                    self.contacts[successor]=('disk',Motion(self.contacts[successor][1].angle,timestamp))
            elif old and old[0]=='button' and phase=='up':
                if 746<=x<1010 and int((y-105)//43)==old[2]:self.activate(old[1])
            return
        if phase=='down':
            if self.help:self.help=False;return
            if y<74 and x<730:
                key=TOP[min(4,int(x//146))];self.contacts[ident]=('param',key,y,self.values[key]);self.focus=key;return
            if 746<=x<1010 and 105<=y<449:
                idx=int((y-105)//43);self.contacts[ident]=('button',ACTIONS[idx],idx);return
            if y<470 and (x-320)**2+(y-325)**2<365**2:
                angle=math.atan2(y-325,x-320)
                if not any(c[0]=='disk' for c in self.contacts.values()):self.audio.set(10,1)
                motion=Motion(angle,timestamp)
                if math.hypot(x-320,y-325)<=35:motion.suspend(angle,timestamp)
                self.contacts[ident]=('disk',motion);self.pickup=True;return
            return
        if phase=='move' and ident in self.contacts:
            c=self.contacts[ident]
            if c[0]=='disk':
                angle=math.atan2(y-325,x-320)
                if math.hypot(x-320,y-325)<=35:
                    c[1].suspend(angle,timestamp);return
                delta=c[1].move(angle,timestamp)
                # Oldest surviving platter contact drives; other contacts keep
                # independent anchors and keep the record held on handoff.
                owner=next(k for k,v in self.contacts.items() if v[0]=='disk')
                if owner==ident and math.hypot(x-320,y-325)>35:self.audio.drag(delta/(2*math.pi)*48000*1.8,c[1].interval)
                self.contacts[ident]=('disk',c[1])
            elif c[0]=='param':
                key=c[1]
                if key=='rpm':self.set(key,45 if y<c[2] else 100/3)
                else:
                    lo,hi=RANGES[key];self.set(key,c[3]+(c[2]-y)/300*(hi-lo))
    def message(self,msg):
        kind=msg.get('type')
        if kind=='panel':
            event=msg['event']
            if event[0]=='button':self.button(event[1],event[2])
            elif event[0]=='turn':self.turn(event[1],event[2],msg.get('timestamp'))
        elif kind=='touch_contact':
            if 'timestamp' not in msg:self.notice='TOUCH TIMING FALLBACK / UPDATE LAUNCHER'
            self.touch(msg['event'],msg.get('timestamp'))
        elif kind=='analog' and '2' in msg.get('values',{}):
            v=max(0,min(65535,int(msg['values']['2'])))
            if v<256:v=0
            elif v>65279:v=65535
            target=(self.values['pitch']+.08)/.16*65535
            if self.previous is not None:
                if abs(v-target)<768 or (self.previous-target)*(v-target)<=0:self.pickup=False
                if not self.pickup and (self.applied is None or abs(v-self.applied)>=96):
                    self.set('pitch',v/65535*.16-.08,True);self.applied=v
            self.previous=v

class Feed:
    def __init__(self,controls):
        self.controls=controls;self.buffer=b''
        self.socket=socket.socket(fileno=int(os.environ['GR2_LAUNCHER_INPUT_FD']));self.socket.setblocking(False)
    def poll(self):
        for _ in range(16):
            try:data=self.socket.recv(65536)
            except BlockingIOError:break
            if not data:self.controls.reset_input();raise RuntimeError('Launcher input disconnected')
            self.buffer+=data
            if len(self.buffer)>1048576:self.controls.reset_input();raise RuntimeError('Input feed overflow')
            while b'\n' in self.buffer:
                line,self.buffer=self.buffer.split(b'\n',1)
                try:self.controls.message(json.loads(line))
                except (ValueError,TypeError,KeyError,IndexError):self.controls.reset_input()
