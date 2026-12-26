# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
if __name__=='__main__':
    from loading import launch
    launch()
    raise SystemExit

import math
import time
import textwrap
from copy import copy
from menu_transition import performance_copy,menu_snapshot,guide_signature
from functools import lru_cache
from tempo_ui import draw_badge as draw_tempo_badge,draw_popup as draw_tempo_popup
from file_browser import draw_browser,AUDIO_SUFFIXES
from controls import TOP,crossfade_gains
from palette import PALETTES,deck_palette,tint
from settings_ui import draw_load_question,draw_settings,draw_encoder_popup,value as parameter_value,NAMES,middle_fit
from artwork import PhysicalArtwork
from performance_batch import PerformanceBatch,transport_text,labeled_line
from capture_health import waiting_source
from live_edge import feedback as live_edge_feedback
from crossfader import draw_curve,draw_position,gain_cue,draw_gain_lane,draw_gain_readout
from dj_eq import draw_bank
from record_angle import contact_feedback,draw_guide as draw_record_angle_guide
from cue_marker import state as cue_marker_state,draw as draw_cue_marker
from deck_scene import geometries,visible,neighbor_opacity,badge_rect,pad_rects,COMBINED_SPLIT
from geometry import Geometry,TOP_CENTERS,TOP_HEIGHT,OVERVIEW_TOP,performance_bottom,lower_bars_top

VINYL=(222,137,89);INK=(11,15,18);WHITE=(228,222,204);DIM=(110,122,126);TEAL=(93,211,183)

def circle(d,cx,cy,r,color,start=0,end=2*math.pi):
    n=max(20,int(r*abs(end-start)/4))
    d.line([(cx+r*math.cos(start+(end-start)*i/n),cy+r*math.sin(start+(end-start)*i/n)) for i in range(n+1)],color)

