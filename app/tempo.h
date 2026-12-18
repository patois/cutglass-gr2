/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TEMPO_H
#define CUTGLASS_TEMPO_H
#define TEMPO_HISTORY 1600
/* Bounded worker-only analysis. Python reference: tempo.py.
 * Harmonic autocorrelation proposes periods; a phase-aligned onset grid checks
 * support across the window, and regression refines spacing over many beats.
 * GCC 12 ARM64 can ICE while vectorizing reductions: keep analysis scalar. */
static double tempo_sample(const double *data,int count,double position){
 int i=(int)position;double f=position-i;
 return data[i]*(1-f)+data[i+1<count?i+1:i]*f;
}
static double tempo_correlation_at(const double *corr,double position){
 int i=(int)nearbyint(position);double f=position-i;
 return fmax(-1,fmin(1,corr[i]+.5*f*(corr[i+1]-corr[i-1])+.5*f*f*(corr[i-1]-2*corr[i]+corr[i+1])));
}
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("no-tree-vectorize"),noinline))
#endif
static double tempo_estimate(const float *input,int count,double *confidence){
 *confidence=0;if(count>TEMPO_HISTORY){input+=count-TEMPO_HISTORY;count=TEMPO_HISTORY;}if(count<400)return 0;
 double recent=0,prefix[TEMPO_HISTORY+1]={0},onset[TEMPO_HISTORY],smooth[TEMPO_HISTORY],signal[TEMPO_HISTORY];
 for(int i=0;i<count;i++){
  if(!isfinite(input[i]) || input[i]<0)return 0;
  prefix[i+1]=prefix[i]+input[i];if(i>=count-200)recent=fmax(recent,input[i]);
 }
 if(recent<.015)return 0;
 for(int i=0;i<count;i++){
  int lo=i>20?i-20:0,hi=i+21<count?i+21:count;
  onset[i]=sqrt(fmax(0,input[i]-(prefix[hi]-prefix[lo])/(hi-lo)));
 }
 double mean=0,energy=0;
 for(int i=0;i<count;i++){smooth[i]=.25*onset[i?i-1:0]+.5*onset[i]+.25*onset[i+1<count?i+1:i];mean+=smooth[i];}
 mean/=count;for(int i=0;i<count;i++){signal[i]=smooth[i]-mean;energy+=signal[i]*signal[i];}
 if(energy<.02)return 0;
 double corr[455]={0},scores[152]={0};
 for(int lag=24;lag<=454 && lag<count;lag++){
  double a=0,b=0,cross=0;
  for(int i=lag;i<count;i++){double x=signal[i],y=signal[i-lag];a+=x*x;b+=y*y;cross+=x*y;}
  corr[lag]=a*b>1e-24?cross/sqrt(a*b):0;
 }
 for(int p=25;p<=150;p++){
  scores[p]=-1;
  for(int j=-5;j<=5;j++){
   double period=p+j*.1;
   double score=.55*tempo_correlation_at(corr,period)+.3*tempo_correlation_at(corr,period*2)+.15*tempo_correlation_at(corr,period*3);
   scores[p]=fmax(scores[p],score);
  }
 }
 int candidates[126],n=0,best=25;
 for(int p=25;p<=150;p++)if(scores[p]>=scores[p-1] && scores[p]>=scores[p+1]){candidates[n++]=p;if(scores[p]>scores[best])best=p;}
 if(!n)return 0;
 for(int i=0;i<n;i++){
  int p=candidates[i];double ratio=best/(double)p;
  if(p<best && fabs(ratio-round(ratio))<.04*fmax(1,round(ratio)) && scores[p]>=scores[best]*.88){best=p;break;}
 }
 double certainty=fmax(0,fmin(1,scores[best])),rival=0;
 for(int i=0;i<n;i++){
  int p=candidates[i];double a=p/(double)best,b=best/(double)p;
  if(abs(p-best)>3 && fabs(a-round(a))>.06*fmax(1,round(a)) && fabs(b-round(b))>.06*fmax(1,round(b)))rival=fmax(rival,scores[p]);
 }
 if(rival>scores[best]*.94)certainty*=.6;
 *confidence=certainty;if(certainty<.32)return 0;
 double period=0,weight=0;
 for(int m=1;m<=3;m++){
  int center=best*m,peak=center-m<25?25:center-m,hi=center+m>451?451:center+m;
  for(int p=peak+1;p<=hi;p++)if(corr[p]>corr[peak])peak=p;
  double den=corr[peak-1]-2*corr[peak]+corr[peak+1];
  double offset=fabs(den)>1e-10?fmax(-.5,fmin(.5,.5*(corr[peak-1]-corr[peak+1])/den)):0;
  if(corr[peak]>.1){double w=m*corr[peak];period+=(peak+offset)/m*w;weight+=w;}
 }
 if(weight<=0){*confidence=0;return 0;}period/=weight;
 int phase=0;double best_grid=-1;
 for(int p=0;p<(int)ceil(period);p++){
  double score=0;int beats=0;
  for(int k=0;p+k*period<count;k++){score+=tempo_sample(smooth,count,p+k*period);beats++;}
  score/=beats;if(score>best_grid){best_grid=score;phase=p;}
 }
 double xs[68],ys[68],mx=0,my=0;int points=0,expected=0,radius=(int)fmin(8,fmax(2,nearbyint(period*.12)));
 for(int k=0;phase+k*period<count;k++){
  expected++;int center=(int)nearbyint(phase+k*period),lo=center-radius>1?center-radius:1,hi=center+radius<count-2?center+radius:count-2;
  if(lo>hi)continue;
  int peak=lo;for(int i=lo+1;i<=hi;i++)if(smooth[i]>smooth[peak])peak=i;
  if(smooth[peak]<mean*1.2)continue;
  double den=smooth[peak-1]-2*smooth[peak]+smooth[peak+1];
  double offset=fabs(den)>1e-10?fmax(-.5,fmin(.5,.5*(smooth[peak-1]-smooth[peak+1])/den)):0;
  xs[points]=k;ys[points]=peak+offset;mx+=k;my+=ys[points];points++;
 }
 double support=points/(double)expected;
 if(points<5 || support<.55){*confidence=fmin(.31,certainty*support);return 0;}
 mx/=points;my/=points;double cross=0,var=0,residual=0;
 for(int i=0;i<points;i++){cross+=(xs[i]-mx)*(ys[i]-my);var+=(xs[i]-mx)*(xs[i]-mx);}
 double fitted=cross/var;
 for(int i=0;i<points;i++){double error=ys[i]-my-fitted*(xs[i]-mx);residual+=error*error;}
 residual=sqrt(residual/points);
 if(fabs(fitted-period)<period*.025 && residual<fmax(1.5,period*.06))period=fitted;
 double bpm=6000/period;if(bpm<39.5 || bpm>240.5){*confidence=0;return 0;}
 return fmax(40,fmin(240,bpm));
}
/* Independent bands vote on actual tempo, rather than first collapsing a loud
 * hi-hat subdivision into the kick envelope. The bass carries extra weight;
 * the correlated aggregate has half a vote. Bass cannot override agreement
 * among all three other onset functions on its own. */
static double tempo_multiband(const float features[4][TEMPO_HISTORY],int count,double *confidence){
 double values[4],certainty[4],weights[4]={.5,2.,1.,.75},best_score=0;int best=-1;
 for(int band=0;band<4;band++)values[band]=tempo_estimate(features[band],count,&certainty[band]);
 for(int anchor=0;anchor<4;anchor++){
  if(values[anchor]<=0)continue;
  double score=0;
  for(int band=0;band<4;band++)if(values[band]>0 && fabs(values[band]-values[anchor])<=fmax(.8,values[anchor]*.015))score+=weights[band]*certainty[band];
  if(score>best_score){best_score=score;best=anchor;}
 }
 *confidence=0;if(best<0)return 0;
 double value=0,total=0,support=0;
 for(int band=0;band<4;band++)if(values[band]>0 && fabs(values[band]-values[best])<=fmax(.8,values[best]*.015)){
  double w=weights[band]*certainty[band];value+=values[band]*w;total+=w;support+=weights[band];
 }
 *confidence=total/support;return value/total;
}
#endif
