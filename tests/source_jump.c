/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void append(DeckSession *s,int input,int blocks){
 int16_t data[BLOCK*2];for(int i=0;i<BLOCK*2;i++)data[i]=input==DECK_INPUT_ANALOG?2000:9000;
 for(int n=0;n<blocks;n++)assert(session_core_append(s,input,data,BLOCK));
}
static void render(DeckSession *s){int16_t output[2];assert(session_core_render(s,output,1)==1);}
int main(void){
 DeckSession *s=session_core_open(65536);assert(s);Engine *e=s->deck[0];
 append(s,DECK_INPUT_ANALOG,300);append(s,DECK_INPUT_USB,300);
 e->playing=0;e->head_ready=1;e->position=e->target=10000;
 assert(session_core_capture(s,0,DECK_INPUT_USB));append(s,DECK_INPUT_USB,12);render(s);
 assert(e->position==10000 && !e->source_jump_pending);
 assert(session_core_capture_flags(s,0,DECK_INPUT_ANALOG,1));render(s);assert(e->position==10000);
 append(s,DECK_INPUT_ANALOG,8);render(s);assert(e->position==10000 && e->source_jump_pending);
 append(s,DECK_INPUT_ANALOG,2);double expected=capture_position(e);render(s);
 assert(e->position==expected && e->target==expected && !e->source_jump_pending);
 assert(e->ring[(uint64_t)e->position%e->capacity*2]==2000./32768);
 // The held owner retains its source position until its final release.
 deck_set(e,10,1);double held=e->position;assert(session_core_capture_flags(s,0,DECK_INPUT_USB,1));
 append(s,DECK_INPUT_USB,12);render(s);assert(e->position==held && e->source_jump_pending && e->held);
 deck_set(e,10,0);expected=capture_position(e);render(s);assert(e->position==expected && !e->source_jump_pending);
 // Disabling the preference can cancel a delayed request; a rejected
 // reciprocal route cannot move the head or replace its pending state.
 assert(session_core_capture_flags(s,0,DECK_INPUT_ANALOG,1));deck_set(e,26,0);
 append(s,DECK_INPUT_ANALOG,12);expected=e->position;render(s);assert(e->position==expected);
 assert(session_core_capture_flags(s,0,DECK_INPUT_OTHER,1));uint64_t epoch=e->source_jump_epoch;
 assert(!session_core_capture_flags(s,1,DECK_INPUT_OTHER,1));assert(e->source_jump_epoch==epoch && e->source_jump_pending);
 assert(session_core_capture_flags(s,0,DECK_INPUT_USB,0));assert(!e->source_jump_pending);
 // FILE keeps its playhead and cue context. Only the saved LIVE bookmark
 // is updated, and the next explicit mode return restores that bookmark.
 FileCache *cache=deck_file_stage(8192,4096);assert(cache);
 float raw[4096]={0},groove[4096]={0};assert(deck_file_stage_publish(cache,0,2048,raw,groove));
 assert(deck_file_adopt(e,cache,1,1000,1));held=e->position;
 assert(session_core_capture_flags(s,0,DECK_INPUT_ANALOG,1));append(s,DECK_INPUT_ANALOG,12);expected=capture_position(e);render(s);
 assert(e->file_mode && e->position==held && e->source_position[0]==expected && !e->source_jump_pending);
 assert(deck_file_mode(e,0));assert(e->position==expected);
 e->position=e->target=10000;deck_set(e,27,1);render(s);assert(e->position==capture_position(e));
 session_core_close(s);
 puts("PASS: opt-in source-to-live jump waits for fresh reconstruction support, preserves default position and held ownership, supports cancellation, rejects unsafe routes and preserves FILE playback while updating its LIVE bookmark");
}
