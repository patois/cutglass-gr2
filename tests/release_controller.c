/* SPDX-License-Identifier: MIT
 * Controller-generated commands through queued audio and mechanical handoff.
 * Synthetic PCM only; no audio/input devices. Native DiagnosticFrame stdout.
 * Input: frame D delta seconds velocity sigma half, or frame S key value. */
#include "../app/engine.c"
#include <assert.h>
static int handed;static double handoff_velocity,handoff_position;static uint64_t handoff_frame;
static void check_handoff(Engine *e,int was_held){
 if(was_held && !e->held){
  assert(!handed && !e->drag_count && e->remaining<=0 && !e->drag_wait);
  assert(fabs(e->position-e->drag_end)<1e-6);
  handed=1;handoff_velocity=e->velocity;handoff_position=e->position;handoff_frame=e->render_clock;
 }
}
static void render_until(Engine *e,int end){
 int16_t output[2],input[2];
 while(e->render_clock<(uint64_t)end){
  input[0]=input[1]=(int16_t)(8000*sin(e->written*.13));deck_append(e,input,1);
  int was_held=e->held;deck_render(e,output,1);check_handoff(e,was_held);
  assert(fwrite(e->rendered,sizeof(DiagnosticFrame),1,stdout)==1);
 }
}
int main(int argc,char **argv){
 assert(argc==1 || (argc==2 && !strcmp(argv[1],"--unpowered")));
 assert(sizeof(DiagnosticFrame)==32 && filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);
 e->capacity=RATE*8;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->playing=e->tracking=1;e->mix=e->mix_current=1;
 e->position=e->target=RATE*4;e->gain=e->level=e->cut=e->input_gain=1;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.4*sin(2*M_PI*1000*i/RATE));
 if(argc==2){
  e->playing=0;e->mechanics.platter_omega=e->mechanics.record_omega=0;
 }
 char line[512],kind;int arrival,last=0,releases=0;double speed=0;
 while(fgets(line,sizeof(line),stdin)){
  assert(sscanf(line,"%d %c",&arrival,&kind)==2 && arrival>=last && arrival<RATE);
  render_until(e,arrival);last=arrival;
  if(kind=='D'){
   double delta,seconds,velocity,sigma,half,age=0;
   int fields=sscanf(line,"%d %c %lf %lf %lf %lf %lf %lf",&arrival,&kind,&delta,&seconds,&velocity,&sigma,&half,&age);assert(fields==7 || fields==8);
   deck_stream_motion_delivery(e,delta,seconds,velocity,sigma,half,age);
  }else{
   int key;double value;assert(kind=='S' && sscanf(line,"%d %c %d %lf",&arrival,&kind,&key,&value)==4);
   if(key==13){releases++;speed=value;}
   int was_held=e->held;deck_set(e,key,value);check_handoff(e,was_held);
  }
 }
 assert(feof(stdin) && releases==1);render_until(e,last+RATE/5);
 assert(handed && handoff_velocity==speed && !e->held && !e->clipped);
 fprintf(stderr,"{\"speed\":%.17g,\"handoff_speed\":%.17g,\"handoff_position\":%.17g,\"handoff_frame\":%llu}\n",speed,handoff_velocity,handoff_position,(unsigned long long)handoff_frame);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
