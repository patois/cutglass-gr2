/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void input(Engine *e,int frames){
 int16_t block[BLOCK*2];
 while(frames){int n=frames>BLOCK?BLOCK:frames;
  for(int i=0;i<n;i++)block[2*i]=block[2*i+1]=(int16_t)(sin((e->written+i)*.093)*9000);
  deck_append(e,block,n);frames-=n;
 }
}
static void advance(Engine *a,Engine *b,int blocks){
 float samples[BLOCK*2];
 for(int n=0;n<blocks;n++)for(int i=0;i<2;i++){
  Engine *e=i?b:a;input(e,BLOCK);deck_render_stem(e,samples,BLOCK);
  for(int k=0;k<BLOCK*2;k++)assert(isfinite(samples[k]));
 }
}
int main(void){
 Engine *a=deck_core_open(RATE*20,1,0),*b=deck_core_open(RATE*20,1,0);assert(a && b);
 for(int i=0;i<2;i++){
  Engine *e=i?b:a;input(e,RATE*8);e->position=e->target=RATE*4;e->head_ready=1;
 }
 advance(a,b,750);assert(fabs(a->velocity-1)<.01);
 uint64_t captured=a->written;double head=a->position;
 deck_set(a,28,1);advance(a,b,750);
 Status status;deck_status(a,&status,NULL);
 assert(status.nudge_pressure>.99 && status.nudge_load>0);
 assert(a->velocity>.60 && a->velocity<.78);assert(fabs(b->velocity-1)<.001);
 assert(a->position>head && a->position<b->position);
 assert(a->written==captured+750*BLOCK && a->written==b->written);
 // Braking must not turn a simultaneous scratch hold into moving playback.
 deck_set(a,10,1);head=a->position;advance(a,b,25);assert(a->position==head);
 deck_set(a,13,-1);advance(a,b,1);assert(a->velocity<-.95);
 // Independent second deck brake and smooth first-deck recovery.
 deck_set(a,28,0);deck_set(b,28,1);advance(a,b,1125);
 assert(fabs(a->velocity-1)<.005 && a->mechanics.nudge_pressure==0);
 assert(b->velocity>.60 && b->velocity<.68);
 deck_set(b,28,0);advance(a,b,1125);assert(fabs(b->velocity-1)<.005);
 assert(a->written==b->written && !a->held && !b->held);
 deck_close(a);deck_close(b);
 puts("PASS: native per-deck corner load, continuous recording/source travel, independent hold/release and recovery");
}
