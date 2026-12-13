# SPDX-License-Identifier: MIT
"""Readable grouped settings and transient, input-transparent encoder feedback."""
import time
import math
import textwrap
from session import INPUT_CHOICES
from vinyl_colors import VINYL_COLORS
from controls import RANGES
from geometry import LOAD_CONFIRM_BUTTONS,SETTINGS_PAGES,SETTINGS_TABS,SETTINGS_CALIBRATE,settings_rows,ORIENTATION_LABELS
from palette import THEMES,tint
from labels import label_key,vinyl_color
from scratch_markers import draw_marker_picker,draw_marker_preview

NAMES=dict(pitch_range="PITCH RANGE",black_vinyl="ALWAYS BLACK VINYL",invert_pan="INVERT PAN",ask_load="ASK BEFORE LOAD",record_lines="MARKER COUNT",marker_style="SCRATCH MARKER",file_error='FILE NOT READY',repeat='REPEAT',order='TRACK ORDER',end_warning='TRACK END WARNING',warning_lead='WARNING LEAD',visuals_linked='VISUAL SCOPE',source_to_live='SOURCE TO LIVE',reset_camera='RESET VIEW',actual_size='ACTUAL SIZE',record_source='VINYL SOURCE',playlist='PLAYLIST',track='SELECTED TRACK',mix='DECK MIX',zoom='VINYL ZOOM',pan_x='PAN X',pan_y='PAN Y',source='INPUT SOURCE',input_gain='INPUT GAIN',monitor='LIVE LEVEL',latency='AUDIO BUFFER',beats='BEAT COUNTERS',pitch='PITCH',rpm='SPEED',torque='STARTUP',brake='BRAKE',level='VINYL TRIM',cut='VINYL CUT',mass='RECORD MASS',slip='SLIPMAT',cartridge='PICKUP',tracking='TOUCH TRACK',size='RECORD SIZE',focus='CONTACT REGION',fader_curve='FADER CONTOUR',cut_lag='CUT LAG',scope_opacity='OVERLAY OPACITY',scope_gain='SCOPE GAIN',scope_time='SCOPE WINDOW',theme='PALETTE',monitors='MONITOR LAYOUT',transport_bar='TRANSPORT BAR',fader_bar='FADER BAR',travel='OVERVIEW TRAVEL',width_mm='DISPLAY WIDTH',height_mm='DISPLAY HEIGHT',orientation='VIEW PRESET')
HINTS=dict(pitch_range="Per-deck maximum: +/-8% or +/-10%. Widening preserves pitch; narrowing clamps values outside the new range. Touch fader and encoders share this limit.",black_vinyl='App-wide override for both records. Keeps the themed labels and interface; OFF restores theme-colored vinyl.',theme='Each palette selects unique Deck 1/Deck 2 label artwork and coordinated vinyl. VISUAL SCOPE controls whether theme changes affect both decks.',record_lines="0 to 8 equally spaced scratch markers. Zero hides them.",marker_style="Choose Line, Stripe, Arrow, Dot or Tape with full record previews. Appearance only; the cue and audio position stay unchanged.",repeat='OFF: finite record. SINGLE: repeat the current track. ALL: repeat the ordered record. Changes wait for release.',order='FORWARD, REVERSE file order or one saved RANDOM permutation. Reverse order does not reverse sample playback.',end_warning='FILE track countdown and monitor-lane pulse near the next track or record end. This deck only.',warning_lead='Warning lead in source seconds. Holds freeze the readout; reverse movement winds it back. Operator: one second, Shift: half a second.',visuals_linked='INDIVIDUAL keeps separate cameras and display options. BOTH DECKS copies the selected view and links edits; sound and record size stay independent.',source_to_live='On: a changed recording input moves LIVE playback to fresh audio when ready. Held records wait for release; FILE position is preserved.',zoom='100% is the selected record at real size. Pan uses record millimetres; RESET restores the Overview framing.',record_source='LIVE uses this deck’s continuous RAM capture. FILE uses its playlist; background capture continues.',playlist='Choose one or more files in playback order. Operator selects a track in FILE performance mode; push seeks to its start.',source='Select analog, USB, the other deck or FILE. FILE keeps the previous background recording route; reciprocal deck recording is blocked.',latency='Output buffer request. Reopen the app to apply a changed value.',pitch='Vinyl speed offset. Shift-fine movement lands exactly on zero.',level='Vinyl gain before mixing and peak protection. Master and Phones remain the shared listening volume controls.',scope_opacity='Opacity of monitors and both lower status strips. Their touches pass through to the record; they do not capture gestures.',scope_gain='Waveform amplitude display only. Adjust here or with the right encoder shown.',scope_time='Time span shown by both monitors. Zoom changes the display only.',tracking='STABILIZED uses the reported coordinate grid; DIRECT retains the unsmoothed position path.',cartridge='DIGITAL uses clean resampling. PHONO adds the linear velocity and record/replay equalization model.',fader_curve='BLEND keeps both sources at full fader gain in the center. SHARP opens the sources near the ends.',cut_lag='Nominal dead space at each end of the 100 mm SHARP fader contour.',width_mm='Physical width of the lit display. Use the calibration ruler before changing.',height_mm='Physical height of the lit display. Use the calibration ruler before changing.')

