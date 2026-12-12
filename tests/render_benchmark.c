/* SPDX-License-Identifier: MIT
 * Compute-only timing probe. Does not open ALSA or physical input devices.
 * Run on the target CPU; these timings exclude capture, output and input latency. */
#ifndef CUTGLASS_ENGINE_SOURCE
#define CUTGLASS_ENGINE_SOURCE "../app/engine.c"
#endif
#include CUTGLASS_ENGINE_SOURCE
#include <time.h>
static double seconds(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
int main(int argc,char **argv){
 int phono=0,mixed=0,transition=0,capture=0;
 for(int i=1;i<argc;i++){
  if(strcmp(argv[i],"--phono")==0)phono=1;
  else if(strcmp(argv[i],"--mixed")==0)mixed=1;
  else if(strcmp(argv[i],"--transition")==0)phono=transition=1;
  else if(strcmp(argv[i],"--capture")==0)capture=1;
  else{fprintf(stderr,"Usage: %s [--phono] [--mixed] [--transition] [--capture]\n",argv[0]);return 2;}
 }
 if(!filters_prepare())return 2;
 Engine *e=calloc(1,sizeof(*e));if(!e)return 2;
 e->capacity=RATE*8;e->ring=calloc((size_t)e->capacity*2,sizeof(float));if(!e->ring)return 2;
 if(phono || capture){e->groove=calloc((size_t)e->capacity*2,sizeof(float));if(!e->groove)return 2;e->cartridge=phono;e->phono_wet=e->phono_gain=phono;}
 mechanics_init(&e->mechanics);e->mix=e->mix_current=1;e->written=e->capacity;e->head_ready=e->held=1;
 e->level=e->gain=e->cut=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 if(mixed){e->mix=e->mix_current=.5;e->monitor=e->live_level=e->live_gain=e->live_rate=1;}
 e->written=0;int16_t input[BLOCK*2];
 for(int n=0;n<e->capacity;n+=BLOCK){
  for(int i=0;i<BLOCK;i++)input[2*i]=input[2*i+1]=(int16_t)lrint(32768*.4*sin((n+i)*.13));
  deck_append(e,input,BLOCK);
 }
 if(capture){
  int16_t source[240*2];const int chunks[]={72,128,240};
  for(unsigned n=0;n<sizeof(chunks)/sizeof(chunks[0]);n++){
   double sum=0,maximum=0;int count=chunks[n];
   for(int i=0;i<240*2;i++)source[i]=(int16_t)(16000*sin(i*.13));
   for(int loop=0;loop<160;loop++){
    double start=seconds();deck_append(e,source,count);double elapsed=seconds()-start;sum+=elapsed;maximum=fmax(maximum,elapsed);
   }
   printf("Capture %d frames: mean %.4f ms/append; sampled max %.4f ms/append; chunk duration %.3f ms\n",count,sum/160*1000,maximum*1000,count*1000./RATE);
  }
  free(e->groove);free(e->ring);free(e);return 0;
 }
 printf("Pickup path: %s; live branch: %s\n",transition?"DIGITAL/PHONO transition":phono?"PHONO":"DIGITAL",mixed?"unity":"off");
 size_t bytes=0;for(int b=0;b<FILTER_BANDS;b++)bytes+=(size_t)(filter_banks[b].phases+1)*filter_banks[b].taps*sizeof(float);
 printf("Prepared filter coefficients: %zu bytes; output block budget %.3f ms\n",bytes,BLOCK*1000./RATE);
 double rates[]={1,1.27,4,3.83,8,8.17,12,11.73,16,15.43,32,31.71,64,63.83};int16_t block[BLOCK*2];
 for(int sign=-1;sign<=1;sign+=2)for(unsigned r=0;r<sizeof(rates)/sizeof(rates[0]);r++){
  double rate=sign*rates[r],sum=0,maximum=0;const int loops=160;
  for(int i=0;i<loops;i++){
   e->position=32768+fmod(i*BLOCK*rates[r],e->capacity-65536.);e->target=e->position+rate*BLOCK;e->remaining=BLOCK;
   // Keep the synthetic live clock in retained data throughout the timing
   // run; otherwise a finite fixture would silently stop doing its work.
   if(mixed){e->live_read=e->written-1024;e->live_ready=1;e->live_wait=0;}
   if(transition)e->phono_wet=.5;
   double start=seconds();deck_render(e,block,BLOCK);double elapsed=seconds()-start;sum+=elapsed;maximum=fmax(maximum,elapsed);
  }
  printf("%+6.2fx: mean %.4f ms/block; sampled max %.4f ms/block\n",rate,sum/loops*1000,maximum*1000);
 }
 free(e->groove);free(e->ring);free(e);
}
