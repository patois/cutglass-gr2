/* SPDX-License-Identifier: MIT
 * Deterministic bus/clock/failure checks. No physical-device claims. */
#include "../app/engine.c"
#include <assert.h>
static DeckSession *fixture(int enabled,int source){
 DeckSession *s=session_core_open(RATE*4);assert(s);
 int16_t input[BLOCK*2];
 for(int block=0;block<300;block++)for(int deck=0;deck<2;deck++){
  for(int n=0;n<BLOCK;n++){
   double v=.2*sin(2*DJ_EQ_PI*(deck?997:311)*(block*BLOCK+n)/RATE);
   input[n*2]=(int16_t)(v*32767);input[n*2+1]=-input[n*2];
  }
  assert(session_core_append(s,deck,input,BLOCK));
 }
 for(int d=0;d<2;d++){
  Engine *e=s->deck[d];e->playing=e->head_ready=1;e->position=e->target=20000;e->level=1;
  e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 }
 s->cue_enabled=enabled;s->cue_source=source;session_core_mix(s,0,0,1);return s;
}
static void bus_isolation(void){
 for(int source=0;source<3;source++){
  DeckSession *dry=fixture(0,0),*cue=fixture(1,source);int16_t a[BLOCK*2],b[BLOCK*2];double power=0;
  float history[(PEAK_LOOKAHEAD*2+1)*2]={0};
  int delay=source?PEAK_LOOKAHEAD+cue->guard.lookahead:PEAK_LOOKAHEAD;
  for(int block=0;block<100;block++){
   session_core_render(dry,a,BLOCK);session_core_render(cue,b,BLOCK);
   assert(!memcmp(a,b,sizeof(a))); /* Cue cannot change a single main frame. */
   for(int i=0;i<BLOCK;i++){
    int slot=(block*BLOCK+i)%delay;
    for(int ch=0;ch<2;ch++){
     assert(isfinite(cue->cue_audio[i*2+ch]) && fabs(cue->cue_audio[i*2+ch])<=1);
     if(block>20)assert(fabs(cue->cue_audio[i*2+ch]-history[slot*2+ch])<(source?.000001:.00004));
     history[slot*2+ch]=source?cue->stem[source-1][i*2+ch]:b[i*2+ch]/32768.f;
     if(block>20)power+=cue->cue_audio[i*2+ch]*cue->cue_audio[i*2+ch];
    }
    assert(fabs(cue->cue_audio[i*2]+cue->cue_audio[i*2+1])<1e-6);
   }
   for(int d=0;d<2;d++)assert(!memcmp(dry->stem[d],cue->stem[d],sizeof(dry->stem[d])));
  }
  assert(power>1);
  session_core_close(dry);session_core_close(cue);
 }
}
static void produce(CueOutput *q,int frames){
 pthread_mutex_lock(&q->lock);
 for(int i=0;i<frames;i++){
  double v=.3*sin(2*DJ_EQ_PI*997*(q->written+i)/RATE);
  q->ring[((q->written+i)%CUE_CAPACITY)*2]=(float)v;q->ring[((q->written+i)%CUE_CAPACITY)*2+1]=(float)-v;
 }
 q->written+=(uint64_t)frames;pthread_mutex_unlock(&q->lock);
}
static void clocks(double relative){
 CueOutput q={0};pthread_mutex_init(&q.lock,NULL);q.gain=1;
 produce(&q,CUE_TARGET+128);double next=0;float out[BLOCK*2];double error=0;int samples=0;
 for(int block=0;block<RATE*90/BLOCK;block++){
  next+=BLOCK*relative;int frames=(int)floor(next);next-=frames;produce(&q,frames);
  double start=q.primed?q.position:(double)q.written-CUE_TARGET;
  assert(cue_samples(&q,out,BLOCK)==BLOCK);
  if(block>100)for(int i=0;i<BLOCK;i++){
   double expected=.3*sin(2*DJ_EQ_PI*997*(start+i*q.ratio)/RATE);
   error+=pow(out[i*2]-expected,2);samples++;
   assert(fabs(out[i*2]+out[i*2+1])<1e-6);
  }
  if(!(q.written-q.position>256 && q.written-q.position<1600)){printf("clock fail block %d written %llu position %.3f ratio %.9f integral %.9f\n",block,(unsigned long long)q.written,q.position,q.ratio,q.integral);fflush(stdout);}
  assert(q.written-q.position>256 && q.written-q.position<1600);
 }
 assert(!q.drops && !q.starves && fabs(q.ratio-relative)<.00015);
 assert(sqrt(error/samples)<.00002);
 printf("clock %+g ppm: queue %.1f, ratio %.9f, rms %.9f\n",(relative-1)*1e6,q.written-q.position,q.ratio,sqrt(error/samples));
 produce(&q,CUE_CAPACITY*2);assert(cue_samples(&q,out,BLOCK)==BLOCK && q.drops==1);
 while(cue_samples(&q,out,BLOCK)){}
 assert(q.starves==1 && !q.primed);
 assert(!cue_samples(&q,out,BLOCK) && q.starves==1);
 pthread_mutex_destroy(&q.lock);
}
static void hardware_prefill(void){
 const int sizes[]={288,576,1152,2048};
 for(int test=0;test<4;test++){
  int buffer=sizes[test];
  CueOutput q={0};pthread_mutex_init(&q.lock,NULL);q.gain=1;q.buffer=buffer;
  produce(&q,CUE_TARGET+buffer+FILTER_BASE_TAPS);float out[BLOCK*2];
  /* A prepared hardware FIFO can consume its complete buffer before a
   * single real-time frame or new producer block has elapsed. */
  for(int used=0;used<buffer;used+=BLOCK)assert(cue_samples(&q,out,BLOCK)==BLOCK);
  for(int block=0;block<500;block++){
   produce(&q,BLOCK);assert(cue_samples(&q,out,BLOCK)==BLOCK);
  }
  assert(!q.starves && !q.drops);pthread_mutex_destroy(&q.lock);
 }
}
static int missing_open(void **p,const char *name,int capture,int flags){(void)p;(void)name;(void)capture;(void)flags;return -ENODEV;}
static void absent_output(void){
 SessionIO *s=session_allocate(65536,"analog","usb");assert(s);s->a.open=missing_open;
 assert(!session_cue_config(s,"default",3,1));assert(!session_cue_config(s,"",0,NAN));
 assert(session_cue_config(s,"missing",2,.5));pthread_t worker;assert(!pthread_create(&worker,NULL,session_cue_worker,s));
 for(int i=0;i<40;i++){int16_t main[BLOCK*2];assert(session_core_render(s->core,main,BLOCK)==BLOCK);cue_publish(s);}
 usleep(10000);CueStatus v;session_cue_status(s,&v);assert(!v.active && v.error==-ENODEV);
 __atomic_store_n(&s->stop,1,__ATOMIC_RELAXED);pthread_join(worker,NULL);
 session_close(s);
}
typedef struct {int cue,capture;} TransportPCM;
static int cue_fault,cue_stall;static uint64_t main_frames,cue_frames;
static int transport_open(void **p,const char *name,int capture,int flags){
 assert(flags==1);TransportPCM *v=calloc(1,sizeof(*v));assert(v);v->cue=!strcmp(name,"phones");v->capture=capture;*p=v;return 0;
}
static int transport_params(void *p,int format,int access,unsigned channels,unsigned rate,int resample,unsigned latency){
 (void)p;assert(format==2 && access==3 && channels==2 && rate==RATE && resample==1 && latency>0);return 0;
}
static int transport_start(void *p){(void)p;return 0;}
static int transport_close(void *p){free(p);return 0;}
static long transport_read(void *p,void *data,unsigned long frames){(void)p;(void)data;(void)frames;return -EAGAIN;}
static long transport_write(void *p,const void *data,unsigned long frames){
 (void)data;TransportPCM *v=p;
 if(v->cue){
  if(__atomic_load_n(&cue_fault,__ATOMIC_RELAXED))return -ENODEV;
  if(__atomic_load_n(&cue_stall,__ATOMIC_RELAXED))return -EAGAIN;
  long got=frames>17?17:(long)frames;__atomic_add_fetch(&cue_frames,(uint64_t)got,__ATOMIC_RELAXED);return got;
 }
 usleep(1000);__atomic_add_fetch(&main_frames,frames,__ATOMIC_RELAXED);return (long)frames;
}
static void transport_faults(void){
 SessionIO *s=session_allocate(65536,"analog","usb");assert(s);setenv("GR2_AUDIO_REALTIME","0",1);
 s->a=(Alsa){.open=transport_open,.params=transport_params,.start=transport_start,.close=transport_close,.read=transport_read,.write=transport_write};
 assert(session_cue_config(s,"phones",1,.5));assert(session_start(s));
 usleep(150000);CueStatus v;session_cue_status(s,&v);assert(v.frames>1000);
 uint64_t before=__atomic_load_n(&main_frames,__ATOMIC_RELAXED);
 __atomic_store_n(&cue_stall,1,__ATOMIC_RELAXED);usleep(1200000);
 assert(__atomic_load_n(&main_frames,__ATOMIC_RELAXED)>before+10000);
 session_cue_status(s,&v);assert(v.error==-ETIMEDOUT || v.drops>0);
 __atomic_store_n(&cue_stall,0,__ATOMIC_RELAXED);__atomic_store_n(&cue_fault,1,__ATOMIC_RELAXED);usleep(300000);
 session_cue_status(s,&v);assert(v.error==-ENODEV && !v.active);
 __atomic_store_n(&cue_fault,0,__ATOMIC_RELAXED);usleep(400000);
 session_cue_status(s,&v);assert(v.active && !v.error);
 assert(session_cue_config(s,"",0,0));session_close(s);
}
int main(void){
 assert(filters_prepare());bus_isolation();clocks(.9995);clocks(1.0005);clocks(.9985);clocks(1.0015);hardware_prefill();absent_output();transport_faults();
 puts("PASS: cue/main isolation, stereo, bounded clock following, sinc reconstruction, starvation/overflow and absent-device shutdown");
}
