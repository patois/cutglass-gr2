/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*4;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;
 e->written=e->capacity;e->head_ready=e->held=1;e->position=e->target=RATE*2;
 e->level=.8;e->cut=e->input_gain=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 return e;
}
static void render(Engine *e,int count){int16_t block[BLOCK*2];while(count){int n=count>BLOCK?BLOCK:count;deck_render(e,block,n);count-=n;}}
int main(void){
 assert(filters_prepare());Engine *e=fixture();int16_t frame[2];
 const double pi=3.14159265358979323846;double measured=RATE*2,previous=0,max_jump=0;
 int event=1;const int points=80;
 // Source intervals remain 12 ms while delivery alternates by +/- 4 ms.
 for(int t=0;t<(points+8)*576;t++){
  if(event<=points && t==event*576+(event%2?192:-192)){
   double target=RATE*2+2000*sin(2*pi*4*event*576/RATE);
   double speed=2000*2*pi*4/RATE*cos(2*pi*4*event*576/RATE);
   deck_stream_drag(e,target-measured,.012,speed);measured=target;event++;
  }
  deck_render(e,frame,1);max_jump=fmax(max_jump,fabs(e->velocity-previous));previous=e->velocity;
 }
 assert(event==points+1);assert(fabs(e->position-measured)<1e-6);assert(fabs(e->velocity)<.00001);
 printf("Jittered source-time scratching: maximum one-sample speed step %.8f\n",max_jump);
 assert(max_jump<.04);
 // A long stationary gap must not retain an old moving tangent.
 double position=e->position;render(e,RATE/5);assert(e->position==position);
 deck_stream_drag(e,-480,.012,-1);deck_set(e,13,-1);
 for(int i=0;i<RATE*28/1000;i++)deck_render(e,frame,1);
 assert(!e->held);assert(fabs(e->position-(position-480))<1e-6);assert(e->velocity==-1);
 // Partial output writes append only delivered PCM, in order, even without a tap.
 for(int i=0;i<BLOCK;i++){e->rendered[i].left=i;e->rendered[i].right=-i;}
 output_diagnostics(e,0,37);output_diagnostics(e,37,BLOCK-37);
 int16_t history[HIST*2];deck_playback_history(e,history);
 for(int i=0;i<BLOCK;i++){assert(history[(HIST-BLOCK+i)*2]==i);assert(history[(HIST-BLOCK+i)*2+1]==-i);}
 // Forward play reaching the live limit waits for a reserve instead of
 // reopening the gain at every arriving capture block. It never jumps heads.
 clear_drag_queue(e);e->held=0;e->playing=1;e->remaining=0;e->position=e->written-64;
 e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;e->pitch=0;e->velocity=1;
 render(e,128);assert(e->live_blocked);position=e->position;
 int16_t input[BLOCK*2]={0};deck_append(e,input,BLOCK);render(e,128);
 assert(e->live_blocked && e->position==position && e->gain==0);
 for(int i=0;i<10;i++)deck_append(e,input,BLOCK);
 render(e,128);assert(!e->live_blocked);assert(fabs(e->position-position-128)<.01);
 // Peak-preserving scope bins retain a one-sample transient when zoomed out.
 memset(e->history,0,sizeof(e->history));memset(e->playback_history,0,sizeof(e->playback_history));
 e->hpos=e->playback_hpos=0;e->history[(HIST-7)*2]=23000;e->playback_history[(HIST-17)*2+1]=-17000;
 int16_t live_scope[480*4],vinyl_scope[480*4];deck_scopes(e,HIST,480,live_scope,vinyl_scope);
 assert(live_scope[479*4+1]==23000);assert(vinyl_scope[479*4+2]==-17000);
 assert(live_scope[479*4]==0);assert(vinyl_scope[479*4+3]==0);
 BeatFeatures beats={0};for(int i=0;i<BEAT_HOP*500;i++)beat_sample(&beats,(i%24000<480)?.5:0,0);
 assert(beats.ticks==500);assert(beats.onset[50]>.5);assert(beats.onset[51]==0);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: jittered trajectories, exact final anchor, stationary hold, signed release, delivered-output scope, live rebuffer");
}
