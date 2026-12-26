/* SPDX-License-Identifier: MIT */
#include "../app/peak_guard.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
/* Independent full-window deadline scan, including unity ceilings. */
static void compare_scan(void){
 for(int delay=1;delay<=PEAK_LOOKAHEAD;delay++){
  PeakGuard guard={.lookahead=delay};
  double history[PEAK_SLOTS][2]={{0}},gain=1;
  uint32_t seed=delay;
  for(int n=0;n<32768;n++){
   int write=n%(delay+1),first=(n+1)%(delay+1);
   double *in=history[write],out[2];
   in[0]=n%239==0?2.1:.5;
   in[1]=n%521<100?-1.3-.7*cos(.071*n):.15;
   /* Fill every bit, drain across wrap, then straddle the threshold. */
   if(n>=3000 && n<3200)in[0]=-1.3-.25*sin(.37*n);
   if(n>=3200 && n<3400)in[0]=in[1]=0;
   if(n>=3400){
    in[0]=n%3==0?PEAK_CEILING:nextafter(PEAK_CEILING,n%3==1?1.:0.);
    in[1]=n%67==0?-1.7:0;
   }
   /* Alternate dense overload, straddling the release bound, flat
    * ceilings, sudden attacks, and long recoveries across every wrap. */
   if(n>=4096){
    seed=1664525u*seed+1013904223u;
    double threshold=gain+(1-gain)/32+1e-12;
    int part=n%2048;
    in[1]=0;
    if(part<512)in[0]=1+seed/4294967296.;
    else if(part<768)in[0]=PEAK_CEILING/nextafter(threshold,seed&1?1.:0.);
    else if(part<1024)in[0]=1.7;
    else if(part<1280)in[0]=seed%53==0?6.:PEAK_CEILING/(gain+(1-gain)*(delay+1)/2400);
    else if(part<1536)in[0]=1.01;
    else if(part<1664)in[0]=part%41==0?4.:1.01;
    else in[0]=0;
   }
   /* Nearly flat runs previously kept most slots active. Also place
    * pairs at varying spacings just across the projected gain bound. */
   if(n>=16384){
    int part=n%8192;
    in[1]=0;
    if(part<512)in[0]=1.4+.01*seed/4294967296.;
    else if(part<1024)in[0]=1.4+.01*sin(n*.03);
    else if(part<1536)in[0]=1.4+.05*(n%200)/200;
    else if(part<2048)in[0]=1.4+.05*(200-n%200)/200;
    else{
     int spacing=1+(part-2048)/96;
     int phase=(part-2048)%96;
     double c=.68+.02*cos(spacing);
     double bound=c+(1-c)*spacing/(PEAK_RELEASE_FRAMES-PEAK_SLOTS)+1e-12;
     in[0]=phase==0?PEAK_CEILING/c:0;
     if(phase==spacing)in[1]=-PEAK_CEILING/nextafter(bound,n>=24576?1.:0.);
    }
   }
   double step=(1-gain)/2400;
   for(int k=0;k<=delay;k++){
    double *v=history[(first+k)%(delay+1)];
    double peak=fmax(fabs(v[0]),fabs(v[1]));
    double ceiling=peak>PEAK_CEILING?PEAK_CEILING/peak:1;
    step=fmin(step,(ceiling-gain)/(k+1));
   }
   gain=fmax(0,fmin(1,gain+step));
   assert(peak_guard(&guard,in,out)==first);
   assert(guard.gain==gain);
   for(int ch=0;ch<2;ch++)assert(out[ch]==history[first][ch]*gain);
  }
 }
}
int main(void){
 compare_scan();
 /* A second, slightly quieter overload cannot beat the first deadline.
  * For a stronger one keep both while attacking. During recovery the
  * later, tighter ceiling alone is enough. */
 for(int recovering=0;recovering<=1;recovering++){
  PeakGuard pair={.ready=1,.gain=recovering?.5:1,.lookahead=60};
  double in[2]={PEAK_CEILING/.51,0},out[2];
  peak_guard(&pair,in,out);
  assert(pair.pending==(UINT64_C(1)<<59));
  PeakGuard quieter=pair;
  in[0]=PEAK_CEILING/.511;
  peak_guard(&quieter,in,out);
  assert(quieter.pending==(UINT64_C(1)<<58));
  in[0]=PEAK_CEILING/.509;
  peak_guard(&pair,in,out);
  assert(pair.pending==((UINT64_C(1)<<59)|(recovering?0:UINT64_C(1)<<58)));
 }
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
