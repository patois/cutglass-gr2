# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""DJ EQ display units and the two-column deck encoder bank."""
from functools import lru_cache
import math
EQ_KEYS=('eq_high','eq_mid','eq_low','eq_trim')

def gain_label(position,kind='CLASSIC'):
    if kind=='ISOLATOR' and position<=-1:return 'KILL'
    db=(40*math.log10(1+position) if position<0 else 6*position) if kind=='ISOLATOR' else position*(26 if position<0 else 6)
    return f'{db:+.1f}DB'

@lru_cache(maxsize=32)
def eq_rows(kind,left,right):
    return tuple(tuple((f'D{i+1} '+('TRIM' if row==3 else key[3:].upper()),
                        f'{values[row]*100:.0f}%' if row==3 else gain_label(values[row],kind).removesuffix('DB'))
                       for i,values in enumerate((left,right))) for row,key in enumerate(EQ_KEYS))

@lru_cache(maxsize=32)
def utility_rows(shift,cue,curve,pan,zoom,gain,frames,opacity,slip):
    return ((('UNUSED','') if shift else ('PHONES',cue),('XFADE','EQ POWER' if curve=='EQUAL POWER' else curve)),
            (('PAN Y' if shift else 'PAN X',f'{pan:+.0f}MM'),('ZOOM',f'{zoom*100:.0f}%')),
            (('WAVE',f'{gain:.2f}X'),('WINDOW',f'{frames/48:.1f}MS')),
            (('OPACITY',f'{opacity*100:.0f}%'),('SLIP',f'{slip:.3f}')))

def bank_rows(c):
    if c.encoder_bank=='DJ EQ':
        decks=getattr(c,'theme_decks',(c,c))
        return eq_rows(c.eq_type,*(tuple(deck.values[key] for key in EQ_KEYS) for deck in decks))
    v=c.values
    return utility_rows(c.shift,c.cue_source,c.fader_curve,c.camera_pan('pan_y' if c.shift else 'pan_x'),
                        c.zoom_value,v['scope_gain'],v['scope_time'],v['scope_opacity'],v['slip'])

def bank_rect(c):
    return c.content_bounds[1]-202,76,194,72

def draw_bank(d,c,t):
    if not c.encoder_overlay or c.values['scope_opacity']<=0:return
    x,y,w,h=bank_rect(c)
    rows=bank_rows(c);bounds=(x-2,y-2,w+4,h+4)
    cache=getattr(d,'encoder_cache',None)
    opacity=c.values['scope_opacity']
    if cache is not None:
        key=(c.encoder_bank,c.eq_type,c.shift,tuple(t.items()),rows,getattr(d,'deck_colors',None))
        # During full-opacity edits, draw the changing panel directly.
        # Only switch to a texture target once the displayed values settle.
        if opacity>=1 and getattr(getattr(d,'ui_batch',None),'add_panel',None):
            previous=getattr(cache,'previous',None)
            cache.previous=(key,bounds)
            if previous!=cache.previous:
                paint_bank(d,c,t,x,y,w,h,rows)
                return
        cache.draw(key,bounds,opacity,lambda:paint_bank(d,c,t,x,y,w,h,rows))
        return
    region=getattr(d,'opacity_region',None)
    with (region(opacity,bounds) if region else d.opacity(opacity)):
        paint_bank(d,c,t,x,y,w,h,rows)

@lru_cache(maxsize=16)
def bank_labels(x,y,bank,kind,shift,rows,accent,live,vinyl,text):
    eq=bank=='DJ EQ'
    title='DJ EQ / '+kind+' / DB' if eq else 'UTILITY'
    if shift:title+=' / FINE' if eq else ' / SHIFT'
    labels=[(x+5,y+6,title,accent,1)]
    for row,pair in enumerate(rows):
        for col,(label,value) in enumerate(pair):
            color=(live if col==0 else vinyl) if eq else text
            # One line per physical row leaves the forward pad visible.
            baseline=y+20+row*13
            labels.append((x+5+col*95,baseline,label,color,1))
            if value:labels.append((x+94+col*95-len(value)*6,baseline,value,text,1))
    return tuple(labels)

def paint_bank(d,c,t,x,y,w,h,rows):
    labels=bank_labels(x,y,c.encoder_bank,c.eq_type,c.shift,rows,t['accent'],t['live'],t['vinyl'],t['text'])
    panel=(x,y,w,h,t['ink'])
    add=getattr(getattr(d,'ui_batch',None),'add_panel',None)
    if add and add((panel,),labels):return
    d.rect(*panel)
    for label in labels:d.text(*label)
