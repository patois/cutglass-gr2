/* SPDX-License-Identifier: MIT
 * One nonblocking ALSA playback owner and at most one reader per physical
 * input. Capture routes remain subscribed while a deck plays files. Workers
 * own PCM handles; UI changes only the native route transaction.
 */
#ifndef CUTGLASS_SESSION_IO_H
#define CUTGLASS_SESSION_IO_H
typedef struct {
 uint64_t frames,xruns,recoveries;int active,valid,buffer,period,avail,delay,error;
} SessionStreamStatus;
typedef struct {
 SessionStreamStatus stream[3]; /* output, analog, USB */
 uint64_t rendered,played,clipped,limited;double mix,gain,deck1_gain,deck2_gain;
 int clipping,limiting,started;
} SessionStatus;
typedef struct SessionIO SessionIO;
typedef struct {SessionIO *session;int index;} SessionWorker;
struct SessionIO {
 DeckSession *core;Alsa a;pthread_mutex_t lock;pthread_t threads[3];int live[3],stop,started;
 unsigned latency;char device[2][128];SessionStreamStatus status[3];SessionWorker worker[3];
};
static int session_stopping(SessionIO *s){return __atomic_load_n(&s->stop,__ATOMIC_RELAXED);}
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
static void session_stream_timing(SessionIO *s,int index,void *pcm){
 long avail=0,delay=0;int valid=s->a.avail_delay && s->a.avail_delay(pcm,&avail,&delay)==0;
 valid=valid && avail>=INT_MIN && avail<=INT_MAX && delay>=INT_MIN && delay<=INT_MAX;
 pthread_mutex_lock(&s->lock);SessionStreamStatus *v=&s->status[index];
 v->valid=valid;v->avail=valid?(int)avail:0;v->delay=valid?(int)delay:0;pthread_mutex_unlock(&s->lock);
}
static void session_stream_frames(SessionIO *s,int index,int frames){
 pthread_mutex_lock(&s->lock);s->status[index].frames+=(uint64_t)frames;pthread_mutex_unlock(&s->lock);
}
static int session_stream_recover(SessionIO *s,int index,void *pcm,int error){
 pthread_mutex_lock(&s->lock);
 int xrun=error==-EPIPE;
 #ifdef ESTRPIPE
 xrun=xrun || error==-ESTRPIPE;
 #endif
 if(xrun)s->status[index].xruns++;
 s->status[index].recoveries++;pthread_mutex_unlock(&s->lock);
 int n=s->a.recover(pcm,error,1);
 if(n<0){session_stream_error(s,index,n);return 0;}
 if(index && (n=s->a.start(pcm))<0){session_stream_error(s,index,n);return 0;}
 return 1;
}
static unsigned session_subscribers(SessionIO *s,int input){
 pthread_mutex_lock(&s->core->lock);unsigned mask=deck_routing_subscribers(&s->core->routing,input);pthread_mutex_unlock(&s->core->lock);return mask;
}
/* Retry waits remain interruptible so shutdown never waits for a missing
 * source or a blocking PCM read. No instrument timing is inferred here. */
