# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Readable selected-deck BPM and explicit tap/auto ownership."""
from geometry import inside

TEMPO_INSET=12
TEMPO_WIDTH=184
PANEL=(176,108,672,388)
CLOSE=(748,124,80,40)
TAP=(200,242,624,138)
RESTART=(200,400,168,48)
AUTO=(384,400,192,48)
APPLY=(592,400,232,48)
BACKGROUND=(0,0,1024,600)
DARK=(12,18,24);WHITE=(246,247,236);DIM=(168,181,190)
AUTO_HELP={
    'TOO SHORT':'UNDER 4 SECONDS / TAP THE BEAT YOU HEAR',
    'WAITING':'WAITING TO SCAN THE FILE / YOU CAN TAP NOW',
    'RETRYING':'SCAN FAILED / WILL RETRY / YOU CAN TAP NOW',
    'SCANNING':'SCANNING THE FILE / THE MOTOR CAN STAY OFF',
    'NO ESTIMATE':'NO CLEAR BEAT FOUND / TAP THE BEAT YOU HEAR',
    'LISTENING':'LISTENING FOR A STEADY BEAT / YOU CAN TAP NOW',
    'CHECK INPUT':'CHECK INPUT / NO NEW AUDIO IS ARRIVING',
}


def badge_rect(c):
    left,right=c.content_bounds
    if getattr(c,'scene_view',0)==2:left=max(left,512*getattr(c,'deck_index',0))
    return (left+TEMPO_INSET,44,TEMPO_WIDTH,66)


def available(c):
    return c.beats and c.view==0 and not c.help and not c.calibrating and c.load_question is None and c.marker_picker is None


def upper_feedback_bounds(c,width):
    """Center a toast unless it would obscure the active tempo badge."""
    left,right=c.content_bounds
    x=(left+right-width)/2
    if available(c):
        bx,_,bw,_=badge_rect(c)
        if x<bx+bw and x+width>bx:
            # Use the larger free span, with a gutter beside the badge
            # and any monitor dock. Keep the two toast rows independent.
            if bx-left>=right-(bx+bw):
                width=min(width,bx-left-24)
                x=bx-12-width
            else:
                width=min(width,right-bx-bw-24)
                x=bx+bw+12
    return x,width


def hit(x,y):
    return next(((name,rect) for name,rect in (('CLOSE',CLOSE),('TAP',TAP),('RESTART',RESTART),('AUTO',AUTO),('APPLY',APPLY)) if inside(rect,x,y)),('BLOCK',BACKGROUND))


def tempo_inks(t):
    # PAPER uses dark deck inks, including automatic DECK text spans.
    if sum(t['ink'])>384:return t['ink'],t['text'],t['dim'],36
    return DARK,WHITE,DIM,48


def tap_prompt(state):
    taps=state['taps']
    if not taps:return 'TAP AT LEAST 4 STEADY BEATS'
    count='1 TAP' if taps==1 else f'{taps} TAPS'
    if taps<4:return f'{count} / AT LEAST {4-taps} MORE'
    if state.get('outside')=='fast':return count+' / ABOVE 300 BPM / TAP SLOWER'
    if state.get('outside')=='slow':return count+' / BELOW 30 BPM / TAP FASTER'
    return count+(' / READY TO USE' if state['ready'] else ' / KEEP A STEADY BEAT')


def box(d,rect,color,background):
    x,y,w,h=rect;d.rect(x,y,w,h,background);d.line(((x,y),(x+w-1,y),(x+w-1,y+h-1),(x,y+h-1),(x,y)),color)


def center(d,rect,text,color,scale=2,y=None):
    x,top,w,h=rect;d.text(x+(w-len(text)*6*scale)/2,top+(h-7*scale)/2 if y is None else y,text,color,scale)


def draw_badge(d,c,t):
    if not available(c):return
    x,y,w,h=badge_rect(c);i=getattr(c,'deck_index',0);color=t['live'] if i==0 else t['vinyl']
    background,text,dim,_=tempo_inks(t)
    mode='TAP' if c.tap_tempo.base is not None else 'AUTO'
    values=getattr(c,'beat_values',((None,0),(None,0)));bpm=values[i][0]
    hint=getattr(c,'tempo_hint','')
    if hint and mode=='AUTO' and (not bpm or hint=='SCANNING'):mode+=' / '+hint
    labels=((x+10,y+7,f'DECK {i+1} / '+mode,color,1),
            (x+10,y+22,f'{bpm:.1f}' if bpm else '--.-',text,3),
            (x+122,y+31,'BPM',text,2),
            (x+10,y+54,'TAP TO SET TEMPO',dim,1))
    add=getattr(getattr(d,'ui_batch',None),'add_panel',None)
    if add and add(((x,y,w,h,color),(x+1,y+1,w-2,h-2,background)),labels):return
    box(d,(x,y,w,h),color,background)
    for label in labels:d.text(*label)


def draw_popup(d,c,t):
    if not getattr(c,'tempo_popup',False):return
    i=c.deck_index;color=t['live'] if i==0 else t['vinyl'];state=c.tap_tempo.snapshot()
    automatic=getattr(c,'automatic_beat_values',((None,0),(None,0)))[i][0]
    background,text,dim,press_alpha=tempo_inks(t)
    d.alpha_rect(0,0,1024,600,(0,0,0),185);box(d,PANEL,color,background)
    d.text(200,132,f'DECK {i+1} / TAP TEMPO',text,3)
    box(d,CLOSE,color,background);center(d,CLOSE,'CLOSE',text,2)
    current=c.tap_tempo.value((automatic,0))[0]
    d.text(200,179,'ACTIVE '+state['mode']+' '+(f'{current:.1f}' if current else '--.-')+' BPM',text,2)
    hint=getattr(c,'tempo_hint','')
    reading=f'{automatic:.1f} BPM / ONLY THIS DECK' if automatic else AUTO_HELP.get(hint,'--.- BPM / ONLY THIS DECK')
    if automatic and hint=='SCANNING':reading=f'{automatic:.1f} BPM / STILL SCANNING'
    d.text(200,210,('AUTO / ' if not automatic and hint in AUTO_HELP else 'AUTO ')+reading,dim,2)
    box(d,TAP,color,background)
    if any(contact[:2]==('tempo_ui','TAP') for contact in tuple(c.contacts.values())):d.alpha_rect(TAP[0]+2,TAP[1]+2,TAP[2]-4,TAP[3]-4,color,press_alpha)
    center(d,TAP,f'{state["draft"]:.1f}' if state['draft'] else 'TAP',text,6,y=261)
    center(d,TAP,tap_prompt(state),color,2,y=326)
    for rect,label,enabled in ((RESTART,'RESTART',True),(AUTO,'USE AUTO',True),(APPLY,'USE TAPPED BPM',state['ready'])):
        if not enabled and background!=DARK:
            box(d,rect,t['active'],t['raised']);center(d,rect,label,dim,2)
        else:
            box(d,rect,color if enabled else (65,78,88),background)
            center(d,rect,label,text if enabled else (98,111,120),2)
    d.text(200,469,'OP PUSH: TAP / SHIFT+PUSH OR PRESET: CLOSE',dim,2)
