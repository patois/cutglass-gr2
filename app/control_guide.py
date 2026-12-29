# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Interactive performance control map; inspecting controls never edits audio.

Settings / Global / Display / Screen Saver controls the shared idle blanker. Its waking
gesture is consumed before guide inspection or live-control routing.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import textwrap
from geometry import inside
from palette import deck_palette,tint
from display import Rect,Point
from performance_batch import guide_text

CLOSE=(944,8,66,32)
SHIFT_LAYER=(714,8,216,32)
LIVE_CONTROLS=(520,8,180,32)
NAVIGATE=(504,410,222,38)

@lru_cache(maxsize=32)
def colors(theme,index):
    t=deck_palette(theme,index)
    if theme=='SILVER':
        # Match the light metal chassis and its inset, warm dark display.
        background=(190,195,187);text=(30,43,35)
        accent=tint(t['ink'],t['accent'],.30)
        return dict(background=background,text=text,dim=(65,81,69),
                    panel=t['panel'],detail_text=t['text'],detail_accent=t['accent'],
                    edge=(98,113,100),detail_edge=t['dim'],accent=accent,
                    button=(219,222,210),active=tint(background,accent,.10),
                    shadow=(134,145,132),metal=(223,226,217),cap=(165,176,162),
                    track=(43,55,45),thumb=(229,232,219),pointer=text)
    return dict(background=t['ink'],text=t['text'],dim=t['dim'],panel=t['panel'],
                detail_text=t['text'],detail_accent=t['accent'],
                edge=tint(t['ink'],t['text'],.38),detail_edge=t['dim'],accent=t['accent'],
                button=t['raised'],active=t['active'],shadow=tint(t['ink'],t['text'],.05),
                metal=tint(t['raised'],t['text'],.36),cap=t['raised'],
                track=tint(t['ink'],t['text'],.08),thumb=tint(t['raised'],t['text'],.55),pointer=t['text'])


@dataclass(frozen=True)
class Control:
    ident:str
    kind:str
    rect:tuple
    label:str
    shifted:str
    value:str
    detail:str
    shift_detail:str=''



def panel_help(c):
    """Compact map used over Settings and the file browser."""
    eq=c.encoder_bank=='DJ EQ'
    return (
        'CUTGLASS / PANEL MAP / '+('EQ ON' if eq else 'UTILITY / EQ OFF'),
        'TOP: PITCH  BEND  STARTUP  BRAKE  LEVEL',
        'RIGHT: D1 LEFT / D2 RIGHT' if eq else 'RIGHT: PHONES/CURVE PAN/ZOOM SCOPE OPACITY/SLIP',
        'ROWS: HIGH MID LOW TRIM / SHIFT: FINE' if eq else 'SHIFT: RIGHT1 UNUSED / PAN Y / FINE',
        'FADER: DECK 1 <-> DECK 2 CROSSFADE',
        'DRAG ROWS TO SCROLL / OP: MOVE / PUSH: OPEN OR SELECT' if c.view==3 else 'OP: SELECT / EDIT; PUSH: CONFIRM / LOAD-QUEUE',
        'PLAY MOTOR / SHIFT+PLAY START/LIVE / REC SELECTS FILE / SHIFT+REC CLR' if c.view==3 else
        'PLAY: MOTOR / SHIFT+PLAY: START/LIVE / REC: CUE / SHIFT+REC: CLEAR',
        'PRESET LOADS / SHIFT+PRESET APPENDS / SEARCH MEDIA / CANCEL SEARCH' if c.view==3 else
        'PRESET RECALLS CUE / SHIFT+PRESET OPENS FILES',
        'HOLD MAC + WIN/FIL: TARGET D1/D2, KEEP BROWSER' if c.view==3 else 'HOLD MENU + WIN/FIL: DECK 1/2 SETTINGS',
        'ENV: QUARTZ+33/45 / MOD: ZOOM COMP / FX: CAMERA LINK',
        'EQ: TOGGLE EQ / UTILITY  MAC FILES  MENU SETTINGS  SHIFT+MIX GUIDE' if c.view==3 else
        'EQ: TOGGLE EQ / UTILITY; MAC: FILES',
        'RELEASE OP ON THE SAME BOOKMARK AND ACTION' if c.view==3 else
        'SHIFT+MIX: GUIDE / MENU: SETTINGS',
    )


