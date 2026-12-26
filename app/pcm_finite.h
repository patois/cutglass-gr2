/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_PCM_FINITE_H
#define CUTGLASS_PCM_FINITE_H
#include <math.h>
#include <stdint.h>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
/* Inspect only worker-owned data. Remove the sign bit before reducing
 * the largest binary32 magnitude, so NaNs cannot disappear in a float max. */
static inline int pcm_samples_finite(const float *data,int samples){
 if(samples<0 || (!data && samples))return 0;
 int i=0;
#if defined(__aarch64__)
 uint32x4_t largest=vdupq_n_u32(0),second=largest;
 for(;i<=samples-8;i+=8){
  uint32x4_t a=vreinterpretq_u32_f32(vld1q_f32(data+i));
  uint32x4_t b=vreinterpretq_u32_f32(vld1q_f32(data+i+4));
  largest=vmaxq_u32(largest,vshlq_n_u32(a,1));
  second=vmaxq_u32(second,vshlq_n_u32(b,1));
 }
 largest=vmaxq_u32(largest,second);
 if(i<=samples-4){
  uint32x4_t bits=vreinterpretq_u32_f32(vld1q_f32(data+i));
  largest=vmaxq_u32(largest,vshlq_n_u32(bits,1));i+=4;
 }
 if(vmaxvq_u32(largest)>=UINT32_C(0xff000000))return 0;
#endif
 for(;i<samples;i++)if(!isfinite(data[i]))return 0;
 return 1;
}
#endif
