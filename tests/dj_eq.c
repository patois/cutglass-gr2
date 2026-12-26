/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdint.h>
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
/* Independent scalar recurrence, including the state at very low levels.
 * Use each sample's actual ramped coefficients for both channels. */
typedef struct {double a,b;} Reference;
static double reference(DJCoefficients c,Reference *s,double input){
 double y=c.b0*input+s->a;
 s->a=c.b1*input-c.a1*y+s->b;
 s->b=c.b2*input-c.a2*y;
 if(fabs(s->a)<1e-24)s->a=0;
 if(fabs(s->b)<1e-24)s->b=0;
 return y;
}
static void stereo_check(void){
 DJEQ e;dj_eq_init(&e);
 Reference states[2][12]={0};
 uint32_t seed=97;
 for(int n=0;n<96000;n++){
  if(n%1391==0 || (n<24000 && n%113==0)){
   dj_eq_set(&e,n%3,sin(.117*n));
   dj_eq_set(&e,3,1+cos(.051*n));
   dj_eq_set(&e,4,n%2);
  }
  float pair[2],original[2];
  for(int ch=0;ch<2;ch++){
   seed=seed*1664525u+1013904223u;
   original[ch]=pair[ch]=n%12000<7000?(float)(seed/2147483648.-1):0;
  }
  dj_eq_process(&e,pair,1);
  for(int ch=0;ch<2;ch++){
   Reference *s=states[ch];double x=original[ch],classic=x;
   for(int i=0;i<3;i++)classic=reference(e.classic[i],s+i,classic);
   double low=reference(e.split[0],s+4,reference(e.split[0],s+3,x));
   double upper=reference(e.split[1],s+6,reference(e.split[1],s+5,x));
   low=reference(e.split[4],s+7,low);
   double mid=reference(e.split[2],s+9,reference(e.split[2],s+8,upper));
   double high=reference(e.split[3],s+11,reference(e.split[3],s+10,upper));
   double iso=low*e.band[0]+mid*e.band[1]+high*e.band[2];
   float expected=(float)((classic+(iso-classic)*e.wet)*e.trim);
   assert(!memcmp(pair+ch,&expected,sizeof expected));
   for(int i=0;i<12;i++){
    DJState *v=i<3?&e.cs[ch/DJ_LANES][i]:&e.is[ch/DJ_LANES][i-3];
    double a[DJ_LANES],b[DJ_LANES];
    memcpy(a,&v->z1,sizeof a);memcpy(b,&v->z2,sizeof b);
    assert(a[ch%DJ_LANES]==s[i].a && b[ch%DJ_LANES]==s[i].b);
   }
  }
 }
 puts("PASS: scalar stereo reference, every filter state, rapid retargets and quiet tails");
}
static void rest_check(double mid){
 DJEQ e,ref;dj_eq_init(&e);
 float x[258]={0},y[258];
 assert(dj_eq_at_rest(&e,x,128));
 assert(!dj_eq_at_rest(&e,x,129));
 for(int i=0;i<256;i++){
  x[i]=1e-32f;assert(!dj_eq_at_rest(&e,x,128));x[i]=0;
 }
 e.cs[0][2].z2+=1e-28;assert(!dj_eq_at_rest(&e,x,128));
 dj_eq_init(&e);e.is[0][8].z1+=1e-28;assert(!dj_eq_at_rest(&e,x,128));
 dj_eq_init(&e);memcpy(&ref,&e,sizeof e);
 int skipped=0;
 for(int k=0;k<512;k++){
  if(k==0 || k==128 || k==256){
   dj_eq_set(&e,4,k==128);dj_eq_set(&ref,4,k==128);
   dj_eq_set(&e,1,mid);dj_eq_set(&ref,1,mid);
   assert(!dj_eq_at_rest(&e,x,128));
  }
  int n=k%2?128:93;
  memset(x,0,sizeof x);
  if(k==12 || k==158 || k==500)x[2*n-1]=.5f;
  memcpy(y,x,sizeof x);
  skipped+=dj_eq_at_rest(&e,x,n);
  dj_eq_process(&e,x,n);dj_eq_filter_block(&ref,y,n);
  assert(!memcmp(x,y,sizeof x) && !memcmp(&e,&ref,sizeof e));
 }
 if(mid==0)assert(skipped>100);
 printf("PASS: %d settled blocks skipped with identical stereo samples, tails and ramp states\n",skipped);
}
int main(void){
 rest_check(0);rest_check(-.72);
 stereo_check();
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
