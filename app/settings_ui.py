# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Readable grouped settings and transient, input-transparent encoder feedback."""
import json
from pathlib import Path
import time
import math
import textwrap
from file_timeline import track_mode
from popup_time import duration as popup_duration
from button_feedback import popup_opacity
from session import INPUT_CHOICES
from vinyl_colors import VINYL_COLORS
from controls import RANGES,DEFAULTS
from dj_eq import gain_label
from device_lights import LIGHT_RANGES
from crossfader import draw_curve,FADER_CURVES
from geometry import LOAD_CONFIRM_BUTTONS,SETTINGS_PAGES,SETTINGS_TABS,settings_keys,settings_rows,settings_tabs,settings_parent,SETTINGS_PARENTS,SETTINGS_SUBPAGES,SETTINGS_SUBPAGE_BAR,SETTINGS_AREAS,GLOBAL_PAGES,settings_help_rect,ORIENTATION_LABELS
from palette import THEMES,tint
from labels import label_key,vinyl_color
from settings_scope import scope
from scratch_markers import draw_marker_picker,draw_marker_preview

NAMES=dict(vinyl_advanced='ADVANCED VINYL',audio_advanced='ADVANCED AUDIO',playback_policy='PLAYBACK POLICY',live_guard='LIVE EDGE PROTECTION',cue_profile='USB PHONES BUFFER',cue_device='USB PHONES OUTPUT',cue_source='PHONES SOURCE',screen_saver_leds='DIM LEDS',screen_saver_type='TYPE',screen_saver_settings='SCREEN SAVER',screen_saver='ACTIVATE AFTER',hand_follow='HAND FOLLOW',popup_time='POPUP TIME',marker_position='MARKER POSITION',visual_quality='VISUAL QUALITY',fader_cut_cue='FADER CUT CUE',scratch_prediction='SCRATCH PREDICTION',hf_limiter='HF ENERGY LIMITER',queued_track='QUEUED NEXT',track_action='TRACK SELECT ACTION',scratch_response='SCRATCH RESPONSE',zoom_compensation='ZOOM-INDEPENDENT TRAVEL',copy_vinyl='COPY VINYL SETUP',scratch_guide='SCRATCH GUIDE',radius_lock='RADIUS LOCK',link_scope_gain='LINK GAIN',link_scope_window='LINK WINDOW',reset_all='RESET ALL SETTINGS',button_popups='BUTTON POPUPS',encoder_overlay='ENCODER OVERLAY',eq_type='EQ TYPE',eq_high='DJ HIGH',eq_mid='DJ MID',eq_low='DJ LOW',eq_trim='DJ TRIM',screen_brightness='SCREEN BRIGHTNESS',led_brightness='LED BRIGHTNESS',pitch_range="PITCH RANGE",black_vinyl="ALWAYS BLACK VINYL",invert_pan="INVERT PAN",ask_load="ASK BEFORE LOAD",record_lines="MARKER COUNT",marker_style="SCRATCH MARKER",file_error='FILE NOT READY',end_warning='TRACK END WARNING',warning_lead='WARNING LEAD',visuals_linked='CAMERA LINK',source_to_live='SOURCE TO LIVE',mix='DECK MIX',zoom='VINYL ZOOM',pan_x='PAN X',pan_y='PAN Y',source='INPUT SOURCE',input_gain='INPUT GAIN',monitor='LIVE LEVEL',latency='AUDIO BUFFER',beats='BEAT COUNTERS',pitch='PITCH',rpm='SPEED',torque='STARTUP',brake='BRAKE',level='VINYL TRIM',mass='RECORD MASS',slip='SLIPMAT',cartridge='PICKUP',tracking='TOUCH TRACK',size='RECORD SIZE',focus='CONTACT REGION',fader_curve='X-FADER CURVE',cut_lag='CUT LAG',scope_opacity='OVERLAY OPACITY',scope_gain='SCOPE GAIN',scope_time='SCOPE WINDOW',theme='SCHEME',monitors='MONITOR LAYOUT',transport_bar='TRANSPORT BAR',fader_bar='FADER BAR',width_mm='DISPLAY WIDTH',height_mm='DISPLAY HEIGHT',orientation='VIEW PRESET')
HINTS={
    'vinyl_advanced':'Per-deck tracking, hand-follow, radius lock and mechanical model. Defaults work without editing these. Shift+push returns to VINYL.',
    'audio_advanced':'Shared experimental scratch prediction and optional HF limiter. Neither is required for basic scratching. Shift+push returns to AUDIO.',
    'playback_policy':'Choose order and repeat together: forward, reverse or random; once, track loop or playlist loop. Shared across decks. Shift+MAC cycles the same nine choices.',
    'live_guard':'ON keeps free LIVE audio continuous at the recording front. LIVE LIMIT shows requested/actual speed; pitch stays saved. FILE/held scratches stay unchanged. OFF restores boundary fades.',
    'cue_profile':'FAST reduces cue delay. ROBUST adds buffering for difficult devices. Changes briefly restart cue only. USB phones can lag main in LIVE and FILE; outputs are not synchronized.',
    'cue_device':'Choose USB headphones on either USB-A port. OFF disables cue. Missing devices never replace main. Phones controls cue volume; built-in Phones follows main.',
    'cue_source':'MAIN follows the crossfade. DECK 1/2 is after EQ and trim, before crossfade and Master. Utility RIGHT1 edits cue. Shift+RIGHT1 is unassigned; use Shift+Operator for input.',
    'hand_follow':'CURRENT / experimental OBSERVER. Compare with the same PICKUP and prediction OFF. Per deck; edits apply next grab. OBSERVER estimates angle and speed together from touch cells.',
    'marker_position':'Place scratch markers on the outer grooves, inner grooves or record label. Shared by both decks. Rotation, marker count and the audio cue stay unchanged.',
    'scratch_prediction':'Experimental lead up to 6 ms above 0.5x speed; slow strokes bypass it. Bounded correction/track edges; no seek on grab. Shared; edits apply next grab.',
    'hf_limiter':'Tame strong treble above 4 kHz in the shared output. Both channels reduce together; bass stays in its own band. Peak protection stays on. Not a safe-volume guarantee.',
    'track_action':'LOAD NOW jumps to the confirmed track. QUEUE NEXT plays it after the current track. Shared by both decks; queues and playlists stay independent.',
    'scratch_response':'STANDARD uses calibrated angle. SPINDLE GUARD adds center-crossing protection. Zoom compensation is separate; old pixel-angle settings migrate to STANDARD.',
    'zoom_compensation':'ON keeps travel steady across zoom at the same relative radius. OFF follows the pictured record: one circle is one revolution. Nearer the spindle still turns farther.',
    'copy_vinyl':'Review copying pickup, hand follow, tracking, mass, slipmat, response, zoom compensation, radius lock and pitch range. Sources, mixer and cameras stay independent.',
    'reset_all':'Restore both decks, mixer, views and calibration. Brightness returns to 100%. Stops playback; recordings and loaded playlists stay. Confirmation starts at No.',
    'screen_brightness':'Set the shared screen backlight. The minimum keeps the screen visible. Starts at the current device level; edits are saved for this app.',
    'screen_saver_settings':'Open Display / Screen Saver. Adjust the shared idle timeout here. Tap the back bar or use Shift+Operator push from item navigation to return to Display.',
    'screen_saver_leds':'During any saver: DISABLED keeps normal LEDs; LEDS OFF extinguishes lamps; LOW uses 25% and MEDIUM 50% of normal brightness. Wake/exit restores the level. Lamp assignments stay unchanged.',
    'screen_saver_type':'BLANK keeps the backlight on. VINYL: three records, 33 RPM, faster bounce and drifting light. LIFE evolves and reseeds cells. Audio continues; touch/panel wakes the screen.',
    'screen_saver':'Idle timeout, default OFF. Starts the selected saver while audio continues. Touch/panel wakes it and consumes that gesture. Held controls prevent sleep. Master/Phones stay available.',
    'led_brightness':'Set the shared panel lamp brightness without changing which buttons are lit. Starts at the current device level; edits are saved for this app.',

    'link_scope_gain':'Use the same waveform display gain for both decks. Enabling copies this deck to the other. Audio levels are unchanged.',
    'link_scope_window':'Use the same waveform time window for both decks. Enabling copies this deck to the other. Audio playback is unchanged.',
    "pitch_range":"Set this deck's pitch range. The fader stays put: changing 8% to 10% turns +4% into +5%, and -4% into -5%.",
    'popup_time':'SHORT / MEDIUM / LONG. Value feedback: 0.8 / 1.4 / 2.5 s. Detailed values: 1.2 / 2 / 3.5 s. Errors: 2 / 3 / 5 s. Track previews: 3 / 5 / 8 s. Source application timing stays fixed.',
    'visual_quality':'PERFORMANCE and FULL show the same shared TECHNO vinyl and reflection. Both keep sharp labels and monitors. Audio and touch are unchanged. Frame rate depends on the view and workload.',
    'black_vinyl':"Make both records black while keeping their labels and TECHNO groove structure. Turn off to restore each scheme's vinyl colors.",
    'theme':'Choose the finish and coordinated vinyl colors for both decks. Each keeps distinct label artwork. Shared regardless of CAMERA LINK.',
    'record_lines':'Tap to cycle through 0-8 scratch markers, or drag/turn Operator to adjust. One follows a revolution easily; zero hides markers.',
    'radius_lock':'Use the first finger radius for scratch sensitivity and circular guides until all fingers lift. Per deck; changes apply on the next grab. Center holds stay protected.',
    'scratch_guide':'Show held touch points, spokes, center holds and circular paths. Same appearance with zoom compensation ON or OFF. Shared display only; does not change scratching.',
    'marker_style':"Choose the scratch marker's shape. Previews show one marker; Marker Count sets how many appear. This does not move your cue.",
    'end_warning':"Show a countdown and pulse on this deck's monitor as a file track approaches its end. Live recording is unaffected.",
    'warning_lead':'Choose how many source seconds before a track ends the warning starts. The countdown follows the record, including holds and reverse movement.',
    'visuals_linked':'Share zoom and pan between decks. Enabling copies the focused deck in both view framings. OFF shows separate deck controls. Sound settings stay independent.',
    'source_to_live':'After changing the recording input, move LIVE playback to fresh audio when ready. A held record waits for release. FILE playback stays in place.',
    'zoom':'Choose the displayed record size. 100% uses its real dimensions and your display calibration. Zoom changes framing, not playback.',


    'source':'OTHER DECK records its pre-fader signal, including FILE playback. Reciprocal capture needs an actual FILE head; returning both to LIVE is blocked. FILE keeps background recording.',
    'latency':'Choose the requested audio buffer. Smaller buffers allow less buffering; larger ones give more scheduling room. Reopen the app to apply.',
    'pitch':"Adjust this deck's speed above or below the selected RPM. The pitch range sets its limit. Shift gives fine adjustment and an exact zero.",
    'level':"Set this deck's vinyl level before mixing. Master and Phones remain your shared listening-volume controls.",
    'scope_opacity':'Fade monitors, bars, encoder panel and performance popups together. Shared; RIGHT7 edits, Shift is fine. At 0% these hide. Settings, browsers, help and confirmations stay readable.',
    'scope_gain':'Make the displayed waveform taller or shorter. This changes the display only, not the recorded or listening level.',
    'scope_time':'Choose how much audio time the waveform shows. A shorter window reveals detail; a longer one shows more context. Audio is unchanged.',
    'tracking':'CURRENT uses DIRECT or grid-aware STABILIZED. OBSERVER has its own estimator. Zoom compensation and radius affect both hand-follow modes.',
    'eq_type':'CLASSIC uses shelves and a mid bell, with -26 to +6 dB. ISOLATOR splits three bands with full kill and +6 dB boost. Shared type; positions stay fixed and changes fade smoothly.',
    'eq_high':'Adjust this deck high frequencies. Classic uses a 2.5 kHz shelf. Isolator uses the band above 2.5 kHz. Zero is flat; full left kills the Isolator band.',
    'eq_mid':'Adjust this deck middle frequencies. Classic uses a 1 kHz bell. Isolator covers 250 Hz to 2.5 kHz. Zero is flat; full left kills the Isolator band.',
    'eq_low':'Adjust this deck low frequencies. Classic uses a 250 Hz shelf. Isolator uses the band below 250 Hz. Zero is flat; full left kills the Isolator band.',
    'eq_trim':'Adjust this deck stereo level after DJ EQ, before crossfade and other-deck recording. Unity is 100%; zero mutes. This trim is independent of vinyl trim.',
    'cartridge':'DIGITAL plays cleanly. PHONO adds signed speed and RIAA. PHONO II adds cartridge loading and a 20 Hz low cut. PHONO III adds arm and stylus damping and soft overload.',
    'fader_curve':'SHARP gives fast cuts; EQUAL POWER smooth power fades; LINEAR straight fades. BLEND keeps the legacy center-unity response. Utility RIGHT2 selects; the line marks the active mix.',
    'cut_lag':'Choose the silent zone at each end of SHARP. This moves the opening point, not the slope; it still reaches full gain over 1% of total travel.',
    'width_mm':'Enter the lit display width in millimetres using the ruler. Calibration keeps actual-size artwork and touch coordinates aligned.',
    'height_mm':'Enter the lit display height in millimetres using the ruler. Calibration keeps actual-size artwork and touch coordinates aligned.',
    'rpm':'Choose the nominal platter speed. Pitch adjusts around this speed; changing RPM keeps the record position.',
    'torque':'Choose how quickly the motor reaches its speed. A shorter time gives a faster start; a longer time gives a gentler start.',
    'brake':'Choose how quickly the motor stops when Play is switched off. A shorter time stops sooner.',
    'mass':'Set the record mass used by the platter model. A heavier record changes how hand movement and motor force affect it.',
    'slip':'Set friction between record and platter. Higher values give more grip. Utility RIGHT8 edits this directly; Shift gives fine adjustment.',
    'input_gain':'Capture gain for analog, USB or other-deck input. FILE and existing history keep their levels. TOP5 edits vinyl trim; Utility RIGHT1 selects headphone cue.',
    'monitors':'Choose horizontal lanes or vertical edges. STACKED centers two half-height lanes, each as wide as one L/R lane, Deck 1 above Deck 2. OFF hides them.',
    'beats':'Show source BPM and the large BPM field. Tap it for Tap Tempo. USE TAPPED BPM affects only this deck; USE AUTO restores detection. Track/input changes restore AUTO.',
    'button_popups':'Show brief result messages for performance buttons. Settings has no popup. Shared across decks; turning this off leaves button actions active.',
    'encoder_overlay':'Show or hide the right-hand EQ/utility encoder panel. When visible it follows OVERLAY OPACITY. Physical encoders and the EQ bank button keep working when hidden.',
    'transport_bar':'Show or hide the lower motor and transport readout. The physical transport controls keep working when it is hidden.',
    'fader_cut_cue':'Below 20% gain, bold strips shrink toward silence and turn amber/red. CUT has a contrast badge. Shared visual cue respects overlay opacity. Off restores thin rails.',
    'fader_bar':'Show or hide the Deck 1/Deck 2 crossfade readout. The physical mixer fader remains active.',
    'size':'Choose the record diameter. This changes both its displayed size and the dimensions used for calibrated scratching.',
    'pan_x':'Move the focused deck left or right in record millimetres. Each deck keeps its own framing in the combined view.',
    'pan_y':'Move the focused deck up or down in record millimetres. This changes framing, not playback position.',


    'invert_pan':'Reverse the encoder direction for panning. This does not reverse scratching or audio playback.',
    'ask_load':'Ask before replacing the file record with a new selection. Cancel keeps the current record and transport.',

    'calibration':'Open the ruler to set the lit display size in millimetres. This aligns actual-size artwork and touch geometry.',
}
CHOICES=dict(live_guard='ON / OFF',cue_profile='FAST / ROBUST',cue_device='OFF / DETECTED USB AUDIO OUTPUTS',cue_source='MAIN / DECK 1 / DECK 2',screen_saver_leds='DISABLED / LEDS OFF / LOW INTENSITY / MEDIUM INTENSITY',screen_saver_type='BLANK / BOUNCING VINYL / GAME OF LIFE',screen_saver_settings='OPEN SCREEN SAVER SUBPAGE',screen_saver='OFF / 30 SEC / 1 / 3 / 5 / 10 / 15 / 20 / 30 MIN',hand_follow='CURRENT / OBSERVER (EXPERIMENTAL)',popup_time='SHORT / MEDIUM / LONG (DEFAULT MEDIUM)',radius_lock='OFF / ON',marker_position='OUTER / INNER / LABEL',visual_quality='PERFORMANCE / FULL',scratch_prediction='OFF / ON (EXPERIMENTAL)',hf_limiter='OFF / ON',track_action='LOAD NOW / QUEUE NEXT',scratch_response='STANDARD / SPINDLE GUARD',zoom_compensation='OFF / ON',copy_vinyl='REVIEW / APPLY OR CANCEL',scratch_guide='OFF / ON',link_scope_gain='OFF / ON',link_scope_window='OFF / ON',reset_all='CONFIRM RESET FOR BOTH DECKS',rpm='33.33 / 45 RPM',pitch_range='+/-8% / +/-10%',marker_style='LINE / STRIPE / ARROW / DOT / TAPE',
    theme='10 originals + DUB, BAUHAUS, RISOGRAPH, ORBITAL, INDUSTRIAL, ARCADE, SUGAR, 8BIT, TECHNO',cartridge='DIGITAL / PHONO / PHONO II / PHONO III',tracking='STABILIZED / DIRECT',
    eq_type='CLASSIC / ISOLATOR',
    latency='6 / 12 / 20 MS (REOPEN TO APPLY)',
    source='ANALOG / USB / OTHER DECK / FILE',
    fader_curve='BLEND / SHARP / EQUAL POWER / LINEAR',monitors='HORIZONTAL L/R / HORIZONTAL STACKED / VERTICAL LEFT / VERTICAL RIGHT / VERTICAL L/R / OFF',
    size='7 / 10 / 12 IN',
    visuals_linked='UNLINKED / LINKED',
    calibration='OPEN DISPLAY RULER')
