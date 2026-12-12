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
from artwork import DeckArtwork,PhysicalArtwork
from geometry import Geometry,TOP_CENTERS,TABS,SIZE_BUTTONS,FOCUS_BUTTONS,ORIENTATION_BUTTON,CALIBRATE_BUTTON,SIDE_TOP,SIDE_STEP,SIDE_HEIGHT,FOCUS_FRACTIONS

COPPER=(222,137,89);INK=(11,15,18);WHITE=(228,222,204);DIM=(110,122,126);TEAL=(93,211,183)

def circle(d,cx,cy,r,color,start=0,end=2*math.pi):
    n=max(20,int(r*abs(end-start)/4))
    d.line([(cx+r*math.cos(start+(end-start)*i/n),cy+r*math.sin(start+(end-start)*i/n)) for i in range(n+1)],color)

def draw(d,c,s,angle):
    v=c.values;d.clear()
    if c.view==0:
        if not hasattr(d,'artwork'):d.artwork=DeckArtwork(d)
        d.artwork.draw(d,angle)
        for i in range(90):
            a=i*math.tau/90+angle
            d.line([(320+349*math.cos(a),325+349*math.sin(a)),(320+358*math.cos(a),325+358*math.sin(a))],WHITE if i%3==0 else DIM)
        a=angle-math.pi/2
        d.line([(320+115*math.cos(a),325+115*math.sin(a)),(320+330*math.cos(a),325+330*math.sin(a))],(75,81,79))
        d.line([(320+115*math.cos(a+.008),325+115*math.sin(a+.008)),(320+330*math.cos(a+.008),325+330*math.sin(a+.008))],(10,12,14))
        circle(d,320,325,7,WHITE)
        # Tone arm, stylus and illuminated fixed strobe marker.
        d.line([(704,98),(692,221),(601,350),(579,355)],(164,172,168))
        d.line([(710,98),(698,225),(608,357),(582,362)],(73,83,84))
        d.rect(568,350,28,12,COPPER);d.rect(673,313,20,5,TEAL)
    else:
        if not hasattr(d,'physical_artwork') or d.physical_artwork.key!=c.geometry.cache_key:
            if hasattr(d,'physical_artwork'):d.drop_texture(d.physical_artwork.texture)
            d.physical_artwork=PhysicalArtwork(d,c.geometry)
        d.physical_artwork.draw(d,angle)
    # Opaque borders keep every performance control in the 1024x600 canvas.
    d.rect(0,0,1024,79,INK)
    labels=['PITCH','SPEED','STARTUP','BRAKE','LEVEL']
    values=[f'{v["pitch"]*100:+.2f}%', '33.33' if v['rpm']<40 else '45.00',f'{v["torque"]:.2f} S',f'{v["brake"]:.2f} S',f'{v["level"]*100:.0f}%']
    for i,(label,value) in enumerate(zip(labels,values)):
        center=TOP_CENTERS[i]
        d.text(center-len(label)*6,13,label,TEAL if c.focus==TOP[i] else DIM,2)
        d.text(center-len(value)*6,43,value,WHITE,2)
        d.rect(i*1024/5+12,72,1024/5-24,2,TEAL if c.focus==TOP[i] else (40,49,51))
    d.rect(730,79,294,401,INK);d.text(752,86,'CUTGLASS',COPPER,2)
    d.rect(0,79,730,71 if c.view else 33,INK)
    for i,(rect,name) in enumerate(zip(TABS,('OVERVIEW','VINYL / 1:1'))):
        x,y,w,h=rect;d.rect(x,y,w,h,(40,57,55) if c.view==i else (24,30,33));d.text(x+12,y+8,name,TEAL if c.view==i else DIM,2)
    if c.view:
        for rect,size in zip(SIZE_BUTTONS,(7,10,12)):
            x,y,w,h=rect;d.rect(x,y,w,h,(50,47,38) if c.geometry.size==size else (24,30,33));d.text(x+12,y+9,str(size)+' IN',COPPER if c.geometry.size==size else DIM,2)
        for rect,focus in zip(FOCUS_BUTTONS,FOCUS_FRACTIONS):
            x,y,w,h=rect;d.rect(x,y,w,h,(40,57,55) if c.geometry.focus==focus else (24,30,33));d.text(x+8,y+9,focus,TEAL if c.geometry.focus==focus else DIM,2)
        x,y,w,h=ORIENTATION_BUTTON;d.rect(x,y,w,h,(24,30,33));d.text(x+10,y+9,'VERT' if c.geometry.orientation=='VERTICAL' else 'HORZ',TEAL,2)
        x,y,w,h=CALIBRATE_BUTTON;d.rect(x,y,w,h,(24,30,33));d.text(x+12,y+9,'CALIB',DIM,2)
        d.text(16,414,f'{v["mass"]*1000:.0f} G / SLIPMAT {v["slip"]:.3f}',DIM,1)
        d.text(16,427,str(c.geometry.size)+' IN / '+str(c.geometry.diameter)+' MM / '+c.geometry.orientation+' / 1:1',DIM,1)
    for i,name in enumerate(ACTIONS):
        y=SIDE_TOP+i*SIDE_STEP
        active=(i==0 and s.playing) or (i==1 and s.cue_valid) or (i==2 and v['rpm']<40) or (i==3 and v['rpm']>40) or (i==4 and not v['pitch']) or (i==6 and s.lag_seconds<.1)
        d.rect(746,y,264,SIDE_HEIGHT,(40,57,55) if active else (24,30,33));d.rect(746,y,3,SIDE_HEIGHT,TEAL if active else DIM)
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
        points=[(16+i,max(503,min(570,539-history[(4096-count+int(i/992*(count-1)))*2+ch]/32768*30*v['scope_gain']))) for i in range(993)]
        d.line(points,color)
    d.text(16,486,'LIVE INPUT / '+c.source.upper()+' / RAM '+str(int(s.seconds)//60)+':'+str(int(s.seconds)%60).zfill(2)+' OF '+str(int(s.capacity_seconds)//60)+' MIN',DIM,1)
    message=s.error.decode(errors='replace') or ('EXTREME SCRATCH RATE / AUDIO MUTED' if abs(s.velocity)>64 else 'HISTORY LIMIT / OLDEST AUDIO IS BEING REPLACED' if s.boundary==1 else 'LIVE EDGE / SCRATCH BACK INTO HISTORY' if s.boundary==2 else c.notice)
    d.text(16,582,message[:80],COPPER if s.error else DIM,1)
    focus_value=(str(c.geometry.size)+' IN') if c.focus=='size' else f'{v["mass"]*1000:.0f} G' if c.focus=='mass' else f'{v["slip"]:.3f}' if c.focus=='slip' else ''
    d.text(747,459,('OP / '+c.focus.upper()+' '+focus_value)[:42],DIM,1)
    if c.calibrating:
        g=c.geometry
        d.rect(12,112,706,331,(20,29,32));d.text(32,126,'CHECK THE LIT DISPLAY WITH A RULER',WHITE,2)
        d.text(32,153,'50 MM',COPPER,1)
        d.line([(32,184),(32+50*g.px,184)],COPPER)
        for mm in range(0,51,5):d.line([(32+mm*g.px,178),(32+mm*g.px,190)],COPPER)
        for key,y in (('width_mm',210),('height_mm',280)):
            active=c.focus==key;d.rect(96,y,210,48,(40,57,55) if active else (24,30,33))
            d.text(108,y+8,'WIDTH' if key=='width_mm' else 'HEIGHT',TEAL if active else DIM,1)
            d.text(108,y+25,f'{getattr(g,key):.2f} MM',WHITE,2)
            for x,word in ((326,'-'),(420,'+')):d.rect(x,y,80,48,(24,30,33));d.text(x+28,y+16,word,WHITE,2)
        d.rect(548,280,140,48,(40,57,55));d.text(568,296,'DONE',TEAL,2)
        d.line([(58,204),(58,204+20*g.py)],COPPER)
        for mm in range(0,21,5):d.line([(52,204+mm*g.py),(64,204+mm*g.py)],COPPER)
        d.text(80,400,'VERTICAL: 20 MM',COPPER,1)
        d.text(96,358,'TOUCH WIDTH/HEIGHT / OP EDITS 0.1 MM',DIM,1)
        d.text(96,380,'OP PUSH OR PRESET: DONE',DIM,1)
    if c.help:
        d.rect(80,94,866,345,(20,29,32))
        for i,line in enumerate(['CUTGLASS / PANEL MAP','TOP: PITCH  RPM  STARTUP  BRAKE  LEVEL','RIGHT PAIRS: INPUT/MONITOR  MASS/SLIPMAT','             LEVEL/CUT  SCOPE GAIN/TIME','FADER: PITCH +/-8% WITH PICKUP','OP: FOCUSED VALUE   PUSH: QUARTZ LOCK','PLAY: START/STOP   REC: SET CUE','PRESET: RECALL CUE   MENU: SAVE LAST 30 S','WIN: VIEW TAB / SHIFT: FINE / TOUCH CLOSE']):
            d.text(104,116+i*33,line,WHITE if i else COPPER,2)

def main():
    root=Path(os.environ.get('GR2_APP_ROOT',Path.home()/'.local/share/cutglass-gr2'))/'data';root.mkdir(parents=True,exist_ok=True)
    try:preferences=json.loads((root/'geometry.json').read_text())
    except (OSError,ValueError):preferences={}
    if not isinstance(preferences,dict):preferences={}
    try:g=Geometry(**preferences.get('geometry',{}))
    except (ValueError,TypeError):g=Geometry()
    source=preferences.get('source','analog')
    a=Audio(source if source in ('analog','usb') else 'analog');d=Display();c=None
    def action(name):
        try:
            if name=='input':
                c.source='usb' if c.source=='analog' else 'analog';a.switch(c.source);c.notice='INPUT / '+c.source.upper();action('geometry')
            elif name=='geometry':
                value=dict(source=c.source,geometry=dict(width_mm=c.geometry.width_mm,height_mm=c.geometry.height_mm,size=c.geometry.size,focus=c.geometry.focus,orientation=c.geometry.orientation),view=c.view)
                temporary=root/'geometry.tmp';temporary.write_text(json.dumps(value));temporary.replace(root/'geometry.json')
            elif name=='save':a.save(root/'capture.wav');c.notice='RECENT AUDIO SAVED / CAPTURE CONTINUES'
        except (OSError,ValueError) as err:c.notice=str(err).upper()[:80]
    c=Controls(a,action,g);c.source=a.source;c.apply_record_model();c.view=preferences.get('view',0) if preferences.get('view',0) in (0,1) else 0;feed=Feed(c) if 'GR2_LAUNCHER_INPUT_FD' in os.environ else None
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
    capture=[False];diagnostic=[False];diagnostic_worker=None;last_diagnostic=['']
    signal.signal(signal.SIGUSR1,lambda *_:capture.__setitem__(0,True))
    signal.signal(signal.SIGUSR2,lambda *_:diagnostic.__setitem__(0,True))
    def save_diagnostics():
        try:
            directory=Path('/tmp/cutglass-diagnostics')/str(time.monotonic_ns())
            meta=a.diagnostics(directory);meta.update(geometry=dict(c.geometry.__dict__),view=c.view,source=c.source,values=dict(c.values),input_events=list(c.input_trace))
            (directory/'metadata.json').write_text(json.dumps(meta));last_diagnostic[0]=str(directory)
        except (OSError,ValueError) as err:last_diagnostic[0]='ERROR: '+str(err)
    last=time.monotonic();angle=0;report=0
    try:
        while c.running and d.events():
            now=time.monotonic();s=a.status(True)
            angle=(s.rotation*math.tau)%math.tau;last=now
            draw(d,c,s,angle)
            if capture[0]:d.screenshot(root/'screen.ppm');capture[0]=False
            if diagnostic[0] and (diagnostic_worker is None or not diagnostic_worker.is_alive()):
                diagnostic[0]=False;diagnostic_worker=threading.Thread(target=save_diagnostics,daemon=True);diagnostic_worker.start()
            if now-report>1:
                state=dict(position=s.position,velocity=s.velocity,rotation=s.rotation,motor_velocity=s.motor_velocity,seconds=s.seconds,capacity_seconds=s.capacity_seconds,lag_seconds=s.lag_seconds,buffer_bytes=a.policy['buffer_bytes'],total_ram_bytes=a.policy['total_bytes'],boundary=s.boundary,captured=s.captured,played=s.played,xruns=s.xruns,recording=bool(s.recording),playing=bool(s.playing),held=bool(s.held),error=s.error.decode(errors='replace'),diagnostic_path=last_diagnostic[0],source=c.source,view=c.view,geometry=dict(width_mm=c.geometry.width_mm,height_mm=c.geometry.height_mm,size=c.geometry.size,focus=c.geometry.focus,orientation=c.geometry.orientation),contacts=len(c.contacts),values=c.values)
                temp=root/'status.tmp';temp.write_text(json.dumps(state));temp.replace(root/'status.json');report=now
            d.present();time.sleep(.005)
    finally:
        c.running=False
        if worker:worker.join()
        if diagnostic_worker:diagnostic_worker.join()
        c.reset_input();a.close();d.close()

if __name__=='__main__':main()
