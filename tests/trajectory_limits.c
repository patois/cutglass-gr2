/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;
 e->written=e->capacity;e->head_ready=1;e->position=e->target=RATE*4;
 e->level=e->cut=e->input_gain=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 return e;
}
int main(void){
 assert(filters_prepare());Engine *e=fixture();int16_t block[BLOCK*2];
 e->position=e->written-64;e->velocity=1;e->playing=1;
 e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;
 double start=e->position,rotation=e->rotation;
 deck_render(e,block,BLOCK);assert(e->live_blocked);
 assert(fabs((e->rotation-rotation)*RATE*1.8-(e->position-start))<1e-6);
 start=e->position;rotation=e->rotation;deck_render(e,block,BLOCK);
 assert(e->position==start && e->rotation==rotation && e->motor_velocity>.99);
 deck_set(e,14,1);e->position=e->target=RATE*4;deck_set(e,10,1);
 start=e->position;
 // A burst of delayed source events must not create seconds of hidden motion.
 for(int i=0;i<1000;i++)deck_stream_drag(e,1,.01,1);
 for(int i=0;i<RATE*.16/BLOCK;i++)deck_render(e,block,BLOCK);
 assert(!e->drag_count && e->remaining<=0 && !e->drag_wait);
 assert(fabs(e->position-(start+1000))<1e-6);
 assert(fabs(e->velocity)<.001);
 // At a high scratch rate, fading must begin early enough for both the
 // resampling kernel's source support and a short output-time gain ramp.
 deck_set(e,10,0);e->position=e->written-3002;e->gain=1;e->velocity=64;
 e->mechanics.platter_omega=e->mechanics.record_omega=64*MK2_OMEGA;
 deck_render(e,block,1);assert(e->gain<1);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: boundary/graphic phase agreement, powered platter independence, bounded delayed-input recovery, high-speed edge fade");
}