for _key in ('black_vinyl','transport_bar','fader_bar','fader_cut_cue','encoder_overlay','button_popups','beats','source_to_live','end_warning','ask_load','invert_pan'):
    CHOICES[_key]='OFF / ON'

NAMES['camera_family']='EDIT VIEW'
HINTS['camera_family']='Edit SINGLE-deck or TWO DECKS framing without leaving Settings. Each view keeps its own framing. Linking shares zoom and pan between decks in both views.'
CHOICES['camera_family']='SINGLE / TWO DECKS'
from camera_settings import KEYS as CAMERA_KEYS,camera_field
for _key in CAMERA_KEYS:
    _field=camera_field(_key)
    NAMES[_key]=dict(zoom='ZOOM',pan_x='PAN X',pan_y='PAN Y',reset='RESET VIEW',actual='ACTUAL SIZE')[_field]
    HINTS[_key]=dict(zoom='Set the displayed record size for the chosen view. 100% is actual size. Audio position stays fixed; held contacts reanchor safely.',
        pan_x='Move the camera horizontally in record millimetres. This edits the chosen view; it does not scratch or move playback.',
        pan_y='Move the camera vertically in record millimetres. This edits the chosen view; it does not scratch or move playback.',
        reset='Fit the chosen view and center its camera. Linked applies the focused deck framing to both; unlinked edits only this column.',
        actual='Set this view to actual-size 100%. Pan stays put. Linked applies to both decks; otherwise only this column changes.')[_field]

