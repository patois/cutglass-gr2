# SPDX-License-Identifier: MIT
import math
import json
import os
from pathlib import Path
import signal
import sys
import time
import threading
import textwrap
from collections import deque
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audio import Audio
from controls import Controls,Feed,TOP,ACTIONS,DEFAULTS,crossfade_gains
from display import Display
from tempo import BeatCounters
from palette import PALETTES
from artwork import DeckArtwork,PhysicalArtwork
from geometry import Geometry,TOP_CENTERS,TABS,SIZE_BUTTONS,FOCUS_BUTTONS,ORIENTATION_BUTTON,CALIBRATE_BUTTON,SIDE_TOP,SIDE_STEP,SIDE_HEIGHT,FOCUS_FRACTIONS,OVERVIEW_CENTER,OVERVIEW_RADIUS,ORIENTATION_LABELS,SETTINGS_ROWS,SOUND_PAGE_BUTTON,SOUND_ROWS

VINYL=(222,137,89);INK=(11,15,18);WHITE=(228,222,204);DIM=(110,122,126);TEAL=(93,211,183)

def circle(d,cx,cy,r,color,start=0,end=2*math.pi):
    n=max(20,int(r*abs(end-start)/4))
    d.line([(cx+r*math.cos(start+(end-start)*i/n),cy+r*math.sin(start+(end-start)*i/n)) for i in range(n+1)],color)

