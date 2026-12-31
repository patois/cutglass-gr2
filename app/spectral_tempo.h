/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_SPECTRAL_TEMPO_H
#define CUTGLASS_SPECTRAL_TEMPO_H
/* Original radix-two FFT / positive spectral flux. Worker only: no allocation,
 * FFT or period search is added to capture, reconstruction or output callbacks.
 * 2048 source samples, Hann window, 480-sample hop, stereo power before flux.
 * Whitening is an explicit analysis option for benchmarks, off by default. */
#include "pcm_finite.h"
#define TEMPO_FFT 2048
typedef struct {
 /* One private FFT plan per worker. Consecutive stages use 1, 2, ...
  * rotations at offsets 0, 1, 3, ... without shared initialization. */
 uint16_t reversed[TEMPO_FFT];
 double real[TEMPO_FFT-1],imag[TEMPO_FFT-1];
 float pcm[2][TEMPO_FFT],features[4][TEMPO_HISTORY];
 double window[TEMPO_FFT],previous[TEMPO_FFT/2+1],floor[TEMPO_FFT/2+1],level[3];
 double noise_previous,noise_level;BeatFeatures energy;uint64_t frames,ticks;int hop,whiten;
 float *model_pcm;uint64_t generation;int direct_pulse;double bass_support; /* Worker-owned snapshot. */
 struct LivePulse *pulse; /* Optional, allocated only for a LIVE capture. */
} SpectralTempo;
static void spectral_init(SpectralTempo *s,int whiten){
 memset(s,0,sizeof(*s));s->whiten=whiten;
 for(int i=0;i<TEMPO_FFT;i++)s->window[i]=.5-.5*cos(6.283185307179586*i/(TEMPO_FFT-1));
 for(int i=1,j=0;i<TEMPO_FFT;i++){
  int bit=TEMPO_FFT>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;
  s->reversed[i]=(uint16_t)j;
 }
 for(int length=2;length<=TEMPO_FFT;length*=2){
  double angle=-6.283185307179586/length,wr=cos(angle),wi=sin(angle);
  double ar=1,ai=0;
  for(int j=0;j<length/2;j++){
   int at=length/2-1+j;
   s->real[at]=ar;s->imag[at]=ai;
   double next=ar*wr-ai*wi;ai=ar*wi+ai*wr;ar=next;
  }
 }
}
static void spectral_reset(SpectralTempo *s){
 struct LivePulse *pulse=s->pulse;
 float *pcm=s->model_pcm;uint64_t generation=s->generation+1;int whiten=s->whiten;
 spectral_init(s,whiten);s->pulse=pulse;s->model_pcm=pcm;s->generation=generation;
}
static void spectral_fft_middle(const SpectralTempo *restrict s,double *restrict re,double *restrict im){
 for(int length=8;length<TEMPO_FFT;length*=2){
  for(int start=0;start<TEMPO_FFT;start+=length){
#if defined(__aarch64__)
   /* Every middle stage has a multiple of four butterflies per group.
    * Pair adjacent bins using the scalar expression order and precision. */
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC unroll 2
#endif
   for(int j=0;j<length/2;j+=2){
    int lo=start+j,hi=lo+length/2,at=length/2-1+j;
    float64x2_t ar=vld1q_f64(s->real+at),ai=vld1q_f64(s->imag+at);
    float64x2_t x=vld1q_f64(re+hi),y=vld1q_f64(im+hi);
    float64x2_t r=x*ar-y*ai,q=x*ai+y*ar;
    float64x2_t a=vld1q_f64(re+lo),b=vld1q_f64(im+lo);
    vst1q_f64(re+hi,vsubq_f64(a,r));vst1q_f64(im+hi,vsubq_f64(b,q));
    vst1q_f64(re+lo,vaddq_f64(a,r));vst1q_f64(im+lo,vaddq_f64(b,q));
   }
#else
   for(int j=0;j<length/2;j++){
    int lo=start+j,hi=lo+length/2,at=length/2-1+j;
    double ar=s->real[at],ai=s->imag[at];
    double r=re[hi]*ar-im[hi]*ai,q=re[hi]*ai+im[hi]*ar;
    re[hi]=re[lo]-r;im[hi]=im[lo]-q;re[lo]+=r;im[lo]+=q;
   }
#endif
  }
 }
}
static void spectral_hop(SpectralTempo *s){
 double power[TEMPO_FFT/2+1],re[TEMPO_FFT],im[TEMPO_FFT];
 /* Compare the complete overlapping window, including the previous
  * chunk. Equal channels have identical power at every frequency. */
 int mono=!memcmp(s->pcm[0],s->pcm[1],sizeof(s->pcm[0]));
 static const float silence[TEMPO_FFT]={0};
 /* Silence still advances history, adaptive floors and model input. */
 int transforms=mono?1:2;
 if(mono && !memcmp(s->pcm[0],silence,sizeof(silence)))transforms=0;
 for(int ch=0;ch<transforms;ch++){
  /* One silent side contributes zero power. Keep the stereo divisor
   * and initialize the sum if the left transform is skipped. */
  if(!mono && !memcmp(s->pcm[ch],silence,sizeof(silence))){
   if(!ch)memset(power,0,sizeof(power));
   continue;
  }
  /* Pair the two halves, then combine the quarter-window pair
   * with the same plan rotation as the length-four butterfly. */
  for(int i=0;i<TEMPO_FFT/4;i++){
   int slot=(int)((s->frames+i)%TEMPO_FFT),at=s->reversed[i];
   int next=(slot+TEMPO_FFT/4)%TEMPO_FFT;
   double a=s->pcm[ch][slot]*s->window[i];
   double b=s->pcm[ch][slot^(TEMPO_FFT/2)]*s->window[i+TEMPO_FFT/2];
   double c=s->pcm[ch][next]*s->window[i+TEMPO_FFT/4];
   double d=s->pcm[ch][next^(TEMPO_FFT/2)]*s->window[i+3*TEMPO_FFT/4];
   double r=(c-d)*s->real[2],q=(c-d)*s->imag[2];
   re[at]=(a+b)+(c+d);re[at+2]=(a+b)-(c+d);
   re[at+1]=(a-b)+r;re[at+3]=(a-b)-r;
   im[at]=im[at+2]=0;im[at+1]=q;im[at+3]=-q;
  }
  spectral_fft_middle(s,re,im);
  /* Only bins 1..N/2 contribute to flux. Form the final positive
   * frequencies directly. The first butterfly supplies Nyquist. */
  int half=TEMPO_FFT/2;
  int i=1;
#if defined(__aarch64__)
  /* Paired positive bins use the same precision as the middle stages.
   * Finish the odd bin and Nyquist separately. */
  for(;i+1<half;i+=2){
   float64x2_t ar=vld1q_f64(s->real+half-1+i),ai=vld1q_f64(s->imag+half-1+i);
   float64x2_t a=vld1q_f64(re+half+i),b=vld1q_f64(im+half+i);
   float64x2_t r=a*ar-b*ai,q=a*ai+b*ar;
   float64x2_t x=vld1q_f64(re+i)+r,y=vld1q_f64(im+i)+q;
   float64x2_t prior=ch?vld1q_f64(power+i):vdupq_n_f64(0.);
   vst1q_f64(power+i,prior+(mono?1.:.5)*(x*x+y*y));
  }
#endif
  for(;i<half;i++){
   double ar=s->real[half-1+i],ai=s->imag[half-1+i];
   double r=re[half+i]*ar-im[half+i]*ai,q=re[half+i]*ai+im[half+i]*ar;
   double x=re[i]+r,y=im[i]+q;
   power[i]=(ch?power[i]:0.)+(mono?1.:.5)*(x*x+y*y);
  }
  double x=re[0]-re[half],y=im[0]-im[half];
  power[half]=(ch?power[half]:0.)+(mono?1.:.5)*(x*x+y*y);
 }
 /* Integer boundaries are the first bin at or above each frequency
  * on the 48 kHz source clock. */
 enum {bass_end=(180*TEMPO_FFT+47999)/48000,mid_end=(1800*TEMPO_FFT+47999)/48000,
       noise_start=(600*TEMPO_FFT+47999)/48000,noise_end=(5000*TEMPO_FFT+47999)/48000};
 double flux[3]={0};
 const int bins[3]={bass_end-1,mid_end-bass_end,TEMPO_FFT/2+1-mid_end};
 if(!transforms){
  /* Power is zero throughout the window. A fall to zero adds no
   * positive flux, but the whitening floor still decays every hop. */
  for(int i=1;i<=TEMPO_FFT/2;i++)s->floor[i]+=.02*(0.-s->floor[i]);
  memset(s->previous+1,0,sizeof(s->previous)-sizeof(s->previous[0]));
 }else for(int i=1;i<=TEMPO_FFT/2;i++){
  double magnitude=sqrt(power[i])/TEMPO_FFT;
  s->floor[i]+=.02*(magnitude-s->floor[i]);
  int band=i<bass_end?0:i<mid_end?1:2;
  double scaled=magnitude*(s->whiten?1/fmax(.001,s->floor[i]):100);
  double value=log1p(band==0?scaled*scaled:scaled);
  flux[band]+=fmax(0,value-s->previous[i]);s->previous[i]=value;
 }
 /* Geometric midrange power suppresses isolated tonal bins while retaining
  * broadband percussion. Its positive energy change supplies a possible
  * backbeat; other instruments must corroborate the implied beat level. */
 double logs=0;
 for(int i=noise_start;i<noise_end;i++){
  logs+=log(1e-12+(transforms?power[i]:0.)/(TEMPO_FFT*(double)TEMPO_FFT));
 }
 double noise=exp(logs/(noise_end-noise_start)),attack=fmax(0,noise-s->noise_previous);
 s->noise_previous=noise;s->noise_level+=.02*(attack-s->noise_level);
 int slot=s->ticks%TEMPO_HISTORY,energy_slot=(s->energy.ticks-1)%BEAT_HISTORY;
 s->features[0][slot]=0;
 for(int band=0;band<3;band++){
  double f=flux[band]/bins[band];s->level[band]+=.02*(f-s->level[band]);
  /* Keep the bass activity floor: normalizing faint hat leakage into a full
   * bass vote invents subdivisions. Treble flux retains quieter percussion;
   * the correlated aggregate keeps its original half-vote profile. */
  double energy=s->energy.bands[band][energy_slot];
  double hybrid=.5*energy+.5*f/(.01+s->level[band]);
  s->features[band+1][slot]=(float)(f/((band==0?.01:.0001)+s->level[band]));
  s->features[0][slot]+=(float)(hybrid*(band==0?1:band==1?.8:.6));
 }
 s->features[2][slot]=(float)(attack/(1e-8+s->noise_level));
 s->ticks++;
}
static int spectral_push(SpectralTempo *s,const float *pcm,int frames){
 if(!pcm || frames<0 || frames>48000*16)return 0;
 /* Reject a corrupt chunk atomically, without poisoning future history. */
 if(!pcm_samples_finite(pcm,frames*2))return 0;
 /* Keep each transfer within one FFT hop and both circular buffers.
  * Only the final sample of a hop needs the complete stereo history. */
 while(frames){
  int slot=s->frames%TEMPO_FFT,n=BEAT_HOP-s->hop;
  if(n>frames)n=frames;
  if(n>TEMPO_FFT-slot)n=TEMPO_FFT-slot;
  if(s->model_pcm){
   int at=(int)(s->frames%(48000*16));
   if(n>48000*16-at)n=48000*16-at;
   memcpy(s->model_pcm+2*at,pcm,2*n*sizeof(float));
  }
  int i=0;
#if defined(__aarch64__)
  for(;i<=n-4;i+=4){
   float32x4x2_t pair=vld2q_f32(pcm+2*i);
   vst1q_f32(s->pcm[0]+slot+i,pair.val[0]);
   vst1q_f32(s->pcm[1]+slot+i,pair.val[1]);
  }
#endif
  for(;i<n;i++){
   s->pcm[0][slot+i]=pcm[2*i];s->pcm[1][slot+i]=pcm[2*i+1];
  }
  for(int j=0;j<n;j++)beat_sample(&s->energy,pcm[2*j],pcm[2*j+1]);
  pcm+=2*n;frames-=n;s->frames+=n;s->hop+=n;
  if(s->hop==BEAT_HOP){s->hop=0;spectral_hop(s);}
 }
 return 1;
}
static double spectral_result(SpectralTempo *s,double *confidence,TempoResult *result){
 float features[4][TEMPO_HISTORY];int count=(int)fmin(s->ticks,TEMPO_HISTORY);
 for(int b=0;b<4;b++)for(int i=0;i<count;i++)features[b][i]=s->features[b][(s->ticks-count+i)%TEMPO_HISTORY];
 TempoResult local;TempoResult *out=result?result:&local;
 double value=tempo_multiband_result_mode(features,count,confidence,out,2);s->direct_pulse=out->direct_pulse;s->bass_support=out->bass_support;
 return value;
}
#endif
