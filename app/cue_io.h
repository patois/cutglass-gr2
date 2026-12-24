/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_CUE_IO_H
#define CUTGLASS_CUE_IO_H
/* Called with the cue lock held. Playback and the resampler may both
 * have work in flight. Neither can publish across a reset. */
static void cue_reset_queue(CueOutput *q){
 if(!++q->generation)q->generation=1;
 q->written=q->start_after=0;q->position=0;q->primed=0;
 q->fade=q->current_gain=q->integral=q->filtered_error=0;
 q->active=q->valid=q->buffer=q->period=q->delay=q->error=0;
 __atomic_store_n(&q->publication,q->device[0]?q->generation:0,__ATOMIC_RELEASE);
}
/* Safe entry points: production callers pass only discovered USB host PCMs.
 * No default fallback can accidentally route a cue onto the main output. */
int session_cue_config(SessionIO *s,const char *device,int source,double gain){
 if(!device || strlen(device)>=128 || source<0 || source>2 || !isfinite(gain) || gain<0 || gain>1)return 0;
 CueOutput *q=&s->cue;
 pthread_mutex_lock(&s->core->lock);
 s->core->cue_enabled=!!device[0];s->core->cue_source=source;
 pthread_mutex_lock(&q->lock);
 if(strcmp(q->device,device)){
  snprintf(q->device,sizeof(q->device),"%s",device);
  memset(&s->core->cue_guard,0,sizeof(s->core->cue_guard));
  memset(s->core->cue_weights,0,sizeof(s->core->cue_weights));
  cue_reset_queue(q);
 }
 q->source=source;q->gain=gain;
 pthread_mutex_unlock(&q->lock);
 pthread_mutex_unlock(&s->core->lock);
 return 1;
}
/* Reopen cue alone when changing its buffering policy. Main is untouched. */
int session_cue_profile(SessionIO *s,int profile){
 if(profile<0 || profile>1)return 0;
 CueOutput *q=&s->cue;pthread_mutex_lock(&q->lock);
 if(q->profile!=profile){
  q->profile=profile;cue_reset_queue(q);
 }
 pthread_mutex_unlock(&q->lock);return 1;
}
unsigned session_cue_status_size(void){return sizeof(CueStatus);}
void session_cue_status(SessionIO *s,CueStatus *v){
 CueOutput *q=&s->cue;pthread_mutex_lock(&q->lock);
 *v=(CueStatus){.frames=q->frames,.xruns=q->xruns,.drops=q->drops,.starves=q->starves,
  .queued=q->primed?q->written-q->position:0,.ratio=q->ratio,.gain=q->current_gain,.active=q->active,.error=q->error,.buffer=q->buffer,.period=q->period,.delay=q->delay,.valid=q->valid,.profile=q->profile,.target=cue_target(q),.requested_us=(int)cue_latency_request(q),.block_frames=cue_block_frames(q),.scheduler_error=q->scheduler_error};
 pthread_mutex_unlock(&q->lock);
}
static void cue_publish(SessionIO *s,unsigned generation){
 if(!generation)return;
 CueOutput *q=&s->cue;pthread_mutex_lock(&q->lock);
 if(q->generation==generation && q->device[0]){
  /* Every reset starts at zero and publication advances in whole blocks. */
  _Static_assert(CUE_CAPACITY%BLOCK==0,"Cue blocks must fit without wrapping");
  memcpy(q->ring+(q->written%CUE_CAPACITY)*2,s->core->cue_audio,sizeof(s->core->cue_audio));
  q->written+=BLOCK;
 }
 pthread_mutex_unlock(&q->lock);
}
/* Snapshot only the reconstruction support under the producer lock. All sinc
 * filtering and ALSA work happen outside it. One block is rendered once. */
