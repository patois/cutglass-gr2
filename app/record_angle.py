# SPDX-License-Identifier: MIT
"""Opt-in record-angle grip protection and transient, read-only feedback."""
import math

CIRCLE=tuple((math.cos(i*math.tau/24),math.sin(i*math.tau/24)) for i in range(25))

def hold_contact(geometry,contact,x,y,angle,radius,deadzone,view,stamp,half_width,quantum=None):
    """Reject an ambiguous spindle-crossing chord and reanchor on leaving hold.

    This is only used by RECORD ANGLE. Report intervals and release fitting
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
    if not geometry.record_angle:return
    contacts=[c for c in controller.contacts.values() if c[0]=='disk']
    if not contacts:return
    project=geometry.overview_project
    radius=getattr(contacts[0][1],'guard_radius_mm',4)*(1.25 if contacts[0][1].suspended else 1)
    quiet=tuple(round(v*.65) for v in color)
    display.line([project(x*radius,y*radius) for x,y in CIRCLE],quiet)
    center=project(0,0)
    for index,contact in enumerate(contacts):
        x,y=contact[2:4]
        if index==0 and not contact[1].suspended:display.line([center,(x,y)],quiet)
        display.rect(x-2,y-2,4,4,color if index==0 else quiet)
