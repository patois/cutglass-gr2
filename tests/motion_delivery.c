/* SPDX-License-Identifier: MIT
 * Software trajectory and delivery-age invariants; no devices opened. */
#include "../app/engine.c"
#include <assert.h>
static void render(Engine *e,int count){
 int16_t block[BLOCK*2];while(count){int n=count>BLOCK?BLOCK:count;deck_render(e,block,n);count-=n;}
}
/* Recovery may spend extra time on delayed travel. A later exact stop
 * after the queue drains can absorb that excess without moving the head. */
static void recovery_hold(void){
 for(int late=0;late<=48;late+=12)for(int idle=0;idle<=1;idle++)
  for(int tracked=0;tracked<=1;tracked++)for(int sign=-1;sign<=1;sign+=2){
   DeckSession *s=session_core_open(RATE*8);assert(s);
   Engine *e=s->deck[0];e->written=e->capacity;e->head_ready=e->held=1;
   e->position=e->target=RATE*4;e->tracking=tracked;
   e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
   for(int n=1;n<=10;n++){
    render(e,480);deck_stream_motion_delivery(e,sign*480,.01,sign,0,0,0);
   }
   render(e,480+late*48);
   for(int age=late;age>=0;age-=10)
    deck_stream_motion_delivery(e,sign*480,.01,sign,0,0,age/1000.);
   render(e,(120-late%10)*48);
   double anchor=e->position;
   assert(anchor==e->target && !e->remaining && !e->velocity && !e->drag_count);
   uint64_t added=e->motion_added_frames;
   if(late>=24)assert(added>0);
   double travel=idle?0:-sign*100;
   deck_stream_motion_delivery(e,travel,.12,idle?0:-sign*.02,tracked?10:0,tracked?24:0,0);
   int delay=DRAG_MIN_TIMELINE_DELAY+(idle?0:added);
   assert(e->drag_deadline==e->render_clock+delay && e->motion_added_frames==added);
   for(int i=0;i<delay;i++){
    if(i==480 && idle)
     deck_stream_motion_delivery(e,-sign*240,.01,-sign*.5,tracked?10:0,tracked?24:0,0);
    render(e,1);
    if(idle)assert(e->position==anchor && e->velocity==0);
   }
   if(idle){
    assert(e->drag_deadline==e->render_clock+480);
    render(e,480);
    assert(fabs(e->position-(anchor-sign*240))<=(tracked?24:1e-6));
   }else assert(fabs(e->position-(anchor+travel))<=(tracked?24:1e-6));
   assert(!e->remaining && !e->drag_count);
   session_core_close(s);
  }
}
/* Vary one guard at a time around the queued join. An exact flat
 * interval is eligible only when its reports agree and arrive on time. */
