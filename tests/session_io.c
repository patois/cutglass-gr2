/* SPDX-License-Identifier: MIT
 * Deterministic fake PCM protocol coverage, not an instrument timing test.
 */
#include "../app/engine.c"
#include <assert.h>
typedef struct {int index,calls,running;} FakePCM;
static pthread_mutex_t fake_lock=PTHREAD_MUTEX_INITIALIZER;
static int opens[3],closes[3],active[3],fault[3],interrupted[3],unplugged;
static uint64_t accepted;
static int fake_open(void **p,const char *name,int capture_stream,int nonblock){
 assert(nonblock==1);int index=!strcmp(name,"default")?0:!strcmp(name,"analog")?1:2;
 assert(capture_stream==(index!=0));FakePCM *f=calloc(1,sizeof(*f));assert(f);f->index=index;*p=f;
 pthread_mutex_lock(&fake_lock);opens[index]++;assert(++active[index]==1);pthread_mutex_unlock(&fake_lock);return 0;
}
static int fake_params(void *p,int format,int access,unsigned channels,unsigned rate,int resample,unsigned latency){
 FakePCM *f=p;assert(format==2 && access==3 && channels==2 && rate==RATE && resample==1);
 assert(latency==(f->index?40000:6000));return 0;
}
static int fake_close(void *p){FakePCM *f=p;pthread_mutex_lock(&fake_lock);closes[f->index]++;assert(--active[f->index]==0);pthread_mutex_unlock(&fake_lock);free(f);return 0;}
static int fake_start(void *p){FakePCM *f=p;assert(f->index && !f->running);f->running=1;return 0;}
static int fake_sizes(void *p,unsigned long *buffer,unsigned long *period){*buffer=((FakePCM*)p)->index?1920:288;*period=((FakePCM*)p)->index?240:72;return 0;}
static int fake_timing(void *p,long *avail,long *delay){*avail=((FakePCM*)p)->index?48:78;*delay=((FakePCM*)p)->index?48:210;return 0;}
static long fake_read(void *p,void *data,unsigned long frames){
 FakePCM *f=p;usleep(200);assert(frames==BLOCK);
 pthread_mutex_lock(&fake_lock);int fail=!fault[f->index];fault[f->index]=1;pthread_mutex_unlock(&fake_lock);
 if(fail){f->running=0;return -EPIPE;}
 assert(f->running);
 if(!interrupted[f->index]){interrupted[f->index]=1;return -EINTR;}
 if(++f->calls%7==0)return -EAGAIN;
 int count=f->calls%2?BLOCK:37;int16_t *samples=data;
 for(int i=0;i<count*2;i++)samples[i]=f->index==1?4000:-7000;
 return count;
}
static long fake_write(void *p,const void *data,unsigned long frames){
 FakePCM *f=p;(void)data;assert(frames>0 && frames<=BLOCK);usleep(200);
 pthread_mutex_lock(&fake_lock);int fail=!fault[0];fault[0]=1;
 int unplug=!fail && !unplugged;unplugged|=unplug;pthread_mutex_unlock(&fake_lock);
 if(fail){f->running=0;return -EPIPE;}
 if(unplug)return -EIO;
 f->running=1;
 if(!interrupted[0]){interrupted[0]=1;return -EINTR;}
 if(++f->calls%7==0)return -EAGAIN;
 long count=frames>17?17:(long)frames;
 pthread_mutex_lock(&fake_lock);accepted+=(uint64_t)count;pthread_mutex_unlock(&fake_lock);return count;
}
static int fake_recover(void *pcm,int error,int silent){
 FakePCM *f=pcm;assert(silent==1);
 if(error==-EINTR)return 0;
 if(error==-EPIPE){f->running=0;return 0;}
 return -ENODEV;
}
static int wait_for(SessionIO *s,int kind){
 for(int i=0;i<5000;i++){
  SessionStatus v;session_status(s,&v);int ready=0;
  if(kind==0)ready=v.played>4096 && v.stream[1].frames>4096 && v.stream[2].frames>4096;
  if(kind==1)ready=!v.stream[1].active && v.stream[2].active;
  if(kind==2)ready=v.stream[1].active && v.stream[2].active;
  if(ready)return 1;
  usleep(1000);
 }
 return 0;
}
static void capture_heads(SessionIO *s,uint64_t heads[2]){
 for(int d=0;d<2;d++){
  Engine *e=s->core->deck[d];pthread_mutex_lock(&e->lock);heads[d]=e->written;pthread_mutex_unlock(&e->lock);
 }
}
static int wait_for_source_samples(SessionIO *s,const uint64_t before[2],int positive){
 /* Routing publishes before a capture worker must next run. Observe fresh
  * samples from the requested source instead of assuming a 10-ms schedule. */
 for(int attempt=0;attempt<5000;attempt++){
  int ready=1;
  for(int d=0;d<2;d++){
   Engine *e=s->core->deck[d];pthread_mutex_lock(&e->lock);
   double value=e->written?e->ring[((e->written-1)%e->capacity)*2]:0;
   ready&=e->written>before[d] && (positive?value>0:value<0);
   pthread_mutex_unlock(&e->lock);
  }
  if(ready)return 1;
  usleep(1000);
 }
 return 0;
}
typedef struct {SessionIO *session;int calls,disable;} TimingProbe;
static int query_delay(void *pcm,long *avail,long *delay){
 TimingProbe *p=pcm;
 p->calls++;
 if(p->disable)session_diagnostics(p->session,0);
 *avail=12;*delay=34;return 0;
}
static void check_delay_queries(SessionIO *s){
 TimingProbe probe={.session=s};s->a.avail_delay=query_delay;
 for(int index=0;index<4;index++){
  probe.calls=probe.disable=0;
  for(int i=0;i<1000;i++)session_stream_timing(s,index,&probe);
  assert(!probe.calls);
  session_diagnostics(s,1);
  for(int i=0;i<4;i++)session_stream_timing(s,i,&probe);
  assert(probe.calls==4 && s->cue.valid && s->cue.delay==34);
  for(int i=0;i<3;i++)assert(s->status[i].valid && s->status[i].avail==12 && s->status[i].delay==34);
  probe.disable=1;
  session_stream_timing(s,index,&probe);
  session_stream_timing(s,index,&probe);
  assert(probe.calls==5 && !s->cue.valid && !s->cue.delay);
  for(int i=0;i<3;i++)assert(!s->status[i].valid && !s->status[i].avail && !s->status[i].delay);
 }
}
/* A stuck nonblocking PCM can return zero or EAGAIN indefinitely. Stop
 * after the first complete block to check both sides of the reopen. */
