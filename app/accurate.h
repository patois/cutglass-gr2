/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_ACCURATE_H
#define CUTGLASS_ACCURATE_H
#include "accurate_coefficients.h"
/* Eight-times oversampled, linear loaded-MM circuit and IEC replay coupling.
 * Minimum-phase converters avoid a new scheduling delay. Their phase response
 * is part of this approximation, not an extra delay on DIGITAL or PHONO.
 * Both channels retain independent states. No allocation or signal detector. */
/* PHONO III. Trapezoidal state-variable sections in output time.
 * g = tan(pi*f/384000), damping = 1/Q. These are voicing choices.
 * Use relative motion for the arm and transmitted motion for the tip. */
typedef struct {double band,low;} PickupSection;
static inline double pickup_section(PickupSection *s,double x,double g,double damping,int high){
 double hp=(x-(damping+g)*s->band-s->low)/(1+g*(damping+g));
 double bp=s->band+g*hp,lp=s->low+g*bp;
 s->band=bp+g*hp;s->low=lp+g*bp;
 if(fabs(s->band)+fabs(s->low)<1e-30)s->band=s->low=0;
 return high?hp:lp;
}
/* Unity slope through the knee. Keep moderate signals exactly linear. */
static inline double pickup_overload(double x){
 double excess=fabs(x)-.65;
 if(excess<=0)return x;
 double u=excess/.4;
 return copysign(.65+excess/sqrt(1+u*u),x);
}
typedef struct {
 PickupSection arm[2],tip[2];
 double scratch_wet;
 double input[33][2],output[2*ACCURATE_TAPS][2],coil[2][2],coupling[2];
 int input_cursor,output_cursor,zero_frames;
} AccuratePickup;
/* A stopped pickup may ring for many blocks. Never infer rest from an
 * amplitude threshold or transport state. Only exact zero is absorbing. */
static inline int pickup_empty(const AccuratePickup *s){
 for(int ch=0;ch<2;ch++){
  if(s->coil[ch][0]!=0 || s->coil[ch][1]!=0 || s->coupling[ch]!=0 ||
     s->arm[ch].band!=0 || s->arm[ch].low!=0 ||
     s->tip[ch].band!=0 || s->tip[ch].low!=0)return 0;
 }
 return 1;
}
enum { PICKUP_HISTORY=ACCURATE_TAPS/ACCURATE_OVERSAMPLE+1 };
/* Keep a stereo pair per phase in registers on ARM64. Each channel
 * visits the original coefficients in order, including phase zero's
 * last tap. Use separate multiply and add to match the reference. */
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
static inline void pickup_interpolate(const AccuratePickup *s,double phases[ACCURATE_OVERSAMPLE][2]){
#if defined(__aarch64__)
  int slot=s->input_cursor;
  float64x2_t sums[ACCURATE_OVERSAMPLE]={0};
  for(int k=0;k<ACCURATE_TAPS-1;k+=ACCURATE_OVERSAMPLE){
   /* The 8x gain is an exact binary shift at audio levels. Scale
    * each frame once before applying its eight phase coefficients. */
   float64x2_t frame=vmulq_n_f64(vld1q_f64(s->input[slot]),ACCURATE_OVERSAMPLE);
   #pragma GCC unroll 8
   for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
    double scale=accurate_fir[k+phase];
    sums[phase]=vaddq_f64(sums[phase],vmulq_n_f64(frame,scale));
   }
   if(--slot<0)slot=PICKUP_HISTORY-1;
  }
  for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++)vst1q_f64(phases[phase],sums[phase]);
#else
  int slot=s->input_cursor;
  for(int k=0;k<ACCURATE_TAPS-1;k+=ACCURATE_OVERSAMPLE){
   for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
    double scale=ACCURATE_OVERSAMPLE*accurate_fir[k+phase];
    for(int ch=0;ch<2;ch++)phases[phase][ch]+=scale*s->input[slot][ch];
   }
   if(--slot<0)slot=PICKUP_HISTORY-1;
  }
#endif
  for(int ch=0;ch<2;ch++)phases[0][ch]+=ACCURATE_OVERSAMPLE*accurate_fir[ACCURATE_TAPS-1]*s->input[slot][ch];
}
static void accurate_process(AccuratePickup *s,const double input[2],double result[2]){
 result[0]=result[1]=0;
 /* Flush the input history, wait for the recursive sections to reach
  * zero, then flush a complete output history. Keep both cursors moving
  * even in the resulting all-zero state for sample-exact restarts. */
 if(input[0]!=0 || input[1]!=0)s->zero_frames=0;
 else if(s->zero_frames==2*PICKUP_HISTORY){
  if(++s->input_cursor==PICKUP_HISTORY)s->input_cursor=0;
  s->output_cursor+=ACCURATE_OVERSAMPLE;
  if(s->output_cursor>=ACCURATE_TAPS)s->output_cursor-=ACCURATE_TAPS;
  return;
 }else if(s->zero_frames!=PICKUP_HISTORY || pickup_empty(s))s->zero_frames++;
 for(int ch=0;ch<2;ch++)s->input[s->input_cursor][ch]=input[ch];
 /* Traverse the history once. Accumulate all eight polyphase branches
  * in parallel, preserving tap order within each stereo result. */
 _Static_assert(ACCURATE_TAPS==32*ACCURATE_OVERSAMPLE+1,"pickup history length");
 double phases[ACCURATE_OVERSAMPLE][2]={{0}};
 if(s->zero_frames<PICKUP_HISTORY){
  pickup_interpolate(s,phases);
 }
 for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
  const double *up=phases[phase];
  /* Store newest first in a mirrored ring. Every decimation then
   * reads one contiguous window in the original coefficient order. */
  for(int ch=0;ch<2;ch++){
   double x=up[ch],y=accurate_b[0]*x+s->coil[ch][0];
   s->coil[ch][0]=accurate_b[1]*x-accurate_a[1]*y+s->coil[ch][1];
   s->coil[ch][1]=accurate_b[2]*x-accurate_a[2]*y;
   double hp=accurate_hp_b[0]*y+s->coupling[ch];
   s->coupling[ch]=accurate_hp_b[1]*y-accurate_hp_a[1]*hp;
   /* Avoid denormals after a stop; well below any stored PCM precision. */
   if(fabs(s->coil[ch][0])+fabs(s->coil[ch][1])<1e-30)s->coil[ch][0]=s->coil[ch][1]=0;
   if(fabs(s->coupling[ch])<1e-30)s->coupling[ch]=0;
   if(s->scratch_wet>0){
    double relative=pickup_section(&s->arm[ch],hp,8.181230886976438e-5,1.4,1);
    double tip=pickup_section(&s->tip[ch],relative,.14833598753834742,1.2,0);
    hp+=s->scratch_wet*(pickup_overload(tip)-hp);
   }
   int write=ACCURATE_TAPS-1-s->output_cursor;
   s->output[write][ch]=s->output[write+ACCURATE_TAPS][ch]=hp;
  }
  if(phase==0){
   double left=0,right=0;
   int first=ACCURATE_TAPS-1-s->output_cursor;
   for(int k=0;k<ACCURATE_TAPS;k++){
    const double *pair=s->output[first+k];
    left+=accurate_fir[k]*pair[0];right+=accurate_fir[k]*pair[1];
   }
   result[0]=left;result[1]=right;
  }
  if(++s->output_cursor==ACCURATE_TAPS)s->output_cursor=0;
 }
 if(++s->input_cursor==33)s->input_cursor=0;
}
#endif
