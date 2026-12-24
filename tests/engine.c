/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(int capacity){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=capacity;e->ring=calloc((size_t)capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->level=.8;e->cut=1;e->input_gain=1;return e;
}
static void append(Engine *e,int frames){
 int16_t block[BLOCK*2];
 while(frames){int n=frames>BLOCK?BLOCK:frames;
  for(int i=0;i<n;i++)block[2*i]=block[2*i+1]=(int16_t)(sin((e->written+i)*.1)*12000);
  deck_append(e,block,n);frames-=n;
 }
}
static void destroy(Engine *e){free(e->diagnostics);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
int main(void){
 assert(filters_prepare());
 Engine *e=fixture(RATE*40);append(e,RATE*20);e->position=e->target=RATE*10;e->head_ready=1;
 int16_t block[256];deck_set(e,0,1);
 for(int i=0;i<262;i++){deck_render(e,block,128);}
 assert(e->velocity>.98 && e->velocity<1.01);
 double neutral=e->velocity;
 deck_set(e,43,.02);
 for(int i=0;i<60;i++)deck_render(e,block,128);
 assert(e->velocity>neutral+.01 && !e->bend_frames && e->pitch==0);
 for(int i=0;i<120;i++)deck_render(e,block,128);
 assert(fabs(e->velocity-1)<.002);
 deck_set(e,43,-.02);
 for(int i=0;i<60;i++)deck_render(e,block,128);
 assert(e->velocity<.99 && !e->bend_frames && e->pitch==0);
 for(int i=0;i<120;i++)deck_render(e,block,128);
 assert(fabs(e->velocity-1)<.002);
 deck_set(e,2,.1);assert(e->pitch==.1);deck_set(e,2,-.1);assert(e->pitch==-.1);
 deck_set(e,2,.5);assert(e->pitch==.1);deck_set(e,2,-.5);assert(e->pitch==-.1);
 deck_set(e,2,.08);for(int i=0;i<50;i++){deck_render(e,block,128);}assert(fabs(e->velocity-1.08)<.01);
 deck_set(e,10,1);double initial=e->position;uint64_t before=e->written;
 for(int i=0;i<100;i++){append(e,128);deck_render(e,block,128);}
 assert(e->position==initial);assert(e->written==before+12800);for(int i=0;i<256;i++)assert(block[i]==0);
 deck_set(e,11,-2400);for(int i=0;i<3;i++){deck_render(e,block,128);}assert(fabs(e->position-(initial-2400))<1e-7);
 deck_render(e,block,128);assert(e->velocity==0);
 double release=e->position;deck_set(e,13,-2);deck_render(e,block,128);assert(e->velocity< -1.98);assert(e->position<release);assert(!e->held);
 for(int i=0;i<1000;i++){append(e,128);deck_render(e,block,128);}assert(fabs(e->velocity-1.08)<.01);
 deck_set(e,0,0);for(int i=0;i<200;i++){deck_render(e,block,128);}assert(e->velocity==0);
 deck_set(e,3,45);deck_set(e,0,1);for(int i=0;i<500;i++){append(e,128);deck_render(e,block,128);}assert(fabs(e->velocity-1.458)<.01);
 deck_set(e,10,1);initial=e->position;deck_set(e,11,1000);deck_set(e,13,3);
 for(int i=0;i<3;i++){deck_render(e,block,128);}assert(fabs(e->position-(initial+1000))<1e-7);assert(e->velocity==3);assert(!e->held);
 // Source intervals set ramp duration without changing the geometric distance.
 deck_set(e,10,1);initial=e->position;deck_drag(e,480,.01,1);
 for(int i=0;i<3;i++){deck_render(e,block,128);}deck_render(e,block,96);
 assert(fabs(e->position-(initial+480))<1e-7);assert(fabs(e->velocity-1)<.01);
 deck_drag(e,-480,.02,-.5);
 for(int i=0;i<7;i++){deck_render(e,block,128);}deck_render(e,block,64);
 assert(fabs(e->position-initial)<1e-7);assert(fabs(e->velocity+.5)<.01);
 deck_set(e,13,0);
 before=e->written;initial=e->position;deck_set(e,1,1);assert(e->written==before);assert(e->cue==initial);
 deck_set(e,14,1);assert(e->position==live_position(e));deck_set(e,15,1);assert(e->position==initial);
 // Beyond the filter range, fade audio while preserving hand displacement.
 deck_set(e,10,1);initial=e->position;e->gain=.8;e->last_filtered[0]=e->last_filtered[1]=.2f;
 deck_drag(e,9600,.002,100);deck_render(e,block,96);
 assert(fabs(e->position-(initial+9600))<1e-7);assert(e->gain==0);
 assert(block[190]==0);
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
 // The input action latches the end before a background export starts.
 // Include a ring seam within a block and fresh capture after the action.
 append(e,17);uint64_t saved=deck_snapshot_end(e);append(e,257);
 assert(deck_snapshot_at(e,copy,1023,saved)==1023);
 for(int i=0;i<1023;i++)assert(abs(copy[2*i]-(int16_t)(sin((saved-1023+i)*.1)*12000))<=1);
 assert(deck_snapshot_at(e,copy,4096,saved)==-2);
 assert(deck_snapshot_at(e,copy,16,e->written+1)==-2);
 assert(deck_snapshot_at(e,copy,0,saved)==-1);
 assert(deck_snapshot_at(e,copy,1,0)==0);
 // Future audio is never read, and a reverse motion can leave the live edge.
 e->position=e->written+1000;deck_render(e,block,128);assert(e->position<=e->written-2);assert(e->boundary==2);
 deck_set(e,10,1);deck_set(e,11,-100);for(int i=0;i<3;i++){deck_render(e,block,128);}assert(e->position<e->written-50);
 destroy(e);
 e=fixture(4096);e->diagnostics=calloc(DIAGNOSTIC_STORAGE_FRAMES,sizeof(DiagnosticFrame));assert(e->diagnostics);
 append(e,4096);e->head_ready=e->held=1;e->position=e->target=2048;deck_set(e,11,128);
 deck_render(e,block,128);output_diagnostics(e,0,128);
 DiagnosticFrame diagnostic[128];assert(deck_diagnostics(e,diagnostic,128)==128);
 assert(deck_diagnostic_frame_size()==sizeof(DiagnosticFrame));
 for(int i=0;i<128;i++){assert(diagnostic[i].left==block[i*2]);assert(diagnostic[i].right==block[i*2+1]);assert(isfinite(diagnostic[i].position));}
 destroy(e);puts("PASS: continuous capture, independent heads, scratch/release, motor, ring wrap, limits, cue, chronological export");
}
