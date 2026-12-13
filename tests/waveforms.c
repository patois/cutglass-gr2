/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);
 e->capacity=2048;e->written=4096;e->position=3072.25;e->ring=calloc(4096,sizeof(float));assert(e->ring);
 for(int frame=2048;frame<4096;frame++){
  e->ring[(frame%2048)*2]=(frame-2048)*.0001f;
  e->ring[(frame%2048)*2+1]=-(frame-2048)*.0001f;
 }
 int16_t live[4096],vinyl[4096],previous[4096],live_before[4096];WaveInfo info;
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.live_head==4095 && info.vinyl_head==3072.25 && info.oldest==2048);
 assert(deck_wave_info_size()==sizeof(WaveInfo) && !info.cue_valid && !info.file_mode);
 e->head_ready=1;deck_set(e,1,1);
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.cue_valid && info.cue_position==3072.25);
 assert(vinyl[128*4]>3300 && vinyl[128*4]<3400);
 // The capture head stays fixed while scratch position changes. The source
 // waveform translates by exactly the same distance beneath its center marker.
 memcpy(previous,vinyl,sizeof(previous));memcpy(live_before,live,sizeof(live_before));e->position-=64;
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.cue_valid && info.cue_position==3072.25 && info.vinyl_head==3008.25);
 assert(vinyl[128*4]==previous[64*4]);assert(!memcmp(live,live_before,256*4*sizeof(int16_t)));assert(live[130*4]>0);
 memcpy(previous,vinyl,sizeof(previous));
 assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!memcmp(previous,vinyl,256*4*sizeof(int16_t)));
 // Missing history and unrecorded future are zero-filled, including fractional
 // windows at maximum zoom and cyclic source seams.
 e->position=2048.9;assert(deck_waveforms(e,128,480,live,vinyl,&info));
 assert(vinyl[10*4]==0 && vinyl[350*4]>0);
 assert(deck_waveforms(e,HIST,480,live,vinyl,&info));assert(vinyl[0]==0 && vinyl[479*4]==0);
 assert(deck_waveforms(e,128,992,NULL,vinyl,&info));
 // Omitting an undisplayed live stream must preserve the complete vinyl
 // result, including fractional positions and windows spanning missing data.
 for(int frames=128;frames<=HIST;frames*=2)for(int columns=60;columns<=992;columns+=233){
  assert(deck_waveforms(e,frames,columns,live,vinyl,&info));memcpy(previous,vinyl,columns*4*sizeof(int16_t));
  e->wave_snapshot[0][0]=.12345f;
  assert(deck_waveforms(e,frames,columns,NULL,vinyl,&info));
  assert(!memcmp(previous,vinyl,columns*4*sizeof(int16_t)) && e->wave_snapshot[0][0]==.12345f);
 }
 assert(!deck_waveforms(e,HIST+1,480,live,vinyl,&info));
 e->cue=oldest(e);assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(info.cue_valid);
 e->written++;assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!info.cue_valid);
 e->cue=e->position;deck_set(e,37,1);assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!info.cue_valid);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: centered source waveforms, stationary hold, signed scrolling, capture independence, wrap, missing history and fractional zoom");
}
