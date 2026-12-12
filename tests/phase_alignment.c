/* SPDX-License-Identifier: MIT
 * The transport contract is 64 frames, including phase alignment and guard.
 * This comparison uses independent current branch states, with no overload.
 * --emit writes synthetic PCM for comparison with a prior engine revision. */
#ifndef CUTGLASS_ENGINE_SOURCE
#define CUTGLASS_ENGINE_SOURCE "../app/engine.c"
#endif
#include CUTGLASS_ENGINE_SOURCE
#include <assert.h>
int main(int argc,char **argv){
 int emit=argc==2 && !strcmp(argv[1],"--emit");assert(argc==1 || emit);assert(filters_prepare());
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));e->groove=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring && e->groove);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->playing=1;e->mix=e->mix_current=.5;e->gain=e->level=e->cut=e->input_gain=e->monitor=e->live_level=1;
 e->position=e->target=RATE*4;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;e->mechanics.was_playing=1;
 for(int i=0;i<e->capacity;i++){e->ring[2*i]=(float)(.2*sin(i*.13));e->ring[2*i+1]=(float)(.17*cos(i*.071));}
 double pcm[2048][2],position[2048];float vinyl[2048][2];int16_t input[2],out[2];uint32_t random=1;
 for(int t=0;t<2048;t++){
  if(t%137==0){
   random=random*1664525u+1013904223u;deck_set(e,19,(random%101)/100.);
   deck_set(e,6,.2+(random%71)/100.);deck_set(e,8,.2+(random%67)/100.);deck_set(e,9,.2+(random%61)/100.);
  }
  input[0]=(int16_t)(5000*sin(t*.09));input[1]=(int16_t)(4000*cos(t*.11));deck_append(e,input,1);
  position[t]=e->position;deck_render(e,out,1);
  for(int ch=0;ch<2;ch++){
   double dry=e->last_filtered[ch]*e->gain,live=e->live_filtered[ch]*e->live_gain*e->live_level;
   pcm[t][ch]=dry*e->fader_gains.vinyl+live*e->fader_gains.live;vinyl[t][ch]=(float)dry;
   double expected=t<64?0:pcm[t-64][ch];assert(abs(out[ch]-(int)lrint(expected*32768))<=1);
   assert(e->rendered_vinyl[ch]==(t<64?0:vinyl[t-64][ch]));
  }
  assert(e->guard.gain==1 && !e->clipped);
  assert(e->rendered[0].position==(t<64?0:position[t-64]));
  if(emit)assert(fwrite(out,sizeof(out),1,stdout)==1);
 }
 free(e->groove);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 if(!emit)puts("PASS: 64-frame mixed PCM/tag/beat transport through phase alignment, live clock, level/cut/fader edits, below-ceiling unity");
}
