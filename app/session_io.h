/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * A nonblocking main playback owner, an independent optional cue worker and
 * at most one reader per physical input. Capture stays subscribed in FILE. Workers
 * own PCM handles; UI changes only the native route transaction.
 */
#ifndef CUTGLASS_SESSION_IO_H
#define CUTGLASS_SESSION_IO_H
typedef struct {
 uint64_t frames,xruns,recoveries;int active,valid,buffer,period,avail,delay,error,scheduler_policy,scheduler_priority,scheduler_error;
} SessionStreamStatus;
typedef struct {
 SessionStreamStatus stream[3]; /* output, analog, USB */
 uint64_t rendered,played,clipped,limited;double mix,gain,deck1_gain,deck2_gain,hf_gain;
 int clipping,limiting,started;
} SessionStatus;
typedef struct SessionIO SessionIO;
/* Nanoseconds, cumulative maxima and the most recent output-xrun context.
 * Separate ABI keeps ordinary stream status independent of instrumentation. */
typedef struct {
 uint64_t blocks,wall_ns,cpu_ns,lock_ns,max_wall_ns,max_cpu_ns,max_lock_ns,max_write_gap_ns;
 uint64_t last_wall_ns,last_cpu_ns,last_lock_ns,last_write_gap_ns;
 uint64_t xrun_wall_ns,xrun_cpu_ns,xrun_lock_ns,xrun_write_gap_ns,xrun_at_ns;
 uint64_t helper_enabled,helper_blocks,helper_cpu_ns;
} SessionTiming;
typedef struct {SessionIO *session;int index;} SessionWorker;
struct SessionIO {
 DeckSession *core;Alsa a;pthread_mutex_t lock;pthread_t threads[4];int live[4],stop,started;
 unsigned latency;char device[2][128];SessionStreamStatus status[3];SessionWorker worker[3];
 SessionTiming timing;
 CueOutput cue;
};
static void cue_publish(SessionIO *s,unsigned generation);
static void *session_cue_worker(void *arg);
static int session_stopping(SessionIO *s){return __atomic_load_n(&s->stop,__ATOMIC_RELAXED);}
static void session_worker_schedule(SessionIO *s,int index){
 int error=0,policy=0;struct sched_param param={0};
 #ifdef __linux__
 pthread_setname_np(pthread_self(),index==0?"cutglass-out":index==1?"cutglass-ain":"cutglass-uin");
 const char *enabled=getenv("GR2_AUDIO_REALTIME");
 if(!enabled || strcmp(enabled,"0")){
  param.sched_priority=index?9:10;error=pthread_setschedparam(pthread_self(),SCHED_FIFO,&param);
 }
 #endif
 pthread_getschedparam(pthread_self(),&policy,&param);
 pthread_mutex_lock(&s->lock);SessionStreamStatus *v=&s->status[index];
 v->scheduler_policy=policy;v->scheduler_priority=param.sched_priority;v->scheduler_error=error;pthread_mutex_unlock(&s->lock);
}
static void session_stream_clear(SessionIO *s,int index){
 pthread_mutex_lock(&s->lock);SessionStreamStatus *v=&s->status[index];
 v->active=v->valid=v->buffer=v->period=v->avail=v->delay=0;pthread_mutex_unlock(&s->lock);
}
static void session_stream_error(SessionIO *s,int index,int error){
 pthread_mutex_lock(&s->lock);s->status[index].error=error;pthread_mutex_unlock(&s->lock);
}
static void session_stream_opened(SessionIO *s,int index,void *pcm){
 unsigned long buffer=0,period=0;
 if(!s->a.get_params || s->a.get_params(pcm,&buffer,&period)<0 || buffer>INT_MAX || period>INT_MAX)buffer=period=0;
 pthread_mutex_lock(&s->lock);SessionStreamStatus *v=&s->status[index];
 v->active=1;v->error=0;v->buffer=(int)buffer;v->period=(int)period;pthread_mutex_unlock(&s->lock);
}
/* Queue delay is report-only. Cue drift follows the software queue and
 * capture health follows received frames. Keep driver calls outside locks
 * and discard a result if the diagnostic request ended during the query. */
