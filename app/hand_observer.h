/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_HAND_OBSERVER_H
#define CUTGLASS_HAND_OBSERVER_H
#include <math.h>
#include <string.h>
#define HAND_HISTORY 24
/* One source-time angular observer. Samples are coordinate intervals, not
 * exact positions. Prefer the longest locally consistent straight trajectory;
 * select curvature only when its reduction in normalized error is material.
 * Units: source frames, time normalized to 480 output samples (10 ms). */
typedef struct {double t,y,half,sigma;} HandSample;
typedef struct {HandSample sample[HAND_HISTORY];int count;double clock,origin,velocity,acceleration,target,interval,node_velocity[3];} HandObserver;
static void hand_observer_init(HandObserver *o,double origin,double half,double sigma){
 *o=(HandObserver){.origin=origin,.count=1};o->sample[0]=(HandSample){0,0,half,sigma};
}
static int hand_fit(const HandObserver *o,int first,int degree,double coefficient[4],double *error,double *excess){
 double a[4][5]={{0}};double end=o->clock;
 for(int i=first;i<o->count;i++){
  HandSample p=o->sample[i];double x=p.t-end,v[4]={1,x,x*x,x*x*x};double w=1/fmax(1,p.sigma*p.sigma);
  for(int j=0;j<=degree;j++){for(int k=0;k<=degree;k++)a[j][k]+=w*v[j]*v[k];a[j][degree+1]+=w*v[j]*p.y;}
 }
 for(int j=0;j<=degree;j++){
  int pivot=j;for(int k=j+1;k<=degree;k++)if(fabs(a[k][j])>fabs(a[pivot][j]))pivot=k;
  for(int k=j;k<=degree+1;k++){double tmp=a[j][k];a[j][k]=a[pivot][k];a[pivot][k]=tmp;}
  double d=a[j][j];if(fabs(d)<1e-12)return 0;
  for(int k=j;k<=degree+1;k++)a[j][k]/=d;
  for(int row=0;row<=degree;row++)if(row!=j){double scale=a[row][j];for(int k=j;k<=degree+1;k++)a[row][k]-=scale*a[j][k];}
 }
 coefficient[0]=a[0][degree+1];coefficient[1]=a[1][degree+1];coefficient[2]=degree>=2?a[2][degree+1]:0;coefficient[3]=degree==3?a[3][degree+1]:0;
 *error=*excess=0;
 for(int i=first;i<o->count;i++){
  HandSample p=o->sample[i];double x=p.t-end,d=coefficient[0]+x*(coefficient[1]+x*(coefficient[2]+x*coefficient[3]))-p.y;
  *error+=d*d/fmax(1,p.sigma*p.sigma);*excess=fmax(*excess,fabs(d)-p.half);
 }
 return isfinite(*error);
}
static int hand_observer_step(HandObserver *o,double measured,double frames,double sigma,double half,double out[3]){
 if(!isfinite(measured) || !isfinite(frames) || frames<96 || frames>48000 || !isfinite(sigma) || sigma<=1e-6 || !isfinite(half) || half<sigma){o->count=0;return 0;}
 o->clock+=frames/480.;o->interval=frames;
 if(o->count==HAND_HISTORY){memmove(o->sample,o->sample+1,(HAND_HISTORY-1)*sizeof(HandSample));o->count--;}
 o->sample[o->count++]=(HandSample){o->clock,measured-o->origin,half,sigma};
 int last=o->count-1,first=last-1,degree=1;double selected[4]={0},error,excess;
 hand_fit(o,first,1,selected,&error,&excess);
 for(int start=last-2;start>=0;start--){
  if(o->clock-o->sample[start].t>16 && start<last-2)break;
  double c[4],e,bound;
  if(!hand_fit(o,start,1,c,&e,&bound))break;
  if(bound>1e-6)break;
  memcpy(selected,c,sizeof(selected));first=start;error=e;
 }
 /* Quadratic fits require enough temporal support; an exact three-cell fit
  * would otherwise turn quantization into an invented acceleration. */
 for(int start=last-3;start>=0;start--){
  if(o->clock-o->sample[start].t>6)break;
  double linear[4],quad[4],le,qe,lb,qb;
  if(!hand_fit(o,start,1,linear,&le,&lb) || !hand_fit(o,start,2,quad,&qe,&qb))break;
  if(qb>1e-6)break;
  if(le-qe>8){memcpy(selected,quad,sizeof(selected));first=start;degree=2;}
 }
 if(fabs(selected[1]/480.)>.25){
  for(int start=last-4;start>=0;start--){
   if(o->clock-o->sample[start].t>5)break;
   double cubic[4],ce,cb;
   if(!hand_fit(o,start,3,cubic,&ce,&cb) || cb>1e-6)break;
   memcpy(selected,cubic,sizeof(selected));first=start;degree=3;
  }
 }
 (void)first;(void)error;
 int direction=0,mixed=0;
 for(int n=first+1;n<=last;n++){
  double d=o->sample[n].y-o->sample[n-1].y;
  int sign=d>1e-8?1:d< -1e-8?-1:0;
  if(sign){if(direction && direction!=sign)mixed=1;direction=sign;}
 }
 double delta=o->sample[last].y-o->sample[last-1].y;
 o->velocity=selected[1]/480.;o->acceleration=2*selected[2]/(480.*480.);
 if((degree==1 && o->velocity*delta<0) || (!mixed && o->velocity*direction<0))o->velocity=0;
 o->velocity=fmax(-64,fmin(64,o->velocity));
 int count=last-first+1;if(count>3)count=3;
 for(int k=0;k<count;k++){
  HandSample p=o->sample[last-k];double x=p.t-o->clock,value=selected[0]+x*(selected[1]+x*(selected[2]+x*selected[3]));
  double v=(selected[1]+x*(2*selected[2]+3*x*selected[3]))/480.;
  if(!mixed && v*direction<0)v=0;
  o->node_velocity[k]=fmax(-64,fmin(64,v));
  out[k]=o->origin+fmax(p.y-p.half,fmin(p.y+p.half,value));
 }
 o->node_velocity[0]=o->velocity;o->target=out[0];return count;
}
#endif
