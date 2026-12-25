/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_SCRATCH_PREDICTION_H
#define CUTGLASS_SCRATCH_PREDICTION_H
#include <math.h>
#include <stdint.h>
/* Experimental 6 ms lead, capped at 20 ms of source material. This is an
 * engineering preset, not a measured touchscreen latency. Units: 48 kHz
 * source frames and output samples. Measured targets never contain this lead. */
typedef struct {
 double offset,offset_rate,last_rate,cadence;uint64_t last_report;int run;
} ScratchPrediction;
static void scratch_prediction_reset(ScratchPrediction *p){*p=(ScratchPrediction){0};}
static void scratch_prediction_report(ScratchPrediction *p,double delta,double frames,uint64_t clock,int late){
 double rate=delta/frames;
 int coherent=!late && frames>=96 && frames<=1200 && fabs(rate)>.5;
 if(!coherent){p->run=0;p->last_rate=0;}
 else{
  double ratio=p->last_rate!=0?fabs(rate/p->last_rate):0;
  p->run=rate*p->last_rate>0 && ratio>=.5 && ratio<=2 && clock-p->last_report<=2400?p->run+1:1;
  if(p->run>3)p->run=3;
  p->last_rate=rate;
 }
 p->last_report=clock;p->cadence=frames;
}
static double scratch_prediction_tick(ScratchPrediction *p,int active,int held,double base,double rate,double target,double lo,double hi,uint64_t clock){
 double wanted=0;
 if(active && held && p->run>=3 && rate*p->last_rate>0 && clock>=p->last_report && clock-p->last_report<=fmax(1440,2*p->cadence) && lo<=base && base<=hi){
  wanted=fabs(rate)<=32?fmax(-960,fmin(960,rate*288)):0;
  /* Aim inside the latest measured anchor, including a terminal stationary
   * endpoint. Withdraw an existing lead through the same bounded slew when
   * a new anchor contracts; clipping the offset to that anchor after slewing
   * would turn a routine report into an instantaneous read-head jump. */
  if(rate>0)wanted=fmin(wanted,fmax(0,(target-base)*.5));
  else wanted=fmax(wanted,fmin(0,(target-base)*.5));
 }
 double step=fmin(fmax(0,64-fabs(rate)),fmax(.25,fabs(rate)*.5));
 /* Slewing position alone gives a discontinuous correction velocity every
  * time its target changes or its ramp ends. Smooth that velocity as well:
  * a critically damped response (96-sample nominal pole). When a closer
  * anchor or turn commands the opposite correction, retain the faster
  * brake until the old correction velocity reaches zero. */
 double requested=fmax(-step,fmin(step,(wanted-p->offset)/192));
 double acceleration=(requested-p->offset_rate)/48;
 double acceleration_limit=step/(requested*p->offset_rate<0?96:192);
 p->offset_rate+=fmax(-acceleration_limit,fmin(acceleration_limit,acceleration));
 double headroom=fmax(0,64-fabs(rate));
 p->offset_rate=fmax(-headroom,fmin(headroom,p->offset_rate));
 double offset=p->offset+p->offset_rate;
 /* Bounds include track/cache/kernel support; do not pull a base outside
  * those bounds into a neighbouring track or into unavailable data. */
 double next_base=base+rate;
 if(next_base<lo || next_base>hi || lo>hi){offset=0;p->offset_rate=0;}
 else{
  double bounded=fmax(fmax(lo-next_base,-960),fmin(fmin(hi-next_base,960),offset));
  if(bounded!=offset)p->offset_rate=0;
  offset=bounded;
 }
 if(fabs(wanted-offset)<1e-10 && fabs(p->offset_rate)<1e-10){offset=wanted;p->offset_rate=0;}
 p->offset=fabs(offset)<1e-10?0:offset;return p->offset;
}
#endif
