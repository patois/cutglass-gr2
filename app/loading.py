# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Early, main-thread pixel-art boot screen with work-driven progress."""
import math
import time

_active=None

def report(fraction,label):
    if _active is not None:_active.update(fraction,label)

def complete():
    global _active
    if _active is not None:
        _active.finish();_active=None

class LoadingScreen:
    def __init__(self,display,started):
        self.d=display;self.started=started;self.fraction=0.;self.last=-1.;self.first=None;self.frames=0
    def update(self,fraction,label,force=False):
        self.fraction=max(self.fraction,min(.99,max(0.,fraction)))
        now=time.perf_counter()
        if not force and self.last>=0 and now-self.last<.10:return
        self.draw(label);self.d.present();self.last=now;self.frames+=1
        if self.first is None:self.first=time.perf_counter()-self.started
    def finish(self):
        self.fraction=1.
        self.d.renderer_info['startup_loading']=dict(first_frame_seconds=self.first,ready_seconds=time.perf_counter()-self.started,frames=self.frames,progress=1.)
    def draw(self,label):
        d=self.d;navy=(8,10,26);dim=(37,44,74);cyan=(74,236,218);cream=(246,236,198);pink=(242,95,167);gold=(255,199,92)
        d.palette['background']=navy;d.clear()
        for i in range(44):
            x=(i*173+37)%1000+12;y=(i*97+19)%398+12
            d.rect(x//3*3,y//3*3,3,3,dim if i%3 else (73,89,116))
        for y in range(408,600,24):d.rect(0,y,1024,1,(20,28,47))
        for x in range(-512,1537,96):d.line([(512,398),(x,600)],(20,28,47))
        d.text(324,77,'CUTGLASS',pink,8);d.text(320,73,'CUTGLASS',cream,8)
        d.text(320,140,'TWO DECKS. INFINITE POSSIBILITIES.',cyan,2)
        phase=int(self.fraction*32)
        for deck,left in enumerate((154,570)):
            d.rect(left+6,234,300,160,dim);d.rect(left,228,300,160,(62,73,102))
            d.rect(left+6,234,288,148,(25,32,55));cx=left+125;cy=307
            tiles={}
            for yy in range(-12,13):
                for xx in range(-12,13):
                    radius=math.hypot(xx,yy)
                    if radius>12:continue
                    color=(10,15,28) if radius<11 else (135,160,177)
                    if 4<radius<10 and int(radius*2)%3==0:color=(39,49,66)
                    if radius<3.5:color=pink if deck else gold
                    if radius<.8:color=navy
                    tiles.setdefault(color,[]).append((cx+xx*5,cy+yy*5,5,5))
            for color,rects in tiles.items():
                for rect in rects:d.rect(*rect,color)
            angle=(phase+deck*3)*math.pi/8
            d.rect(cx+round(math.cos(angle)*10),cy+round(math.sin(angle)*10),4,4,cream)
            d.rect(left+235,247,9,65,(167,181,189));d.rect(left+221,307,23,8,(167,181,189));d.rect(left+216,307,9,13,pink)
            d.rect(left+15,367,28,8,cyan);d.rect(left+264,286,5,63,dim);d.rect(left+258,315,17,8,cream)
        d.rect(481,265,60,103,(37,44,74));d.rect(488,273,46,87,(17,22,40))
        for row in range(4):
            d.rect(494,281+row*14,8,8,cyan);d.rect(516,281+row*14,8,8,pink)
        d.rect(493,347,34,3,cream);d.rect(505,342,8,12,gold)
        label=label.upper()[:42]
        d.text(192,443,label,cream,2)
        percent=f'{int(self.fraction*100):02d}%';d.text(832-len(percent)*12,443,percent,cyan,2)
        d.rect(188,473,648,32,dim);d.rect(192,477,640,24,navy)
        count=int(self.fraction*32)
        for i in range(count):d.rect(196+i*20,481,16,16,cyan if i<24 else gold)
        d.text(338,540,'KEEP YOUR RECORDS SPINNING',(94,108,139),2)

def launch():
    global _active
    started=time.perf_counter()
    from performance_batch import PerformanceDisplay
    d=PerformanceDisplay()
    try:
        _active=LoadingScreen(d,started);_active.update(.02,'POWERING THE PIXELS',force=True)
        from cutglass import main
        report(.06,'LOADING THE SOUND SYSTEM')
        main(display=d)
    finally:
        _active=None;d.close()
