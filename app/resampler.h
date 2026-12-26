/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Symmetric, speed-dependent windowed-sinc interpolation. Coefficients are
 * prepared before audio workers start; rendering allocates no memory. */
#ifndef CUTGLASS_RESAMPLER_H
#define CUTGLASS_RESAMPLER_H
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
#define FILTER_BANDS 64
#define FILTER_PHASES 128
#define FILTER_BASE_TAPS 64
#define FILTER_MAX_SPEED 64.0

typedef struct {int taps,phases;float *coeff;} FilterBank;
static FilterBank filter_banks[FILTER_BANDS];
static pthread_once_t filter_once=PTHREAD_ONCE_INIT;
static int filters_ready;
static void filters_init(void){
 const double pi=3.14159265358979323846;
 for(int band=0;band<FILTER_BANDS;band++){
  double ratio=exp(log(FILTER_MAX_SPEED)*band/(FILTER_BANDS-1));
  int taps=2*(int)ceil(FILTER_BASE_TAPS*ratio/2);
  FilterBank *bank=&filter_banks[band];bank->taps=taps;
  /* The kernel narrows in frequency as its source support grows. Preserve
   * at least 256 phase intervals per output sample above 2x, retaining the
   * original 128-phase grid below it. This bounds source-phase spacing by
   * the normalized cutoff rather than wasting 128 phases at every speed.
   * Tap count, window, cutoff and normalization are unchanged. */
  bank->phases=(int)fmin(FILTER_PHASES,ceil(2*FILTER_PHASES/ratio));
  bank->coeff=calloc((size_t)(bank->phases+1)*taps,sizeof(float));
  if(!bank->coeff)goto failed;
  for(int phase=0;phase<=bank->phases;phase++){
   double fraction=phase/(double)bank->phases,sum=0;
   for(int tap=0;tap<taps;tap++){
    double x=tap-(taps/2-1)-fraction;
    double w=x/(taps/2.0);
    double window=fabs(w)<1?.42+.5*cos(pi*w)+.08*cos(2*pi*w):0;
    double cutoff=.46/ratio;
    double value=(fabs(x)<1e-12?2*cutoff:sin(2*pi*cutoff*x)/(pi*x))*window;
    bank->coeff[phase*taps+tap]=(float)value;sum+=value;
   }
   for(int tap=0;tap<taps;tap++)bank->coeff[phase*taps+tap]/=(float)sum;
  }
 }
 filters_ready=1;return;
 failed:
 for(int band=0;band<FILTER_BANDS;band++){free(filter_banks[band].coeff);filter_banks[band].coeff=NULL;}
}
static int filters_prepare(void){pthread_once(&filter_once,filters_init);return filters_ready;}

#if defined(__aarch64__)
static inline double filter_sum4(float32x4_t v){
 return (double)vgetq_lane_f32(v,0)+vgetq_lane_f32(v,1)+vgetq_lane_f32(v,2)+vgetq_lane_f32(v,3);
}
#endif
static inline void filter_contiguous(const float *samples,const float *a,const float *b,
 int count,double fraction,double *left,double *right){
 int i=0;
 #if defined(__aarch64__)
 // Convolve both adjacent phase kernels, then interpolate their outputs.
 // Linearity avoids interpolating and duplicating weights for every stereo
 // source frame. Keep independent accumulators and reduce in double.
 float32x4_t al=vdupq_n_f32(0),ar=al,bl=al,br=al;
 for(;i+3<count;i+=4){
  float32x4_t av=vld1q_f32(a+i),bv=vld1q_f32(b+i);
  float32x4x2_t audio=vld2q_f32(samples+i*2);
  al=vfmaq_f32(al,audio.val[0],av);ar=vfmaq_f32(ar,audio.val[1],av);
  bl=vfmaq_f32(bl,audio.val[0],bv);br=vfmaq_f32(br,audio.val[1],bv);
 }
 double la=filter_sum4(al);
 double ra=filter_sum4(ar);
 double lb=filter_sum4(bl);
 double rb=filter_sum4(br);
 *left+=la+fraction*(lb-la);*right+=ra+fraction*(rb-ra);
 #endif
 for(;i<count;i++){
  double weight=a[i]+fraction*(b[i]-a[i]);
  *left+=samples[i*2]*weight;*right+=samples[i*2+1]*weight;
 }
}

