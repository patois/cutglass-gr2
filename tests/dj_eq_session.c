/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 assert(filters_prepare());DeckSession *s=session_core_open(RATE*4);assert(s);
 int16_t input[BLOCK*2],out[BLOCK*2];
 for(int block=0;block<100;block++){
  for(int n=0;n<BLOCK;n++){input[n*2]=8000*sin((block*BLOCK+n)*.17);input[n*2+1]=3000*cos((block*BLOCK+n)*.23);}
  session_core_append(s,DECK_INPUT_ANALOG,input,BLOCK);session_core_append(s,DECK_INPUT_USB,input,BLOCK);
 }
 for(int deck=0;deck<2;deck++){
  Engine *e=s->deck[deck];e->head_ready=e->playing=1;e->position=e->target=1000;e->level=1;
  e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 }
 session_core_eq(s,0,4,1);for(int band=0;band<3;band++)session_core_eq(s,0,band,-1);
 for(int n=0;n<20;n++)assert(session_core_render(s,out,BLOCK)==BLOCK);
 double power=0;
 for(int n=0;n<BLOCK*2;n++){assert(s->stem[0][n]==0);power+=s->stem[1][n]*s->stem[1][n];}
 assert(power>1);assert(s->eq[0].wet==1 && s->eq[1].wet==1);
 assert(session_core_capture(s,1,DECK_INPUT_OTHER));
 uint64_t before=s->deck[1]->written;
 session_core_render(s,out,BLOCK);assert(s->deck[1]->written==before+BLOCK);
 for(int n=0;n<BLOCK;n++)for(int ch=0;ch<2;ch++)assert(s->deck[1]->ring[((before+n)%s->deck[1]->capacity)*2+ch]==0);
 assert(s->deck[0]->ring[10]!=0); // EQ does not rewrite recorded source.
 double saved=s->eq[0].position[0];session_core_eq(s,0,4,0);
 assert(s->eq[0].position[0]==saved && s->eq[1].wet_wanted==0);
 session_core_close(s);puts("PASS: independent stereo EQ before shared crossfade and cross-deck taps; source unchanged; shared type preserves positions");
}
