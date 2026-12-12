# SPDX-License-Identifier: MIT
import math
import json
import os
from pathlib import Path
import signal
import sys
import time
import threading
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audio import Audio
from controls import Controls,Feed,TOP,ACTIONS
from display import Display

COPPER=(222,137,89);INK=(11,15,18);WHITE=(228,222,204);DIM=(110,122,126);TEAL=(93,211,183)

def circle(d,cx,cy,r,color,start=0,end=2*math.pi):
    n=max(20,int(r*abs(end-start)/4))
    d.line([(cx+r*math.cos(start+(end-start)*i/n),cy+r*math.sin(start+(end-start)*i/n)) for i in range(n+1)],color)

def draw(d,c,s,angle):
    v=c.values;d.clear()
    # Machined rim and concentric grooves, cropped like a close-up deck photo.
    for r in range(365,342,-2):circle(d,320,325,r,(52+(r%6)*5,57+(r%6)*5,59+(r%6)*5))
    for r in range(338,106,-4):circle(d,320,325,r,(28+r%11,31+r%11,33+r%11))
    for y in range(-104,105):
        half=math.sqrt(max(0,104**2-y*y));d.line([(320-half,325+y),(320+half,325+y)],COPPER)
    for r in (103,100,37,34):circle(d,320,325,r,(80,56,40))
    for i in range(90):
        a=i*math.tau/90+angle
        d.line([(320+349*math.cos(a),325+349*math.sin(a)),(320+358*math.cos(a),325+358*math.sin(a))],WHITE if i%3==0 else DIM)
    a=angle-math.pi/2
    d.line([(320+115*math.cos(a),325+115*math.sin(a)),(320+330*math.cos(a),325+330*math.sin(a))],(75,81,79))
    d.line([(320+115*math.cos(a+.008),325+115*math.sin(a+.008)),(320+330*math.cos(a+.008),325+330*math.sin(a+.008))],(10,12,14))
    circle(d,320,325,7,WHITE)
    d.text(260,281,'CUTGLASS',INK,2);d.text(275,352,'SIDE A',INK,2)
    # Tone arm, stylus and illuminated fixed strobe marker.
    d.line([(704,98),(692,221),(601,350),(579,355)],(164,172,168))
    d.line([(710,98),(698,225),(608,357),(582,362)],(73,83,84))
    d.rect(568,350,28,12,COPPER);d.rect(673,313,20,5,TEAL)
    # Opaque borders keep every performance control in the 1024x600 canvas.
    d.rect(0,0,1024,79,INK)
    labels=['PITCH','SPEED','STARTUP','BRAKE','LEVEL']
    values=[f'{v["pitch"]*100:+.2f}%', '33.33' if v['rpm']<40 else '45.00',f'{v["torque"]:.2f} S',f'{v["brake"]:.2f} S',f'{v["level"]*100:.0f}%']
    for i,(label,value) in enumerate(zip(labels,values)):
        x=i*146+12
        d.text(x,13,label,TEAL if c.focus==TOP[i] else DIM,2);d.text(x,43,value,WHITE,2)
        d.rect(x,72,128,2,TEAL if c.focus==TOP[i] else (40,49,51))
    d.rect(730,0,294,480,INK);d.text(752,14,'CUTGLASS',COPPER,3);d.text(752,49,'DIRECT DRIVE / 01',DIM,2)
    for i,name in enumerate(ACTIONS):
        y=105+i*43
        active=(i==0 and s.playing) or (i==1 and s.cue_valid) or (i==2 and v['rpm']<40) or (i==3 and v['rpm']>40) or (i==4 and not v['pitch']) or (i==6 and s.lag_seconds<.1)
        d.rect(746,y,264,36,(40,57,55) if active else (24,30,33));d.rect(746,y,3,36,TEAL if active else DIM)
        label=name if i!=5 else 'INPUT / '+c.source.upper()
        d.text(760,y+11,label,WHITE,2)
    d.rect(0,449,730,31,INK)
    mode='HAND ON VINYL' if s.held else 'MOTOR ON' if s.playing else 'MOTOR OFF'
    d.text(16,458,mode,TEAL,2);d.text(270,458,f'-{s.lag_seconds:.2f} S',WHITE,2);d.text(466,458,f'{s.velocity*100:+.1f}% SPEED',DIM,2)
    d.rect(0,480,1024,120,(13,22,25))
    for x in range(16,1024,64):d.line([(x,502),(x,571)],(29,43,46))
    d.line([(16,539),(1008,539)],(47,64,65))
    count=int(v['scope_time']);history=c.audio.history
    for ch,color in [(0,TEAL),(1,COPPER)]:
        points=[(16+i,539-history[(4096-count+int(i/992*(count-1)))*2+ch]/32768*30*v['scope_gain']) for i in range(993)]
        d.line(points,color)
    d.text(16,486,'LIVE INPUT / '+c.source.upper()+' / RAM '+str(int(s.seconds)//60)+':'+str(int(s.seconds)%60).zfill(2)+' OF '+str(int(s.capacity_seconds)//60)+' MIN',DIM,1)
    message=s.error.decode(errors='replace') or ('HISTORY LIMIT / OLDEST AUDIO IS BEING REPLACED' if s.boundary==1 else 'LIVE EDGE / SCRATCH BACK INTO HISTORY' if s.boundary==2 else c.notice)
    d.text(16,582,message[:80],COPPER if s.error else DIM,1)
    d.text(747,459,'OP / '+c.focus.upper(),DIM,1)
    if c.help:
        d.rect(80,94,866,345,(20,29,32))
        for i,line in enumerate(['CUTGLASS / PANEL MAP','TOP: PITCH  RPM  STARTUP  BRAKE  LEVEL','RIGHT PAIRS: INPUT/MONITOR  STARTUP/BRAKE','             LEVEL/CUT  SCOPE GAIN/TIME','FADER: PITCH +/-8% WITH PICKUP','OP: FOCUSED VALUE   PUSH: QUARTZ LOCK','PLAY: START/STOP   REC: SET CUE','PRESET: RECALL CUE   MENU: SAVE LAST 30 S','SHIFT: FINE   TOUCH TO CLOSE']):
            d.text(104,116+i*33,line,WHITE if i else COPPER,2)

def main():
    root=Path(os.environ.get('GR2_APP_ROOT',Path.home()/'.local/share/cutglass-gr2'))/'data';root.mkdir(parents=True,exist_ok=True)
    a=Audio();d=Display();c=None
    def action(name):
        try:
            if name=='input':
                c.source='usb' if c.source=='analog' else 'analog';a.switch(c.source);c.notice='INPUT / '+c.source.upper()
            elif name=='save':a.save(root/'capture.wav');c.notice='RECENT AUDIO SAVED / CAPTURE CONTINUES'
        except (OSError,ValueError) as err:c.notice=str(err).upper()[:80]
    c=Controls(a,action);feed=Feed(c) if 'GR2_LAUNCHER_INPUT_FD' in os.environ else None
    def input_loop():
        import select
        try:
            while c.running:
                if select.select([feed.socket],[],[],.02)[0]:feed.poll()
        except (OSError,RuntimeError) as err:
            c.notice=str(err);c.reset_input();c.running=False
    worker=threading.Thread(target=input_loop,daemon=True) if feed else None
    if worker:worker.start()
    signal.signal(signal.SIGTERM,lambda *_:setattr(c,'running',False))
    capture=[False]
    signal.signal(signal.SIGUSR1,lambda *_:capture.__setitem__(0,True))
    last=time.monotonic();angle=0;report=0
    try:
        while c.running and d.events():
            now=time.monotonic();s=a.status(True)
            angle=(s.rotation*math.tau)%math.tau;last=now
            draw(d,c,s,angle)
            if capture[0]:d.screenshot(root/'screen.ppm');capture[0]=False
            if now-report>1:
                state=dict(position=s.position,velocity=s.velocity,rotation=s.rotation,motor_velocity=s.motor_velocity,seconds=s.seconds,capacity_seconds=s.capacity_seconds,lag_seconds=s.lag_seconds,buffer_bytes=a.policy['buffer_bytes'],total_ram_bytes=a.policy['total_bytes'],boundary=s.boundary,captured=s.captured,played=s.played,xruns=s.xruns,recording=bool(s.recording),playing=bool(s.playing),held=bool(s.held),error=s.error.decode(errors='replace'),source=c.source,contacts=len(c.contacts),values=c.values)
                temp=root/'status.tmp';temp.write_text(json.dumps(state));temp.replace(root/'status.json');report=now
            d.present();time.sleep(.005)
    finally:
        c.running=False
        if worker:worker.join()
        c.reset_input();a.close();d.close()

if __name__=='__main__':main()
