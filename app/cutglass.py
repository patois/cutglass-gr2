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
from file_deck import FileDeck,NativeFileSource
from file_browser import FileBrowser,draw_browser
from controls import Controls,Feed,TOP,ACTIONS,DEFAULTS,crossfade_gains
from display import Display
from tempo import BeatCounters
from palette import PALETTES
from settings_ui import draw_settings,draw_encoder_popup,value as parameter_value,NAMES
from artwork import PhysicalArtwork
from geometry import Geometry,TOP_CENTERS,SIZE_BUTTONS,FOCUS_BUTTONS,ORIENTATION_BUTTON,CALIBRATE_BUTTON,CAMERA_RESET_BUTTON,SIDE_TOP,SIDE_STEP,SIDE_HEIGHT,FOCUS_FRACTIONS,OVERVIEW_CENTER,OVERVIEW_RADIUS,ORIENTATION_LABELS,TOP_HEIGHT,OVERVIEW_TOP,VINYL_TOP,SETTINGS_TABS,SETTINGS_PAGES,settings_rows,monitor_rects,performance_bottom,physical_control_rect

VINYL=(222,137,89);INK=(11,15,18);WHITE=(228,222,204);DIM=(110,122,126);TEAL=(93,211,183)

def circle(d,cx,cy,r,color,start=0,end=2*math.pi):
    n=max(20,int(r*abs(end-start)/4))
    d.line([(cx+r*math.cos(start+(end-start)*i/n),cy+r*math.sin(start+(end-start)*i/n)) for i in range(n+1)],color)

def draw(d,c,s,angle):
    t=PALETTES[c.theme]
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
    content_left,content_right=c.content_bounds
    legend_left=content_right-274
    v=c.values;d.palette['background']=INK;d.clear();draw_start=time.perf_counter()
    if c.view==3 and c.browser:
        d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        draw_browser(d,c.browser,t);draw_overlays(d,c,t);return
    if c.view==2:
        d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        draw_settings(d,c,t);draw_overlays(d,c,t);return
    if not hasattr(d,'physical_artwork') or d.physical_artwork.key!=c.geometry.size:
        if hasattr(d,'physical_artwork'):d.drop_texture(d.physical_artwork.texture)
        d.physical_artwork=PhysicalArtwork(d,c.geometry)
    camera=Geometry(**c.geometry.__dict__)
    d.physical_artwork.draw(d,camera,angle,s.platter_rotation*math.tau,performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar),overview=True)
    d.profile['artwork_ms']=(time.perf_counter()-draw_start)*1000
    # Opaque borders keep every performance control in the 1024x600 canvas.
    d.rect(0,0,1024,TOP_HEIGHT,INK)
    d.rect(0,TOP_HEIGHT,1024,OVERVIEW_TOP-TOP_HEIGHT,INK)
    x,y,w,h=physical_control_rect(CAMERA_RESET_BUTTON,c.monitor_layout);d.rect(x,y,w,h,(24,30,33));d.text(x+10,y+9,'RESET',DIM,2)
    d.profile.update(waveform_ms=0,scope_draw_ms=0)
    if v['scope_opacity']>0:
        with d.opacity(v['scope_opacity']):draw_readouts(d,c,s,t)
    labels=['PCH','SPD','STP','BRK','LVL']
    values=[f'{v["pitch"]*100:+.2f}%', '33.33' if v['rpm']<40 else '45.00',f'{v["torque"]:.2f}S',f'{v["brake"]:.2f}S',f'{v["level"]*100:.0f}%']
    for i,(label,value) in enumerate(zip(labels,values)):
        text=label+' '+value;left=TOP_CENTERS[i]-len(text)*6
        d.text(left,9,label,TEAL if c.focus==TOP[i] else DIM,2)
        d.text(left+48,9,value,WHITE,2)
        d.rect(i*1024/5+12,29,1024/5-24,2,TEAL if c.focus==TOP[i] else (40,49,51))
    draw_overlays(d,c,t)

