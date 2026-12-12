/* SPDX-License-Identifier: MIT
 * Replay controller-produced drag commands in their arrival order. Emit
 * delivered PCM and matching diagnostic positions; no audio/input devices.
 * Commands: arrival_frame displacement source_seconds endpoint_velocity.
 * Output: native DiagnosticFrame records (ABI size checked by Python). */
#ifndef CUTGLASS_ENGINE_SOURCE
#define CUTGLASS_ENGINE_SOURCE "../app/engine.c"
#endif
#include CUTGLASS_ENGINE_SOURCE
#include <assert.h>
static void render_until(Engine *e,int *clock,int end){
 int16_t block[BLOCK*2],input[BLOCK*2];
 while(*clock<end){
  int count=end-*clock;if(count>BLOCK)count=BLOCK;
  for(int i=0;i<count;i++)input[2*i]=input[2*i+1]=(int16_t)(8000*sin((e->written+i)*.13));
  deck_append(e,input,count);deck_render(e,block,count);
  assert(fwrite(e->rendered,sizeof(DiagnosticFrame),(size_t)count,stdout)==(size_t)count);
  *clock+=count;
 }
}
int main(int argc,char **argv){
 assert(argc==2 && sizeof(DiagnosticFrame)==32 && filters_prepare());double tone=strtod(argv[1],NULL);assert(tone>=100 && tone<=8000);
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->mix=e->mix_current=1;e->written=e->capacity;e->head_ready=e->held=1;e->gain=e->level=e->cut=e->input_gain=1;
 e->position=e->target=RATE*4;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.5*sin(2*M_PI*tone*i/RATE));
 int clock=0,arrival;double delta,seconds,velocity,expected=e->position;
 while(scanf("%d %lf %lf %lf",&arrival,&delta,&seconds,&velocity)==4){
  assert(arrival>=clock && arrival<RATE*3);render_until(e,&clock,arrival);
  deck_stream_drag(e,delta,seconds,velocity);expected+=delta;
 }
 assert(feof(stdin));render_until(e,&clock,clock+RATE/10);
 assert(e->held && !e->drag_count && e->remaining<=0 && !e->drag_wait);
 assert(fabs(e->position-expected)<1e-6 && e->velocity==0);
 assert(e->written>(uint64_t)e->capacity && e->clipped==0);
 fprintf(stderr,"{\"replans\":%llu,\"resumes\":%llu}\n",(unsigned long long)e->trajectory_replans,(unsigned long long)e->trajectory_resumes);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
