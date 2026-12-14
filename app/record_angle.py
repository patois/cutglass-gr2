# SPDX-License-Identifier: MIT
"""Opt-in angular grip protection and shared, read-only scratch feedback."""
import math
import time

CIRCLE=tuple((math.cos(i*math.tau/24),math.sin(i*math.tau/24)) for i in range(25))

def hold_contact(geometry,contact,x,y,angle,radius,deadzone,view,stamp,half_width,quantum=None):
    """Reject an ambiguous spindle-crossing chord and reanchor on leaving hold.

    This is only used by SPINDLE GUARD. Report intervals and release fitting
    remain owned by Motion; no audio buffering or interpolation is added.
    """
    motion=contact[1]
    if isinstance(quantum,(tuple,list)) and len(quantum)==2 and all(type(v) in (float,int) and math.isfinite(v) and 0<v<=64 for v in quantum):
        zoom=geometry.actual_zoom(view)
        half_cell=math.hypot(quantum[0]/(geometry.px*zoom),quantum[1]/(geometry.py*zoom))/2
        # Encoded-cell support, not a measured physical fingertip-noise model.
        guard_mm=max(4,half_cell)
    else:guard_mm=4
    motion.guard_radius_mm=guard_mm
    deadzone*=guard_mm/4
    boundary=deadzone*(1.25 if motion.suspended else 1)
    hold=radius<=boundary
    if not hold and not motion.suspended:
        previous,r0,_,_=geometry.contact(contact[2],contact[3],view)
        ax,ay=r0*math.cos(previous),r0*math.sin(previous)
        bx,by=radius*math.cos(angle),radius*math.sin(angle)
        dx,dy=bx-ax,by-ay;length=dx*dx+dy*dy
        t=max(0,min(1,-(ax*dx+ay*dy)/length)) if length else 0
        hold=math.hypot(ax+t*dx,ay+t*dy)<=deadzone
    if hold:motion.suspend(angle,stamp,half_width)
    return hold

def draw_guide(display,controller,geometry,color):
    if not controller.scratch_guide:return
    contacts=[c for c in controller.contacts.values() if c[0]=='disk']
    if not contacts:return
    project=geometry.overview_project
    radius=max(getattr(c[1],'guard_radius_mm',4)*(1.25 if geometry.record_angle and c[1].suspended else 1) for c in contacts)
    quiet=tuple(round(v*.65) for v in color)
    display.line([project(x*radius,y*radius) for x,y in CIRCLE],quiet)
    center=project(0,0)
    # One opaque polyline draws all spokes; returning to the center retraces
    # the same pixels. Batch equal-color contact squares after the lines.
    spokes=[center]
    for contact in contacts:
        if not contact[1].suspended:
            spokes.extend((contact[2:4],center))
            if not geometry.compensates_zoom:
                # A short path around the actual current radius, including
                # beyond the record rim. It never captures or changes input.
                angle,radius,_,limit=geometry.contact(*contact[2:4],0)
                radius=radius/limit*geometry.radius
                arc=[project(radius*math.cos(angle+i*math.pi/48),radius*math.sin(angle+i*math.pi/48)) for i in range(-8,9)]
                display.line(arc,quiet)
    if len(spokes)>1:display.line(spokes,quiet)
    for suspended,ink in ((True,quiet),(False,color)):
        for contact in contacts:
            if contact[1].suspended==suspended:
                x,y=contact[2:4];display.rect(x-2,y-2,4,4,ink)

def draw_hint(display,controller,palette):
    hint=controller.scratch_hint
    if hint is None:return
    message,until=hint
    if until is None:
        until=time.monotonic()+2.5;controller.scratch_hint=(message,until)
    if time.monotonic()>=until:
        controller.scratch_hint=None;return
    if not controller.scratch_guide:return
    left,right=controller.content_bounds
    width=len(message)*9+24
    x=(left+right-width)/2
    display.alpha_rect(x,44,width,31,palette['ink'],220)
    display.text(x+12,54,message,palette['accent'],1.5)
