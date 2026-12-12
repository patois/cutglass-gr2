/* SPDX-License-Identifier: MIT */
#define _DEFAULT_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <errno.h>
#define RATE 48000
#define CAP (RATE*120)
#define BLOCK 128
#define HIST 4096

typedef struct {
 void *lib; int (*open)(void**,const char*,int,int);
 int (*params)(void*,int,int,unsigned,unsigned,int,unsigned);
 long (*read)(void*,void*,unsigned long); long (*write)(void*,const void*,unsigned long);
 int (*recover)(void*,int,int); int (*start)(void*); int (*close)(void*);
 const char *(*error)(int);
} Alsa;
typedef struct {
 pthread_mutex_t lock; pthread_t capture,output; int ct,ot,stop,capture_stop;
 Alsa a; char input[128],error[256];
 int16_t *sample,history[HIST*2]; uint64_t captured,played,xruns;
 int length,recording,playing,held,pending_release; double position,target,remaining,velocity;
 double pitch,rpm,torque,brake,level,input_gain,monitor,cut;
 double gain,motor_velocity,rotation,release_velocity; int hpos;
} Engine;
typedef struct {double position,velocity,seconds,rotation,motor_velocity; uint64_t captured,played,xruns; int recording,playing,held; char error[256];} Status;
static double wrap(double x,int n){if(n<1)return 0;x=fmod(x,n);return x<0?x+n:x;}

/* The motor's acceleration is expressed in nominal record speeds per second.
 * Defaults reach 33 1/3 RPM in 0.7 seconds. This is an adjustable behavioral
 * model, not a measured electrical model of a particular turntable revision. */