HINTS.update(
    rpm='Nominal platter speed: 33.33 or 45 RPM. Pitch offsets this speed; changing speed keeps the record position.',
    torque='Motor startup time. Shorter values reach the selected speed sooner; longer values give a slower start.',
    brake='Motor stopping time after Play is switched off. Shorter values stop sooner.',
    mass='Record mass used by the platter model. Higher mass changes the response to hand motion and motor force.',
    slip='Slipmat friction between record and platter. Higher values couple the record more strongly to the platter.',
    travel='REAL MM uses calibrated record dimensions for scratch travel. ANGLE uses the original display-angle mapping.',
    input_gain='Gain applied to newly captured input. Existing recorded history is retained; this does not change shared listening volume.',
    cut='Vinyl signal level before the deck mix. Zero mutes the vinyl signal without stopping its motion.',
    monitors='Choose the waveform dock: horizontal below the decks, two adjacent lanes on the left or two on the right.',
    beats='Show or hide the beat counters. This is display feedback and does not change playback.',
    transport_bar='Show or hide the lower motor and transport readout. Physical transport controls keep working when hidden.',
    fader_bar='Show or hide the global Deck 1/Deck 2 crossfade readout. The physical mixer fader remains active.',
    size='Select a 7, 10 or 12 inch record. This changes its visible diameter and the calibrated scratch geometry.',
    pan_x='Move the focused deck horizontally in record millimetres. In the combined view each deck keeps its own framing.',
    pan_y='Move the focused deck vertically in record millimetres. This changes framing, not playback position.',
    reset_camera='Restore the focused Overview framing. The combined view resets only the focused table.',
    actual_size='Set the focused record to 100 percent actual-size zoom using the display calibration. Large records can extend outside the display.',
    invert_pan='Reverse the encoder pan direction. This preference affects navigation, not scratching or audio direction.',
    ask_load='Ask before adopting a new ordered file selection. No or cancellation keeps the current record and transport.',
    track='Choose a file track without moving playback. Operator push cues the selected track start while preserving transport.',
    calibration='Open the display ruler. Set the lit display width and height in millimetres to align actual-size artwork and touch geometry.')
CHOICES=dict(rpm='33.33 / 45 RPM',pitch_range='+/-8% / +/-10%',marker_style='LINE / STRIPE / ARROW / DOT / TAPE',
    theme=' / '.join(THEMES),cartridge='DIGITAL / PHONO',tracking='STABILIZED / DIRECT',
    travel='REAL MM / ANGLE',latency='6 / 12 / 20 MS (REOPEN TO APPLY)',
    source='ANALOG / USB / OTHER DECK / FILE',record_source='LIVE / FILE',
    fader_curve='BLEND / SHARP',monitors='HORIZONTAL / LEFT / RIGHT',
    size='7 / 10 / 12 IN',repeat='OFF / SINGLE / ALL',order='FORWARD / REVERSE / RANDOM',
    visuals_linked='INDIVIDUAL / BOTH DECKS',reset_camera='RESTORE OVERVIEW',actual_size='100%',
    track='AVAILABLE PLAYLIST TRACKS',playlist='ORDERED FILE SELECTION',calibration='OPEN DISPLAY RULER')
for _key in ('black_vinyl','transport_bar','fader_bar','beats','source_to_live','end_warning','ask_load','invert_pan'):
    CHOICES[_key]='OFF / ON'

def help_limits(c,key):
    if key in CHOICES:return CHOICES[key]
    if key not in RANGES:return ''
    low,high=c.parameter_range(key)
    def unit(v):
        if key=='pitch':return f'{v*100:+g}%'
        if key in ('level','cut','scope_opacity'):return f'{v*100:g}%'
        if key=='zoom':return f'{v*100:g}%'
        if key=='mass':return f'{v*1000:g}G'
        if key=='scope_time':return f'{v/48:g}MS'
        if key in ('torque','brake','warning_lead'):return f'{v:g}S'
        if key in ('pan_x','pan_y','cut_lag','width_mm','height_mm'):return f'{v:g}MM'
        if key in ('input_gain','scope_gain'):return f'{v:g}X'
        return f'{v:g}'
    return unit(low)+' TO '+unit(high)

