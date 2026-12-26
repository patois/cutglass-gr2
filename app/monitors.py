# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only deck source waveforms, centered on each vinyl playhead."""
import time
from geometry import monitor_rects
from track_warning import track_warning
from capture_health import waiting_source
from monitor_marks import draw_marks
from performance_batch import labeled_line

# Nine glyphs fit beside the waveform in a 60-pixel vertical lane.
TEMPO_LABELS={
    'WAITING':'WAITING','SCANNING':'SCANNING','TOO SHORT':'TOO SHORT',
    'RETRYING':'RETRYING',
    'LISTENING':'LISTENING','NO ESTIMATE':'NO BPM','CHECK INPUT':'NO FEED',
}

def tempo_label(deck,bpm):
    if bpm:return f'{bpm:.1f} BPM'
    return TEMPO_LABELS.get(getattr(deck,'tempo_hint',''),'-- BPM')

def monitor_source(deck):
    if deck.file_info['mode']:return 'FILE'
    if deck.source=='other':return 'DECK'+str(2-getattr(deck,'deck_index',0))
    return 'ANLG' if deck.source=='analog' else deck.source.upper()

def track_progress(d,info,wave,x,y,width,color,t):
    """Whole-track position and cue in the monitor header, independent of zoom."""
    if not info.get('mode') or not getattr(wave,'file_mode',False):return
    if info.get('epoch')!=wave.file_epoch:return
    start,end=info.get('track_start',0),info.get('track_end',0)
    head=wave.vinyl_head
    # The audio head can cross a boundary between metadata and peak reads.
    if not start<=head<end:return
    scale=(width-1)/(end-start)
    pos=round((head-start)*scale)
    d.rect(x,y,width,2,t['active'])
    if pos:d.rect(x,y,pos,2,color)
    if wave.cue_valid and start<=wave.cue_position<end:
        mark=x+round((wave.cue_position-start)*scale)
        d.rect(mark,y-2,1,6,t['accent'])
    d.rect(x+max(0,min(width-3,pos-1)),y-1,3,4,t['text'])

def simple_waveform(d,peaks,left,top,width,height,gain,color,vertical=False):
    """Solid mono envelope; retain either channel's peaks in four-pixel groups."""
    length=height if vertical else width
    center=left+width/2 if vertical else top+height/2
    extent=(width if vertical else height)/2
    for first in range(0,length,4):
        end=min(length,first+4)
        peak=max((abs(peaks[i]) for i in range(first*4,end*4)),default=0)
        half=min(extent,max(.5,peak/32768*extent*gain))
        if vertical:d.rect(center-half,top+first,half*2,end-first,color)
        else:d.rect(left+first,center-half,end-first,half*2,color)