static void session_stream_timing(SessionIO *s,int index,void *pcm){
 if(__atomic_load_n(&s->core->diagnostics_off,__ATOMIC_RELAXED))return;
 long avail=0,delay=0;int valid=s->a.avail_delay && s->a.avail_delay(pcm,&avail,&delay)==0;
 if(index==3){
  CueOutput *q=&s->cue;
  valid=valid && delay>=0 && delay<INT_MAX;
  pthread_mutex_lock(&q->lock);
  if(!__atomic_load_n(&s->core->diagnostics_off,__ATOMIC_RELAXED)){
   q->valid=valid;q->delay=valid?(int)delay:0;
  }
  pthread_mutex_unlock(&q->lock);
  return;
 }
 valid=valid && avail>=INT_MIN && avail<=INT_MAX && delay>=INT_MIN && delay<=INT_MAX;
 pthread_mutex_lock(&s->lock);
 if(!__atomic_load_n(&s->core->diagnostics_off,__ATOMIC_RELAXED)){
  SessionStreamStatus *v=&s->status[index];
  v->valid=valid;v->avail=valid?(int)avail:0;v->delay=valid?(int)delay:0;
 }
 pthread_mutex_unlock(&s->lock);
}
static void session_stream_frames(SessionIO *s,int index,int frames){
 pthread_mutex_lock(&s->lock);s->status[index].frames+=(uint64_t)frames;pthread_mutex_unlock(&s->lock);
}
static int session_stream_recover(SessionIO *s,int index,void *pcm,int error){
 /* An interrupted call leaves a running PCM running; retry it unchanged. */
 if(error==-EINTR)return 1;
 pthread_mutex_lock(&s->lock);
 int xrun=error==-EPIPE;
 #ifdef ESTRPIPE
 xrun=xrun || error==-ESTRPIPE;
 #endif
 if(xrun){
  s->status[index].xruns++;
  if(!index && s->core && !__atomic_load_n(&s->core->diagnostics_off,__ATOMIC_RELAXED)){
   SessionTiming *t=&s->timing;t->xrun_wall_ns=t->last_wall_ns;t->xrun_cpu_ns=t->last_cpu_ns;
   t->xrun_lock_ns=t->last_lock_ns;t->xrun_write_gap_ns=t->last_write_gap_ns;t->xrun_at_ns=audio_clock_ns(CLOCK_MONOTONIC);
  }
 }
 s->status[index].recoveries++;pthread_mutex_unlock(&s->lock);
 /* A timed-out output has no reported underrun or suspend to repair.
  * Reopen it instead of retrying a handle that never accepts a frame. */
 if(!index && error==-ETIMEDOUT){session_stream_error(s,index,error);return 0;}
 int n,prepared=error==-EPIPE;
 #ifdef ESTRPIPE
 if(error==-ESTRPIPE){
  /* The ALSA convenience helper waits internally while resume returns
   * EAGAIN. Own that retry here so session_close can cancel a suspend. */
  do{
   if(session_stopping(s))return 0;
   n=s->a.resume(pcm);
   if(n==-EAGAIN || n==-EINTR)usleep(5000);
  }while(n==-EAGAIN || n==-EINTR);
  if(session_stopping(s))return 0;
  if(n<0){n=s->a.prepare(pcm);prepared=n>=0;}
 }else
 #endif
 n=s->a.recover(pcm,error,1);
 if(n<0){session_stream_error(s,index,n);return 0;}
 /* Successful resume preserves RUNNING. Only a prepared capture stream
  * needs start; playback starts itself when enough frames are written. */
 if(index>0 && index<3 && prepared && (n=s->a.start(pcm))<0){session_stream_error(s,index,n);return 0;}
 session_stream_error(s,index,0);return 1;
}
static unsigned session_subscribers(SessionIO *s,int input){
 pthread_mutex_lock(&s->core->lock);unsigned mask=deck_routing_subscribers(&s->core->routing,input);pthread_mutex_unlock(&s->core->lock);return mask;
}
/* Retry waits remain interruptible so shutdown never waits for a missing
 * source or a blocking PCM read. No instrument timing is inferred here. */