def help_limits(c,key):
    if key in SETTINGS_SUBPAGES:return 'OPEN SUBPAGE / SHIFT+PUSH: BACK'
    if key=='playback_policy':return '3 ORDERS X ONCE / TRACK / PLAYLIST LOOP'
    if key=='cue_device':return c.cue_status
    if key=='cue_source':return 'MAIN / DECK 1 / DECK 2'
    if key.startswith('camera_') and key!='camera_family':
        from camera_settings import camera_field
        return dict(zoom='5% TO 100%',pan_x='-360 TO +360 MM',pan_y='-360 TO +360 MM',reset='RESTORE FRAMING',actual='100%')[camera_field(key)]
    if key in ('eq_low','eq_mid','eq_high'):return 'KILL TO +6 DB' if c.eq_type=='ISOLATOR' else '-26 TO +6 DB'
    if key in LIGHT_RANGES and c.lights is not None and key in c.lights.errors:return c.lights.errors[key][:116]
    if key in CHOICES:return CHOICES[key]
    if key not in RANGES:return ''
    low,high=c.parameter_range(key)
    def unit(v):
        if key=='pitch':return f'{v*100:+g}%'
        if key in ('level','cut','scope_opacity','screen_brightness','led_brightness','eq_trim'):return f'{v*100:g}%'
        if key=='zoom':return f'{v*100:g}%'
        if key=='mass':return f'{v*1000:g}G'
        if key=='scope_time':return f'{v/48:g}MS'
        if key in ('torque','brake','warning_lead'):return f'{v:g}S'
        if key in ('pan_x','pan_y','cut_lag','width_mm','height_mm'):return f'{v:g}MM'
        if key in ('input_gain','scope_gain'):return f'{v:g}X'
        return f'{v:g}'
    return unit(low)+' TO '+unit(high)