def draw_readouts(d,c,s,t):
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
    v=c.values;content_left,content_right=c.content_bounds;legend_left=content_right-274
    d.text(content_left+16,427,str(c.geometry.size)+' IN / '+f'{c.zoom_value*100:.0f}%'+(' / LIFE SIZE' if math.isclose(c.zoom_value,1,abs_tol=1e-9) else '')+' / '+('REAL MM' if c.geometry.overview_scale else 'PIXEL ANGLE'),DIM,1)
    if c.view!=2:
        status_y=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
        if c.transport_bar:
            d.rect(content_left,status_y,content_right-content_left,31,INK)
            mode='HAND ON VINYL' if s.held else 'MOTOR ON' if s.playing else 'MOTOR OFF'
            clock=(f'FILE {c.file_info["position"]/48000:.1f}S' if c.file_info['mode'] else f'-{s.lag_seconds:.2f} S')
            d.text(content_left+16,status_y+9,mode,TEAL,2);d.text(content_left+270,status_y+9,clock,WHITE,2);d.text(content_left+466,status_y+9,f'{s.velocity*100:+.1f}% SPEED',DIM,2)
            d.text(legend_left,status_y,f'FADER L{(1-v["mix"])*100:.0f}/V{v["mix"]*100:.0f}'+(' PICKUP' if c.pickup else ''),DIM,1)
        rects=monitor_rects(c.monitor_layout,c.fader_bar,c.transport_bar)
        d.profile['waveform_ms']=0;d.profile['scope_draw_ms']=0
        if rects and v['scope_opacity']>0:
            scope_start=time.perf_counter();count=int(v['scope_time'])
            vertical=c.monitor_layout.startswith('VERTICAL')
            columns=rects[0][3]-96 if vertical else rects[0][2]-16
            live_scope,vinyl_scope,wave=c.audio.scopes(count,columns)
            d.profile['waveform_ms']=(time.perf_counter()-scope_start)*1000
            scope_start=time.perf_counter()
            for i,((x,y,w,h),peaks,color,second) in enumerate(zip(rects,(live_scope,vinyl_scope),(t['live'],VINYL),(t['live_second'],t['vinyl_second']))):
                if vertical:
                    left,right=x+4,x+w-4;center=(left+right)//2;top=y+64;bottom=y+h-32;head=(top+bottom)//2
                    d.rect(x,y,w,h,tuple(int(a*.065)+6 for a in color));d.rect(x,y,w,2,color)
                    for yy in range(top,bottom,48):d.line([(left,yy),(right,yy)],(24,40,48))
                    d.line([(center,top),(center,bottom)],(46,57,62))
                    if i:d.alpha_rect(left,top,right-left,head-top,TEAL,16)
                    for ch,ink in ((0,color),(1,second)):
                        d.scope(c.audio,peaks,ch,top,center,(right-left)*.48*v['scope_gain'],left,right,ink,vertical=True)
                    d.text(left,y+37,'LIVE' if i==0 else 'VINYL',color,1)
                    d.text(left,y+49,c.source.upper() if i==0 else c.cartridge,DIM,1)
                    if i:
                        future=max(top,min(bottom,head+((c.file_info['end'] if c.file_info['mode'] else wave.written)-wave.vinyl_head)/count*(bottom-top)))
                        if future<bottom:d.alpha_rect(left,future,right-left,bottom-future,INK,150)
                        d.alpha_rect(left,head-3,right-left,6,TEAL,55);d.line([(left,head),(right,head)],TEAL)
                        d.text(left+2,head+5,'0',TEAL,1)
                    d.text(left,bottom+3,f'{count/48:.1f}MS',DIM,1)
                    d.text(left,bottom+13,f'{v["scope_gain"]:.2f}X',DIM,1)
                    if c.beats:
                        bpm=c.beat_values[i][0];d.text(left,y+h-9,(f'{bpm:.1f}' if bpm else '--')+' BPM',color if bpm else DIM,1)
                    continue
                left,right=x+8,x+w-8;center=(left+right)/2;top=y+24;bottom=y+h-18;baseline=(top+bottom)//2
                d.rect(x,y,w,h,tuple(int(a*.065)+6 for a in color));d.rect(x,y,w,2,color)
                for xx in range(left,right,48):d.line([(xx,top),(xx,bottom)],(24,40,48))
                d.line([(left,baseline),(right,baseline)],(46,57,62))
                if i:d.alpha_rect(left,top,center-left,bottom-top,TEAL,16)
                for ch,ink in ((0,color),(1,second)):
                    d.scope(c.audio,peaks,ch,left,baseline,(bottom-top)*.48*v['scope_gain'],top,bottom,ink)
                d.text(left,y+5,('LIVE / '+c.source.upper()) if i==0 else 'VINYL / '+c.cartridge,color,1)
                d.text(left,y+16,f'{count/48:.1f} MS / {v["scope_gain"]:.2f} X',DIM,1)
                if i:
                    future=max(left,min(right,center+((c.file_info['end'] if c.file_info['mode'] else wave.written)-wave.vinyl_head)/count*(right-left)))
                    if future<right:d.alpha_rect(future,top,right-future,bottom-top,INK,150)
                    d.alpha_rect(center-3,top,6,bottom-top,TEAL,55);d.line([(center,top),(center,bottom+10)],TEAL)
                    d.rect(left,bottom+6,right-left,2,(70,67,55));d.rect(center-3,bottom+3,6,9,TEAL)
                    d.text(left,y+h-8,f'-{count/96:.1f} MS',DIM,1)
                    label=f'+{count/96:.1f} MS';d.text(right-len(label)*6,y+h-8,label,DIM,1)
                else:d.text(left,y+h-8,'LIVE INPUT',DIM,1)
                if c.beats:
                    bpm=c.beat_values[i][0];label=(f'{bpm:.1f}' if bpm else '--')+' BPM'
                    d.text(right-len(label)*6,y+5,label,color if bpm else DIM,1)
            d.profile['scope_draw_ms']=(time.perf_counter()-scope_start)*1000
    message=s.error.decode(errors='replace') or ('EXTREME SCRATCH RATE / AUDIO MUTED' if abs(s.velocity)>64 else 'HISTORY LIMIT / OLDEST AUDIO IS BEING REPLACED' if s.boundary==1 else 'LIVE EDGE / SCRATCH BACK INTO HISTORY' if s.boundary==2 else c.notice)
    # The 100 mm readout sits along the lower edge above the physical fader.
    x0,x1=c.fader_track;mix=v['mix'];live_gain,vinyl_gain=crossfade_gains(mix,c.fader_curve,v['cut_lag'])
    if not s.error and (c.file_info['mode'] or c.file_info['loading']):
        info=c.file_info
        message=info['error'] or ('LOADING FILE WINDOW / LIVE CAPTURE CONTINUES' if info['loading'] else 'START OF VIRTUAL RECORD' if s.boundary==1 else 'END OF VIRTUAL RECORD' if s.boundary==2 else f'FILE {info["current"]+1}/{len(info["names"])} '+(info['names'][info['current']] if info['names'] else ''))
    if c.fader_bar:
        d.rect(content_left,561,content_right-content_left,39,INK)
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
        side_left=max(x1+16,legend_left);side_chars=max(1,int((content_right-side_left-8)//6))
        d.text(side_left,565,side[:side_chars],(245,70,53) if s.clipping else DIM,1)
        for i,line in enumerate(textwrap.wrap(message,width=side_chars)[:2]):d.text(side_left,577+i*11,line,VINYL if s.error else DIM,1)
    focus_value=parameter_value(c,c.focus) if c.focus in NAMES else ''
    if c.view in (0,1) and c.transport_bar:
        info=c.file_info
        legend=(f'OP TRACK {info["selected"]+1}/{len(info["names"])} / PUSH TO CUE' if info['mode'] else 'OP / '+c.focus.upper().replace('_',' ')+' '+focus_value)
        d.text(legend_left,performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)+10,legend[:42],DIM,1)

def draw_overlays(d,c,t):
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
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
        for i,line in enumerate(['CUTGLASS / PANEL MAP','TOP: PITCH  RPM  STARTUP  BRAKE  LEVEL','RIGHT PAIRS: INPUT/MONITOR  PAN X/PAN Y','          OPACITY/ZOOM  SCOPE GAIN/TIME','FADER: LIVE INPUT <-> VINYL CROSSFADE','OP: VALUE / FILE TRACK; PUSH: QUARTZ/CUE','PLAY: MOTOR / SHIFT+PLAY: LIVE / REC:CUE','PRESET: CUE / SHIFT: FILES; MENU:SETTINGS','WIN: RESET VIEW / MAC: SETTINGS','SHIFT+MAC: HELP / SHIFT: FINE / TOUCH CLOSE']):
            d.text(104,116+i*33,line,WHITE if i else VINYL,2)
    if c.view==0 and c.file_info['phase']=='LOADING':
        left,right=c.content_bounds;done,total=c.file_info.get('progress',(0,0))
        d.alpha_rect(right-242,78,228,27,INK,200);d.text(right-230,88,f'LOADING FILES {done}/{total}',TEAL,1)
    draw_encoder_popup(d,c,t)

def main():
    root=Path(os.environ.get('GR2_APP_ROOT',Path.home()/'.local/share/cutglass-gr2'))/'data';root.mkdir(parents=True,exist_ok=True)
    try:preferences=json.loads((root/'geometry.json').read_text())
    except (OSError,ValueError):preferences={}
    if not isinstance(preferences,dict):preferences={}
    try:g=Geometry(**preferences.get('geometry',{}))
    except (ValueError,TypeError):g=Geometry()
    source=preferences.get('source','analog')
    paths=preferences.get('playlist_paths',[])
    paths=paths if isinstance(paths,list) and all(isinstance(p,str) for p in paths) else []
    file_pending=preferences.get('vinyl_source')=='FILE' and bool(paths)
    a=Audio(source if source in ('analog','usb') else 'analog',preferences.get('output_latency_us'),file_pending=file_pending)
    d=Display();d.audio=a;c=None;files=FileDeck(NativeFileSource(a));browser=FileBrowser((preferences.get('browser_path') if isinstance(preferences.get('browser_path'),str) else None) or (Path(paths[0]).parent if paths else None))
    def action(name):
        try:
            if name=='input':
                c.source='usb' if c.source=='analog' else 'analog';a.switch(c.source);c.notice='INPUT / '+c.source.upper();action('geometry')
            elif name=='file_load':
                files.load(browser.snapshot()['selected']);c.notice='PREPARING FILE PLAYLIST / LIVE CAPTURE CONTINUES'
            elif name in ('file_mode','file_on','file_off','live'):
                enabled=(not files.snapshot()['desired']) if name=='file_mode' else name=='file_on'
                if enabled and files.playlist is None:c.open_browser();return
                files.set_mode(enabled);c.preferences_dirty=True
                c.notice='VINYL SOURCE / '+('FILE' if enabled else 'LIVE')
            elif name=='geometry':c.preferences_dirty=True
            elif name=='save':a.save(root/'capture.wav');c.notice='RECENT AUDIO SAVED / CAPTURE CONTINUES'
        except (OSError,ValueError) as err:c.notice=str(err).upper()[:80]
    def save_preferences():
        c.preferences_dirty=False
        value=dict(transport_bar=c.transport_bar,fader_bar=c.fader_bar,monitor_layout=c.monitor_layout,fader_curve=c.fader_curve,tracking=c.tracking,cartridge=c.cartridge,settings_page=c.settings_page,output_latency_us=c.output_latency_us,theme=c.theme,mix_schema=1,source=c.source,beats=c.beats,fader_mode=c.fader_mode,values=dict(c.values),geometry=dict(c.geometry.__dict__),performance_view=c.performance_view,view=c.browser_return if c.view==3 else c.view,vinyl_source='FILE' if c.file_info['desired'] else 'LIVE',playlist_paths=list(c.file_info['paths'] or c.file_info.get('requested_paths',())),browser_path=str(browser.snapshot()['path']),selected_track=c.file_info['selected'])
        try:
            temporary=root/'geometry.tmp';temporary.write_text(json.dumps(value));temporary.replace(root/'geometry.json')
        except OSError as err:c.preferences_dirty=True;c.notice=str(err).upper()[:80]
    c=Controls(a,action,g);c.source=a.source;c.apply_record_model();c.view=2 if preferences.get('view')==2 else 0
    c.restore(preferences);c.file_deck=files;c.browser=browser
    browser.set_selection(paths)
    if paths:files.load(paths,activate=file_pending)
    # Prepare the world texture before the first frame; camera movement then
    # changes only the GPU transform, without regenerating pixels per gesture.
    d.physical_artwork=PhysicalArtwork(d,c.geometry)
    c.focus='pitch';c.beat_values=((None,0),(None,0));beats=BeatCounters(a,lambda:c.beats)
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
    last=time.monotonic();angle=0;report=0;frames=deque(maxlen=240);previous_present=None;file_identity=None;file_mode=False;file_selected=None;file_phase=None;selected_restore=preferences.get('selected_track',0);selection_restored=False
    try:
        while c.running and d.events():
            frame_start=time.perf_counter();now=time.monotonic();s=a.status()
            c.file_info=files.snapshot()
            identity=c.file_info['paths']
            if identity!=file_identity or c.file_info['mode']!=file_mode or c.file_info['selected']!=file_selected or c.file_info['phase']!=file_phase:
                if c.file_info['mode']!=file_mode:c.cancel_record_contacts()
                if c.file_info['names'] and not selection_restored:
                    if type(selected_restore) is int:files.select(selected_restore)
                    selection_restored=True
                file_identity=identity;file_mode=c.file_info['mode'];file_selected=c.file_info['selected'];file_phase=c.file_info['phase'];c.preferences_dirty=True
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
                state=dict(file=dict(mode=c.file_info['mode'],phase=c.file_info['phase'],loading=c.file_info['loading'],error=c.file_info['error'],tracks=len(c.file_info['names']),selected=c.file_info['selected'],current=c.file_info['current'],position=c.file_info['position'],frames=c.file_info['frames'],first=c.file_info['first'],end=c.file_info['end'],capacity=c.file_info['capacity']),transport_bar=c.transport_bar,fader_bar=c.fader_bar,monitor_layout=c.monitor_layout,crossfader=dict(curve='SHARP' if s.fader_curve else 'BLEND',cut_lag_mm=s.fader_lag,live_gain=s.fader_live,vinyl_gain=s.fader_vinyl),touch_tracking=dict(enabled=bool(s.tracking_enabled),active=bool(s.tracking_active),sigma_frames=s.touch_sigma,quantum=c.touch_quantum,nodes=s.tracked_nodes,replans=s.tracking_replans,failures=s.tracking_failures),trajectory=dict(flat_holds=s.flat_holds,terminal_brakes=s.terminal_brakes,replans=s.trajectory_replans,resumes=s.trajectory_resumes),phono_wet=s.phono_wet,cartridge=c.cartridge,settings_page=c.settings_page,hand_release=c.last_release,output_latency_us=c.output_latency_us,audio_io=io,touch_precision=c.precise_touch,theme=c.theme,reduction_db=s.reduction_db,limited=s.limited,limiting=bool(s.limiting),clipped=s.clipped,clipping=bool(s.clipping),live_lag_seconds=s.live_lag_seconds,live_rate=s.live_rate,mix_actual=s.mix,rendering=rendering,beats_enabled=c.beats,beat_values=c.beat_values,fader_mode=c.fader_mode,position=s.position,velocity=s.velocity,rotation=s.rotation,motor_velocity=s.motor_velocity,seconds=s.seconds,capacity_seconds=s.capacity_seconds,lag_seconds=s.lag_seconds,buffer_bytes=a.policy['buffer_bytes'],total_ram_bytes=a.policy['total_bytes'],boundary=s.boundary,captured=s.captured,played=s.played,xruns=s.xruns,recording=bool(s.recording),playing=bool(s.playing),held=bool(s.held),error=s.error.decode(errors='replace'),diagnostic_path=last_diagnostic[0],source=c.source,view=c.view,geometry=dict(zoom=c.zoom_value,physical_zoom=c.geometry.zoom,overview_zoom=c.geometry.overview_zoom,pan_x=c.geometry.pan_x,pan_y=c.geometry.pan_y,width_mm=c.geometry.width_mm,height_mm=c.geometry.height_mm,size=c.geometry.size,focus=c.geometry.focus,orientation=c.geometry.orientation,overview_scale=c.geometry.overview_scale),contacts=len(c.contacts),values=c.values)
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
        beats.close();files.close();browser.close()
        c.file_info=files.snapshot()
        if c.preferences_dirty:save_preferences()
        c.reset_input();a.close();d.close()

if __name__=='__main__':main()
