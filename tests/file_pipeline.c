/* SPDX-License-Identifier: MIT */
/* Synthetic worker/render harness; opens no audio, panel or touch devices. */
#include "../app/engine.c"
Engine *pipeline_open(void){
 if(!filters_prepare())return NULL;
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 pthread_mutex_init(&e->lock,NULL);e->capacity=131072;e->ring=calloc((size_t)e->capacity*2,sizeof(float));
 if(!e->ring){pthread_mutex_destroy(&e->lock);free(e);return NULL;}
 mechanics_init(&e->mechanics);e->mix=e->mix_current=e->level=e->cut=e->input_gain=e->monitor=e->live_level=1;
 e->rpm=100./3;e->playing=1;e->torque=1/.7;e->brake=1/.3;
 e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;return e;
}
int pipeline_playing(Engine *e){return e->playing;}
void pipeline_close(Engine *e){file_cache_free(&e->files);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
int pipeline_cached(Engine *e,uint64_t frame,float *out){
 pthread_mutex_lock(&e->lock);int ok=file_cache_contains(&e->files,frame,1);
 if(ok)for(int ch=0;ch<2;ch++){out[ch]=e->files.raw[(frame%e->files.capacity)*2+ch];out[ch+2]=e->files.groove[(frame%e->files.capacity)*2+ch];}
 pthread_mutex_unlock(&e->lock);return ok;
}
void pipeline_tick(Engine *e,int blocks){
 int16_t input[BLOCK*2],output[BLOCK*2];
 while(blocks--){
  pthread_mutex_lock(&e->lock);
  for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)input[i*2+ch]=(int16_t)(9000*sin((e->written+i)*(.043+ch*.017)));
  deck_append(e,input,BLOCK);deck_render(e,output,BLOCK);pthread_mutex_unlock(&e->lock);
 }
}