def draw_settings_help(d,c,t):
    key=c.settings_help_key()
    if key is None:return
    x,y,w,h=240,142,748,320
    d.rect(x+5,y+5,w,h,t['ink']);d.rect(x,y,w,h,t['raised']);d.rect(x,y,4,h,t['accent'])
    d.text(x+24,y+22,NAMES.get(key,'DISPLAY CALIBRATION'),t['accent'],2)
    current='OPEN RULER' if key=='calibration' else value(c,key)
    if key=='marker_style' and c.marker_picker is not None:
        from scratch_markers import MARKER_STYLES
        current=MARKER_STYLES[c.marker_picker]+' PREVIEW / SAVED '+c.marker_style
    for row,line in enumerate(textwrap.wrap('CURRENT: '+current,57)[:2]):d.text(x+24,y+56+row*18,line,t['text'],2)
    hint=HINTS[key]
    for row,line in enumerate(textwrap.wrap(hint,57)[:5]):d.text(x+24,y+110+row*22,line,t['text'],2)
    for row,line in enumerate(textwrap.wrap('VALUES: '+help_limits(c,key),112)[:2]):d.text(x+24,y+240+row*16,line,t['accent'],1)
    d.text(x+24,y+290,'TOUCH TO DISMISS / CONTROLS CONTINUE EDITING / ? OPENS HELP',t['dim'],1)


def value(c,key):
    if key=='pitch_range':return '+/- '+str(c.pitch_range)+'%'
    if key=='record_lines':return str(int(c.values[key]))
    if key=='marker_style':return c.marker_style
    if key=='file_error':return c.file_info['error'].upper()[:54]
    if key in ('repeat','order'):
        choice=getattr(c,key);actual=c.file_info.get(key,choice)
        return choice+(' / ERROR' if c.file_info['phase']=='ERROR' and actual!=choice else ' / WAIT' if actual!=choice else '')
    if key=='warning_lead':return f'{c.values[key]:g}S'
    if key=='visuals_linked':return 'BOTH DECKS' if c.visuals_linked else 'INDIVIDUAL'
    if key=='route_error':return c.route_error
    if key=='source' and c.source_pending is not None:
        return 'DECK '+str(2-getattr(c,'deck_index',0)) if c.source_pending=='other' else c.source_pending.upper()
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
    if key in ('pan_x','pan_y'):return f'{c.camera_pan(key):+.1f}MM'
    if key=='latency':return f'{c.output_latency_us/1000:g}MS'
    if key=='travel':return 'REAL MM' if c.geometry.overview_scale else 'ANGLE'
    if key=='tracking':return 'STABILIZED' if c.tracking else 'DIRECT'
    if key=='monitors':return c.monitor_layout
    if key=='orientation':return 'FREE PAN' if c.geometry.pan_x or c.geometry.pan_y else ORIENTATION_LABELS[c.geometry.orientation]
    if key=='size':return str(c.geometry.size)+' IN'
    if key=='focus':return c.geometry.focus
    if key in ('width_mm','height_mm'):return f'{getattr(c.geometry,key):.2f}MM'
    if key in ('black_vinyl','beats','transport_bar','fader_bar','source_to_live','end_warning','ask_load','invert_pan'):return 'ON' if getattr(c,key) else 'OFF'
    if key in ('source','theme','cartridge','fader_curve'):return str(getattr(c,key)).upper()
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
    if c.marker_picker is not None:
        draw_marker_picker(d,c,t);draw_settings_help(d,c,t);return
    d.text(20,20,'SETTINGS',t['text'],2)
    if hasattr(c,'deck_index'):d.text(800,20,'DECK '+str(c.deck_index+1),t['accent'],2)
    title=SETTINGS_PAGES[c.settings_page];d.text(224,20,title,t['accent'],2)
    for page,(x,y,w,h) in enumerate(SETTINGS_TABS):
        d.rect(x,y,w,h,t['active'] if page==c.settings_page else t['panel'])
        d.text(x+14,y+20,SETTINGS_PAGES[page],t['accent'] if page==c.settings_page else t['dim'],2)
        if page==c.settings_page and c.settings_level=='CATEGORIES':d.rect(x,y,3,h,t['accent'])
    for key,(x,y,w,h) in settings_rows(c.settings_page):
        selected=key==c.focus and c.settings_level!='CATEGORIES'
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
        d.text(x+w-30,y+h-26,'?',t['accent'],2)
        if key=='theme':draw_palette_preview(d,c,t,x+w-146,y+10)
        if key=='marker_style':draw_marker_preview(d,c,c.marker_style,x+w-72,y+28,52)
        hint='TURN OP TO EDIT / SHIFT+PUSH: BACK' if selected and c.settings_level=='EDIT' else 'PUSH TO ENTER / SHIFT+PUSH: BACK' if selected else 'TAP TO OPEN' if key=='calibration' else 'DRAG TO ADJUST / TAP TO FOCUS' if key in RANGES else 'TAP TO CHANGE'
        d.text(x+18,y+h-20,hint,t['dim'],1)
    x,y,w,h=SETTINGS_CALIBRATE;d.rect(x,y,w,h,t['panel']);d.text(x+12,y+16,'CALIBRATE DISPLAY',t['dim'],1)
    legend='OP: CATEGORY / PUSH: ENTER / SHIFT+PUSH: CLOSE' if c.settings_level=='CATEGORIES' else 'OP: SETTING / PUSH: EDIT / SHIFT+PUSH: CATEGORIES' if c.settings_level=='ITEMS' else 'OP: EDIT / PUSH: DONE / SHIFT+PUSH: SETTINGS'
    if c.settings_level=='EDIT' and c.focus=='track':legend='OP: TRACK / PUSH: CUE / SHIFT+PUSH: SETTINGS'
    d.text(224,548,legend,t['accent'],1)
    if c.focus in NAMES and c.settings_level!='CATEGORIES':
        d.text(224,568,NAMES[c.focus]+' / '+value(c,c.focus),t['dim'],1)
    draw_settings_help(d,c,t)

