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
 float *original=calloc(RATE*8*2,sizeof(float));assert(original);
 for(int frame=0;frame<RATE*8;frame++){
  int phase=frame%24000;float sample=phase<600?.5f*(float)sin(2*M_PI*100*phase/RATE):0;
  original[frame*2]=original[frame*2+1]=sample;
 }
 double source_confidence=0,source_bpm=deck_pcm_tempo(original,RATE*8,&source_confidence);
 assert(fabs(source_bpm-120)<1 && source_confidence>.32);
 original[0]=NAN;assert(deck_pcm_tempo(original,RATE*8,&source_confidence)==0 && source_confidence==0);
 free(original);
 float features[TEMPO_HISTORY];
 for(int stream=0;stream<2;stream++){
  int count=deck_beat_features(e,stream,features,TEMPO_HISTORY);assert(count>=800);
  for(int i=0;i<count;i++)printf("%.8f%c",features[i],i==count-1?'\n':' ');
  double confidence,bpm=deck_tempo(e,stream,&confidence);printf("%.9f %.9f\n",bpm,confidence);
 }
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
