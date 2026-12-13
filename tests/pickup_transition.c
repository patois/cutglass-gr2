/* SPDX-License-Identifier: MIT
 * Compare the complete shared renderer with the original reconstruction and
 * with the dual-ring optimization, including model changes/reversals. */
#define _GNU_SOURCE
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <assert.h>
#define filter_stereo_dual optimized_dual
#include "../app/resampler.h"
#undef filter_stereo_dual
static int reference_path;
static unsigned optimized_hits;
#if defined(__aarch64__)
static int filter_stereo_dual(const float *raw,const float *groove,int capacity,
 uint64_t first,uint64_t last,double position,double velocity,float out[2],float encoded[2]){
 if(reference_path)return 0;
 int result=optimized_dual(raw,groove,capacity,first,last,position,velocity,out,encoded);
 optimized_hits+=result;return result;
}
#endif
#include "../app/engine.c"
int main(void){
 const int capacity=RATE*16;DeckSession *session[2]={session_core_open(capacity),session_core_open(capacity)};
 assert(session[0] && session[1]);int16_t input[BLOCK*2],pcm[2][BLOCK*2];uint32_t seed=1234567;
 for(int source=0;source<2;source++)for(int n=0;n<capacity;n+=BLOCK){
  for(int j=0;j<BLOCK;j++)for(int ch=0;ch<2;ch++){
   seed=1664525*seed+1013904223;double noise=(seed>>8)/8388607.5-1;
   input[j*2+ch]=(int16_t)lrint(32767*(.015*sin((n+j)*(.013+source*.004+ch*.003))+.003*noise));
  }
  for(int version=0;version<2;version++)assert(session_core_append(session[version],source,input,BLOCK));
 }
 for(int version=0;version<2;version++){
  session_core_mix(session[version],.5,0,1);session[version]->mix_current=.5;
  for(int deck=0;deck<2;deck++){
   Engine *e=session[version]->deck[deck];e->head_ready=e->held=1;e->gain=e->cut=e->level=1;
  }
 }
 const double rates[]={.5,1,3.83,11.73,31.71,63.83};double squared=0;unsigned samples=0,changed=0;int maximum=0;
 for(unsigned rate=0;rate<sizeof(rates)/sizeof(rates[0]);rate++)for(int sign=-1;sign<=1;sign+=2){
  for(int version=0;version<2;version++)for(int deck=0;deck<2;deck++)session[version]->deck[deck]->position=capacity/2.;
  for(int block=0;block<32;block++){
   for(int version=0;version<2;version++){
    reference_path=version==0;
    for(int deck=0;deck<2;deck++){
     Engine *e=session[version]->deck[deck];double speed=rates[rate]*sign*(deck?-1:1);
     if(block%8==0)deck_set(e,20,(block/8)%2);
     e->target=e->position+speed*BLOCK;e->remaining=BLOCK;
    }
    assert(session_core_render(session[version],pcm[version],BLOCK)==BLOCK);
    assert(session_core_commit(session[version],0,BLOCK)==BLOCK);
   }
   for(int i=0;i<BLOCK*2;i++){
    int difference=abs(pcm[0][i]-pcm[1][i]);if(difference>maximum)maximum=difference;
    squared+=(double)difference*difference;samples++;changed+=difference!=0;assert(difference<=2);
   }
   for(int deck=0;deck<2;deck++){
    Engine *a=session[0]->deck[deck],*b=session[1]->deck[deck];
    assert(a->position==b->position && a->velocity==b->velocity && a->target==b->target);
    assert(a->gain==b->gain && a->phono_wet==b->phono_wet && a->phono_gain==b->phono_gain);
    assert(a->remaining==b->remaining && a->boundary==b->boundary && !a->boundary);
   }
  }
 }
 double rms=sqrt(squared/samples);assert(rms<.25);
 #if defined(__aarch64__)
 assert(optimized_hits>20000 && changed>0);
 #endif
 printf("PASS: pickup switches/signed dual motion through shared output; optimized calls %u; changed %u/%u PCM samples; max %d LSB, RMS %.6f LSB; exact transport/gain/model state\n",optimized_hits,changed,samples,maximum,rms);
 for(int version=0;version<2;version++)session_core_close(session[version]);
 return 0;
}
