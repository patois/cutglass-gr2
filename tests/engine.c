/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->sample=calloc(CAP*2,2);assert(e->sample);
 pthread_mutex_init(&e->lock,NULL);e->length=RATE*2;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->level=.8;e->cut=1;
 for(int i=0;i<e->length;i++)e->sample[i*2]=e->sample[i*2+1]=(int16_t)(sin(i*.1)*12000);
 int16_t block[256];deck_set(e,0,1);
 for(int i=0;i<262;i++){deck_render(e,block,128);}
 assert(e->velocity>.998 && e->velocity<=1); // 0.7 second pull-up
 deck_set(e,2,.08);for(int i=0;i<50;i++){deck_render(e,block,128);}assert(fabs(e->velocity-1.08)<1e-8);
 deck_set(e,10,1);double initial=e->position;deck_render(e,block,128);assert(e->position==initial);deck_render(e,block,128);for(int i=0;i<256;i++)assert(block[i]==0);
 deck_set(e,11,-2400);for(int i=0;i<3;i++){deck_render(e,block,128);}assert(fabs(e->position-(initial-2400))<1e-7);
 deck_render(e,block,128);assert(e->velocity==0);
 deck_set(e,10,0);deck_render(e,block,128);assert(e->velocity>0 && e->velocity<.01);
 deck_set(e,0,0);for(int i=0;i<200;i++){deck_render(e,block,128);}assert(e->velocity==0);
 deck_set(e,3,45);deck_set(e,0,1);for(int i=0;i<500;i++){deck_render(e,block,128);}assert(fabs(e->velocity-1.458)<1e-8);
 deck_set(e,10,1);deck_set(e,13,-2);deck_render(e,block,128);assert(e->velocity< -1.99);assert(!e->held);
 for(int i=0;i<1500;i++){deck_render(e,block,128);}assert(fabs(e->velocity-1.458)<1e-8);
 deck_set(e,10,1);deck_set(e,13,3);deck_render(e,block,128);assert(e->velocity>2.99);
 e->position=e->length-2;e->velocity=1.458;deck_render(e,block,128);assert(e->position>=0 && e->position<e->length);
 free(e->sample);pthread_mutex_destroy(&e->lock);free(e);puts("PASS: motor, pitch, hold, reverse displacement, release torque, brake, 45 RPM, loop wrap");
}
