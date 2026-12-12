/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 assert(filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);
 e->capacity=RATE*16;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;
 e->input_gain=1;e->level=.8;e->cut=1;e->torque=1/.7;e->brake=1/.3;
 int16_t block[BLOCK*2];
 for(int frame=0;frame<RATE*14;frame+=BLOCK){
  for(int i=0;i<BLOCK;i++){
   int phase=(frame+i)%32000;
   double value=.7*exp(-phase/1000.)*sin((frame+i)*2*3.14159265358979323846*180/RATE);
   block[2*i]=block[2*i+1]=(int16_t)lrint(value*32767);
  }
  deck_append(e,block,BLOCK);
 }
 e->head_ready=e->playing=1;e->position=e->target=RATE*2;e->rpm=45;e->velocity=1.35;
 e->mechanics.platter_omega=e->mechanics.record_omega=1.35*MK2_OMEGA;
 for(int frame=0;frame<RATE*8;frame+=BLOCK){deck_render(e,block,BLOCK);output_diagnostics(e,0,BLOCK);}
 float features[800];
 for(int stream=0;stream<2;stream++){
  assert(deck_beat_features(e,stream,features,800)==800);
  for(int i=0;i<800;i++)printf("%.8f%c",features[i],i==799?'\n':' ');
  double confidence,bpm=deck_tempo(e,stream,&confidence);printf("%.9f %.9f\n",bpm,confidence);
 }
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
