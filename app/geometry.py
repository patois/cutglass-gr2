# SPDX-License-Identifier: MIT
"""Physical record geometry and shared screen hit regions, in millimetres."""
import math
from dataclasses import dataclass

WIDTH,HEIGHT=1024,600
TOP_CENTERS=tuple((i+.5)*WIDTH/5 for i in range(5))
RECORD_DIAMETERS={7:174.6,10:250.8,12:301.6}
FOCUS_FRACTIONS={'INNER':.35,'MIDDLE':.6,'OUTER':.9}
TABS=((12,81,350,29),(368,81,350,29))
SIZE_BUTTONS=((12,115,68,31),(86,115,68,31),(160,115,68,31))
FOCUS_BUTTONS=((248,115,88,31),(342,115,88,31),(436,115,88,31))
ORIENTATION_BUTTON=(540,115,72,31)
CALIBRATE_BUTTON=(624,115,94,31)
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
    def __post_init__(self):
        if not (math.isfinite(self.width_mm) and 100<=self.width_mm<=220 and math.isfinite(self.height_mm) and 50<=self.height_mm<=150):raise ValueError('Invalid panel dimensions')
        if self.size not in RECORD_DIAMETERS or self.focus not in FOCUS_FRACTIONS or self.orientation not in ('VERTICAL','HORIZONTAL'):raise ValueError('Invalid record geometry')
    @property
    def diameter(self):return RECORD_DIAMETERS[self.size]
    @property
    def radius(self):return self.diameter/2
    @property
    def px(self):return WIDTH/self.width_mm
    @property
    def py(self):return HEIGHT/self.height_mm
    @property
    def center(self):
        if self.orientation=='VERTICAL':return 500/self.px-self.radius*FOCUS_FRACTIONS[self.focus],300/self.py
        return 320/self.px,325/self.py-self.radius*FOCUS_FRACTIONS[self.focus]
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
    def contact(self,x,y,view):
        if view==0:
            dx,dy=x-320,y-325
            return math.atan2(dy,dx),math.hypot(dx,dy),35,365
        angle,radius=self.polar(x,y)
        return angle,radius,4,self.radius
