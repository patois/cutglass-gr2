# SPDX-License-Identifier: MIT
"""Readable grouped settings and transient, input-transparent encoder feedback."""
import time
from controls import RANGES
from geometry import SETTINGS_PAGES,SETTINGS_TABS,SETTINGS_CALIBRATE,settings_rows,ORIENTATION_LABELS
from palette import THEMES

NAMES=dict(record_lines="VINYL LINES",file_error='FILE NOT READY',repeat='REPEAT',order='TRACK ORDER',end_warning='TRACK END WARNING',warning_lead='WARNING LEAD',label='RECORD LABEL',visuals_linked='VISUAL SCOPE',source_to_live='SOURCE TO LIVE',reset_camera='RESET VIEW',actual_size='ACTUAL SIZE',record_source='VINYL SOURCE',playlist='PLAYLIST',track='SELECTED TRACK',mix='DECK MIX',zoom='VINYL ZOOM',pan_x='PAN X',pan_y='PAN Y',source='INPUT SOURCE',input_gain='INPUT GAIN',monitor='LIVE LEVEL',latency='AUDIO BUFFER',beats='BEAT COUNTERS',pitch='PITCH',rpm='SPEED',torque='STARTUP',brake='BRAKE',level='VINYL TRIM',cut='VINYL CUT',mass='RECORD MASS',slip='SLIPMAT',cartridge='PICKUP',tracking='TOUCH TRACK',size='RECORD SIZE',focus='CONTACT REGION',fader_curve='FADER CONTOUR',cut_lag='CUT LAG',scope_opacity='OVERLAY OPACITY',scope_gain='SCOPE GAIN',scope_time='SCOPE WINDOW',theme='PALETTE',monitors='MONITOR LAYOUT',transport_bar='TRANSPORT BAR',fader_bar='FADER BAR',travel='OVERVIEW TRAVEL',width_mm='DISPLAY WIDTH',height_mm='DISPLAY HEIGHT',orientation='VIEW PRESET')
HINTS=dict(record_lines="0 to 8 equally spaced rotating record markers. Zero hides them.",repeat='OFF: finite record. SINGLE: repeat the current track. ALL: repeat the ordered record. Changes wait for release.',order='FORWARD, REVERSE file order or one saved RANDOM permutation. Reverse order does not reverse sample playback.',end_warning='FILE track countdown and monitor-lane pulse near the next track or record end. This deck only.',warning_lead='Warning lead in source seconds. Holds freeze the readout; reverse movement winds it back. Operator: one second, Shift: half a second.',label='Five original label designs. Appearance only; follows the individual or both-decks visual scope.',visuals_linked='INDIVIDUAL keeps separate cameras and display options. BOTH DECKS copies the selected view and links edits; sound and record size stay independent.',source_to_live='On: a changed recording input moves LIVE playback to fresh audio when ready. Held records wait for release; FILE position is preserved.',zoom='100% is the selected record at real size. Pan uses record millimetres; RESET restores the Overview framing.',record_source='LIVE uses this deck’s continuous RAM capture. FILE uses its playlist; background capture continues.',playlist='Choose one or more files in playback order. Operator selects a track in FILE performance mode; push seeks to its start.',source='Select analog, USB, the other deck or FILE. FILE keeps the previous background recording route; reciprocal deck recording is blocked.',latency='Output buffer request. Reopen the app to apply a changed value.',pitch='Vinyl speed offset. Shift-fine movement lands exactly on zero.',level='Vinyl gain before mixing and peak protection. Master and Phones remain the shared listening volume controls.',scope_opacity='Opacity of monitors and both lower status strips. Their touches pass through to the record; they do not capture gestures.',scope_gain='Waveform amplitude display only. Adjust here or with the right encoder shown.',scope_time='Time span shown by both monitors. Zoom changes the display only.',tracking='STABILIZED uses the reported coordinate grid; DIRECT retains the unsmoothed position path.',cartridge='DIGITAL uses clean resampling. PHONO adds the linear velocity and record/replay equalization model.',fader_curve='BLEND keeps both sources at full fader gain in the center. SHARP opens the sources near the ends.',cut_lag='Nominal dead space at each end of the 100 mm SHARP fader contour.',width_mm='Physical width of the lit display. Use the calibration ruler before changing.',height_mm='Physical height of the lit display. Use the calibration ruler before changing.')

