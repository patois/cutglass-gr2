/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void numerical(void){
 for(int sign=-1;sign<=1;sign+=2)for(int cadence=0;cadence<3;cadence++){
  HandObserver o;double origin=1e9,raw=origin,time=0,out[3];hand_observer_init(&o,origin,24,10);
  for(int n=0;n<100;n++){
   double frames=(double[]){480,2400,9120}[cadence];time+=frames;
   raw=origin+sign*round(.01*time/32)*32;
   int count=hand_observer_step(&o,raw,frames,10,24,out);assert(count>0);
   for(int k=0;k<count;k++){HandSample p=o.sample[o.count-1-k];assert(fabs(out[k]-origin-p.y)<=p.half+1e-6);assert(sign*o.node_velocity[k]>=0);}
   assert(isfinite(o.velocity) && fabs(o.velocity)<=64);
   if(n>40)assert(fabs(o.velocity-sign*.01)<.006);
  }
  assert(!hand_observer_step(&o,NAN,480,10,24,out) && !o.count);
 }
 puts("PASS observer: signed source-time estimates, high epochs, irregular/sparse cells and invalid-input reset");
}
static void latching(void){
 Engine *e=deck_core_open(RATE*8,0,0);assert(e);e->written=RATE*8;e->head_ready=1;e->position=e->target=RATE*4;
 deck_set(e,41,1);deck_set(e,10,1);assert(e->hand_follow);
 deck_stream_motion(e,48,.01,.1,10,24);assert(e->hand.count>0);
 double q=e->position;int queued=e->drag_count;deck_set(e,41,0);
 assert(e->hand_follow && !e->hand_follow_pending && e->position==q && e->drag_count==queued);
 int16_t out[BLOCK*2];for(int n=0;n<80;n++)deck_render(e,out,BLOCK);
 deck_set(e,10,0);assert(e->hand_follow);deck_set(e,10,1);assert(!e->hand_follow && !e->hand.count);
 deck_set(e,41,1);deck_set(e,10,0);deck_set(e,10,1);
 deck_stream_motion(e,-48,.01,-.1,10,24);assert(e->hand.count>0);
 deck_set(e,22,1);assert(!e->hand.count);deck_set(e,10,0);assert(!e->held);deck_close(e);
 puts("PASS observer next-grab latching, independent request, reanchor/cancel and CURRENT fallback");
}
int main(void){assert(filters_prepare());numerical();latching();}
