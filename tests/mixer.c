/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*4;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->playing=1;e->position=e->target=RATE;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->velocity=1;
 e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;
 e->gain=e->level=e->cut=e->input_gain=e->monitor=e->live_level=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=i<RATE*2?.25f:-.5f;
 return e;
}
int main(void){
 assert(filters_prepare());int16_t block[BLOCK*2];
 for(int test=0;test<5;test++){
  // At the center each branch retains its own full level.
 for(int branch=0;branch<2;branch++){
  Engine *one=fixture();one->mix=one->mix_current=.5;
  for(int frame=0;frame<one->capacity;frame++){
   float sample=branch?(frame<RATE*2?.25f:0):(frame<RATE*2?0:-.5f);
   one->ring[frame*2]=one->ring[frame*2+1]=sample;
  }
  deck_render(one,block,BLOCK);deck_render(one,block,BLOCK);
  assert(abs(block[200]-(branch?8192:-16384))<=1);
  free(one->ring);pthread_mutex_destroy(&one->lock);free(one);
 }
 // The center deliberately sums both unity-gain branches. Indicate actual
 // peak reduction rather than disguising it with a center-dependent gain cut.
 Engine *hot=fixture();hot->mix=hot->mix_current=.5;
 for(int frame=0;frame<hot->capacity*2;frame++)hot->ring[frame]=.75f;
 deck_render(hot,block,BLOCK);deck_render(hot,block,BLOCK);
 assert(hot->limited>0 && hot->limit_hold>0 && !hot->clipped && abs(block[200]-32735)<=1);
 free(hot->ring);pthread_mutex_destroy(&hot->lock);free(hot);
 Engine *e=fixture();e->mix=e->mix_current=test*.25;
  deck_render(e,block,BLOCK);deck_render(e,block,BLOCK);double expected=(int[]){-16384,-12288,-8192,0,8192}[test];
  assert(abs(block[200]-(int)lrint(expected))<=1);
  assert(e->ring[RATE*2]==.25f); // Mixing never writes back into source history.
  free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 }
 Engine *e=fixture();e->mix=e->mix_current=1;
 deck_render(e,block,BLOCK);deck_render(e,block,BLOCK);
 deck_set(e,19,0);deck_render(e,block,PEAK_LOOKAHEAD+1);assert(abs(block[PEAK_LOOKAHEAD*2]-7936)<=1);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 e=fixture();e->mix=e->mix_current=0;deck_set(e,10,1);
 double held=e->position;deck_render(e,block,BLOCK);deck_render(e,block,BLOCK);assert(e->position==held && block[200]==-16384);
 double live=e->live_read;deck_set(e,12,.2);assert(e->live_read==live);
 deck_set(e,14,1);assert(e->position==live);assert(e->held);
 // New input arrives in 10 ms chunks. Live playback must advance continuously,
 // rather than repeat a current input block whenever capture has not advanced.
 double max_step=0,min_step=2;int16_t input[480*2];
 for(int i=0;i<480*2;i++)input[i]=-16384;
 for(int i=0;i<RATE/2;i++){
  if(i%480==0)deck_append(e,input,480);
  double before=e->live_read;deck_render(e,block,1);double step=e->live_read-before;
  max_step=fmax(max_step,step);min_step=fmin(min_step,step);
  assert(abs(block[0]+16384)<=1);
 }
 assert(min_step>.998 && max_step<1.0021);
 assert(e->position==live);assert(e->held);
 printf("Live clock with burst capture: per-frame travel %.8f..%.8f source frames\n",min_step,max_step);
 // Crossfade changes slew to avoid an abrupt gain discontinuity.
 deck_set(e,19,1);deck_render(e,block,1);assert(e->mix_current>0 && e->mix_current<.01);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: live/vinyl endpoints, center blend, unmixed capture, independent live clock, held vinyl, live alignment and gain slew");
}