static void session_retry(SessionIO *s){for(int i=0;i<50 && !session_stopping(s);i++)usleep(5000);}
static void *session_capture_worker(void *arg){
 SessionWorker *w=arg;SessionIO *s=w->session;int index=w->index,input=index-1;
 session_worker_schedule(s,index);
 void *pcm=NULL;int16_t data[BLOCK*2];unsigned timing=0;
 while(!session_stopping(s)){
  /* Keep a used USB capture handle warm across route changes. Stopping
   * its PCM can disturb the host/gadget streaming handshake. Unsubscribed
   * input is drained, but session_core_append writes no deck history. */
  if(!session_subscribers(s,input) && !(input==DECK_INPUT_USB && pcm)){
   if(pcm){s->a.close(pcm);pcm=NULL;session_stream_clear(s,index);}
   usleep(5000);continue;
  }
  if(!pcm){
   int n=s->a.open(&pcm,s->device[input],1,1);
   if(n<0){pcm=NULL;session_stream_error(s,index,n);session_retry(s);continue;}
   n=s->a.params(pcm,2,3,2,RATE,1,40000);
   if(n>=0)n=s->a.start(pcm);
   if(n<0){session_stream_error(s,index,n);s->a.close(pcm);pcm=NULL;session_retry(s);continue;}
   session_stream_opened(s,index,pcm);timing=0;
  }
  long got=s->a.read(pcm,data,BLOCK);
  if(got>0 && got<=BLOCK){
   session_core_append(s->core,input,data,(int)got);session_stream_frames(s,index,(int)got);
   timing+=(unsigned)got;if(timing>=2048){session_stream_timing(s,index,pcm);timing=0;}
  }else if(got<0 && got!=-EAGAIN){
   if(!session_stream_recover(s,index,pcm,(int)got)){s->a.close(pcm);pcm=NULL;session_stream_clear(s,index);session_retry(s);}
  }else usleep(500);
 }
 if(pcm)s->a.close(pcm);
 session_stream_clear(s,index);return NULL;
}
static void *session_output_worker(void *arg){
 SessionWorker *w=arg;SessionIO *s=w->session;void *pcm=NULL;
 session_worker_schedule(s,0);
 int16_t data[BLOCK*2];int pending=0,offset=0;unsigned timing=0;uint64_t last_write=0;
 unsigned retries=0;uint64_t stalled_since=0;
 while(!session_stopping(s)){
  if(!pcm){
   int n=s->a.open(&pcm,"default",0,1);
   if(n<0){pcm=NULL;session_stream_error(s,0,n);session_retry(s);continue;}
   n=s->a.params(pcm,2,3,2,RATE,1,s->latency);
   if(n<0){session_stream_error(s,0,n);s->a.close(pcm);pcm=NULL;session_retry(s);continue;}
   session_stream_opened(s,0,pcm);timing=0;last_write=0;
  }
  int profile=!__atomic_load_n(&s->core->diagnostics_off,__ATOMIC_RELAXED);
  if(!pending){
   uint64_t wall=profile?audio_clock_ns(CLOCK_MONOTONIC):0,cpu=profile?audio_clock_ns(CLOCK_THREAD_CPUTIME_ID):0;
   unsigned generation=cue_publication(&s->cue);
   session_core_render(s->core,data,BLOCK);
   cue_publish(s,generation);
   if(profile){
    cpu=audio_clock_ns(CLOCK_THREAD_CPUTIME_ID)-cpu;wall=audio_clock_ns(CLOCK_MONOTONIC)-wall;
    pthread_mutex_lock(&s->lock);SessionTiming *t=&s->timing;
    t->helper_enabled=s->core->helper!=NULL;
    if(s->core->helper_cpu_ns){t->helper_blocks++;t->helper_cpu_ns+=s->core->helper_cpu_ns;}
    t->blocks++;t->wall_ns+=wall;t->cpu_ns+=cpu;t->lock_ns+=s->core->render_lock_ns;
    t->last_wall_ns=wall;t->last_cpu_ns=cpu;t->last_lock_ns=s->core->render_lock_ns;
    if(wall>t->max_wall_ns)t->max_wall_ns=wall;
    if(cpu>t->max_cpu_ns)t->max_cpu_ns=cpu;
    if(t->last_lock_ns>t->max_lock_ns)t->max_lock_ns=t->last_lock_ns;
    pthread_mutex_unlock(&s->lock);
   }
   pending=BLOCK;offset=0;
  }
  if(profile){
   uint64_t attempt=audio_clock_ns(CLOCK_MONOTONIC);
   pthread_mutex_lock(&s->lock);s->timing.last_write_gap_ns=last_write?attempt-last_write:0;pthread_mutex_unlock(&s->lock);
  }else last_write=0;
  long got=s->a.write(pcm,data+offset*2,(unsigned long)pending);
  /* A healthy nonblocking output often needs a few retries. Sample the
   * clock only during prolonged backpressure. Keep the pending tail and
   * offset across a reopen, including after a partial block write. */
  if(!got || got==-EAGAIN || got==-EINTR){
   if(++retries%16==0){
    uint64_t now=audio_clock_ns(CLOCK_MONOTONIC);
    if(!stalled_since)stalled_since=now;
    else if(now>=stalled_since+1000000000ULL)got=-ETIMEDOUT;
   }
   /* A run of interruptions must not spin at FIFO priority. */
   if(got==-EINTR && stalled_since)got=-EAGAIN;
  }else{retries=0;stalled_since=0;}
  if(got>0 && got<=pending){
   if(profile){
    uint64_t accepted=audio_clock_ns(CLOCK_MONOTONIC),gap=last_write?accepted-last_write:0;last_write=accepted;
    pthread_mutex_lock(&s->lock);if(gap>s->timing.max_write_gap_ns)s->timing.max_write_gap_ns=gap;pthread_mutex_unlock(&s->lock);
   }
   session_core_commit(s->core,offset,(int)got);session_stream_frames(s,0,(int)got);
   offset+=(int)got;pending-=(int)got;timing+=(unsigned)got;
   if(timing>=2048){session_stream_timing(s,0,pcm);timing=0;}
  }else if(got<0 && got!=-EAGAIN){
   if(!session_stream_recover(s,0,pcm,(int)got)){s->a.close(pcm);pcm=NULL;session_stream_clear(s,0);session_retry(s);}
   if(got!=-EINTR){last_write=0;retries=0;stalled_since=0;}
  }else usleep(500);
 }
 if(pcm)s->a.close(pcm);
 session_stream_clear(s,0);return NULL;
}
/* Keep DSP, tempo input and the stream health counters live in both modes.
 * Never clear a multi-second sample ring under an audio lock. Reset its
 * visible range and the small in-flight tags at the session boundary. */
