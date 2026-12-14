/* SPDX-License-Identifier: MIT */
#include "../app/hf_limiter.h"
#include "../app/peak_guard.h"
#include <assert.h>
#include <stdio.h>
#define RATE 48000
#define TAU 6.28318530717958647692
static double tone(double hz,int n){return sin(TAU*hz*n/RATE);}
static void unity_and_bypass(void){
 const double frequencies[]={30,100,1000,4000,10000,20000};
 for(unsigned k=0;k<sizeof(frequencies)/sizeof(*frequencies);k++){
  HFLimiter h;hf_init(&h);double in_power=0,out_power=0;
  for(int n=0;n<RATE;n++){
   double input=.03*tone(frequencies[k],n),stereo[2]={input,-input*.5};
   hf_process(&h,stereo);assert(stereo[0]==input && stereo[1]==-input*.5);
  }
  h.enabled=1;
  for(int n=0;n<RATE;n++){
   double input=.03*tone(frequencies[k],n),stereo[2]={input,-input*.5};hf_process(&h,stereo);
   assert(isfinite(stereo[0]) && fabs(stereo[1]+.5*stereo[0])<1e-12);
   if(n>RATE/2){in_power+=input*input;out_power+=stereo[0]*stereo[0];}
  }
  assert(fabs(sqrt(out_power/in_power)-1)<.001);assert(h.gain==1);
 }
}
static void energy_and_stereo(void){
 for(int loud=0;loud<2;loud++){
  HFLimiter h;hf_init(&h);h.enabled=1;double power=0;
  for(int n=0;n<RATE;n++){
   double x=.8*tone(10000,n),stereo[2]={x*(loud==0?1:.5),x*(loud==1?1:.5)};
   hf_process(&h,stereo);
   assert(fabs(stereo[1-loud]-.5*stereo[loud])<1e-12);
   if(n>=RATE/2)power+=stereo[loud]*stereo[loud];
  }
  double rms=sqrt(power/(RATE/2));assert(rms<.14 && rms>.10);
  printf("10 kHz loud channel %d: %.6f RMS (input %.6f), gain %.6f\n",loud,rms,.8/sqrt(2.),h.gain);
 }
 HFLimiter h;hf_init(&h);h.enabled=1;double bass_s=0,bass_c=0,high_s=0,high_c=0;
 for(int n=0;n<RATE*2;n++){
  double stereo[2]={.2*tone(100,n)+.7*tone(10000,n),0};hf_process(&h,stereo);
  assert(stereo[1]==0);
  if(n>=RATE){
   bass_s+=stereo[0]*tone(100,n);bass_c+=stereo[0]*cos(TAU*100*n/RATE);
   high_s+=stereo[0]*tone(10000,n);high_c+=stereo[0]*cos(TAU*10000*n/RATE);
  }
 }
 double bass=2*hypot(bass_s,bass_c)/RATE,high=2*hypot(high_s,high_c)/RATE;
 assert(fabs(bass-.2)<.0001);assert(high<.20 && high>.14);
 printf("Mixed 100 Hz / 10 kHz: bass amplitude %.6f (input .2), treble %.6f (input .7)\n",bass,high);
}
static void transitions_and_recovery(void){
 HFLimiter h;hf_init(&h);double last=0,previous=0,w=TAU*1000/RATE,max_residual=0;
 for(int n=0;n<RATE;n++){
  if(n%2400==1200)h.enabled=!h.enabled;
  double stereo[2]={.1*tone(1000,n),0};hf_process(&h,stereo);
  if(n>1000){double residual=fabs(stereo[0]-2*cos(w)*last+previous);if(residual>max_residual)max_residual=residual;}
  previous=last;last=stereo[0];
 }
 assert(max_residual<.001);
 h.enabled=1;
 for(int n=0;n<RATE/10;n++){double stereo[2]={.9*tone(10000,n),0};hf_process(&h,stereo);}
 assert(h.gain<.3);
 for(int n=0;n<RATE;n++){double stereo[2]={0,0};hf_process(&h,stereo);assert(isfinite(stereo[0]));}
 assert(h.gain>.9999);
 h.enabled=0;
 for(int n=0;n<1000;n++){double stereo[2]={.1,-.2};hf_process(&h,stereo);if(n>500)assert(stereo[0]==.1 && stereo[1]==-.2);}
 printf("Toggle transient residual %.9f; silent recovery and exact bypass pass\n",max_residual);
}
static void bursts_and_peak_stage(void){
 HFLimiter h;hf_init(&h);h.enabled=1;double dry=0,wet=0;
 for(int n=0;n<RATE/5;n++){
  double input=n>=RATE/10 && n<RATE/10+960?.8*tone(10000,n):0;
  double stereo[2]={input,-input};hf_process(&h,stereo);
  if(n>=RATE/10 && n<RATE/10+1200){dry+=input*input;wet+=stereo[0]*stereo[0];}
 }
 assert(wet<dry*.2);
 PeakGuard guard={0};int reduced=0;
 for(int n=0;n<RATE/5;n++){
  double stereo[2]={2*tone(100,n)+.8*tone(10000,n),-2*tone(100,n)},out[2];
  hf_process(&h,stereo);peak_guard(&guard,stereo,out);
  for(int ch=0;ch<2;ch++)assert(isfinite(out[ch]) && fabs(out[ch])<=PEAK_CEILING+1e-12);
  reduced|=guard.gain<.99;
 }
 assert(reduced);printf("20 ms treble burst output/input energy %.6f; following peak guard bounds low-band overload\n",wet/dry);
}
int main(void){unity_and_bypass();energy_and_stereo();transitions_and_recovery();bursts_and_peak_stage();puts("PASS: HF energy reduction, bass preservation, stereo linkage, unity response, smooth toggles, recovery and exact bypass");}
