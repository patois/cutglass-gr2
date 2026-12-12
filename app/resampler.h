/* SPDX-License-Identifier: MIT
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
 double la=(double)vgetq_lane_f32(al,0)+vgetq_lane_f32(al,1)+vgetq_lane_f32(al,2)+vgetq_lane_f32(al,3);
 double ra=(double)vgetq_lane_f32(ar,0)+vgetq_lane_f32(ar,1)+vgetq_lane_f32(ar,2)+vgetq_lane_f32(ar,3);
 double lb=(double)vgetq_lane_f32(bl,0)+vgetq_lane_f32(bl,1)+vgetq_lane_f32(bl,2)+vgetq_lane_f32(bl,3);
 double rb=(double)vgetq_lane_f32(br,0)+vgetq_lane_f32(br,1)+vgetq_lane_f32(br,2)+vgetq_lane_f32(br,3);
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
  while(tap<bank->taps){
   int count=bank->taps-tap;if(count>capacity-offset)count=capacity-offset;
   const float *samples=ring+(size_t)offset*2;
   filter_contiguous(samples,a+tap,b+tap,count,f,&left,&right);
   tap+=count;offset=0;
  }
 }else for(int tap=0;tap<bank->taps;tap++){
  int64_t source=start+tap;
  uint64_t index=source<(int64_t)first?first:source>(int64_t)last?last:(uint64_t)source;
  size_t offset=(size_t)(index%(uint64_t)capacity)*2;
  double weight=a[tap]+f*(b[tap]-a[tap]);
  left+=ring[offset]*weight;right+=ring[offset+1]*weight;
 }
 result[0]=(float)left;result[1]=(float)right;
}
static inline int filter_support(double velocity){
 if(fabs(velocity)<=1)return filter_banks[1].taps/2+1;
 double band=log(fmax(1,fabs(velocity)))/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
 int upper=(int)floor(band)+1;if(upper>=FILTER_BANDS)upper=FILTER_BANDS-1;
 return filter_banks[upper].taps/2+1;
}
static void filter_stereo(const float *ring,int capacity,uint64_t first,uint64_t last,
 double position,double velocity,float result[2]){
 double speed=fabs(velocity);
 /* Reject out-of-range/invalid jumps without emitting aliased audio. The
  * transport still integrates the exact displacement, independent of filtering. */
 if(!isfinite(speed) || speed>FILTER_MAX_SPEED){result[0]=result[1]=0;return;}
 /* At unity and below the speed blend is exactly zero. The first bank is
  * the complete reconstruction; evaluating its zero-weight neighbor adds
  * work without changing the signal. Retain the conservative support used
  * by capture-frontier and cache-availability checks. */
 if(speed<=1){
  filter_bank_stereo(&filter_banks[0],ring,capacity,first,last,position,result);
  return;
 }
 double band=log(fmax(1,speed))/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
 int low=(int)floor(band);if(low>=FILTER_BANDS-1)low=FILTER_BANDS-2;
 double blend=band-low;
 float a[2],b[2];
 filter_bank_stereo(&filter_banks[low],ring,capacity,first,last,position,a);
 filter_bank_stereo(&filter_banks[low+1],ring,capacity,first,last,position,b);
 result[0]=(float)(a[0]+blend*(b[0]-a[0]));result[1]=(float)(a[1]+blend*(b[1]-a[1]));
}
#endif
