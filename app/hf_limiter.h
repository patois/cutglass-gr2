/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_HF_LIMITER_H
#define CUTGLASS_HF_LIMITER_H
#include <math.h>
#include <string.h>
/* 48 kHz, stereo-linked two-band energy limiter. A fourth-order
 * Linkwitz-Riley split preserves low-band amplitude; recombination is
 * all-pass at unity gain. OFF is exact dry after a 10 ms transition.
 * This is neither a true-peak ceiling nor a calibrated hearing safeguard. */
#define HF_THRESHOLD .12589254117941673 /* -18 dBFS RMS in the high band. */
typedef struct {double b0,b1,b2,a1,a2;} HFCoefficients;
typedef struct {double z1,z2;} HFState;
typedef struct {
 HFCoefficients low,high;HFState state[2][4];
 double power[2],gain,wet,energy_rate,attack_rate,release_rate;
 int enabled;
} HFLimiter;
static void hf_init(HFLimiter *h){
 memset(h,0,sizeof(*h));h->gain=1;
 double w=2*3.14159265358979323846*4000/48000,c=cos(w),a=sin(w)/sqrt(2.),a0=1+a;
 h->low=(HFCoefficients){(1-c)/2/a0,(1-c)/a0,(1-c)/2/a0,-2*c/a0,(1-a)/a0};
 h->high=(HFCoefficients){(1+c)/2/a0,(-1-c)/a0,(1+c)/2/a0,-2*c/a0,(1-a)/a0};
 h->energy_rate=1-exp(-1./48); /* 1 ms power integration. */
 h->attack_rate=1-exp(-1./24); /* 0.5 ms gain attack. */
 h->release_rate=1-exp(-1./3840); /* 80 ms gain recovery. */
}
static double hf_filter(HFCoefficients c,HFState *s,double x){
 double y=c.b0*x+s->z1;s->z1=c.b1*x-c.a1*y+s->z2;s->z2=c.b2*x-c.a2*y;
 if(fabs(s->z1)<1e-24)s->z1=0;
 if(fabs(s->z2)<1e-24)s->z2=0;
 return y;
}
static void hf_process(HFLimiter *h,double stereo[2]){
 double low[2],high[2];
 /* Keep filters/detectors warm in bypass. No allocation, locks, coefficient
  * design or transcendental functions other than sqrt in this sample path. */
 for(int ch=0;ch<2;ch++){
  HFState *s=h->state[ch];double x=stereo[ch];
  low[ch]=hf_filter(h->low,s+1,hf_filter(h->low,s,x));
  high[ch]=hf_filter(h->high,s+3,hf_filter(h->high,s+2,x));
  h->power[ch]+=h->energy_rate*(high[ch]*high[ch]-h->power[ch]);
  if(h->power[ch]<1e-24)h->power[ch]=0;
 }
 double power=fmax(h->power[0],h->power[1]);
 double target=power>HF_THRESHOLD*HF_THRESHOLD?HF_THRESHOLD/sqrt(power):1;
 h->gain+=(target-h->gain)*(target<h->gain?h->attack_rate:h->release_rate);
 double step=1./480; /* No extra buffering; enable/disable crossfades. */
 h->wet=h->enabled?fmin(1,h->wet+step):fmax(0,h->wet-step);
 if(h->wet>0)for(int ch=0;ch<2;ch++)stereo[ch]+=h->wet*(low[ch]+h->gain*high[ch]-stereo[ch]);
}
#endif
