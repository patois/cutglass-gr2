/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(int capacity){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=capacity;e->ring=calloc((size_t)capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->level=.8;e->cut=1;e->input_gain=1;return e;
}
static void append(Engine *e,int frames){
 int16_t block[BLOCK*2];
 while(frames){int n=frames>BLOCK?BLOCK:frames;
  for(int i=0;i<n;i++)block[2*i]=block[2*i+1]=(int16_t)(sin((e->written+i)*.1)*12000);
  deck_append(e,block,n);frames-=n;
 }
}
static void destroy(Engine *e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
int main(void){
 assert(filters_prepare());
 Engine *e=fixture(RATE*40);append(e,RATE*20);e->position=e->target=RATE*10;e->head_ready=1;
 int16_t block[256];deck_set(e,0,1);
 for(int i=0;i<262;i++){deck_render(e,block,128);}
 assert(e->velocity>.998 && e->velocity<=1);
 deck_set(e,2,.08);for(int i=0;i<50;i++){deck_render(e,block,128);}assert(fabs(e->velocity-1.08)<1e-8);
 deck_set(e,10,1);double initial=e->position;uint64_t before=e->written;
 for(int i=0;i<100;i++){append(e,128);deck_render(e,block,128);}
 assert(e->position==initial);assert(e->written==before+12800);for(int i=0;i<256;i++)assert(block[i]==0);
 deck_set(e,11,-2400);for(int i=0;i<3;i++){deck_render(e,block,128);}assert(fabs(e->position-(initial-2400))<1e-7);
 deck_render(e,block,128);assert(e->velocity==0);
 double release=e->position;deck_set(e,13,-2);deck_render(e,block,128);assert(e->velocity< -1.99);assert(e->position<release);assert(!e->held);
 for(int i=0;i<1000;i++){append(e,128);deck_render(e,block,128);}assert(fabs(e->velocity-1.08)<1e-8);
 deck_set(e,0,0);for(int i=0;i<200;i++){deck_render(e,block,128);}assert(e->velocity==0);
 deck_set(e,3,45);deck_set(e,0,1);for(int i=0;i<500;i++){append(e,128);deck_render(e,block,128);}assert(fabs(e->velocity-1.458)<1e-8);
 deck_set(e,10,1);initial=e->position;deck_set(e,11,1000);deck_set(e,13,3);
 for(int i=0;i<3;i++){deck_render(e,block,128);}assert(fabs(e->position-(initial+1000))<1e-7);assert(e->velocity==3);assert(!e->held);
 // Source intervals set ramp duration without changing the geometric distance.
 deck_set(e,10,1);initial=e->position;deck_drag(e,480,.01);
 for(int i=0;i<3;i++){deck_render(e,block,128);}deck_render(e,block,96);
 assert(fabs(e->position-(initial+480))<1e-7);assert(fabs(e->velocity-1)<1e-8);
 deck_drag(e,-480,.02);
 for(int i=0;i<7;i++){deck_render(e,block,128);}deck_render(e,block,64);
 assert(fabs(e->position-initial)<1e-7);assert(fabs(e->velocity+.5)<1e-8);
 deck_set(e,13,0);
 before=e->written;initial=e->position;deck_set(e,1,1);assert(e->written==before);assert(e->cue==initial);
 deck_set(e,14,1);assert(e->position==(double)e->written-LIVE_DELAY);deck_set(e,15,1);assert(e->position==initial);
 // Beyond the filter range, fade audio while preserving hand displacement.
 deck_set(e,10,1);initial=e->position;e->gain=.8;e->last_filtered[0]=e->last_filtered[1]=.2f;
 deck_drag(e,9600,.002);deck_render(e,block,64);
 assert(fabs(e->position-(initial+6400))<1e-7);assert(e->gain==0);
 for(int i=1;i<64;i++){assert(block[i*2]>=0);assert(block[i*2]<=block[(i-1)*2]);}
 assert(block[126]==0);
 destroy(e);
 // The cyclic write index wraps while the absolute heads keep their epochs.
 e=fixture(4096);append(e,4096);e->head_ready=1;e->position=100;e->target=100;deck_set(e,10,1);
 append(e,4096);assert(e->written==8192);assert(oldest(e)==4096);deck_render(e,block,128);
 assert(e->position==4096);assert(e->boundary==1);
 e->velocity=1;deck_set(e,10,0);deck_set(e,14,1);initial=e->position;append(e,128);deck_render(e,block,128);assert(e->position==initial);
 // Export reads the latest valid chronological window across ring wrap.
 int16_t copy[4096*2];assert(deck_snapshot(e,copy,4096)==4096);
 uint64_t start=e->written-4096;
 for(int i=0;i<4096;i++)assert(abs(copy[2*i]-(int16_t)(sin((start+i)*.1)*12000))<=1);
 // Future audio is never read, and a reverse motion can leave the live edge.
 e->position=e->written+1000;deck_render(e,block,128);assert(e->position<=e->written-2);assert(e->boundary==2);
 deck_set(e,10,1);deck_set(e,11,-100);for(int i=0;i<3;i++){deck_render(e,block,128);}assert(e->position<e->written-50);
 destroy(e);puts("PASS: continuous capture, independent heads, scratch/release, motor, ring wrap, limits, cue, chronological export");
}
