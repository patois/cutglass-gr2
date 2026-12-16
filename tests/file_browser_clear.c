/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 assert(filters_prepare());Engine *e=deck_core_open(RATE*8,0,0);assert(e);
 int16_t input[BLOCK*2]={0},out[BLOCK*2];deck_append(e,input,BLOCK);uint64_t captured=e->written;
 FileCache *stage=deck_file_stage(8192,4096);assert(stage);float raw[8192]={0};
 for(int n=0;n<4096;n++)raw[2*n]=raw[2*n+1]=.1f;
 for(int n=0;n<4096;n+=1024)assert(deck_file_stage_publish(stage,n,1024,raw+2*n,raw+2*n));
 assert(deck_file_adopt(e,stage,1,100,1));uint64_t epoch=e->file_epoch;
 deck_set(e,10,1);assert(!deck_file_clear(e) && e->files.total==4096);deck_set(e,10,0);
 int playing=e->playing;assert(deck_file_clear(e));assert(e->file_mode && !e->files.total && !e->files.capacity && e->file_epoch>epoch && e->written==captured && e->playing==playing);
 deck_render(e,out,BLOCK);for(int n=0;n<BLOCK*2;n++)assert(out[n]==0);
 assert(!deck_file_publish(e,epoch,0,1024,raw,raw));assert(deck_file_clear(e));
 assert(deck_file_mode(e,0));deck_close(e);
 puts("PASS empty FILE stays silent, stale publication rejected, held clear rejected, LIVE history and transport preserved");
}
