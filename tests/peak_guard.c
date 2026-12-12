/* SPDX-License-Identifier: MIT */
#include "../app/peak_guard.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
int main(void){
 PeakGuard p={0};double in[2],out[2],history[PEAK_SLOTS][2]={{0}};
 uint32_t random=37;double min_gain=1,max_change=0,previous=1;
 // A deterministic stereo stress stream includes isolated peaks, sustained
 // overload, alternating polarity, silence and a peak on only one channel.
 for(int i=0;i<48000*3;i++){
  random=random*1664525u+1013904223u;
  double value=((int)(random>>16)-32768)/32768.;
  in[0]=i<5000?.4*sin(i*.13):i<20000?(i%997==0?4:.1):i<40000?1.8*value:i<70000?0:.25;
  in[1]=in[0]*-.375;
  int write=p.cursor;history[write][0]=in[0];history[write][1]=in[1];
  int delivered=peak_guard(&p,in,out);
  for(int ch=0;ch<2;ch++){
   assert(isfinite(out[ch]) && fabs(out[ch])<=PEAK_CEILING+1e-12);
   assert(fabs(out[ch]-history[delivered][ch]*p.gain)<1e-12);
   if(i<5000)assert(p.gain==1); // No change below the ceiling.
  }
  assert(fabs(out[1]+out[0]*.375)<1e-12); // Preserve stereo relationship.
  if(i<PEAK_LOOKAHEAD)assert(out[0]==0);
  if(i==PEAK_LOOKAHEAD+1)assert(fabs(out[0]-.4*sin(.13))<1e-12);
  min_gain=fmin(min_gain,p.gain);max_change=fmax(max_change,fabs(p.gain-previous));previous=p.gain;
 }
 assert(min_gain<.3 && p.gain>.999999);
 // Isolated overload starts a ramp before it reaches the delayed output;
 // the gain cannot recover early and let that sample clip.
 PeakGuard pulse={0};
 for(int i=0;i<PEAK_LOOKAHEAD*3;i++){
  in[0]=i==PEAK_LOOKAHEAD?2:0;in[1]=0;peak_guard(&pulse,in,out);
  if(i==PEAK_LOOKAHEAD)assert(pulse.gain<1 && pulse.gain>.98);
  if(i==PEAK_LOOKAHEAD*2)assert(fabs(out[0]-PEAK_CEILING)<1e-12);
 }
 printf("PASS: bounded linked-stereo peaks, exact 64-frame delay, unity below ceiling, isolated-peak deadline, release; largest stress gain step %.6f\n",max_change);
 for(unsigned n=0;n<4;n++){
  int delay=(int[]){1,4,60,PEAK_LOOKAHEAD}[n];
  PeakGuard configured={.lookahead=delay};double samples[2000]={0};
  for(int t=0;t<2000;t++){
   samples[t]=t%137==0?2:.2*sin(t*.13);in[0]=samples[t];in[1]=-in[0]/2;
   peak_guard(&configured,in,out);
   assert(fabs(out[0])<=PEAK_CEILING+1e-12 && fabs(out[1]+out[0]/2)<1e-12);
   double expected=t<delay?0:samples[t-delay]*configured.gain;
   assert(fabs(out[0]-expected)<1e-12);
  }
 }
 puts("PASS: fixed configured guard delays, linked stereo and bounded overload at 1/4/60/64 frames");
}
