/* SPDX-License-Identifier: MIT
 * Stateful fake PCM recovery and joined shutdown. Opens no instrument devices.
 * These are API/lifecycle checks, not audio fidelity or hardware timing tests. */
#include "../app/engine.c"
#include <assert.h>
#include <signal.h>
typedef struct {
 int prepared,starts,prepares,resumes,recovers,waits,interrupts;
 int resume_error,prepare_error,start_error;
} RecoveryPCM;
static int recovery_prepare(void *pcm){
 RecoveryPCM *p=pcm;p->prepares++;
 if(p->prepare_error)return p->prepare_error;
 p->prepared=1;return 0;
}
static int recovery_start(void *pcm){
 RecoveryPCM *p=pcm;assert(p->prepared);p->starts++;
 if(p->start_error)return p->start_error;
 p->prepared=0;return 0;
}
static int recovery_resume(void *pcm){
 RecoveryPCM *p=pcm;p->resumes++;
 if(p->waits){p->waits--;return -EAGAIN;}
 if(p->interrupts){p->interrupts--;return -EINTR;}
 return p->resume_error;
}
static int recovery_recover(void *pcm,int error,int silent){
 RecoveryPCM *p=pcm;assert(silent==1);p->recovers++;
 if(error==-EINTR)return 0;
 if(error==-EPIPE)return recovery_prepare(pcm);
 return error;
}
static void recovery_matrix(void){
 for(int index=0;index<3;index++){
  SessionIO s={0};pthread_mutex_init(&s.lock,NULL);
  s.a=(Alsa){.recover=recovery_recover,.resume=recovery_resume,.prepare=recovery_prepare,.start=recovery_start};
  RecoveryPCM p={0};
  assert(session_stream_recover(&s,index,&p,-EINTR));
  assert(!p.starts && !p.recovers && !p.prepares && !p.resumes);
  assert(!s.status[index].xruns && !s.status[index].recoveries);
  assert(session_stream_recover(&s,index,&p,-EPIPE));
  assert(p.prepares==1 && p.recovers==1 && p.starts==(index!=0));
  assert(p.prepared==(index==0));
  assert(s.status[index].xruns==1 && s.status[index].recoveries==1);
  #ifdef ESTRPIPE
  p=(RecoveryPCM){.waits=2,.interrupts=1};
  assert(session_stream_recover(&s,index,&p,-ESTRPIPE));
  assert(p.resumes==4 && !p.prepares && !p.starts && !p.recovers);
  assert(s.status[index].xruns==2 && s.status[index].recoveries==2);
  p=(RecoveryPCM){.resume_error=-ENOSYS};
  assert(session_stream_recover(&s,index,&p,-ESTRPIPE));
  assert(p.resumes==1 && p.prepares==1 && !p.recovers && p.starts==(index!=0));
  assert(p.prepared==(index==0));
  p=(RecoveryPCM){.resume_error=-ENOSYS,.prepare_error=-ENODEV};
  assert(!session_stream_recover(&s,index,&p,-ESTRPIPE));
  assert(s.status[index].error==-ENODEV && p.prepares==1 && !p.starts);
  #endif
  if(index){
   p=(RecoveryPCM){.start_error=-EIO};
   assert(!session_stream_recover(&s,index,&p,-EPIPE));
   assert(s.status[index].error==-EIO && p.prepares==1 && p.starts==1);
  }
  p=(RecoveryPCM){0};
  assert(session_stream_recover(&s,index,&p,-EPIPE));
  assert(!s.status[index].error);
  uint64_t xruns=s.status[index].xruns;
  assert(!session_stream_recover(&s,index,&p,-ENODEV));
  assert(s.status[index].error==-ENODEV && s.status[index].xruns==xruns);
  pthread_mutex_destroy(&s.lock);
 }
}
#ifdef ESTRPIPE
typedef struct {int index,prepared;} BlockedPCM;
static int entered[3],closed[3],opened[3];
static int blocked_open(void **pcm,const char *name,int capture_stream,int nonblock){
 int index=!strcmp(name,"default")?0:!strcmp(name,"analog")?1:2;
 assert(nonblock==1 && capture_stream==(index!=0));
 BlockedPCM *p=calloc(1,sizeof(*p));assert(p);p->index=index;*pcm=p;
 __atomic_add_fetch(&opened[index],1,__ATOMIC_RELAXED);return 0;
}
static int blocked_params(void *pcm,int format,int access,unsigned channels,unsigned rate,int resample,unsigned latency){
 BlockedPCM *p=pcm;assert(format==2 && access==3 && channels==2 && rate==RATE && resample==1 && latency>0);
 p->prepared=1;return 0;
}
static int blocked_start(void *pcm){BlockedPCM *p=pcm;assert(p->index && p->prepared);p->prepared=0;return 0;}
static long blocked_read(void *pcm,void *data,unsigned long frames){
 BlockedPCM *p=pcm;(void)data;assert(p->index && !p->prepared && frames==BLOCK);return -ESTRPIPE;
}
static long blocked_write(void *pcm,const void *data,unsigned long frames){
 BlockedPCM *p=pcm;(void)data;assert(!p->index && frames==BLOCK);p->prepared=0;return -ESTRPIPE;
}
static int blocked_resume(void *pcm){BlockedPCM *p=pcm;__atomic_add_fetch(&entered[p->index],1,__ATOMIC_RELAXED);return -EAGAIN;}
static int blocked_recover(void *pcm,int error,int silent){(void)pcm;(void)error;(void)silent;assert(0);return -EIO;}
static int blocked_prepare(void *pcm){(void)pcm;assert(0);return -EIO;}
static int blocked_close(void *pcm){BlockedPCM *p=pcm;__atomic_add_fetch(&closed[p->index],1,__ATOMIC_RELAXED);free(p);return 0;}
static void suspended_shutdown(void){
 SessionIO *s=session_allocate(65536,"analog","usb");assert(s);
 s->a=(Alsa){.open=blocked_open,.params=blocked_params,.start=blocked_start,.read=blocked_read,.write=blocked_write,
             .resume=blocked_resume,.recover=blocked_recover,.prepare=blocked_prepare,.close=blocked_close};
 assert(session_start(s));
 int ready=0;
 for(int attempt=0;attempt<10000 && !ready;attempt++){
  ready=1;for(int i=0;i<3;i++)ready&=__atomic_load_n(&entered[i],__ATOMIC_RELAXED)>0;
  if(!ready)usleep(500);
 }
 assert(ready);
 SessionStatus v;session_status(s,&v);
 for(int i=0;i<3;i++)assert(v.stream[i].active && v.stream[i].xruns==1 && v.stream[i].recoveries==1);
 /* The watchdog fails a regression instead of leaving the build hanging.
  * It is not a hardware shutdown-latency requirement. */
 alarm(10);session_close(s);alarm(0);
 for(int i=0;i<3;i++)assert(opened[i]==1 && closed[i]==1);
}
#endif
#ifdef __linux__
static void alsa_null_recovery(void){
 /* Real library state transitions, using only the device-free null plugin.
  * Explicit start establishes RUNNING for both directions; this does not
  * test a hardware output threshold or simulate a real device interruption. */
 enum {PCM_PREPARED=2,PCM_RUNNING=3};
 SessionIO *s=session_open(65536,"null","null");assert(s);
 int (*state)(void*)=NULL;*(void**)(&state)=dlsym(s->a.lib,"snd_pcm_state");assert(state);
 for(int index=0;index<3;index++){
  void *pcm=NULL;int capture_stream=index!=0;
  assert(s->a.open(&pcm,"null",capture_stream,1)==0);
  assert(s->a.params(pcm,2,3,2,RATE,1,capture_stream?40000:6000)==0);
  assert(s->a.start(pcm)==0 && state(pcm)==PCM_RUNNING);
  assert(session_stream_recover(s,index,pcm,-EINTR));
  assert(state(pcm)==PCM_RUNNING && !s->status[index].recoveries && !s->status[index].xruns);
  assert(session_stream_recover(s,index,pcm,-EPIPE));
  assert(state(pcm)==(capture_stream?PCM_RUNNING:PCM_PREPARED));
  assert(s->status[index].recoveries==1 && s->status[index].xruns==1);
  assert(s->a.close(pcm)==0);
 }
 session_close(s);
 puts("PASS: real ALSA null PCM keeps RUNNING on EINTR, restarts prepared capture once and leaves output prepared after recovery");
}
#endif
int main(void){
 setenv("GR2_AUDIO_REALTIME","0",1);recovery_matrix();
 #ifdef __linux__
 alsa_null_recovery();
 #endif
 #ifdef ESTRPIPE
 suspended_shutdown();
 puts("PASS: EINTR preserves running PCM, prepared capture restart, suspend resume/retry/fallback, failure telemetry and joined shutdown with all streams suspended");
 #else
 puts("PASS: EINTR preserves running PCM, prepared capture restart and failure telemetry; suspend API unavailable on this platform");
 #endif
}
