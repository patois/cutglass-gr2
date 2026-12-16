/* SPDX-License-Identifier: MIT
 * Synthetic trajectory/audio regression. No audio or input devices opened.
 * FLAT_REPORT_ONLY measures older engine source without new-feature gates. */
#ifndef CUTGLASS_ENGINE_SOURCE
#define CUTGLASS_ENGINE_SOURCE "../app/engine.c"
#endif
#include CUTGLASS_ENGINE_SOURCE
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->tracking=1;e->mix=e->mix_current=1;e->written=e->capacity;e->head_ready=e->held=e->playing=1;
 e->position=e->target=RATE*4+.333333;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 e->gain=e->level=e->cut=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.4*sin(2*M_PI*1000*i/RATE));
 return e;
}
static void destroy(Engine *e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
#ifndef FLAT_REPORT_ONLY
static void approach_refined_flat(void){
 for(int sign=-1;sign<=1;sign+=2)for(int opposing=0;opposing<2;opposing++){
  Engine *e=fixture();e->streamed=1;double anchor=e->position;int16_t frame[2];
  e->velocity=sign*1.6;e->active_raw_target=anchor;e->prior_valid=e->node_older_valid=1;
  e->prior_delta=sign*768;e->prior_frames=480;e->prior_target=anchor;
  e->drag_count=2;
  e->drag_queue[0]=(DragPoint){.target=anchor+sign*384,.raw_target=anchor+sign*384,.frames=480,.source_frames=480,.velocity=sign*.4};
  /* Refinement flattens two estimates despite distinct raw reports. */
  e->drag_queue[1]=(DragPoint){.target=anchor+sign*384,.raw_target=anchor+sign*400,.frames=480,.source_frames=480,.velocity=sign*(opposing?-.3:.3)};
  deck_render(e,frame,1);
  if(opposing)assert(sign*e->drag_v1>.3);
  else assert(e->drag_v1==0 && e->drag_stop==1);
  for(int n=1;n<480;n++)deck_render(e,frame,1);
  assert(e->position==anchor+sign*384);
  if(!opposing)assert(fabs(e->velocity)<.1);
  deck_render(e,frame,1);
  if(!opposing)assert(e->velocity==0 && e->position==anchor+sign*384);
  destroy(e);
 }
 puts("PASS: a refined stationary successor brakes its incoming span, with distinct raw reports and genuine opposing tangents retained");
}
#endif
int main(void){
 assert(filters_prepare());
 #ifndef FLAT_REPORT_ONLY
 approach_refined_flat();
 #endif
 double worst_excursion=0,worst_pcm=0;
 const int lengths[]={96,192,576,960,2400};const double speeds[]={.03,.5,2};
 for(int sign=-1;sign<=1;sign+=2)for(unsigned h=0;h<sizeof(lengths)/sizeof(lengths[0]);h++)for(unsigned v=0;v<sizeof(speeds)/sizeof(speeds[0]);v++){
  Engine *e=fixture();e->streamed=1;e->velocity=sign*speeds[v];double anchor=e->position,error=0;int samples=0;int16_t frame[2];
  begin_drag(e,anchor,lengths[h],0);
  for(int n=0;n<lengths[h]+PEAK_LOOKAHEAD+128;n++){
   deck_render(e,frame,1);worst_excursion=fmax(worst_excursion,fabs(e->position-anchor));
   if(n>=PEAK_LOOKAHEAD){
    DiagnosticFrame tag=e->rendered[0];double expected=.4*sin(2*M_PI*1000*anchor/RATE)*tag.gain;
    double delta=frame[0]/32768.-expected;error+=delta*delta;samples++;
   }
   assert(frame[0]==frame[1] && !e->clipped);
   #ifndef FLAT_REPORT_ONLY
   assert(e->position==anchor && e->velocity==0);
   #endif
  }
  worst_pcm=fmax(worst_pcm,sqrt(error/samples));
  #ifndef FLAT_REPORT_ONLY
  assert(e->flat_holds==1 && frame[0]==0);
  #endif
  destroy(e);
 }
 #ifndef FLAT_REPORT_ONLY
 assert(worst_excursion==0 && worst_pcm<.00006);
 #endif
 printf("Zero-distance same-direction spans: worst excursion %.9g source frames; fixed-position PCM RMS %.9g\n",worst_excursion,worst_pcm);
 // Opposing endpoint tangents can describe a real turn BETWEEN equal nodes.
 // Preserve that excursion and its exact return, in both directions.
 for(int sign=-1;sign<=1;sign+=2){
  Engine *e=fixture();e->streamed=1;e->velocity=sign*.5;double anchor=e->position,peak=0;int16_t frame[2];
  begin_drag(e,anchor,576,-sign*.5);
  for(int i=0;i<576;i++){deck_render(e,frame,1);peak=fmax(peak,sign*(e->position-anchor));}
  assert(peak>70 && e->position==anchor);
  #ifndef FLAT_REPORT_ONLY
  assert(!e->flat_holds);
  #endif
  destroy(e);
  // Hold a flat final interval, then hand over the explicit signed momentum.
  e=fixture();e->streamed=1;e->pending_release=1;e->release_velocity=e->velocity=sign*.5;anchor=e->position;
  begin_drag(e,anchor,576,sign*.5);
  for(int i=0;i<576;i++){
   deck_render(e,frame,1);
   #ifndef FLAT_REPORT_ONLY
   assert(e->position==anchor);
   #endif
  }
  assert(!e->held && e->velocity==sign*.5 && e->position==anchor);destroy(e);
 }
 // Vary report intervals, signed monotone increments and encoded-cell scales
 // through the actual streamed tracker/planner. Keep gain zero in this
 // larger numerical stress run; the cases above independently render PCM.
 Engine *e=fixture();e->gain=e->level=0;uint32_t random=1;double reverse_excursion=0,reverse_rate=0;int16_t frame[2];
 for(int run=0;run<16;run++){
  e->position=e->target=RATE*4;deck_set(e,10,1);int sign=run%2?1:-1;double peak=sign*e->position;
  for(int event=0;event<500;event++){
   random=random*1664525u+1013904223u;double delta=sign*(1.+random%100);
   int frames=(int[]){96,192,384,576,960,2400}[random%6];double sigma=(double[]){1,5,10,25,100}[run%5];
   deck_stream_motion(e,delta,frames/(double)RATE,0,sigma,2*sigma);
   for(int n=0;n<frames;n++){
    deck_render(e,frame,1);peak=fmax(peak,sign*e->position);
    reverse_excursion=fmax(reverse_excursion,peak-sign*e->position);reverse_rate=fmax(reverse_rate,-sign*e->velocity);
   }
  }
 }
 #ifndef FLAT_REPORT_ONLY
 assert(reverse_excursion<1e-6 && reverse_rate<1e-6 && !e->tracking_failures);
 #endif
 // The randomized path need not produce a degenerate stationary span.
 // Exact flat-hold coverage is asserted in the explicit constructions above.
#ifndef FLAT_REPORT_ONLY
 printf("8000 monotone tracked reports: reverse excursion %.9g source frames; reverse rate %.9g; stationary spans %llu\n",reverse_excursion,reverse_rate,(unsigned long long)e->flat_holds);
#else
 printf("8000 monotone tracked reports: reverse excursion %.9g source frames; reverse rate %.9g\n",reverse_excursion,reverse_rate);
#endif
 destroy(e);
 #ifdef FLAT_REPORT_ONLY
 puts("REPORT ONLY: measurements above do not constitute passing flat-span quality gates");
 #else
 puts("PASS: flat-span PCM, genuine opposing turn, signed release handoff and variable-cadence monotone tracking");
 #endif
}
