/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void sparse_stroke(double speed,int prediction){
 Engine *e=deck_core_open(RATE*8,0,0);assert(e);e->written=RATE*8;e->head_ready=1;
 double origin=RATE*4;e->position=e->target=origin;deck_set(e,40,prediction);deck_set(e,10,1);
 double raw=0,last=0,previous=0,worst=0,error=0;int samples=0;int16_t out[2];
 for(int frame=0;frame<RATE*3;frame++){
  if(frame%480==0){
   double measured=round(speed*frame/48)*48;
   if(measured!=raw){
    deck_stream_motion_delivery(e,measured-raw,(frame-last)/RATE,speed,14,24,.001);
    last=frame;raw=measured;
   }
  }
  deck_render(e,out,1);
  if(e->sparse.active){
   assert(e->prediction.offset==0);
   double change=fabs(e->velocity-previous);worst=fmax(worst,change);
   assert(change<.001);assert(speed*e->velocity>=0);
   assert(speed*(e->position-(origin+raw))<=fabs(speed)*24+1e-6);
   assert(fabs(e->position-(origin+raw))<fmax(96,fabs(speed)*7000));
  }
  if(frame>RATE/2){error+=(e->velocity-speed)*(e->velocity-speed);samples++;}
  previous=e->velocity;
 }
 assert(e->sparse.active && sqrt(error/samples)<fabs(speed)*.5);
 double stop=e->target+(speed>0?24:-24);
 for(int frame=0;frame<RATE;frame++){
  deck_render(e,out,1);assert(speed*e->velocity>=0);
  assert(speed*(e->position-stop)<1e-6);
  assert(fabs(e->velocity-previous)<.001);previous=e->velocity;
 }
 assert(fabs(e->position-e->target)<=24.00001 && fabs(e->velocity)<1e-6);
 deck_set(e,13,0);deck_render(e,out,1);assert(!e->held);deck_close(e);
 printf("PASS sparse signed %.3fx prediction %d: RMS %.6f, max sample speed change %.8f; bounded stop\n",speed,prediction,sqrt(error/samples),worst);
}
static void turns(void){
 SparseScratch s={.active=1};double position=0,velocity=0;
 for(int step=1;step<40;step++){
  double target=step<20?step*48:48*(40-step);
  sparse_scratch_report(&s,target,step<20?48:-48,4800,24);
  for(int n=0;n<4800;n++){
   double next=sparse_scratch_tick(&s,position,velocity,-10000,10000);
   assert(isfinite(next) && fabs(next-velocity)<.001);
   position+=next;velocity=next;
  }
 }
 assert(velocity<0 && position<150);
 puts("PASS sparse reversal: continuous velocity through the observed direction change");
}
static void tight_stops(void){
 for(int sign=-1;sign<=1;sign+=2)for(int stopped=0;stopped<2;stopped++){
  SparseScratch s={.active=1};sparse_scratch_report(&s,0,stopped?0:sign*120,480,24);
  double position=0,velocity=sign*.25,worst=0;
  for(int n=0;n<4800;n++){
   double next=sparse_scratch_tick(&s,position,velocity,-100,100);
   worst=fmax(worst,fabs(next-velocity));position+=next;velocity=next;
   assert(sign*position<=24.00001 && sign*velocity>=0);
  }
  assert(worst<.005 && fabs(velocity)<1e-6);
 }
 puts("PASS tight/zero-rate cells brake before their bound without a velocity clip");
}
static void source_time_and_startup(void){
 for(int n=0;n<4;n++){
  Engine *e=deck_core_open(RATE*8,0,0);assert(e);e->written=RATE*8;e->head_ready=1;
  e->position=e->target=RATE*4;deck_set(e,10,1);
  double seconds=(double[]){.02,.04,.08,.19}[n];uint64_t clock=e->render_clock;
  deck_stream_motion(e,40,seconds,40/(seconds*RATE),10,20);
  assert(!e->sparse.active && e->drag_count==1);
  DragPoint point=e->drag_queue[e->drag_first];
  assert(fabs(point.source_frames-seconds*RATE)<1e-8);
  assert(e->drag_deadline-clock==DRAG_MIN_TIMELINE_DELAY);
  int16_t out[2];for(int i=0;i<=DRAG_MIN_TIMELINE_DELAY;i++)deck_render(e,out,1);
  assert(fabs(e->position-(RATE*4+40))<=20.000001 && e->velocity==0 && e->remaining<=0);deck_close(e);
 }
 puts("PASS source intervals 20/40/80/190 ms stay intact; first anchor lands at 28 ms without a permanent cold-start delay");
}
static void handoffs(void){
 for(int kind=0;kind<3;kind++){
  Engine *e=deck_core_open(RATE*8,0,0);assert(e);e->written=RATE*8;e->head_ready=1;
  e->position=e->target=RATE*4;deck_set(e,10,1);int16_t out[BLOCK*2];
  for(int n=0;n<12;n++){deck_stream_motion_delivery(e,48,.1,.01,14,24,.001);for(int k=0;k<4800;k+=128)deck_render(e,out,k+128>4800?4800-k:128);}
  assert(e->sparse.active);double speed=e->velocity;
  if(kind==0){deck_set(e,13,.01);assert(e->pending_release);}
  else if(kind==1){deck_stream_motion_delivery(e,480,.01,1,14,24,.001);assert(!e->sparse.active);}
  else deck_set(e,22,1);
  deck_render(e,out,1);assert(fabs(e->velocity-speed)<(kind==1?.02:.001));
  if(kind==1)assert(e->velocity>0); /* No inserted stationary reserve. */
  for(int k=0;k<100;k++)deck_render(e,out,128);
  if(kind==0)assert(!e->held && !e->pending_release);
  else if(kind==1)assert(e->held && e->position>e->target-25);
  else assert(fabs(e->velocity)<.001);
  deck_set(e,10,0);assert(!e->held && !e->sparse.active);deck_close(e);
 }
 puts("PASS sparse lift, acceleration, reanchor and cancellation handoffs");
}
int main(void){assert(filters_prepare());for(int enabled=0;enabled<2;enabled++)for(int sign=-1;sign<=1;sign+=2)for(int rate=1;rate<=5;rate++)sparse_stroke(sign*.005*rate,enabled);turns();tight_stops();source_time_and_startup();handoffs();}
