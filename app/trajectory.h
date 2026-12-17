/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TRAJECTORY_H
#define CUTGLASS_TRAJECTORY_H
#include <math.h>
typedef struct {double alpha,beta;int rational;} TrajectoryShape;
static TrajectoryShape trajectory_shape(double distance,double frames,double v0,double v1){
 TrajectoryShape s={0};
 if(distance==0 || frames<=0)return s;
 double slope=distance/frames;s.alpha=v0/slope;s.beta=v1/slope;
 if(!isfinite(s.alpha) || !isfinite(s.beta) || s.alpha<0 || s.beta<0)return s;
 // Check the minimum of the polynomial Hermite derivative. Scale first so
 // extreme ratios cannot overflow the quadratic test. Opposing tangents
 // retain ordinary Hermite behavior: they may describe a genuine reversal.
 double scale=fmax(1,fmax(s.alpha,s.beta)),a=s.alpha/scale,b=s.beta/scale,d=1/scale;
 double qa=3*(a+b-2*d),qb=6*d-4*a-2*b;
 if(qa>0){double u=-qb/(2*qa);if(u>0 && u<1 && (qa*u+qb)*u+a< -1e-12)s.rational=1;}
 return s;
}
static double trajectory_position(double start,double end,double frames,double v0,double v1,
 double u,TrajectoryShape shape){
 if(u<=0)return start;
 if(u>=1)return end;
 double u2=u*u,u3=u2*u,distance=end-start;
 if(shape.rational){
  // Ordered control points {0, 1/3, 2/3, 1}, endpoint weights 1 and
  // interior weights {alpha,beta}. Nonnegative weights keep this scalar
  // rational Bezier monotone; its endpoint derivatives remain v0 and v1.
  double w=1-u,w2=w*w,w3=w2*w;
  double a=u*w2*shape.alpha,b=u2*w*shape.beta;
  return start+distance*(a+2*b+u3)/(w3+3*a+3*b+u3);
 }
 // Local displacement form avoids cancellation of two large absolute heads.
 return start+distance*(3*u2-2*u3)+frames*(v0*(u3-2*u2+u)+v1*(u3-u2));
}
#endif
