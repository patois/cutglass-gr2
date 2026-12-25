# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Opt-in angular grip protection and shared, read-only scratch feedback."""
import math
from functools import lru_cache

from geometry import WIDTH,HEIGHT,overview_transform

ARC_OFFSETS=tuple(i*math.pi/48 for i in range(-8,9))

@lru_cache(maxsize=32)
def _guard_radius(width,height,zoom,qx,qy):
    # Encoded-cell support, not a measured physical fingertip-noise model.
    return max(4,math.hypot(qx/((WIDTH/width)*zoom),qy/((HEIGHT/height)*zoom))/2)

def hold_contact(geometry,contact,x,y,angle,radius,deadzone,view,stamp,half_width,quantum=None,prior=None):
    """Reject an ambiguous spindle-crossing chord and reanchor on leaving hold.

    This is only used by SPINDLE GUARD. Report intervals and release fitting
    remain owned by Motion; no audio buffering or interpolation is added.
    """
    motion=contact[1]
    # The input controller validates the quantum once for both calculations.
    guard_mm=4 if quantum is None else _guard_radius(
        geometry.width_mm,geometry.height_mm,geometry.actual_zoom(view),quantum[0],quantum[1])
    motion.guard_radius_mm=guard_mm
    deadzone*=guard_mm/4
    boundary=deadzone*(1.25 if motion.suspended else 1)
    hold=radius<=boundary
    if not hold and not motion.suspended:
        previous,r0,_,_=prior if prior is not None else geometry.contact(contact[2],contact[3],view)
        # Within a quarter turn, both endpoints project at least 1/sqrt(2)
        # of their radii onto the angular bisector. The whole chord stays
        # clear when both radii exceed twice the guard.
        if r0>2*deadzone and radius>2*deadzone and math.cos(angle-previous)>=0:return False
        ax,ay=r0*math.cos(previous),r0*math.sin(previous)
        bx,by=radius*math.cos(angle),radius*math.sin(angle)
        dx,dy=bx-ax,by-ay;length=dx*dx+dy*dy
        t=max(0,min(1,-(ax*dx+ay*dy)/length)) if length else 0
        hold=math.hypot(ax+t*dx,ay+t*dy)<=deadzone
    if hold:motion.suspend(angle,stamp,half_width)
    return hold

# Keep repeat positions for held fingers out of the general line cache.
# Geometry and angle are frame-local values. Never retain a controller.
@lru_cache(maxsize=8)
def _arc(cx,cy,sx,sy,radius,angle,native):
    if native:
        from display import Point
        points=(Point*len(ARC_OFFSETS))()
    else:points=[]
    for i,offset in enumerate(ARC_OFFSETS):
        a=angle+offset
        x=cx+radius*math.cos(a)*sx
        y=cy+radius*math.sin(a)*sy
        if native:
            point=points[i]
            point.x=int(x);point.y=int(y)
        else:points.append((x,y))
    return points

def prepare_guide(display):
    """Keep the geometry cache local to the display and off the input thread."""
    import ctypes as C
    from display import Point
    lib=display.audio.lib
    if not hasattr(lib,'deck_contact_arc') or not hasattr(display,'native_line'):return
    project=C.PYFUNCTYPE(C.c_int,C.c_void_p,C.c_int,*([C.c_double]*6))(('deck_contact_arc',lib))
    points_type=Point*len(ARC_OFFSETS)
    @lru_cache(maxsize=8)
    def arc(cx,cy,sx,sy,radius,angle):
        points=points_type()
        if project(points,len(points),cx,cy,sx,sy,radius,angle)!=len(points):
            return _arc(cx,cy,sx,sy,radius,angle,True)
        return points
    display.contact_arc=arc


def draw_guide(display,controller,geometry,color):
    if not controller.scratch_guide:return
    contacts=[c for c in controller.contacts.values() if c[0]=='disk']
    if not contacts:return
    cx,cy,sx,sy=overview_transform(geometry.width_mm,geometry.height_mm,geometry.size,
                                   geometry.overview_zoom,geometry.pan_x,geometry.pan_y)
    radius=max(getattr(c[1],'guard_radius_mm',4)*(1.25 if geometry.record_angle and c[1].suspended else 1) for c in contacts)
    quiet=tuple(round(v*.65) for v in color)
    display.line(geometry.overview_outline(radius,24),quiet)
    center=(cx,cy)
    # One opaque polyline draws all spokes; returning to the center retraces
    # the same pixels. Batch equal-color contact squares after the lines.
    spokes=[center]
    project_arc=getattr(display,'contact_arc',None)
    locked=getattr(controller,'locked_radius_mm',None)
    for contact in contacts:
        if not contact[1].suspended:
            spokes.extend((contact[2:4],center))
            # Use the same circular guide in both compensation modes,
            # including beyond the rim. It never captures or changes input.
            angle,radius,_,limit=geometry.contact(*contact[2:4],0)
            radius=radius/limit*geometry.radius if locked is None else locked
            native=getattr(display,'native_line',None)
            points=(project_arc(cx,cy,sx,sy,radius,angle) if project_arc else
                    _arc(cx,cy,sx,sy,radius,angle,bool(native)))
            if native:native(points,len(points),quiet)
            else:display.line(points,quiet)
    if len(spokes)>1:display.line(spokes,quiet)
    for suspended,ink in ((True,quiet),(False,color)):
        for contact in contacts:
            if contact[1].suspended==suspended:
                x,y=contact[2:4];display.rect(x-2,y-2,4,4,ink)
