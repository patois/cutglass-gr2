# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only result messages for committed top-row button actions."""
import time
from tempo_ui import upper_feedback_bounds

TOP_BUTTONS=('WIN','FIL','MIX','ENV','MOD','EFX','PEQ','MAC')

def result(c,name,shifted,scene):
    deck='DECK '+str(c.deck_index+1)
    if name in ('WIN','FIL'):
        action='FOCUS' if shifted and (scene==2 or c.view in (2,3)) else 'RESET VIEW' if shifted else 'VIEW'
        return name+' / '+action,deck
    if name=='MIX':return ('SHIFT+MIX / GUIDE','OPEN' if c.help else 'CLOSED') if shifted else ('MIX / VIEW','DECK 1+2 / ACTIVE '+str(c.deck_index+1))
    if name=='ENV':return ('ENV / SPEED / '+deck,f'{c.values["rpm"]:.2f} RPM') if shifted else ('ENV / QUARTZ / '+deck,f'PITCH {c.values["pitch"]*100:+.2f}%')
    if name=='MOD':return None  # The compact compensation message supplies the result.
    if name=='EFX':
        return 'FX / CAMERA LINK','LINKED / ABSOLUTE' if c.visuals_linked else 'INDIVIDUAL'
    if name=='PEQ':return 'EQ / ENCODER BANK',c.encoder_bank
    if name=='MAC':
        return ('MAC / FILES / '+deck,'OPEN' if c.view==3 else 'CLOSED')
    raise ValueError('Not a top-row button')

def popup_opacity(d,opacity,bounds):
    region=getattr(d,'opacity_region',None)
    return region(opacity,bounds) if region else d.opacity(opacity)

def draw(d,c,t):
    popup=c.button_popup
    if not c.button_popups or not popup or time.monotonic()>=popup[2]:return
    opacity=c.values['scope_opacity']
    if opacity<=0:return
    title,label,_=popup
    x,w=upper_feedback_bounds(c,440);y=78
    with popup_opacity(d,opacity,(x,y,w,88)):
        d.alpha_rect(x,y,w,88,t['ink'],255)
        d.alpha_rect(x,y,3,88,t['accent'],255)
        d.text(x+18,y+13,title,t['dim'],2)
        d.text(x+18,y+43,label,t['text'],max(1,min(3,int((w-36)/(max(1,len(label))*6)))))
