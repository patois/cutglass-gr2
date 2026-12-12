/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;
 e->written=e->capacity;e->head_ready=e->held=1;e->position=e->target=RATE*4;
 e->level=e->gain=e->cut=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.4*sin(2*3.14159265358979323846*1000*i/RATE));
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;return e;
}
int main(void){
 assert(filters_prepare());Engine *e=fixture();int16_t frame[2];
 for(int sign=-1;sign<=1;sign+=2){
  deck_set(e,10,1);double start=e->position,minimum=100,maximum=-100,error=0;int samples=0;
  for(int event=0;event<30;event++){
   // Endpoint positions move steadily in one direction, while a noisy
   // derivative fit alternates between the opposite sign and an excessive rate.
   deck_stream_drag(e,sign*480,.012,sign*(event%2?-1.5:3));
   for(int i=0;i<576;i++){
    deck_render(e,frame,1);double velocity=sign*e->velocity;
    minimum=fmin(minimum,velocity);maximum=fmax(maximum,velocity);
    assert(velocity>=-1e-6);
    if(event>3 && event<28){
     assert(fabs(velocity-480./576)<.0001);
     double position=start+sign*(event*576+i-PEAK_LOOKAHEAD-RATE*16/1000)*(480./576);
     double expected=.4*sin(2*3.14159265358979323846*1000*position/RATE);
     double delta=frame[0]/32768.-expected;error+=delta*delta;samples++;
    }
   }
  }
  for(int i=0;i<1200;i++)deck_render(e,frame,1);
  assert(fabs(e->position-(start+sign*30*480))<1e-6);assert(fabs(e->velocity)<.001);
  printf("Steady 1 kHz source / signed scratch, RMS signal error %.8f\n",sqrt(error/samples));assert(sqrt(error/samples)<.0001);
  printf("Monotone measured positions, sign %+d: oriented speed range %.6f..%.6f\n",sign,minimum,maximum);
 }
 // The first move can arrive shortly after touch-down. That phase must not
 // create repeated near-stops in an otherwise constant-speed stroke.
 deck_set(e,10,1);deck_stream_drag(e,160,.004,480./576);
 for(int event=0;event<30;event++){
  if(event)deck_stream_drag(e,480,.012,480./576);
  for(int i=0;i<576;i++){
   deck_render(e,frame,1);
   if(event>4 && event<28)assert(fabs(e->velocity-480./576)<.0001);
  }
 }
 for(int i=0;i<1800;i++)deck_render(e,frame,1);
 // Genuine measured direction changes still reverse playback; the limiter
 // must not erase a scratch just to make the output smoother.
 deck_set(e,10,1);double start=e->position;
 for(int event=0;event<10;event++){
  deck_stream_drag(e,event<5?480:-480,.012,event<5?1:-1);
  for(int i=0;i<576;i++)deck_render(e,frame,1);
 }
 double reverse=e->velocity;for(int i=0;i<1200;i++)deck_render(e,frame,1);
 assert(reverse<-.5);assert(fabs(e->position-start)<1e-6);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: no fit-induced reversals, stable constant-speed strokes, exact anchors, genuine reversal and final hold");
}
