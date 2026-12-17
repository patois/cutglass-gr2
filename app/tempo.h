/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TEMPO_H
#define CUTGLASS_TEMPO_H
/* UI worker only: the audio workers accumulate features but never run this. */
/* GCC 12 ARM64 can ICE while vectorizing these reductions. Keep the
 * bounded UI-worker analysis scalar; audio rendering retains normal -O2. */
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("no-tree-vectorize"),noinline))
#endif
static double tempo_estimate(const float *input,int count,double *confidence){
 *confidence=0;if(count<400)return 0;if(count>800)count=800;
 double peak=0;for(int i=count-200;i<count;i++)peak=fmax(peak,input[i]);
 if(peak<.015)return 0;
 double data[800],mean=0,energy=0,correlation[203]={0},scores[101]={0};
 for(int i=0;i<count;i++){data[i]=.25*input[i?i-1:0]+.5*input[i]+.25*input[i+1<count?i+1:i];mean+=data[i];}
 mean/=count;for(int i=0;i<count;i++){data[i]-=mean;energy+=data[i]*data[i];}
 if(energy<.02)return 0;
 for(int lag=29;lag<=202;lag++){
  double a=0,b=0,cross=0;
  for(int i=lag;i<count;i++){double x=data[i],y=data[i-lag];a+=x*x;b+=y*y;cross+=x*y;}
  double den=sqrt(a*b);correlation[lag]=den>1e-12?cross/den:0;
 }
 int best=30;
 for(int lag=30;lag<=100;lag++)scores[lag]=.7*correlation[lag]+.3*correlation[lag*2];
 for(int lag=31;lag<=100;lag++)if(scores[lag]>scores[best])best=lag;
 double score=scores[best];
 for(int lag=30;lag<best;lag++)if(fabs(best/(double)lag-round(best/(double)lag))<.04 && scores[lag]>=score*.85){best=lag;score=scores[lag];break;}
 *confidence=fmax(0,fmin(1,score));if(score<.32)return 0;
 double left=correlation[best-1],center=correlation[best],right=correlation[best+1],den=left-2*center+right;
 double offset=fabs(den)>1e-10?fmax(-.5,fmin(.5,.5*(left-right)/den)):0;
 return 6000/(best+offset);
}
#endif