def help_default(c,key):
    if key.startswith('camera_') and key!='camera_family':
        from camera_settings import camera_field
        return dict(zoom='FIT TO VIEW',pan_x='0 MM',pan_y='0 MM').get(camera_field(key))
    """Factory defaults belong to parameters, not browser/actions or saved choices."""
    if key in ('eq_low','eq_mid','eq_high'):return '+0.0DB'
    if key in DEFAULTS:return numeric_value(key,DEFAULTS[key])
    if key=='source':return 'USB' if getattr(c,'deck_index',0)==1 else 'ANALOG'
    return dict(live_guard='ON',cue_profile='FAST',cue_device='OFF',cue_source='MAIN',screen_saver_leds='DISABLED',screen_saver_type='BLANK',screen_saver='OFF',hand_follow='CURRENT',popup_time='MEDIUM',radius_lock='OFF',marker_position='OUTER',visual_quality='PERFORMANCE',scratch_prediction='OFF',hf_limiter='OFF',track_action='LOAD NOW',camera_family='SINGLE',scratch_response='STANDARD',zoom_compensation='ON',scratch_guide='ON',link_scope_gain='OFF',link_scope_window='OFF',scope_style='SIMPLE',pitch_range='+/- 8%',marker_style='LINE',theme='SILVER',
        black_vinyl='OFF',tracking='STABILIZED',cartridge='DIGITAL',
        eq_type='CLASSIC',latency='6MS',fader_curve='BLEND',monitors='HORIZONTAL L/R',
        transport_bar='ON',fader_bar='ON',fader_cut_cue='ON',encoder_overlay='ON',button_popups='ON',beats='ON',source_to_live='OFF',
        end_warning='ON',ask_load='ON',invert_pan='OFF',visuals_linked='UNLINKED',
        size='12 IN',playback_policy='FORWARD',zoom='FIT TO VIEW',
        pan_x='0MM',pan_y='0MM',width_mm='154MM',height_mm='86MM').get(key)


def draw_settings_help(d,c,t):
    key=c.settings_help_key()
    if key is None:return
    x,y,w,h=settings_help_rect(c.settings_page,key,c.marker_picker is not None,c)
    border=(23,98,153) if sum(t['ink'])>384 else (105,185,246)
    d.rect(x+4,y+4,w,h,t['ink']);d.rect(x,y,w,h,t['raised'])
    d.rect(x,y,w,36,tint(t['raised'],border,.15))
    for rx,ry,rw,rh in ((x,y,w,2),(x,y+h-2,w,2),(x,y,2,h),(x+w-2,y,2,h)):
        d.rect(rx,ry,rw,rh,border)
    d.text(x+14,y+11,'HELP / '+NAMES.get(key,'DISPLAY CALIBRATION'),border,2)
    d.text(x+w-25,y+10,'?',border,2)
    current='OPEN RULER' if key=='calibration' else value(c,key)
    if key=='marker_style' and c.marker_picker is not None:
        from scratch_markers import MARKER_STYLES
        current=MARKER_STYLES[c.marker_picker]+' PREVIEW / SAVED '+c.marker_style
    default=help_default(c,key)
    summary=scope(key,c)+' / Now: '+current+(' / Default: '+default if default is not None else '')
    for row,line in enumerate(textwrap.wrap(summary,40)):
        d.text(x+14,y+50+row*18,line,t['text'],2)
    for row,line in enumerate(textwrap.wrap(HINTS[key],40)):
        d.text(x+14,y+98+row*18,line,t['text'],2)
    for row,line in enumerate(textwrap.wrap('Values: '+help_limits(c,key),40)):
        d.text(x+14,y+200+row*18,line,border,2)
    d.text(x+14,y+264,'Tap to close / ? toggles help',t['dim'],1.5)


def value(c,key):
    if key in SETTINGS_SUBPAGES:return 'OPEN >'
    if key=='live_guard':return 'ON' if c.live_guard else 'OFF'
    if key=='cue_profile':return c.cue_profile
    if key=='cue_source':return c.cue_source
    if key=='cue_device':
        from usb_cue import choices
        return next(d['label'] for d in choices(c) if d['id']==c.cue_device)
    if key=='queued_track':
        index=c.file_info.get('queued_track');index=c.file_info.get('selected',0) if index is None else index
        names=c.file_info.get('names',())
        return str(index+1)+': '+(names[index] if 0<=index<len(names) else 'PREPARING')
    if key=='track_action':return c.track_action
    if key=='camera_family':return c.camera_family
    if key.startswith('camera_'):
        from camera_settings import camera_field,value as camera_value
        field=camera_field(key)
        if field=='reset':return 'FIT TO VIEW'
        if field=='actual':return '100%'
        number=camera_value(c,key)
        return f'{number*100:.0f}%' if field=='zoom' else f'{number:+.1f} MM'
    if key=='copy_vinyl':return 'COPY TO DECK '+str(2-getattr(c,'deck_index',0))
    if key=='reset_all':return 'RESTORE DEFAULTS'
    if key=='pitch_range':return '+/- '+str(c.pitch_range)+'%'
    if key=='record_lines':return str(int(c.values[key]))
    if key=='marker_position':return c.marker_position
    if key=='marker_style':return c.marker_style
    if key=='file_error':return c.file_info['error'].upper()[:54]
    if key=='playback_policy':
        choice=track_mode(c.repeat,c.order)
        pending=(c.repeat,c.order)!=(c.file_info.get('repeat',c.repeat),c.file_info.get('order',c.order))
        return choice+(' / ERROR' if c.file_info['phase']=='ERROR' and pending else ' / WAIT' if pending else '')
    if key=='warning_lead':return f'{c.values[key]:g}S'
    if key.startswith('link_scope_'):return 'ON' if getattr(c,key) else 'OFF'
    if key=='visuals_linked':return 'LINKED' if c.visuals_linked else 'UNLINKED'
    if key=='route_error':return c.route_error
    if key=='source' and c.source_pending is not None:
        return 'DECK '+str(2-getattr(c,'deck_index',0)) if c.source_pending=='other' else c.source_pending.upper()
    if key=='source' and (c.file_info['mode'] or c.file_info['desired']):
        return 'FILE' if c.file_info['mode'] else 'FILE / WAIT'
    if key=='mix':return f'{c.values[key]*100:.0f}% DECK 2'
    if key=='source' and c.source=='other':return 'DECK '+str(2-getattr(c,'deck_index',0))
    if key=='zoom':return f'{c.zoom_value*100:.0f}%'
    if key in ('pan_x','pan_y'):return f'{c.camera_pan(key):+.1f}MM'
    if key=='latency':return f'{c.output_latency_us/1000:g}MS'
    if key=='scratch_prediction':return ('ON' if c.scratch_prediction else 'OFF')+(' / NEXT GRAB' if c.record_members() and c.scratch_prediction!=c.scratch_prediction_active else '')
    if key=='hf_limiter':return 'ON' if c.hf_limiter else 'OFF'
    if key=='eq_type':return c.eq_type
    if key in ('eq_high','eq_mid','eq_low'):return gain_label(c.values[key],c.eq_type)
    if key=='scratch_response':return c.geometry.scratch_response
    if key=='radius_lock':return ('ON' if c.radius_lock else 'OFF')+(' / NEXT GRAB' if c.record_members() and c.radius_lock!=(c.locked_radius_mm is not None) else '')
    if key=='zoom_compensation':return ('ON' if c.requested_zoom_compensation else 'OFF')+(' / NEXT GRAB' if c.pending_zoom_compensation is not None else '')
    if key=='hand_follow':return c.hand_follow+(' / NEXT GRAB' if c.record_members() and c.hand_follow!=c.hand_follow_active else '')
    if key=='tracking':return 'STABILIZED' if c.tracking else 'DIRECT'
    if key=='scope_style':return c.scope_style
    if key=='screen_saver_leds':return 'LEDS OFF' if c.screen_saver_leds=='OFF' else c.screen_saver_leds
    if key=='screen_saver_type':return c.screen_saver_type
    if key in SETTINGS_SUBPAGES:return 'OPEN / '+value(c,'screen_saver')
    if key=='screen_saver':
        return 'OFF' if not c.screen_saver else '30 SEC' if c.screen_saver==30 else f'{c.screen_saver//60} MIN'
    if key in LIGHT_RANGES:
        if c.lights is not None and key in c.lights.errors:return 'RETRY / '+('NOT APPLIED' if key in c.lights.changes else 'UNAVAILABLE')
        return f'{c.lights.values[key]*100:.1f}%' if c.lights is not None and key in c.lights.values else 'NOT AVAILABLE'
    if key=='monitors':return 'HORIZONTAL L/R' if c.monitor_layout=='HORIZONTAL' else c.monitor_layout
    if key=='orientation':return 'FREE PAN' if c.geometry.pan_x or c.geometry.pan_y else ORIENTATION_LABELS[c.geometry.orientation]
    if key=='size':return str(c.geometry.size)+' IN'
    if key=='focus':return c.geometry.focus
    if key in ('width_mm','height_mm'):return f'{getattr(c.geometry,key):.2f}MM'
    if key in ('scratch_guide','black_vinyl','beats','transport_bar','fader_bar','fader_cut_cue','encoder_overlay','button_popups','source_to_live','end_warning','ask_load','invert_pan'):return 'ON' if getattr(c,key) else 'OFF'
    if key in ('visual_quality','popup_time','source','theme','cartridge','fader_curve'):return str(getattr(c,key)).upper()
    return numeric_value(key,c.values[key])

