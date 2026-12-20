# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""DJ EQ display units and the two-column deck encoder bank."""
import math
EQ_KEYS=('eq_high','eq_mid','eq_low','eq_trim')

def gain_label(position,kind='CLASSIC'):
    if kind=='ISOLATOR' and position<=-1:return 'KILL'
    db=(40*math.log10(1+position) if position<0 else 6*position) if kind=='ISOLATOR' else position*(26 if position<0 else 6)
    return f'{db:+.1f}DB'

def bank_rows(c):
    decks=getattr(c,'theme_decks',(c,c))
    if c.encoder_bank=='DJ EQ':
        return tuple(tuple((f'D{i+1} '+('TRIM' if key=='eq_trim' else key[3:].upper()),f'{deck.values[key]*100:.0f}%' if key=='eq_trim' else gain_label(deck.values[key],c.eq_type)) for i,deck in enumerate(decks)) for key in EQ_KEYS)
    labels=(('CUE '+c.cue_source,'XFADE'),('PAN Y' if c.shift else 'PAN X','ZOOM'),('SCOPE GAIN','SCOPE TIME'),('OPACITY','SLIP'))
    if c.shift:labels=(('SOURCE','XFADE'),*labels[1:])
    return tuple(tuple((label,'') for label in row) for row in labels)

def draw_bank(d,c,t):
    if not c.encoder_overlay or c.values['scope_opacity']<=0:return
    left,right=c.content_bounds;x=right-202;y=73;w=194;h=111
    rows=bank_rows(c);bounds=(x-2,y-2,w+4,h+4)
    cache=getattr(d,'encoder_cache',None)
    if cache is not None:
        cache.draw((c.encoder_bank,c.eq_type,tuple(t.items()),rows),bounds,c.values['scope_opacity'],
                   lambda:paint_bank(d,c,t,x,y,w,h,rows))
        return
    region=getattr(d,'opacity_region',None)
    with (region(c.values['scope_opacity'],(x-2,y-2,w+4,h+4)) if region else d.opacity(c.values['scope_opacity'])):
        paint_bank(d,c,t,x,y,w,h,rows)

def paint_bank(d,c,t,x,y,w,h,rows):
    d.rect(x,y,w,h,t['ink'])
    d.text(x+7,y+6,'EQ: '+('DJ EQ / '+c.eq_type if c.encoder_bank=='DJ EQ' else 'UTILITY'),t['accent'],1)
    for row,pair in enumerate(rows):
        for col,(label,value) in enumerate(pair):
            color=t['live'] if col==0 and c.encoder_bank=='DJ EQ' else t['vinyl'] if c.encoder_bank=='DJ EQ' else t['text']
            d.text(x+7+col*94,y+24+row*21,label,color,1)
            if value:d.text(x+7+col*94,y+33+row*21,value,t['dim'],1)
