/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static DeckSession *fixture(int enabled){
 DeckSession *s=session_core_open(RATE*4);assert(s);
 int16_t input[BLOCK*2];
 for(int block=0;block<300;block++){
  for(int n=0;n<BLOCK;n++){
   double v=.7*sin(2*DJ_EQ_PI*10000*(block*BLOCK+n)/RATE);
   input[n*2]=(int16_t)(v*32767);input[n*2+1]=input[n*2]/2;
  }
  assert(session_core_append(s,DECK_INPUT_ANALOG,input,BLOCK));
  assert(session_core_append(s,DECK_INPUT_USB,input,BLOCK));
 }
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];e->playing=e->head_ready=1;e->position=e->target=20000;e->level=1;
  e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 }
 session_core_mix(s,.5,0,1);session_core_hf_limiter(s,enabled);return s;
}
int main(void){
 for(int selected=0;selected<3;selected++){
  DeckSession *dry=fixture(0),*wet=fixture(1);int16_t a[BLOCK*2],b[BLOCK*2];double pa=0,pb=0;
  for(int i=0;i<2;i++)assert(!memcmp(dry->deck[i]->ring,wet->deck[i]->ring,(size_t)dry->deck[i]->capacity*2*sizeof(float)));
  double mix=selected*.5;session_core_mix(dry,mix,0,1);session_core_mix(wet,mix,0,1);
  /* Cross-deck capture remains pre-output-limiter, including while both
   * deck contributions are audible through the center-unity mix. */
  assert(session_core_capture(dry,1,DECK_INPUT_OTHER));assert(session_core_capture(wet,1,DECK_INPUT_OTHER));
  for(int n=0;n<100;n++){
   assert(session_core_render(dry,a,BLOCK)==BLOCK);assert(session_core_render(wet,b,BLOCK)==BLOCK);
   for(int deck=0;deck<2;deck++)assert(!memcmp(dry->stem[deck],wet->stem[deck],BLOCK*2*sizeof(float)));
   if(n>50)for(int i=0;i<BLOCK*2;i++){pa+=(double)a[i]*a[i];pb+=(double)b[i]*b[i];}
  }
  assert(pb<pa*.2 && pb>0);assert(wet->hf_limiter.gain<.4);assert(!wet->clipped);
  for(int i=0;i<2;i++)assert(!memcmp(dry->deck[i]->ring,wet->deck[i]->ring,(size_t)dry->deck[i]->capacity*2*sizeof(float)));
  SessionIO io={.core=wet};SessionStatus v;session_status(&io,&v);assert(v.hf_gain<.4);
  session_hf_limiter(&io,0);
  for(int n=0;n<10;n++)session_core_render(wet,b,BLOCK);
  session_status(&io,&v);assert(v.hf_gain==1 && wet->hf_limiter.wet==0);
  session_core_close(dry);session_core_close(wet);
 }
 Engine *e=deck_core_open(RATE*2,0,0);assert(e);deck_set(e,39,1);assert(e->hf_limiter.enabled);deck_set(e,39,0);assert(!e->hf_limiter.enabled);deck_close(e);
 puts("PASS: global HF limiter after crossfade, both decks and routes, unchanged stems/captures, native status and toggle, existing peak ceiling");
}