def numeric_value(key,v):
    if key=='record_lines':return str(int(v))
    if key=='warning_lead':return f'{v:g}S'
    if key=='pitch':return f'{v*100:+.2f}%'
    if key=='rpm':return '33.33' if v<40 else '45.00'
    if key in ('torque','brake'):return f'{v:.2f}S'
    if key in ('monitor','level','cut','scope_opacity','eq_trim'):return f'{v*100:.0f}%'
    if key=='scope_time':return f'{v/48:.1f}MS'
    if key in ('scope_gain','input_gain'):return f'{v:.2f}X'
    if key=='mass':return f'{v*1000:.1f}G'
    if key=='cut_lag':return f'{v:.2f}MM'
    return f'{v:.3f}'

def release_info(root):
    version=root/'VERSION'
    if root.name=='app' and not version.exists():version=root.parent/'VERSION'
    try:release=version.read_text().strip() or 'UNKNOWN'
    except OSError:release='UNKNOWN'
    try:
        identity=json.loads((root/'bundle.json').read_text())['identity']
        build=identity[:12] if isinstance(identity,str) and len(identity)==64 else 'UNKNOWN'
    except FileNotFoundError:build='UNPACKAGED'
    except (OSError,ValueError,TypeError,KeyError):build='UNKNOWN'
    return release,build

RELEASE,BUILD=release_info(Path(__file__).resolve().parent)

def about_stats(c):
    deck=getattr(c,'last_deck_stats',None)
    output=getattr(c,'main_stats',None)
    performance='NEED 30 FRAMES IN DECK VIEW'
    if deck:
        fps,late,total=deck
        performance=f'{fps:.1f} FPS / {late} OF {total} OVER 20 MS'
    audio='WAITING FOR OUTPUT'
    if output:
        active,frames,xruns=output
        buffer=f'{frames/48:.1f} MS' if frames>0 else 'UNKNOWN'
        if not active:buffer='INACTIVE'
        unit='XRUN' if xruns==1 else 'XRUNS'
        audio=f'{buffer} / {xruns} {unit} SINCE OPEN'
    return performance,audio


def draw_about(d,c,t):
    d.rect(224,100,772,426,t['panel'])
    d.rect(224,100,4,426,t['accent'])
    d.text(256,134,'CUTGLASS FOR GR-2',t['accent'],4)
    d.rect(256,194,708,2,t['raised'])
    rows=(('RELEASE',RELEASE),('BUILD',BUILD),('AUTHOR','sdkboi'),
          ('LICENSE','Careware Source-Available 1.0'),
          ('PROJECT HOME','https://github.com/patois/cutglass-gr2'))
    for i,(label,detail) in enumerate(rows):
        y=218+i*39
        d.text(256,y,label,t['dim'],2)
        d.text(460,y,detail,t['text'],2 if len(detail)<=42 else 1)
    d.rect(256,416,708,2,t['raised'])
    for y,label,detail in zip((442,482),('LAST DECK VIEW','MAIN BUFFER'),about_stats(c)):
        d.text(256,y,label,t['dim'],2)
        d.text(460,y,detail,t['accent'],2 if len(detail)<=42 else 1)
    d.text(224,548,'OP: CATEGORY / SHIFT+PUSH: CLOSE',t['accent'],1)

