/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Adapted from Audio Station's pulse worker (2026, Audio Station contributors).
 * The backbeat and continuity measurements use the MIT portions documented
 * in NOTICES.md. This state belongs to one background LIVE analyzer. */
#ifndef CUTGLASS_LIVE_PULSE_H
#define CUTGLASS_LIVE_PULSE_H

enum { LIVE_HITS=144, LIVE_RISES=500, LIVE_POWER=800 };
typedef struct { double at,weight; } PulseHit;
typedef struct { PulseHit hit[LIVE_HITS];int n; } PulseHits;
typedef struct LivePulse {
 uint64_t generation;
 PulseHits drums,snares;
 float power[LIVE_POWER][3],rises[LIVE_RISES];
 double previous_low,previous_mid,body[3],floor,hit,prior_hit,sound;
 int snare_start[3];
} LivePulse;

static void live_hit(PulseHits *list,double at,double weight,double spacing){
 if(list->n && at-list->hit[list->n-1].at<spacing){
  PulseHit *last=list->hit+list->n-1;
  last->weight=fmax(last->weight,weight);
  return;
 }
 if(list->n==LIVE_HITS){
  memmove(list->hit,list->hit+1,(LIVE_HITS-1)*sizeof(PulseHit));
  list->n--;
 }
 list->hit[list->n++]=(PulseHit){at,weight};
}

/* The crossover and transient calculations have already run in spectral_push.
 * Reuse their measurements, once per complete 480-frame hop, outside the
 * engine mutex. Returning 0 asks the caller to start a new source window. */
static int live_observe(SpectralTempo *s){
 LivePulse *p=s->pulse;
 if(p->generation!=s->generation){
  memset(p,0,sizeof(*p));
  p->generation=s->generation;
 }
 const BeatFeatures *e=&s->energy;
 uint64_t i=s->ticks-1;
 double now=s->ticks*.01,level[3];
 for(int k=0;k<3;k++){
  level[k]=.01*expm1(e->previous[k]);
  p->power[i%LIVE_POWER][k]=(float)(level[k]*level[k]);
 }
 double low=level[0],mid=level[1],high=level[2];
 if(fmax(low,fmax(mid,high))>.001){
  if(p->sound && now-p->sound>=1.8)return 0;
  p->sound=now;
  double attack=e->onset[(e->ticks-1)%BEAT_HISTORY];
  if(attack>fmax(.17,p->floor*2.7) && (!p->hit || now-p->hit>=.059)){
   p->prior_hit=p->hit;
   p->hit=now;
  }
 }
 p->floor+=.06*(fmin(4,e->onset[(e->ticks-1)%BEAT_HISTORY])-p->floor);
 double rise=fmax(0,low-p->previous_low)+.45*fmax(0,mid-p->previous_mid);
 p->rises[i%LIVE_RISES]=(float)rise;
 /* Treble spill from a hat is not a kick. Give a midrange attack another
  * two hops for the bass to arrive before treating it as a snare. */
 if(rise-.12*high>.18*(.01+low+.45*mid))
  live_hit(&p->drums,now,rise-.12*high,.069);
 p->snare_start[i%3]=mid-p->previous_mid>.16*mid;
 p->body[i%3]=mid-.85*low-.13*high;
 double weight=p->body[0]+p->body[1]+p->body[2];
 if(i>=2 && p->snare_start[(i+1)%3] && weight>.009)
  live_hit(&p->snares,now-.02,weight,.089);
 p->previous_low=low;
 p->previous_mid=mid;
 return 1;
}

static int pulse_ascending(const void *a,const void *b){
 double x=*(const double *)a,y=*(const double *)b;
 return (x>y)-(x<y);
}
static int pulse_strongest(const void *a,const void *b){
 const PulseHit *x=a,*y=b;
 if(x->weight!=y->weight)return (x->weight<y->weight)-(x->weight>y->weight);
 return (x->at>y->at)-(x->at<y->at);
}

/* Retain a little extra history when a slow or syncopated beat has few
 * strokes. Only the strongest onset in each quarter-note slot earns credit. */
