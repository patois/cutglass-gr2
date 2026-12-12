# SPDX-License-Identifier: MIT
"""Physical record geometry and shared screen hit regions, in millimetres."""
import math
from dataclasses import dataclass

WIDTH,HEIGHT=1024,600
TOP_CENTERS=tuple((i+.5)*WIDTH/5 for i in range(5))
RECORD_DIAMETERS={7:174.6,10:250.8,12:301.6}
FOCUS_FRACTIONS={'INNER':.35,'MIDDLE':.6,'OUTER':.9}
OVERVIEW_CENTER=(512,390)
OVERVIEW_RADIUS=459
ORIENTATIONS=('VERTICAL','HORIZONTAL','LEFT','TOP')
ORIENTATION_LABELS={'VERTICAL':"3 O'CLOCK",'HORIZONTAL':"6 O'CLOCK",'LEFT':"9 O'CLOCK",'TOP':"12 O'CLOCK"}
TOP_HEIGHT=32
OVERVIEW_TOP=34
VINYL_TOP=69
SIZE_BUTTONS=((12,34,68,31),(86,34,68,31),(160,34,68,31))
FOCUS_BUTTONS=((248,34,88,31),(342,34,88,31),(436,34,88,31))
ORIENTATION_BUTTON=(540,34,152,31)
CALIBRATE_BUTTON=(704,34,94,31)
CAMERA_RESET_BUTTON=(810,34,82,31)
SIDE_TOP,SIDE_STEP,SIDE_HEIGHT=112,41,35

def inside(rect,x,y):
    a,b,w,h=rect
    return a<=x<a+w and b<=y<b+h

@dataclass
class Geometry:
    width_mm:float=154.0
    height_mm:float=86.0
    size:int=12
    focus:str='OUTER'
    orientation:str='VERTICAL'
    overview_scale:bool=True
    zoom:float=1.0
    pan_x:float=0.0
    pan_y:float=0.0
    def __post_init__(self):
        if not (math.isfinite(self.width_mm) and 100<=self.width_mm<=220 and math.isfinite(self.height_mm) and 50<=self.height_mm<=150):raise ValueError('Invalid panel dimensions')
        if not (math.isfinite(self.zoom) and .25<=self.zoom<=4 and math.isfinite(self.pan_x) and abs(self.pan_x)<=360 and math.isfinite(self.pan_y) and abs(self.pan_y)<=360):raise ValueError('Invalid vinyl camera')
        if type(self.overview_scale) is not bool:raise ValueError('Invalid overview travel mode')
        if self.size not in RECORD_DIAMETERS or self.focus not in FOCUS_FRACTIONS or self.orientation not in ORIENTATIONS:raise ValueError('Invalid record geometry')
    @property
    def diameter(self):return RECORD_DIAMETERS[self.size]
    @property
    def radius(self):return self.diameter/2
    @property
    def px(self):return WIDTH/self.width_mm
    @property
    def py(self):return HEIGHT/self.height_mm
    @property
    def fader_track(self):return 32,min(720,32+100*self.px)
    @property
    def center(self):
        distance=self.radius*FOCUS_FRACTIONS[self.focus]
        if self.orientation=='VERTICAL':return 780/self.px-distance,300/self.py
        if self.orientation=='LEFT':return 244/self.px+distance,300/self.py
        if self.orientation=='TOP':return 512/self.px,250/self.py+distance
        return 512/self.px,325/self.py-distance
    @property
    def cache_key(self):return self.width_mm,self.height_mm,self.size,self.focus,self.orientation,self.zoom,self.pan_x,self.pan_y
    def project_pixel(self,x,y):
        if self.zoom==1 and not self.pan_x and not self.pan_y:return x,y
        return 512+((x+self.pan_x*self.px)-512)*self.zoom,300+((y+self.pan_y*self.py)-300)*self.zoom
    def unproject_pixel(self,x,y):
        if self.zoom==1 and not self.pan_x and not self.pan_y:return x,y
        return 512+(x-512)/self.zoom-self.pan_x*self.px,300+(y-300)/self.zoom-self.pan_y*self.py
    def point(self,x,y):
        cx,cy=self.center;x,y=self.unproject_pixel(x,y)
        return x/self.px-cx,y/self.py-cy
    def project(self,x_mm,y_mm):
        cx,cy=self.center
        return self.project_pixel((cx+x_mm)*self.px,(cy+y_mm)*self.py)
    def overview_project(self,x_mm,y_mm):
        return self.project_pixel(OVERVIEW_CENTER[0]+x_mm*OVERVIEW_RADIUS/self.radius,OVERVIEW_CENTER[1]+y_mm*OVERVIEW_RADIUS/self.radius)
    def polar(self,x,y):
        a,b=self.point(x,y)
        return math.atan2(b,a),math.hypot(a,b)
    def scratch_delta(self,previous,angle,view):
        delta=math.atan2(math.sin(angle-previous),math.cos(angle-previous))
        if view!=0 or not self.overview_scale:return delta
        # A fraction f of the displayed radius represents f of the real
        # record radius. Its physical tangent arc is f*Rdisplay*metric*dtheta;
        # dividing by f*Rrecord cancels f. Angle itself retains the contact's
        # radius dependence. Integrate the anisotropic display metric rather
        # than treating horizontal and vertical millimetres as equal pixels.
        nodes=(0,-.5384693101056831,.5384693101056831,-.906179845938664,.906179845938664)
        weights=(.5688888888888889,.4786286704993665,.4786286704993665,.2369268850561891,.2369268850561891)
        pieces=max(1,math.ceil(abs(delta)/(math.pi/8)));half=delta/(2*pieces);arc=0
        for i in range(pieces):
            center=previous+(2*i+1)*half
            for node,weight in zip(nodes,weights):
                theta=center+half*node
                arc+=half*weight*math.hypot(math.sin(theta)/self.px,math.cos(theta)/self.py)
        return arc*OVERVIEW_RADIUS/self.radius
    def touch_noise(self,x,y,view,quantum):
        """Source-frame variance scale and bound from an encoded touch cell.

        Uniform independent axis rounding is a model, not sensor accuracy.
        Corner angles bound the mapped convex cell when it excludes spindle.
        """
        if not isinstance(quantum,(tuple,list)) or len(quantum)!=2 or not all(type(v) in (float,int) and math.isfinite(v) and 0<v<=64 for v in quantum):return 0,0
        angle,radius,_,_=self.contact(x,y,view)
        qx,qy=quantum
        if view==0:
            bx,by=self.unproject_pixel(x,y);qx/=self.zoom;qy/=self.zoom
            dx,dy=bx-OVERVIEW_CENTER[0],by-OVERVIEW_CENTER[1]
            factor=OVERVIEW_RADIUS/self.radius*math.hypot(math.sin(angle)/self.px,math.cos(angle)/self.py) if self.overview_scale else 1
        else:
            dx,dy=self.point(x,y);qx/=self.px*self.zoom;qy/=self.py*self.zoom;factor=1
        if radius<=0 or (abs(dx)<=qx/2 and abs(dy)<=qy/2):return 0,0
        sigma=factor*math.hypot(dy*qx,dx*qy)/(math.sqrt(12)*radius*radius)
        bound=0
        for ox in (-quantum[0]/2,quantum[0]/2):
            for oy in (-quantum[1]/2,quantum[1]/2):
                corner=self.contact(x+ox,y+oy,view)[0]
                bound=max(bound,abs(self.scratch_delta(angle,corner,view)))
        scale=48000*1.8/math.tau
        return sigma*scale,bound*scale

    def contact(self,x,y,view):
        if view==0:
            bx,by=self.unproject_pixel(x,y)
            dx,dy=bx-OVERVIEW_CENTER[0],by-OVERVIEW_CENTER[1]
            return math.atan2(dy,dx),math.hypot(dx,dy),45,OVERVIEW_RADIUS
        angle,radius=self.polar(x,y)
        return angle,radius,4,self.radius