def draw_settings(d,c,t):
    if c.marker_picker is not None:
        draw_marker_picker(d,c,t);draw_settings_help(d,c,t);return
    d.text(20,20,'SETTINGS',t['text'],2)
    area=None if c.settings_page in GLOBAL_PAGES else getattr(c,'deck_index',0)
    for target,label,(x,y,w,h) in zip((None,0,1),('GLOBAL','DECK 1','DECK 2'),SETTINGS_AREAS):
        d.rect(x,y,w,h,t['active'] if target==area else t['panel'])
        d.text(x+(w-len(label)*12)/2,y+14,label,t['accent'] if target==area else t['dim'],2)
    title=SETTINGS_PAGES[c.settings_page];d.text(224,20,title,t['accent'],2)
    for page,(x,y,w,h) in settings_tabs(c.settings_page):
        d.rect(x,y,w,h,t['active'] if page==settings_parent(c.settings_page) else t['panel'])
        d.text(x+14,y+20,SETTINGS_PAGES[page],t['accent'] if page==settings_parent(c.settings_page) else t['dim'],2)
        if page==settings_parent(c.settings_page) and c.settings_level=='CATEGORIES':d.rect(x,y,3,h,t['accent'])
    if title=='ABOUT':
        draw_about(d,c,t);return
    if c.settings_page in SETTINGS_PARENTS:
        x,y,w,h=SETTINGS_SUBPAGE_BAR
        d.rect(x,y,w,h,t['panel']);d.text(x+18,y+7,'< '+SETTINGS_PAGES[settings_parent(c.settings_page)]+' / BACK',t['dim'],2)
    for key,(x,y,w,h) in settings_rows(c.settings_page,c):
        selected=key==c.focus and c.settings_level!='CATEGORIES'
        d.rect(x,y,w,h,t['raised'] if selected else t['panel'])
        d.rect(x,y,3,h,t['accent'] if selected else t['raised'])
        if key in SETTINGS_SUBPAGES:
            d.text(x+18,y+7,NAMES[key],t['accent'] if selected else t['dim'],2)
            d.text(x+360,y+7,value(c,'screen_saver')+' / OPEN >' if key=='screen_saver_settings' else 'OPEN >',t['text'],2)
            d.text(x+w-30,y+2,'?',t['accent'],2)
            continue
        name='DISPLAY CALIBRATION' if key=='calibration' else NAMES[key]
        label='OPEN RULER' if key=='calibration' else value(c,key)
        d.text(x+18,y+(6 if h<64 else 12 if c.settings_page==5 or h<80 else 18),name,t['accent'] if selected else t['dim'],2)
        scale=(2 if h<128 else 3) if len(label)<=18 else 2;columns=max(1,(w-36)//(6*scale))
        lines=[label[:columns]]
        if len(label)>columns:
            tail=label[columns:columns*2]
            if len(label)>columns*2:tail=tail[:-2]+'..'
            lines.append(tail)
        for line,text in enumerate(lines):d.text(x+18,y+(25 if h<64 else 30 if h<80 else 34 if c.settings_page==5 else 42 if h<128 else 52)+22*line,text,t['text'],scale)
        d.text(x+w-30,y+h-26,'?',t['accent'],2)
        if key=='fader_curve':draw_curve(d,c,t,x+w-134,y+22,112,55)
        if key=='theme':draw_palette_preview(d,c,t,x+w-146,y+10,36 if h<90 else 54)
        if key=='marker_style':draw_marker_preview(d,c,c.marker_style,x+w-72,y+28,36 if h<90 else 52)
        hint='TURN OP TO EDIT / SHIFT+PUSH: BACK' if selected and c.settings_level=='EDIT' else 'SHIFT+OP: FINE / PUSH: EDIT' if selected and (key in RANGES or key.startswith('camera_') and not key.endswith(('_reset','_actual')) and key!='camera_family') else 'PUSH TO ENTER / SHIFT+PUSH: BACK' if selected else 'TAP TO REVIEW' if key=='copy_vinyl' else 'TAP TO OPEN' if key=='calibration' else 'TAP TO CYCLE / DRAG TO ADJUST' if key=='record_lines' else 'DRAG TO ADJUST / TAP TO FOCUS' if (key in RANGES or key.startswith('camera_') and not key.endswith(('_reset','_actual')) and key!='camera_family') else 'TAP TO CHANGE'
        if c.settings_page!=5 and not (h<90 and len(lines)>1):d.text(x+18,y+h-(10 if h<64 else 20),hint,t['dim'],1)
    if c.settings_page==0:
        from live_edge import feedback
        states=getattr(c,'deck_states',());index=getattr(c,'deck_index',0)
        limit=feedback(states[index]) if len(states)>index else None
        if limit:
            d.text(224,410,limit[0],t['accent'],2)
            d.text(224,438,limit[1],t['text'],2)
    if c.settings_page==8:
        d.text(224,530,'USB PHONES: '+c.cue_status,t['accent'],2)
        d.text(224,584,'USB PHONES CAN LAG MAIN IN LIVE AND FILE. NOT SAMPLE-SYNCHRONIZED.',t['dim'],1)
    if c.settings_page==11:
        description={'BLANK':'BLACK IMAGE. THE LCD BACKLIGHT STAYS ON.',
                     'BOUNCING VINYL':'THREE RECORDS; FASTER BOUNCE, 33 RPM, GENTLE LIGHT.',
                     'GAME OF LIFE':"CONWAY'S GAME OF LIFE; REPEATING PATTERNS RESEED."}[c.screen_saver_type]
        d.text(224,390,description,t['text'],2)
        d.text(224,420,'ALL TYPES KEEP THE LCD BACKLIGHT ON.',t['dim'],2)
        d.text(224,448,'AUDIO CONTINUES. TOUCH/PANEL INPUT WAKES THE SCREEN.',t['dim'],2)
        if c.screen_saver_leds!='DISABLED' and c.lights is not None and not c.lights.saver_supported:
            d.text(224,476,'SAVER LIGHTING NEEDS AN UPDATED LAUNCHER.',t['accent'],2)
        elif c.lights is not None and getattr(c.lights,'saver_error',None):
            d.text(224,476,'LIGHTING: '+c.lights.saver_error[:50],t['accent'],2)
    legend='OP: CATEGORY / PUSH: ENTER / SHIFT+PUSH: CLOSE' if c.settings_level=='CATEGORIES' else 'OP: SETTING / SHIFT+TURN: FINE / PUSH: EDIT / SHIFT+PUSH: BACK' if c.settings_level=='ITEMS' else 'OP: EDIT / PUSH: DONE / SHIFT+PUSH: SETTINGS'
    d.text(224,548,legend,t['accent'],1)
    if c.focus in NAMES and c.settings_level!='CATEGORIES':
        detail='GLOBAL LINK / CAMERA ZOOM AND PAN ONLY' if c.focus=='visuals_linked' else scope(c.focus,c)+' / '+NAMES[c.focus]+' / '+value(c,c.focus)
        d.text(224,568,detail,t['dim'],1)
    draw_settings_help(d,c,t)

def draw_palette_preview(d,c,t,x,y,size=54):
    """Preview the actual pressings of both decks using the render cache."""
    decks=getattr(c,'theme_decks',(c,))
    for index in (0,1):
        target=decks[index] if len(decks)==2 else c
        theme=target.theme;px=x+index*62
        d.text(px,y+6,'DECK '+str(index+1),t['dim'],1)
        if theme=='TECHNO' and hasattr(d,'saver_records'):
            from techno_art import preview
            preview(d,index,px,y+13,size)
        elif hasattr(d,'theme_materials') and label_key(theme,index) in d.theme_materials:
            from pixel_material import reference_preview
            reference_preview(d,label_key(theme,index),px,y+13,size,black=target.vinyl_color=='BLACK' and vinyl_color(theme,index)!='BLACK',performance=getattr(c,'visual_quality','PERFORMANCE')=='PERFORMANCE')
        elif theme in ('ARCADE','8BIT') and hasattr(d,'pixel_material'):
            from pixel_material import preview
            preview(d,px,y+13,size)
        elif theme in ('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL') and hasattr(d,'print_material'):
            from pixel_material import preview
            preview(d,px,y+13,size,printed=True,tint=(255,255,255) if target.theme=='ORBITAL' and target.vinyl_color!='BLACK' else VINYL_COLORS.get(target.vinyl_color) or (30,32,34),orbital=target.theme=='ORBITAL' and target.vinyl_color!='BLACK')
        elif hasattr(d,'vinyl_preview_base'):
            d.blit(d.vinyl_preview_base,px,y+13,size,size)
            color=VINYL_COLORS['BLACK' if target.black_vinyl else vinyl_color(theme,index)]
            if color is not None:d.blit(d.vinyl_preview_tint,px,y+13,size,size,color=color)
        texture=getattr(d,'record_labels',{}).get(label_key(theme,index))
        if texture is not None and theme!='TECHNO':
            from labels import paper_radius
            label_size=size*paper_radius()/180*108/104
            d.blit(texture,px+(size-label_size)/2,y+13+(size-label_size)/2,label_size,label_size)


def middle_fit(text,columns):
    """Keep both track numbers and distinguishing mix names or suffixes."""
    if len(text)<=columns:return text
    if columns<5:return text[:columns]
    tail=(columns-2)//3
    return text[:columns-tail-2]+'..'+text[-tail:]

def popup_value(d,x,y,width,label,color,*,lines=2,scale=3):
    label=label.upper()
    columns=int(width//6)
    if len(label)<=columns//2 and scale>=2:
        d.text(x,y,label,color,min(scale,columns//max(1,len(label))))
        return
    # Prefer two legible rows over one row of tiny lettering.
    if scale>=1.5 and len(label)<=2*int(width//9):
        columns=int(width//9);lines=2;scale=1.5;step=16
    else:scale=1;step=11
    label=middle_fit(label,lines*columns)
    for row in range(lines):
        if len(label)<=columns:
            d.text(x,y+row*step,label,color,scale)
            break
        # Prefer word boundaries without pushing the tail past the last row.
        first=max(1,len(label)-(lines-row-1)*columns)
        cut=label.rfind(' ',first,columns+1)
        if cut<0:cut=columns
        d.text(x,y+row*step,label[:cut],color,scale)
        label=label[cut:].lstrip()

def popup_bounds(c,key):
    left,right=c.content_bounds
    if key=='track':w=min(560,right-left-24);y,h=150,264
    elif key=='quick':w=min(460,right-left-24);y,h=180,132
    else:w=420;y,h=190,214 if key in ('source','route_error','fader_curve') else 114
    return (left+right-w)/2,y,w,h

def draw_track_preview(d,c,t,bounds=None):
    """Five fixed rows keep the press-owned candidate centered; no touch capture."""
    info=c.file_info;names=info.get('names',());selected=info.get('selected',0)
    x,y,w,h=bounds or popup_bounds(c,'track')
    d.alpha_rect(x,y,w,h,t['ink'],255)
    d.alpha_rect(x,y,3,h,t['accent'],255)
    d.text(x+20,y+16,'FILE TRACKS / DECK '+str(getattr(c,'deck_index',0)+1),t['dim'],2)
    # Show each track once on short lists, keeping the candidate centered.
    count=min(5,len(names))
    for row in range(count):
        offset=row-(count-1)//2
        index=(selected+offset)%len(names);ry=y+49+(offset+2)*32
        strength=(1.,.62,.32)[abs(offset)]
        color=tuple(round(bg+(fg-bg)*strength) for bg,fg in zip(t['ink'],t['text']))
        d.alpha_rect(x+13,ry-3,w-26,30,t['active'] if offset==0 else t['ink'],round(220*strength))
        if offset==0:d.alpha_rect(x+13,ry-3,3,30,t['accent'],255)
        badge='PLAY' if index==info.get('current') else ''
        if index==info.get('queued_track'):badge+=' NEXT' if badge else 'NEXT'
        text=str(index+1)+': '+names[index];scale=2 if offset==0 else 1.5
        columns=int((w-114)/(6*scale));text=middle_fit(text.upper(),columns)
        d.text(x+24,ry+4,text,color,scale)
        if badge:d.text(x+w-82,ry+8,badge,t['accent'] if offset==0 else color,1)
    d.text(x+20,y+222,'OP: SELECT / PUSH: '+c.track_action,t['accent'],1)
    d.text(x+20,y+241,f"PRESET: CANCEL / CLOSES AFTER {popup_duration(c,'track'):g}S IDLE",t['dim'],1)

def draw_compensation_feedback(d,c,t,until):
    # Read-only performance feedback: no hit region, chooser or capture.
    if c.view!=0:return
    active='ON' if c.geometry.compensates_zoom else 'OFF'
    requested='ON' if c.requested_zoom_compensation else 'OFF'
    label='D'+str(getattr(c,'deck_index',0)+1)+' ZOOM-INDEPENDENT TRAVEL '+active
    if c.pending_zoom_compensation is not None:label+=' > '+requested+' / NEXT GRAB'
    from tempo_ui import upper_feedback_bounds
    x,width=upper_feedback_bounds(c,len(label)*9+24)
    scale=min(1.5,(width-24)/(6*len(label)))
    now=time.monotonic()
    y=44
    if getattr(c,'scene_view',0)==2:
        # Keep both deck selection badges clear even when a button result
        # is still visible from a previous action.
        # Anchor to the start so the message stays put as the older one fades.
        started=until-popup_duration(c,'brief')
        y=172 if c.button_popups and c.button_popup and started<c.button_popup[2] else 78
    fade=max(0,min(1,(until-now)/.25))
    opacity=fade*c.values['scope_opacity']
    if opacity<=0:return
    with popup_opacity(d,opacity,(x,y,width,30)):
        d.alpha_rect(x,y,width,30,t['ink'],255)
        d.text(x+12,y+9,label,t['accent'],scale)

def draw_last_setting_popup(d,c,t,popup,bounds):
    from last_setting import popup_content
    name,label,detail=popup_content(c,popup)
    x,y,w,_=bounds
    d.alpha_rect(x,y,w,132,t['ink'],255);d.alpha_rect(x,y,3,132,t['accent'],255)
    d.text(x+20,y+18,name,t['dim'],max(1,min(2,int((w-40)/(max(1,len(name))*6)))))
    popup_value(d,x+20,y+53,w-40,label,t['text'],lines=3)
    d.text(x+20,y+108,detail,t['accent'],1)


def draw_encoder_popup(d,c,t):
    if time.monotonic()<getattr(c,'settings_popup_after',0):return
    quick=getattr(c,'quick_setting_popup',None)
    if quick and time.monotonic()<quick['deadline']:
        if c.view==2:return
        if c.values['scope_opacity']>0:
            bounds=popup_bounds(c,'quick')
            with popup_opacity(d,c.values['scope_opacity'],bounds):draw_last_setting_popup(d,c,t,quick,bounds)
        return
    popup=c.encoder_popup
    if not popup or time.monotonic()>=popup[2]:return
    if c.view==2 and popup[1]=='source' and popup[0] and popup[0].startswith('DECK'):return
    if popup[1]=='zoom_compensation':draw_compensation_feedback(d,c,t,popup[2]);return
    opacity=c.values['scope_opacity']
    if opacity<=0:return
    # The input thread may switch from a knob to a track while SDL
    # changes targets. Keep the chosen popup and its copy bounds together.
    bounds=popup_bounds(c,popup[1])
    with popup_opacity(d,opacity,bounds):_draw_encoder_popup(d,c,t,popup,bounds)


def _draw_encoder_popup(d,c,t,popup,bounds):
    hardware,key,_=popup
    if key=='track':draw_track_preview(d,c,t,bounds);return
    x,y,w,h=bounds
    d.alpha_rect(x,y,w,h,t['ink'],255)
    d.alpha_rect(x,y,3,h,t['accent'],255)
    d.text(x+20,y+18,'INPUT ROUTE BLOCKED' if key=='route_error' else NAMES.get(key,key.upper()),t['dim'],2)
    target=c
    if hardware and hardware.startswith('DECK'):
        target=getattr(c,'theme_decks',(c,c))[int(hardware[-1])-1]
        d.text(x+w-45,y+22,hardware[:1]+hardware[-1],t['accent'],1)
    label=value(target,key)
    popup_value(d,x+20,y+55,w-40,label,t['text'],lines=3)

    if key in ('source','route_error','fader_curve'):
        draw_choice_cards(d,target,t,key,x+20,y+91,w-40,89)
        if key=='fader_curve':hint='ACTIVE CURVE / APPLIED IMMEDIATELY'
        elif key=='route_error':hint='INPUT UNCHANGED / CHOOSE ANOTHER SOURCE'
        elif target.source_preview_error:hint=target.source_preview_error+' / KEEP TURNING'
        elif target.source_pending is not None:hint='OP SELECT / PUSH TO APPLY' if target.source_manual else 'PREVIEW / APPLIES WHEN POPUP CLOSES'
        else:hint='ACTIVE INPUT'
        popup_value(d,x+20,y+(194 if len(hint)<=63 else 186),w-40,hint,
                    t['accent'] if not target.source_preview_error else (232,90,70),scale=1)


def popup_choices(c,key):
    if key=='fader_curve':
        return tuple((curve,curve,curve==c.fader_curve,False) for curve in FADER_CURVES)
    active='file' if c.file_info['mode'] else c.source
    labels=dict(analog='ANALOG',usb='USB',other='DECK '+str(2-getattr(c,'deck_index',0)),file='FILE')
    return tuple((source,labels[source],source==active,source==c.source_pending) for source in INPUT_CHOICES)


def draw_choice_cards(d,c,t,key,x,y,w,h):
    choices=popup_choices(c,key);gap=6;width=(w-gap*(len(choices)-1))/len(choices)
    for i,(ident,label,active,preview) in enumerate(choices):
        left=x+i*(width+gap);edge=t['accent'] if preview or active else t['dim']
        d.rect(left,y,width,h,t['raised'] if active else t['panel'])
        for rect in ((left,y,width,1),(left,y+h-1,width,1),(left,y,1,h),(left+width-1,y,1,h)):d.rect(*rect,edge)
        d.text(left+(width-len(label)*6)/2,y+7,label,t['text'] if active or preview else t['dim'],1)
        if key=='fader_curve':draw_curve(d,c,t,left+5,y+24,width-10,39,curve=ident,show_position=active)
        elif key=='zoom_compensation':
            for row,(name,length) in enumerate((('100%',32),('50%',32 if ident else 64))):
                yy=y+27+row*18;d.text(left+12,yy,name,t['dim'],1)
                d.rect(left+55,yy+1,min(length,width-67),5,t['accent'] if active or preview else t['dim'])
        else:
            token=dict(analog='IN',usb='USB',other='D'+str(2-getattr(c,'deck_index',0)),file='FILE')[ident]
            d.text(left+(width-len(token)*12)/2,y+31,token,t['accent'] if active else t['text'] if preview else t['dim'],2)
        if active:d.rect(left+3,y+h-5,width-6,3,t['accent'])
        state='NEXT GRAB' if preview and key=='zoom_compensation' else 'ACTIVE' if active else 'PREVIEW' if preview else ''
        if state:d.text(left+(width-len(state)*6)/2,y+h-19,state,edge,1)

def input_lights(c,choices=INPUT_CHOICES):
    current=c.source_pending or ('file' if c.file_info.get('mode') or c.file_info.get('desired') else c.source)
    return tuple((source,source==current) for source in choices)

def draw_load_question(d,c,t):
    if c.load_question is None:return
    d.alpha_rect(0,0,1024,600,t['ink'],170)
    d.rect(274,195,476,210,t['panel'])
    if c.question_kind=='vinyl_copy':
        draw_vinyl_copy_question(d,c,t);return
    reset=c.question_kind=='reset'
    deleting=c.question_kind=='bookmark_delete'
    question='Delete bookmark?' if deleting else 'Reset all settings?' if reset else f'Deck {getattr(c,"deck_index",0)+1}: '+('Append files?' if c.question_kind=='append' else 'Replace playlist?')
    d.text(512-len(question)*6,231,question,t['text'],2)
    if reset:
        d.text(296,265,'Both decks, mixer, views and calibration.',t['dim'],1)
        d.text(296,280,'Stops playback. Audio files/playlists stay.',t['dim'],1)
        d.text(296,295,'Brightness returns to 100%.',t['dim'],1)
    if deleting:
        path=str(c.load_question[0])
        d.text(296,265,path[-70:],t['dim'],1)
        d.text(296,285,'Only the shortcut is removed.',t['dim'],1)
    for yes,(x,y,w,h) in zip((True,False),LOAD_CONFIRM_BUTTONS):
        selected=yes==c.load_yes
        d.rect(x,y,w,h,t['active'] if selected else t['raised'])
        d.rect(x,y,w,3,t['accent'] if selected else t['raised'])
        label='Yes' if yes else 'No'
        d.text(x+(w-len(label)*12)/2,y+18,label,t['accent'] if selected else t['dim'],2)
    d.text(306,389,'OP SELECT / PUSH CONFIRM / SHIFT+PUSH CANCEL',t['dim'],1)


def draw_vinyl_copy_question(d,c,t):
    review=c.vinyl_copy_review
    if review is None:return
    d.rect(200,86,624,330,t['panel'])
    d.text(220,108,'COPY VINYL: DECK '+str(c.deck_index+1)+' TO DECK '+str(review['target']+1),t['text'],2)
    d.text(220,142,'SETTING',t['dim'],1.5)
    d.text(456,142,'CURRENT',t['dim'],1.5);d.text(652,142,'AFTER COPY',t['accent'],1.5)
    for row,(name,before,after) in enumerate(review['rows']):
        y=164+row*(17 if len(review['rows'])>7 else 19)
        d.text(220,y,name,t['dim'],1.5);d.text(456,y,before,t['text'],1.5);d.text(652,y,after,t['accent'],1.5)
    d.text(220,303,review['error'] or 'Range changes preserve pitch-fader position; mixer levels stay.',t['dim'],1)
    for yes,(x,y,w,h) in zip((True,False),LOAD_CONFIRM_BUTTONS):
        d.rect(x,y,w,h,t['active'] if yes==c.load_yes else t['raised'])
        label='APPLY' if yes else 'CANCEL'
        d.text(x+(w-len(label)*12)/2,y+18,label,t['accent'] if yes==c.load_yes else t['dim'],2)
    d.text(276,389,'OP SELECT / PUSH CONFIRM / SHIFT+PUSH CANCEL',t['dim'],1)
