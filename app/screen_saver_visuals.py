# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded idle animations using already prepared textures and Conway B3/S23."""
from collections import deque
import random

WIDTH=1024
HEIGHT=600
VINYL_SIZE=224
VINYL_RPM=33.
VINYL_SPEED=(66.,42.)

def bounce(start,speed,elapsed,extent):
    phase=(start+speed*elapsed)%(2*extent)
    return min(phase,2*extent-phase)

class Life:
    def __init__(self,width=128,height=75,seed=None):
        self.width=width;self.height=height;self.random=random.Random(seed)
        self.history=deque(maxlen=8);self.reseeds=0;self.seed()
    def seed(self):
        self.cells=frozenset(i for i in range(self.width*self.height) if self.random.random()<.18)
        self.generation=0;self.history.clear();self.history.append(self.cells);self.reseeds+=1
    def step(self):
        counts={};w=self.width;h=self.height
        for cell in self.cells:
            x=cell%w;y=cell//w
            for yy in ((y-1)%h,y,(y+1)%h):
                row=yy*w
                for xx in ((x-1)%w,x,(x+1)%w):
                    if xx==x and yy==y:continue
                    index=row+xx;counts[index]=counts.get(index,0)+1
        cells=frozenset(i for i,n in counts.items() if n==3 or n==2 and i in self.cells)
        repeated=not cells or cells in self.history
        self.cells=cells;self.generation+=1;self.history.append(cells)
        return repeated

class SaverVisuals:
    def __init__(self):self.reset()
    def reset(self):
        self.session=None;self.kind=None;self.life=None;self.position=None;self.vinyl=None;self.angle=None;self.elapsed=0.
    def state(self):
        result=dict(type=self.kind)
        if self.position is not None:result.update(x=self.position[0],y=self.position[1],design=self.vinyl+1,rpm=VINYL_RPM,angle_degrees=self.angle,elapsed_seconds=self.elapsed)
        if self.life is not None:result.update(generation=self.life.generation,live_cells=len(self.life.cells),reseeds=self.life.reseeds)
        return result
    def draw(self,d,c,now,session=None):
        kind=c.screen_saver_type
        if kind!=self.kind or session!=self.session:
            self.reset();self.session=session;self.kind=kind;self.started=now;self.next_step=now+.25;self.restart_at=None;self.seeded=now
            if kind=='GAME OF LIFE':self.life=Life()
            elif kind=='BOUNCING VINYL':self.vinyl=random.randrange(3)
        d.rect(0,0,WIDTH,HEIGHT,(0,0,0))
        if kind=='BOUNCING VINYL':
            from saver_art import draw as draw_record
            elapsed=max(0,now-self.started);self.elapsed=elapsed;self.angle=(elapsed*VINYL_RPM*6)%360
            x=bounce((WIDTH-VINYL_SIZE)/2,VINYL_SPEED[0],elapsed,WIDTH-VINYL_SIZE)
            y=bounce((HEIGHT-VINYL_SIZE)/2,VINYL_SPEED[1],elapsed,HEIGHT-VINYL_SIZE)
            self.position=(x,y)
            draw_record(d,self.vinyl,x,y,VINYL_SIZE,self.angle,elapsed)

        elif kind=='GAME OF LIFE':
            if self.restart_at is not None:
                if now>=self.restart_at:self.life.seed();self.seeded=now;self.restart_at=None;self.next_step=now+.25
            elif now>=self.next_step:
                # At most one generation per frame; a pause never creates a catch-up burst.
                repeated=self.life.step();self.next_step=now+.25
                if repeated or now-self.seeded>=180:self.restart_at=now+3
            for cell in self.life.cells:d.rect((cell%128)*8+1,(cell//128)*8+1,6,6,(78,145,116))
