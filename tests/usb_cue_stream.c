/* SPDX-License-Identifier: MIT
 * Explicit physical-device diagnostic: cue worker against a named PCM with a
 * monotonic synthetic producer. Build in the native ARM64 builder only.
 * No onboard PCM or capture is opened. No device is opened without arguments.
 */
#include "../app/engine.c"
#include <assert.h>
int main(int argc,char **argv){
 if(argc!=3 && argc!=4){fprintf(stderr,"usage: usb-cue-stream EXPLICIT_PCM SECONDS [0=FAST|1=ROBUST]\n");return 2;}
 int seconds=atoi(argv[2]);if(seconds<1 || seconds>300)return 2;
 SessionIO *s=session_open(65536,"unused","unused");assert(s);
 assert(session_cue_profile(s,argc==4?atoi(argv[3]):0));
 assert(session_cue_config(s,argv[1],0,.2));pthread_t thread;assert(!pthread_create(&thread,NULL,session_cue_worker,s));
 struct timespec start,deadline;clock_gettime(CLOCK_MONOTONIC,&start);uint64_t total=0;
 for(int block=0;block<RATE*seconds/BLOCK;block++){
  for(int i=0;i<BLOCK;i++){
   float tone=(float)(.025*sin(2*DJ_EQ_PI*440*(total+i)/RATE));
   s->core->cue_audio[i*2]=s->core->cue_audio[i*2+1]=tone;
  }
  cue_publish(s,cue_publication(&s->cue));total+=BLOCK;
  uint64_t nanos=(uint64_t)start.tv_nsec+total*1000000000ULL/RATE;
  deadline.tv_sec=start.tv_sec+(time_t)(nanos/1000000000ULL);deadline.tv_nsec=(long)(nanos%1000000000ULL);
  while(clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&deadline,NULL)==EINTR){}
 }
 CueStatus v;session_cue_status(s,&v);
 printf("profile=%d target=%d request_us=%d block=%d pcm_delay=%d scheduling_error=%d\n",v.profile,v.target,v.requested_us,v.block_frames,v.delay,v.scheduler_error);
 printf("{\"seconds\":%d,\"frames\":%llu,\"xruns\":%llu,\"drops\":%llu,\"starves\":%llu,\"queue\":%.1f,\"ratio\":%.9f,\"active\":%d,\"error\":%d,\"buffer\":%d,\"period\":%d}\n",seconds,(unsigned long long)v.frames,(unsigned long long)v.xruns,(unsigned long long)v.drops,(unsigned long long)v.starves,v.queued,v.ratio,v.active,v.error,v.buffer,v.period);
 __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);pthread_join(thread,NULL);int passed=v.active && !v.error && !v.xruns && !v.starves && !v.drops;
 session_close(s);return passed?0:1;
}
