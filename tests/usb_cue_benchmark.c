/* SPDX-License-Identifier: MIT
 * Finite CPU-cost comparison with synthetic audio; no PCM devices opened.
 * Compile in the native builder. Run the same executable on the instrument
 * to measure that instrument's compute cost, not USB or analog latency. */
#include "../app/engine.c"
#include <assert.h>
static int compare_double(const void *a,const void *b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
int main(int argc,char **argv){
 int blocks=argc>1?atoi(argv[1]):2000;if(blocks<100 || blocks>100000)return 2;
 double *times=calloc((size_t)blocks,sizeof(double));assert(times);
 for(int mode=0;mode<3;mode++){
  SessionIO *io=session_allocate(RATE*4,"unused-analog","unused-usb");assert(io);DeckSession *s=io->core;
  int16_t input[BLOCK*2],out[BLOCK*2];float cue[BLOCK*2];double sum=0;
  for(int i=0;i<BLOCK;i++){input[i*2]=(int16_t)(6000*sin(2*DJ_EQ_PI*997*i/RATE));input[i*2+1]=-input[i*2];}
  for(int i=0;i<200;i++){session_core_append(s,0,input,BLOCK);session_core_append(s,1,input,BLOCK);}
  for(int d=0;d<2;d++){
   Engine *e=s->deck[d];e->playing=e->head_ready=1;e->position=e->target=12000;
   e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
  }
  if(mode)assert(session_cue_config(io,"benchmark",2,.5));
  for(int block=-100;block<blocks;block++){
   session_core_append(s,0,input,BLOCK);session_core_append(s,1,input,BLOCK);
   uint64_t start=audio_clock_ns(CLOCK_THREAD_CPUTIME_ID);
   session_core_render(s,out,BLOCK);cue_publish(io,cue_publication(&io->cue));
   if(mode==2)cue_samples(&io->cue,cue,BLOCK,io->cue.generation);
   double elapsed=(audio_clock_ns(CLOCK_THREAD_CPUTIME_ID)-start)/1e6;
   if(block>=0){times[block]=elapsed;sum+=elapsed;}
  }
  qsort(times,(size_t)blocks,sizeof(double),compare_double);
  printf("{\"mode\":\"%s\",\"blocks\":%d,\"block_frames\":%d,\"cpu_mean_ms\":%.6f,\"cpu_p95_ms\":%.6f,\"cpu_max_ms\":%.6f}\n",mode==0?"cue_off":mode==1?"cue_bus":"cue_bus_and_resampler",blocks,BLOCK,sum/blocks,times[(blocks-1)*95/100],times[blocks-1]);fflush(stdout);
  session_close(io);
 }
 free(times);return 0;
}