@lru_cache(maxsize=32)
def badge_commands(x,y,w,h,index,active,limited,color,panel,ink):
    rects=((x,y,w,h,color if active else panel),)
    if not active:rects+=((x,y+h-2,w,2,color),)
    label=f'D{index+1} LIMIT' if limited else f'DECK {index+1}'
    scale=2 if active and not limited else 1
    text=(x+(w-len(label)*6*scale+scale)//2,y+(h-7*scale)//2,label,ink if active else color,scale)
    return rects,(text,)


def mix_badge(d,badge,index,selected,t,limited):
    rects,labels=badge_commands(*map(int,badge),index,index==selected,limited,
                                t['live' if index==0 else 'vinyl'],t['panel'],t['ink'])
    # Never recolor a deck name on its own accent background.
    batch=getattr(d,'ui_batch',None)
    if isinstance(batch,PerformanceBatch) and batch.add_panel(rects,labels,single_ink=True):return
    for rect in rects:d.rect(*rect)
    getattr(d,'text_run',d.text)(*labels[0])


@lru_cache(maxsize=64)
def focus_rectangles(left,right,bottom,ink,color):
    # The meter docks cover the outer edges of the camera viewports.
    # Place the corners inside the visible area without moving either camera.
    top=OVERVIEW_TOP
    rects=[]
    for inset,shade in ((0,ink),(1,color)):
        stroke=5-2*inset
        length=40-inset
        rects.append((left+inset,top+inset,right-left-2*inset,stroke,shade))
        for x in (left+inset,right-inset-stroke):
            rects.append((x,top+inset,stroke,length,shade))
            rects.append((x,bottom-40,stroke,length,shade))
        for x in (left+inset,right-40):
            rects.append((x,bottom-inset-stroke,length,stroke,shade))
    return tuple(rects)


def mix_focus(d,selected,left,right,bottom,t):
    left=max(left,selected*COMBINED_SPLIT)
    right=min(right,(selected+1)*COMBINED_SPLIT)
    rects=focus_rectangles(left,right,bottom,t['ink'],t['accent'])
    add=getattr(getattr(d,'ui_batch',None),'add_panel',None)
    if add and add(rects,()):return
    for rect in rects:d.rect(*rect)


def draw(d,c,s,angle):
    presentation=getattr(d,'menu_presentation',None)
    if presentation is None:
        draw_scene(d,c,s,angle)
        return
    presentation.draw(c,lambda target:draw_scene(d,target,s,angle),
                      lambda target:draw_scene(d,performance_copy(target),s,angle),
                      menu_snapshot,guide_signature,direct=True)

def draw_scene(d,c,s,angle):
    if d.profile is not None:d.profile.update(surface_prepare_ms=0,surface_submit_ms=0)
    t=deck_palette(c.theme,getattr(c,'deck_index',0));d.deck_colors=(t['live'],t['vinyl'])
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
    content_left,content_right=c.content_bounds
    legend_left=content_right-274
    v=c.values;d.palette['background']=INK;d.clear();draw_start=time.perf_counter() if getattr(d,'profile',None) is not None else None
    if getattr(c,'settings_migration',None) is not None:
        if d.profile is not None:d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        c.settings_migration.draw(d,t);return
    if c.help and c.view==0:
        from control_guide import draw as draw_control_guide
        if d.profile is not None:d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        draw_control_guide(d,c);return
    if c.view==3 and c.browser:
        if d.profile is not None:d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        cache=getattr(d,'menu_cache',None);policy=parameter_value(c,'playback_policy')
        if cache is None:draw_browser(d,c.browser,t,shift=c.shift,order_label=policy)
        else:
            from menu_cache import browser_key
            state=c.browser.snapshot()
            cache.draw(browser_key(state,t,c.shift,policy),lambda:draw_browser(d,c.browser,t,shift=c.shift,order_label=policy,state=state))
        draw_overlays(d,c,t);return
    if c.view==2:
        if d.profile is not None:d.profile.update(artwork_ms=0,waveform_ms=0,scope_draw_ms=0)
        cache=getattr(d,'menu_cache',None)
        if cache is None:draw_settings(d,c,t)
        else:
            from menu_cache import settings_key,settings_snapshot
            if getattr(c,'menu_frozen',False):menu=c
            else:
                with cache.state_lock:menu=settings_snapshot(c)
            cache.draw(settings_key(menu,t),lambda:draw_settings(d,menu,t))
        draw_overlays(d,c,t);return
    cache=getattr(d,'menu_cache',None)
    if cache is not None and not getattr(c,'menu_backdrop',False):cache.invalidate()
    if not hasattr(d,'artwork_cache'):d.artwork_cache={}
    if c.geometry.size not in d.artwork_cache:d.artwork_cache[c.geometry.size]=PhysicalArtwork(d,c.geometry)
    d.physical_artwork=d.artwork_cache[c.geometry.size]
    bottom=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    if hasattr(c,'monitor_decks'):
        selected=c.deck_index;controllers=c.monitor_decks;scene=geometries(controllers,selected)
        states=getattr(c,'deck_states',None) or tuple(deck.audio.status() for deck in controllers)
        feedback=getattr(c,'deck_feedback',None) or tuple(contact_feedback(deck) for deck in controllers)
        for index in (1-selected,selected):
            if not visible(scene[index]):continue
            deck_start=time.perf_counter() if getattr(d,'profile',None) is not None else None
            alpha=neighbor_opacity(scene[index]) if index!=selected and getattr(c,'scene_view',selected)!=2 else 1
            with d.opacity(alpha),d.clip(getattr(scene[index],'scene_clip',None)):
                size=controllers[index].geometry.size
                if size not in d.artwork_cache:d.artwork_cache[size]=PhysicalArtwork(d,controllers[index].geometry)
                status=states[index];touch=feedback[index];cue_marker=cue_marker_state(controllers[index])
                held_controls=(touch.pads>>4)&3
                with d.opacity(1):
                    d.artwork_cache[size].draw(d,scene[index],status.rotation*math.tau,status.platter_rotation*math.tau,600 if getattr(c,'scene_view',selected)==2 else bottom,overview=True,base=True,label=controllers[index].label,record_lines=controllers[index].values["record_lines"],vinyl_color=controllers[index].vinyl_color,deck_color=PALETTES[controllers[index].theme]['panel'],pitch=controllers[index].values['pitch'],marker_style=controllers[index].marker_style,marker_position=controllers[index].marker_position,pitch_range=controllers[index].pitch_range,held_controls=held_controls,visual_quality=getattr(c,'visual_quality','PERFORMANCE'),marker_angle=cue_marker[0]+math.pi/2 if cue_marker else None)
                    draw_cue_marker(d,scene[index],cue_marker,t['live'] if index==0 else t['vinyl'])
                # Themed caps already carry held state in the chassis mesh.
                if not getattr(d,'theme_controls_ready',False):
                    with d.opacity(1):
                        pressure=getattr(status,'nudge_pressure',0)
                        for pad,(x,y,w,h) in pad_rects(scene[index],c):
                            held=bool(touch.pads&(1<<pad))
                            deck_color=t['live'] if index==0 else t['vinyl']
                            if held:
                                d.alpha_rect(x,y,w,h,deck_color if held else INK,155 if held else 140)
                                d.line([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],deck_color if held else DIM)
                                word=('FWD' if pad==4 else 'REV') if w>=32 else ('>' if pad==4 else '<');scale=2 if w>=64 and h>=42 else 1
                                d.text(x+(w-len(word)*6*scale)/2,y+(h-7*scale)/2,word,INK if held else DIM,scale)
                            amount=pressure if pad<4 else abs(getattr(status,'push_pressure',0))
                            if amount>0:d.rect(x+2,y+h-5,max(0,w-4)*amount,3,deck_color)
                if touch.rim:
                    with d.opacity(1):
                        d.line(scene[index].overview_outline(165,96),t['live'] if index==0 else t['vinyl'])
                badge=badge_rect(scene[index],c)
                if badge:
                    limited=getattr(status,'live_guard_active',False)
                    if getattr(c,'scene_view',selected)==2:
                        mix_badge(d,badge,index,selected,t,limited)
                    else:
                        x,y,w,h=badge;color=t['live'] if index==0 else t['vinyl']
                        d.rect(x,y,w,h,tint(INK,color,.12 if sum(INK)>384 else .2) if index==selected else t['panel'])
                        text=('D'+str(index+1)+' LIMIT') if limited else 'DECK '+str(index+1)
                        labeled_line(d,x,y+h,x+w,y+h,color,((int(x+7),int(y+9),text,color,1),))
                if index==selected:
                    d.line(scene[index].overview_outline(167,128),t['live'] if index==0 else t['vinyl'])
            if d.profile is not None:d.profile[f'deck{index+1}_ms']=(time.perf_counter()-deck_start)*1000
        if getattr(c,'scene_view',selected)==2:
            d.alpha_rect(COMBINED_SPLIT,OVERVIEW_TOP,1,bottom-OVERVIEW_TOP,t['dim'],90)
            mix_focus(d,selected,content_left,content_right,bottom,t)
        # Captured fingers keep their deck even beyond the rim or scene split.
        # Draw feedback after both decks so the neighboring chassis cannot hide it.
        for index in (1-selected,selected):
            draw_record_angle_guide(d,controllers[index],scene[index],t['live'] if index==0 else t['vinyl'],feedback[index])
    else:
        camera=Geometry(**c.geometry.__dict__);cue_marker=cue_marker_state(c)
        d.physical_artwork.draw(d,camera,angle,s.platter_rotation*math.tau,bottom,overview=True,label=c.label,record_lines=c.values["record_lines"],vinyl_color=c.vinyl_color,deck_color=t['panel'],pitch=c.values['pitch'],marker_style=c.marker_style,marker_position=c.marker_position,pitch_range=c.pitch_range,visual_quality=getattr(c,'visual_quality','PERFORMANCE'),marker_angle=cue_marker[0]+math.pi/2 if cue_marker else None)
        draw_cue_marker(d,camera,cue_marker,t['vinyl'])
        draw_record_angle_guide(d,c,camera,t['accent'])
    draw_bank(d,c,t)
    if d.profile is not None:d.profile['artwork_ms']=(time.perf_counter()-draw_start)*1000
    # Opaque borders keep every performance control in the 1024x600 canvas.
    d.rect(0,0,1024,TOP_HEIGHT,INK)
    d.rect(0,TOP_HEIGHT,1024,OVERVIEW_TOP-TOP_HEIGHT,INK)
    if d.profile is not None:d.profile.update(waveform_ms=0,scope_draw_ms=0)
    if v['scope_opacity']>0:
        # Latch the layout flags for both painting and copying. Input can
        # change the live controller while SDL switches render targets.
        if hasattr(c,'deck_feedback') and hasattr(c,'deck_index'):readouts=c
        else:
            readouts=copy(c);readouts.values=dict(c.values)
        opacity=getattr(d,'readout_opacity',None)
        with (opacity(v['scope_opacity'],readouts) if opacity else d.opacity(v['scope_opacity'])):draw_readouts(d,readouts,s,t)
    header=getattr(d,'header_cache',None)
    if header is None:draw_header(d,c,s,t)
    else:
        v=c.values
        key=(tuple(t.items()),getattr(c,'deck_index',None),getattr(c,'scene_view',None),c.focus,c.bend_text,
             tuple(v[k] for k in ('pitch','rpm','torque','brake','level')),live_edge_feedback(s))
        header.draw(key,(0,0,1024,32),1,lambda:draw_header(d,c,s,t))
    waiting=waiting_source(c)
    if waiting:
        w=238;x=(content_left+content_right-w)/2;y=bottom-29
        d.alpha_rect(x,y,w,23,INK,220);d.text(x+10,y+8,waiting+' / WAITING FOR AUDIO',TEAL,1)
    draw_tempo_badge(d,c,t)
    draw_overlays(d,c,t)
    draw_tempo_popup(d,c,t)

def draw_header(d,c,s,t):
    v=c.values;TEAL,WHITE,DIM=t['accent'],t['text'],t['dim']
    if hasattr(c,'deck_index'):
        if getattr(c,'scene_view',c.deck_index)==2:
            d.rect(3 if c.deck_index==0 else 27,5,14,22,t['active'])
            d.rect(3 if c.deck_index==0 else 27,26,14,2,TEAL)
            d.text(5,9,'1',t['live'],2);d.text(17,9,'+',DIM,2);d.text(29,9,'2',t['vinyl'],2)
        else:d.text(8,9,str(c.deck_index+1),t['live'] if c.deck_index==0 else t['vinyl'],2)
    labels=['PITCH','BEND','STARTUP','BRAKE','VINYL TRIM']
    values=[f'{v["pitch"]*100:+.2f}%', c.bend_text,f'{v["torque"]:.2f}S',f'{v["brake"]:.2f}S',f'{v["level"]*100:.0f}%']
    for i,(label,value) in enumerate(zip(labels,values)):
        if i==1 and live_edge_feedback(s):
            x=TOP_CENTERS[i];title,text=live_edge_feedback(s)
            d.text(x-len(title)*3,3,title,TEAL,1)
            d.text(x-len(text)*3,17,text,WHITE,1)
            d.rect(i*1024/5+12,29,1024/5-24,2,TEAL)
            continue
        text=label+' '+value;left=(124 if i==0 else TOP_CENTERS[i])-len(text)*6
        d.text(left,9,label,TEAL,2)
        d.text(left+(len(label)+1)*12,9,value,WHITE,2)
        d.rect(i*1024/5+12,29,1024/5-24,2,TEAL if c.focus==TOP[i] else t['raised'])

def file_clock(info):
    # Keep tenths for cueing and fit the 16-character transport slot.
    ticks=max(0,int(info.get('logical_position',info['position'])/4800))
    minutes,rest=divmod(ticks,600)
    if minutes>=60:
        hours,minutes=divmod(minutes,60)
        if hours>=10000:return 'FILE >9999H'
        return f'FILE {hours}:{minutes:02d}:{rest//10:02d}'
    return f'FILE {minutes}:{rest//10:02d}.{rest%10}'


def operator_hint(c):
    """Show the next Operator gesture for the focused performance deck."""
    if c.tempo_popup:return 'OP PUSH: TAP / SHIFT+PUSH: CLOSE'
    if c.calibrating:return 'OP PUSH: CLOSE CALIBRATION'
    if c.pressed.get('SETTINGS') is False:return 'MENU + OP TURN: LAST SETTING'
    if c.operator_input_popup:
        return 'OP INPUT '+parameter_value(c,'source')+' / PUSH TO APPLY'
    if c.shift or (c.source_manual and c.source_pending is not None):
        return 'SHIFT + OP TURN OR PUSH: INPUT'
    info=c.file_info
    if c.op_track_pending is not None:
        return f'OP TRACK {info["selected"]+1}/{len(info["names"])} / PUSH: '+c.track_action
    # Mode changes can wait for release. Turn follows actual playback,
    # while the push toggles the requested mode even during that wait.
    target='LIVE' if info['desired'] else 'FILE' if info['names'] else 'OPEN FILES'
    if info['mode']:return 'OP TURN: TRACK / PUSH: '+target
    return 'OP PUSH: '+target+' / SHIFT+OP: INPUT'


def draw_readouts(d,c,s,t):
    INK,WHITE,DIM,TEAL=t['ink'],t['text'],t['dim'],t['accent']
    # The lower bars span the screen below every monitor dock.
    v=c.values;legend_left=750
    if c.view!=2:
        if c.transport_bar:
            rim=getattr(s,'platter_held',False)
            if rim:mode='VINYL + RIM' if s.held else 'HAND ON RIM'
            elif s.held:mode='HAND ON VINYL'
            else:mode='MOTOR ON' if s.playing else 'MOTOR OFF'
            clock=(file_clock(c.file_info) if c.file_info['mode'] else f'-{s.lag_seconds:.2f} S')
            source='D'+str(getattr(c,'deck_index',0)+1)+' / '+active_source(c)
            mix=f'D1 {(1-v["mix"])*100:.0f} / D2 {v["mix"]*100:.0f}'+(' PICKUP' if c.pickup else '')
            labels=((16,578,mode,TEAL,2),
                    (192,580,source,TEAL,1),(legend_left,569,mix,DIM,1))
            bar=(0,569,1024,31,INK)
            batch=getattr(d,'ui_batch',None)
            if not isinstance(batch,PerformanceBatch) or not batch.add_panel((bar,),labels):
                d.rect(*bar)
                for label in labels:d.text(*label)
            transport_text(d,270,578,clock,WHITE)
            transport_text(d,466,578,f'{s.velocity*100:+.1f}% SPEED',DIM)
        from monitors import draw_monitors
        if d.profile is not None:d.profile.update(waveform_ms=0,scope_draw_ms=0)
        if v['scope_opacity']>0:draw_monitors(d,c,t)
    if c.fader_bar:
        message=s.error.decode(errors='replace') or ('EXTREME SCRATCH RATE / AUDIO MUTED' if abs(s.velocity)>64 else 'HISTORY LIMIT / OLDEST AUDIO IS BEING REPLACED' if s.boundary==1 else 'LIVE EDGE / SCRATCH BACK INTO HISTORY' if s.boundary==2 else c.notice)
        # The 100 mm readout sits along the lower edge above the physical fader.
        x0,x1=c.fader_track;mix=v['mix'];live_gain,vinyl_gain=crossfade_gains(mix,c.fader_curve,v['cut_lag'])
        if not s.error and (c.file_info['mode'] or c.file_info['loading']):
            info=c.file_info
            queued=info.get('queued_track')
            if info['error']:message=info['error']
            elif queued is not None and info['mode']:
                message=(info['current'],len(info['names']),queued,info.get('queued_name',''))
            elif info['phase']=='LOADING':message='PREPARING PLAYLIST'
            elif not info['names']:message='EMPTY PLAYLIST / MAC: ADD FILES'
            elif info['loading']:message='LOADING FILE WINDOW / LIVE CAPTURE CONTINUES'
            elif s.boundary==1:message='START OF VIRTUAL RECORD'
            elif s.boundary==2:message='END OF VIRTUAL RECORD'
            else:message=(info['current'],len(info['names']),None,info['names'][info['current']])
        fader_y=lower_bars_top(c.fader_bar,c.transport_bar)
        side='CLIP' if s.clipping else f'LIMIT {s.reduction_db:.1f} DB' if s.limiting else f'PICKUP {mix*100:.0f}%' if c.pickup else 'A D1 / B D2'
        if isinstance(message,str):message='IN '+active_source(c)+' / '+message
        cache=getattr(d,'fader_cache',None)
        def paint():
            draw_fader(d,c,t,fader_y,x0,x1,live_gain,vinyl_gain,side,message,bool(s.error))
        if cache is None or v['scope_opacity']>=1:paint()
        else:
            # Reuse only a stable, opaque bar. Changing controls paint directly
            # until stable again, avoiding a texture target switch per detent.
            key=(c.theme,tuple(t.items()),getattr(d,'deck_colors',None),x0,x1,fader_y,c.fader_cut_cue,
                 c.fader_curve,v['cut_lag'],mix,c.previous,c.pickup,side,message,bool(s.error))
            if getattr(cache,'previous',None)==key:
                cache.draw(key,(0,fader_y,1024,39),1,paint)
            else:
                cache.previous=key
                paint()
    if c.view in (0,1) and c.transport_bar:
        d.text(legend_left,579,operator_hint(c),DIM,1)

@lru_cache(maxsize=16)
def fader_lines(message,columns):
    if isinstance(message,str):return tuple(textwrap.wrap(message.upper(),width=columns)[:2])
    current,total,queued,title=message
    title=title.upper()
    if len(title)>columns and title.lower().endswith(AUDIO_SUFFIXES):
        title=title.rsplit('.',1)[0]
    if queued is None:
        heading=f'FILE {current+1}/{total}'
        if len(heading)>columns:heading=f'FILE {current+1}'
        if len(heading)>columns:heading='FILE';title=f'{current+1}: '+title
    else:
        heading=f'FILE {current+1}/{total} / NEXT {queued+1}'
        if len(heading)>columns:heading=f'FILE NEXT {queued+1}'
        if len(heading)>columns:heading='FILE NEXT';title=f'{queued+1}: '+title
    return heading[:columns],middle_fit(title,columns)

def draw_fader(d,c,t,fader_y,x0,x1,live_gain,vinyl_gain,side,message,error):
    VINYL,INK,WHITE,DIM=t['vinyl'],t['ink'],t['text'],t['dim']
    content_left,content_right,legend_left=0,1024,750
    d.rect(content_left,fader_y,content_right-content_left,39,INK)
    live_color=t['live']
    cue=c.fader_cut_cue
    left_color,left_label=gain_cue(live_gain,live_color,cue)
    right_color,right_label=gain_cue(vinyl_gain,VINYL,cue)
    draw_gain_readout(d,x0,fader_y+4,f'A / DECK 1 {left_label}',left_color,live_gain,cue)
    label=f'DECK 2 {right_label} / B';draw_gain_readout(d,x1-len(label)*6,fader_y+4,label,right_color,vinyl_gain,cue)
    physical_fraction=None if c.previous is None else c.previous/65535
    label=('FADER --' if physical_fraction is None else f'FADER {physical_fraction*100:.0f}%')+' / '+c.fader_curve;d.text((x0+x1)/2-len(label)*3,fader_y+4,label,WHITE,1)
    d.rect(x0,fader_y+21,x1-x0,3,(49,57,58))
    if not cue:
        draw_gain_lane(d,x0,fader_y+21,(x1-x0)/2,live_color,live_gain,cue,INK)
        draw_gain_lane(d,(x0+x1)/2,fader_y+21,(x1-x0)/2,VINYL,vinyl_gain,cue,INK,mirror=True)
    for i in range(11):
        x=x0+(x1-x0)*i/10;major=i in (0,5,10)
        d.rect(x,fader_y+(15 if major else 18),1,13 if major else 7,DIM)
    for fraction,label in ((0,'0%'),(.5,'50%'),(1,'100%')):
        x=x0+(x1-x0)*fraction;d.text(x-len(label)*3,fader_y+31,label,DIM,1)
    if cue:
        draw_gain_lane(d,x0,fader_y+21,(x1-x0)/2,live_color,live_gain,cue,INK)
        draw_gain_lane(d,(x0+x1)/2,fader_y+21,(x1-x0)/2,VINYL,vinyl_gain,cue,INK,mirror=True)
    draw_position(d,c,x0,x1,fader_y,INK,t['accent'])
    curve_left=content_right-102;side_left=max(x1+16,legend_left);side_chars=max(1,int((curve_left-side_left-8)//6))
    draw_curve(d,c,t,curve_left,fader_y+6,94,27)
    d.text(side_left,fader_y+4,side[:side_chars],(245,70,53) if side=='CLIP' else DIM,1)
    for i,line in enumerate(fader_lines(message,side_chars)):d.text(side_left,fader_y+16+i*11,line,VINYL if error else DIM,1)

def active_source(c):
    return 'FILE' if c.file_info['mode'] else 'DECK '+str(2-getattr(c,'deck_index',0)) if c.source=='other' else c.source.upper()

def draw_overlays(d,c,t):
    VINYL,INK,WHITE,DIM,TEAL=t['vinyl'],t['ink'],t['text'],t['dim'],t['accent']
    if c.calibrating:
        g=c.geometry
        d.rect(12,112,706,331,t['panel']);d.text(32,126,'CHECK THE LIT DISPLAY WITH A RULER',WHITE,2)
        d.text(32,153,'50 MM',TEAL,1)
        d.line([(32,184),(32+50*g.px,184)],TEAL)
        for mm in range(0,51,5):d.line([(32+mm*g.px,178),(32+mm*g.px,190)],TEAL)
        for key,y in (('width_mm',210),('height_mm',280)):
            active=c.focus==key;d.rect(96,y,210,48,t['active'] if active else t['panel'])
            d.text(108,y+8,'WIDTH' if key=='width_mm' else 'HEIGHT',TEAL if active else DIM,1)
            d.text(108,y+25,f'{getattr(g,key):.2f} MM',WHITE,2)
            for x,word in ((326,'-'),(420,'+')):d.rect(x,y,80,48,t['raised']);d.text(x+28,y+16,word,WHITE,2)
        d.rect(548,280,140,48,t['active']);d.text(568,296,'DONE',TEAL,2)
        d.line([(58,204),(58,204+20*g.py)],TEAL)
        for mm in range(0,21,5):d.line([(52,204+mm*g.py),(64,204+mm*g.py)],TEAL)
        d.text(80,400,'VERTICAL: 20 MM',TEAL,1)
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
        d.rect(80,94,866,420,t['panel'])
        from control_guide import panel_help
        for i,line in enumerate(panel_help(c)):
            d.text(104,116+i*33,line,WHITE if i else TEAL,2)
    if c.view==0 and c.file_info['phase']=='LOADING':
        left,right=c.content_bounds;done,total=c.file_info.get('progress',(0,0))
        if c.values['scope_opacity']>0:
            with d.opacity(c.values['scope_opacity']):
                d.alpha_rect(right-242,78,228,27,INK,255);d.text(right-230,88,f'LOADING FILES {done}/{total}',TEAL,1)
    if c.view==3 and hasattr(c,'deck_index'):d.text(850,20,'DECK '+str(c.deck_index+1),TEAL,2)
    draw_encoder_popup(d,c,t)
    from button_feedback import draw as draw_button_feedback
    draw_button_feedback(d,c,t)
    draw_load_question(d,c,t)

def main(display=None):
    from session_app import main as run_session
    run_session(display=display)

if __name__=='__main__':main()