def draw_monitors(d,c,t):
    rects=monitor_rects(c.monitor_layout,c.fader_bar,c.transport_bar)
    if not rects:return
    decks=getattr(c,'monitor_decks',(c,c))
    vertical=c.monitor_layout.startswith('VERTICAL')
    columns=rects[0][3]-96 if vertical else rects[0][2]-16
    stable=hasattr(d,'fast_stable_scope') and all(getattr(deck.audio,'stable_waveforms_ready',False) for deck in decks)
    if stable and hasattr(d,'renderer_info'):
        d.renderer_info.update(monitor_waveform='source-aligned peak grid',monitor_cache_bytes=sum(getattr(deck.audio,'monitor_cache_bytes',0) for deck in decks))
    mono=hasattr(d,'fast_mono_scope') and all(getattr(deck.audio,'mono_waveforms_ready',False) for deck in decks)
    started=time.perf_counter() if getattr(d,'profile',None) is not None else None
    # A native peak read can release the interpreter while an encoder
    # changes zoom. Keep both lanes, their marks and their labels in sync.
    scales=[(int(deck.values['scope_time']),deck.values['scope_gain']) for deck in decks]
    windows=[]
    for deck,(count,_) in zip(decks,scales):
        if stable:
            info=deck.file_info
            window=deck.audio.stable_scopes(count,columns,info) if info['mode'] else deck.audio.stable_scopes(count,columns)
        elif mono:window=deck.audio.mono_scopes(count,columns)
        else:window=deck.audio.scopes(count,columns,include_live=False)[1:]
        windows.append(window)
    if d.profile is not None:d.profile['waveform_ms']=(time.perf_counter()-started)*1000;started=time.perf_counter()
    dim,accent=t['dim'],t['accent']
    states=getattr(c,'deck_states',());now=time.monotonic()
    for i,((x,y,w,h),(peaks,wave),deck,color) in enumerate(zip(rects,windows,decks,(t['live'],t['vinyl']))):
        count,gain=scales[i]
        compact=not vertical and h<60
        selected=i==getattr(c,'deck_index',0)
        info=deck.file_info
        # A replacement can land after the pose poll. Its peaks must not
        # be masked by the previous file's end or show its countdown.
        file_mode=getattr(wave,'file_mode',info['mode'])
        matched=file_mode==info['mode'] and (not file_mode or info.get('epoch')==getattr(wave,'file_epoch',None))
        # A concurrent source switch invalidates the old input route too.
        # Until the next poll only the waveform knows which mode it shows.
        source=monitor_source(deck) if matched else ('FILE' if file_mode else 'LIVE')
        waiting=matched and bool(waiting_source(deck))
        end=(info['end'] if file_mode else wave.written) if matched else None
        state=states[i] if i<len(states) else None
        cue=track_warning(info,deck.end_warning,deck.values['warning_lead'],
            playing=bool(state and state.playing),held=bool(state and state.held),velocity=state.velocity if state else 0,now=now) if matched else None
        d.rect(x,y,w,h,t['panel']);d.rect(x,y,w,3 if selected else 1,accent if selected else color)
        if waiting and not cue:
            d.text(x+4,y+6,'WAIT',color,1) if vertical else d.text(x+(360 if compact else 140),y+5,'WAIT',color,1)
        if cue and cue['pulse']:
            d.rect(x,y,w,3,color)
        show_tempo=deck.beats
        if show_tempo:
            # A replacement may have landed during the waveform read.
            bpm=c.beat_values[i][0] if matched else None
            tempo=tempo_label(deck,bpm) if matched else '-- BPM'
        if vertical:
            left,right=x+4,x+w-4;center=(left+right)//2;top=y+64;bottom=y+h-32;head=(top+bottom)//2
            if stable:d.fast_stable_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color,True)
            elif mono:d.fast_mono_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color,True)
            elif hasattr(d,'fast_simple_scope'):d.fast_simple_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color,True)
            else:simple_waveform(d,peaks,left,top,right-left,bottom-top,gain,color,True)
            track_progress(d,deck.file_info,wave,left,y+30,right-left,color,t)
            d.text(left,y+37,'DECK'+str(i+1),color,1);d.text(left,y+49,source,color,1)
            if cue:
                d.text(left,y+6,cue['tag'],color if cue['warning'] else dim,1)
                d.text(left,y+19,cue['text'],color if cue['warning'] else dim,1)
            if end is not None:
                future=max(top,min(bottom,head+(end-wave.vinyl_head)/count*(bottom-top)))
                if future<bottom:d.rect(left,future,right-left,bottom-future,t['panel'])
            draw_marks(d,deck,wave,count,left,top,right,bottom,t,True)
            labels=((left+2,head+5,'0',color,1),(left,bottom+3,f'{count/48:.1f}MS',dim,1),
                    (left,bottom+13,f'{gain:.2f}X',dim,1))
            if show_tempo:
                labels+=((left,y+h-9,tempo,color if bpm else dim,1),)
            labeled_line(d,left,head,right,head,color,labels)
        else:
            left,right=x+8,x+w-8;head=(left+right)/2
            top=y+(14 if compact else 24);bottom=y+h-(10 if compact else 18);baseline=(top+bottom)//2
            if stable:d.fast_stable_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color)
            elif mono:d.fast_mono_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color)
            elif hasattr(d,'fast_simple_scope'):d.fast_simple_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color)
            else:simple_waveform(d,peaks,left,top,right-left,bottom-top,gain,color)
            track_progress(d,deck.file_info,wave,left+224,y+8,108 if compact else right-left-296,color,t)
            d.text(left,y+5,'DECK'+str(i+1)+' / '+source,color,1)
            d.text(left+96 if compact else left,y+5 if compact else y+16,f'{count/48:.1f} MS / {gain:.2f} X',dim,1)
            if cue:d.text(left+(344 if compact else 132),y+5,cue['tag']+' '+cue['text'],color if cue['warning'] else dim,1)
            if end is not None:
                future=max(left,min(right,head+(end-wave.vinyl_head)/count*(right-left)))
                if future<right:
                    d.rect(future,top,right-future,bottom-top,t['panel'])
            draw_marks(d,deck,wave,count,left,top,right,bottom,t)
            label=f'+{count/96:.1f} MS'
            labels=((left,y+h-8,f'-{count/96:.1f} MS',dim,1),(right-len(label)*6,y+h-8,label,dim,1))
            if show_tempo:
                labels+=((right-len(tempo)*6,y+5,tempo,color if bpm else dim,1),)
            labeled_line(d,head,top,head,bottom if compact else bottom+10,color,labels)
    if d.profile is not None:d.profile['scope_draw_ms']=(time.perf_counter()-started)*1000
