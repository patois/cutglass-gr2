/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
#include <stdio.h>
static Engine *fixture(void){
 Engine *e=deck_core_open(RATE*8,0,0);assert(e);
 e->written=RATE*8;e->head_ready=1;e->position=e->target=RATE*3;
 deck_set(e,1,1);return e;
}
int main(void){
 assert(filters_prepare());int16_t out[BLOCK*2];
 {
  Engine *deck=fixture();
  pthread_mutex_lock(&deck->lock);
  assert(deck_panel_bits(deck)==2); // Reading lights never waits on the audio owner.
  pthread_mutex_unlock(&deck->lock);
  deck_set(deck,0,1);assert(deck_panel_bits(deck)==3);
  deck->written+=RATE*3; // Cue at the oldest retained sample.
  int16_t silent[2]={0};
  deck_append(deck,silent,1);assert(deck_panel_bits(deck)==1);
  deck_set(deck,0,0);assert(!deck_panel_bits(deck));
  deck->position=RATE*5;deck_set(deck,1,1);assert(deck_panel_bits(deck)==2);
  deck_set(deck,37,1);assert(!deck_panel_bits(deck));
  deck_close(deck);
 }
 for(int sign=-1;sign<=1;sign+=2){
  Engine *e=fixture();double cue=e->cue;e->playing=0;
  e->position=e->target=RATE*5;e->velocity=sign*6;
  e->mechanics.record_omega=e->velocity*MK2_OMEGA;e->mechanics.platter_omega=MK2_OMEGA;
  e->mechanics.was_playing=1;e->mechanics.braking=1;
  e->held=e->pending_release=e->curved_drag=1;e->remaining=500;e->release_velocity=sign*6;
  deck_set(e,15,1);
  assert(e->position==cue && e->cue_set && !e->held && !e->pending_release && !e->remaining && !e->curved_drag);
  for(int n=0;n<100;n++)deck_render(e,out,BLOCK);
  assert(e->position==cue && e->velocity==0 && !e->playing && e->cue==cue);
  deck_close(e);
 }
 Engine *e=fixture();double cue=e->cue;e->playing=e->mechanics.was_playing=1;
 e->mechanics.platter_omega=MK2_OMEGA;e->velocity=-8;e->mechanics.record_omega=-8*MK2_OMEGA;
 e->position=e->target=RATE*5;deck_set(e,15,1);
 for(int n=0;n<20;n++)deck_render(e,out,BLOCK);
 assert(e->playing && e->cue==cue && e->position>cue && e->position<cue+BLOCK*20*1.1 && fabs(e->velocity-1)<.05);
 e->cue_set=0;e->held=1;e->remaining=77;double before=e->position;deck_set(e,15,1);
 assert(e->position==before && e->held && e->remaining==77);
 deck_close(e);puts("PASS: cue recall cancels old scratch/release, stays exact while stopped, resumes motor speed while playing and ignores invalid cues");
}
