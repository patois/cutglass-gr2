/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(int enabled){
 Engine *e=deck_core_open(RATE*8,0,0);assert(e);
 e->written=RATE*8;e->head_ready=1;e->position=e->target=RATE*4;e->level=e->cut=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.3*sin(2*M_PI*1000*i/RATE));
 deck_set(e,40,enabled);deck_set(e,10,1);return e;
}
static void render(Engine *e,int frames){
 int16_t out[BLOCK*2];
 while(frames){int n=frames>BLOCK?BLOCK:frames;deck_render(e,out,n);frames-=n;
  for(int i=0;i<n;i++)assert(isfinite(e->rendered[i].position) && isfinite(e->rendered[i].velocity));
 }
}
static void steady_and_release(void){
 for(int sign=-1;sign<=1;sign+=2){
  Engine *off=fixture(0),*on=fixture(1);double maximum=0;
  render(on,480);assert(on->position==RATE*4 && on->prediction.offset==0);
  render(off,480);
  for(int n=0;n<40;n++){
   deck_stream_motion_delivery(off,sign*480,.01,sign,0,0,.001);
   deck_stream_motion_delivery(on,sign*480,.01,sign,0,0,.001);
   render(off,480);render(on,480);
   assert(fabs(off->position-on->position)<1e-8 && off->target==on->target);
   double lead=sign*on->prediction.offset;if(lead>maximum)maximum=lead;
   if(n>10 && n<35)assert(lead>200 && lead<=288.001);
  }
  assert(maximum>200);
  deck_set(off,13,sign);deck_set(on,13,sign);render(off,4800);render(on,4800);
  assert(!on->held && on->prediction.offset==0);
  assert(fabs(off->position-on->position)<1e-8 && off->target==on->target);
  assert(fabs(off->velocity-on->velocity)<1e-12 && on->clipped==0);
  printf("Signed steady %d: temporary lead %.3f frames; identical measured heads and release\n",sign,maximum);
  deck_close(off);deck_close(on);
 }
}
static void reversal_stop_and_stale(void){
 Engine *e=fixture(1);
 for(int n=0;n<30;n++){
  double rate=n<15?1:-1;deck_stream_motion_delivery(e,rate*480,.01,rate,0,0,.001);
  render(e,480);assert(fabs(e->prediction.offset)<=960);
 }
 render(e,9600);assert(e->prediction.offset==0 && e->velocity==0);
 double final=e->position;render(e,480);assert(e->position==final);
 for(int n=0;n<10;n++){deck_stream_motion_delivery(e,480,.01,1,0,0,.1);render(e,480);assert(e->prediction.offset==0);}
 deck_set(e,10,0);assert(e->prediction.offset==0 && !e->held);deck_close(e);
 ScratchPrediction p={0};
 for(int n=0;n<3;n++)scratch_prediction_report(&p,480,480,n*480,0);
 for(int n=0;n<600;n++)scratch_prediction_tick(&p,1,1,10000+n,1,13000,0,20000,960+n);
 double before=p.offset;
 scratch_prediction_report(&p,-480,480,1600,0);
 double offset=scratch_prediction_tick(&p,1,1,10600,1,10000,0,20000,1600);
 assert(before>200 && fabs(offset-before)<=.501); // No snap on a new reverse report.
}
static void contracting_target(void){
 /* A new same-direction report can replace a distant anchor with one close
  * to the read head. The existing lead must retire through the slew limiter;
  * projecting it onto the new target instantly creates a fictitious speed. */
 for(int sign=-1;sign<=1;sign+=2){
  ScratchPrediction p={0};
  for(int n=0;n<3;n++)scratch_prediction_report(&p,sign*480,480,n*480,0);
  for(int n=0;n<600;n++)scratch_prediction_tick(&p,1,1,10000,sign,10000+sign*3000,0,20000,1000);
  double before=p.offset;assert(sign*before>200);
  double initial=before,last_change=sign*p.offset_rate;
  for(int n=0;n<4000;n++){
   double offset=scratch_prediction_tick(&p,1,1,10000,sign,10000+sign,0,20000,1000);
   double change=sign*(offset-before);
   assert(fabs(change)<=.500001 && fabs(change-last_change)<=.5/96+1e-8);
   /* Preserving velocity permits a short bounded coast before retirement. */
   assert(sign*offset>=0 && sign*offset<=sign*initial+24.01);
   before=offset;last_change=change;
  }
  assert(fabs(p.offset)<=.500001);
 }
 puts("PASS: a contracting measured target retires existing lead without a read-head snap");
}
static void smooth_correction_velocity(void){
 /* A finite position slew is insufficient: its start/end and every changed
  * target used to step the pickup's signed speed by half the base rate. */
 for(int sign=-1;sign<=1;sign+=2){
  ScratchPrediction p={0};double prior=0,prior_change=0,maximum=0;
  for(int n=0;n<10000;n++){
   int direction=n<2400?sign:-sign,active=n<1800 || n>=2600;
   if(n%480==0)scratch_prediction_report(&p,direction*480,480,(uint64_t)n,0);
   double target=10000+direction*(n>=900 && n<1400?1:3000);
   double offset=scratch_prediction_tick(&p,active,1,10000,direction,target,0,20000,(uint64_t)n);
   double change=offset-prior,acceleration=change-prior_change;
   assert(fabs(change)<=.500001 && fabs(acceleration)<=.5/96+1e-8);
   if(fabs(offset)>maximum)maximum=fabs(offset);
   prior=offset;prior_change=change;
  }
  assert(maximum>200);
 }
 puts("PASS: prediction onset/target contraction/retirement/reversal correction velocity has bounded per-sample acceleration");
}
static void prediction_ramp_and_brake(void){
 for(int sign=-1;sign<=1;sign+=2){
  ScratchPrediction p={0};
  for(int n=0;n<3;n++)scratch_prediction_report(&p,sign*480,480,n*480,0);
  for(int n=0;n<390;n++){
   double prior=p.offset_rate;
   scratch_prediction_tick(&p,1,1,10000,sign,10000+sign*3000,0,20000,1000+n);
   assert(fabs(p.offset_rate-prior)<=.5/192+1e-10);
  }
  /* A turn at full slew must still retire the outgoing velocity within
   * 96 samples, coasting at most 24 more frames at this speed. */
  assert(sign*p.offset_rate>.499);
  double start=p.offset;
  for(int n=0;n<96;n++){
   scratch_prediction_tick(&p,0,1,10000,sign,10000,0,20000,1390+n);
   assert(sign*(p.offset-start)<=24);
  }
  assert(sign*p.offset_rate<1e-9);
 }
}
static void predicted_position_velocity_agree(void){
 Engine *e=fixture(1);DiagnosticFrame previous={0};int have=0;double worst=0,pcm_error=0;
 for(int n=0;n<60;n++){
  double rate=n<20?1:n<40?-.75:.4;
  deck_stream_motion_delivery(e,rate*480,.01,rate,0,0,.001);
  for(int j=0;j<480;j++){
   int16_t out[2];deck_render(e,out,1);DiagnosticFrame current=e->rendered[0];
   if(have && current.position>0 && previous.position>0){
    double error=fabs(current.position-previous.position-previous.velocity);
    worst=fmax(worst,error);assert(error<5e-6);
   }
   if(current.position>0){
    double expected=.3*sin(2*M_PI*1000*current.position/RATE)*current.gain;
    pcm_error=fmax(pcm_error,fabs(out[0]/32768.-expected));
    assert(pcm_error<.00005 && out[0]==out[1]);
   }
   previous=current;have=1;
  }
 }
 assert(e->scratch_prediction && e->prediction.run==0); /* Slow reports cannot engage lead. */
 deck_close(e);printf("PASS: prediction source-position steps agree with pickup velocity, worst %.9g frames; full-stream PCM error %.9g\n",worst,pcm_error);
}
static void boundaries_and_latching(void){
 FileCache c;assert(file_cache_init(&c,8192));assert(file_cache_reset(&c,1,30000,0));
 uint64_t starts[]={0,10000,20000};assert(file_cache_layout(&c,starts,3,30000));
 double lo,hi;
 for(int track=0;track<3;track++){
  assert(file_cache_track(&c,track*10000+5000,&lo,&hi));assert(lo==track*10000 && hi==(track+1)*10000-1);
 }
 assert(file_cache_reset(&c,2,90000,0));assert(file_cache_track(&c,65000,&lo,&hi));assert(lo==60000 && hi==69999);
 ScratchPrediction p={0};for(int n=0;n<3;n++)scratch_prediction_report(&p,480,480,n*480,0);
 for(int n=0;n<2000;n++){
  double base=69900+n*.04;double offset=scratch_prediction_tick(&p,1,1,base,1,75000,60000,69999,1000);
  assert(base+offset<=69999 && base+offset>=60000);
 }
 assert(!file_cache_layout(&c,(uint64_t[]){0,0},2,30000));assert(c.track_count==3);
 file_cache_free(&c);
 Engine *e=fixture(1);deck_set(e,40,0);assert(e->scratch_prediction && !e->pending_scratch_prediction);
 deck_set(e,10,0);deck_set(e,10,1);assert(!e->scratch_prediction);deck_close(e);
}
static void prediction_blocks(void){
 /* A single-sample renderer must look up each track again. Compare to
  * blocks crossing repeated boundaries in both directions. */
 for(int sign=-1;sign<=1;sign+=2){
  Engine *block=fixture(1),*single=fixture(1);
  for(int k=0;k<2;k++){
   Engine *e=k?single:block;
   assert(file_cache_init(&e->files,96000));
   assert(file_cache_reset(&e->files,1,96000,0));
   assert(file_cache_layout(&e->files,(uint64_t[]){0,2017,4953},3,8000));
   for(int i=0;i<96000*2;i++)e->files.raw[i]=e->ring[i];
   e->files.end=96000;e->file_mode=1;e->position=e->target=49000.75;
   e->prediction.offset_rate=.1;
   render(e,1);assert(e->prediction.offset>0);
  }
  int led=0;
  for(int n=0;n<40;n++){
   double rate=sign*(n<20?1.125:-1.125);
   deck_stream_motion_delivery(block,rate*480,.01,rate,0,0,.001);
   deck_stream_motion_delivery(single,rate*480,.01,rate,0,0,.001);
   for(int left=480;left>0;){
    int count=left>BLOCK?BLOCK:left;
    int16_t pcm[BLOCK*2],one[2];
    deck_render(block,pcm,count);
    for(int i=0;i<count;i++){
     deck_render(single,one,1);
     assert(!memcmp(one,pcm+2*i,sizeof(one)));
     assert(single->rendered[0].position==block->rendered[i].position);
     assert(single->rendered[0].velocity==block->rendered[i].velocity);
    }
    assert(single->prediction.offset==block->prediction.offset);
    if(fabs(block->prediction.offset)>100)led++;
    left-=count;
   }
  }
  assert(led);deck_close(single);deck_close(block);
 }
}
static void native_file_edges(void){
 for(int repeated=0;repeated<2;repeated++)for(int track=0;track<3;track++)for(int sign=-1;sign<=1;sign+=2){
  Engine *e=fixture(1);int total=repeated?288000:96000;
  assert(file_cache_init(&e->files,total));assert(file_cache_reset(&e->files,1,(uint64_t)total,0));
  uint64_t starts[]={0,32000,64000};assert(file_cache_layout(&e->files,starts,3,96000));
  e->files.end=(uint64_t)total;e->file_mode=1;
  int origin=repeated?96000:0;
  e->position=e->target=origin+track*32000+(sign>0?30000:2000);
  e->file_queue_id=17;e->file_queue_boundary=origin+(track+1)*32000;
  double maximum=0;
  for(int n=0;n<16;n++){
   deck_stream_motion_delivery(e,sign*480,.01,sign,0,0,.001);
   for(int frame=0;frame<480;frame++){
    double base=e->position;int16_t out[2];deck_render(e,out,1);
    double read=base+e->prediction.offset,lo,hi;
    assert(file_cache_track(&e->files,base,&lo,&hi));
    assert(read>=lo-1e-8 && read<=hi+1e-8);
    assert(e->file_queue_id==17 && !e->file_queue_consumed);
    double speed=fabs(e->rendered[0].velocity);if(speed>maximum)maximum=speed;
   }
  }
  assert(maximum<8 && e->clipped==0);
  Status status;deck_status(e,&status,NULL);assert(status.scratch_prediction_active && status.scratch_prediction_enabled);
  deck_set(e,22,1);assert(e->prediction.offset==0 && e->prediction.run==0);
  deck_close(e);
 }
 /* Legacy/staged caches without logical boundaries cannot predict FILE. */
 Engine *e=fixture(1);assert(file_cache_init(&e->files,RATE*8));assert(file_cache_reset(&e->files,1,RATE*8,0));
 e->files.end=RATE*8;e->file_mode=1;
 for(int n=0;n<12;n++){deck_stream_motion_delivery(e,480,.01,1,0,0,.001);render(e,480);assert(e->prediction.offset==0);}
 deck_close(e);
}
static void independent_decks(void){
 DeckSession *s=session_core_open(RATE*4);assert(s);
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];e->written=RATE*4;e->head_ready=1;e->position=e->target=RATE*2;
  deck_set(e,40,1);deck_set(e,10,1);
 }
 int16_t out[BLOCK*2];
 for(int n=0;n<20;n++){
  for(int i=0;i<2;i++)deck_stream_motion_delivery(s->deck[i],i?-480:480,.01,i?-1:1,0,0,.001);
  for(int left=480;left;){int count=left>BLOCK?BLOCK:left;session_core_render(s,out,count);left-=count;}
 }
 assert(s->deck[0]->prediction.offset>200 && s->deck[1]->prediction.offset< -200);
 deck_set(s->deck[0],10,0);assert(!s->deck[0]->held && s->deck[0]->prediction.offset==0);
 assert(s->deck[1]->held && s->deck[1]->prediction.offset< -200);
 session_core_close(s);
}
int main(void){assert(filters_prepare());steady_and_release();reversal_stop_and_stale();contracting_target();smooth_correction_velocity();prediction_ramp_and_brake();predicted_position_velocity_agree();boundaries_and_latching();prediction_blocks();native_file_edges();independent_decks();puts("PASS: bounded signed prediction, unchanged anchors/release, no first-touch seek, stop/reversal/stale safety, track instances and next-grab latching");}