void session_diagnostics(SessionIO *s,int enabled){
 DeckSession *core=s->core;
 pthread_mutex_lock(&core->lock);
 if(__atomic_load_n(&core->diagnostics_off,__ATOMIC_RELAXED)!=!enabled){
  __atomic_store_n(&core->diagnostics_off,!enabled,__ATOMIC_RELAXED);
  memset(core->tags,0,sizeof(core->tags));
  for(int d=0;d<2;d++){
   Engine *e=core->deck[d];pthread_mutex_lock(&e->lock);
   e->diagnostics_off=!enabled;e->diagnostics_written=0;e->playback_hpos=0;
   memset(e->rendered,0,sizeof(e->rendered));
   for(int i=0;i<PHONO_PHASE_DELAY;i++)e->alignment[i].tag=(DiagnosticFrame){0};
   pthread_mutex_unlock(&e->lock);
  }
 }
 pthread_mutex_unlock(&core->lock);
 if(!enabled){
  pthread_mutex_lock(&s->lock);
  for(int i=0;i<3;i++)s->status[i].valid=s->status[i].avail=s->status[i].delay=0;
  pthread_mutex_unlock(&s->lock);
  pthread_mutex_lock(&s->cue.lock);s->cue.valid=s->cue.delay=0;pthread_mutex_unlock(&s->cue.lock);
 }
}
static SessionIO *session_allocate(int capacity,const char *analog,const char *usb){
 if(!analog || !usb || strlen(analog)>=128 || strlen(usb)>=128)return NULL;
 SessionIO *s=calloc(1,sizeof(*s));if(!s)return NULL;
 s->core=session_core_open(capacity);if(!s->core){free(s);return NULL;}
 audio_mutex_init(&s->lock);audio_mutex_init(&s->cue.lock);
 session_diagnostics(s,0);
 s->cue.source=0;s->latency=output_latency_request(getenv("GR2_OUTPUT_LATENCY_US"));
 snprintf(s->device[0],128,"%s",analog);snprintf(s->device[1],128,"%s",usb);
 for(int i=0;i<2;i++)s->core->deck[i]->output_latency_us=s->latency;
 for(int i=0;i<3;i++)s->worker[i]=(SessionWorker){s,i};
 return s;
}
/* Allocation/configuration is separate from start: prepare UI assets and
 * restore valid deck settings before opening any PCM stream. */