def draw_palette_preview(d,c,t,x,y):
    """Preview the actual pressings of both decks using the render cache."""
    decks=getattr(c,'theme_decks',(c,))
    for index in (0,1):
        target=decks[index] if len(decks)==2 else c
        theme=target.theme;px=x+index*62
        d.text(px,y,'DECK '+str(index+1),t['dim'],1)
        if hasattr(d,'vinyl_preview_base'):
            d.blit(d.vinyl_preview_base,px,y+13,54,54)
            color=VINYL_COLORS['BLACK' if target.black_vinyl else vinyl_color(theme,index)]
            if color is not None:d.blit(d.vinyl_preview_tint,px,y+13,54,54,color=color)
        texture=getattr(d,'record_labels',{}).get(label_key(theme,index))
        if texture is not None:d.blit(texture,px+17,y+30,20,20)


def draw_encoder_popup(d,c,t):
    popup=c.encoder_popup
    if not popup or time.monotonic()>=popup[2]:return
    hardware,key,_=popup
    left,right=c.content_bounds;w=420;h=148 if key in ('source','route_error') else 114;x=(left+right-w)/2;y=190
    d.alpha_rect(x,y,w,h,t['ink'],210)
    d.alpha_rect(x,y,3,h,t['accent'],220)
    d.text(x+20,y+18,'INPUT ROUTE BLOCKED' if key=='route_error' else NAMES.get(key,key.upper()),t['dim'],2)
    label=value(c,key)
    d.text(x+20,y+55,label,t['text'],max(1,min(3,int((w-40)/(max(1,len(label))*6)))))

    if key in ('source','route_error'):
        if c.source_pending is not None:
            hint=c.source_preview_error+' / KEEP TURNING' if c.source_preview_error else 'PREVIEW / ACTIVE WHEN POPUP CLOSES'
            d.text(x+20,y+85,hint,t['accent'] if not c.source_preview_error else (232,90,70),1)
        lights=input_lights(c);spacing=min(28,(w-100)/max(1,len(lights)))
        left=x+w/2-(len(lights)-1)*spacing/2
        for i,(_,active) in enumerate(lights):
            cx=left+i*spacing;cy=y+108
            for radius,color in ((6,t['accent'] if active else t['dim']),(4,t['accent'] if active else t['panel'])):
                for dy in range(-radius,radius+1):
                    half=math.isqrt(radius*radius-dy*dy);d.rect(cx-half,cy+dy,half*2+1,1,color)
            if active:d.rect(cx-1,cy-2,2,2,t['text'])
            d.text(cx-3,y+122,str(i+1),t['accent'] if active else t['dim'],1)

def input_lights(c,choices=INPUT_CHOICES):
    current=c.source_pending or ('file' if c.file_info.get('mode') or c.file_info.get('desired') else c.source)
    return tuple((source,source==current) for source in choices)

def draw_load_question(d,c,t):
    if c.load_question is None:return
    d.alpha_rect(0,0,1024,600,t['ink'],170)
    d.rect(274,195,476,210,t['panel'])
    question=f'Deck {getattr(c,"deck_index",0)+1}: Load?'
    d.text(512-len(question)*6,231,question,t['text'],2)
    for yes,(x,y,w,h) in zip((True,False),LOAD_CONFIRM_BUTTONS):
        selected=yes==c.load_yes
        d.rect(x,y,w,h,t['active'] if selected else t['raised'])
        d.rect(x,y,w,3,t['accent'] if selected else t['raised'])
        label='Yes' if yes else 'No'
        d.text(x+(w-len(label)*12)/2,y+18,label,t['accent'] if selected else t['dim'],2)
    d.text(306,389,'OP SELECT / PUSH CONFIRM / SHIFT+PUSH CANCEL',t['dim'],1)