static int live_drum_times(const PulseHits *list,double now,double *times){
 int first=list->n;
 while(first && list->hit[first-1].at>=now-4.5)first--;
 while(first && list->n-first<7 && list->hit[first-1].at>=now-9.5)first--;
 int n=list->n-first;
 if(n<5)return 0;
 double weights[LIVE_HITS];
 for(int i=0;i<n;i++)weights[i]=list->hit[first+i].weight;
 qsort(weights,n,sizeof(double),pulse_ascending);
 double limit=.14*weights[3*n/4];
 int count=0;
 for(int i=first;i<list->n;i++)if(list->hit[i].weight>=limit)times[count++]=list->hit[i].at;
 return count>=5 && now-times[count-1]<=1.6 ? count : 0;
}

static double live_occupancy(const double *times,int n,double period){
 if(n<5)return 0;
 double tol=fmin(.055,.105*period);
 int direct=0,aligned=0;
 for(int i=1;i<n;i++)direct+=fabs(times[i]-times[i-1]-period)<tol;
 if(direct<2)return 0;
 for(int i=n-1;i>=0 && i>=n-6;i--){
  int count=0,last=INT_MIN;
  for(int j=0;j<n;j++){
   double delta=times[j]-times[i];
   int slot=(int)nearbyint(delta/period);
   if(slot!=last && fabs(delta-slot*period)<tol){last=slot;count++;}
  }
  if(count>aligned)aligned=count;
 }
 return aligned/fmax(n,1+(times[n-1]-times[0])/period)+.12*direct/(n-1);
}

static int live_backbeat(const LivePulse *p,double now,double period){
 const PulseHits *notes=&p->snares;
 int first=notes->n;
 while(first && now-notes->hit[first-1].at<5.2*period)first--;
 if(notes->n-first<3)return 0;
 double weights[LIVE_HITS],strong[LIVE_HITS],tol=fmin(.07,.05*period);
 for(int i=first;i<notes->n;i++)weights[i-first]=notes->hit[i].weight;
 qsort(weights,notes->n-first,sizeof(double),pulse_ascending);
 double limit=.48*weights[notes->n-first-3];
 int n=0;
 for(int i=first;i<notes->n;i++)if(notes->hit[i].weight>=limit)strong[n++]=notes->hit[i].at;
 for(int i=n-1;i>=0 && now-strong[i]<=period+tol;i--){
  int aligned=0,half=0;
  for(int k=0;k<5 && !half;k++){
   double at=strong[i]-k*period;
   int match=0;
   for(int j=0;j<n;j++){
    if(fabs(strong[j]-at+.5*period)<tol){half=1;break;}
    if(fabs(strong[j]-at)<tol)match=1;
   }
   aligned+=match;
  }
  if(half || aligned<3)continue;
  int off=0;
  for(int j=p->drums.n-1;j>=0;j--){
   double delta=p->drums.hit[j].at-strong[i];
   if(delta<=-2.5*period)break;
   if(fabs(remainder(delta,period))>2*tol && ++off>=3)return 1;
  }
 }
 return 0;
}

/* Compare odd/even accents only when the faster interpretation has enough
 * strokes. Fit at most eight anchors. 240 BPM fills 30 slots in 7.5 s. */
