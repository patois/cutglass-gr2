/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_SPARSE_SCRATCH_H
#define CUTGLASS_SPARSE_SCRATCH_H
#include <math.h>
/* Change-only touch reports contain no stationary samples. Continue a measured
 * slow stroke no farther than the leading edge of its latest coordinate cell.
 * The head can lag that cell while accelerating. A damped velocity servo
 * brakes before that bound: missing input cannot move the head indefinitely.
 * Units are source frames and output samples (48 kHz). */
typedef struct {int active,run;double target,half,rate,period;} SparseScratch;
static void sparse_scratch_report(SparseScratch *s,double target,double delta,double frames,double half){
 double rate=delta/frames;
 if(s->run && s->rate*rate>0){
  /* Allow a full coordinate crossing to contribute to the speed
   * estimate. Uneven X/Y cell crossings otherwise sound like pulses. */
  double weight=frames/(frames+s->period);
  s->rate+=(rate-s->rate)*weight;
 }else{s->rate=rate;s->run=0;}
 s->period=rate?fmax(4800,fmin(14400,2*half/fabs(s->rate))):4800;
 s->run++;s->target=target;s->half=half;
}
static double sparse_scratch_tick(SparseScratch *s,double position,double velocity,double lo,double hi){
 double direction=s->rate>0?1:s->rate<0?-1:velocity>0?1:velocity<0?-1:0;
 double bound=fmax(lo,fmin(hi,s->target+direction*s->half));
 double distance=direction*(bound-position);
 double rate=fabs(s->rate);
 /* Correct slowly toward the centre of the last cell, without an unobserved
  * reversal. At a stop, coast within one cell and settle with zero speed. */
 double requested=rate?fmax(0,rate+direction*(s->target-position)/s->period):0;
 double acceleration=fmax(.000002,fmax(rate,fabs(velocity))/960);
 double braking=fmax(0,distance)/960;
 requested=fmin(requested,braking);
 double desired=direction*requested;
 double change=fmax(-acceleration,fmin(acceleration,(desired-velocity)/240));
 /* A contracted/reanchored cell may leave less braking distance than the
  * nominal acceleration permits. Brake from the current velocity before the
  * edge, rather than clipping a large remaining velocity on its last sample.
  * Position already rendered remains immutable. */
 double closing=direction*velocity;
 if(closing>0 && distance>0){
  double required=closing*closing/(2*distance+closing);
  if(required>acceleration)change=direction*fmin(direction*change,-required);
 }
 double next=velocity+change;
 if(direction*next>0 && direction*next>distance)next=direction*fmax(0,distance);
 if(fabs(next)<1e-7)next=0;
 return next;
}
#endif
