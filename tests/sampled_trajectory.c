/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void render(Engine *e,int frames){int16_t block[BLOCK*2];while(frames>0){int n=frames>BLOCK?BLOCK:frames;deck_render(e,block,n);frames-=n;}}
static double polynomial(double t,double v,double acceleration,double jerk){return v*t+acceleration*t*t/2+jerk*t*t*t/6;}
int main(void){
 int cases=0;
 double intervals[]={192,384,576},velocities[]={-1,-.06,-.01,0,.01,.06,1};
 for(int sign=-1;sign<=1;sign+=2)for(int j=-1;j<=1;j++)
 for(unsigned v=0;v<sizeof(velocities)/sizeof(velocities[0]);v++)
 for(unsigned x=0;x<3;x++)for(unsigned y=0;y<3;y++)for(unsigned z=0;z<3;z++){
  double h0=intervals[x],h1=intervals[y],h2=intervals[z],a=sign*.0001,jerk=j*1e-8;
  double p0=polynomial(-h0-h1,velocities[v],a,jerk),p1=polynomial(-h1,velocities[v],a,jerk),p3=polynomial(h2,velocities[v],a,jerk);
  double tangent=sampled_tangent(p1-p0,h0,h1,h2,-p1/h1,p3/h2,64,1);
  assert(fabs(tangent-velocities[v])<1e-12);cases++;
 }
 // An abrupt triangular turn lacks consistent curvature: stop at its corner.
 double slope=480./576;
 assert(sampled_tangent(480,576,576,576,slope,-slope,64,1)==0);
 double after_corner=sampled_tangent(480,576,576,576,-slope,-slope,64,1);
 assert(after_corner<0 && after_corner>=-3*slope);
 assert(sampled_tangent(0,576,576,576,0,0,64,1)==0);
 // No contradictory derivative may make an arbitrary monotone measured path
 // reverse, even where same-direction endpoint constraints need a rational span.
 assert(filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=1;e->mix=e->mix_current=1;e->level=e->gain=e->cut=1;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;int16_t frame[2];uint32_t random=1;
 for(int sign=-1;sign<=1;sign+=2){
  e->position=e->target=RATE*4;deck_set(e,10,1);double expected=e->position;int event=0;
  for(int t=0;t<126*576;t++){
   if(t%576==0 && event<120){
    random=random*1664525u+1013904223u;double delta=sign*(1.0+random%1000);
    deck_stream_drag(e,delta,.012,event%2?-sign*8:sign*16);expected+=delta;event++;
   }
   deck_render(e,frame,1);assert(sign*e->velocity>=-1e-8);
  }
  assert(fabs(e->position-expected)<1e-6 && e->velocity==0);
  deck_stream_drag(e,sign*10,.012,sign);assert(!e->prior_valid);
  deck_set(e,10,0);assert(!e->prior_valid);
 }
 // A 30 ms change-only gap exceeds the 28 ms reserve. Resume toward the
 // original source deadline, then accept a continuation during that span
 // without moving its head/velocity immediately or extending its endpoint.
 e->position=e->target=RATE*4;deck_set(e,10,1);double start=e->position;
 uint64_t clock=e->render_clock,replans=e->trajectory_replans,resumes=e->trajectory_resumes;
 render(e,576);deck_stream_drag(e,115.2,.012,.2);
 render(e,1440);assert(e->position==start+115.2 && e->velocity==0);
 deck_stream_drag(e,288,.030,.2);assert(e->trajectory_resumes==resumes+1 && !e->drag_wait);
 assert(e->drag_deadline==clock+2016+DRAG_MIN_TIMELINE_DELAY);
 render(e,576);double p=e->position,v=e->velocity,endpoint=e->drag_end,remaining=e->remaining;
 deck_stream_drag(e,115.2,.012,.2);
 assert(e->trajectory_replans==replans+1 && e->position==p && e->velocity==v);
 assert(e->drag_end==endpoint && e->remaining==remaining && e->drag_length==remaining);
 render(e,(int)remaining);assert(fabs(e->position-(start+403.2))<1e-6);
 render(e,576);assert(fabs(e->position-(start+518.4))<1e-6 && e->remaining==0);
 // Fractional sample periods must conserve cumulative source time. An
 // independently rounded 585.6-frame interval drifts 800 frames in 2000 reports.
 e->position=e->target=RATE*4;e->gain=e->level=0;deck_set(e,10,1);
 uint64_t base_clock=e->render_clock;double origin=e->position,period=585.6,speed=.03,maximum_error=0;
 for(int i=1;i<=2000;i++){
  uint64_t arrival=base_clock+(uint64_t)llround(i*period);
  render(e,(int)(arrival-e->render_clock));
  if(i>50)maximum_error=fmax(maximum_error,fabs(e->position-(origin+speed*(e->render_clock-base_clock-DRAG_MIN_TIMELINE_DELAY))));
  deck_stream_drag(e,period*speed,period/RATE,speed);
  assert(fabs(e->drag_deadline-(base_clock+DRAG_MIN_TIMELINE_DELAY+llround(i*period)))<1e-6);
 }
 assert(maximum_error<.03);render(e,DRAG_MIN_TIMELINE_DELAY+2400);
 assert(fabs(e->position-(origin+2000*period*speed))<1e-6 && e->velocity==0);
 printf("Fractional source cadence, 2000 reports: max head error %.9f source frames\n",maximum_error);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 printf("PASS: exact nonuniform quadratic/cubic node derivatives in %d cases, sharp turns, plateaus, monotone noisy paths and history resets\n",cases);
}