AUTO_TIPS={
    'TOO SHORT':'This track is under four seconds. Tap the BPM card, tap at least four steady beats and choose USE TAPPED BPM.',
    'CHECK INPUT':'NO FEED on the waveform means new audio stopped arriving. Check the input source and cable. For a deck fed by its partner, check that deck too.',
    'NO ESTIMATE':'NO BPM on the waveform means no clear beat was found. Tap the BPM card, tap at least four steady beats and choose USE TAPPED BPM.',
    'SCANNING':'Cutglass is checking the file. The motor can stay off. Scratching can pause the scan. To set the tempo now, tap the BPM card and tap four steady beats.',
    'WAITING':'The file is waiting for a scan. Leave it loaded or tap the BPM card to set the tempo yourself.',
    'RETRYING':'The BPM scan failed. Cutglass will try again automatically. If this keeps happening, check the drive or tap the BPM card to set the tempo yourself.',
    'LISTENING':'Play a steady beat into the input or tap the BPM card to set the tempo yourself.',
}


def controls(c):
    """Labels reflect current performance context, not a generic panel legend."""
    combined=getattr(c,'scene_view',getattr(c,'deck_index',0))==2
    file=bool(c.file_info['mode']);v=c.values
    selected=getattr(c,'deck_index',0)+1
    from live_edge import feedback
    states=getattr(c,'deck_states',())
    limit=feedback(states[selected-1]) if len(states)>=selected else None
    limit_detail=(' '+limit[0]+' '+limit[1]+'.') if limit else ''
    button_data=(
        ('WIN','DECK1','UNUSED' if combined else 'RESET D1','Zoom to Deck 1 and select it for encoders. Hold MIX with WIN/FIL to focus a deck in combined view.',
         'Unused in the combined view.' if combined else 'Select Deck 1 and reset its camera. Playback continues.'),
        ('FIL','DECK2','UNUSED' if combined else 'RESET D2','Zoom to Deck 2 and select it for encoders. Hold MIX with WIN/FIL to focus a deck in combined view.',
         'Unused in the combined view.' if combined else 'Select Deck 2 and reset its camera. Playback continues.'),
        ('MIX','BOTH','GUIDE','Show both decks and keep focus. Hold MIX and press WIN or FIL to focus Deck 1 or 2. Tap a deck badge to select it. The filled badge and colored corners mark the focused deck.',
         'Open or close the Guide. It opens with LIVE CONTROLS off so you can inspect controls without changing the mix.'),
        ('ENV','QUARTZ','33/45 RPM','Reset the focused deck pitch to exactly zero. ENV is lit while pitch is nonzero and off at neutral.',f'Toggle the focused deck between 33.33 and 45 RPM. Current speed: {v["rpm"]:.2f} RPM. Pitch remains relative to that speed.'),
        ('MOD','ZOOM COMP','ZOOM COMP','When lit, the same finger travel moves the audio equally at any zoom. Turn it off to follow the pictured record. NEXT GRAB means the change waits until you lift all fingers.',
         'Same action. Toggle zoom compensation for the focused deck.'),
        ('EFX','CAMERA LINK','CAMERA LINK','Link zoom and pan. Turning this on copies the focused camera to the other deck for both single and combined views. Record size, contact region and audio stay independent.',
         'Same action. Toggle Camera Link. Waveform links have separate switches.'),
        ('PEQ','EQ BANK','EQ BANK','Switch the right encoders between DJ EQ and utility. With EQ lit, Deck 1 is on the left and Deck 2 on the right. From top to bottom the rows adjust High, Mid, Low and Trim.',
         'Same action. Toggle the right encoder bank.'),
        ('MAC','FILES','POLICY','Open or close Files. SEARCH internal and USB audio by name. Tap keys then ENTER. Drag to scroll. Tap to select. MAC + WIN/FIL switches deck. LOAD replaces, Shift appends. CLOSE discards selection.',
         'Cycle the shared playback order and repeat mode. Global Settings / FILES offers the same nine choices.'),
    )
    result=[]
    for i,(ident,label,shifted,detail,shift_detail) in enumerate(button_data):
        result.append(Control(ident,'button',(28+i*91,53,85,58),label,shifted,'',detail,shift_detail))
    top=(('PITCH',f'{v["pitch"]*100:+.2f}%',f'Adjust Deck {selected} pitch within +/-{c.pitch_range}%. Press ENV to reset. At the live edge, protection can limit speed until more audio arrives.'+limit_detail),
         ('BEND',c.bend_text,'Turn clockwise to catch up or counterclockwise to slow down. Each turn renews the nudge for 160 ms. You can also swipe BEND up or down. LIVE LIMIT can restrict forward nudges.'),
         ('STARTUP',f'{v["torque"]:.2f} S','Adjust motor startup time. A shorter time starts the platter sooner. The dial pauses at 0.70 seconds.'),
         ('BRAKE',f'{v["brake"]:.2f} S','Adjust motor stopping time. A shorter time brakes sooner. The dial pauses at 0.30 seconds.'),
         ('VINYL TRIM',f'{v["level"]*100:.0f}%','Adjust focused-deck vinyl trim before the global crossfade. The dial pauses at 80%.'))
    for i,(label,value,detail) in enumerate(top):
        result.append(Control('TOP'+str(i+1),'encoder',(28+i*146,121,139,84),label,'FINE',value,detail,
                              'Half travel without acceleration. Zero and default values hold for two more clicks. Reverse or pause 0.6 seconds to leave immediately.' if i!=1 else 'Half bend without acceleration. One click requests 1% instead of 2%.'))
    source_value=(c.source_pending.upper()+' PREVIEW') if c.source_pending else ('FILE' if file else c.source.upper())
    if c.source_preview_error:source_value=c.source_preview_error
    right=(('PHONES SOURCE',c.cue_source,'Choose MAIN, DECK 1 or DECK 2 for USB headphones. Deck cue follows EQ and trim, before the crossfader and Master. Choose the USB output in Global Settings / AUDIO.'),
           ('XFADE CURVE',c.fader_curve,'Choose the global crossfader curve: SHARP for cuts, EQUAL POWER for smooth mixing, LINEAR for straight fades, or legacy BLEND. The preview shows both deck gains.'),
           ('PAN',f'{c.camera_pan("pan_y" if c.shift or c.guide_shift else "pan_x"):+.0f} MM','Pan the focused table horizontally. Hold Shift to pan vertically. INVERT PAN reverses both axes. Each axis is sticky at zero.'),
           ('ZOOM',f'{c.zoom_value*100:.0f}%','Zoom the focused table from 5% to 100%. At 100% the record appears at actual size. Press MOD to keep scratch travel consistent across zoom levels. FX links both cameras.'),
           ('SCOPE GAIN',f'{v["scope_gain"]:.2f}X','Change peak-preserving mono waveform height without changing audio gain. Peaks from either input channel remain visible. Sticky default: 1X.'),
           ('SCOPE TIME',f'{v["scope_time"]/48:.1f} MS','Change the waveform display time window without changing audio. Sticky default: 2048 frames / 42.7 ms.'),
           ('OPACITY',f'{v["scope_opacity"]*100:.0f}%','DISPLAY / OVERLAY OPACITY adjusts monitors, readouts and the encoder panel together. Shift gives fine adjustment. Touch continues through overlays.'),
           ('SLIP',f'{v["slip"]:.3f}','Increase slipmat friction for a stronger grip between record and platter. Reduce it to let the record slip more easily. This dial has no detent.'))
    if c.encoder_bank=='DJ EQ':
        from dj_eq import EQ_KEYS,gain_label
        decks=getattr(c,'theme_decks',(c,c))
        right=tuple(('D'+str(i%2+1)+' '+('TRIM' if i//2==3 else EQ_KEYS[i//2][3:].upper()),
                     f'{decks[i%2].values[EQ_KEYS[i//2]]*100:.0f}%' if i//2==3 else gain_label(decks[i%2].values[EQ_KEYS[i//2]],c.eq_type),
                     'Neutral holds for two more clicks. Reverse or pause 0.6 seconds to leave immediately. Adjust Deck '+str(i%2+1)+' stereo '+('trim after EQ.' if i//2==3 else EQ_KEYS[i//2][3:]+' band. Shared type: '+c.eq_type+'. Positions stay fixed when the type changes.')) for i in range(8))
    for i,(label,value,detail) in enumerate(right):
        result.append(Control('RIGHT'+str(i+1),'encoder',(782+(i%2)*112,183+(i//2)*81,108,77),label,'FINE' if c.encoder_bank=='DJ EQ' else 'UNUSED' if i==0 else 'PAN Y' if i==2 else 'FINE' if i==3 else 'FINE' if i==4 else 'SAME' if i==1 else 'FINE',value,detail,
                              'Fine adjustment of this deck EQ or trim: half travel, no acceleration. Same two-click neutral hold as normal turns.' if c.encoder_bank=='DJ EQ' else 'Unassigned. Hold Shift and push or turn Operator to choose the recording input; push confirms.' if i==0 else 'Fine camera zoom: half travel, no acceleration; capped at 100%.' if i==3 else 'Fine overlay opacity: half travel, no acceleration.' if i==6 else 'Pan vertically with moderate acceleration; INVERT PAN still applies.' if i==2 else 'Same global curve selection; choices stay discrete. Shift does not change the fader.' if i==1 and c.encoder_bank=='UTILITY' else 'Half travel without acceleration.'))
    for i,(ident,label,detail) in enumerate((('PHONES','PHONES','Adjust onboard headphones and USB cue even with LIVE CONTROLS off. Onboard Phones follows the main mix. For a separate deck cue, use USB headphones. USB can lag behind the main output.'),
                                           ('MASTER','MASTER','Shared main listening volume, always available even with LIVE CONTROLS off and independent of focused deck.'))):
        result.append(Control(ident,'encoder',(782+i*112,64,108,99),label,'SAME','SHARED',detail,'Same shared volume control.'))
    result.append(Control('FADER','fader',(28,480,500,91),'DECK MIX','SAME',f'D1 {(1-v["mix"])*100:.0f} / D2 {v["mix"]*100:.0f}',
                          'Left for Deck 1, right for Deck 2. Cross the saved mix to take control, including after waking with the fader. FADER CUT CUE strips shrink below 20% gain. CUT means silence.',
                          'Same global crossfade.'))
    result.append(Control('OP','encoder',(537,480,89,91),'INPUT' if c.operator_input_popup else 'TRACK' if file else 'LIVE/FILE','INPUT',str(c.file_info.get('selected',0)+1) if file and not c.operator_input_popup and (not (c.shift or c.guide_shift) or c.op_track_pending is not None) else source_value,
                          ('Turn to preview an input. Push to confirm. A manual preview stays open until you confirm or cancel it.' if c.operator_input_popup else
                           f'Turn to preview a track. Push for {c.track_action}. Your latest confirmation replaces a pending track change. Preset cancels the preview. With no preview, push switches LIVE/FILE.' if file else
                           'Push to switch between LIVE and FILE. Turning alone in LIVE has no effect. Hold Menu and turn to edit the last Settings value.'),
                          'Push or turn to choose input. Release Shift, turn to select and push to confirm. Opening the chooser cancels a track preview.'))
    bottom=(('SHIFT','SHIFT','FINE','Hold with another control for its alternate function or fine adjustment.','The on-screen Show Shift button previews labels without holding physical Shift.'),
            ('REC','CUE SET','CLEAR CUE','Set a cue on the focused deck. Hold the vinyl to place the ring at the first finger still on it, even with Radius Lock on.',
             'Clear the audio and visual cue for this deck and mode only. Playback and held contacts continue.'),
            ('PLAY','MOTOR','START' if file else 'LIVE','Toggle the focused deck motor on/off.',
             'Jump to the start of the FILE record. The motor and saved cue stay as they were.' if file else 'Jump to the latest LIVE audio. The motor stays as it was.'),
            ('PRESET','CUE','FILES','Cancel a track preview or recall a valid cue. Recall ends the current scratch. Lift before scratching again. A stopped motor stays at the cue. A running motor keeps playing.',
             'Cancel a pending track preview. Otherwise open Files.'),
            ('SETTINGS','MENU','EXPORT','Tap Menu for Settings. GLOBAL / ABOUT shows FPS and audio status. Hold Menu with WIN/FIL for Deck 1/2, or hold 0.4 s to see the last setting and turn Operator to edit.',
             'Export up to 30 seconds of live input for the focused deck. This replaces its last WAV. Wait for SAVED before exporting again.'))
    for i,(ident,label,shifted,detail,shift_detail) in enumerate(bottom):
        result.append(Control(ident,'button',(638+i*74,511,69,60),label,shifted,'',detail,shift_detail))
    manual=c.tap_tempo.snapshot();reading=getattr(c,'beat_values',((None,0),(None,0)))[selected-1][0]
    automatic=getattr(c,'tempo_hint','') if manual['mode']=='AUTO' else ''
    text=f'{reading:.1f} BPM' if reading else automatic or '--.- BPM'
    if reading and automatic=='SCANNING':
        tip=('This BPM is an early estimate. It can change as Cutglass scans the track. '
             'To set it yourself, tap the BPM card, tap four steady beats and choose USE TAPPED BPM.')
    else:
        tip=AUTO_TIPS.get(automatic if not reading else '',
                          'Tap the focused BPM card. Tap 30-300 BPM. Two taps show a draft. After four steady taps choose USE TAPPED BPM. CLOSE cancels. USE AUTO restores detection.')
    result.append(Control('BPM','touch',(28,213,719,22),'TAP TEMPO','POPUP CONTROLS',manual['mode']+' '+text,tip,
                          'In the popup, push Operator to tap. Shift+push or Preset closes it. A new source or track restores AUTO.'))
    return tuple(result)


def context(c):
    view=getattr(c,'scene_view',getattr(c,'deck_index',0))
    return ('BOTH DECKS' if view==2 else 'DECK '+str(view+1))+' / FOCUS D'+str(getattr(c,'deck_index',0)+1)+' / '+('FILE' if c.file_info['mode'] else 'LIVE')+' / '+c.encoder_bank


def touch(c,event):
    phase,ident,x,y=event
    old=c.contacts.get(ident)
    if phase=='down':
        target=next(((item.ident,item.rect) for item in controls(c) if inside(item.rect,x,y)),None)
        for name,rect in (('CLOSE',CLOSE),('SHIFT_LAYER',SHIFT_LAYER),('LIVE_CONTROLS',LIVE_CONTROLS),('NAVIGATE',NAVIGATE)):
            if inside(rect,x,y):target=(name,rect);break
        c.contacts[ident]=('control_guide',*(target or ('BACKGROUND',(0,0,1024,600))),c.guide_selected,bool(c.shift or c.guide_shift))
    elif phase in ('up','cancel'):
        c.contacts.pop(ident,None)
        if phase!='up' or not c.help or c.view!=0 or not old or old[0]!='control_guide' or not inside(old[2],x,y):return
        target=old[1]
        if target=='CLOSE':c.help=False
        elif target=='SHIFT_LAYER':c.guide_shift=not c.guide_shift
        elif target=='LIVE_CONTROLS':c.set_guide_live(not c.guide_live)
        elif target=='SHIFT':c.guide_selected='SHIFT';c.guide_shift=not c.guide_shift
        elif target=='NAVIGATE':
            if old[3] in ('WIN','FIL','MIX','MAC','SETTINGS'):
                navigate=getattr(c,'guide_navigate',None)
                if navigate:navigate(old[3],old[4])
        elif target!='BACKGROUND':c.guide_selected=target


@lru_cache(maxsize=8)
def ring(radius):
    return tuple((math.cos(i*math.tau/40)*radius,math.sin(i*math.tau/40)*radius) for i in range(41))


def outline(d,rect,color):
    x,y,w,h=rect;d.line(((x,y),(x+w-1,y),(x+w-1,y+h-1),(x,y+h-1),(x,y)),color)


@lru_cache(maxsize=32)
def knob_geometry(x,y):
    # Fixed panel geometry, shared by every palette and live value. Keep the
    # same integer conversion as Display.rect/line, including half-pixel centers.
    caps=[]
    for radius in (19,16,12):
        rows=[]
        for yy in range(-radius,radius+1):
            width=int(math.sqrt(max(0,radius*radius-yy*yy)))
            rows.append(Rect(int(x-width),int(y+yy),width*2+1,1))
        caps.append((Rect*len(rows))(*rows))
    ticks=[]
    for i in range(12):
        a=i*math.tau/12
        ticks.append((Point*2)(*(Point(int(x+r*math.cos(a)),int(y+r*math.sin(a))) for r in (16,19))))
    pointer=(Point*2)(Point(int(x),int(y-6)),Point(int(x),int(y-15)))
    selected_ring=(Point*41)(*(Point(int(x+xx),int(y+yy)) for xx,yy in ring(22)))
    return tuple(caps),tuple(ticks),pointer,selected_ring


def knob(d,x,y,selected,p):
    caps,ticks,pointer,selected_ring=knob_geometry(x,y)
    native=callable(getattr(d,'native_rects',None)) and callable(getattr(d,'native_line',None))
    for rows,color in zip(caps,(p['edge'],p['metal'],p['cap'])):
        if native:d.native_rects(rows,len(rows),color)
        else:
            for r in rows:d.rect(r.x,r.y,r.w,r.h,color)
    lines=[(tick,p['background']) for tick in ticks]
    lines.append((pointer,p['accent'] if selected else p['pointer']))
    if selected:lines.append((selected_ring,p['accent']))
    for points,color in lines:
        if native:d.native_line(points,len(points),color)
        else:d.line(tuple((point.x,point.y) for point in points),color)


def centered(d,x,y,width,text,color,scale=1.5):
    guide_text(d,x+(width-len(text)*6*scale)/2,y,text,color,scale)


def draw(d,c,*,previous_frame=None):
    previous=getattr(d,'deck_colors',None)
    try:draw_panel(d,c,previous_frame)
    finally:d.deck_colors=previous


def draw_panel(d,c,previous_frame=None):
    p=colors(c.theme,getattr(c,'deck_index',0))
    d.deck_colors=tuple(colors(c.theme,i)['accent'] for i in (0,1))
    BG,PANEL,EDGE=p['background'],p['panel'],p['edge']
    INK,DIM,ACCENT=p['text'],p['dim'],p['accent']
    if previous_frame is None:
        d.rect(0,0,1024,600,BG)
        guide_text(d,28,16,'CONTROL GUIDE',INK,2)
    shifted=bool(c.shift or c.guide_shift)
    if previous_frame is None or shifted!=previous_frame.shifted:
        d.rect(*SHIFT_LAYER,ACCENT if shifted else p['button'])
        centered(d,SHIFT_LAYER[0],17,SHIFT_LAYER[2],'SHIFT SHOWN' if shifted else 'SHOW SHIFT',BG if shifted else INK)
    if previous_frame is None or c.guide_live!=previous_frame.live:
        d.rect(*LIVE_CONTROLS,ACCENT if c.guide_live else p['button'])
        centered(d,LIVE_CONTROLS[0],17,LIVE_CONTROLS[2],'LIVE CONTROLS ON' if c.guide_live else 'LIVE CONTROLS OFF',BG if c.guide_live else INK,1.5)
    if previous_frame is None:
        d.rect(*CLOSE,p['button']);centered(d,CLOSE[0],17,CLOSE[2],'CLOSE',INK)
    items=controls(c)
    selected=next((item for item in items if item.ident==c.guide_selected),items[0])
    for i,item in enumerate(items):
        x,y,w,h=item.rect;active=item.ident==selected.ident
        paint_knob=True
        if previous_frame is not None:
            paint_knob=active!=(item.ident==previous_frame.selected)
            changed=(item!=previous_frame.items[i] or
                     paint_knob or
                     shifted!=previous_frame.shifted or
                     item.kind=='touch' and context(c)!=previous_frame.context or
                     item.kind=='fader' and c.values['mix']!=previous_frame.mix)
            if not changed:continue
            # Keep unchanged knobs when only their labels or values move.
            if item.kind=='encoder':
                top=0 if paint_knob else 48
                # Fractional text can cover row 77 on GLES.
                d.rect(x,y+top,w,max(h,78)-top,BG)
            # At either end the thumb extends outside the touch box.
            elif item.kind=='fader':d.rect(x-2,y,w+5,h,BG)
        if item.kind=='button':
            d.rect(x,y+3,w,h-3,p['shadow']);d.rect(x,y,w,h-4,p['active'] if active else p['button'])
            outline(d,(x,y,w,h-4),ACCENT if active else EDGE)
            printed={'EFX':'FX','PEQ':'EQ','SETTINGS':'MENU'}.get(item.ident,item.ident)
            centered(d,x,y+5,w,printed,INK if active else DIM,1)
            label=item.shifted if shifted else item.label
            centered(d,x,y+20,w,label,INK,1.5 if len(label)*9<=w-2 else 1)
            centered(d,x,y+41,w,'S:'+item.shifted,INK if active else ACCENT,1)
        elif item.kind=='touch':
            d.rect(x,y,w,h,p['active'] if active else p['button']);outline(d,item.rect,ACCENT if active else EDGE)
            # Paint both labels after the BPM strip so it cannot hide focus.
            guide_text(d,x+9,y+6,context(c),ACCENT,1.5)
            tempo=item.label+' / '+item.value
            guide_text(d,x+w-9-len(tempo)*9,y+6,tempo,INK,1.5)
        elif item.kind=='encoder':
            if paint_knob:knob(d,x+w/2,y+23,active,p)
            centered(d,x,y+49,w,item.shifted if shifted and (item.ident=='OP' or c.encoder_bank=='UTILITY' and item.ident in ('RIGHT1','RIGHT3','RIGHT4')) else item.label,INK,1.5 if len(item.label)<=10 else 1)
            value=(item.shifted+' '+item.value) if shifted and item.ident.startswith(('TOP','RIGHT')) and (item.ident!='RIGHT2' or c.encoder_bank=='DJ EQ') else item.value
            if len(value)>14:value=value[:13]+'>'
            centered(d,x,y+67,w,value,ACCENT,1 if len(value)>11 or len(value)*9>w-2 else 1.5)
        else:
            guide_text(d,x,y+3,'DECK 1',INK,1.5);guide_text(d,x+w-54,y+3,'DECK 2',INK,1.5)
            d.rect(x+8,y+32,w-16,9,p['track'])
            for i in range(11):
                xx=x+8+(w-16)*i/10;d.rect(xx,y+26,1,21,EDGE)
            xx=x+8+(w-16)*c.values['mix']
            d.rect(xx-10,y+22,21,29,p['thumb']);d.rect(xx-1,y+24,2,25,p['track'])
            centered(d,x,y+62,w,'CROSSFADE / '+item.value,ACCENT,1.5)
            if active:outline(d,item.rect,ACCENT)
    # Unrelated readouts can change while inspecting a control.
    if (previous_frame is not None and previous_frame.selected==selected.ident
            and previous_frame.live==c.guide_live and previous_frame.shifted==shifted
            and previous_frame.context==context(c) and selected in previous_frame.items):
        return
    # The inset display needs the original brighter deck inks, while the
    # light metal surround needs contrasting darker deck references.
    d.deck_colors=tuple(colors(c.theme,i)['detail_accent'] for i in (0,1))
    # The central display is the readable detail pane, like the real panel.
    panel=(28,241,719,222);d.rect(*panel,PANEL);outline(d,panel,p['detail_edge'])
    guide_text(d,44,253,selected.ident+' / '+(selected.shifted if shifted else selected.label),p['detail_text'],2)
    detail=selected.shift_detail if shifted else selected.detail
    lines=textwrap.wrap(detail,56)
    for i,line in enumerate(lines[:4]):guide_text(d,44,282+i*21,line,p['detail_text'],2)
    if not shifted:
        shift_lines=textwrap.wrap('SHIFT: '+selected.shift_detail,73)
        for i,line in enumerate(shift_lines[:2]):guide_text(d,44,369+i*16,line,p['detail_accent'],1.5)
    if selected.ident in ('WIN','FIL','MIX','MAC','SETTINGS') and not (shifted and selected.shifted=='UNUSED'):
        blocked=shifted and not c.guide_live and (selected.ident=='MAC' or selected.ident in ('WIN','FIL') and getattr(c,'scene_view',0)!=2)
        d.rect(*NAVIGATE,p['detail_accent']);centered(d,NAVIGATE[0],422,NAVIGATE[2],'ENABLE LIVE FIRST' if blocked else 'CLOSE GUIDE' if selected.ident=='MAC' and not (c.shift or c.guide_shift) else 'USE THIS BUTTON',PANEL,1.5)
    else:guide_text(d,44,431,'LIVE ON: CONTROLS APPLY TO FOCUSED DECK' if c.guide_live else 'LIVE OFF: CONTROLS ONLY EXPLAIN',p['detail_accent'],1.5)
    d.deck_colors=tuple(colors(c.theme,i)['accent'] for i in (0,1))
    if previous_frame is None:
        guide_text(d,28,582,'TAP CONTROLS FOR HELP / SHIFT PREVIEWS MODIFIERS / MAC FILES / SHIFT+MAC POLICY',DIM,1.5)
