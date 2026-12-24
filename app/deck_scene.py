# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""One overview camera, spatial deck projections and matching record hits."""
from tempo_ui import TEMPO_INSET,TEMPO_WIDTH
from theme_layouts import geometry_layout,layout as theme_layout
from geometry import Geometry,OVERVIEW_TOP,inside,performance_bounds,performance_bottom

# Presentation spacing, not a measured physical mounting distance.
DECK_SPACING=500.0
COMBINED_SPLIT=512
BASE=(-190.,-170.,453.,360.)

def projection(camera,record,offset=0):
    g=Geometry(**record.__dict__);g.overview_zoom=camera.overview_zoom
    wanted=camera.overview_project(offset,0);current=g.overview_project(0,0)
    g.pan_x+=(wanted[0]-current[0])/(g.px*g.overview_zoom)
    g.pan_y+=(wanted[1]-current[1])/(g.py*g.overview_zoom)
    # A neighboring projection may lie outside the editable pan range. It is
    # an ephemeral render/input transform, never serialized as a camera.
    return g

def combined_slot(c,index):
    # Read-only meter docks overlay equal screen halves; they never move the split.
    return index*COMBINED_SPLIT,OVERVIEW_TOP,COMBINED_SPLIT,performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)-OVERVIEW_TOP

def combined_fit(c,layout=None):
    _,_,width,height=combined_slot(layout or c,0)
    record=theme_layout(c.theme,getattr(c,'deck_index',0));box=record['box'] if record else BASE
    return min((width-32)/(box[2]*c.geometry.px),(height-64)/(box[3]*c.geometry.py))

def geometries(controllers,selected):
    owner=controllers[selected]
    if getattr(owner,'scene_view',selected)==2:
        result=[]
        for index,c in enumerate(controllers):
            g=Geometry(**c.geometry.__dict__);g.pan_x=g.pan_y=0.
            g.overview_zoom=getattr(c,'combined_zoom',None) or combined_fit(c,owner)
            g.art_theme=c.theme;g.art_index=index
            record=geometry_layout(g);box=record['box'] if record else BASE
            x,y,w,h=combined_slot(owner,index)
            cx,cy=g.overview_project(box[0]+box[2]/2,box[1]+box[3]/2)
            g.pan_x+=(x+w/2-cx)/(g.px*g.overview_zoom)+getattr(c,'combined_pan_x',0)
            g.pan_y+=(y+h/2+12-cy)/(g.py*g.overview_zoom)+getattr(c,'combined_pan_y',0)
            # Keep camera fitting in its existing slot, but draw and route
            # contacts beneath the read-only monitor and lower-bar overlays.
            # Retain the same split so neither deck crosses into its neighbor.
            left=0 if index==0 else x
            right=x+w if index==0 else 1024
            g.scene_clip=(left,y,right-left,600-y);result.append(g)
        target=tuple(result)
    else:
        camera=owner.geometry
        target=tuple(projection(camera,c.geometry,(i-selected)*DECK_SPACING) for i,c in enumerate(controllers))
        for i,g in enumerate(target):g.art_theme=controllers[i].theme;g.art_index=i
    slide=getattr(owner,'view_slide',None)
    return slide.project(target,DECK_SPACING) if slide else target

def scene_contains(g,x,y):
    return not hasattr(g,'scene_clip') or inside(g.scene_clip,x,y)

def record_hit(g,x,y):
    _,radius,_,limit=g.contact(x,y,0)
    return radius<limit and OVERVIEW_TOP<=y<600 and 0<=x<1024 and scene_contains(g,x,y)

def deck_bounds(g):
    record=geometry_layout(g);box=record['box'] if record else BASE
    left,top=g.overview_project(min(box[0],-180),min(box[1],-180))
    right,bottom=g.overview_project(max(box[0]+box[2],180),max(box[1]+box[3],180))
    return left,top,right,bottom

def visible(g):
    left,top,right,bottom=deck_bounds(g)
    x,y,w,h=getattr(g,'scene_clip',(0,OVERVIEW_TOP,1024,600-OVERVIEW_TOP))
    return right>x and left<x+w and bottom>y and top<y+h

def neighbor_opacity(g):
    """Fade a neighbor across the last visible portion of its chassis."""
    left,top,right,bottom=deck_bounds(g)
    x,y,w,h=getattr(g,'scene_clip',(0,OVERVIEW_TOP,1024,600-OVERVIEW_TOP))
    horizontal=max(0,min(right,x+w)-max(left,x))/max(1,right-left)
    vertical=max(0,min(bottom,y+h)-max(top,y))/max(1,bottom-top)
    amount=max(0,min(1,min(horizontal,vertical)/.55))
    return amount*amount*(3-2*amount)

def badge_rect(g,controls=None):
    record=geometry_layout(g);box=record['box'] if record else BASE
    x,y=g.overview_project(box[0],box[1]);right,bottom=g.overview_project(box[0]+box[2],box[1]+box[3])
    if right-x<100 or bottom-y<60:return None
    cx,cy=g.overview_project(0,-166)
    rect=(cx-39,min(y,cy)-32,78,26)
    left,right=performance_bounds(controls.monitor_layout) if controls else (0,1024)
    limit=performance_bottom(controls.monitor_layout,controls.fader_bar,controls.transport_bar) if controls else 600
    if hasattr(g,"scene_clip"):
        sx,sy,sw,sh=g.scene_clip;left=max(left,sx);right=min(right,sx+sw)
    if not (left<=rect[0] and rect[0]+rect[2]<=right and OVERVIEW_TOP<=rect[1] and rect[1]+rect[3]<=limit):
        return None
    if controls and getattr(controls,'scene_view',None)==2 and hasattr(g,'scene_clip'):
        # Keep the badge above the bank legend. Reserve the tempo panel
        # on both halves so changing focus never moves the next target.
        x,y,w,h=rect
        if controls.beats:x=max(x,left+TEMPO_INSET+TEMPO_WIDTH+6)
        return x,min(y,44),w,h
    return rect

