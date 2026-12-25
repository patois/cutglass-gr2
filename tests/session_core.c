/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void input_block(DeckSession *s,int n){
 int16_t a[BLOCK*2],b[BLOCK*2];
 for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++){
  a[i*2+ch]=(int16_t)(9000*sin((n*BLOCK+i)*(.043+ch*.017)));
  b[i*2+ch]=(int16_t)(7000*cos((n*BLOCK+i)*(.073+ch*.013)));
 }
 assert(session_core_append(s,DECK_INPUT_ANALOG,a,BLOCK));assert(session_core_append(s,DECK_INPUT_USB,b,BLOCK));
}
static void steady(DeckSession *s){
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];e->playing=e->head_ready=1;e->position=e->target=20000;e->level=1;
  e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 }
}
static void check_mix(DeckSession *s,double position){
 session_core_mix(s,position,0,1);s->mix_current=position;
 PeakGuard oracle=s->guard;int16_t out[BLOCK*2];
 assert(session_core_render(s,out,BLOCK)==BLOCK);
 double a=position<=.5?1:2*(1-position),b=position>=.5?1:2*position;
 for(int i=0;i<BLOCK;i++){
  double mixed[2],protected[2];
  for(int ch=0;ch<2;ch++)mixed[ch]=s->stem[0][i*2+ch]*a+s->stem[1][i*2+ch]*b;
  peak_guard(&oracle,mixed,protected);
  for(int ch=0;ch<2;ch++)assert(out[i*2+ch]==(int16_t)lrint(clamp(protected[ch]*32768,-32768,32767)));
 }
}
static void check_diagnostics(void){
 SessionIO *plain=session_allocate(65536,"analog","usb"),*test=session_allocate(65536,"analog","usb");
 assert(plain && test);session_diagnostics(test,1);
 DeckSession *a=plain->core,*b=test->core;
 for(int n=0;n<600;n++){input_block(a,n);input_block(b,n);}
 steady(a);steady(b);
 int16_t left[BLOCK*2],right[BLOCK*2];int audible=0;
 for(int n=0;n<180;n++){
  if(n==40){deck_set(a->deck[0],12,.3);deck_set(b->deck[0],12,.3);}
  if(n==70){deck_set(a->deck[1],10,1);deck_set(b->deck[1],10,1);}
  if(n==71){deck_set(a->deck[1],13,-2);deck_set(b->deck[1],13,-2);}
  if(n==90){deck_set(a->deck[1],10,0);deck_set(b->deck[1],10,0);}
  if(n==110)session_diagnostics(test,0);
  assert(session_core_render(a,left,BLOCK)==BLOCK && session_core_render(b,right,BLOCK)==BLOCK);
  assert(!memcmp(left,right,sizeof(left)));
  for(int i=0;i<2*BLOCK;i++)audible|=left[i]!=0;
  assert(session_core_commit(a,0,BLOCK) && session_core_commit(b,0,BLOCK));
  for(int i=0;i<2;i++){
   Engine *x=a->deck[i],*y=b->deck[i];
   assert(!x->diagnostics_written && !x->playback_hpos && !a->render_lock_ns);
   assert(y->diagnostics_written==(n<110?(uint64_t)(n+1)*BLOCK:0));
   assert(x->position==y->position && !memcmp(&x->vinyl_beats,&y->vinyl_beats,sizeof(x->vinyl_beats)));
  }
 }
 assert(audible);session_close(plain);session_close(test);
}
int main(void){
 check_diagnostics();
 DeckSession *s=session_core_open(65536);assert(s);
 assert(deck_panel_bits(s->deck[0])==1 && !deck_panel_bits(s->deck[1]));
 DeckRouting initial,observed;session_core_routes(s,&initial);
 DeckRouting unsafe={{DECK_INPUT_OTHER,DECK_INPUT_OTHER},{1,1}};
 assert(!session_core_restore(s,&unsafe));session_core_routes(s,&observed);assert(!memcmp(&observed,&initial,sizeof(initial)));
 DeckRouting unavailable={{DECK_INPUT_USB,DECK_INPUT_ANALOG},{0,1}};
 assert(!session_core_restore(s,&unavailable));session_core_routes(s,&observed);assert(!memcmp(&observed,&initial,sizeof(initial)));
 DeckRouting valid={{DECK_INPUT_OTHER,DECK_INPUT_ANALOG},{0,0}};
 assert(session_core_restore(s,&valid));session_core_routes(s,&observed);assert(!memcmp(&observed,&valid,sizeof(valid)));
 assert(session_core_restore(s,&initial));
 for(int n=0;n<400;n++)input_block(s,n);
 steady(s);
 assert(s->deck[0]->written==s->deck[1]->written);assert(s->deck[0]->ring[40000]!=s->deck[1]->ring[40000]);
 session_core_mix(s,.5,0,1);int16_t output[BLOCK*2];
 assert(session_core_render(s,output,BLOCK)==BLOCK);assert(s->gains.live==1 && s->gains.vinyl==1);assert(s->guard.lookahead+PHONO_PHASE_DELAY==64);
 assert(session_core_commit(s,0,BLOCK)==BLOCK);assert(s->deck[0]->played==BLOCK && s->deck[1]->played==BLOCK);
 for(int i=0;i<3;i++)check_mix(s,i*.5);
 // The shared API must retain the new curve IDs instead of collapsing them
 // to the old sharp boolean. Both laws reach their defined centre levels.
 for(int curve=2;curve<=3;curve++){
  session_core_mix(s,.5,curve,1);
  for(int n=0;n<4;n++)assert(session_core_render(s,output,BLOCK)==BLOCK);
  double expected=curve==2?sqrt(.5):.5;
  assert(s->sharp==curve && fabs(s->gains.live-expected)<1e-12 && fabs(s->gains.vinyl-expected)<1e-12);
 }
 session_core_mix(s,.5,0,1);
 double first=s->deck[0]->position,second=s->deck[1]->position;deck_set(s->deck[0],10,1);
 for(int n=0;n<10;n++){input_block(s,400+n);session_core_render(s,output,BLOCK);}
 assert(s->deck[0]->position==first && s->deck[1]->position>second);
 deck_set(s->deck[1],10,1);second=s->deck[1]->position;deck_set(s->deck[0],13,-2);session_core_render(s,output,BLOCK);
 assert(s->deck[1]->held && s->deck[1]->position==second);assert(s->deck[0]->position<first);
 // One hardware reader can fan out to both histories while their recorded
 // gain remains independent.
 assert(session_core_route(s,0,DECK_INPUT_USB,0));deck_set(s->deck[0],7,.5);
 int16_t constant[BLOCK*2];for(int i=0;i<BLOCK*2;i++)constant[i]=10000;
 uint64_t w0=s->deck[0]->written,w1=s->deck[1]->written;session_core_append(s,DECK_INPUT_USB,constant,BLOCK);
 assert(s->deck[0]->written==w0+BLOCK && s->deck[1]->written==w1+BLOCK);
 assert(fabs(s->deck[0]->ring[(w0%65536)*2]*2-s->deck[1]->ring[(w1%65536)*2])<1e-8);
 session_core_close(s);
 // Cross-deck recording consumes the upstream stem, independent of global
 // fader position; the mixed output never returns as a capture source.
 for(int destination=0;destination<2;destination++){
  s=session_core_open(65536);assert(s);for(int n=0;n<400;n++)input_block(s,n);steady(s);
  int upstream=1-destination;assert(session_core_route(s,destination,DECK_INPUT_OTHER,0));
  assert(!session_core_route(s,upstream,DECK_INPUT_OTHER,0));
  DeckRouting routes;session_core_routes(s,&routes);assert(routes.capture[destination]==DECK_INPUT_OTHER && routes.capture[upstream]!=DECK_INPUT_OTHER);
  session_core_mix(s,destination==0?0:1,0,1);s->mix_current=s->mix;
  for(int n=0;n<8;n++){
   uint64_t before=s->deck[destination]->written;session_core_render(s,output,BLOCK);
   for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)assert(fabs(s->deck[destination]->ring[((before+i)%65536)*2+ch]-s->stem[upstream][i*2+ch])<1e-7);
  }
  assert(!session_core_render(s,output,BLOCK+1));assert(!session_core_append(s,DECK_INPUT_OTHER,constant,BLOCK));
  session_core_close(s);
 }
 puts("PASS: two independent deck renderers, one shared guard/clock, center-unity deck mixing, held/release independence, capture-reader fanout, independent gains and causal pre-fader cross-deck taps with reciprocal rejection");
}
