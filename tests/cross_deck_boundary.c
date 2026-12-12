/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void input(DeckSession *s,int block){
 int16_t samples[BLOCK*2];
 for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)samples[i*2+ch]=(int16_t)(9000*sin((block*BLOCK+i)*(.043+ch*.017)));
 assert(session_core_append(s,DECK_INPUT_ANALOG,samples,BLOCK));
 assert(session_core_append(s,DECK_INPUT_USB,samples,BLOCK));
}
int main(void){
 for(int destination=0;destination<2;destination++)for(int pitch=0;pitch<3;pitch++){
  DeckSession *s=session_core_open(65536);assert(s);
  for(int n=0;n<200;n++)input(s,n);
  int upstream=1-destination;Engine *receiver=s->deck[destination],*source=s->deck[upstream];
  assert(session_core_capture(s,destination,DECK_INPUT_OTHER));
  receiver->playing=receiver->head_ready=source->playing=source->head_ready=1;
  receiver->pitch=(double[]){.0016,.0032,.08}[pitch];receiver->velocity=1+receiver->pitch;
  receiver->mechanics.record_omega=receiver->mechanics.platter_omega=(1+receiver->pitch)*MK2_OMEGA;
  receiver->position=receiver->target=record_last(receiver)+BLOCK+64;
  source->position=source->target=record_last(source)/2;
  source->mechanics.record_omega=source->mechanics.platter_omega=MK2_OMEGA;
  deck_set(source,10,1);deck_drag(source,1e9,.02,64);
  int16_t out[BLOCK*2];uint64_t captured=receiver->written;int blocked=0,recovered=0;
  for(int n=0;n<220;n++){
   input(s,200+n);assert(session_core_render(s,out,BLOCK)==BLOCK);
   assert(receiver->written==captured+(uint64_t)(n+1)*BLOCK && receiver->playing);
   if(receiver->live_blocked)blocked=1;
   if(blocked && !receiver->live_blocked && n>12)recovered=1;
   if(n==40)deck_set(source,13,1);
  }
  assert(blocked);assert(recovered && "receiving playhead remained latched despite fresh captured audio");
  session_core_close(s);
 }
 puts("PASS: cross-deck capture clocks and receiving playback recover after fast source scratching and capture-frontier contact at positive pitches, both routing directions");
}
