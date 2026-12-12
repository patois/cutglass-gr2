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
TABS=((12,81,350,29),(368,81,350,29),(724,81,288,29))
SIZE_BUTTONS=((12,115,68,31),(86,115,68,31),(160,115,68,31))
FOCUS_BUTTONS=((248,115,88,31),(342,115,88,31),(436,115,88,31))
ORIENTATION_BUTTON=(540,115,152,31)
CALIBRATE_BUTTON=(704,115,94,31)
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
    def __post_init__(self):
        if not (math.isfinite(self.width_mm) and 100<=self.width_mm<=220 and math.isfinite(self.height_mm) and 50<=self.height_mm<=150):raise ValueError('Invalid panel dimensions')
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
    def cache_key(self):return self.width_mm,self.height_mm,self.size,self.focus,self.orientation
    def point(self,x,y):
        cx,cy=self.center
        return x/self.px-cx,y/self.py-cy
    def project(self,x_mm,y_mm):
        cx,cy=self.center
        return (cx+x_mm)*self.px,(cy+y_mm)*self.py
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
    def contact(self,x,y,view):
        if view==0:
            dx,dy=x-OVERVIEW_CENTER[0],y-OVERVIEW_CENTER[1]
            return math.atan2(dy,dx),math.hypot(dx,dy),45,OVERVIEW_RADIUS
        angle,radius=self.polar(x,y)
        return angle,radius,4,self.radius

SETTINGS_ROWS=(('latency',(530,420,470,24)),('theme',(24,420,230,24)),('travel',(264,420,230,24)),('beats',(24,128,470,60)),('source',(24,202,470,60)),('mix',(24,276,470,60)),('scope_time',(24,350,230,60)),('scope_gain',(264,350,230,60)),('input_gain',(530,128,470,60)),('monitor',(530,202,470,60)),('mass',(530,276,470,60)),('slip',(530,350,470,60)))

SOUND_PAGE_BUTTON=(870,81,138,29)
SOUND_ROWS=(('cartridge',(24,128,976,80)),)