static void live_accents(const PulseHits *drums,double now,double period,double out[4]){
 int slots=(int)nearbyint(fmin(now,7.5)/period);
 if(slots<9 || slots>30 || !drums->n || now-drums->hit[drums->n-1].at>period)return;
 int first=drums->n;
 while(first && now-drums->hit[first-1].at<(slots+1)*period)first--;
 int n=drums->n-first;
 if(n<1.3*slots)return;
 PulseHit ranked[LIVE_HITS];
 memcpy(ranked,drums->hit+first,n*sizeof(*ranked));
 qsort(ranked,n,sizeof(*ranked),pulse_strongest);
 double scale=ranked[slots/4].weight,tol=fmin(.075,.2*period),best=0;
 for(int a=0;a<8;a++){
  double anchor=ranked[a].at,levels[30]={0};
  int last=(int)floor((now-anchor-.5*tol)/period);
  for(int j=0;j<n;j++){
   double dt=ranked[j].at-anchor;
   int pos=(int)nearbyint(dt/period),k=last-pos;
   if(k>=0 && k<slots && fabs(dt-pos*period)<tol)
    levels[k]=fmax(levels[k],fmin(1,ranked[j].weight/scale));
  }
  double score=0,mean[2]={0},full[2]={0};
  for(int i=0;i<slots;i++){
   score+=levels[i]*levels[i];
   mean[i%2]+=levels[i];full[i%2]+=levels[i]>.68;
  }
  if(score<=best)continue;
  best=score;
  for(int i=0;i<2;i++){
   mean[i]/=(slots+1-i)/2;
   full[i]/=(slots+1-i)/2;
  }
  int weak=mean[0]>mean[1] || (mean[0]==mean[1] && full[0]>full[1]);
  out[0]=mean[weak];out[1]=full[weak];
  out[2]=mean[1-weak];out[3]=full[1-weak];
 }
}

/* Compare the last two seconds with up to six preceding seconds. Gain alone
 * cannot distinguish a new record from a quiet section of the current one. */
static double live_continuity(const LivePulse *p,uint64_t ticks){
 if(ticks<390)return 0;
 int n=ticks>LIVE_POWER ? LIVE_POWER : (int)ticks;
 double energy[2][3]={{0}},total[2]={0};
 for(int i=1;i<=n;i++){
  const float *bands=p->power[(ticks-i)%LIVE_POWER];
  for(int j=0;j<3;j++){
   energy[i<=200][j]+=bands[j];
   total[i<=200]+=bands[j];
  }
 }
 if(fmin(total[0],total[1])<.0001)return 0;
 double colour=0;
 for(int k=0;k<3;k++)colour+=.5*fabs(energy[0][k]/total[0]-energy[1][k]/total[1]);
 int count[2]={0},spacing[2][24]={{0}},gaps[2]={0};
 double last=-2;
 for(int i=0;i<p->drums.n;i++){
  double at=p->drums.hit[i].at,age=ticks*.01-at;
  if(age>n*.01)continue;
  int row=age<2;
  count[row]++;
  if(at-last<1.6){
   int bin=(int)nearbyint(4*log2((at-last)*16));
   if(bin>=0 && bin<24){spacing[row][bin]++;gaps[row]++;}
  }
  last=at;
 }
 double distance=0;
 if(gaps[0]>=2 && gaps[1]>=2){
  for(int i=0;i<24;i++)distance+=.5*fabs((double)spacing[0][i]/gaps[0]-(double)spacing[1][i]/gaps[1]);
 }
 double before=count[0]*100./(n-200),after=count[1]*.5;
 double density=fabs(before-after)/fmax(1,fmax(before,after));
 return 1/(1+exp(-4.2+4*colour+4.5*distance+1.6*density));
}

/* Relative placement of recent strokes on the held grid. The magnitude of
 * the circular mean is independent of the arbitrary start of the buffer. */
static double live_alignment(const PulseHits *list,double now,double period){
 double x=0,y=0,total=0;
 for(int i=list->n-1;i>=0;i--){
  double dt=now-list->hit[i].at;
  if(dt>2)break;
  double phase=6.283185307179586*dt/period,w=list->hit[i].weight;
  x+=w*cos(phase);y+=w*sin(phase);total+=w;
 }
 return total>0 ? fmin(1,hypot(x,y)/total) : 0;
}

/* Measured once per sampler pass, never in the display or sound callbacks.
 * A shared table caches repeated lags across every candidate and octave. */
typedef struct {
 double rises[LIVE_RISES],power,lag[LIVE_RISES];
 int n;
} PulseProfile;