def ui_reserved(c,x,y):
    return y<OVERVIEW_TOP

# Custom rim-braking pads occupy chassis corners, outside the rotating record.
CORNERS=((-190.,-170.,40.,40.),(223.,-170.,40.,40.),(-190.,150.,40.,40.),(223.,150.,40.,40.))

def corner_rects(g,c):
    if not visible(g):return ()
    limit=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    result=[]
    for pad,(x,y,w,h) in enumerate(CORNERS):
        left,top=g.overview_project(x,y);right,bottom=g.overview_project(x+w,y+h)
        sx,sy,sw,sh=getattr(g,'scene_clip',(0,OVERVIEW_TOP,1024,limit-OVERVIEW_TOP))
        left,top=max(sx,left),max(sy,top)
        right,bottom=min(sx+sw,right),min(sy+sh,bottom)
        if right-left>=24 and bottom-top>=24:result.append((pad,(left,top,right-left,bottom-top)))
    return tuple(result)

# Additional custom push controls; chassis space outside the platter.
PUSH_PADS=((185.,-70.,60.,45.),(185.,-15.,60.,45.))

def pad_rects(g,c):
    result=[]
    if not visible(g):return tuple(result)
    limit=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    record=geometry_layout(g)
    from visual_review import button_bounds
    from cap_art import bounds as approved_bounds
    theme=getattr(g,'art_theme',getattr(c,'theme','SILVER'));index=getattr(g,'art_index',0)
    buttons=button_bounds(theme,index) or approved_bounds(theme,index)
    for pad,(x,y,w,h) in enumerate(buttons,4):
        left,top=g.overview_project(x,y);right,bottom=g.overview_project(x+w,y+h)
        sx,sy,sw,sh=getattr(g,'scene_clip',(0,OVERVIEW_TOP,1024,limit-OVERVIEW_TOP))
        left,top=max(sx,left),max(sy,top)
        right,bottom=min(sx+sw,right),min(sy+sh,bottom)
        if right-left>=24 and bottom-top>=20:
            # Keep short approved caps usable at the former small-camera fit.
            # At .1 zoom this adds only a fraction of a pixel per edge; retain
            # clipping and disable targets that become too small to identify.
            middle=(top+bottom)/2;top=max(sy,OVERVIEW_TOP,min(top,middle-12));bottom=min(sy+sh,limit,max(bottom,middle+12))
            if bottom-top>=24:result.append((pad,(left,top,right-left,bottom-top)))
    return tuple(result)

def rim_polar(g,x,y):
    import math
    cx,cy=g.overview_project(0,0)
    dx=(x-cx)/(g.px*g.overview_zoom);dy=(y-cy)/(g.py*g.overview_zoom)
    return math.atan2(dy,dx),math.hypot(dx,dy)

def pitch_rect(g,c):
    """Chassis pitch target, clipped exactly like the visible deck controls."""
    if not visible(g):return None
    record=geometry_layout(g)
    if record:
        x,y,w,h=record['slot'];center=x+w/2
        left,top=g.overview_project(center-24,y-5);right,bottom=g.overview_project(center+24,y+h+5)
    else:left,top=g.overview_project(195,70);right,bottom=g.overview_project(243,145)
    lo,hi=performance_bounds(c.monitor_layout);limit=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    if hasattr(g,'scene_clip'):lo,hi,limit=0,1024,600
    sx,sy,sw,sh=getattr(g,'scene_clip',(lo,OVERVIEW_TOP,hi-lo,limit-OVERVIEW_TOP))
    left,top=max(lo,sx,left),max(OVERVIEW_TOP,sy,top)
    right,bottom=min(hi,sx+sw,right),min(limit,sy+sh,bottom)
    return (left,top,right-left,bottom-top) if right-left>=24 and bottom-top>=24 else None

def pitch_from_y(g,y,range_percent):
    record=geometry_layout(g)
    if record:
        _,slot_y,_,height=record['slot'];half=record['thumb'][3]/2
        top=g.overview_project(0,slot_y+half)[1];bottom=g.overview_project(0,slot_y+height-half)[1]
    else:top=g.overview_project(0,82)[1];bottom=g.overview_project(0,134)[1]
    pitch=(1-2*max(0,min(1,(y-top)/(bottom-top))))*range_percent/100
    return 0. if abs(pitch)<=.001 else pitch

def rim_hit(g,x,y):
    return 0<=x<1024 and OVERVIEW_TOP<=y<600 and scene_contains(g,x,y) and 159<=rim_polar(g,x,y)[1]<=166

def rim_half_width(g,x,y,quantum):
    import math
    if not isinstance(quantum,(tuple,list)) or len(quantum)!=2 or not all(type(v) in (float,int) and math.isfinite(v) and 0<v<=64 for v in quantum):return 0
    angle,radius=rim_polar(g,x,y)
    if radius<4:return 0
    bound=0
    for sx in (-1,1):
        for sy in (-1,1):
            corner=rim_polar(g,x+sx*quantum[0]/2,y+sy*quantum[1]/2)[0]
            bound=max(bound,abs(math.atan2(math.sin(corner-angle),math.cos(corner-angle))))
    return bound
