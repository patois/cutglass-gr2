# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only deck source waveforms, centered on each vinyl playhead."""
import time
from geometry import monitor_rects
from palette import tint
from track_warning import track_warning
from capture_health import waiting_source
from monitor_marks import draw_marks

def monitor_source(deck):
    if deck.file_info['mode']:return 'FILE'
    if deck.source=='other':return 'DECK'+str(2-getattr(deck,'deck_index',0))
    return 'ANLG' if deck.source=='analog' else deck.source.upper()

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
    vertical=c.monitor_layout.startswith('VERTICAL');simple=c.scope_style=='SIMPLE'
    performance=getattr(c,'visual_quality','FULL')=='PERFORMANCE'
    scope=d.fast_scope if performance and hasattr(d,'fast_scope') else d.scope if hasattr(d,'scope') else None
    columns=rects[0][3]-96 if vertical else rects[0][2]-16
    started=time.perf_counter();windows=[deck.audio.scopes(int(deck.values['scope_time']),columns,include_live=False)[1:] for deck in decks]
    d.profile['waveform_ms']=(time.perf_counter()-started)*1000;started=time.perf_counter()
    ink,dim,accent=t['ink'],t['dim'],t['accent']
    states=getattr(c,'deck_states',());now=time.monotonic()
    for i,((x,y,w,h),(peaks,wave),deck,color,second) in enumerate(zip(rects,windows,decks,(t['live'],t['vinyl']),(t['live_second'],t['vinyl_second']))):
        count=int(deck.values['scope_time']);gain=deck.values['scope_gain']
        compact=not vertical and h<60
        selected=i==getattr(c,'deck_index',0)
        source=monitor_source(deck);waiting=bool(waiting_source(deck))
        end=deck.file_info['end'] if deck.file_info['mode'] else wave.written
        state=states[i] if i<len(states) else None
        cue=track_warning(deck.file_info,deck.end_warning,deck.values['warning_lead'],
            playing=bool(state and state.playing),held=bool(state and state.held),velocity=state.velocity if state else 0,now=now)
        d.rect(x,y,w,h,t['panel'] if simple else tint(t['ink'],color,.065));d.rect(x,y,w,3 if selected else 1,accent if selected else color)
        if waiting and not cue:
            d.text(x+4,y+6,'WAIT',color,1) if vertical else d.text(x+(360 if compact else 140),y+5,'WAIT',color,1)
        if cue and cue['pulse']:
            if not simple:d.alpha_rect(x,y,w,h,color,36)
            d.rect(x,y,w,3,color)
        if vertical:
            left,right=x+4,x+w-4;center=(left+right)//2;top=y+64;bottom=y+h-32;head=(top+bottom)//2
            if simple:
                if performance and hasattr(d,'fast_simple_scope'):d.fast_simple_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color,True)
                else:simple_waveform(d,peaks,left,top,right-left,bottom-top,gain,color,True)
            else:
                for yy in range(top,bottom,48):d.line([(left,yy),(right,yy)],(24,40,48))
                d.line([(center,top),(center,bottom)],(46,57,62));d.alpha_rect(left,top,right-left,head-top,color,16)
                for ch,shade in ((0,color),(1,second)):scope(deck.audio,peaks,ch,top,center,(right-left)*.48*gain,left,right,shade,vertical=True)
            d.text(left,y+37,'DECK'+str(i+1),color,1);d.text(left,y+49,source,color,1)
            if cue:
                d.text(left,y+6,cue['tag'],color if cue['warning'] else dim,1)
                d.text(left,y+19,cue['text'],color if cue['warning'] else dim,1)
            future=max(top,min(bottom,head+(end-wave.vinyl_head)/count*(bottom-top)))
            if future<bottom:
                if simple:d.rect(left,future,right-left,bottom-future,t['panel'])
                else:d.alpha_rect(left,future,right-left,bottom-future,ink,150)
            draw_marks(d,deck,wave,count,left,top,right,bottom,t,True)
            if not simple:d.alpha_rect(left,head-3,right-left,6,color,55)
            d.line([(left,head),(right,head)],color);d.text(left+2,head+5,'0',color,1)
            d.text(left,bottom+3,f'{count/48:.1f}MS',dim,1);d.text(left,bottom+13,f'{gain:.2f}X',dim,1)
            if deck.beats:
                bpm=c.beat_values[i][0];d.text(left,y+h-9,(f'{bpm:.1f}' if bpm else '--')+' BPM',color if bpm else dim,1)
        else:
            left,right=x+8,x+w-8;head=(left+right)/2
            top=y+(14 if compact else 24);bottom=y+h-(10 if compact else 18);baseline=(top+bottom)//2
            if simple:
                if performance and hasattr(d,'fast_simple_scope'):d.fast_simple_scope(deck.audio,peaks,left,top,right-left,bottom-top,gain,color)
                else:simple_waveform(d,peaks,left,top,right-left,bottom-top,gain,color)
            else:
                for xx in range(left,right,48):d.line([(xx,top),(xx,bottom)],(24,40,48))
                d.line([(left,baseline),(right,baseline)],(46,57,62));d.alpha_rect(left,top,head-left,bottom-top,color,16)
                for ch,shade in ((0,color),(1,second)):scope(deck.audio,peaks,ch,left,baseline,(bottom-top)*.48*gain,top,bottom,shade)
            d.text(left,y+5,'DECK'+str(i+1)+' / '+source,color,1)
            d.text(left+132 if compact else left,y+5 if compact else y+16,f'{count/48:.1f} MS / {gain:.2f} X',dim,1)
            if cue:d.text(left+(344 if compact else 132),y+5,cue['tag']+' '+cue['text'],color if cue['warning'] else dim,1)
            future=max(left,min(right,head+(end-wave.vinyl_head)/count*(right-left)))
            if future<right:
                if simple:d.rect(future,top,right-future,bottom-top,t['panel'])
                else:d.alpha_rect(future,top,right-future,bottom-top,ink,150)
            draw_marks(d,deck,wave,count,left,top,right,bottom,t)
            if not simple:d.alpha_rect(head-3,top,6,bottom-top,color,55)
            d.line([(head,top),(head,bottom if compact else bottom+10)],color)
            if not compact and not simple:
                d.rect(left,bottom+6,right-left,2,(70,67,55));d.rect(head-3,bottom+3,6,9,color)
            d.text(left,y+h-8,f'-{count/96:.1f} MS',dim,1)
            label=f'+{count/96:.1f} MS';d.text(right-len(label)*6,y+h-8,label,dim,1)
            if deck.beats:
                bpm=c.beat_values[i][0];label=(f'{bpm:.1f}' if bpm else '--')+' BPM';d.text(right-len(label)*6,y+5,label,color if bpm else dim,1)
    d.profile['scope_draw_ms']=(time.perf_counter()-started)*1000