static void live_profile(PulseProfile *profile,const LivePulse *p,uint64_t ticks){
 int n=ticks>LIVE_RISES ? LIVE_RISES : (int)ticks;
 double sum=0;
 for(int i=0;i<n;i++)sum+=profile->rises[i]=p->rises[(ticks-n+i)%LIVE_RISES];
 profile->n=n;profile->power=0;
 for(int i=0;i<n;i++){
  double v=profile->rises[i]-=sum/n;
  profile->power+=v*v;profile->lag[i]=-1;
 }
}

static double live_correlation(PulseProfile *profile,double period,double beats){
 if(profile->power<1e-5 || profile->n<3*period)return 0;
 int lag=(int)nearbyint(period*beats);
 double best=0;
 for(int k=lag-2;k<=lag+2 && k<profile->n;k++){
  if(profile->lag[k]<0){
   double sum=0;
   for(int i=k;i<profile->n;i++)sum+=profile->rises[i]*profile->rises[i-k];
   profile->lag[k]=fmax(0,sum/profile->power);
  }
  best=fmax(best,profile->lag[k]);
 }
 return best;
}

/* One compact row per spectral candidate. See PulseWindow in live_tempo.py.
 * A failed or empty comparison stays zero, never a manufactured peak. */
enum { LIVE_SUMMARY=7, LIVE_ROW=15 };
int deck_tempo_live_metrics(const SpectralTempo *s,const double *rows,int count,double *summary,double *metrics){
 if(!s || !s->pulse || !rows || !summary || !metrics || count<0 || count>TEMPO_CANDIDATES)return 0;
 const LivePulse *p=s->pulse;
 if(p->generation!=s->generation)return 0;
 double now=s->ticks*.01;
 summary[0]=now;summary[1]=p->sound;summary[2]=p->hit;summary[3]=p->prior_hit;
 summary[4]=live_continuity(p,s->ticks);summary[5]=summary[6]=0;
 for(int i=p->drums.n-1;i>=0;i--){
  double age=now-p->drums.hit[i].at;
  if(age>7.5)break;
  summary[5]+=age<=5;summary[6]++;
 }
 memset(metrics,0,count*LIVE_ROW*sizeof(double));
 if(!count || now-p->hit>=1.8)return 1;
 double times[LIVE_HITS];
 int n=live_drum_times(&p->drums,now,times);
 PulseProfile profile;
 live_profile(&profile,p,s->ticks);
 for(int i=0;i<count;i++){
  double bpm=rows[3*i];
  if(!(bpm>=40 && bpm<=240))continue;
  double period=60/bpm,*row=metrics+LIVE_ROW*i;
  for(int j=0;j<8;j++)row[j]=live_correlation(&profile,period*100,.5*(j+1));
  row[8]=live_occupancy(times,n,period);
  row[9]=bpm<=122 && live_backbeat(p,now,period*2);
  live_accents(&p->drums,now,period,row+10);
  row[14]=live_alignment(&p->drums,now,period);
 }
 return 1;
}

/* A long silent gap is a boundary only when the next sound arrives. Replay
 * one hop of stereo samples to retain its first attack without letting the
 * previous selection into the new model window. */
static int live_push(SpectralTempo *s,const float *pcm,int frames){
 while(frames){
  int n=BEAT_HOP-s->hop;
  if(n>frames)n=frames;
  if(!spectral_push(s,pcm,n))return 0;
  if(!s->hop && !live_observe(s)){
   float first[BEAT_HOP*2];
   for(int i=0;i<BEAT_HOP;i++){
    int j=(s->frames-BEAT_HOP+i)%TEMPO_FFT;
    first[2*i]=s->pcm[0][j];first[2*i+1]=s->pcm[1][j];
   }
   /* Keep the raw snapshot ring in source order. The new tick count
    * limits analysis and admission until a fresh window is available. */
   uint64_t start=s->frames-BEAT_HOP;
   spectral_reset(s);
   s->frames=start;
   if(!spectral_push(s,first,BEAT_HOP) || !live_observe(s))return 0;
  }
  pcm+=2*n;frames-=n;
 }
 return 1;
}
#endif