void deck_render(Engine *e,int16_t *out,int frames){
 for(int i=0;i<frames;i++){
  double desired=e->playing?(e->rpm/(100.0/3))*(1+e->pitch):0;
  double motor_step=(e->playing?e->torque:e->brake)/RATE;
  e->motor_velocity+=fmax(-motor_step,fmin(motor_step,desired-e->motor_velocity));
  if(e->held){
   if(e->remaining>0){e->velocity=(e->target-e->position)/e->remaining;e->remaining--;}
   else e->velocity=0;
  }else{
   /* The record slips against the driven platter. Motor-off braking drags it
    * towards the slowing platter; a released shove retains its direction and
    * is caught with bounded friction rather than snapping to motor speed. */
   double slip=e->motor_velocity-e->velocity;
   double coupling=(e->playing?e->torque:e->brake)/RATE;
   e->velocity+=fmax(-coupling,fmin(coupling,slip));
  }
  double amplitude=e->length>1 && fabs(e->velocity)>.00001?e->level*e->cut:0;
  e->gain+=fmax(-1.0/64,fmin(1.0/64,amplitude-e->gain));
  double pos=wrap(e->position,e->length);int a=(int)pos,b=e->length?(a+1)%e->length:0;double f=pos-a;
  for(int ch=0;ch<2;ch++){
   double s=e->length>1?e->sample[a*2+ch]*(1-f)+e->sample[b*2+ch]*f:0;
   s*=e->gain;
   if(e->monitor){int h=(e->hpos+HIST-512+i)%HIST;s+=e->history[h*2+ch]*e->monitor;}
   out[i*2+ch]=(int16_t)lrint(fmax(-32768,fmin(32767,s)));
  }
  e->position+=e->velocity;e->rotation+=e->velocity/(RATE*1.8);
  if(e->held && e->pending_release && e->remaining<=0){e->held=0;e->pending_release=0;e->velocity=e->release_velocity;}
  if(!e->held)e->position=wrap(e->position,e->length);
 }
}
static void fail(Engine *e,int n){pthread_mutex_lock(&e->lock);snprintf(e->error,sizeof(e->error),"%s",e->a.error(n));pthread_mutex_unlock(&e->lock);}
static void *capture(void *v){
 Engine *e=v;void *p=NULL;int n=e->a.open(&p,e->input,1,1);
 if(n<0){fail(e,n);return NULL;}
 n=e->a.params(p,2,3,2,RATE,1,40000);if(n<0){fail(e,n);goto done;}
 n=e->a.start(p);if(n<0){fail(e,n);goto done;}
 int16_t buf[BLOCK*2];
 while(!__atomic_load_n(&e->stop,__ATOMIC_RELAXED) && !__atomic_load_n(&e->capture_stop,__ATOMIC_RELAXED)){
  long got=e->a.read(p,buf,BLOCK);
  if(got>0){pthread_mutex_lock(&e->lock);
   for(int i=0;i<got;i++){
    for(int ch=0;ch<2;ch++){
     int16_t s=(int16_t)lrint(fmax(-32768,fmin(32767,buf[2*i+ch]*e->input_gain)));
     e->history[e->hpos*2+ch]=s;
     if(e->recording && e->length<CAP)e->sample[e->length*2+ch]=s;
    }
    e->hpos=(e->hpos+1)%HIST;
    if(e->recording && e->length<CAP)e->length++;
   }
   if(e->length==CAP && e->recording){e->recording=0;e->playing=1;e->position=0;}
   e->captured+=got;pthread_mutex_unlock(&e->lock);
  }else if(got<0 && got!=-EAGAIN){pthread_mutex_lock(&e->lock);e->xruns++;pthread_mutex_unlock(&e->lock);n=e->a.recover(p,got,1);if(n<0){fail(e,n);break;}e->a.start(p);}
  else usleep(1000);
 }
 done:e->a.close(p);return NULL;
}
static void *output(void *v){
 Engine *e=v;void *p=NULL;int n=e->a.open(&p,"default",0,1);
 if(n<0){fail(e,n);return NULL;}
 n=e->a.params(p,2,3,2,RATE,1,12000);if(n<0){fail(e,n);goto done;}
 int16_t buf[BLOCK*2];int pending=0,offset=0;
 while(!__atomic_load_n(&e->stop,__ATOMIC_RELAXED)){
  if(!pending){pthread_mutex_lock(&e->lock);deck_render(e,buf,BLOCK);pthread_mutex_unlock(&e->lock);pending=BLOCK;offset=0;}
  long got=e->a.write(p,buf+offset*2,pending);
  if(got>0){offset+=got;pending-=got;pthread_mutex_lock(&e->lock);e->played+=got;pthread_mutex_unlock(&e->lock);}
  else if(got<0 && got!=-EAGAIN){pthread_mutex_lock(&e->lock);e->xruns++;pthread_mutex_unlock(&e->lock);n=e->a.recover(p,got,1);if(n<0){fail(e,n);break;}}
  else usleep(500);
 }
 done:e->a.close(p);return NULL;
}
void *deck_open(const char *input){
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 e->sample=calloc(CAP*2,sizeof(int16_t));if(!e->sample){free(e);return NULL;}
 pthread_mutex_init(&e->lock,NULL);e->rpm=100.0/3;e->torque=1/.7;e->brake=1/.3;e->level=.8;e->input_gain=1;e->cut=1;
 snprintf(e->input,sizeof(e->input),"%s",input);
 e->a.lib=dlopen("libasound.so.2",RTLD_NOW);if(!e->a.lib)goto bad;
 #define LOAD(field,symbol) *(void**)(&e->a.field)=dlsym(e->a.lib,symbol);if(!e->a.field)goto bad
 LOAD(open,"snd_pcm_open");LOAD(params,"snd_pcm_set_params");LOAD(read,"snd_pcm_readi");LOAD(write,"snd_pcm_writei");LOAD(recover,"snd_pcm_recover");LOAD(start,"snd_pcm_start");LOAD(close,"snd_pcm_close");LOAD(error,"snd_strerror");
 e->ct=pthread_create(&e->capture,NULL,capture,e)==0;e->ot=pthread_create(&e->output,NULL,output,e)==0;
 if(!e->ct||!e->ot)snprintf(e->error,256,"Audio thread could not start");
 return e;
 bad:if(e->a.lib)dlclose(e->a.lib);free(e->sample);pthread_mutex_destroy(&e->lock);free(e);return NULL;
}
void deck_close(Engine *e){if(!e)return;__atomic_store_n(&e->stop,1,__ATOMIC_RELAXED);if(e->ct)pthread_join(e->capture,NULL);if(e->ot)pthread_join(e->output,NULL);dlclose(e->a.lib);pthread_mutex_destroy(&e->lock);free(e->sample);free(e);}
void deck_set(Engine *e,int key,double value){pthread_mutex_lock(&e->lock);
 switch(key){
 case 0:e->playing=value!=0;break;
 case 1:if(value && !e->recording){e->length=0;e->position=e->target=0;e->playing=0;e->velocity=0;}else if(e->recording){e->playing=1;e->position=0;}e->recording=value!=0;break;
 case 2:e->pitch=fmax(-.08,fmin(.08,value));break;
 case 3:e->rpm=value>40?45:100.0/3;break;
 case 4:e->torque=1/fmax(.1,value);break;
 case 5:e->brake=1/fmax(.05,value);break;
 case 6:e->level=fmax(0,fmin(1,value));break;
 case 7:e->input_gain=fmax(0,fmin(4,value));break;
 case 8:e->monitor=fmax(0,fmin(1,value));break;
 case 9:e->cut=fmax(0,fmin(1,value));break;
 case 10:e->held=value!=0;e->pending_release=0;e->remaining=0;e->target=e->position;e->velocity=0;break;
 case 11:e->target+=value;e->remaining=384;break;
 case 12:e->position=value*e->length;e->target=e->position;e->remaining=0;break;
 case 13:e->release_velocity=fmax(-12,fmin(12,value));
  if(e->held && e->remaining>0)e->pending_release=1;
  else{e->held=0;e->velocity=e->release_velocity;e->remaining=0;e->target=e->position;}
  break;
 }pthread_mutex_unlock(&e->lock);}