static void filter_bank_stereo(const FilterBank *bank,const float *ring,int capacity,
 uint64_t first,uint64_t last,double position,float result[2]){
 int64_t center=(int64_t)floor(position);
 double phase=(position-floor(position))*bank->phases;
 int p=(int)phase;double f=phase-p;
 const float *a=bank->coeff+p*bank->taps,*b=a+bank->taps;
 double left=0,right=0;
 int64_t start=center-(bank->taps/2-1);
 if(start>=(int64_t)first && start+bank->taps-1<=(int64_t)last){
  // Retained interior windows need one ring modulo, not one per tap. Split
  // the wrapped window into contiguous spans; keep sample chronology and
  // the same double accumulators across the seam.
  int offset=(int)((uint64_t)start%(uint64_t)capacity),tap=0;
  #if defined(__aarch64__)
  // On the phase grid at normal speed the second kernel has zero weight.
  // Keep the four independent tap chains and the same double reduction.
  if(f==0 && bank->taps==FILTER_BASE_TAPS && capacity-offset>=FILTER_BASE_TAPS){
   const float *samples=ring+(size_t)offset*2;
   float32x4_t l=vdupq_n_f32(0),r=l;
   for(int i=0;i<FILTER_BASE_TAPS;i+=4){
    float32x4_t w=vld1q_f32(a+i);
    float32x4x2_t audio=vld2q_f32(samples+i*2);
    l=vfmaq_f32(l,audio.val[0],w);r=vfmaq_f32(r,audio.val[1],w);
   }
   result[0]=(float)filter_sum4(l);result[1]=(float)filter_sum4(r);
   return;
  }
  #endif
  while(tap<bank->taps){
   int count=bank->taps-tap;if(count>capacity-offset)count=capacity-offset;
   const float *samples=ring+(size_t)offset*2;
   filter_contiguous(samples,a+tap,b+tap,count,f,&left,&right);
   tap+=count;offset=0;
  }
 }else{
  // Keep the double tap order at retained edges. A fixed endpoint uses
  // stride zero. Split the real samples only at the physical ring seam.
  for(int tap=0;tap<bank->taps;){
   int64_t source=start+tap;
   int count=bank->taps-tap,stride=0;
   uint64_t index;
   if(source<(int64_t)first){
    index=first;
    if(source+count>(int64_t)first)count=(int)((int64_t)first-source);
   }else if(source>=(int64_t)last)index=last;
   else{
    index=(uint64_t)source;stride=2;
    if(last-index<(uint64_t)count)count=(int)(last-index);
   }
   int offset=(int)(index%(uint64_t)capacity);
   if(stride && count>capacity-offset)count=capacity-offset;
   const float *samples=ring+(size_t)offset*2;
   int end=tap+count;
   for(;tap<end;tap++,samples+=stride){
    double weight=a[tap]+f*(b[tap]-a[tap]);
    left+=samples[0]*weight;right+=samples[1]*weight;
   }
  }
 }
 result[0]=(float)left;result[1]=(float)right;
}
/* Keep the fractional band for the actual convolution. A rejected
 * overspeed jump still needs conservative cache support. */