def draw(d,c,s,angle):
    t=PALETTES[c.theme]
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
    v=c.values;d.palette['background']=INK;d.clear();draw_start=time.perf_counter()
    if c.view==0:
        if not hasattr(d,'artwork'):d.artwork=DeckArtwork(d)
        d.artwork.draw(d,angle)
        cx,cy=OVERVIEW_CENTER
        for row,radius in enumerate((488,493,498,503)):
            for i in range(210):
                a=i*math.tau/210+s.platter_rotation*math.tau+(row%2)*math.pi/210
                x,y=cx+radius*math.cos(a),cy+radius*math.sin(a)
                if 79<y<449:d.rect(x-1,y-1,3,2,(211,216,214) if row==1 else (155,161,159))
        a=angle-math.pi/2
        d.line([(cx+125*math.cos(a),cy+125*math.sin(a)),(cx+450*math.cos(a),cy+450*math.sin(a))],(137,137,123))
        circle(d,cx,cy,6,WHITE)
        d.rect(8,376,6,18,(225,38,27) if s.playing else (76,30,27))
    elif c.view==1:
        if not hasattr(d,'physical_artwork') or d.physical_artwork.key!=c.geometry.cache_key:
            if hasattr(d,'physical_artwork'):d.drop_texture(d.physical_artwork.texture)
            d.physical_artwork=PhysicalArtwork(d,c.geometry)
        d.physical_artwork.draw(d,angle,s.platter_rotation*math.tau)
    d.profile['artwork_ms']=(time.perf_counter()-draw_start)*1000
    # Opaque borders keep every performance control in the 1024x600 canvas.
    d.rect(0,0,1024,79,INK)
    labels=['PITCH','SPEED','STARTUP','BRAKE','LEVEL']
    values=[f'{v["pitch"]*100:+.2f}%', '33.33' if v['rpm']<40 else '45.00',f'{v["torque"]:.2f} S',f'{v["brake"]:.2f} S',f'{v["level"]*100:.0f}%']
    for i,(label,value) in enumerate(zip(labels,values)):
        center=TOP_CENTERS[i]
        d.text(center-len(label)*6,13,label,TEAL if c.focus==TOP[i] else DIM,2)
        d.text(center-len(value)*6,43,value,WHITE,2)
        d.rect(i*1024/5+12,72,1024/5-24,2,TEAL if c.focus==TOP[i] else (40,49,51))
    d.rect(0,79,1024,71 if c.view else 33,INK)
    for i,(rect,name) in enumerate(zip(TABS,('OVERVIEW','VINYL / 1:1','SETTINGS'))):
        x,y,w,h=rect;d.rect(x,y,w,h,(40,57,55) if c.view==i else (24,30,33));d.text(x+12,y+8,name,TEAL if c.view==i else DIM,2)
    if c.view==1:
        for rect,size in zip(SIZE_BUTTONS,(7,10,12)):
            x,y,w,h=rect;d.rect(x,y,w,h,(50,47,38) if c.geometry.size==size else (24,30,33));d.text(x+12,y+9,str(size)+' IN',VINYL if c.geometry.size==size else DIM,2)
        for rect,focus in zip(FOCUS_BUTTONS,FOCUS_FRACTIONS):
            x,y,w,h=rect;d.rect(x,y,w,h,(40,57,55) if c.geometry.focus==focus else (24,30,33));d.text(x+8,y+9,focus,TEAL if c.geometry.focus==focus else DIM,2)
        x,y,w,h=ORIENTATION_BUTTON;d.rect(x,y,w,h,(24,30,33));d.text(x+10,y+9,ORIENTATION_LABELS[c.geometry.orientation],TEAL,2)
        x,y,w,h=CALIBRATE_BUTTON;d.rect(x,y,w,h,(24,30,33));d.text(x+12,y+9,'CALIB',DIM,2)
        d.text(16,414,f'{v["mass"]*1000:.0f} G / SLIPMAT {v["slip"]:.3f}',DIM,1)
        d.text(16,427,str(c.geometry.size)+' IN / '+str(c.geometry.diameter)+' MM / '+c.geometry.orientation+' / 1:1',DIM,1)
    if c.view==0:
        d.text(16,427,str(c.geometry.size)+' IN / '+('REAL-DISTANCE TOUCH' if c.geometry.overview_scale else 'DISPLAY-ANGLE TOUCH'),DIM,1)
    if c.view==2:
        d.rect(0,112,1024,337,(20,26,29))
        names=dict(latency='AUDIO BUFFER',theme='COLOR SCHEME',travel='TOUCH TRAVEL',beats='AUTOMATIC BEAT COUNTERS',source='RECORDING INPUT',mix='LIVE / VINYL MIX',scope_time='SCOPE WINDOW',scope_gain='SCOPE AMPLITUDE',input_gain='INPUT GAIN',monitor='LIVE MONITOR',mass='RECORD MASS',slip='SLIPMAT FRICTION')
        x,y,w,h=SOUND_PAGE_BUTTON;d.rect(x,y,w,h,(40,57,55));d.text(x+12,y+10,'GENERAL >' if c.settings_page else 'SOUND >',TEAL,1)
        names['cartridge']='VINYL PICKUP MODEL';names['tracking']='TOUCH TRACKING';names['fader_curve']='CROSSFADER CONTOUR';names['cut_lag']='SHARP CUT LAG'
        for key,(x,y,w,h) in (SOUND_ROWS if c.settings_page else SETTINGS_ROWS):
            value=c.fader_curve if key=='fader_curve' else f'{v[key]:.2f} MM' if key=='cut_lag' else ('STABILIZED' if c.tracking else 'DIRECT') if key=='tracking' else c.cartridge if key=='cartridge' else (f'{c.output_latency_us/1000:g} MS'+(' / REOPEN TO APPLY' if c.output_latency_us!=c.applied_latency_us else '')) if key=='latency' else ('REAL MM' if c.geometry.overview_scale else 'DISPLAY') if key=='travel' else c.theme if key=='theme' else ('ON' if c.beats else 'OFF') if key=='beats' else c.source.upper() if key=='source' else f'{v[key]*100:.0f}% VINYL' if key=='mix' else f'{v[key]/48:.1f} MS' if key=='scope_time' else f'{v[key]:.2f} X' if key=='scope_gain' else f'{v[key]*1000:.0f} G' if key=='mass' else f'{v[key]:.3f}'
            d.rect(x,y,w,h,(37,49,50) if c.focus==key else (26,34,37))
            if h<40:
                d.text(x+14,y+8,names[key]+' / '+value,WHITE,1);continue
            d.text(x+14,y+10,names[key],TEAL if c.focus==key else DIM,1)
            d.text(x+14,y+30,value,WHITE,2)
        if c.settings_page:
            d.text(38,212,'PHONO: VELOCITY PICKUP / DIGITAL: CLEAN PLAYBACK',DIM,1)
            d.text(38,322,'STABILIZED: SENSOR-GRID TRACKING / DIRECT: MEASURED POSITION',DIM,1)
            d.text(38,424,'SHARP: END CUTS / DRAG CUT LAG OR TURN OP / SHIFT FOR FINE',DIM,1)
    d.rect(0,449,1024,31,INK)
    mode='HAND ON VINYL' if s.held else 'MOTOR ON' if s.playing else 'MOTOR OFF'
    d.text(16,458,mode,TEAL,2);d.text(270,458,f'-{s.lag_seconds:.2f} S',WHITE,2);d.text(466,458,f'{s.velocity*100:+.1f}% SPEED',DIM,2)
    d.text(750,449,f'FADER L{(1-v["mix"])*100:.0f}/V{v["mix"]*100:.0f}'+(' PICKUP' if c.pickup else ''),DIM,1)
    d.rect(0,480,1024,120,(13,22,25))
    scope_start=time.perf_counter()
    count=int(v['scope_time']);live_scope,vinyl_scope,wave=c.audio.scopes(count)
    d.profile['waveform_ms']=(time.perf_counter()-scope_start)*1000
    scope_start=time.perf_counter()
    live_blue=t['live'];live_second=t['live_second']
    # The live monitor has its own cool palette and no transport markers.
    d.rect(8,483,496,77,tuple(int(x*.065)+6 for x in live_blue));d.rect(8,483,496,2,live_blue)
    for x in range(16,496,48):d.line([(x,508),(x,548)],(24,40,58))
    d.line([(16,528),(496,528)],(46,66,85))
    for ch,color in ((0,live_blue),(1,live_second)):
        d.scope(c.audio,live_scope,ch,16,528,20*v['scope_gain'],507,548,color)
    d.text(16,488,'LIVE INPUT / '+c.source.upper(),live_blue,1)
    d.text(16,499,f'{count/48:.1f} MS / {v["scope_gain"]:.2f} X / RAM '+str(int(s.seconds)//60)+':'+str(int(s.seconds)%60).zfill(2),DIM,1)
    # The vinyl window scrolls in source time under a stationary center head.
    d.rect(520,483,496,77,tuple(int(x*.065)+6 for x in VINYL));d.rect(520,483,496,2,VINYL)
    left,right=528,1008;center=(left+right)/2;width=right-left
    d.alpha_rect(left,507,center-left,35,TEAL,16)
    for x in range(left,right,48):d.line([(x,507),(x,542)],(39,42,38))
    d.line([(left,525),(right,525)],(61,62,54))
    for ch,color in ((0,VINYL),(1,t['vinyl_second'])):
        d.scope(c.audio,vinyl_scope,ch,left,525,17*v['scope_gain'],507,542,color)
    future=max(left,min(right,center+(wave.written-wave.vinyl_head)/count*width))
    if future<right:d.alpha_rect(future,507,right-future,35,INK,150)
    d.alpha_rect(center-4,507,8,35,TEAL,55)
    d.line([(center,507),(center,555)],TEAL)
    d.line([(center-4,506),(center,510),(center+4,506)],TEAL)
    d.rect(left,548,width,2,(70,67,55));d.rect(center-3,545,6,9,TEAL)
    half_ms=count/96
    d.text(left,552,f'-{half_ms:.1f} MS',DIM,1)
    value=f'+{half_ms:.1f} MS';d.text(right-len(value)*6,552,value,DIM,1)
    d.text(center+7,543,'0',TEAL,1)
    d.text(left,488,'VINYL / FOLLOW / '+c.cartridge,VINYL,1)
    d.text(left,499,f'RECORDED AUDIO / HEAD -{max(0,(wave.written-wave.vinyl_head)/48000):.2f} S',DIM,1)
    if c.beats:
        for (bpm,confidence),x,color in zip(c.beat_values,(406,918),(live_blue,TEAL)):
            d.text(x,488,(f'{bpm:.1f}' if bpm else '--')+' BPM',color if bpm else DIM,1)
    d.profile['scope_draw_ms']=(time.perf_counter()-scope_start)*1000
    message=s.error.decode(errors='replace') or ('EXTREME SCRATCH RATE / AUDIO MUTED' if abs(s.velocity)>64 else 'HISTORY LIMIT / OLDEST AUDIO IS BEING REPLACED' if s.boundary==1 else 'LIVE EDGE / SCRATCH BACK INTO HISTORY' if s.boundary==2 else c.notice)
    # The 100 mm readout sits along the lower edge above the physical fader.
    x0,x1=c.geometry.fader_track;mix=v['mix'];live_gain,vinyl_gain=crossfade_gains(mix,c.fader_curve,v['cut_lag'])
    d.rect(0,561,1024,39,INK)
    live_color=t['live']
    d.text(x0,565,f'A / LIVE {live_gain*100:.0f}%',live_color,1)
    label=f'VINYL {vinyl_gain*100:.0f}% / B';d.text(x1-len(label)*6,565,label,VINYL,1)
    label=f'XFADE {mix*100:.0f}%'+(' / SHARP' if c.fader_curve=='SHARP' else '');d.text((x0+x1)/2-len(label)*3,565,label,WHITE,1)
    d.rect(x0,582,x1-x0,3,(49,57,58))
    d.rect(x0,582,(x1-x0)/2,2,tuple(int(x*.4) for x in live_color));d.rect((x0+x1)/2,582,(x1-x0)/2,2,tuple(int(x*.4) for x in VINYL))
    for i in range(11):
        x=x0+(x1-x0)*i/10;major=i in (0,5,10)
        d.rect(x,576 if major else 579,1,13 if major else 7,DIM)
    for fraction,label in ((0,'0%'),(.5,'50%'),(1,'100%')):
        x=x0+(x1-x0)*fraction;d.text(x-len(label)*3,592,label,DIM,1)
    if c.pickup and c.previous is not None:
        physical=x0+(x1-x0)*c.previous/65535
        d.rect(physical-1,575,2,15,(83,99,104))
    thumb=x0+(x1-x0)*mix
    d.rect(thumb-6,575,13,15,(170,179,174));d.rect(thumb-1,576,2,13,INK)
    side='CLIP' if s.clipping else f'LIMIT {s.reduction_db:.1f} DB' if s.limiting else 'PICKUP' if c.pickup else 'A LIVE / B VINYL'
    d.text(752,565,side,(245,70,53) if s.clipping else DIM,1)
    for i,line in enumerate(textwrap.wrap(message,width=42)[:2]):d.text(752,577+i*11,line,VINYL if s.error else DIM,1)
    focus_value=c.fader_curve if c.focus=='fader_curve' else f'{v[c.focus]:.2f} MM' if c.focus=='cut_lag' else ('STABILIZED' if c.tracking else 'DIRECT') if c.focus=='tracking' else c.cartridge if c.focus=='cartridge' else f'{c.output_latency_us/1000:g} MS' if c.focus=='latency' else ('REAL MM' if c.geometry.overview_scale else 'DISPLAY') if c.focus=='travel' else c.theme if c.focus=='theme' else (str(c.geometry.size)+' IN') if c.focus=='size' else f'{v["mass"]*1000:.0f} G' if c.focus=='mass' else f'{v["slip"]:.3f}' if c.focus=='slip' else ('ON' if c.beats else 'OFF') if c.focus=='beats' else c.source.upper() if c.focus=='source' else f'{v["mix"]*100:.0f}% VINYL' if c.focus=='mix' else f'{v["scope_time"]/48:.1f} MS' if c.focus=='scope_time' else f'{v["scope_gain"]:.2f} X' if c.focus=='scope_gain' else ''
    d.text(750,459,('OP / '+c.focus.upper().replace('_',' ')+' '+focus_value)[:42],DIM,1)
    if c.calibrating:
        g=c.geometry
        d.rect(12,112,706,331,(20,29,32));d.text(32,126,'CHECK THE LIT DISPLAY WITH A RULER',WHITE,2)
        d.text(32,153,'50 MM',VINYL,1)
        d.line([(32,184),(32+50*g.px,184)],VINYL)
        for mm in range(0,51,5):d.line([(32+mm*g.px,178),(32+mm*g.px,190)],VINYL)
        for key,y in (('width_mm',210),('height_mm',280)):
            active=c.focus==key;d.rect(96,y,210,48,(40,57,55) if active else (24,30,33))
            d.text(108,y+8,'WIDTH' if key=='width_mm' else 'HEIGHT',TEAL if active else DIM,1)
            d.text(108,y+25,f'{getattr(g,key):.2f} MM',WHITE,2)
            for x,word in ((326,'-'),(420,'+')):d.rect(x,y,80,48,(24,30,33));d.text(x+28,y+16,word,WHITE,2)
        d.rect(548,280,140,48,(40,57,55));d.text(568,296,'DONE',TEAL,2)
        d.line([(58,204),(58,204+20*g.py)],VINYL)
        for mm in range(0,21,5):d.line([(52,204+mm*g.py),(64,204+mm*g.py)],VINYL)
        d.text(80,400,'VERTICAL: 20 MM',VINYL,1)
        d.text(96,358,'TOUCH WIDTH/HEIGHT / OP EDITS 0.1 MM',DIM,1)
        d.text(96,380,'OP PUSH OR PRESET: DONE',DIM,1)
    # A held touch gets immediate feedback; actions still commit on release
    # inside their hit region, so sliding away or cancelling remains safe.
    for contact in tuple(c.contacts.values()):
        if contact[0]=='ui' and contact[3]:
            x,y,w,h=contact[2]
            d.line([(x,y),(x+w-1,y),(x+w-1,y+h-1),(x,y+h-1),(x,y)],TEAL)
            d.rect(x,y,w,2,TEAL)
    if c.help:
        d.rect(80,94,866,345,(20,29,32))
        for i,line in enumerate(['CUTGLASS / PANEL MAP','TOP: PITCH  RPM  STARTUP  BRAKE  LEVEL','RIGHT PAIRS: INPUT/MONITOR  MASS/SLIPMAT','             LEVEL/CUT  SCOPE GAIN/TIME','FADER: LIVE INPUT <-> VINYL CROSSFADE','OP: FOCUSED VALUE   PUSH: QUARTZ LOCK','PLAY: MOTOR / SHIFT+PLAY: LIVE / REC:CUE','PRESET: CUE   MENU: SETTINGS / SHIFT:SAVE','WIN: VIEW TABS / SHIFT: FINE / TOUCH CLOSE']):
            d.text(104,116+i*33,line,WHITE if i else VINYL,2)

def main():
    root=Path(os.environ.get('GR2_APP_ROOT',Path.home()/'.local/share/cutglass-gr2'))/'data';root.mkdir(parents=True,exist_ok=True)
    try:preferences=json.loads((root/'geometry.json').read_text())
    except (OSError,ValueError):preferences={}
    if not isinstance(preferences,dict):preferences={}
    try:g=Geometry(**preferences.get('geometry',{}))
    except (ValueError,TypeError):g=Geometry()
    source=preferences.get('source','analog')
    a=Audio(source if source in ('analog','usb') else 'analog',preferences.get('output_latency_us'));d=Display();d.audio=a;c=None
    def action(name):
        try:
            if name=='input':
                c.source='usb' if c.source=='analog' else 'analog';a.switch(c.source);c.notice='INPUT / '+c.source.upper();action('geometry')
            elif name=='geometry':c.preferences_dirty=True
            elif name=='save':a.save(root/'capture.wav');c.notice='RECENT AUDIO SAVED / CAPTURE CONTINUES'
        except (OSError,ValueError) as err:c.notice=str(err).upper()[:80]
    def save_preferences():
        c.preferences_dirty=False
        value=dict(fader_curve=c.fader_curve,tracking=c.tracking,cartridge=c.cartridge,settings_page=c.settings_page,output_latency_us=c.output_latency_us,theme=c.theme,mix_schema=1,source=c.source,beats=c.beats,fader_mode=c.fader_mode,values=dict(c.values),geometry=dict(c.geometry.__dict__),view=c.view)
        try:
            temporary=root/'geometry.tmp';temporary.write_text(json.dumps(value));temporary.replace(root/'geometry.json')
        except OSError as err:c.preferences_dirty=True;c.notice=str(err).upper()[:80]
    c=Controls(a,action,g);c.source=a.source;c.apply_record_model();c.view=preferences.get('view',0) if preferences.get('view',0) in (0,1,2) else 0
    c.restore(preferences)
    c.focus='pitch';c.beat_values=((None,0),(None,0));beats=BeatCounters(a,lambda:c.beats)
    # Prepare the two current cameras before accepting performance gestures,
    # keeping their first tab switch out of the steady rendering path.
    d.artwork=DeckArtwork(d);d.physical_artwork=PhysicalArtwork(d,g)
    feed=Feed(c) if 'GR2_LAUNCHER_INPUT_FD' in os.environ else None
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
    last=time.monotonic();angle=0;report=0;frames=deque(maxlen=240);previous_present=None
    try:
        while c.running and d.events():
            frame_start=time.perf_counter();now=time.monotonic();s=a.status()
            angle=(s.rotation*math.tau)%math.tau;last=now
            c.beat_values=beats.values
            draw(d,c,s,angle)
            draw_finished=time.perf_counter()
            if capture[0]:d.screenshot(root/'screen.ppm');capture[0]=False
            if diagnostic[0] and (diagnostic_worker is None or not diagnostic_worker.is_alive()):
                diagnostic[0]=False;diagnostic_worker=threading.Thread(target=save_diagnostics,daemon=True);diagnostic_worker.start()
            if now-report>1:
                if c.preferences_dirty:save_preferences()
                rendering=dict(d.renderer_info,stages=dict(d.profile))
                if frames:
                    intervals=sorted(item[0] for item in frames)
                    rendering.update(fps=len(frames)/sum(intervals),p95_frame_ms=intervals[int((len(intervals)-1)*.95)]*1000,max_frame_ms=max(intervals)*1000,mean_draw_ms=sum(item[1] for item in frames)/len(frames)*1000,mean_present_ms=sum(item[2] for item in frames)/len(frames)*1000)
                io=dict(output=dict(buffer_frames=s.output_buffer_frames,period_frames=s.output_period_frames,delay_frames=s.output_delay_frames,avail_frames=s.output_avail_frames,delay_valid=bool(s.output_delay_valid),geometry_valid=s.output_buffer_frames>0 and s.output_period_frames>0,requested_buffer_us=s.output_latency_us),capture=dict(buffer_frames=s.capture_buffer_frames,period_frames=s.capture_period_frames,delay_frames=s.capture_delay_frames,avail_frames=s.capture_avail_frames,delay_valid=bool(s.capture_delay_valid),geometry_valid=s.capture_buffer_frames>0 and s.capture_period_frames>0))
                state=dict(crossfader=dict(curve='SHARP' if s.fader_curve else 'BLEND',cut_lag_mm=s.fader_lag,live_gain=s.fader_live,vinyl_gain=s.fader_vinyl),touch_tracking=dict(enabled=bool(s.tracking_enabled),active=bool(s.tracking_active),sigma_frames=s.touch_sigma,quantum=c.touch_quantum,nodes=s.tracked_nodes,replans=s.tracking_replans,failures=s.tracking_failures),trajectory=dict(flat_holds=s.flat_holds,terminal_brakes=s.terminal_brakes,replans=s.trajectory_replans,resumes=s.trajectory_resumes),phono_wet=s.phono_wet,cartridge=c.cartridge,settings_page=c.settings_page,hand_release=c.last_release,output_latency_us=c.output_latency_us,audio_io=io,touch_precision=c.precise_touch,theme=c.theme,reduction_db=s.reduction_db,limited=s.limited,limiting=bool(s.limiting),clipped=s.clipped,clipping=bool(s.clipping),live_lag_seconds=s.live_lag_seconds,live_rate=s.live_rate,mix_actual=s.mix,rendering=rendering,beats_enabled=c.beats,beat_values=c.beat_values,fader_mode=c.fader_mode,position=s.position,velocity=s.velocity,rotation=s.rotation,motor_velocity=s.motor_velocity,seconds=s.seconds,capacity_seconds=s.capacity_seconds,lag_seconds=s.lag_seconds,buffer_bytes=a.policy['buffer_bytes'],total_ram_bytes=a.policy['total_bytes'],boundary=s.boundary,captured=s.captured,played=s.played,xruns=s.xruns,recording=bool(s.recording),playing=bool(s.playing),held=bool(s.held),error=s.error.decode(errors='replace'),diagnostic_path=last_diagnostic[0],source=c.source,view=c.view,geometry=dict(width_mm=c.geometry.width_mm,height_mm=c.geometry.height_mm,size=c.geometry.size,focus=c.geometry.focus,orientation=c.geometry.orientation,overview_scale=c.geometry.overview_scale),contacts=len(c.contacts),values=c.values)
                temp=root/'status.tmp';temp.write_text(json.dumps(state));temp.replace(root/'status.json');report=now
            present_start=time.perf_counter();d.present();present_done=time.perf_counter()
            if previous_present is not None:frames.append((present_done-previous_present,draw_finished-frame_start,present_done-present_start))
            previous_present=present_done
            if not d.renderer_info['flags']&4:
                time.sleep(max(0,1/60-(time.perf_counter()-frame_start)))
    finally:
        c.running=False
        if worker:worker.join()
        if diagnostic_worker:diagnostic_worker.join()
        beats.close()
        if c.preferences_dirty:save_preferences()
        c.reset_input();a.close();d.close()

if __name__=='__main__':main()
