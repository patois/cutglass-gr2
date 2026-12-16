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
 assert((argc==2 || argc==3 || argc==4) && sizeof(DiagnosticFrame)==32 && filters_prepare());double tone=strtod(argv[1],NULL);assert(tone>=100 && tone<=8000);
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 if(argc==4){deck_set(e,38,atoi(argv[3])!=0);}
 e->tracking=argc<3 || atoi(argv[2])!=0;e->mix=e->mix_current=1;e->written=e->capacity;e->head_ready=e->held=1;e->gain=e->level=e->cut=e->input_gain=1;
 e->position=e->target=RATE*4;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.5*sin(2*M_PI*tone*i/RATE));
 e->scratch_prediction=e->pending_scratch_prediction=getenv("CUTGLASS_TEST_PREDICTION")!=NULL;
 e->hand_follow=e->hand_follow_pending=getenv("CUTGLASS_TEST_HAND_FOLLOW")!=NULL;
 int clock=0,arrival;double delta,seconds,velocity,sigma,half,age,expected=e->position,final_half=0;char line[512];
 while(fgets(line,sizeof(line),stdin)){
  int fields=sscanf(line,"%d %lf %lf %lf %lf %lf %lf",&arrival,&delta,&seconds,&velocity,&sigma,&half,&age);assert(fields==4 || fields==6 || fields==7);
  assert(arrival>=clock && arrival<RATE*3);render_until(e,&clock,arrival);
  expected+=delta;final_half=fields>=6 && (e->tracking || e->hand_follow)?half:0;
  if(fields==7)deck_stream_motion_delivery(e,delta,seconds,velocity,sigma,half,age);
  else if(fields==6)deck_stream_motion(e,delta,seconds,velocity,sigma,half);else deck_stream_drag(e,delta,seconds,velocity);
 }
 if(e->sparse.active)final_half=half;
 assert(feof(stdin));render_until(e,&clock,clock+(e->sparse.active?RATE:RATE/10));render_until(e,&clock,clock+BLOCK);
 assert(e->held && !e->drag_count && e->remaining<=0 && !e->drag_wait);
 assert(fabs(e->position-expected)<=final_half+1e-6 && fabs(e->velocity)<1e-6);
 assert(e->written>(uint64_t)e->capacity && e->clipped==0);
 fprintf(stderr,"{\"replans\":%llu,\"resumes\":%llu,\"tracked\":%llu,\"tracking_replans\":%llu,\"failures\":%llu}\n",(unsigned long long)e->trajectory_replans,(unsigned long long)e->trajectory_resumes,(unsigned long long)e->tracked_nodes,(unsigned long long)e->tracking_replans,(unsigned long long)e->tracking_failures);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