static inline double filter_band(double velocity){
 double speed=fabs(velocity);
 if(speed<=1)return 0;
 if(!(speed<FILTER_MAX_SPEED))return FILTER_BANDS-1;
 return log(speed)/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
}
static inline int filter_band_support(double band){
 int upper=(int)band+1;if(upper>=FILTER_BANDS)upper=FILTER_BANDS-1;
 return filter_banks[upper].taps/2+1;
}
static inline int filter_support(double velocity){
 /* The live monitor servo stays within 0.2% of unity. Both sides
  * use the same second-bank support up to the first band boundary. */
 if(fabs(velocity)<=1.002)return filter_banks[1].taps/2+1;
 return filter_band_support(filter_band(velocity));
}
#if defined(__aarch64__)
static inline float32x4_t filter_rotate(float32x4_t v,int shift){
 switch(shift){case 1:return vextq_f32(v,v,1);case 2:return vextq_f32(v,v,2);case 3:return vextq_f32(v,v,3);default:return v;}
}
/* One source traversal, with each bank's original four-lane sums. A bank
 * starting partway through a source vector rotates its lanes back before
 * reduction; its original scalar tail remains outside those sums. */
static int filter_banks_pair(const FilterBank *lo,const FilterBank *hi,const float *ring,
 int capacity,uint64_t first,uint64_t last,double position,float low[2],float high[2]){
 int64_t center=(int64_t)floor(position),start=center-(hi->taps/2-1);
 if(start<(int64_t)first || start+hi->taps-1>(int64_t)last)return 0;
 int offset=(int)((uint64_t)start%(uint64_t)capacity);
 if(hi->taps>capacity-offset)return 0;
 int edge=(hi->taps-lo->taps)/2,nlo=lo->taps/4*4,nhi=hi->taps/4*4;
 double phase0=(position-floor(position))*lo->phases,phase1=(position-floor(position))*hi->phases;
 int p=(int)phase0,q=(int)phase1;double f=phase0-p,g=phase1-q;
 const float *a=lo->coeff+p*lo->taps,*b=a+lo->taps;
 const float *c=hi->coeff+q*hi->taps,*d=c+hi->taps,*samples=ring+(size_t)offset*2;
 float32x4_t al=vdupq_n_f32(0),ar=al,bl=al,br=al,cl=al,cr=al,dl=al,dr=al;
 /* The common middle of both filters has four valid samples in
  * each bank. Keep the masked edges out of the hot loop. */
 int begin=(edge+3)/4*4,end=(edge+nlo)/4*4;
 if(end>nhi)end=nhi;
 for(int i=0;i<nhi;){
  if(i==begin && i<end){
   for(;i<end;i+=4){
    float32x4x2_t audio=vld2q_f32(samples+i*2);
    float32x4_t cv=vld1q_f32(c+i),dv=vld1q_f32(d+i);
    cl=vfmaq_f32(cl,audio.val[0],cv);cr=vfmaq_f32(cr,audio.val[1],cv);
    dl=vfmaq_f32(dl,audio.val[0],dv);dr=vfmaq_f32(dr,audio.val[1],dv);
    int index=i-edge;
    float32x4_t av=vld1q_f32(a+index),bv=vld1q_f32(b+index);
    al=vfmaq_f32(al,audio.val[0],av);ar=vfmaq_f32(ar,audio.val[1],av);
    bl=vfmaq_f32(bl,audio.val[0],bv);br=vfmaq_f32(br,audio.val[1],bv);
   }
   continue;
  }
  float32x4x2_t audio=vld2q_f32(samples+i*2);
  float32x4_t cv=vld1q_f32(c+i),dv=vld1q_f32(d+i);
  cl=vfmaq_f32(cl,audio.val[0],cv);cr=vfmaq_f32(cr,audio.val[1],cv);
  dl=vfmaq_f32(dl,audio.val[0],dv);dr=vfmaq_f32(dr,audio.val[1],dv);
  int index=i-edge;
  i+=4;
  if(index<nlo && index+4>0){
   float aa[4]={0,0,0,0},bb[4]={0,0,0,0};
   for(int lane=0;lane<4;lane++)if(index+lane>=0 && index+lane<nlo){aa[lane]=a[index+lane];bb[lane]=b[index+lane];}
   float32x4_t av=vld1q_f32(aa),bv=vld1q_f32(bb);
   al=vfmaq_f32(al,audio.val[0],av);ar=vfmaq_f32(ar,audio.val[1],av);
   bl=vfmaq_f32(bl,audio.val[0],bv);br=vfmaq_f32(br,audio.val[1],bv);
  }
 }
 /* A lower-bank vector can extend into the high bank's scalar tail. */
 if(nlo && edge+nlo>nhi){
  float aa[4]={0,0,0,0},bb[4]={0,0,0,0},ll[4]={0,0,0,0},rr[4]={0,0,0,0};
  for(int lane=0;lane<hi->taps-nhi;lane++){
   int index=nhi+lane-edge;
   if(index>=0 && index<nlo){aa[lane]=a[index];bb[lane]=b[index];ll[lane]=samples[(nhi+lane)*2];rr[lane]=samples[(nhi+lane)*2+1];}
  }
  float32x4_t av=vld1q_f32(aa),bv=vld1q_f32(bb),l=vld1q_f32(ll),r=vld1q_f32(rr);
  al=vfmaq_f32(al,l,av);ar=vfmaq_f32(ar,r,av);bl=vfmaq_f32(bl,l,bv);br=vfmaq_f32(br,r,bv);
 }
 double la=filter_sum4(filter_rotate(al,edge%4)),ra=filter_sum4(filter_rotate(ar,edge%4));
 double lb=filter_sum4(filter_rotate(bl,edge%4)),rb=filter_sum4(filter_rotate(br,edge%4));
 double lc=filter_sum4(cl),rc=filter_sum4(cr),ld=filter_sum4(dl),rd=filter_sum4(dr);
 double l[2]={la+f*(lb-la),ra+f*(rb-ra)},h[2]={lc+g*(ld-lc),rc+g*(rd-rc)};
 for(int i=nlo;i<lo->taps;i++){
  double w=a[i]+f*(b[i]-a[i]);l[0]+=samples[(edge+i)*2]*w;l[1]+=samples[(edge+i)*2+1]*w;
 }
 for(int i=nhi;i<hi->taps;i++){
  double w=c[i]+g*(d[i]-c[i]);h[0]+=samples[i*2]*w;h[1]+=samples[i*2+1]*w;
 }
 low[0]=(float)l[0];low[1]=(float)l[1];high[0]=(float)h[0];high[1]=(float)h[1];return 1;
}
/* During pickup crossfades, both rings use the same source position and
 * kernels. Combine the four weighted phase kernels once, then convolve both
 * stereo rings. Full support/response are retained; float operation order
 * differs from separate-bank sums (checked against that independent oracle).
 * Return zero, leaving outputs untouched, at retained edges or ring seams. */
