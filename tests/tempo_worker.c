/* SPDX-License-Identifier: MIT */
/* Finite native capture fixture, no audio device or application session. */
#include "../app/engine.c"
#include "tempo_analysis.c"
void *test_capture_open(void){
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 e->capacity=RATE*20;e->input_gain=1;e->ring=calloc((size_t)e->capacity*2,sizeof(float));
 if(!e->ring){free(e);return NULL;}audio_mutex_init(&e->lock);return e;
}
void test_capture_reset(Engine *e){reset_capture_tempo(e);}
void test_capture_close(Engine *e){pthread_mutex_destroy(&e->lock);free(e->ring);free(e);}
/* Per-bin log magnitude before positive flux, for direct DFT comparisons. */
double test_spectral_bin(const SpectralTempo *s,int bin){return s->previous[bin];}
/* Plain FILE analyzers have neither a model snapshot nor LIVE history. */
int test_same_spectral_state(const SpectralTempo *a,const SpectralTempo *b){
 return !a->model_pcm && !b->model_pcm && !a->pulse && !b->pulse && !memcmp(a,b,sizeof(*a));
}
int test_model_buffer(const SpectralTempo *s){return s->model_pcm!=NULL;}

/* Original scalar lag calculation, including both independent energies. */
int test_lags(const double *signal,int count,int limit){
 double energy[TEMPO_HISTORY+1]={0},corr[607]={0};
 for(int i=0;i<count;i++)energy[i+1]=energy[i]+signal[i]*signal[i];
 tempo_correlations(signal,energy,count,limit,corr);
 for(int lag=0;lag<=606;lag++){
  double expected=0;
  if(lag>=24 && lag<=limit && lag<count){
   double a=0,b=0,cross=0;
   for(int i=lag;i<count;i++){
    double x=signal[i],y=signal[i-lag];
    a+=x*x;b+=y*y;cross+=x*y;
   }
   if(a*b>1e-24)expected=cross/sqrt(a*b);
  }
  if(corr[lag]!=expected)return lag;
 }
 return -1;
}

/* Original frame-by-frame ingestion for exact hop and wrap comparisons. */
int test_push_scalar(SpectralTempo *s,const float *pcm,int frames){
 if(!pcm || frames<0 || frames>48000*16)return 0;
 for(int i=0;i<frames*2;i++)if(!isfinite(pcm[i]))return 0;
 for(int i=0;i<frames;i++){
  int slot=s->frames%TEMPO_FFT;
  s->pcm[0][slot]=pcm[2*i];s->pcm[1][slot]=pcm[2*i+1];s->frames++;
  beat_sample(&s->energy,pcm[2*i],pcm[2*i+1]);
  if(++s->hop==BEAT_HOP){s->hop=0;spectral_hop(s);}
 }
 return 1;
}

/* Use Cutglass's synthetic fixtures at the same stereo S16 interface as
 * the impulse tests. Leave headroom for the sum of the different bands. */
int test_fixture_s16(int16_t *out,int frames,double bpm,int mode){
 if(!out || frames<1 || frames>48000*60)return 0;
 float *pcm=malloc((size_t)frames*2*sizeof(float));
 if(!pcm)return 0;
 fixture(pcm,frames,bpm,mode);
 for(int i=0;i<frames*2;i++)out[i]=(int16_t)lrintf(20480.f*pcm[i]);
 free(pcm);return 1;
}
