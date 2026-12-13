# SPDX-License-Identifier: MIT
"""Read-only result messages for committed top-row button actions."""
import time

TOP_BUTTONS=('WIN','FIL','MIX','ENV','MOD','EFX','PEQ','MAC')

def result(c,name,shifted,scene):
    deck='DECK '+str(c.deck_index+1)
    if name in ('WIN','FIL'):
        action='FOCUS' if shifted and (scene==2 or c.view==2) else 'RESET VIEW' if shifted else 'VIEW'
        return name+' / '+action,deck
    if name=='MIX':return 'MIX / VIEW','DECK 1+2'
    if name=='ENV':return 'ENV / SPEED / '+deck,f'{c.values["rpm"]:.2f} RPM'
    if name=='MOD':return 'MOD / QUARTZ / '+deck,f'PITCH {c.values["pitch"]*100:+.2f}%'
    if name=='EFX':
        if 'FEEDBACK LOOP' in c.notice:return 'FX / LIVE BLOCKED / '+deck,'CHANGE INPUT ROUTE'
        return 'FX / RETURN LIVE / '+deck,'DECK '+str(2-c.deck_index) if c.source=='other' else c.source.upper()
    if name=='PEQ':return 'EQ / ENCODER BANK',c.encoder_bank
    if name=='MAC':
        return ('MAC / HELP','OPEN' if c.help else 'CLOSED') if shifted else ('MAC / SETTINGS','OPEN' if c.view==2 else 'CLOSED')
    raise ValueError('Not a top-row button')

def draw(d,c,t):
    popup=c.button_popup
    if not c.button_popups or not popup or time.monotonic()>=popup[2]:return
    title,label,_=popup
    left,right=c.content_bounds;w=min(440,right-left-24);x=(left+right-w)/2;y=78
    d.alpha_rect(x,y,w,88,t['ink'],220)
    d.alpha_rect(x,y,3,88,t['accent'],230)
    d.text(x+18,y+13,title,t['dim'],2)
    d.text(x+18,y+43,label,t['text'],max(1,min(3,int((w-36)/(max(1,len(label))*6)))))