void *session_open(int capacity,const char *analog,const char *usb){
 SessionIO *s=session_allocate(capacity,analog,usb);if(!s)return NULL;
 s->a.lib=dlopen("libasound.so.2",RTLD_NOW);if(!s->a.lib)goto bad;
 #define SESSION_LOAD(field,symbol) *(void**)(&s->a.field)=dlsym(s->a.lib,symbol);if(!s->a.field)goto bad
 *(void**)(&s->a.get_params)=dlsym(s->a.lib,"snd_pcm_get_params");*(void**)(&s->a.avail_delay)=dlsym(s->a.lib,"snd_pcm_avail_delay");
 SESSION_LOAD(open,"snd_pcm_open");SESSION_LOAD(params,"snd_pcm_set_params");SESSION_LOAD(read,"snd_pcm_readi");SESSION_LOAD(write,"snd_pcm_writei");SESSION_LOAD(recover,"snd_pcm_recover");SESSION_LOAD(resume,"snd_pcm_resume");SESSION_LOAD(prepare,"snd_pcm_prepare");SESSION_LOAD(start,"snd_pcm_start");SESSION_LOAD(close,"snd_pcm_close");SESSION_LOAD(error,"snd_strerror");
 #undef SESSION_LOAD
 return s;
 bad:if(s->a.lib)dlclose(s->a.lib);session_core_close(s->core);pthread_mutex_destroy(&s->cue.lock);pthread_mutex_destroy(&s->lock);free(s);return NULL;
}
/* Select once before publishing the borrowed deck handles. The ordinary
 * session_open ABI retains deck_beat_features and deck_tempo histories. */
void *session_open_performance(int capacity,const char *analog,const char *usb){
 SessionIO *s=session_open(capacity,analog,usb);
 if(s)for(int i=0;i<2;i++)s->core->deck[i]->source_tempo_only=1;
 return s;
}
#include "cue_io.h"
/* ProcessingLayout reserves the first allowed CPU for background work
 * and the fourth for output. Only use the former when a FIFO helper
 * can preempt analysis. Preserve serial fallback on constrained hosts. */
