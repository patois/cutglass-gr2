/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Stereo DJ EQ at 48 kHz. UI-side coefficient preparation; no allocation or
 * coefficient design in the audio path. Shared positions feed both designs.
 */
#ifndef CUTGLASS_DJ_EQ_H
#define CUTGLASS_DJ_EQ_H
#define DJ_EQ_RAMP 960
#define DJ_EQ_PI 3.14159265358979323846
typedef struct {double b0,b1,b2,a1,a2;} DJCoefficients;
/* Both channels use the same coefficient trajectory. Pair only the
 * channels, keeping the time recurrence and double precision intact. */
#if defined(__aarch64__) && !defined(CUTGLASS_SCALAR_EQ)
#include <arm_neon.h>
typedef float64x2_t DJSignal;
enum {DJ_LANES=2};
static inline DJSignal dj_read(const float *p){return vcvt_f64_f32(vld1_f32(p));}
static inline void dj_write(float *p,DJSignal x){vst1_f32(p,vcvt_f32_f64(x));}
static inline DJSignal dj_quiet(DJSignal x){
 uint64x2_t quiet=vcltq_f64(vabsq_f64(x),vdupq_n_f64(1e-24));
 return vbslq_f64(quiet,vdupq_n_f64(0),x);
}
#else
typedef double DJSignal;
enum {DJ_LANES=1};
static inline DJSignal dj_read(const float *p){return *p;}
static inline void dj_write(float *p,DJSignal x){*p=(float)x;}
static inline DJSignal dj_quiet(DJSignal x){return fabs(x)<1e-24?0:x;}
#endif
typedef struct {DJSignal z1,z2;} DJState;
typedef struct {
 DJCoefficients classic[3],wanted[3],step[3],split[5];
 DJState cs[2/DJ_LANES][3],is[2/DJ_LANES][9];
 double position[3],band[3],band_wanted[3],band_step[3];
 double trim,trim_wanted,trim_step,wet,wet_wanted,wet_step;
 int remaining;
} DJEQ;
static DJCoefficients dj_normal(double b0,double b1,double b2,double a0,double a1,double a2){
 return (DJCoefficients){b0/a0,b1/a0,b2/a0,a1/a0,a2/a0};
}
static DJCoefficients dj_classic(int band,double position){
 double db=position*(position<0?26:6),A=pow(10,db/40),w=2*DJ_EQ_PI*(band==0?250:band==1?1000:2500)/48000;
 double c=cos(w),s=sin(w),alpha=s/(2*.7071067811865476),beta=2*sqrt(A)*alpha;
 if(band==1)return dj_normal(1+alpha*A,-2*c,1-alpha*A,1+alpha/A,-2*c,1-alpha/A);
 if(band==0)return dj_normal(A*((A+1)-(A-1)*c+beta),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-beta),(A+1)+(A-1)*c+beta,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-beta);
 return dj_normal(A*((A+1)+(A-1)*c+beta),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-beta),(A+1)-(A-1)*c+beta,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-beta);
}
static DJCoefficients dj_split(double hz,int high){
 double w=2*DJ_EQ_PI*hz/48000,c=cos(w),a=sin(w)/sqrt(2.);
 return high?dj_normal((1+c)/2,-1-c,(1+c)/2,1+a,-2*c,1-a):dj_normal((1-c)/2,1-c,(1-c)/2,1+a,-2*c,1-a);
}
static void dj_eq_init(DJEQ *e){
 memset(e,0,sizeof(*e));e->trim=e->trim_wanted=1;
 for(int i=0;i<3;i++){e->classic[i]=e->wanted[i]=dj_classic(i,0);e->band[i]=e->band_wanted[i]=1;}
 e->split[0]=dj_split(250,0);e->split[1]=dj_split(250,1);
 e->split[2]=dj_split(2500,0);e->split[3]=dj_split(2500,1);
 DJCoefficients c=e->split[2];e->split[4]=(DJCoefficients){c.a2,c.a1,1,c.a1,c.a2};
}
static void dj_eq_ramp(DJEQ *e){
 e->remaining=DJ_EQ_RAMP;
 for(int i=0;i<3;i++){
  DJCoefficients a=e->classic[i],b=e->wanted[i];
  e->step[i]=(DJCoefficients){(b.b0-a.b0)/DJ_EQ_RAMP,(b.b1-a.b1)/DJ_EQ_RAMP,(b.b2-a.b2)/DJ_EQ_RAMP,(b.a1-a.a1)/DJ_EQ_RAMP,(b.a2-a.a2)/DJ_EQ_RAMP};
  e->band_step[i]=(e->band_wanted[i]-e->band[i])/DJ_EQ_RAMP;
 }
 e->trim_step=(e->trim_wanted-e->trim)/DJ_EQ_RAMP;e->wet_step=(e->wet_wanted-e->wet)/DJ_EQ_RAMP;
}
static void dj_eq_set(DJEQ *e,int parameter,double value){
 if(!isfinite(value) || parameter<0 || parameter>4)return;
 if(parameter<3){
  value=fmax(-1,fmin(1,value));e->position[parameter]=value;e->wanted[parameter]=dj_classic(parameter,value);
  e->band_wanted[parameter]=value<0?(1+value)*(1+value):pow(10,6*value/20);
 }else if(parameter==3)e->trim_wanted=fmax(0,fmin(2,value));
 else e->wet_wanted=value>=.5;
 dj_eq_ramp(e);
}
static inline DJSignal dj_filter(DJCoefficients c,DJState *s,DJSignal x){
 DJSignal y=c.b0*x+s->z1;s->z1=c.b1*x-c.a1*y+s->z2;s->z2=c.b2*x-c.a2*y;
 s->z1=dj_quiet(s->z1);
 s->z2=dj_quiet(s->z2);
 return y;
}
static inline DJSignal dj_pair(DJCoefficients c,DJState *s,DJSignal x){return dj_filter(c,s+1,dj_filter(c,s,x));}
static void dj_eq_filter_block(DJEQ *e,float *stereo,int frames){
 for(int n=0;n<frames;n++){
  if(e->remaining){
   if(!--e->remaining){for(int i=0;i<3;i++){e->classic[i]=e->wanted[i];e->band[i]=e->band_wanted[i];}e->trim=e->trim_wanted;e->wet=e->wet_wanted;}
   else{
    for(int i=0;i<3;i++){
     DJCoefficients *a=e->classic+i,b=e->step[i];a->b0+=b.b0;a->b1+=b.b1;a->b2+=b.b2;a->a1+=b.a1;a->a2+=b.a2;e->band[i]+=e->band_step[i];
    }
    e->trim+=e->trim_step;e->wet+=e->wet_step;
   }
  }
  for(int group=0;group<2/DJ_LANES;group++){
   float *frame=stereo+n*2+group*DJ_LANES;
   DJSignal x=dj_read(frame),classic=x;
   for(int i=0;i<3;i++)classic=dj_filter(e->classic[i],&e->cs[group][i],classic);
   DJState *s=e->is[group];
   DJSignal low=dj_pair(e->split[0],s,x),upper=dj_pair(e->split[1],s+2,x);
   low=dj_filter(e->split[4],s+4,low);
   DJSignal mid=dj_pair(e->split[2],s+5,upper),high=dj_pair(e->split[3],s+7,upper);
   DJSignal iso=low*e->band[0]+mid*e->band[1]+high*e->band[2];
   dj_write(frame,(classic+(iso-classic)*e->wet)*e->trim);
  }
 }
}
/* A stopped deck can still ring, and the unselected design must stay
 * ready for an EQ switch. Skip only a fully settled block of exact zeros.
 * Larger offline buffers use the same full recurrence as before. */
static inline int dj_eq_at_rest(const DJEQ *e,const float *stereo,int frames){
 static const float silence[128*2];
 static const DJState empty[2/DJ_LANES][9];
 return frames>0 && frames<=128 && !e->remaining && stereo[0]==0 &&
        !memcmp(stereo,silence,2*frames*sizeof(float)) &&
        !memcmp(e->cs,empty,sizeof(e->cs)) && !memcmp(e->is,empty,sizeof(e->is));
}
static void dj_eq_process(DJEQ *e,float *stereo,int frames){
 if(!dj_eq_at_rest(e,stereo,frames))dj_eq_filter_block(e,stereo,frames);
}
#endif
