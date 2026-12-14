/* SPDX-License-Identifier: MIT
 * Software trajectory and delivery-age invariants; no devices opened. */
#include "../app/engine.c"
#include <assert.h>
static void render(Engine *e,int count){
 int16_t block[BLOCK*2];while(count){int n=count>BLOCK?BLOCK:count;deck_render(e,block,n);count-=n;}
}
int main(void){
 unsigned state=12345;double worst=0,stretch=0;
 for(int n=0;n<20000;n++){
  state=state*1664525u+1013904223u;double frames=96+state%2305;
  state=state*1664525u+1013904223u;double slope=(int)(state%128001)/1000.-64;
  state=state*1664525u+1013904223u;double v0=(int)(state%128001)/1000.-64;
  state=state*1664525u+1013904223u;double v1=(int)(state%128001)/1000.-64;
  double distance=slope*frames,bound=fmax(fabs(slope),fmax(fabs(v0),fabs(v1)));
  double duration=recovery_frames(distance,frames,v0,v1,bound);assert(isfinite(duration)&&duration>=frames);
  stretch=fmax(stretch,duration/frames);
  TrajectoryShape shape=trajectory_shape(distance,duration,v0,v1);double prior=0;
  for(int i=1;i<=2000;i++){
   double p=trajectory_position(0,distance,duration,v0,v1,i/2000.,shape),rate=(p-prior)/(duration/2000.);prior=p;
   assert(isfinite(p) && fabs(rate)<=bound*(1+1e-7));
   worst=fmax(worst,fabs(rate)/fmax(bound,1e-100));
  }
  assert(fabs(prior-distance)<1e-8);
 }
 /* Directly check the piecewise finish rather than duplicating its formula.
  * Numeric endpoint derivatives, finite/ordered position and speed bound all
  * apply through both internal joins and for either source direction. */
 const int lengths[]={96,128,192,256};int stops=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned h=0;h<4;h++)for(int k=1;k<=8;k++){
  double frames=lengths[h],v0=sign*k/4.,distance=v0*frames,prior=0,peak=0;
  assert(stop_position(0,distance,frames,v0,0)==0 && stop_position(0,distance,frames,v0,1)==distance);
  assert(fabs(stop_position(0,distance,frames,v0,1e-6)/(frames*1e-6)-v0)<1e-5);
  assert(fabs((distance-stop_position(0,distance,frames,v0,1-1e-6))/(frames*1e-6))<1e-4);
  for(int i=1;i<=2000;i++){
   double p=stop_position(0,distance,frames,v0,i/2000.),v=(p-prior)/(frames/2000.);
   assert(isfinite(p) && sign*v>=-1e-8);peak=fmax(peak,fabs(v));prior=p;
  }
  assert(peak<1.10*fabs(v0));stops++;
 }
 /* The final estimate may move within its measured cell, never outside it,
  * to retain a feasible fixed-time stop. Check the rendered derivative,
  * continuity, direction and endpoints over both internal profile joins. */
 int projections=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned h=0;h<4;h++)for(int k=1;k<=8;k++){
  double frames=lengths[h],v0=sign*k/4.,raw=v0*frames,end=raw+sign*100;
  double projected=stop_target(0,end,frames,v0,fabs(v0),raw,126),prior=0;
  assert(projected!=end && fabs(projected-raw)<=126 && sign*projected>=0);
  assert(stop_position(0,projected,frames,v0,1)==projected);
  assert(fabs(stop_position(0,projected,frames,v0,1e-6)/(frames*1e-6)-v0)<1e-5);
  for(int i=1;i<=2000;i++){
   double point=stop_position(0,projected,frames,v0,i/2000.),rate=(point-prior)/(frames/2000.);
   assert(isfinite(point) && sign*rate>=-1e-8 && fabs(rate)<=fabs(v0)*(1+1e-8));prior=point;
  }
  projections++;
 }
 assert(stop_target(0,800,256,3,3,768,0)==800);
 assert(stop_target(0,800,256,-3,3,768,126)==800);
 assert(stop_target(0,10000,256,3,3,10000,126)==10000);
 /* Fresh movement has the same source endpoint times, finite C1 boundary
  * velocities and a bounded onset hump, in both directions. */
 int onsets=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned h=0;h<4;h++)for(int k=1;k<=8;k++){
  double frames=lengths[h],v1=sign*k/4.,distance=v1*frames,prior=0,peak=0;
  assert(onset_position(0,distance,frames,0,v1,0)==0 && onset_position(0,distance,frames,0,v1,1)==distance);
  assert(fabs(onset_position(0,distance,frames,0,v1,1e-6)/(frames*1e-6))<1e-4);
  assert(fabs((distance-onset_position(0,distance,frames,0,v1,1-1e-6))/(frames*1e-6)-v1)<1e-4);
  for(int i=1;i<=2000;i++){
   double p=onset_position(0,distance,frames,0,v1,i/2000.),v=(p-prior)/(frames/2000.);
   assert(isfinite(p) && sign*v>=-1e-8);peak=fmax(peak,fabs(v));prior=p;
  }
  assert(peak<1.10*fabs(v1));onsets++;
 }
 assert(filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->held=1;e->position=e->target=RATE*4;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 /* The new timed API must preserve the existing timely sparse-report
  * deadline, not merely leave this invariant true for legacy callers. */
 double start=e->position;uint64_t clock=e->render_clock;
 render(e,576);deck_stream_motion_delivery(e,115.2,.012,.2,0,0,0);
 render(e,1440);assert(e->position==start+115.2 && e->velocity==0);
 deck_stream_motion_delivery(e,288,.030,.2,0,0,0);
 assert(e->drag_deadline==clock+2016+DRAG_MIN_TIMELINE_DELAY && !e->drag_wait);
 render(e,576);double p=e->position,v=e->velocity,endpoint=e->drag_end,remaining=e->remaining;
 deck_stream_motion_delivery(e,115.2,.012,.2,0,0,0);
 assert(e->position==p && e->velocity==v && e->drag_end==endpoint && e->remaining==remaining);
 render(e,(int)remaining+576);assert(fabs(e->position-(start+518.4))<1e-6 && e->remaining==0 && !e->motion_extensions);
 /* Invalid delivery ages do not enqueue travel. A real late empty resume
  * retains the complete source interval and endpoints without startup reserve. */
 render(e,RATE/10);double target=e->target;
 deck_stream_motion_delivery(e,100,.008,.3,0,0,NAN);assert(e->target==target);
 deck_stream_motion_delivery(e,100,.008,.3,0,0,-1);assert(e->target==target);
 double rebased=e->render_clock-e->drag_deadline;
 deck_stream_motion_delivery(e,115.2,.008,.3,0,0,.092);
 assert(e->drag_count==1 && e->drag_queue[e->drag_first].frames==384 && !e->drag_wait);
 render(e,RATE/10);assert(fabs(e->position-(target+115.2))<1e-6 && e->velocity==0 && !e->drag_count);
 assert(e->motion_extensions>=2 && e->motion_added_frames>=rebased && e->motion_added_frames-rebased<=384 && e->motion_max_extension>=rebased);
 deck_set(e,10,1);assert(!e->recovery_span && !e->active_late && !e->drag_stop && !e->active_rate_bound);
 Status status;deck_status(e,&status,NULL);assert(status.motion_added_frames==e->motion_added_frames && status.motion_extensions==e->motion_extensions);
 /* A timely span can be refined by a later, delayed packet at its last
  * sample. Classify that replan by the new packet too: retaining its old
  * timely flag would compress a valid cell correction into one sample. */
 deck_set(e,10,1);e->tracking=1;double anchor=e->position;
 deck_stream_motion_delivery(e,1152,.008,3,53,126,0);
 int16_t one[2];int steps=0;
 while(e->remaining!=1 && steps++<RATE)deck_render(e,one,1);
 assert(e->remaining==1 && !e->active_late);
 double correction=e->drag_end+100;
 assert(fabs(correction-e->active_raw_target)<e->active_half);
 tracked_target(e,e->active_sequence,correction);
 p=e->position;v=e->velocity;
 deck_stream_motion_delivery(e,1152,.008,3,0,0,.020);
 assert(e->active_late && e->remaining>1 && e->position==p && e->velocity==v);
 double refinement_peak=0;
 for(int i=0;i<2400;i++){deck_render(e,one,1);refinement_peak=fmax(refinement_peak,fabs(e->velocity));}
 assert(refinement_peak<=3*(1+1e-8) && fabs(e->position-(anchor+2304))<1e-6 && e->remaining==0);
 e->tracking=0;
 /* One-report strokes can be released before playback starts. Keep both
  * the inferred-stop and moving-release endpoints/times/momentum, without
  * the startup Hermite hump. */
 int quick=0;
 for(int sign=-1;sign<=1;sign+=2)for(int moving=0;moving<2;moving++)for(int k=0;k<2;k++){
  deck_set(e,10,1);double speed=sign*(k?M_PI:.3),anchor=e->position,peak=0;uint64_t clock0=e->render_clock;
  deck_stream_motion_delivery(e,speed*384,.008,speed,0,0,0);deck_set(e,13,moving?speed:0);
  int16_t frame[2];int count=0;
  while(e->held && count<DRAG_MIN_TIMELINE_DELAY+1){deck_render(e,frame,1);peak=fmax(peak,fabs(e->velocity));count++;}
  assert(!e->held && fabs(e->position-(anchor+speed*384))<1e-6 && e->velocity==(moving?speed:0));
  assert(e->render_clock-clock0==DRAG_MIN_TIMELINE_DELAY && peak<1.10*fabs(speed));quick++;
 }
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 printf("PASS: 20000 signed recovery curves (rate/envelope %.9g, max duration/source %.9g), %d fixed-deadline finishes, %d cell-constrained finishes and %d onsets, timed sparse deadlines, age rejection, exact late anchor, late active-cell refinement (peak %.9g), recovery metrics/reset and %d quick releases\n",worst,stretch,stops,projections,onsets,refinement_peak,quick);
}