static SessionIO *stalled;
static int first_handle;
static uint64_t deadline;
static int16_t tail[(BLOCK-17)*2];
static long stall_write(void *pcm,const void *data,unsigned long frames){
 FakePCM *f=pcm;
 assert(audio_clock_ns(CLOCK_MONOTONIC)<deadline);
 if(frames==BLOCK){
  assert(opens[0]==first_handle && !f->calls);
  memcpy(tail,(const int16_t*)data+34,sizeof(tail));
  return 17;
 }
 assert(frames==BLOCK-17 && !memcmp(data,tail,sizeof(tail)));
 assert(stalled->core->played==17 && stalled->core->rendered==BLOCK);
 if(opens[0]==first_handle)return ++f->calls%3==0?-EAGAIN:f->calls%3==1?-EINTR:0;
 assert(opens[0]==first_handle+1 && audio_clock_ns(CLOCK_MONOTONIC)>=deadline-4000000000ULL);
 __atomic_store_n(&stalled->stop,1,__ATOMIC_RELAXED);
 return (long)frames;
}
static void check_stalled_output(void){
 stalled=session_allocate(65536,"analog","usb");assert(stalled && stalled->core->diagnostics_off);
 stalled->a=(Alsa){.open=fake_open,.params=fake_params,.write=stall_write,.close=fake_close};
 first_handle=opens[0]+1;
 deadline=audio_clock_ns(CLOCK_MONOTONIC)+5000000000ULL;
 SessionWorker w={stalled,0};
 session_output_worker(&w);
 SessionStatus v;session_status(stalled,&v);
 assert(v.played==BLOCK && v.rendered==BLOCK && v.stream[0].frames==BLOCK);
 assert(v.stream[0].recoveries==1 && !v.stream[0].xruns && !v.stream[0].error);
 assert(opens[0]==first_handle+1 && opens[0]==closes[0] && !active[0]);
 session_close(stalled);
 puts("PASS: stalled main PCM reopened once with diagnostics off and resumed the exact pending tail");
}
int main(void){
 setenv("GR2_AUDIO_REALTIME","0",1);
 assert(!session_allocate(65536,NULL,"usb"));
 SessionIO *s=session_allocate(65536,"analog","usb");assert(s);SessionStatus before;session_status(s,&before);assert(!before.started && !before.played);
 DeckRouting routes;Status left,right;
 pthread_mutex_t *locks[]={&s->lock,&s->core->lock,&s->core->deck[0]->lock,&s->core->deck[1]->lock};
 for(int i=0;i<4;i++){
  pthread_mutex_lock(locks[i]);
  assert(!session_try_frame_states(s,&before,&routes,&left,&right));
  pthread_mutex_unlock(locks[i]);
  assert(session_try_frame_states(s,&before,&routes,&left,&right));
 }
 /* A paired deck read never waits in immediate mode. The shared
  * decoration pass must not reacquire either sampled deck lock. */
 for(int i=0;i<2;i++){
  Engine *e=s->core->deck[i];FileStatus file;Status pose;
  pthread_mutex_lock(&e->lock);
  assert(!deck_frame_status(e,&pose,&file,1));
  assert(session_try_frame_states(s,&before,&routes,NULL,NULL));
  pthread_mutex_unlock(&e->lock);
  assert(deck_frame_status(e,&pose,&file,1));
  assert(deck_frame_status(e,&pose,&file,0));
 }
 SessionTiming measured;session_timing(s,&measured);assert(!measured.blocks && !measured.xrun_at_ns);
 assert(s->core->diagnostics_off);check_delay_queries(s);session_diagnostics(s,1);
 assert(session_timing_size()==sizeof(measured));
 s->a=(Alsa){.open=fake_open,.params=fake_params,.read=fake_read,.write=fake_write,.recover=fake_recover,.start=fake_start,.close=fake_close,.get_params=fake_sizes,.avail_delay=fake_timing};
 assert(session_start(s));assert(!s->core->helper);assert(session_start(s));assert(wait_for(s,0));
 SessionStatus v;session_status(s,&v);
 assert(v.started && v.stream[0].xruns==1 && v.stream[1].xruns==1 && v.stream[2].xruns==1);
 for(int i=1;i<3;i++)assert(v.stream[i].recoveries==1);
 int expected_priority=0;
 #ifdef __APPLE__
 /* Mach's default SCHED_OTHER priority can be nonzero. These workers
  * inherit the caller's policy when realtime scheduling is disabled. */
 int policy;struct sched_param parent;
 assert(!pthread_getschedparam(pthread_self(),&policy,&parent) && policy==SCHED_OTHER);
 expected_priority=parent.sched_priority;
 #endif
 for(int i=0;i<3;i++)assert(v.stream[i].scheduler_policy==SCHED_OTHER && v.stream[i].scheduler_priority==expected_priority && !v.stream[i].scheduler_error);
 assert(v.stream[0].recoveries==2 && v.stream[0].error==0 && v.stream[0].active);
 assert(v.stream[0].valid && v.stream[0].buffer==288 && v.stream[0].delay==210);
 assert(v.stream[1].valid && v.stream[1].buffer==1920 && v.stream[1].delay==48);
 assert(session_route(s,0,DECK_INPUT_USB,0));assert(wait_for(s,1));
 pthread_mutex_lock(&s->core->lock);
 for(int d=0;d<2;d++){
  Engine *e=s->core->deck[d];pthread_mutex_lock(&e->lock);assert(e->written>0);pthread_mutex_unlock(&e->lock);
 }
 pthread_mutex_unlock(&s->core->lock);
 assert(session_route(s,0,DECK_INPUT_OTHER,0));assert(!session_route(s,1,DECK_INPUT_OTHER,0));
 assert(session_route(s,1,DECK_INPUT_ANALOG,0));assert(wait_for(s,2));
 // Removing the final USB subscriber drains that same PCM until shutdown.
 // Route changes must not restart it or record USB into analog histories.
 assert(session_route(s,0,DECK_INPUT_ANALOG,0));
 session_status(s,&v);uint64_t prior_usb=v.stream[2].frames;
 for(int cycle=0;cycle<6;cycle++){
  uint64_t heads[2];capture_heads(s,heads);
  assert(session_route(s,0,DECK_INPUT_USB,0));assert(session_route(s,1,DECK_INPUT_USB,0));
  assert(wait_for_source_samples(s,heads,0));capture_heads(s,heads);
  assert(session_route(s,0,DECK_INPUT_ANALOG,0));assert(session_route(s,1,DECK_INPUT_ANALOG,0));
  assert(wait_for_source_samples(s,heads,1));
  for(int d=0;d<2;d++){
   Engine *e=s->core->deck[d];pthread_mutex_lock(&e->lock);
   assert(e->written && e->ring[((e->written-1)%e->capacity)*2]>0);pthread_mutex_unlock(&e->lock);
  }
  pthread_mutex_lock(&fake_lock);assert(opens[2]==1 && closes[2]==0 && active[2]==1);pthread_mutex_unlock(&fake_lock);
 }
 session_status(s,&v);assert(v.stream[2].frames>prior_usb);
 __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);
 for(int i=0;i<3;i++){pthread_join(s->threads[i],NULL);s->live[i]=0;}
 session_status(s,&v);assert(v.played==accepted && v.stream[0].frames==accepted);
 session_timing(s,&measured);
 assert(measured.blocks*BLOCK==v.rendered && measured.blocks>0);
 assert(measured.wall_ns>=measured.max_wall_ns && measured.cpu_ns>=measured.max_cpu_ns);
 assert(measured.lock_ns>=measured.max_lock_ns && measured.max_wall_ns>=measured.max_lock_ns);
 assert(measured.max_write_gap_ns>0 && measured.xrun_at_ns>0 && measured.xrun_wall_ns>0);
 assert(v.rendered>=v.played && v.rendered-v.played<=BLOCK);
 assert(s->core->deck[0]->played==accepted && s->core->deck[1]->played==accepted);
 for(int i=0;i<3;i++)assert(interrupted[i]);
 for(int i=0;i<3;i++)assert(opens[i]==closes[i] && !active[i] && !v.stream[i].active);
 assert(opens[0]==2 && opens[1]>=2 && opens[2]==1);
 session_close(s);
 check_stalled_output();
 puts("PASS: one PCM playback owner, warm USB capture across route changes, idempotent start, partial/EAGAIN/EINTR write accounting, per-stream recovery telemetry, reopen, route changes and joined shutdown");
}
