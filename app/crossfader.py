# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Crossfader transfer laws and read-only previews of their actual gains."""
from functools import lru_cache
import math

# Preserve the original BLEND=0 / SHARP=1 preset and native API meanings.
FADER_CURVES=('BLEND','SHARP','EQUAL POWER','LINEAR')

def curve_code(curve):return FADER_CURVES.index(curve) if curve in FADER_CURVES else 0

def crossfade_gains(value,curve='BLEND',lag_mm=1):
    value=max(0,min(1,float(value)))
    if curve=='EQUAL POWER':
        if value==0:return 1.,0.
        if value==1:return 0.,1.
        return math.cos(value*math.pi/2),math.sin(value*math.pi/2)
    if curve=='LINEAR':return 1-value,value
    if curve!='SHARP':return min(1,2*(1-value)),min(1,2*value)
    lag=max(0,min(5,float(lag_mm)))/100
    return max(0,min(1,(1-value-lag)/.01)),max(0,min(1,(value-lag)/.01))

@lru_cache(maxsize=128)
def curve_lines(curve,lag,x,y,w,h):
    # Include the SHARP corners explicitly, even in a small preview.
    positions={i/64 for i in range(65)}
    if curve=='SHARP':
        gap=max(0,min(5,lag))/100
        positions.update((gap,gap+.01,1-gap-.01,1-gap))
    gains=[crossfade_gains(p,curve,lag) for p in sorted(positions)]
    return tuple(tuple((x+p*(w-1),y+(1-g[channel])*(h-1)) for p,g in zip(sorted(positions),gains)) for channel in (0,1))

def curve_plot_rect(x,y,w,h):
    height=min(h-5,(w-5)/2)
    if height<=0:return None
    width=height*2
    return x+(w-width-1)/2,y+(h-height-1)/2,width+1,height+1

def draw_curve(d,c,t,x,y,w,h,*,curve=None,show_position=True):
    """Deck-colored gain curves and an active-mix marker, without touch capture."""
    plot=curve_plot_rect(x,y,w,h)
    if plot is None:return
    left,top,width,height=plot
    d.rect(left-2,top-2,width+4,height+4,t['ink'])
    d.line(((left,top+height-1),(left+width-1,top+height-1)),t['dim'])
    position=max(0,min(1,c.values['mix']));mark=left+position*(width-1)
    if show_position:d.line(((mark,top),(mark,top+height-1)),t['dim'])
    for points,color in zip(curve_lines(curve or c.fader_curve,c.values['cut_lag'],left,top,width,height),(t['live'],t['vinyl'])):
        d.line(points,color)


def draw_position(d,c,x0,x1,top,ink,accent):
    """Show live physical position, with a separate saved audio pickup target."""
    if c.pickup:
        target=x0+(x1-x0)*c.values['mix']
        d.rect(target-1,top+14,2,15,accent)
    if c.previous is None:return
    thumb=x0+(x1-x0)*c.previous/65535
    texture=getattr(d,'fader_thumbs',{}).get(c.theme)
    if texture is not None:d.blit(texture,thumb-9,top+17,18,9,90)
    else:
        d.rect(thumb-6,top+14,13,15,(170,179,174));d.rect(thumb-1,top+15,2,13,ink)


def gain_cue(gain,color,enabled=True):
    """Use amber/red near silence; CUT means exact transfer-law silence."""
    if not enabled:return color,f'{gain*100:.0f}%'
    amount=max(0.,min(1.,gain/.2))
    low,high=((255,65,45),(255,200,45)) if amount<.5 else ((255,200,45),color)
    blend=amount*2 if amount<.5 else (amount-.5)*2
    shade=tuple(round(a+(b-a)*blend) for a,b in zip(low,high))
    label='0% CUT' if gain==0 else '<1%' if gain<.005 else f'{gain*100:.0f}%'
    return shade,label


def draw_gain_readout(d,x,y,label,color,gain,enabled):
    """Give low-gain text its own contrast plate inside the shared opacity layer."""
    if enabled and gain<.2:
        width=len(label)*6+6
        d.rect(x-3,y-3,width,13,(245,245,235))
        d.rect(x-2,y-2,width-2,11,color if gain==0 else (7,11,15))
        if gain>0:d.rect(x-2,y+7,width-2,2,color)
        color=(7,11,15) if gain==0 else (255,255,245)
    d.text(x,y,label,color,1)


def draw_gain_lane(d,x,y,width,color,gain,enabled,ink,*,mirror=False):
    if not enabled:
        d.rect(x,y,width,2,tuple(int(channel*.4) for channel in color));return
    shade,_=gain_cue(gain,color)
    # Expand the final 20% into a full lane of travel, so shape carries the cue
    # even when the complete overlay is composited over bright artwork.
    d.rect(x,y-2,width,10,(235,240,235))
    d.rect(x+1,y-1,width-2,8,(7,11,15))
    fill=(width-4)*max(0.,min(1.,gain/.2))
    if fill>0:d.rect(x+width-2-fill if mirror else x+2,y,fill,6,shade)
