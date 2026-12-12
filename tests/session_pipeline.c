/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
void session_fixture_tick(SessionIO *s,int blocks){
 int16_t input[2][BLOCK*2],out[BLOCK*2];
 for(int n=0;n<blocks;n++){
  uint64_t epoch=s->core->rendered;
  for(int d=0;d<2;d++)for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)input[d][i*2+ch]=(int16_t)(10000*sin((epoch+i)*(.043+d*.031+ch*.017)));
  for(int d=0;d<2;d++)session_core_append(s->core,d,input[d],BLOCK);
  session_core_render(s->core,out,BLOCK);session_core_commit(s->core,0,BLOCK);
 }
}
int session_fixture_cached(Engine *e,uint64_t frame,float *values){
 pthread_mutex_lock(&e->lock);int ok=file_cache_contains(&e->files,frame,1);
 if(ok)for(int ch=0;ch<2;ch++)values[ch]=e->files.raw[(frame%(uint64_t)e->files.capacity)*2+ch];
 pthread_mutex_unlock(&e->lock);return ok;
}