static int cue_samples(CueOutput *q,float *out,int frames,unsigned generation){
 float copy[CUE_COPY*2];double position,ratio,gain,current_gain,fade;int64_t first;int count;
 pthread_mutex_lock(&q->lock);
 if(q->generation!=generation){pthread_mutex_unlock(&q->lock);return 0;}
 int target=cue_target(q);
 if(!q->primed){
  if(q->written<(uint64_t)(target+FILTER_BASE_TAPS) || q->written<q->start_after){pthread_mutex_unlock(&q->lock);return 0;}
  q->position=(double)q->written-target;q->primed=1;q->fade=0;
 }
 double queued=(double)q->written-q->position;
 if(queued>CUE_CAPACITY-FILTER_BASE_TAPS){
  q->drops++;q->position=(double)q->written-target;q->fade=0;q->integral=q->filtered_error=0;queued=target;
 }
 double error=queued-target;
 /* Smooth producer/USB block phasing before following independent clocks.
  * FAST uses a stronger response so its smaller reserve remains bounded. */
 q->filtered_error+=(error-q->filtered_error)*fmin(1,frames/(RATE*.05));
 q->integral=clamp(q->integral+q->filtered_error*frames/(RATE*2e6),-.0018,.0018);
 q->ratio=ratio=1+clamp(q->filtered_error*(q->profile?.000006:.000024)+q->integral,-.002,.002);
 current_gain=q->current_gain;fade=q->fade;position=q->position;first=(int64_t)floor(position)-(FILTER_BASE_TAPS/2-1);
 count=(int)ceil(position+(frames-1)*ratio)+FILTER_BASE_TAPS/2+1-first;
 if(first<0 || count>CUE_COPY || (uint64_t)(first+count)>q->written){
  q->starves++;q->start_after=q->written+target+FILTER_BASE_TAPS;q->primed=0;q->fade=0;q->integral=q->filtered_error=0;pthread_mutex_unlock(&q->lock);return 0;
 }
 int at=(int)(first%CUE_CAPACITY),part=count;
 if(part>CUE_CAPACITY-at)part=CUE_CAPACITY-at;
 memcpy(copy,q->ring+at*2,(size_t)part*2*sizeof(float));
 if(part<count)memcpy(copy+part*2,q->ring,(size_t)(count-part)*2*sizeof(float));
 q->position+=frames*ratio;gain=q->gain;
 pthread_mutex_unlock(&q->lock);
 for(int i=0;i<frames;i++){
  float sample[2];filter_bank_stereo(&filter_banks[0],copy,count,0,count-1,position-first,sample);
  current_gain+=clamp(gain-current_gain,-1./240,1./240);fade=fmin(1,fade+1./240);
  for(int ch=0;ch<2;ch++)out[i*2+ch]=sample[ch]*(float)(current_gain*fade);
  position+=ratio;
 }
 pthread_mutex_lock(&q->lock);
 if(q->generation!=generation){pthread_mutex_unlock(&q->lock);return 0;}
 q->current_gain=current_gain;q->fade=fade;pthread_mutex_unlock(&q->lock);
 return frames;
}
static void *session_cue_worker(void *arg){
 SessionIO *s=arg;CueOutput *q=&s->cue;void *pcm=NULL;unsigned generation=~0U;uint64_t last_progress=0;
 int16_t output[BLOCK*2];int pending=0,offset=0,priming=1;unsigned prime_frames=0;unsigned timing=0;float samples[BLOCK*2];
 #ifdef __linux__
 pthread_setname_np(pthread_self(),"cutglass-cue");
 const char *realtime=getenv("GR2_AUDIO_REALTIME");
 if(!realtime || strcmp(realtime,"0")){
  struct sched_param param={.sched_priority=8};int error=pthread_setschedparam(pthread_self(),SCHED_FIFO,&param);
  pthread_mutex_lock(&q->lock);q->scheduler_error=error;pthread_mutex_unlock(&q->lock);
 }
 #endif
 while(!session_stopping(s)){
  char device[128];unsigned next,latency;int target,frames;
  pthread_mutex_lock(&q->lock);next=q->generation;target=cue_target(q);latency=cue_latency_request(q);frames=cue_block_frames(q);snprintf(device,sizeof(device),"%s",q->device);pthread_mutex_unlock(&q->lock);
  if(next!=generation){
   if(pcm)s->a.close(pcm);
   pcm=NULL;pending=0;priming=1;prime_frames=0;timing=0;generation=next;
   pthread_mutex_lock(&q->lock);q->active=0;q->error=0;q->primed=0;q->fade=0;q->current_gain=0;q->valid=0;q->delay=0;pthread_mutex_unlock(&q->lock);
  }
  if(!device[0]){usleep(5000);continue;}
  if(!pcm){
   int n=s->a.open(&pcm,device,0,1);
   if(n>=0)n=s->a.params(pcm,2,3,2,RATE,1,latency);
   if(n<0){
    if(pcm)s->a.close(pcm);
    pcm=NULL;pthread_mutex_lock(&q->lock);q->error=n;q->active=0;pthread_mutex_unlock(&q->lock);
    session_retry(s);continue;
   }
   unsigned long buffer=0,period=0;
   if(s->a.get_params)s->a.get_params(pcm,&buffer,&period);
   if(buffer>(unsigned)(CUE_CAPACITY-target-FILTER_BASE_TAPS-BLOCK)){
    s->a.close(pcm);pcm=NULL;pthread_mutex_lock(&q->lock);q->error=-ENOBUFS;q->active=0;pthread_mutex_unlock(&q->lock);session_retry(s);continue;
   }
   last_progress=audio_clock_ns(CLOCK_MONOTONIC);priming=1;prime_frames=0;
   pthread_mutex_lock(&q->lock);
   if(q->generation!=generation){pthread_mutex_unlock(&q->lock);continue;}
   q->buffer=buffer<INT_MAX?(int)buffer:0;q->period=period<INT_MAX?(int)period:0;q->valid=0;q->active=1;q->error=0;q->start_after=q->written+target+FILTER_BASE_TAPS;q->primed=0;q->fade=0;pthread_mutex_unlock(&q->lock);
  }
  if(priming){
   /* USB drivers may stage more frames than the negotiated PCM buffer.
    * Prime that FIFO with silence, never by draining fresh cue history. */
   pthread_mutex_lock(&q->lock);int ready=q->written>=q->start_after;pthread_mutex_unlock(&q->lock);
   if(!ready){usleep(500);continue;}
   memset(output,0,sizeof(output));
   long got=s->a.write(pcm,output,(unsigned long)frames);
   if(got>0 && got<=frames){
    prime_frames+=(unsigned)got;last_progress=audio_clock_ns(CLOCK_MONOTONIC);
    if(prime_frames>=CUE_CAPACITY)priming=0;
    continue;
   }
   if(got==-EAGAIN || got==0){priming=0;continue;}
   if(got==-EINTR)continue;
   s->a.close(pcm);pcm=NULL;
   pthread_mutex_lock(&q->lock);q->error=(int)got;q->active=0;if(got==-EPIPE)q->xruns++;pthread_mutex_unlock(&q->lock);
   session_retry(s);continue;
  }
  if(!pending){
   if(!cue_samples(q,samples,frames,generation)){usleep(1000);continue;}
   for(int i=0;i<frames*2;i++)output[i]=(int16_t)lrint(clamp(samples[i]*32768,-32768,32767));
   pending=frames;offset=0;
  }
  if(cue_publication(q)!=generation)continue;
  long got=s->a.write(pcm,output+offset*2,(unsigned long)pending);
  if((got==-EAGAIN || got==0) && audio_clock_ns(CLOCK_MONOTONIC)-last_progress>1000000000ULL)got=-ETIMEDOUT;
  if(got>0 && got<=pending){
   last_progress=audio_clock_ns(CLOCK_MONOTONIC);
   pending-=(int)got;offset+=(int)got;pthread_mutex_lock(&q->lock);q->frames+=(uint64_t)got;pthread_mutex_unlock(&q->lock);
   timing+=(unsigned)got;
   if(timing>=2048){
   long avail=0,delay=0;int valid=s->a.avail_delay && s->a.avail_delay(pcm,&avail,&delay)==0 && delay>=0 && delay<INT_MAX;
   pthread_mutex_lock(&q->lock);q->valid=valid;q->delay=valid?(int)delay:0;pthread_mutex_unlock(&q->lock);timing=0;
   }
  }else if(got<0 && got!=-EAGAIN && got!=-EINTR){
   /* Reopen instead of a potentially blocking recovery call. A broken cue
    * cannot stall main/capture or shutdown. Discard stale pending audio. */
   s->a.close(pcm);pcm=NULL;pending=0;
   pthread_mutex_lock(&q->lock);q->error=(int)got;q->active=0;q->primed=0;q->fade=0;if(got==-EPIPE)q->xruns++;pthread_mutex_unlock(&q->lock);
   session_retry(s);
  }else usleep(500);
 }
 if(pcm)s->a.close(pcm);
 return NULL;
}
#endif
