/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TOUCH_TRACKER_H
#define CUTGLASS_TOUCH_TRACKER_H
#include <math.h>
#include <string.h>
#define TOUCH_STATES 6
#define TOUCH_LAG 2
/* Constant-jerk kinematics plus two past positions. A scalar position update
 * conditions all six states, so already available future reports refine past
 * nodes without adding a scheduling delay. Covariance describes a model,
 * not a guarantee of fingertip accuracy. Time is normalized to 10 ms and
 * position is in source frames. All emitted nodes stay inside their supplied
 * measurement interval; the touch-down audio anchor is never revised. */
typedef struct {
 double x[TOUCH_STATES],p[TOUCH_STATES][TOUCH_STATES];
 double raw[TOUCH_LAG+1],half[TOUCH_LAG+1],origin,turn_noise;int count;
} TouchTracker;
static void touch_tracker_init(TouchTracker *t,double origin,double sigma,double half){
 memset(t,0,sizeof(*t));t->origin=origin;t->count=1;t->half[0]=half;
 int positions[]={0,4,5};
 for(int i=0;i<3;i++)for(int j=0;j<3;j++)t->p[positions[i]][positions[j]]=sigma*sigma;
 for(int i=1;i<4;i++)t->p[i][i]=1e6;
}
static int touch_tracker_step(TouchTracker *t,double measured,double source_frames,double sigma,double half,double out[3]){
 if(!isfinite(measured) || !isfinite(source_frames) || source_frames<96 || source_frames>48000 || !isfinite(sigma) || sigma<=1e-6 || !isfinite(half) || half<sigma){t->count=0;return 0;}
 /* Slow strokes need less unobserved jerk than fast performance gestures.
  * Keep the speed-based floor and add only the previous report's correction. */
 double rate=fabs(measured-t->origin-t->raw[0])/source_frames;
 double process=100*fmin(1,fmax(.01,rate*rate*16));
 process+=t->turn_noise*100;
 double h=source_frames/480.,power[8]={1},factorial[]={1,1,2,6};
 for(int k=1;k<8;k++)power[k]=power[k-1]*h;
 double f[TOUCH_STATES][TOUCH_STATES]={{0}};
 for(int i=0;i<4;i++)for(int j=i;j<4;j++)f[i][j]=power[j-i]/factorial[j-i];
 f[4][0]=f[5][4]=1;
 double x[TOUCH_STATES]={0},fp[TOUCH_STATES][TOUCH_STATES]={{0}},p[TOUCH_STATES][TOUCH_STATES]={{0}};
 for(int i=0;i<TOUCH_STATES;i++)for(int j=0;j<TOUCH_STATES;j++){
  x[i]+=f[i][j]*t->x[j];
  for(int k=0;k<TOUCH_STATES;k++)fp[i][j]+=f[i][k]*t->p[k][j];
 }
 for(int i=0;i<TOUCH_STATES;i++)for(int j=0;j<TOUCH_STATES;j++){
  for(int k=0;k<TOUCH_STATES;k++)p[i][j]+=fp[i][k]*f[j][k];
  if(i<4 && j<4)p[i][j]+=process*power[7-i-j]/((7-i-j)*factorial[3-i]*factorial[3-j]);
 }
 double variance=p[0][0]+sigma*sigma,innovation=measured-t->origin-x[0];
 if(!isfinite(variance) || variance<=0){t->count=0;return 0;}
 /* A fast stroke departing from the predicted path by more than two
  * standard deviations can outrun the constant-jerk model. Relax the next
  * prediction, still enforcing each original cell. Ramp from 0.4x to 0.65x
  * to avoid amplifying slow drag quantization. Decay across the reversal. */
 double fast=fmin(1,fmax(0,(rate-.4)*4));
 double norm=innovation*innovation/variance;
 t->turn_noise=fmin(4,t->turn_noise*.75+.25*fmax(0,norm-4)*fast);
 if(t->turn_noise<1e-10)t->turn_noise=0;
 for(int i=0;i<TOUCH_STATES;i++){
  t->x[i]=x[i]+p[i][0]/variance*innovation;
  for(int j=0;j<TOUCH_STATES;j++)t->p[i][j]=(i==0 || j==0)?sigma*sigma*p[i][j]/variance:(p[i][j]+p[j][i])/2-p[i][0]*p[j][0]/variance;
 }
 for(int k=TOUCH_LAG;k>0;k--){t->raw[k]=t->raw[k-1];t->half[k]=t->half[k-1];}
 t->raw[0]=measured-t->origin;t->half[0]=half;
 for(int i=0;i<TOUCH_STATES;i++)if(!isfinite(t->x[i]) || !isfinite(t->p[i][i]) || t->p[i][i]<-1e-6){t->count=0;return 0;}
 if(t->count<TOUCH_LAG+1)t->count++;
 for(int k=0;k<t->count;k++){
  double value=t->x[k==0?0:k+3];
  out[k]=t->origin+fmax(t->raw[k]-t->half[k],fmin(t->raw[k]+t->half[k],value));
 }
 return t->count;
}
#endif
