# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Transient world-camera interpolation; saved deck cameras stay untouched."""
from copy import copy
import math

class ViewSlide:
    def __init__(self,before,started,duration=.24):
        self.before=before;self.started=started;self.duration=duration;self.progress=0.
    def advance(self,now):
        self.progress=max(0.,min(1.,(now-self.started)/self.duration))
        return self.progress>=1
    def project(self,target,spacing):
        if self.progress<=0:return self.before
        if self.progress>=1:return target
        blend=self.progress*self.progress*(3-2*self.progress)
        if any(hasattr(g,'scene_clip') for g in (*self.before,*target)):
            return self.project_decks(target,blend)
        old,new=self.before[0],target[0]
        zoom=math.exp(math.log(old.overview_zoom)*(1-blend)+math.log(new.overview_zoom)*blend)
        def camera(g):
            x,y=g.overview_project(0,0)
            return (512-x)/(g.px*g.overview_zoom),(300-y)/(g.py*g.overview_zoom)
        start,end=camera(old),camera(new)
        cx,cy=(a+(b-a)*blend for a,b in zip(start,end));result=[]
        for index,pose in enumerate(target):
            g=copy(pose);g.overview_zoom=zoom
            x,y=g.overview_project(0,0)
            g.pan_x+=(512+(index*spacing-cx)*g.px*zoom-x)/(g.px*zoom)
            g.pan_y+=(300-cy*g.py*zoom-y)/(g.py*zoom)
            result.append(g)
        return tuple(result)

    def project_decks(self,target,blend):
        # Two-deck cameras are independent: interpolate each visible transform
        # and its clipping boundary together, using the same poses for input.
        from geometry import OVERVIEW_TOP
        full=(0,OVERVIEW_TOP,1024,600-OVERVIEW_TOP)
        result=[]
        for old,new in zip(self.before,target):
            g=copy(new)
            g.overview_zoom=math.exp(math.log(old.overview_zoom)*(1-blend)+math.log(new.overview_zoom)*blend)
            start,end=old.overview_project(0,0),new.overview_project(0,0)
            wanted=tuple(a+(b-a)*blend for a,b in zip(start,end))
            x,y=g.overview_project(0,0)
            g.pan_x+=(wanted[0]-x)/(g.px*g.overview_zoom)
            g.pan_y+=(wanted[1]-y)/(g.py*g.overview_zoom)
            g.scene_clip=tuple(round(a+(b-a)*blend) for a,b in zip(getattr(old,'scene_clip',full),getattr(new,'scene_clip',full)))
            result.append(g)
        return tuple(result)
