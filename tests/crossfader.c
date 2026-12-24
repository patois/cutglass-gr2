/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(double position){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*4;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->playing=1;e->position=e->target=RATE;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->velocity=1;
 e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;
 e->gain=e->level=e->cut=e->input_gain=e->monitor=e->live_level=1;
 e->mix=e->mix_current=position;e->fader_lag=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=i<RATE*2?.25f:-.5f;
 return e;
}
static void destroy(Engine *e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
static void steady(Engine *e){int16_t block[BLOCK*2];for(int i=0;i<4;i++)deck_render(e,block,BLOCK);}
static void transition(Engine *e){
 int16_t block[2];double live=e->fader_gains.live,vinyl=e->fader_gains.vinyl;int previous=0;
 for(int i=0;i<512;i++){
  deck_render(e,block,1);
  assert(fabs(e->fader_gains.live-live)<=1./48+1e-12);
  assert(fabs(e->fader_gains.vinyl-vinyl)<=1./48+1e-12);
  if(i)assert(abs(block[0]-previous)<=513);
  assert(block[0]==block[1] && !e->clipped);
  live=e->fader_gains.live;vinyl=e->fader_gains.vinyl;previous=block[0];
 }

}
/* A one-frame render always re-evaluates the contour. Compare it with
 * blocks that can settle partway through, including lag-only edits. */
static void check_block_ramps(void){
 Engine *block=fixture(.02),*single=fixture(.02);
 int16_t actual[BLOCK*2],expected[BLOCK*2];
 for(int n=0;n<128;n++){
  int frames=1+(n*73)%BLOCK;
  for(int j=0;j<2;j++){
   Engine *e=j?single:block;
   deck_set(e,23,(n/8)%4);
   deck_set(e,19,n%8<4?.02:((n*13)%31)/30.);
   deck_set(e,24,n%2?5:0);
  }
  deck_render(block,actual,frames);
  for(int i=0;i<frames;i++)deck_render(single,expected+2*i,1);
  assert(!memcmp(actual,expected,frames*2*sizeof(*actual)));
  assert(block->mix_current==single->mix_current);
  assert(block->fader_gains.live==single->fader_gains.live);
  assert(block->fader_gains.vinyl==single->fader_gains.vinyl);
  assert(block->fader_transition==single->fader_transition);
 }
 destroy(block);destroy(single);
}
int main(void){
 check_block_ramps();
 assert(filters_prepare());
 // Independent physical-coordinate anchors, with a 1 mm end dead space and
 // 1 mm opening on nominal 100 mm travel; the center stays unity in both modes.
 double mm[]={0,.5,1,1.5,2,25,50,75,98,98.5,99,99.5,100};
 double live[]={1,1,1,1,1,1,1,1,1,.5,0,0,0};
 double vinyl[]={0,0,0,.5,1,1,1,1,1,1,1,1,1};
 for(unsigned i=0;i<sizeof(mm)/sizeof(mm[0]);i++){
  CrossfaderGains g=crossfader_gains(mm[i]/100,1,1);
  assert(fabs(g.live-live[i])<1e-12 && fabs(g.vinyl-vinyl[i])<1e-12);
  Engine *e=fixture(mm[i]/100);deck_set(e,23,1);steady(e);
  int16_t frame[2];deck_render(e,frame,1);
  assert(abs(frame[0]-(int)lrint(32768*(.25*vinyl[i]-.5*live[i])))<=1);
  assert(frame[0]==frame[1] && e->ring[RATE*2]==.25f && !e->clipped);
  Status s;deck_status(e,&s,NULL);assert(s.fader_curve==1 && s.fader_lag==1);
  assert(fabs(s.fader_live-live[i])<1e-12 && fabs(s.fader_vinyl-vinyl[i])<1e-12);destroy(e);
 }
 for(int sharp=0;sharp<=1;sharp++)for(int lag=0;lag<=10;lag++){
  CrossfaderGains old={1,0};
  for(int n=0;n<=10000;n++){
   CrossfaderGains g=crossfader_gains(n/10000.,sharp,lag*.5);
   assert(g.live>=0 && g.live<=1 && g.vinyl>=0 && g.vinyl<=1);
   assert(g.live<=old.live+1e-12 && g.vinyl>=old.vinyl-1e-12);old=g;
   if(n==5000)assert(g.live==1 && g.vinyl==1);
  }
 }
 // Equal-power maintains sum of squared gains; linear maintains summed
 // amplitude. Verify their actual PCM/status paths, not only helper values.
 for(int curve=2;curve<=3;curve++){
  CrossfaderGains old={1,0};
  for(int n=0;n<=10000;n++){
   CrossfaderGains g=crossfader_gains(n/10000.,curve,5);
   assert(g.live>=0 && g.live<=1 && g.vinyl>=0 && g.vinyl<=1);
   assert(g.live<=old.live+1e-12 && g.vinyl>=old.vinyl-1e-12);old=g;
   double sum=curve==2?g.live*g.live+g.vinyl*g.vinyl:g.live+g.vinyl;
   assert(fabs(sum-1)<1e-12);
  }
  for(int n=0;n<=4;n++){
   double x=n*.25;
   double a=curve==2?sqrt((1+cos(x*M_PI))*.5):1-x;
   double b=curve==2?sqrt((1-cos(x*M_PI))*.5):x;
   Engine *e=fixture(x);deck_set(e,23,curve);steady(e);
   int16_t frame[2];deck_render(e,frame,1);
   assert(abs(frame[0]-(int)lrint(32768*(.25*b-.5*a)))<=1 && frame[0]==frame[1]);
   Status status;deck_status(e,&status,NULL);assert(status.fader_curve==curve);
   assert(fabs(status.fader_live-a)<1e-12 && fabs(status.fader_vinyl-b)<1e-12);
   for(int next=0;next<4;next++){deck_set(e,23,next);transition(e);}
   destroy(e);
  }
 }
 Engine *e=fixture(.25);steady(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==.5);
 deck_set(e,23,1);transition(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==1);
 deck_set(e,23,0);transition(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==.5);
 deck_set(e,19,.03);steady(e);deck_set(e,23,1);transition(e);
 deck_set(e,24,5);transition(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==0);
 deck_set(e,24,0);transition(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==1);
 deck_set(e,19,1);transition(e);assert(e->fader_gains.live==0 && e->fader_gains.vinyl==1);
 deck_set(e,19,0);transition(e);assert(e->fader_gains.live==1 && e->fader_gains.vinyl==0);
 destroy(e);
 puts("PASS: sharp contour physical anchors, native PCM/status gains, monotone curves, center unity, 1 ms branch slew, mode/lag/endpoint transitions, unchanged source");
}
