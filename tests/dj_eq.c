/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "../app/dj_eq.h"
static double tone(DJEQ *eq,double hz,int silent_right){
 double power=0,other=0;float frames[256];
 for(int block=0;block<750;block++){
  for(int n=0;n<128;n++){double t=(block*128+n)/48000.;frames[n*2]=.1*sin(2*DJ_EQ_PI*hz*t);frames[n*2+1]=silent_right?0:frames[n*2];}
  dj_eq_process(eq,frames,128);
  if(block>=375)for(int n=0;n<128;n++){power+=frames[n*2]*frames[n*2];other+=frames[n*2+1]*frames[n*2+1];assert(isfinite(frames[n*2]));}
 }
 if(silent_right)assert(other==0);else assert(fabs(power-other)<1e-14);
 return sqrt(power/48000.)/(.1/sqrt(2.));
}
static double response(DJCoefficients c,double hz){
 double w=2*DJ_EQ_PI*hz/48000;
 double br=c.b0+c.b1*cos(w)+c.b2*cos(2*w),bi=-c.b1*sin(w)-c.b2*sin(2*w);
 double ar=1+c.a1*cos(w)+c.a2*cos(2*w),ai=-c.a1*sin(w)-c.a2*sin(2*w);
 return sqrt((br*br+bi*bi)/(ar*ar+ai*ai));
}
int main(void){
 for(int kind=0;kind<2;kind++)for(int hz=40;hz<=20000;hz*=2){
  DJEQ e;dj_eq_init(&e);dj_eq_set(&e,4,kind);assert(fabs(tone(&e,hz,1)-1)<2e-6);
 }
 for(int band=0;band<3;band++)for(int sign=-1;sign<=1;sign+=2){
  DJEQ e;dj_eq_init(&e);dj_eq_set(&e,band,sign);
  double hz=band==0?40:band==1?1000:12000;
  double expected=response(dj_classic(band,sign),hz);
  assert(fabs(tone(&e,hz,0)-expected)<2e-6);
  if(band==1)assert(fabs(20*log10(expected)-(sign<0?-26:6))<1e-9);
 }
 DJEQ e;dj_eq_init(&e);
 for(int band=0;band<3;band++)dj_eq_set(&e,band,-1);
 dj_eq_set(&e,4,1);assert(tone(&e,1000,0)==0);
 for(int band=0;band<3;band++){dj_eq_set(&e,band,1);assert(e.position[band]==1);}
 assert(fabs(20*log10(tone(&e,1000,0))-6)<1e-5);
 dj_eq_set(&e,3,0);assert(tone(&e,1000,0)==0);
 dj_eq_init(&e);double last=0,max_step=0;
 for(int n=0;n<48000;n++){
  if(n%777==0){dj_eq_set(&e,n/777%3,(n/777%2)?-1:1);dj_eq_set(&e,4,n/777%2);}
  float x[2]={.03*sin(2*DJ_EQ_PI*1000*n/48000),0};dj_eq_process(&e,x,1);
  assert(isfinite(x[0]) && fabs(x[0])<.3 && x[1]==0);
  double step=fabs(x[0]-last);if(step>max_step)max_step=step;last=x[0];
 }
 assert(max_step<.025);
 double positions[3];memcpy(positions,e.position,sizeof positions);dj_eq_set(&e,4,!e.wet_wanted);assert(!memcmp(positions,e.position,sizeof positions));
 printf("PASS: Classic transfer, stereo independence, flat Isolator sum, full kill/boost, trim mute, continuous retarget/type transitions (max step %.6f)\n",max_step);
 // Standalone processing cost, both stereo decks, warmed designs.
 DJEQ pair[2];for(int i=0;i<2;i++){dj_eq_init(pair+i);dj_eq_set(pair+i,4,1);}
 float block[256],input[256];for(int i=0;i<256;i++)input[i]=.01f*sin(i*.1);
 clock_t start=clock();volatile double sink=0;
 for(int k=0;k<20000;k++){for(int i=0;i<2;i++){memcpy(block,input,sizeof block);dj_eq_process(pair+i,block,128);sink+=block[k%256];}}
 double us=(double)(clock()-start)/CLOCKS_PER_SEC/20000*1e6;
 printf("COST: two stereo EQs %.3f CPU us / 128-frame block (%.3f%% of 2.667 ms); checksum %.9g\n",us,us/26.6666667,sink);
}
