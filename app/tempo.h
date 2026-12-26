/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TEMPO_H
#define CUTGLASS_TEMPO_H
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
#define TEMPO_HISTORY 1600
/* Bounded worker-only analysis. Python reference: tempo.py.
 * Harmonic autocorrelation proposes periods; a phase-aligned onset grid checks
 * support across the window, and regression refines spacing over many beats.
 * GCC 12 ARM64 can ICE while vectorizing reductions: use explicit lanes only. */
static double tempo_sample(const double *data,int count,double position){
 int i=(int)position;double f=position-i;
 return data[i]*(1-f)+data[i+1<count?i+1:i]*f;
}
static double tempo_correlation_at(const double *corr,double position){
 int i=(int)nearbyint(position);double f=position-i;
 return fmax(-1,fmin(1,corr[i]+.5*f*(corr[i+1]-corr[i-1])+.5*f*f*(corr[i-1]-2*corr[i]+corr[i+1])));
}
/* Pulse coherence distinguishes an every-beat attack train from a repeating
 * accent pattern. Only worker analysis calls this; recurrence avoids a trig
 * call per feature sample. Squaring restores uncompressed novelty so faint
 * background attacks cannot become beats through accent compression alone.
 * Magnitude preserves arbitrary source phase. */
static double tempo_pulse(const double *onset,int count,double period,double *strength){
 double angle=6.283185307179586/period,wr=cos(angle),wi=sin(angle),ar=1,ai=0,re=0,im=0,squares=0,total=0;
 for(int i=0;i<count;i++){
  double value=onset[i]*onset[i];
  re+=value*ar;im+=value*ai;squares+=value*value;total+=value;
  double next=ar*wr-ai*wi;ai=ar*wi+ai*wr;ar=next;
 }
 /* Phase concentration relative to weighted envelope energy. Three bins
  * allow local envelope/FFT overlap correlation. This is an evidence heuristic,
  * not a calibrated probability or independent-event count. */
 double concentration=(re*re+im*im)/fmax(1e-12,3*squares);
 *strength=1-exp(-fmax(0,concentration-1)/8);
 return total>1e-12?fmin(1,hypot(re,im)/total):0;
}
#define TEMPO_CANDIDATES 12
enum { TEMPO_MIN_TICKS=400 };
typedef struct {double bpm,strength,sequence;} TempoCandidate;
typedef struct {TempoCandidate candidates[TEMPO_CANDIDATES];int count;double ambiguity;int direct_pulse;double bass_support;} TempoResult;
/* Adjacent delays use the same leading samples. Keep each dot
 * product and each trailing energy in chronological order. Subtracting
 * two cumulative energies would lose precision on quiet endings. */
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("no-tree-vectorize")))
#endif
static void tempo_correlations(const double *signal,const double *energy,int count,int limit,double *corr){
 int lag=24;
#if defined(__aarch64__)
 enum {lanes=8};
#else
 enum {lanes=4};
#endif
 for(;lag+lanes-1<=limit && lag+lanes-1<count;lag+=lanes){
  int common=count-lag-(lanes-1);
  double a[lanes]={0},cross[lanes]={0};
#if defined(__aarch64__)
  /* Each lane keeps one lag. No pairwise reductions or reassociation. */
  float64x2_t squares[4]={0},dots[4]={0};
  for(int j=0;j<common;j++){
   float64x2_t y=vdupq_n_f64(signal[j]);
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC unroll 4
#endif
   for(int k=0;k<4;k++){
    float64x2_t x=vld1q_f64(signal+j+lag+2*k);
    squares[k]+=x*x;dots[k]+=x*y;
   }
  }
  for(int k=0;k<4;k++){
   vst1q_f64(a+2*k,squares[k]);vst1q_f64(cross+2*k,dots[k]);
  }
#else
  for(int j=0;j<common;j++){
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC unroll 4
#endif
   for(int k=0;k<lanes;k++){
    double x=signal[j+lag+k];
    a[k]+=x*x;cross[k]+=x*signal[j];
   }
  }
#endif
  for(int k=0;k<lanes;k++){
   int length=count-lag-k;
   for(int j=common;j<length;j++){
    double x=signal[j+lag+k];
    a[k]+=x*x;cross[k]+=x*signal[j];
   }
   double product=a[k]*energy[length];
   corr[lag+k]=product>1e-24?cross[k]/sqrt(product):0;
  }
 }
 for(;lag<=limit && lag<count;lag++){
  double a=0,cross=0;
  for(int i=lag;i<count;i++){double x=signal[i];a+=x*x;cross+=x*signal[i-lag];}
  double product=a*energy[count-lag];
  corr[lag]=product>1e-24?cross/sqrt(product):0;
 }
}
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("no-tree-vectorize"),noinline))
#endif
static double tempo_analyze_mode(const float *input,int count,double *confidence,TempoResult *result,int pulse_mode){
 if(result){result->count=0;result->ambiguity=0;result->direct_pulse=0;result->bass_support=0;}
 *confidence=0;if(count>TEMPO_HISTORY){input+=count-TEMPO_HISTORY;count=TEMPO_HISTORY;}if(count<TEMPO_MIN_TICKS)return 0;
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
 /* The onset mean no longer needs prefix. Reuse it for leading energy. */
 mean/=count;for(int i=0;i<count;i++){signal[i]=smooth[i]-mean;energy+=signal[i]*signal[i];prefix[i+1]=energy;}
 if(energy<.02)return 0;
 double corr[607]={0},scores[152]={0};
 tempo_correlations(signal,prefix,count,pulse_mode>=2?606:454,corr);
 for(int p=25;p<=150;p++){
  scores[p]=-1;
  for(int j=-5;j<=5;j++){
   double period=p+j*.1;
   double a=tempo_correlation_at(corr,period),b=tempo_correlation_at(corr,period*2),c=tempo_correlation_at(corr,period*(pulse_mode>=2?4:3));
   /* Alternating accents can anti-correlate at the beat interval. They are
    * valid timing proposals only if the independent attack grid supports them. */
   double score=pulse_mode?.55*fabs(a)+.3*fabs(b)+.15*fabs(c):.55*a+.3*b+.15*c;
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
 *confidence=certainty;if(!result && certainty<.32)return 0;
 int selected=best;
 /* Preserve competing metrical levels before fusion. Evaluate the strongest
  * local peaks, rather than only testing the winning autocorrelation period. */
 int order[126],used=0;
 if(result){
  for(int i=0;i<n;i++)if(scores[candidates[i]]>=.32){
   int j=used;while(j>0 && scores[order[j-1]]<scores[candidates[i]]){order[j]=order[j-1];j--;}
   order[j]=candidates[i];used++;
  }
  if(!pulse_mode && used>TEMPO_CANDIDATES)used=TEMPO_CANDIDATES;
  int primary=pulse_mode?used:0;
  for(int j=0;j<primary;j++)for(int m=2;m<=3;m++){
   int related=(int)nearbyint(order[j]/(double)m),exists=0;
   if(related<25 || related>150)continue;
   for(int k=0;k<used;k++)if(order[k]==related)exists=1;
   if(!exists && used<126)order[used++]=related;
  }
 }else{order[0]=best;used=1;}
 double answer=0;
 for(int choice=0;choice<used;choice++){
 best=order[choice];
 double period=0,weight=0;
 for(int m=1;m<=3;m++){
  int multiple=pulse_mode>=2 && m==3?4:m,limit=pulse_mode>=2?603:451;
  int center=best*multiple,peak=center-multiple<25?25:center-multiple,hi=center+multiple>limit?limit:center+multiple;
  for(int p=peak+1;p<=hi;p++)if(corr[p]>corr[peak])peak=p;
  double den=corr[peak-1]-2*corr[peak]+corr[peak+1];
  double offset=fabs(den)>1e-10?fmax(-.5,fmin(.5,.5*(corr[peak-1]-corr[peak+1])/den)):0;
  if(corr[peak]>.1){double w=multiple*corr[peak];period+=(peak+offset)/multiple*w;weight+=w;}
 }
 if(weight<=0)continue;
 period/=weight;
 int phase=0;double best_grid=-1;
 for(int p=0;p<(int)ceil(period);p++){
  double score=0;int beats=0;
  for(int k=0;p+k*period<count;k++){score+=tempo_sample(smooth,count,p+k*period);beats++;}
  score/=beats;if(score>best_grid){best_grid=score;phase=p;}
 }
 double xs[68],ys[68],mx=0,my=0,covered=0;int points=0,expected=0,radius=(int)fmin(8,fmax(2,nearbyint(period*.12)));
 for(int k=0;phase+k*period<count;k++){
  expected++;int center=(int)nearbyint(phase+k*period),lo=center-radius>1?center-radius:1,hi=center+radius<count-2?center+radius:count-2;
  if(lo>hi)continue;
  int peak=lo;for(int i=lo+1;i<=hi;i++)if(smooth[i]>smooth[peak])peak=i;
  if(smooth[peak]<mean*1.2)continue;
  for(int i=peak-2>0?peak-2:0;i<=peak+2 && i<count;i++)covered+=smooth[i];
  double den=smooth[peak-1]-2*smooth[peak]+smooth[peak+1];
  double offset=fabs(den)>1e-10?fmax(-.5,fmin(.5,.5*(smooth[peak-1]-smooth[peak+1])/den)):0;
  xs[points]=k;ys[points]=peak+offset;mx+=k;my+=ys[points];points++;
 }
 double support=points/(double)expected;
 if(points<5 || support<.55){if(!result)*confidence=fmin(.31,certainty*support);continue;}
 mx/=points;my/=points;double cross=0,var=0,residual=0;
 for(int i=0;i<points;i++){cross+=(xs[i]-mx)*(ys[i]-my);var+=(xs[i]-mx)*(xs[i]-mx);}
 double fitted=cross/var;
 for(int i=0;i<points;i++){double error=ys[i]-my-fitted*(xs[i]-mx);residual+=error*error;}
 residual=sqrt(residual/points);
 if(fabs(fitted-period)<period*.025 && residual<fmax(1.5,period*.06))period=fitted;
 double bpm=6000/period;if(bpm<39.5 || bpm>240.5)continue;
 bpm=fmax(40,fmin(240,bpm));
 if(best==selected)answer=bpm;
 if(result){
  /* Grid occupancy and timing residual are separate from periodicity. The
   * explained-onset term penalizes sparse grids and weak subdivisions. */
  double pulse_strength=0,pulse=pulse_mode?tempo_pulse(onset,count,period,&pulse_strength):1;
  TempoCandidate candidate={bpm,pulse_mode?.5*fmax(0,fmin(1,scores[best]))+.5*pulse_strength:fmax(0,fmin(1,scores[best])),
   support*exp(-residual/fmax(1.5,period*.12))*covered/fmax(mean*count,1e-12)*pulse};
  /* A narrow once-per-beat attack also has Fourier overtones. Extra grid
   * positions must add pulse coherence, rather than merely following a higher
   * harmonic of the same attacks. Keep ambiguous overtones as weak alternatives. */
  for(int m=2;pulse_mode && m<=3;m++)if(period*m<=150.5){
   double ignored,slower=tempo_pulse(onset,count,period*m,&ignored);
   if(slower>=pulse*.9){candidate.sequence*=.25;break;}
  }
  /* Evaluate related proposals before reducing to twelve: an accented beat
   * can be an autocorrelation trough and must not disappear before grid scoring. */
  int slot=result->count;
  if(slot==TEMPO_CANDIDATES){
   slot=0;
   for(int j=1;j<result->count;j++)if(result->candidates[j].strength*result->candidates[j].sequence<result->candidates[slot].strength*result->candidates[slot].sequence)slot=j;
   if(candidate.strength*candidate.sequence<=result->candidates[slot].strength*result->candidates[slot].sequence)continue;
  }else result->count++;
  result->candidates[slot]=candidate;
 }
 }
 return answer;
}
/* Preserve the energy-only diagnostic/reference API. The spectral worker
 * selects the pulse profile after extracting its own resolved bass features. */
static inline double tempo_analyze(const float *input,int count,double *confidence,TempoResult *result){
 return tempo_analyze_mode(input,count,confidence,result,0);
}
static inline double tempo_estimate(const float *input,int count,double *confidence){
 return tempo_analyze(input,count,confidence,NULL);
}
/* A backbeat interpretation needs another instrument's timing support. A
 * strong isolated noise pulse must not become twice the pulse rate simply
 * because it could have been a snare. Aggregate flux is correlated evidence
 * and cannot corroborate this interpretation on its own. */
static int tempo_meter_peer(const TempoResult *bands,double bpm){
 for(int band=1;band<=3;band+=2){
  double maximum=0,local=0;
  for(int j=0;j<bands[band].count;j++){
   TempoCandidate c=bands[band].candidates[j];double quality=c.strength*c.sequence;
   maximum=fmax(maximum,quality);
   if(c.strength>=.32 && fabs(c.bpm-bpm)<=fmax(.8,bpm*.015))local=fmax(local,quality);
  }
  if(maximum>0 && local>=maximum*.5)return 1;
 }
 return 0;
}
/* Hi-hats may mark eighths or sixteenths. Keep both interpretations as one
 * correlated feature, choosing at most one vote per quarter-note hypothesis.
 * Interpolation happens on low-rate features, never on playback samples. */
static void tempo_subdivisions(const float *features,int count,TempoResult *out){
 TempoCandidate choices[2*TEMPO_CANDIDATES];int used=0;double ignored;
 for(int factor=2;factor<=4;factor+=2){
  float subdivision[TEMPO_HISTORY];int n=count<TEMPO_HISTORY/factor?count:TEMPO_HISTORY/factor,start=count-n;
  for(int i=0;i<n*factor;i++){
   double at=start+i/(double)factor;int j=(int)at;double f=at-j;
   subdivision[i]=(float)(features[j]*(1-f)+features[j+(j+1<count)]*f);
  }
  TempoResult result;tempo_analyze_mode(subdivision,n*factor,&ignored,&result,2);double maximum=0;
  for(int j=0;j<result.count;j++)maximum=fmax(maximum,result.candidates[j].sequence);
  for(int j=0;j<result.count;j++){
   TempoCandidate candidate=result.candidates[j];candidate.sequence/=fmax(maximum,1e-12);choices[used++]=candidate;
  }
 }
 out->count=0;out->ambiguity=0;out->direct_pulse=0;out->bass_support=0;
 while(used && out->count<TEMPO_CANDIDATES){
  int pick=0;
  for(int j=1;j<used;j++)if(choices[j].strength*choices[j].sequence>choices[pick].strength*choices[pick].sequence)pick=j;
  TempoCandidate candidate=choices[pick];int duplicate=0;
  for(int j=0;j<out->count;j++)if(fabs(out->candidates[j].bpm-candidate.bpm)<=fmax(.8,candidate.bpm*.015))duplicate=1;
  if(!duplicate)out->candidates[out->count++]=candidate;
  choices[pick]=choices[--used];
 }
}
/* A clear common attack train has no evidence for distinct drum roles. Keep
 * its directly supported pulse, rather than inventing a backbeat/subdivision
 * interpretation for identical broadband clicks. */
static int tempo_common_pulse(const float features[4][TEMPO_HISTORY],int count,const TempoResult *bass){
 int best=-1;
 for(int j=0;j<bass->count;j++)if(best<0 || bass->candidates[j].strength*bass->candidates[j].sequence>bass->candidates[best].strength*bass->candidates[best].sequence)best=j;
 if(best<0 || bass->candidates[best].strength<.85)return 0;
 double bpm=bass->candidates[best].bpm,ignored;
 for(int band=2;band<4;band++){
  TempoResult result;tempo_analyze_mode(features[band],count,&ignored,&result,2);int pick=-1;
  for(int j=0;j<result.count;j++)if(pick<0 || result.candidates[j].strength*result.candidates[j].sequence>result.candidates[pick].strength*result.candidates[pick].sequence)pick=j;
  if(pick<0 || result.candidates[pick].strength<.85 || fabs(result.candidates[pick].bpm-bpm)>fmax(.8,bpm*.015))return 0;
 }
 return 1;
}
/* Retain per-feature alternatives through fusion. The aggregate is correlated
 * with the bands and gets only half a vote. Bass retains its two-vote pulse
 * prior, while its competing supported periods remain available to fusion. */
static double tempo_multiband_result_mode(const float features[4][TEMPO_HISTORY],int count,double *confidence,TempoResult *out,int pulse_mode){
 /* Subdivision interpolation adds grid points, never source time.
  * Require the same minimum before it can propose any tempo. */
 if(count<TEMPO_MIN_TICKS){
  *confidence=0;if(out){out->count=0;out->ambiguity=0;out->direct_pulse=0;out->bass_support=0;}
  return 0;
 }
 TempoResult bands[4];double ignored,weights[4]={.5,2.,pulse_mode>=2?2.:1.,.75};
 TempoCandidate anchors[4*TEMPO_CANDIDATES];int n=0;
 if(pulse_mode>=2){
  tempo_analyze_mode(features[1],count,&ignored,&bands[1],2);
  if(tempo_common_pulse(features,count,&bands[1])){
   double value=tempo_multiband_result_mode(features,count,confidence,out,1);
   if(out)out->direct_pulse=1;
   return value;
  }
 }
 for(int b=0;b<4;b++){
  if(pulse_mode>=2 && b==1){/* Already checked for a common pulse. */}
  else if(pulse_mode>=2 && b==2){
   float backbeat[TEMPO_HISTORY];
   for(int i=0;i<count/2;i++)backbeat[i]=fmax(features[b][2*i],features[b][2*i+1]);
   tempo_analyze_mode(backbeat,count/2,&ignored,&bands[b],2);
  }else if(pulse_mode>=2 && b==3)tempo_subdivisions(features[b],count,&bands[b]);
  else tempo_analyze_mode(features[b],count,&ignored,&bands[b],pulse_mode);
  for(int j=0;j<bands[b].count;j++)anchors[n++]=bands[b].candidates[j];
 }
 double scores[4*TEMPO_CANDIDATES]={0},values[4*TEMPO_CANDIDATES]={0},strengths[4*TEMPO_CANDIDATES]={0};
 int best=-1;double backbeat_quality[TEMPO_CANDIDATES]={0},backbeat_maximum=0;
 if(pulse_mode>=2)for(int j=0;j<bands[2].count;j++){
  TempoCandidate c=bands[2].candidates[j];
  if(c.strength>=.35 && tempo_meter_peer(bands,c.bpm))backbeat_quality[j]=c.strength*c.sequence;
  backbeat_maximum=fmax(backbeat_maximum,backbeat_quality[j]);
 }
 for(int a=0;a<n;a++){
  double total=0,value=0,periodic=0;
  int peer=pulse_mode>=2?tempo_meter_peer(bands,anchors[a].bpm):1;
  for(int b=0;b<4;b++){
   if(pulse_mode>=2 && b==2 && !peer)continue;
   double maximum=0;for(int j=0;j<bands[b].count;j++)maximum=fmax(maximum,bands[b].candidates[j].sequence);
   double vote=0;int selected=-1;
   for(int j=0;j<bands[b].count;j++){
    TempoCandidate c=bands[b].candidates[j];
    if(fabs(c.bpm-anchors[a].bpm)>fmax(.8,anchors[a].bpm*.015))continue;
    double evidence=c.strength*(pulse_mode?c.sequence/fmax(maximum,1e-12):sqrt(c.sequence/fmax(maximum,1e-12)));
    if(evidence>vote){vote=evidence;selected=j;}
   }
   if(selected>=0){double w=weights[b]*vote;total+=w;value+=w*bands[b].candidates[selected].bpm;periodic+=w*bands[b].candidates[selected].strength;}
  }
  if(total>0){
   values[a]=value/total;strengths[a]=periodic/total;
   if(pulse_mode>=2 && backbeat_maximum>.01){
    double local=0;
    for(int j=0;j<bands[2].count;j++)if(fabs(bands[2].candidates[j].bpm-anchors[a].bpm)<=fmax(.8,anchors[a].bpm*.015))local=fmax(local,backbeat_quality[j]);
    total*=.4+.6*local/backbeat_maximum;
   }
   scores[a]=total;
  }
  /* Equivalent supported integer levels prefer the shortest pulse; this is
   * deliberately a small tie-break, never a fixed DJ tempo range. */

 }
 /* Redundant slow grids are supported by every second/third attack of a
  * faster grid. Retain them as alternatives, but rank the supported pulse. */
 double ranked[4*TEMPO_CANDIDATES];
 for(int a=0;a<n;a++){
  ranked[a]=scores[a];
  for(int j=0;pulse_mode<2 && j<n;j++){
   if(values[a]<=0)continue;
   double ratio=values[j]/values[a];
   if(ratio>1.8 && fabs(ratio-round(ratio))<.04*round(ratio) && scores[j]>=scores[a]*.8){ranked[a]*=.7;break;}
  }
  if(best<0 || ranked[a]>ranked[best]*1.02 || (ranked[a]>=ranked[best]*.98 && values[a]>values[best]))best=a;
 }
 *confidence=0;if(out){out->count=0;out->ambiguity=0;out->direct_pulse=0;out->bass_support=0;}
 if(best<0 || scores[best]<=0)return 0;
 double rival=0;
 for(int a=0;a<n;a++)if(fabs(values[a]-values[best])>fmax(.8,values[best]*.025))rival=fmax(rival,scores[a]);
 double ambiguity=fmin(1,rival/scores[best]);
 *confidence=strengths[best]*(ambiguity>.94?.75:1.);
 if(out){
  out->ambiguity=ambiguity;
  double bass_maximum=0,bass_local=0;
  for(int j=0;j<bands[1].count;j++){
   TempoCandidate c=bands[1].candidates[j];double quality=c.strength*c.sequence;
   bass_maximum=fmax(bass_maximum,quality);
   if(fabs(c.bpm-values[best])<=fmax(.8,values[best]*.015))bass_local=fmax(bass_local,quality);
  }
  out->bass_support=bass_maximum>0?bass_local/bass_maximum:0;
  /* Keep unique ranked alternatives for offline consensus/diagnostics. */
  for(int k=0;k<TEMPO_CANDIDATES;k++){
   int pick=-1;
   for(int a=0;a<n;a++)if(scores[a]>0 && (pick<0 || ranked[a]>ranked[pick]))pick=a;
   if(pick<0)break;
   out->candidates[out->count++]=(TempoCandidate){values[pick],strengths[pick],ranked[pick]};
   double value=values[pick];for(int a=0;a<n;a++)if(fabs(values[a]-value)<=fmax(.8,value*.015))scores[a]=0;
  }
 }
 return *confidence>=.32?values[best]:0;
}
static double tempo_multiband_result(const float features[4][TEMPO_HISTORY],int count,double *confidence,TempoResult *out){
 return tempo_multiband_result_mode(features,count,confidence,out,0);
}
static double tempo_multiband(const float features[4][TEMPO_HISTORY],int count,double *confidence){
 return tempo_multiband_result(features,count,confidence,NULL);
}
#endif
