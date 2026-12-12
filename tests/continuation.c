/* SPDX-License-Identifier: MIT */
#ifndef CUTGLASS_ENGINE_SOURCE
#define CUTGLASS_ENGINE_SOURCE "../app/engine.c"
#endif
#include CUTGLASS_ENGINE_SOURCE
#include <assert.h>
#ifndef CONTINUATION_REPORT_ONLY
static double cubic(double t,double v,double a,double j){return v*t+a*t*t/2+j*t*t*t/6;}
#endif
int main(void){
#ifndef CONTINUATION_REPORT_ONLY
 // The backward nonuniform derivative must reproduce cubic kinematics.
 double lengths[]={192,384,576};int cases=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned a=0;a<3;a++)for(unsigned b=0;b<3;b++)for(unsigned c=0;c<3;c++){
  double h0=lengths[a],h1=lengths[b],h2=lengths[c],v=sign*.8;
  double p0=cubic(-h0-h1-h2,v,.0002,1e-8),p1=cubic(-h1-h2,v,.0002,1e-8),p2=cubic(-h2,v,.0002,1e-8);
  assert(fabs(past_tangent(p1-p0,h0,p2-p1,h1,-p2,h2)-v)<1e-12);cases++;
 }
#endif
 assert(filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->written=e->capacity;e->head_ready=e->held=1;e->mix=e->mix_current=1;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->level=e->gain=e->cut=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=.4f*sin(2*M_PI*1000*i/RATE);
 const int points=40;double worst=0;
 for(int sign=-1;sign<=1;sign+=2){
  e->position=e->target=RATE*4;deck_set(e,10,1);double initial=e->position,error=0,minimum=100,maximum=-100;int event=1,samples=0;int16_t frame[2];
  for(int t=0;t<(points+8)*576;t++){
   // Every second delivery is 8 ms late, making its continuation arrive
   // 4 ms after the preceding interpolation span has already begun.
   if(event<=points && t==event*576+(event%2?0:384)){
    deck_stream_drag(e,sign*480,.012,sign*480./576);event++;
   }
   deck_render(e,frame,1);
   if(t>6*576 && t<(points-2)*576){
    double source=initial+sign*(t-DRAG_MIN_TIMELINE_DELAY-PEAK_LOOKAHEAD)*(480./576);
    double expected=.4*sin(2*M_PI*1000*source/RATE),difference=frame[0]/32768.-expected;
    error+=difference*difference;samples++;
    minimum=fmin(minimum,sign*e->velocity);maximum=fmax(maximum,sign*e->velocity);
   }
  }
  double rms=sqrt(error/samples);worst=fmax(worst,rms);
  printf("Late continuation %+d: RMS %.9f; signed speed %.9f..%.9f\n",sign,rms,minimum,maximum);
#ifndef CONTINUATION_REPORT_ONLY
  assert(rms<.0001 && fabs(minimum-480./576)<.0001 && fabs(maximum-480./576)<.0001);
#endif
  assert(event==points+1 && fabs(e->position-(initial+sign*points*480))<1e-6 && e->velocity==0);
#ifndef CONTINUATION_REPORT_ONLY
  assert(e->terminal_brakes>0);
#endif
 }
#ifndef CONTINUATION_REPORT_ONLY
 // Contradictory or excessive hints cannot reverse an uncontinued move.
 deck_set(e,10,1);e->prior_valid=0;
 DragPoint point={.target=e->position+48,.source_frames=576,.velocity=-12};
 assert(provisional_tangent(e,point)>=0);point.velocity=64;assert(provisional_tangent(e,point)<=3*48./576);
 point.target=e->position;assert(provisional_tangent(e,point)==0);
#endif
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
#ifndef CONTINUATION_REPORT_ONLY
 printf("PASS: %d backward derivative cases; late continuation, exact held endpoint, deferred zero-speed finish; worst PCM RMS %.9f\n",cases,worst);
#else
 printf("Reported prior-source continuation RMS %.9f\n",worst);
#endif
}