void deck_status(Engine *e,Status *s,int16_t *history){pthread_mutex_lock(&e->lock);
 *s=(Status){.position=wrap(e->position,e->length),.velocity=e->velocity,.seconds=e->length/(double)RATE,.rotation=e->rotation,.motor_velocity=e->motor_velocity,.captured=e->captured,.played=e->played,.xruns=e->xruns,.recording=e->recording,.playing=e->playing,.held=e->held};snprintf(s->error,256,"%s",e->error);
 if(history)for(int i=0;i<HIST;i++)for(int ch=0;ch<2;ch++)history[2*i+ch]=e->history[((e->hpos+i)%HIST)*2+ch];
 pthread_mutex_unlock(&e->lock);}

void deck_source(Engine *e,const char *input){
 __atomic_store_n(&e->capture_stop,1,__ATOMIC_RELAXED);
 if(e->ct)pthread_join(e->capture,NULL);
 pthread_mutex_lock(&e->lock);snprintf(e->input,128,"%s",input);e->error[0]=0;pthread_mutex_unlock(&e->lock);
 __atomic_store_n(&e->capture_stop,0,__ATOMIC_RELAXED);e->ct=pthread_create(&e->capture,NULL,capture,e)==0;
}
int deck_sample(Engine *e,int16_t *data,int frames,int load){
 if(frames<0||frames>CAP)return -1;
 pthread_mutex_lock(&e->lock);
 int n=load?frames:e->length;
 if(load){memcpy(e->sample,data,n*4);e->length=n;e->position=0;e->target=0;e->remaining=0;e->velocity=0;e->recording=0;e->playing=0;}
 else if(data && frames>=n)memcpy(data,e->sample,n*4);
 else if(data)n=-1;
 pthread_mutex_unlock(&e->lock);return n;
}