static void session_prepare_helper(SessionIO *s){
#ifdef __linux__
 const char *layout=getenv("GR2_CPU_SEPARATION"),*rt=getenv("GR2_AUDIO_REALTIME");
 if((layout && !strcmp(layout,"0")) || (rt && !strcmp(rt,"0")))return;
 cpu_set_t allowed;
 if(sched_getaffinity(0,sizeof(allowed),&allowed) || CPU_COUNT(&allowed)<4)return;
 for(int cpu=0;cpu<CPU_SETSIZE;cpu++)if(CPU_ISSET(cpu,&allowed)){
  stem_worker_start(s->core,cpu,1);break;
 }
#else
 (void)s;
#endif
}
int session_start(SessionIO *s){
 if(s->started)return 1;
 session_prepare_helper(s);
 __atomic_store_n(&s->stop,0,__ATOMIC_RELAXED);
 for(int i=0;i<4;i++){
  s->live[i]=pthread_create(&s->threads[i],NULL,i==3?session_cue_worker:i?session_capture_worker:session_output_worker,i==3?(void*)s:(void*)&s->worker[i])==0;
  if(!s->live[i]){
   __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);
   for(int j=0;j<i;j++){pthread_join(s->threads[j],NULL);s->live[j]=0;}
   stem_worker_close(s->core);
   return 0;
  }
 }
 s->started=1;return 1;
}
void session_close(SessionIO *s){
 if(!s)return;
 __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);
 for(int i=0;i<4;i++)if(s->live[i])pthread_join(s->threads[i],NULL);
 if(s->a.lib)dlclose(s->a.lib);
 session_core_close(s->core);pthread_mutex_destroy(&s->cue.lock);pthread_mutex_destroy(&s->lock);free(s);
}
void *session_deck(SessionIO *s,int deck){return session_core_deck(s->core,deck);}
int session_route(SessionIO *s,int deck,int capture,int file){return session_core_route(s->core,deck,capture,file);}
int session_capture_source(SessionIO *s,int deck,int capture){return session_core_capture(s->core,deck,capture);}
int session_capture_source_flags(SessionIO *s,int deck,int capture,int jump_live){return session_core_capture_flags(s->core,deck,capture,jump_live);}
int session_routes(SessionIO *s,DeckRouting *routes){return session_core_routes(s->core,routes);}
int session_restore(SessionIO *s,const DeckRouting *routes){return session_core_restore(s->core,routes);}
void session_mix(SessionIO *s,double position,int sharp,double lag){session_core_mix(s->core,position,sharp,lag);}
void session_eq(SessionIO *s,int deck,int parameter,double value){session_core_eq(s->core,deck,parameter,value);}
void session_hf_limiter(SessionIO *s,int enabled){session_core_hf_limiter(s->core,enabled);}
unsigned session_status_size(void){return sizeof(SessionStatus);}
unsigned session_timing_size(void){return sizeof(SessionTiming);}
void session_timing(SessionIO *s,SessionTiming *value){pthread_mutex_lock(&s->lock);*value=s->timing;pthread_mutex_unlock(&s->lock);}
void session_error(SessionIO *s,int stream,char *text,int capacity){
 if(!text || capacity<1)return;
 text[0]=0;if(stream<0 || stream>2)return;
 pthread_mutex_lock(&s->lock);int error=s->status[stream].error;pthread_mutex_unlock(&s->lock);
 if(error)snprintf(text,(size_t)capacity,"%s",s->a.error?s->a.error(error):"Audio stream unavailable");
}
static int session_read_status(SessionIO *s,SessionStatus *v,DeckRouting *routes,int immediate){
 memset(v,0,sizeof(*v));
 if(!status_lock(&s->lock,immediate))return 0;
 memcpy(v->stream,s->status,sizeof(v->stream));pthread_mutex_unlock(&s->lock);
 DeckSession *c=s->core;
 if(!status_lock(&c->lock,immediate))return 0;
 if(routes)*routes=deck_routing_load(&c->routing_word);
 v->rendered=c->rendered;v->played=c->played;v->clipped=c->clipped;v->limited=c->limited;v->mix=c->mix_current;
 v->hf_gain=c->hf_limiter.wet>0?1-c->hf_limiter.wet*(1-c->hf_limiter.gain):1;
 v->gain=c->guard.ready?c->guard.gain:1;v->deck1_gain=c->gains.live;v->deck2_gain=c->gains.vinyl;v->clipping=c->clip_hold>0;v->limiting=c->limit_hold>0;
 pthread_mutex_unlock(&s->core->lock);v->started=s->started;
 return 1;
}
void session_status(SessionIO *s,SessionStatus *v){session_read_status(s,v,NULL,0);}
/* One interpreter crossing per frame. Keep the stream, core and two
 * deck locks separate, releasing each before sampling the next. */
void session_frame_states(SessionIO *s,SessionStatus *v,DeckRouting *routes,Status *left,Status *right){
 session_read_status(s,v,routes,0);
 /* The file poll may already have sampled each deck with its file head. */
 if(left)deck_status(s->core->deck[0],left,NULL);
 if(right)deck_status(s->core->deck[1],right,NULL);
}
/* This path must never wait for a mutex while Python holds the GIL.
 * A miss invalidates all four outputs, including earlier partial reads. */
int session_try_frame_states(SessionIO *s,SessionStatus *v,DeckRouting *routes,Status *left,Status *right){
 return session_read_status(s,v,routes,1) &&
        (!left || deck_read_status(s->core->deck[0],left,NULL,NULL,1)) &&
        (!right || deck_read_status(s->core->deck[1],right,NULL,NULL,1));
}
#endif
