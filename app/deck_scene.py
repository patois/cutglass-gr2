# SPDX-License-Identifier: MIT
"""One overview camera, spatial deck projections and matching record hits."""
from geometry import Geometry,OVERVIEW_TOP,CAMERA_RESET_BUTTON,physical_control_rect,inside,performance_bounds,performance_bottom

# Presentation spacing, not a measured physical mounting distance.
DECK_SPACING=500.0
BASE=(-190.,-170.,453.,360.)

def projection(camera,record,offset=0):
    g=Geometry(**record.__dict__);g.overview_zoom=camera.overview_zoom
    wanted=camera.overview_project(offset,0);current=g.overview_project(0,0)
    g.pan_x+=(wanted[0]-current[0])/(g.px*g.overview_zoom)
    g.pan_y+=(wanted[1]-current[1])/(g.py*g.overview_zoom)
    # A neighboring projection may lie outside the editable pan range. It is
    # an ephemeral render/input transform, never serialized as a camera.
    return g

def geometries(controllers,selected):
    if getattr(controllers[selected],'scene_view',selected)==2:
        c=controllers[selected];camera=Geometry(**c.geometry.__dict__)
        left,right=performance_bounds(c.monitor_layout);bottom=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
        # Fit both chassis with a shared metric and symmetric scene center.
        camera.overview_zoom=min((right-left-32)/((DECK_SPACING+453)*camera.px),(bottom-OVERVIEW_TOP-48)/(360*camera.py))
        cx,cy=camera.overview_project(BASE[0]+BASE[2]/2,BASE[1]+BASE[3]/2)
        camera.pan_x+=((left+right)/2-cx)/(camera.px*camera.overview_zoom)
        camera.pan_y+=((OVERVIEW_TOP+bottom)/2+12-cy)/(camera.py*camera.overview_zoom)
        return tuple(projection(camera,c.geometry,(i-.5)*DECK_SPACING) for i,c in enumerate(controllers))
    camera=controllers[selected].geometry
    return tuple(projection(camera,c.geometry,(i-selected)*DECK_SPACING) for i,c in enumerate(controllers))

def record_hit(g,x,y):
    _,radius,_,limit=g.contact(x,y,0)
    return radius<limit and OVERVIEW_TOP<=y<600 and 0<=x<1024

def visible(g):
    cx,cy=g.overview_project(0,0);rx=166*g.px*g.overview_zoom;ry=166*g.py*g.overview_zoom
    return cx+rx>0 and cx-rx<1024 and cy+ry>OVERVIEW_TOP and cy-ry<600

def badge_rect(g,controls=None):
    x,y=g.overview_project(BASE[0],BASE[1]);right,bottom=g.overview_project(BASE[0]+BASE[2],BASE[1]+BASE[3])
    if right-x<100 or bottom-y<60:return None
    cx,cy=g.overview_project(0,-166)
    rect=(cx-39,min(y,cy)-32,78,26)
    left,right=performance_bounds(controls.monitor_layout) if controls else (0,1024)
    limit=performance_bottom(controls.monitor_layout,controls.fader_bar,controls.transport_bar) if controls else 600
    return rect if left<=rect[0] and rect[0]+rect[2]<=right and OVERVIEW_TOP<=rect[1] and rect[1]+rect[3]<=limit else None

def ui_reserved(c,x,y):
    return y<OVERVIEW_TOP or inside(physical_control_rect(CAMERA_RESET_BUTTON,c.monitor_layout),x,y)

# Custom rim-braking pads occupy chassis corners, outside the rotating record.
CORNERS=((-190.,-170.,40.,40.),(223.,-170.,40.,40.),(-190.,150.,40.,40.),(223.,150.,40.,40.))

def corner_rects(g,c):
    if not visible(g):return ()
    limit=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    result=[]
    for pad,(x,y,w,h) in enumerate(CORNERS):
        left,top=g.overview_project(x,y);right,bottom=g.overview_project(x+w,y+h)
        left,top=max(0,left),max(OVERVIEW_TOP,top)
        right,bottom=min(1024,right),min(limit,bottom)
        if right-left>=24 and bottom-top>=24:result.append((pad,(left,top,right-left,bottom-top)))
    return tuple(result)

# Additional custom push controls; chassis space outside the platter.
PUSH_PADS=((185.,-70.,60.,45.),(185.,-15.,60.,45.))

def pad_rects(g,c):
    result=[]
    if not visible(g):return tuple(result)
    limit=performance_bottom(c.monitor_layout,c.fader_bar,c.transport_bar)
    for pad,(x,y,w,h) in enumerate(PUSH_PADS,4):
        left,top=g.overview_project(x,y);right,bottom=g.overview_project(x+w,y+h)
        left,top=max(0,left),max(OVERVIEW_TOP,top)
        right,bottom=min(1024,right),min(limit,bottom)
        if right-left>=24 and bottom-top>=24:result.append((pad,(left,top,right-left,bottom-top)))
    return tuple(result)

def rim_polar(g,x,y):
    import math
    cx,cy=g.overview_project(0,0)
    dx=(x-cx)/(g.px*g.overview_zoom);dy=(y-cy)/(g.py*g.overview_zoom)
    return math.atan2(dy,dx),math.hypot(dx,dy)

def rim_hit(g,x,y):
    return 0<=x<1024 and OVERVIEW_TOP<=y<600 and 159<=rim_polar(g,x,y)[1]<=166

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
