/* SPDX-License-Identifier: MIT
 * Prepared FILE handoffs use synthetic program data; no devices are opened. */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);
 e->capacity=RATE;e->ring=calloc(RATE*2,sizeof(float));assert(e->ring);
 mechanics_init(&e->mechanics);e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 e->mechanics.was_playing=1;e->rpm=100./3;e->playing=e->head_ready=e->file_mode=1;e->torque=1/.7;e->brake=1/.3;
 e->mix=e->mix_current=e->level=e->cut=1;
 assert(file_cache_init(&e->files,8192));file_cache_reset(&e->files,++e->file_epoch,16000,0);
 e->files.end=8192;e->position=e->target=1000;e->velocity=1;return e;
}
static FileCache *stage(void){
 FileCache *s=deck_file_stage(8192,16000);assert(s);
 assert(deck_file_stage_window(s,4000));s->end=10000;
 for(int i=0;i<8192*2;i++)s->raw[i]=s->groove[i]=.02f;
 return s;
}
static void dispose(Engine *e){
 deck_file_discard(deck_file_queue_request(e,0,0));deck_file_discard(deck_file_queue_retired(e));
 file_cache_free(&e->files);free(e->ring);free(e->transition_snapshot);free(e->transitions);
 pthread_mutex_destroy(&e->lock);free(e);
}
int main(void){
 assert(filters_prepare());Engine *e=fixture();int16_t audio[2];
 assert(!deck_file_queue_request(e,1200,1));FileCache *s=stage();
 assert(!deck_file_queue_arm(e,s,5000,2,e->files.epoch,0));
 assert(!deck_file_queue_arm(e,s,5000,1,e->files.epoch+1,0));
 deck_set(e,1,1);assert(deck_panel_bits(e)==3);e->source_cue_set[1]=1;assert(deck_file_queue_arm(e,s,5000,1,e->files.epoch,1));
 uint64_t epoch=e->files.epoch;float *old=e->files.raw;
 int ticks=0;
 while(e->position<1200){deck_render(e,audio,1);assert(e->files.raw==old);assert(++ticks<205);}
 deck_render(e,audio,1);
 assert(e->file_queue_consumed==1 && !e->file_queue_id && e->files.epoch>epoch);
 assert(!e->cue_set && !e->source_cue_set[1]);assert(deck_panel_bits(e)==1);
 assert(e->files.raw!=old && e->position>5000 && e->position<=5001.01 && e->playing);
 FileCache *retired=deck_file_queue_retired(e);assert(retired && retired->raw==old);
 deck_file_discard(retired);assert(!deck_file_queue_retired(e));dispose(e);
 /* Late preparation must hold at the boundary, with no decode or seek. */
 e=fixture();deck_file_queue_request(e,1002,3);
 for(int i=0;i<40;i++)deck_render(e,audio,1);
 assert(e->file_queue_wait && e->position>=1002 && e->position<1003 && e->velocity==0);
 assert(deck_file_queue_arm(e,stage(),5000,3,e->files.epoch,0));deck_render(e,audio,1);
 assert(e->file_queue_consumed==3 && !e->file_queue_wait && e->position>=5000);dispose(e);
 /* Stopped, held and reverse-moving records never consume the queue. */
 e=fixture();deck_file_queue_request(e,900,4);s=stage();assert(deck_file_queue_arm(e,s,5000,4,e->files.epoch,0));
 e->playing=0;file_queue_tick(e);assert(e->file_queue_id==4);
 e->playing=1;e->held=1;file_queue_tick(e);assert(e->file_queue_id==4);
 e->held=0;e->velocity=-1;file_queue_tick(e);assert(e->file_queue_id==4);
 /* Replacement/cancellation returns exactly one pending owner. */
 assert(deck_file_queue_request(e,1100,5)==s);deck_file_discard(s);
 s=stage();assert(deck_file_queue_arm(e,s,5000,5,e->files.epoch,0));
 assert(deck_file_seek(e,100));assert(!e->file_queue_id);
 assert(deck_file_queue_retired(e)==s);deck_file_discard(s);assert(!deck_file_queue_retired(e));
 dispose(e);puts("FILE queue: exact boundary, prepared cache exchange, late hold, transport/hand safety, epoch rejection and ownership cancellation passed");
}
