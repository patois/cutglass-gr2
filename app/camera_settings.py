# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Explicit global camera editor; deck and framing are never implicit targets."""
import math

FIELDS=('zoom','pan_x','pan_y','reset','actual')
KEYS=tuple('camera_'+deck+'_'+field for deck in ('both','d1','d2') for field in FIELDS)

def camera_field(key):
    return key.split('_',2)[2] if key in KEYS else None

def targets(c,key):
    decks=getattr(c,'theme_decks',(c,))
    if key.startswith('camera_both_'):return decks
    index=0 if key.startswith('camera_d1_') else 1
    return (decks[min(index,len(decks)-1)],)

def zoom(c,target):
    if c.camera_family=='TWO DECKS':
        from deck_scene import combined_fit
        return target.combined_zoom if target.combined_zoom is not None else min(1.,combined_fit(target,c))
    return target.geometry.overview_zoom

def value(c,key):
    field=camera_field(key);target=c if key.startswith('camera_both_') else targets(c,key)[0]
    if field=='zoom':return zoom(c,target)
    if field in ('pan_x','pan_y'):
        return getattr(target,'combined_'+field) if c.camera_family=='TWO DECKS' else getattr(target.geometry,field)
    return None

def refresh(c):
    callback=getattr(c,'camera_refresh',None)
    if callback:callback(force=True)
    c.action('geometry')

def change(c,key,requested,*,encoder=False):
    field=camera_field(key)
    if field is None:return
    selected=c if key.startswith('camera_both_') else targets(c,key)[0]
    if field=='reset':
        from deck_scene import combined_fit
        fitted=combined_fit(selected,c) if c.camera_family=='TWO DECKS' else selected.geometry.overview_fit
        updates=dict(zoom=min(1.,fitted),pan_x=0.,pan_y=0.)
    elif field=='actual':updates=dict(zoom=1.)
    else:
        if type(requested) not in (int,float) or not math.isfinite(requested):return
        low,high=(.05,1.) if field=='zoom' else (-360.,360.)
        updates={field:max(low,min(high,float(requested)))}
    for target in targets(c,key):
        for name,number in updates.items():
            if not encoder or target is not selected:target.detents.clear((id(target),name,c.camera_family))
            if c.camera_family=='TWO DECKS':setattr(target,'combined_'+name,number)
            else:setattr(target.geometry,'overview_zoom' if name=='zoom' else name,number)
        target.preferences_dirty=True
    refresh(c)

def link(c,enabled):
    decks=getattr(c,'theme_decks',(c,))
    for target in decks:
        target.visuals_linked=enabled;target.preferences_dirty=True
        if enabled and target is not c:
            for name in ('overview_zoom','pan_x','pan_y'):setattr(target.geometry,name,getattr(c.geometry,name))
            for name in ('combined_zoom','combined_pan_x','combined_pan_y'):setattr(target,name,getattr(c,name))
    refresh(c)

def turn(c,key,encoder,delta,stamp):
    field=camera_field(key)
    if field not in ('zoom','pan_x','pan_y'):return
    current=value(c,key);gain=c.acceleration.gain(encoder,delta,c.shift,stamp)
    if field=='zoom':
        travel=.035*(1+(gain-1)/3)*(.5 if c.shift else 1)
        logarithmic=True
    else:
        if c.invert_pan:delta=-delta
        extent=(1024/c.geometry.px if field=='pan_x' else 600/c.geometry.py)/zoom(c,targets(c,key)[0])
        travel=.0125*extent*(1+(gain-1)/3)*(.5 if c.shift else 1)
        logarithmic=False
    target=c if key.startswith('camera_both_') else targets(c,key)[0]
    token=(id(target),field,c.camera_family)
    wanted=target.detents.adjust(token,encoder,current,delta,travel,(0.,) if field!='zoom' else (),stamp,
                                 (.05,1.) if field=='zoom' else (-360.,360.),logarithmic)
    change(c,key,wanted,encoder=True)

def numeric(key):return camera_field(key) in ('zoom','pan_x','pan_y')
