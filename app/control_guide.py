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
        'OP: SELECT / EDIT; PUSH: CONFIRM / LOAD-QUEUE',
        'PLAY: MOTOR / SHIFT+PLAY: START/LIVE / REC: CUE / SHIFT+REC: CLEAR',
        'PRESET: CUE / SHIFT: FILES; MENU: SETTINGS',
        'HOLD MAC + WIN/FIL: TARGET D1/D2, KEEP BROWSER' if c.view==3 else 'HOLD MENU + WIN/FIL: DECK 1/2 SETTINGS',
        'ENV: QUARTZ+33/45 / MOD: ZOOM COMP / FX: CAMERA LINK',
        'EQ: TOGGLE EQ / UTILITY; MAC: FILES',
        'SHIFT+MIX: GUIDE / MENU: SETTINGS',
    )


def controls(c):
    """Labels reflect current performance context, not a generic panel legend."""
    combined=getattr(c,'scene_view',getattr(c,'deck_index',0))==2
    file=bool(c.file_info['mode']);v=c.values
    selected=getattr(c,'deck_index',0)+1
    from live_edge import feedback
    states=getattr(c,'deck_states',())
    limit=feedback(states[selected-1]) if len(states)>=selected else None
    limit_detail=(' Current '+limit[0]+': '+limit[1]+'.') if limit else ''
    button_data=(
        ('WIN','DECK1','UNUSED' if combined else 'RESET D1','Zoom to Deck 1 and select it for encoders. Hold MIX with WIN/FIL to focus a deck in combined view.',
         'In Settings/browser, focus Deck 1 and keep the menu context; browser folder, cursor and pending files follow the target. Otherwise '+('no action in combined view.' if combined else 'slide to Deck 1 and reset its camera without changing playback.')),
        ('FIL','DECK2','UNUSED' if combined else 'RESET D2','Zoom to Deck 2 and select it for encoders. Hold MIX with WIN/FIL to focus a deck in combined view.',
         'In Settings/browser, focus Deck 2 and keep the menu context; browser folder, cursor and pending files follow the target. Otherwise '+('no action in combined view.' if combined else 'slide to Deck 2 and reset its camera without changing playback.')),
        ('MIX','BOTH','GUIDE','Zoom out to both tables over 240 ms. Hold MIX and press WIN or FIL to focus Deck 1 or 2 without releasing held records. MIX alone keeps focus. The filled badge and colored corners mark the focused deck. Tap a badge to select that deck.','Open or close the contextual guide. It slides in smoothly from the left and slides back left, fading the DJ background to black and back; new touches wait until it settles. It starts with LIVE CONTROLS off; opening it preserves deck focus and both-table framing.'),
        ('ENV','QUARTZ','33/45 RPM','Reset the focused deck pitch to exactly zero. ENV is lit while pitch is nonzero and off at neutral.',f'Toggle the focused deck between 33.33 and 45 RPM. Current speed: {v["rpm"]:.2f} RPM. Pitch remains relative to that speed.'),
        ('MOD','ZOOM COMP','ZOOM COMP','Toggle zoom compensation for the focused deck. Lit means compensation is active: equal screen strokes have equal audio travel at any camera zoom. OFF follows the pictured record and rejects isolated fast lift spikes. A held stroke keeps its current law; a small fading message shows the active state and NEXT GRAB for a queued change.','Same action: toggle zoom compensation.'),
        ('EFX','CAMERA LINK','CAMERA LINK','Link only camera zoom and pan. Enabling copies this deck zoom and pan to its peer in both single and two-deck framings. Edit them in Global Settings / CAMERA. Preset and contact region stay per deck. Display preferences are global; waveform gain/window retain separate link switches.','Same action: toggle Camera Link; no input or transport change.'),
        ('PEQ','EQ BANK','EQ BANK','Toggle the right bank between stereo DJ EQ and utility controls. DJ EQ uses Deck 1 left and Deck 2 right, with High, Mid, Low and Trim rows. The legend shows current values. In utility, WAVE is waveform height and WINDOW is the visible time span.','Same action: toggle the right encoder bank.'),
        ('MAC','FILES','POLICY','Hold MAC and press WIN or FIL to target Deck 1 or 2 with the same folder, cursor and pending files. Tap MAC to open or close Files. It slides down smoothly from the top and slides back up, fading the DJ background to black and back; new touches wait until it settles. Browsing stays inside /media. Every file folder starts with a .. parent row, clamped at /media. LOAD replaces the playlist; hold Shift for APPEND. CLEAR SELECTION deselects pending files. The grouped FILES and BOOKMARKS buttons select the browser view. FILES is the default. ADD BOOKMARK is a separate file-view action; Shift removes the current saved folder. BOOKMARKS has only OPEN and DELETE BOOKMARK at the bottom. OPEN visits the highlighted folder, like tapping its row. Deletion always asks first and defaults to No; Shift deletion shortcuts also confirm. Preset does nothing in the bookmarks list. Buttons highlight while held. CLOSE discards pending selections. MENU opens Settings.','Cycle shared PLAYBACK POLICY through all nine forward/reverse/random and once/track-loop/playlist-loop combinations. Settings FILES offers the same choices. Both decks keep transport and a held record waits for release. Modals block the shortcut; duplicate held presses never advance twice. Plain MAC still opens or closes the browser.'),
    )
    result=[]
    for i,(ident,label,shifted,detail,shift_detail) in enumerate(button_data):
        result.append(Control(ident,'button',(28+i*91,53,85,58),label,shifted,'',detail,shift_detail))
    top=(('PITCH',f'{v["pitch"]*100:+.2f}%',f'Adjust Deck {selected} pitch within +/-{c.pitch_range}%. Changing range preserves fader position. Touch has a +/-0.10% neutral detent; Shift+TOP1 retains fine pitch. Encoder zero holds for two more clicks; reverse or pause 0.6 seconds to leave immediately. Deck INPUT / LIVE EDGE PROTECTION defaults ON: free LIVE playback follows input speed at the recording front; LIVE LIMIT shows requested/actual speed. Recorded history and held scratches remain available.'+limit_detail),
         ('BEND',c.bend_text,'Turn clockwise to catch up or counterclockwise to fall back. Each turn renews a 160 ms nudge, then the motor returns to the set pitch. Swipe up or down on BEND for the same action. LIVE LIMIT can restrict forward nudges. Shift+ENV changes RPM.'),
         ('STARTUP',f'{v["torque"]:.2f} S','Adjust motor startup time. A shorter time starts the platter sooner. Sticky default: 0.70 seconds.'),
         ('BRAKE',f'{v["brake"]:.2f} S','Adjust motor stopping time. A shorter time brakes sooner. Sticky default: 0.30 seconds.'),
         ('VINYL TRIM',f'{v["level"]*100:.0f}%','Adjust focused-deck vinyl trim before the global crossfade. Sticky default: 80%.'))
    for i,(label,value,detail) in enumerate(top):
        result.append(Control('TOP'+str(i+1),'encoder',(28+i*146,121,139,84),label,'FINE',value,detail,
                              'Half travel without acceleration. Crossing a zero/default holds it for two more clicks; reverse or pause 0.6 seconds to leave immediately.' if i!=1 else 'Half bend with no acceleration. One click requests 1% instead of 2%.'))
    source_value=(c.source_pending.upper()+' PREVIEW') if c.source_pending else ('FILE' if file else c.source.upper())
    if c.source_preview_error:source_value=c.source_preview_error
    right=(('PHONES SOURCE',c.cue_source,'Select the shared USB headphone cue: MAIN, DECK 1 or DECK 2. Deck cue is after EQ and trim, before the crossfader and Master. Choose the USB device in Global AUDIO / USB PHONES OUTPUT. TOP5 retains vinyl trim. USB PHONES BUFFER offers FAST / ROBUST; USB cue can lag main in LIVE and FILE. Shift+RIGHT1 is unassigned; use Shift+Operator for recording input.'),
           ('XFADE CURVE',c.fader_curve,'Choose the global crossfader curve: SHARP for cuts, EQUAL POWER for smooth mixing, LINEAR for straight fades, or legacy BLEND. The preview shows both deck gains.'),
           ('PAN',f'{c.camera_pan("pan_y" if c.shift or c.guide_shift else "pan_x"):+.0f} MM','Pan the focused table horizontally. Hold Shift to pan vertically. INVERT PAN reverses both axes. Each axis is sticky at zero.'),
           ('ZOOM',f'{c.zoom_value*100:.0f}%','Zoom the focused table from 5% to 100%; 100% is calibrated size. Shift gives fine zoom adjustment. MOD toggles zoom compensation. Zoom alone does not move playback. VINYL / SCRATCH RESPONSE selects STANDARD or SPINDLE GUARD. ZOOM-INDEPENDENT TRAVEL ON keeps finger-distance sensitivity across zoom; OFF follows the pictured record. A held scratch continues beyond the rim until release. DISPLAY / SCRATCH GUIDE toggles contact feedback. VINYL / ADVANCED VINYL / RADIUS LOCK holds the first finger radius until all lift. Multiple fingers form one radius-weighted grip and can hand off without a jump.'),
           ('SCOPE GAIN',f'{v["scope_gain"]:.2f}X','Change peak-preserving mono waveform height without changing audio gain. Peaks from either input channel remain visible. Sticky default: 1X.'),
           ('SCOPE TIME',f'{v["scope_time"]/48:.1f} MS','Change the waveform display time window without changing audio. Sticky default: 2048 frames / 42.7 ms.'),
           ('OPACITY',f'{v["scope_opacity"]*100:.0f}%','DISPLAY / OVERLAY OPACITY adjusts monitors, readouts and the encoder panel together. Shift gives fine adjustment. Touch continues through overlays.'),
           ('SLIP',f'{v["slip"]:.3f}','Adjust slipmat friction: higher grip couples record and platter more strongly. This changes feel and audio mechanics, not camera position. No sticky point for slipmat friction.'))
    if c.encoder_bank=='DJ EQ':
        from dj_eq import EQ_KEYS,gain_label
        decks=getattr(c,'theme_decks',(c,c))
        right=tuple(('D'+str(i%2+1)+' '+('TRIM' if i//2==3 else EQ_KEYS[i//2][3:].upper()),
                     f'{decks[i%2].values[EQ_KEYS[i//2]]*100:.0f}%' if i//2==3 else gain_label(decks[i%2].values[EQ_KEYS[i//2]],c.eq_type),
                     'Crossing neutral holds for two more clicks; reverse or pause 0.6 seconds to leave immediately. Adjust Deck '+str(i%2+1)+' stereo '+('trim after EQ.' if i//2==3 else EQ_KEYS[i//2][3:]+' band. Shared type: '+c.eq_type+'. Positions stay fixed when the type changes.')) for i in range(8))
    for i,(label,value,detail) in enumerate(right):
        result.append(Control('RIGHT'+str(i+1),'encoder',(782+(i%2)*112,183+(i//2)*81,108,77),label,'FINE' if c.encoder_bank=='DJ EQ' else 'UNUSED' if i==0 else 'PAN Y' if i==2 else 'FINE' if i==3 else 'FINE' if i==4 else 'SAME' if i==1 else 'FINE',value,detail,
                              'Fine adjustment of this deck EQ or trim: half travel, no acceleration. Same two-click neutral hold as normal turns.' if c.encoder_bank=='DJ EQ' else 'Unassigned. Hold Shift and push or turn Operator to choose the recording input; push confirms.' if i==0 else 'Fine camera zoom: half travel, no acceleration; capped at 100%.' if i==3 else 'Fine overlay opacity: half travel, no acceleration.' if i==6 else 'Pan vertically with moderate acceleration; INVERT PAN still applies.' if i==2 else 'Same global curve selection; choices stay discrete. Shift does not change the fader.' if i==1 and c.encoder_bank=='UTILITY' else 'Half travel without acceleration.'))
    for i,(ident,label,detail) in enumerate((('PHONES','PHONES','Phones controls onboard headphone level and the selected USB cue level, even with LIVE CONTROLS off. Onboard Phones still follows main; independent cue is only on USB and can lag main in LIVE and FILE. Global AUDIO / USB PHONES BUFFER selects FAST or ROBUST.'),
                                           ('MASTER','MASTER','Shared main listening volume, always available even with LIVE CONTROLS off and independent of focused deck.'))):
        result.append(Control(ident,'encoder',(782+i*112,64,108,99),label,'SAME','SHARED',detail,'Same shared volume control.'))
    result.append(Control('FADER','fader',(28,480,500,91),'DECK MIX','SAME',f'D1 {(1-v["mix"])*100:.0f} / D2 {v["mix"]*100:.0f}',
                          'Physical crossfader: left Deck 1, right Deck 2. Pickup waits for the saved target; The selected gain law is shown beside the fader. DISPLAY / FADER CUT CUE shows bold shrinking amber/red strips below 20% gain and a contrast CUT badge at silence.','Same global crossfade; Shift does not change it.'))
    result.append(Control('OP','encoder',(537,480,89,91),'INPUT' if c.operator_input_popup else 'TRACK' if file else 'LIVE/FILE','INPUT',str(c.file_info.get('selected',0)+1) if file and not c.operator_input_popup and (not (c.shift or c.guide_shift) or c.op_track_pending is not None) else source_value,
                          'Hold SETTINGS and turn Operator to adjust the last-used Settings item, preserving its deck/global scope. After a 400 ms hold the popup shows its current value; release then keeps the view even without a turn. Turning shows changes immediately. The popup stays hidden inside Settings. Release keeps the view. Numeric Settings edits use the same zero/default holds as the performance encoders. In FILE, turn to preview a track silently; push follows Global FILES: '+c.track_action+'. The transport bar shows the next Operator action. Preset or the displayed timeout cancels track selection (3/5/8 seconds). Plain push confirms a pending track; Shift+push opens input selection instead. A visible input chooser owns plain Operator turn and push: turn selects, push confirms. Shift is only needed to open it. Otherwise plain push without a preview toggles LIVE/FILE; turning in LIVE does nothing.',
                          'Shift+push opens input selection at the current input in LIVE or FILE; Shift+turn also opens it; release Shift and keep turning while the popup is visible; Plain push confirms the input selected when pressed; Shift is needed only to open the chooser. A visible input chooser owns plain turn and push, including one opened with another control. Waiting never applies a manual preview. Opening with Shift+push leaves the current input unchanged and cancels a pending track draft.'))
    bottom=(('SHIFT','SHIFT','FINE','Hold with another control for its alternate function or fine adjustment.','The on-screen Show Shift button previews labels without holding physical Shift.'),
            ('REC','CUE SET','CLEAR CUE','Set the focused deck cue. While touching vinyl, also place its visual cue under the first remaining finger; other contacts stay held. With no touch, set the cue normally. Recording continues.','Clear this deck audio cue and visual placement in the current LIVE/FILE mode. Playback and held contacts continue; the other mode cue is retained.'),
            ('PLAY','MOTOR','START' if file else 'LIVE','Toggle the focused deck motor on/off.',
             'Return the FILE record to its start without replacing the cue; preserve motor state.' if file else 'Jump to fresh LIVE history; preserve motor state.'),
            ('PRESET','CUE','FILES','Cancel a pending FILE track preview; otherwise recall the focused deck cue if valid. Recall cancels this deck held record/rim/nudge gestures and old scratch release. Stopped playback stays at the cue; running playback continues at platter speed. Lift a cancelled contact before scratching again. An expired cue leaves the gesture alone.','Cancel a pending FILE track preview; otherwise open the ordered file browser.'),
            ('SETTINGS','MENU','EXPORT','Hold SETTINGS and press WIN/FIL for Deck 1/2 settings. Hold SETTINGS and turn Operator to adjust the last-used Settings item (choice, toggle or value), with its name, new value and scope in a popup. The hold hint waits 400 ms; turning shows changes immediately. No shortcut popup appears inside Settings. The target persists; reset/copy/calibration actions are excluded. Release after the hold popup keeps the view even without turning. Only a short click opens/closes Settings. Global ABOUT shows the release, build, author, license and project home. Settings slides in smoothly from the right and slides back right, fading the DJ background to black and back; new touches wait until it settles. Global DISPLAY / SCREEN SAVER / ACTIVATE AFTER sets OFF, 30 seconds, or 1/3/5/10/15/20/30 minutes of inactivity. TYPE selects BLANK (default), BOUNCING VINYL or GAME OF LIFE. Bouncing Vinyl randomly chooses one of three dedicated small-label records per activation, spins at 33 RPM and bounces three times faster. Reflections drift gently independently of rotation. All types keep the backlight and audio on. DIM LEDS selects DISABLED, LEDS OFF, LOW (25%) or MEDIUM (50%) of normal brightness; wake/exit restores it. Audio continues during every saver; touch or panel input wakes it and consumes the waking gesture. Global DISPLAY / POPUP TIME offers SHORT, MEDIUM or LONG feedback and browsing durations. Settings has GLOBAL / DECK 1 / DECK 2 areas. Global DISPLAY / VISUAL QUALITY selects PERFORMANCE (default, fewer shading samples) or FULL (finer curved shading). Both keep complete circular lit records and labels. MARKER POSITION chooses OUTER grooves, INNER grooves or LABEL for both decks; marker style/count stay independent. ? explains each setting. Deck VINYL / PICKUP selects DIGITAL (clean), PHONO (speed-sensitive RIAA pickup), PHONO II (cartridge loading and a 20 Hz low cut) or PHONO III (added arm and stylus damping and soft overload). Deck VINYL / HAND FOLLOW compares CURRENT with the experimental OBSERVER independently of PICKUP. It applies next grab; compare with prediction OFF. Each deck keeps its own setup and can review a copy to the other deck. MONITORS / BEAT COUNTERS locks a well-established source BPM through brief weak readings; track/input changes reset it. Global AUDIO offers experimental SCRATCH PREDICTION (default OFF; next grab), plus the shared HF energy limiter. Prediction leads coherent motion above 0.5x speed by up to 6 ms; slow strokes bypass it. No seek on grab.','Save up to 30 seconds of live input ending when you release Menu. Each deck saves in the background to its own WAV. Wait for SAVED before exporting again. A new take replaces the previous one.'))
    for i,(ident,label,shifted,detail,shift_detail) in enumerate(bottom):
        result.append(Control(ident,'button',(638+i*74,511,69,60),label,shifted,'',detail,shift_detail))
    manual=c.tap_tempo.snapshot();reading=getattr(c,'beat_values',((None,0),(None,0)))[selected-1][0]
    result.append(Control('BPM','touch',(28,213,719,22),'TAP TEMPO','POPUP CONTROLS',manual['mode']+' '+(f'{reading:.1f}' if reading else '--.-')+' BPM',
                          'Tap the large selected-deck BPM card in performance view. Two taps show a draft; four consistent taps enable USE TAPPED BPM. Close cancels only the draft; USE AUTO restores detection. Only this deck is affected.',
                          'Popup: OP push taps; Shift+push or Preset closes. Transport/fader/encoders continue. OP turn is ignored. Source/track changes restore AUTO.'))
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
    d.text(x+(width-len(text)*6*scale)/2,y,text,color,scale)


def draw(d,c):
    previous=getattr(d,'deck_colors',None)
    try:draw_panel(d,c)
    finally:d.deck_colors=previous


def draw_panel(d,c):
    p=colors(c.theme,getattr(c,'deck_index',0))
    d.deck_colors=tuple(colors(c.theme,i)['accent'] for i in (0,1))
    BG,PANEL,EDGE=p['background'],p['panel'],p['edge']
    INK,DIM,ACCENT=p['text'],p['dim'],p['accent']
    d.rect(0,0,1024,600,BG)
    d.text(28,16,'CONTROL GUIDE',INK,2)
    d.text(28,213,context(c),ACCENT,2)
    shifted=bool(c.shift or c.guide_shift)
    d.rect(*SHIFT_LAYER,ACCENT if shifted else p['button'])
    centered(d,SHIFT_LAYER[0],17,SHIFT_LAYER[2],'SHIFT SHOWN' if shifted else 'SHOW SHIFT',BG if shifted else INK)
    d.rect(*LIVE_CONTROLS,ACCENT if c.guide_live else p['button'])
    centered(d,LIVE_CONTROLS[0],17,LIVE_CONTROLS[2],'LIVE CONTROLS ON' if c.guide_live else 'LIVE CONTROLS OFF',BG if c.guide_live else INK,1.5)
    d.rect(*CLOSE,p['button']);centered(d,CLOSE[0],17,CLOSE[2],'CLOSE',INK)
    items=controls(c)
    selected=next((item for item in items if item.ident==c.guide_selected),items[0])
    for item in items:
        x,y,w,h=item.rect;active=item.ident==selected.ident
        if item.kind=='button':
            d.rect(x,y+3,w,h-3,p['shadow']);d.rect(x,y,w,h-4,p['active'] if active else p['button'])
            outline(d,(x,y,w,h-4),ACCENT if active else EDGE)
            printed={'EFX':'FX','PEQ':'EQ','SETTINGS':'MENU'}.get(item.ident,item.ident)
            centered(d,x,y+5,w,printed,INK if active else DIM,1)
            label=item.shifted if shifted else item.label
            centered(d,x,y+20,w,label,INK,1.5 if len(label)<=9 else 1)
            centered(d,x,y+41,w,'S:'+item.shifted,INK if active else ACCENT,1)
        elif item.kind=='touch':
            d.rect(x,y,w,h,p['active'] if active else p['button']);outline(d,item.rect,ACCENT if active else EDGE)
            centered(d,x,y+5,w,'DISPLAY TOUCH / '+item.label+' / D'+str(c.deck_index+1)+' '+item.value,INK,1.5)
        elif item.kind=='encoder':
            knob(d,x+w/2,y+23,active,p)
            centered(d,x,y+49,w,item.shifted if shifted and (item.ident=='OP' or c.encoder_bank=='UTILITY' and item.ident in ('RIGHT1','RIGHT3','RIGHT4')) else item.label,INK,1.5 if len(item.label)<=10 else 1)
            value=(item.shifted+' '+item.value) if shifted and item.ident.startswith(('TOP','RIGHT')) and (item.ident!='RIGHT2' or c.encoder_bank=='DJ EQ') else item.value
            if len(value)>14:value=value[:13]+'>'
            centered(d,x,y+67,w,value,ACCENT,1 if len(value)>11 else 1.5)
        else:
            d.text(x,y+3,'DECK 1',INK,1.5);d.text(x+w-54,y+3,'DECK 2',INK,1.5)
            d.rect(x+8,y+32,w-16,9,p['track'])
            for i in range(11):
                xx=x+8+(w-16)*i/10;d.rect(xx,y+26,1,21,EDGE)
            xx=x+8+(w-16)*c.values['mix']
            d.rect(xx-10,y+22,21,29,p['thumb']);d.rect(xx-1,y+24,2,25,p['track'])
            centered(d,x,y+62,w,'CROSSFADE / '+item.value,ACCENT,1.5)
            if active:outline(d,item.rect,ACCENT)
    # The inset display needs the original brighter deck inks, while the
    # light metal surround needs contrasting darker deck references.
    d.deck_colors=tuple(colors(c.theme,i)['detail_accent'] for i in (0,1))
    # The central display is the readable detail pane, like the real panel.
    panel=(28,241,719,222);d.rect(*panel,PANEL);outline(d,panel,p['detail_edge'])
    d.text(44,253,selected.ident+' / '+(selected.shifted if shifted else selected.label),p['detail_text'],2)
    detail=selected.shift_detail if shifted else selected.detail
    lines=textwrap.wrap(detail,56)
    for i,line in enumerate(lines[:4]):d.text(44,282+i*21,line,p['detail_text'],2)
    if not shifted:
        shift_lines=textwrap.wrap('SHIFT: '+selected.shift_detail,73)
        for i,line in enumerate(shift_lines[:2]):d.text(44,369+i*16,line,p['detail_accent'],1.5)
    if selected.ident in ('WIN','FIL','MIX','MAC','SETTINGS') and not (shifted and selected.shifted=='UNUSED'):
        blocked=shifted and not c.guide_live and (selected.ident=='MAC' or selected.ident in ('WIN','FIL') and getattr(c,'scene_view',0)!=2)
        d.rect(*NAVIGATE,p['detail_accent']);centered(d,NAVIGATE[0],422,NAVIGATE[2],'ENABLE LIVE FIRST' if blocked else 'CLOSE GUIDE' if selected.ident=='MAC' and not (c.shift or c.guide_shift) else 'USE THIS BUTTON',PANEL,1.5)
    else:d.text(44,431,'LIVE ON: CONTROLS APPLY TO FOCUSED DECK' if c.guide_live else 'LIVE OFF: CONTROLS ONLY EXPLAIN',p['detail_accent'],1.5)
    d.deck_colors=tuple(colors(c.theme,i)['accent'] for i in (0,1))
    d.text(28,582,'TAP CONTROLS FOR HELP / SHIFT PREVIEWS MODIFIERS / MAC FILES / SHIFT+MAC POLICY',DIM,1.5)
