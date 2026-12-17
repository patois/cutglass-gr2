/* SPDX-License-Identifier: MIT
 * Deterministic capture-clock/frontier and renderer regressions, no device I/O. */
#include "../app/engine.c"
#include <assert.h>
static void clocks(double clock,double requested,int quantum){
 LiveEdge g={.enabled=1};double written=8192,position=written-1024,producer=0,min_lag=1e9,max_step=0,previous=requested;int limited=0;
 for(int n=0;n<RATE*40;n++){
  producer+=clock;if(producer>=quantum){written+=quantum;producer-=quantum;}
  double rate=live_edge_rate(&g,1,requested,requested,written-position,clock);
  position+=rate;
  if(n>RATE){min_lag=fmin(min_lag,written-position);max_step=fmax(max_step,fabs(rate-previous));limited+=g.limited;}
  previous=rate;
 }
 printf("guard clock %.6f request %.6f quantum %d: minimum lag %.3f, step %.8f\n",clock,requested,quantum,min_lag,max_step);
 assert(min_lag>764 && limited>RATE && max_step<.0002);
 /* A lower request must not release protection while platter inertia still
  * drives the record faster than capture. */
 double protected_rate=live_edge_rate(&g,1,.95,1.2,1024,clock);assert(g.limited && protected_rate<1.2);
 double rate=live_edge_rate(&g,1,.95,.95,written-position,clock);assert(rate==.95 && !g.limited);
 g.enabled=0;assert(live_edge_rate(&g,1,1.1,1.1,256,clock)==1.1 && !g.limited);
 g.enabled=1;assert(live_edge_rate(&g,0,1.1,-3,256,clock)==-3 && !g.limited);
 assert(live_edge_rate(&g,1,1.1,1.1,48000,clock)==1.1 && !g.limited);
}
static void gentle_onset(void){
 LiveEdge g={.enabled=1};double written=8192,position=written-1024,phase=0,previous=1,largest=0;
 for(int n=0;n<RATE;n++){
  phase++;if(phase>=128){written+=128;phase-=128;}
  double desired=n<RATE/2?1:1.0009487126685472;
  double natural=n<RATE/2?1:fmin(desired,previous+.00001);
  double rate=live_edge_rate(&g,1,desired,natural,written-position,1);
  largest=fmax(largest,fabs(rate-previous));previous=rate;position+=rate;
 }
 printf("guard onset maximum per-frame rate step %.9f limited %d\n",largest,g.limited);
 assert(g.limited && largest<.0002);
}
static void renderer(double request,int guard){
 Engine *e=deck_core_open(RATE*2,1,0);assert(e);deck_set(e,42,guard);e->pitch=request-1;e->level=1;deck_set(e,20,1);
 e->velocity=request;e->mechanics.record_omega=e->mechanics.platter_omega=request*MK2_OMEGA;
 int16_t input[BLOCK*2]={0},out[BLOCK*2];
 for(int block=0;block<64;block++)deck_append(e,input,BLOCK);
 e->head_ready=1;e->position=e->target=capture_position(e);
 e->mechanics.was_playing=1;e->mechanics.integral=.0003+.00005*request*MK2_OMEGA;
 uint64_t source=e->written;double minimum=1,minimum_phono=1;int limited=0;
 for(int block=0;block<RATE*40/BLOCK;block++){
  for(int n=0;n<BLOCK;n++){input[n*2]=(int16_t)(6000*sin(2*DJ_EQ_PI*311*(source+n)/RATE));input[n*2+1]=-input[n*2];}
  deck_append(e,input,BLOCK);source+=BLOCK;deck_render(e,out,BLOCK);
  if(block>100){minimum=fmin(minimum,e->gain);minimum_phono=fmin(minimum_phono,e->phono_gain);limited+=e->live_edge.limited;}
 }
 printf("state pitch %.6f actual %.6f clock %.6f lag %.3f ready %d enabled %d request %.6f\n",e->pitch,e->velocity,e->live_rate,e->written-e->position,e->capture_clock_ready,e->live_edge.enabled,e->live_edge.requested);
 printf("renderer %.6f guard %d: minimum gain %.6f phono %.6f, limited blocks %d\n",request,guard,minimum,minimum_phono,limited);
 if(guard){assert(minimum>.999 && minimum_phono>.999 && limited>100);}
 else assert(minimum<.1 && !limited);
 // The guard must not reshape a held stroke, even at the recording front.
 e->held=1;e->velocity=0;e->target=e->position;e->remaining=0;deck_render(e,out,BLOCK);assert(e->velocity==0 && !e->live_edge.limited);
 deck_close(e);
}
static Engine *file_fixture(int guard){
 Engine *e=deck_core_open(8192,1,1);assert(e);deck_set(e,42,guard);
 FileCache *c=deck_file_stage(8192,4096);assert(c);float raw[8192],groove[8192];
 for(int i=0;i<4096;i++)for(int ch=0;ch<2;ch++)raw[i*2+ch]=groove[i*2+ch]=(float)(.15*sin(2*DJ_EQ_PI*311*i/RATE));
 assert(deck_file_stage_publish(c,0,2048,raw,groove));
 assert(deck_file_stage_publish(c,2048,2048,raw+4096,groove+4096));assert(deck_file_adopt(e,c,1,1000,1));
 e->playing=1;e->pitch=.1;e->rpm=45;return e;
}
static void file_isolation(void){
 Engine *a=file_fixture(0),*b=file_fixture(1);int16_t input[BLOCK*2]={0},x[BLOCK*2],y[BLOCK*2];
 for(int block=0;block<500;block++){
  deck_append(a,input,BLOCK);deck_append(b,input,BLOCK);
  deck_render(a,x,BLOCK);deck_render(b,y,BLOCK);
  assert(!memcmp(x,y,sizeof(x)));assert(a->position==b->position && a->velocity==b->velocity);assert(!b->live_edge.limited);
 }
 deck_close(a);deck_close(b);
}
int main(void){
 gentle_onset();
 for(int q=128;q<=480;q=q==128?240:480){
  clocks(.9995,1.0009487126685472,q);clocks(1.0015,1.1,q);clocks(1,1.485,q);if(q==480)break;
 }
 renderer(1.0009487126685472,1);renderer(1.1,1);renderer(1.0009487126685472,0);file_isolation();
 puts("PASS: LIVE edge clocks, full-gain motor playback, requested-speed preservation, bypass, reverse and held exclusion");
}
