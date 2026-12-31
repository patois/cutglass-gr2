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
static void check_source_tempo(void){
 SessionIO *session=session_open_performance(65536,"analog","usb");assert(session);
 DeckSession *s=session->core;
 Engine *e=s->deck[0];assert(e->source_tempo_only && s->deck[1]->source_tempo_only);
 SpectralTempo *t=deck_tempo_open(0);assert(t);
 uint64_t cursor[2]={0};
 for(int n=0;n<10;n++)input_block(s,n);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==10*BLOCK && !cursor[1]);
 assert(session_core_capture(s,0,DECK_INPUT_ANALOG));
 input_block(s,10);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==11*BLOCK && !cursor[1]);
 assert(session_core_route(s,0,DECK_INPUT_USB,0));
 input_block(s,11);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==BLOCK && cursor[1]==11*BLOCK);
 DeckRouting routes={{DECK_INPUT_ANALOG,DECK_INPUT_USB},{0,1}};
 assert(!session_core_restore(s,&routes));
 input_block(s,12);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==2*BLOCK && cursor[1]==11*BLOCK);
 routes.file[1]=0;assert(session_core_restore(s,&routes));
 input_block(s,13);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==BLOCK && cursor[1]==13*BLOCK);
 assert(session_core_capture(s,0,DECK_INPUT_USB));
 input_block(s,14);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==BLOCK && cursor[1]==14*BLOCK);
 assert(deck_tempo_discard(e,t,cursor) && cursor[0]==15*BLOCK && cursor[1]==14*BLOCK);
 input_block(s,15);
 assert(deck_tempo_capture(e,t,cursor) && t->frames==BLOCK && cursor[1]==14*BLOCK);
 assert(!e->live_beats.samples && !e->live_beats.ticks);
 deck_tempo_close(t);session_close(session);
}
static void check_stem_worker(int source_only){
 SessionIO *serial=session_allocate(65536,"analog","usb"),*split=session_allocate(65536,"analog","usb");
 assert(serial && split);
 DeckSession *a=serial->core,*b=split->core;
 for(int d=0;d<2;d++)b->deck[d]->source_tempo_only=source_only;
 assert(!stem_worker_start(b,INT_MAX,0) && !b->helper);
 for(int n=0;n<450;n++){input_block(a,n);input_block(b,n);}
 for(int d=0;d<2;d++){
  SpectralTempo *x=deck_tempo_open(0),*y=deck_tempo_open(0);assert(x && y);
  uint64_t cx[2]={0},cy[2]={0};
  assert(deck_tempo_capture(a->deck[d],x,cx) && deck_tempo_capture(b->deck[d],y,cy));
  assert(x->ticks && !memcmp(cx,cy,sizeof(cx)));
  /* Compare the complete histories including the separate LIVE allocation.
   * Each worker must own its own buffer, even for identical captures. */
  assert(x->pulse && y->pulse && x->pulse!=y->pulse);
  assert(!memcmp(x->pulse,y->pulse,sizeof(*x->pulse)));
  SpectralTempo snapshot;memcpy(&snapshot,y,sizeof(snapshot));
  snapshot.pulse=x->pulse;
  assert(!memcmp(x,&snapshot,sizeof(*x)));
  deck_tempo_close(x);deck_tempo_close(y);
 }
 for(int j=0;j<2;j++){
  DeckSession *s=j?b:a;
  steady(s);session_core_mix(s,.45,1,.6);
  s->cue_enabled=1;s->cue_source=2;
  for(int d=0;d<2;d++){
   session_core_eq(s,d,d,.35);deck_set(s->deck[d],20,3);
  }
 }
 /* No waiter: force synchronous reclaim on the first block. */
 StemWorker idle={.session=b};
 assert(!audio_mutex_init(&idle.lock) && !pthread_cond_init(&idle.ready,NULL));
 b->helper=&idle;
 int assisted=0;
 for(int n=0;n<160;n++){
  if(n==1){
   assert(!idle.frames);b->helper=NULL;
   pthread_cond_destroy(&idle.ready);pthread_mutex_destroy(&idle.lock);
   assert(stem_worker_start(b,-1,0));assert(!stem_worker_start(b,-1,0));
  }
  if(n==1 || n==112){
   session_diagnostics(serial,n==1);session_diagnostics(split,n==1);
  }
  int frames=n%5==1?37:BLOCK;
  int16_t pcm[2][BLOCK*2];
  for(int j=0;j<2;j++){
   DeckSession *s=j?b:a;
   if(n==60 || n==80 || n==100){
    DeckRouting routing={{DECK_INPUT_ANALOG,DECK_INPUT_USB},{0,0}};
    if(n!=100)routing.capture[n==80]=DECK_INPUT_OTHER;
    assert(session_core_restore(s,&routing));
   }
   for(int d=0;d<2;d++){
    Engine *e=s->deck[d];e->held=1;
    double rate=((n/6+d)%2?-1:1)*(n%3==0?63.83:3.83);
    e->position=27500+.125*d;e->target=e->position+rate*frames;e->remaining=frames;
    if(n==120)deck_set(e,20,0);
   }
   assert(session_core_render(s,pcm[j],frames)==frames);
   assert(session_core_commit(s,0,frames/2) && session_core_commit(s,frames/2,frames-frames/2));
  }
  if((n>=60 && n<100) || n>=112 || n==0)assert(!b->helper_cpu_ns);
  assisted+=b->helper_cpu_ns!=0;
  assert(!memcmp(pcm[0],pcm[1],frames*2*sizeof(int16_t)));
  assert(!memcmp(a->cue_audio,b->cue_audio,frames*2*sizeof(float)));
  for(int d=0;d<2;d++){
   Engine *x=a->deck[d],*y=b->deck[d];
   assert(!memcmp(a->stem[d],b->stem[d],frames*2*sizeof(float)));
   if(source_only){
    assert(!y->vinyl_beats.ticks && !y->vinyl_beats.samples && !y->live_beats.ticks && !y->live_beats.samples);
    assert(x->live_beats.ticks || n>=60);
   }else assert(!memcmp(x->rendered_vinyl,y->rendered_vinyl,frames*2*sizeof(float)));
   assert(x->position==y->position && x->written==y->written && x->played==y->played);
   assert(x->render_clock==y->render_clock && x->diagnostics_written==y->diagnostics_written);
  }
 }
 assert(assisted>0);
 stem_worker_close(b);assert(!b->helper);
 assert(stem_worker_start(b,-1,0));session_close(split);session_close(serial);
 puts("PASS: serial and assisted PCM, EQ, cue, taps, route changes, partial commits and synchronous reclaim");
}
int main(void){
 check_source_tempo();check_stem_worker(0);check_stem_worker(1);check_diagnostics();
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