static int filter_banks_dual(const FilterBank *lo,const FilterBank *hi,const float *ring,const float *groove,
 int capacity,uint64_t first,uint64_t last,double position,double blend,float result[2],float other_result[2]){
 int64_t center=(int64_t)floor(position),start=center-(hi->taps/2-1);
 if(start<(int64_t)first || start+hi->taps-1>(int64_t)last)return 0;
 int offset=(int)((uint64_t)start%(uint64_t)capacity);if(hi->taps>capacity-offset)return 0;
 int edge=(hi->taps-lo->taps)/2,nhi=hi->taps/4*4;
 double phase0=(position-floor(position))*lo->phases,phase1=(position-floor(position))*hi->phases;
 int p=(int)phase0,q=(int)phase1;double f=phase0-p,g=phase1-q;
 float wa=(float)((1-blend)*(1-f)),wb=(float)((1-blend)*f),wc=(float)(blend*(1-g)),wd=(float)(blend*g);
 const float *a=lo->coeff+p*lo->taps,*b=a+lo->taps;
 const float *c=hi->coeff+q*hi->taps,*d=c+hi->taps,*samples=ring+(size_t)offset*2;
 const float *other_samples=groove+(size_t)offset*2;
 float32x4_t left=vdupq_n_f32(0),right=left,other_left=left,other_right=left;
 for(int i=0;i<nhi;i+=4){
  float32x4_t weight=vmulq_n_f32(vld1q_f32(c+i),wc);
  weight=vfmaq_n_f32(weight,vld1q_f32(d+i),wd);
  int index=i-edge;
  if(index<lo->taps && index+4>0){
   float32x4_t av,bv;
   if(index>=0 && index+4<=lo->taps){av=vld1q_f32(a+index);bv=vld1q_f32(b+index);}
   else{
    float aa[4]={0,0,0,0},bb[4]={0,0,0,0};
    for(int lane=0;lane<4;lane++)if(index+lane>=0 && index+lane<lo->taps){aa[lane]=a[index+lane];bb[lane]=b[index+lane];}
    av=vld1q_f32(aa);bv=vld1q_f32(bb);
   }
   weight=vfmaq_n_f32(weight,av,wa);weight=vfmaq_n_f32(weight,bv,wb);
  }
  float32x4x2_t audio=vld2q_f32(samples+i*2);
  left=vfmaq_f32(left,audio.val[0],weight);right=vfmaq_f32(right,audio.val[1],weight);
  {
   float32x4x2_t extra=vld2q_f32(other_samples+i*2);
   other_left=vfmaq_f32(other_left,extra.val[0],weight);other_right=vfmaq_f32(other_right,extra.val[1],weight);
  }
 }
 double l=filter_sum4(left),rr=filter_sum4(right),ol=filter_sum4(other_left),orr=filter_sum4(other_right);
 for(int i=nhi;i<hi->taps;i++){
  double w=c[i]*wc+d[i]*wd;int index=i-edge;
  if(index>=0 && index<lo->taps)w+=a[index]*wa+b[index]*wb;
  l+=samples[i*2]*w;rr+=samples[i*2+1]*w;
  ol+=other_samples[i*2]*w;orr+=other_samples[i*2+1]*w;
 }
 result[0]=(float)l;result[1]=(float)rr;
 other_result[0]=(float)ol;other_result[1]=(float)orr;
 return 1;
}
static inline int filter_stereo_dual(const float *raw,const float *groove,int capacity,
 uint64_t first,uint64_t last,double position,double velocity,float out[2],float encoded[2]){
 double speed=fabs(velocity);if(!isfinite(speed) || speed<=1 || speed>FILTER_MAX_SPEED)return 0;
 double band=log(speed)/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
 int low=(int)floor(band);if(low>=FILTER_BANDS-1)low=FILTER_BANDS-2;
 return filter_banks_dual(&filter_banks[low],&filter_banks[low+1],raw,groove,capacity,first,last,position,band-low,out,encoded);
}