SETTINGS_PAGES=('INPUT','VINYL','MIXER','DISPLAY','MONITORS','CAMERA')
SETTINGS_TABS=tuple((20,110+i*70,180,56) for i in range(6))
SETTINGS_KEYS=(('source','input_gain','monitor','latency'),
               ('cartridge','tracking','mass','slip','travel','level'),
               ('monitor','level','cut','fader_curve','cut_lag'),
               ('theme','calibration','transport_bar','fader_bar'),
               ('monitors','scope_opacity','scope_time','scope_gain','beats'),
               ('zoom','pan_x','pan_y','orientation','size','focus'))
SETTINGS_CALIBRATE=(20,530,180,42)
def settings_rows(page):
    return tuple((key,(224+(i%2)*396,90+(i//2)*150,376,128)) for i,key in enumerate(SETTINGS_KEYS[page]))

MONITOR_LAYOUTS=('HORIZONTAL','VERTICAL LEFT','VERTICAL RIGHT','OFF')
def monitor_rects(layout,fader_bar=True,transport_bar=True):
    if layout=='OFF':return ()
    if layout=='HORIZONTAL':
        y=483 if fader_bar else 522
        return ((8,y,496,77),(520,y,496,77))
    x=0 if layout=='VERTICAL LEFT' else 904
    return ((x,0,60,600),(x+60,0,60,600))
def performance_bounds(layout):
    return (120,1024) if layout=='VERTICAL LEFT' else (0,904) if layout=='VERTICAL RIGHT' else (0,1024)
def physical_control_rect(rect,layout):
    x,y,w,h=rect
    return (x+(120 if layout=='VERTICAL LEFT' else 0),y,w,h)
def performance_bottom(layout,fader_bar=True,transport_bar=True):
    if layout=='HORIZONTAL':return (483 if fader_bar else 522)-(34 if transport_bar else 0)
    return (561 if fader_bar else 600)-(31 if transport_bar else 0)