def value(c,key):
    if key=='record_lines':return str(int(c.values[key]))
    if key=='file_error':return c.file_info['error'].upper()[:54]
    if key in ('repeat','order'):
        choice=getattr(c,key);actual=c.file_info.get(key,choice)
        return choice+(' / ERROR' if c.file_info['phase']=='ERROR' and actual!=choice else ' / WAIT' if actual!=choice else '')
    if key=='warning_lead':return f'{c.values[key]:g}S'
    if key=='visuals_linked':return 'BOTH DECKS' if c.visuals_linked else 'INDIVIDUAL'
    if key=='route_error':return c.route_error
    if key=='source' and (c.file_info['mode'] or c.file_info['desired']):
        return 'FILE' if c.file_info['mode'] else 'FILE / WAIT'
    if key=='reset_camera':return 'OVERVIEW'
    if key=='actual_size':return '100%'
    if key=='record_source':return 'FILE' if c.file_info['mode'] else 'FILE LOADING' if c.file_info['loading'] or c.file_info['desired'] else 'LIVE'
    if key=='playlist':
        if c.file_info['phase']=='LOADING':
            done,total=c.file_info.get('progress',(0,0));return f'SCAN {done}/{total}'
        if c.file_info.get('error'):return str(len(c.file_info['names']))+' TRACKS / ERROR'
        return str(len(c.file_info['names']))+' TRACKS / OPEN'
    if key=='track':
        info=c.file_info;names=info['names'];i=info['selected']
        return (f'{i+1}/{len(names)} '+names[i].upper())[:54] if names else 'NO PLAYLIST'
    if key=='mix':return f'{c.values[key]*100:.0f}% DECK 2'
    if key=='source' and c.source=='other':return 'DECK '+str(2-getattr(c,'deck_index',0))
    if key=='zoom':return f'{c.zoom_value*100:.0f}%'
    if key in ('pan_x','pan_y'):return f'{getattr(c.geometry,key):+.1f}MM'
    if key=='latency':return f'{c.output_latency_us/1000:g}MS'
    if key=='travel':return 'REAL MM' if c.geometry.overview_scale else 'ANGLE'
    if key=='tracking':return 'STABILIZED' if c.tracking else 'DIRECT'
    if key=='monitors':return c.monitor_layout
    if key=='orientation':return 'FREE PAN' if c.geometry.pan_x or c.geometry.pan_y else ORIENTATION_LABELS[c.geometry.orientation]
    if key=='size':return str(c.geometry.size)+' IN'
    if key=='focus':return c.geometry.focus
    if key in ('width_mm','height_mm'):return f'{getattr(c.geometry,key):.2f}MM'
    if key in ('beats','transport_bar','fader_bar','source_to_live','end_warning'):return 'ON' if getattr(c,key) else 'OFF'
    if key in ('source','theme','label','cartridge','fader_curve'):return str(getattr(c,key)).upper()
    v=c.values[key]
    if key=='pitch':return f'{v*100:+.2f}%'
    if key=='rpm':return '33.33' if v<40 else '45.00'
    if key in ('torque','brake'):return f'{v:.2f}S'
    if key in ('monitor','level','cut','scope_opacity'):return f'{v*100:.0f}%'
    if key=='scope_time':return f'{v/48:.1f}MS'
    if key in ('scope_gain','input_gain'):return f'{v:.2f}X'
    if key=='mass':return f'{v*1000:.1f}G'
    if key=='cut_lag':return f'{v:.2f}MM'
    return f'{v:.3f}'

def draw_settings(d,c,t):
    d.text(20,20,'SETTINGS',t['text'],2)
    if hasattr(c,'deck_index'):d.text(800,20,'DECK '+str(c.deck_index+1),t['accent'],2)
    title=SETTINGS_PAGES[c.settings_page];d.text(224,20,title,t['accent'],2)
    for page,(x,y,w,h) in enumerate(SETTINGS_TABS):
        d.rect(x,y,w,h,t['active'] if page==c.settings_page else t['panel'])
        d.text(x+14,y+20,SETTINGS_PAGES[page],t['accent'] if page==c.settings_page else t['dim'],2)
    for key,(x,y,w,h) in settings_rows(c.settings_page):
        selected=key==c.focus
        d.rect(x,y,w,h,t['raised'] if selected else t['panel'])
        d.rect(x,y,3,h,t['accent'] if selected else t['raised'])
        name='DISPLAY CALIBRATION' if key=='calibration' else NAMES[key]
        label='OPEN RULER' if key=='calibration' else value(c,key)
        d.text(x+18,y+16,name,t['accent'] if selected else t['dim'],2)
        scale=(2 if h<128 else 3) if len(label)<=18 else 2;columns=max(1,(w-36)//(6*scale))
        lines=[label[:columns]]
        if len(label)>columns:
            tail=label[columns:columns*2]
            if len(label)>columns*2:tail=tail[:-2]+'..'
            lines.append(tail)
        for line,text in enumerate(lines):d.text(x+18,y+(42 if h<128 else 52)+22*line,text,t['text'],scale)
        hint='OP SELECTS / PUSH CUES IN FILE' if key=='track' else 'TAP TO OPEN' if key=='calibration' else 'DRAG TO ADJUST / OP EDITS / SHIFT FOR FINE' if key in RANGES else 'TAP TO CHANGE'
        d.text(x+18,y+h-20,hint,t['dim'],1)
    x,y,w,h=SETTINGS_CALIBRATE;d.rect(x,y,w,h,t['panel']);d.text(x+12,y+16,'CALIBRATE DISPLAY',t['dim'],1)
    if c.focus in NAMES:
        d.text(224,555,'OP / '+NAMES[c.focus]+' / '+value(c,c.focus),t['dim'],1)

def draw_encoder_popup(d,c,t):
    popup=c.encoder_popup
    if not popup or time.monotonic()>=popup[2]:return
    hardware,key,_=popup
    left,right=c.content_bounds;w=420;h=114;x=(left+right-w)/2;y=190
    d.alpha_rect(x,y,w,h,t['ink'],210)
    d.alpha_rect(x,y,3,h,t['accent'],220)
    d.text(x+20,y+18,'INPUT ROUTE BLOCKED' if key=='route_error' else NAMES.get(key,key.upper()),t['dim'],2)
    label=value(c,key)
    d.text(x+20,y+55,label,t['text'],max(1,min(3,int((w-40)/(max(1,len(label))*6)))))