#endif

static void filter_stereo_band(const float *ring,int capacity,uint64_t first,uint64_t last,
 double position,double band,float result[2]){
 /* At unity and below the speed blend is exactly zero. The first bank is
  * the complete reconstruction; evaluating its zero-weight neighbor adds
  * work without changing the signal. Retain the conservative support used
  * by capture-frontier and cache-availability checks. */
 if(band==0){
  filter_bank_stereo(&filter_banks[0],ring,capacity,first,last,position,result);
  return;
 }
 int low=(int)floor(band);if(low>=FILTER_BANDS-1)low=FILTER_BANDS-2;
 double blend=band-low;
 float a[2],b[2];
 #if defined(__aarch64__)
 if(!filter_banks_pair(&filter_banks[low],&filter_banks[low+1],ring,capacity,first,last,position,a,b))
 #endif
 {
 filter_bank_stereo(&filter_banks[low],ring,capacity,first,last,position,a);
 filter_bank_stereo(&filter_banks[low+1],ring,capacity,first,last,position,b);
 }
 result[0]=(float)(a[0]+blend*(b[0]-a[0]));result[1]=(float)(a[1]+blend*(b[1]-a[1]));
}
static inline void filter_stereo(const float *ring,int capacity,uint64_t first,uint64_t last,
 double position,double velocity,float result[2]){
 if(!(fabs(velocity)<=FILTER_MAX_SPEED)){result[0]=result[1]=0;return;}
 filter_stereo_band(ring,capacity,first,last,position,filter_band(velocity),result);
}
#endif