static void session_retry(SessionIO *s){for(int i=0;i<50 && !session_stopping(s);i++)usleep(5000);}
static void *session_capture_worker(void *arg){
 SessionWorker *w=arg;SessionIO *s=w->session;int index=w->index,input=index-1;
 void *pcm=NULL;int16_t data[BLOCK*2];unsigned timing=0;
 while(!session_stopping(s)){
  if(!session_subscribers(s,input)){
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
 int16_t data[BLOCK*2];int pending=0,offset=0;unsigned timing=0;
 while(!session_stopping(s)){
  if(!pcm){
   int n=s->a.open(&pcm,"default",0,1);
   if(n<0){pcm=NULL;session_stream_error(s,0,n);session_retry(s);continue;}
   n=s->a.params(pcm,2,3,2,RATE,1,s->latency);
   if(n<0){session_stream_error(s,0,n);s->a.close(pcm);pcm=NULL;session_retry(s);continue;}
   session_stream_opened(s,0,pcm);timing=0;
  }
  if(!pending){session_core_render(s->core,data,BLOCK);pending=BLOCK;offset=0;}
  long got=s->a.write(pcm,data+offset*2,(unsigned long)pending);
  if(got>0 && got<=pending){
   session_core_commit(s->core,offset,(int)got);session_stream_frames(s,0,(int)got);
   offset+=(int)got;pending-=(int)got;timing+=(unsigned)got;
   if(timing>=2048){session_stream_timing(s,0,pcm);timing=0;}
  }else if(got<0 && got!=-EAGAIN){
   if(!session_stream_recover(s,0,pcm,(int)got)){s->a.close(pcm);pcm=NULL;session_stream_clear(s,0);session_retry(s);}
  }else usleep(500);
 }
 if(pcm)s->a.close(pcm);
 session_stream_clear(s,0);return NULL;
}
static SessionIO *session_allocate(int capacity,const char *analog,const char *usb){
 if(!analog || !usb || strlen(analog)>=128 || strlen(usb)>=128)return NULL;
 SessionIO *s=calloc(1,sizeof(*s));if(!s)return NULL;
 s->core=session_core_open(capacity);if(!s->core){free(s);return NULL;}
 pthread_mutex_init(&s->lock,NULL);s->latency=output_latency_request(getenv("GR2_OUTPUT_LATENCY_US"));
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
 SESSION_LOAD(open,"snd_pcm_open");SESSION_LOAD(params,"snd_pcm_set_params");SESSION_LOAD(read,"snd_pcm_readi");SESSION_LOAD(write,"snd_pcm_writei");SESSION_LOAD(recover,"snd_pcm_recover");SESSION_LOAD(start,"snd_pcm_start");SESSION_LOAD(close,"snd_pcm_close");SESSION_LOAD(error,"snd_strerror");
 #undef SESSION_LOAD
 return s;
 bad:if(s->a.lib)dlclose(s->a.lib);session_core_close(s->core);pthread_mutex_destroy(&s->lock);free(s);return NULL;
}
int session_start(SessionIO *s){
 if(s->started)return 1;
 __atomic_store_n(&s->stop,0,__ATOMIC_RELAXED);
 for(int i=0;i<3;i++){
  s->live[i]=pthread_create(&s->threads[i],NULL,i?session_capture_worker:session_output_worker,&s->worker[i])==0;
  if(!s->live[i]){
   __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);
   for(int j=0;j<i;j++){pthread_join(s->threads[j],NULL);s->live[j]=0;}
   return 0;
  }
 }
 s->started=1;return 1;
}
void session_close(SessionIO *s){
 if(!s)return;
 __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);
 for(int i=0;i<3;i++)if(s->live[i])pthread_join(s->threads[i],NULL);
 if(s->a.lib)dlclose(s->a.lib);
 session_core_close(s->core);pthread_mutex_destroy(&s->lock);free(s);
}
void *session_deck(SessionIO *s,int deck){return session_core_deck(s->core,deck);}
int session_route(SessionIO *s,int deck,int capture,int file){return session_core_route(s->core,deck,capture,file);}
int session_capture_source(SessionIO *s,int deck,int capture){return session_core_capture(s->core,deck,capture);}
int session_capture_source_flags(SessionIO *s,int deck,int capture,int jump_live){return session_core_capture_flags(s->core,deck,capture,jump_live);}
int session_routes(SessionIO *s,DeckRouting *routes){return session_core_routes(s->core,routes);}
int session_restore(SessionIO *s,const DeckRouting *routes){return session_core_restore(s->core,routes);}
void session_mix(SessionIO *s,double position,int sharp,double lag){session_core_mix(s->core,position,sharp,lag);}
unsigned session_status_size(void){return sizeof(SessionStatus);}
void session_error(SessionIO *s,int stream,char *text,int capacity){
 if(!text || capacity<1)return;
 text[0]=0;if(stream<0 || stream>2)return;
 pthread_mutex_lock(&s->lock);int error=s->status[stream].error;pthread_mutex_unlock(&s->lock);
 if(error)snprintf(text,(size_t)capacity,"%s",s->a.error?s->a.error(error):"Audio stream unavailable");
}
void session_status(SessionIO *s,SessionStatus *v){
 memset(v,0,sizeof(*v));pthread_mutex_lock(&s->lock);memcpy(v->stream,s->status,sizeof(v->stream));pthread_mutex_unlock(&s->lock);
 pthread_mutex_lock(&s->core->lock);DeckSession *c=s->core;
 v->rendered=c->rendered;v->played=c->played;v->clipped=c->clipped;v->limited=c->limited;v->mix=c->mix_current;
 v->gain=c->guard.ready?c->guard.gain:1;v->deck1_gain=c->gains.live;v->deck2_gain=c->gains.vinyl;v->clipping=c->clip_hold>0;v->limiting=c->limit_hold>0;
 pthread_mutex_unlock(&s->core->lock);v->started=s->started;
}
#endif