static void queued_guards(void){
 enum {FULL_SLACK,PRIOR_SPEED,PRIOR_FIT,PRIOR_RAW,PRIOR_MOVING,LIMITED_SLACK,
       MIN_DURATION,SMALL_TRAVEL,NEW_SPEED,LATE_INPUT,OBSERVED};
 for(int test=FULL_SLACK;test<=OBSERVED;test++){
  DeckSession *s=session_core_open(RATE*8);assert(s);
  Engine *e=s->deck[0];e->written=e->capacity;e->head_ready=e->held=1;
  e->position=e->target=RATE*4;
  deck_stream_motion_delivery(e,0,.01,0,0,0,0);
  DragPoint *last=&e->drag_queue[e->drag_first];
  if(test==PRIOR_SPEED)last->velocity=.01;
  if(test==PRIOR_FIT)last->target+=.25;
  if(test==PRIOR_RAW)last->raw_target-=.25;
  if(test==PRIOR_MOVING)last->stationary=0;
  e->hand_follow=test==OBSERVED;
  e->drag_extension=900;
  e->drag_deadline=DRAG_MIN_TIMELINE_DELAY+(test==LIMITED_SLACK?-420:900);
  int frames=test==MIN_DURATION?96:480;
  double prior=e->drag_deadline;
  deck_stream_motion_delivery(e,test==SMALL_TRAVEL?.001:0,frames/(double)RATE,
                              test==NEW_SPEED?.01:0,test==OBSERVED?10:0,test==OBSERVED?24:0,
                              test==LATE_INPUT?.036:0);
  assert(e->drag_count==2);
  DragPoint point=e->drag_queue[(e->drag_first+1)%DRAG_QUEUE];
  int saved=test==FULL_SLACK?384:test==LIMITED_SLACK?60:0;
  assert(point.frames==frames-saved && point.source_frames==frames);
  assert(e->drag_extension==900-saved && e->drag_deadline==prior+frames-saved);
  session_core_close(s);
 }
}
static void queued_hold(void){
 int cases=0;double worst=0;
 for(int late=0;late<=48;late+=12)for(int cadence=4;cadence<=12;cadence+=4)
  for(int tracked=0;tracked<=1;tracked++)for(int sign=-1;sign<=1;sign+=2){
   DeckSession *s=session_core_open(RATE*8);assert(s);
   Engine *e=s->deck[0];e->written=e->capacity;e->head_ready=e->held=1;
   e->position=e->target=RATE*4;e->tracking=tracked;
   int step=48*cadence;double dt=cadence/1000.;
   for(int n=0;n<24;n++){
    render(e,step);deck_stream_motion_delivery(e,sign*step,dt,sign,0,0,0);
   }
   render(e,step+late*48);
   for(int age=late;age>=0;age-=cadence)
    deck_stream_motion_delivery(e,sign*step,dt,sign,0,0,age/1000.);
   double anchor=e->target;
   for(int ms=cadence-late%cadence;ms<=240;ms+=cadence){
    render(e,(ms<cadence?ms:cadence)*48);
    if(ms>120)assert(e->position==anchor && e->velocity==0);
    deck_stream_motion_delivery(e,0,dt,0,tracked?10:0,tracked?24:0,0);
   }
   double delay=e->drag_deadline-e->render_clock;
   worst=fmax(worst,delay);
   assert(delay==DRAG_MIN_TIMELINE_DELAY && e->drag_extension==0);
   render(e,step);
   deck_stream_motion_delivery(e,-sign*step,dt,-sign,0,0,0);
   assert(e->drag_deadline-e->render_clock==delay);
   render(e,delay-step);
   assert(e->position==anchor);
   render(e,step);
   assert(fabs(e->position-(anchor-sign*step))<1e-6);
   session_core_close(s);cases++;
  }
 printf("Queued holds: %d cases, max delay %.3f ms\n",cases,worst/48.);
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
 /* Check the profile's boundary derivatives independently of the caller's
  * eligibility policy. A genuinely opposing analytic tangent, however small,
  * must be retained rather than zeroed to obtain a low peak. */
 int turns=0;
 for(int sign=-1;sign<=1;sign+=2)for(int edge=0;edge<2;edge++)for(unsigned h=0;h<4;h++){
  double frames=lengths[h],distance=sign*frames*2;
  double v0=sign*(edge?1:-.0002),v1=sign*(edge?-1:3),step=1e-7;
  double first=onset_position(0,distance,frames,v0,v1,step)/(frames*step);
  double last=(distance-onset_position(0,distance,frames,v0,v1,1-step))/(frames*step);
  assert(fabs(first-v0)<1e-5 && fabs(last-v1)<1e-5);
  assert((edge?last:first)*sign<0);
  assert(onset_position(0,distance,frames,v0,v1,0)==0 && onset_position(0,distance,frames,v0,v1,1)==distance);
  for(int i=1;i<=2000;i++)assert(isfinite(onset_position(0,distance,frames,v0,v1,i/2000.)));
  turns++;
 }
 assert(filters_prepare());recovery_hold();queued_guards();queued_hold();puts("PASS: 40 signed stationary and moving reports after delivery stalls");Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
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
 /* Exercise backlog coalescing through the real enqueue/render path. The
  * next stroke starts with the completed span's tiny opposite velocity and
  * incomplete derivative history. Its endpoint/time and real reverse travel
  * must survive without the formerly bypassed onset's >3.8x speed hump. */
 int coalesced=0;double coalesced_peak=0;
 for(int sign=-1;sign<=1;sign+=2){
  deck_set(e,10,1);double anchor=e->position;uint64_t extensions=e->motion_extensions;
  for(int i=0;i<13;i++)deck_stream_motion_delivery(e,-sign*160./13,.008,-sign*.033,0,0,0);
  assert(e->drag_count==1 && e->drag_queue[e->drag_first].source_frames==DRAG_BACKLOG_FRAMES);
  int count=0;
  while(!e->remaining && count++<10000)deck_render(e,one,1);
  assert(e->remaining>0 && !e->drag_count);
  deck_stream_motion_delivery(e,sign*1100,.008,sign*3.36,0,0,0);
  deck_stream_motion_delivery(e,sign*1150,.008,sign*3.15,0,0,0);
  double deadline=e->drag_deadline,peak=0;int reverse=0;
  while(e->render_clock<(uint64_t)deadline){deck_render(e,one,1);peak=fmax(peak,fabs(e->velocity));reverse+=e->velocity*sign<0;}
  assert(peak<3.5 && reverse>1000 && !e->drag_count && e->remaining==0);
  assert(fabs(e->position-(anchor+sign*2090))<1e-6 && e->drag_deadline==deadline && e->motion_extensions==extensions);
  coalesced_peak=fmax(coalesced_peak,peak);coalesced++;
 }
 /* A timely successor refines an already playing onset. Retain its C1
  * profile, current position/velocity and remaining time; both directions
  * keep the original deadline and measured endpoint rather than a rate cap. */
 int refined_onsets=0;double refined_peak=0;
 for(int sign=-1;sign<=1;sign+=2){
  deck_set(e,10,1);e->tracking=1;double anchor=e->position;uint64_t extensions=e->motion_extensions;
  deck_stream_motion_delivery(e,sign*2224.184804735202,736.130686942488/RATE,sign*3.0214537230791625,53.59091290570075,122.28400658881965,.0014719809987582266);
  int count=0;
  while(!e->remaining && count++<2000)deck_render(e,one,1);
  render(e,31);assert(e->drag_stop==2 && e->drag_elapsed==32);
  double position=e->position,velocity=e->velocity,remaining=e->remaining;
  deck_stream_motion_delivery(e,sign*1127.6388841495054,444.9492967687547/RATE,sign*2.3644408077083843,53.346830816935615,125.06740598124753,.006196500005898997);
  assert(e->drag_stop==2 && e->position==position && e->velocity==velocity && e->remaining==remaining);
  double deadline=e->drag_deadline,peak=0;
  while(e->render_clock<(uint64_t)deadline){deck_render(e,one,1);peak=fmax(peak,fabs(e->velocity));}
  assert(peak<3.5 && !e->drag_count && e->remaining==0 && e->drag_deadline==deadline && e->motion_extensions==extensions);
  assert(fabs(e->position-(anchor+sign*(2224.184804735202+1127.6388841495054)))<=125.06740598124753);
  refined_peak=fmax(refined_peak,peak);refined_onsets++;
 }
 /* A known flat successor owns a zero endpoint derivative. A full-span
  * cubic stop used to accelerate beyond 3.9x before resting; use the known
  * fixed-time C1 finish from the start, preserving travel and source time. */
 int known_stops=0;double known_stop_peak=0;
 for(int sign=-1;sign<=1;sign+=2){
  deck_set(e,10,1);e->tracking=0;double anchor=e->position;uint64_t extensions=e->motion_extensions;
  for(int n=0;n<3;n++)deck_stream_motion_delivery(e,sign*3.1483288073792077*384,.008,sign*3.1483288073792077,0,0,0);
  deck_stream_motion_delivery(e,sign*1167.31120672822,393.19732692092657/RATE,sign*3.052154222215946,0,0,0);
  deck_stream_motion_delivery(e,0,325.7626569829881/RATE,sign*.9205320719218015,0,0,0);
  double deadline=e->drag_deadline,peak=0;int selected=0;
  while(e->render_clock<(uint64_t)deadline){
   deck_render(e,one,1);peak=fmax(peak,fabs(e->velocity));
   if(e->active_sequence==4){assert(e->drag_stop==1 && e->drag_v1==0);selected++;}
  }
  assert(selected==393 && peak<3.5 && !e->drag_count && e->remaining==0 && e->motion_extensions==extensions && e->drag_deadline==deadline);
  assert(fabs(e->position-(anchor+sign*(3*3.1483288073792077*384+1167.31120672822)))<1e-6 && e->velocity==0);
  known_stop_peak=fmax(known_stop_peak,peak);known_stops++;
 }
 /* The completed curve's endpoint derivative owns an immediate C1 join,
  * while diagnostic velocity must remain its actual last-sample travel.
  * A real opposite endpoint tangent survives; an idle sample clears it. */
 deck_set(e,10,1);e->velocity=1;
 deck_drag(e,192,128./RATE,-.7);render(e,127);double before_last=e->position;
 render(e,1);double last_sample=e->velocity;
 assert(e->drag_boundary && e->remaining==0 && fabs((e->position-before_last)-last_sample)<1e-9);
 assert(fabs(last_sample+.7)>.001);
 deck_drag(e,192,128./RATE,1);
 assert(e->drag_v0==-.7 && e->velocity==last_sample && !e->drag_boundary);
 render(e,128);assert(e->drag_boundary);
 render(e,1);assert(!e->drag_boundary && e->velocity==0);
 deck_drag(e,192,128./RATE,.2);assert(e->drag_v0==0);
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
 printf("PASS: %d timely onset refinements (peak %.9g), %d known stationary successors (peak %.9g), unchanged endpoints/deadlines and no added recovery time\n",refined_onsets,refined_peak,known_stops,known_stop_peak);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 printf("PASS: 20000 signed recovery curves (rate/envelope %.9g, max duration/source %.9g), %d fixed-deadline finishes, %d cell-constrained finishes, %d onsets and %d onset boundary-derivative checks, fresh analytic joins, actual sample travel and idle resets, timed sparse deadlines, age rejection, exact late anchor, late active-cell refinement (peak %.9g), %d fixed-deadline coalesced reversals (peak %.9g), recovery metrics/reset and %d quick releases\n",worst,stretch,stops,projections,onsets,turns,refinement_peak,coalesced,coalesced_peak,quick);
}
