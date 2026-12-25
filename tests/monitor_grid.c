/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static float signal_at(int64_t at,int ch){
 if(at%257==(ch?71:13))return ch?-1.2f:1.2f;
 return (float)(.31*sin(at*.031+ch*.7)+.09*cos(at*.17));
}
static void fill(Engine *e,uint64_t end){
 e->written=end;
 for(uint64_t f=end-(uint64_t)e->capacity;f<end;f++)for(int ch=0;ch<2;ch++)e->ring[(f%e->capacity)*2+ch]=signal_at((int64_t)f,ch);
}
static int reference_peak(int64_t first,int64_t end){
 int peak=0;
 for(int64_t f=first;f<end;f++)for(int ch=0;ch<2;ch++){
  int value=(int)lrint(clamp(signal_at(f,ch)*32768,-32768,32767));
  if(value<0)value=-value;
  if(value>peak)peak=value;
 }
 return peak;
}
static void check(Engine *e,MonitorGrid *g,int frames,int columns,double head){
 e->position=head;WaveInfo info;assert(deck_waveform_grid(e,frames,columns,g,&info)>0);
 assert(info.vinyl_head==head && info.file_mode==e->file_mode);
 int64_t unit=frames*4>columns?frames*4:columns;
 double start=head-frames*.5;
 for(int i=0;i<g->count;i++){
  MonitorBar bar=g->bars[i];
  int64_t id=(int64_t)llround((start+bar.offset*frames/columns)*columns/unit);
  int64_t first=monitor_floor_div(id*unit,columns),end=-monitor_floor_div(-(id+1)*unit,columns);
  if(first<(int64_t)record_cached_first(e))first=(int64_t)record_cached_first(e);
  if(end>(int64_t)record_cached_end(e))end=(int64_t)record_cached_end(e);
  assert(bar.peak==reference_peak(first,end));
  assert(fabs((id*(double)unit/columns-start)*columns/frames-bar.offset)<.00001);
  assert(fabs(bar.width-unit/(double)frames)<1e-12);
 }
}
static void geometry(MonitorGrid *g){
 DeckVertex out[6400];
 for(int vertical=0;vertical<2;vertical++)for(int gain=0;gain<5;gain++){
  int w=vertical?52:g->columns,h=vertical?g->columns:39;
  int n=deck_scope_grid(g,11,23,w,h,gain*.73,vertical,120,240,30,out,6400);
  assert(n>0 && n<=6400 && n%6==0);
  for(int j=0;j<n;j++){
   assert(out[j].x>=11 && out[j].x<=11+w && out[j].y>=23 && out[j].y<=23+h);
   assert(out[j].r==120 && out[j].g==240 && out[j].b==30);
  }
  /* Every time-axis pixel has exactly one opaque core, even where bins
   * cross pixel boundaries. Edge extensions never darken that core. */
  for(int p=0;p<g->columns;p++){
   int coverage=0;
   for(int j=0;j<n;j+=6){
    float x=vertical?out[j].y:out[j].x,right=vertical?out[j+2].y:out[j+2].x;
    float lo=vertical?out[j].x:out[j].y,hi=vertical?out[j+2].x:out[j+2].y;
    double t=(vertical?23:11)+p+.5,center=(vertical?11+w*.5:23+h*.5);
    if(t>=x && t<right && center>=lo && center<hi)coverage+=out[j].a;
   }
   assert(coverage==255);
  }
 }
 assert(deck_scope_grid(g,0,0,g->columns,20,1,0,1,2,3,out,5)==-1);
}
static void fractional_coverage(MonitorGrid *g){
 g->count=3;g->columns=8;
 g->bars[0]=(MonitorBar){-.25,4,32768};g->bars[1]=(MonitorBar){3.75,4,16384};g->bars[2]=(MonitorBar){7.75,4,32768};
 for(int vertical=0;vertical<2;vertical++){
  DeckVertex out[128];int n=deck_scope_grid(g,0,0,vertical?20:8,vertical?8:20,1,vertical,1,2,3,out,128);assert(n==36); /* Two solid spans (last bin is subpixel) and two pairs of extensions. */
  for(int pixel=3;pixel<=7;pixel+=4)for(int side=0;side<3;side++){
   double time=pixel+.5,amplitude=side==0?2.5:side==1?10:17.5;int alpha=0;
   for(int j=0;j<n;j+=6){
    double x=vertical?amplitude:time,y=vertical?time:amplitude;
    if(x>=out[j].x && x<out[j+2].x && y>=out[j].y && y<out[j+2].y)alpha+=out[j].a;
   }
   assert(alpha==(side==1?255:pixel==3?191:64));
  }
 }
}
int main(void){
 Engine *e=calloc(1,sizeof(*e));MonitorGrid *g=calloc(1,sizeof(*g));assert(e && g);
 assert(deck_waveform_grid_size()==sizeof(*g));pthread_mutex_init(&e->lock,NULL);
 e->capacity=131072;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);fill(e,262144);
 const int windows[]={2,3,7,128,255,512,8192,HIST},columns[]={8,31,60,137,408,480,992,1024};
 unsigned cases=0;
 for(unsigned w=0;w<sizeof(windows)/sizeof(*windows);w++)for(unsigned c=0;c<sizeof(columns)/sizeof(*columns);c++){
  for(int p=0;p<11;p++){
   check(e,g,windows[w],columns[c],180000+p*.1875);cases++;
   uint64_t before=g->reductions,copied=g->copied_frames;
   check(e,g,windows[w],columns[c],180000+p*.1875);
   assert(g->reductions==before && g->copied_frames==copied);
  }
  geometry(g);
 }
 /* A cold fractional grid copies the union, even if adjacent bins
  * share a sample, the ring wraps, or only part is retained. */
 fill(e,290121);
 double centers[]={262144.125,159050.25,290120.75,1000,400000};
 for(unsigned i=0;i<sizeof(centers)/sizeof(*centers);i++){
  uint64_t copied=g->copied_frames;
  check(e,g,8188+i,497,centers[i]);
  int64_t first=g->window_first,end=g->window_end;
  if(first<g->retained_first)first=g->retained_first;
  if(end>g->retained_end)end=g->retained_end;
  assert(g->copied_frames-copied==(end>first?(uint64_t)(end-first):0));
  check(e,g,8188+i,497,centers[i]+91.5);
 }
 /* Cross the bulk threshold in both directions. Both routes must
  * retain the exact seam peaks and cache the stationary window. */
 const int spans[]={8192,8193,HIST,8191,8193,8192};
 for(unsigned i=0;i<sizeof(spans)/sizeof(*spans);i++){
  check(e,g,spans[i],497,262144.125);
  uint64_t copied=g->copied_frames;
  check(e,g,spans[i],497,262144.125);
  assert(g->copied_frames==copied);
 }
 fill(e,262144);
 /* Scrolling in both directions keeps existing bin values and translations;
  * fractional movement inside a bin requires no new PCM scan. */
 for(int direction=-1;direction<=1;direction+=2){
  check(e,g,8192,480,180000.25);uint64_t before=g->reductions;
  MonitorBar bars[MONITOR_BINS];memcpy(bars,g->bars,sizeof(bars));int n=g->count;
  uint64_t revision=g->revision;
  check(e,g,8192,480,180000.25+direction*.125);
  assert(g->revision!=revision);
  assert(n==g->count && g->reductions==before);
  for(int i=0;i<n;i++){
   assert(bars[i].peak==g->bars[i].peak);
   assert(fabs(g->bars[i].offset-bars[i].offset+direction*.125*480/8192)<1e-9);
  }
 }
 /* New audio outside the visible window can reuse all bars. The
  * current cue and capture metadata must still reach the UI. */
 check(e,g,8192,480,180000.25);
 uint64_t saved=g->reductions;
 e->cue_set=1;e->cue=180001;fill(e,262145);
 uint64_t revision=g->revision;assert(revision);
 WaveInfo fresh;assert(deck_waveform_revision(e,8192,480,g,&fresh)==revision);
 assert(deck_waveform_revision(e,1,480,g,&fresh)==0);
 assert(fresh.cue_valid && fresh.cue_position==180001 && fresh.written==262145 && g->reductions==saved);
 fill(e,262144);
 /* Partial live bins change as new samples arrive; completed bins remain cached.
  * A rewound capture counter invalidates the workspace. */
 check(e,g,512,480,262130.5);uint64_t before=g->reductions;
 revision=g->revision;
 fill(e,262145);check(e,g,512,480,262130.5);assert(g->reductions>before);
 assert(g->revision!=revision);
 fill(e,262144);check(e,g,512,480,262130.5);
 check(e,g,512,480,131072.5);geometry(g);
 /* A bin clipped at either edge can remain cached off screen.
  * Returning after retention advances must recompute its exact extent. */
 for(int edge=0;edge<2;edge++){
  fill(e,262144);
  double position=edge?262143.75:131073.25;
  check(e,g,8191,497,position);
  check(e,g,8191,497,position+(edge?-1:1)*9100);
  fill(e,262185);
  check(e,g,8191,497,position);
 }
 /* Negative IDs at startup and a return after several slot wraps. */
 e->written=0;check(e,g,8191,497,.25);
 fill(e,262144);
 for(int i=0;i<32;i++)check(e,g,4093,1024,141000.25+i*2961);
 check(e,g,4093,1024,141000.25);
 /* FILE uses absolute timeline coordinates, ring seams and per-source epochs. */
 uint64_t epoch=deck_file_prepare(e,131072,UINT64_C(10000000000)+300000);assert(epoch);
 uint64_t anchor=UINT64_C(10000000000);epoch=deck_file_window(e,anchor);assert(epoch);
 float raw[1024];
 for(int i=0;i<128;i++){
  for(int j=0;j<512;j++)for(int ch=0;ch<2;ch++)raw[j*2+ch]=signal_at((int64_t)anchor+i*512+j,ch);
  assert(deck_file_publish(e,epoch,anchor+i*512,512,raw,raw));
 }
 assert(deck_file_mode(e,1));
 for(int p=0;p<17;p++){check(e,g,8192,480,(double)anchor+16000+p*.17);geometry(g);}
 /* FILE moves between the pose read and waveform pass. A retained
  * frame head preserves both fractional phase and the geometry revision. */
 double sampled=e->position;revision=g->revision;
 WaveInfo wave;
 e->position+=128;
 assert(deck_waveform_frame(e,8192,480,g,&wave,epoch,sampled)==revision);
 assert(wave.vinyl_head==sampled && g->head==sampled && e->position==sampled+128);
 for(int i=0;i<4;i++){
  double heads[]={sampled,(double)e->files.first-1,(double)e->files.end,NAN};
  assert(deck_waveform_frame(e,8192,480,g,&wave,i?epoch:epoch+1,heads[i]));
  assert(wave.vinyl_head==e->position && g->head==e->position);
 }
 assert(deck_waveform_frame(e,8192,480,g,&wave,epoch,sampled));
 assert(wave.vinyl_head==sampled && g->revision!=revision);
 before=g->reductions;e->files.epoch++;check(e,g,8192,480,(double)anchor+16000);assert(g->reductions>=before+(unsigned)g->count);
 check(e,g,HIST,480,(double)anchor+.5);geometry(g);
 assert(!deck_waveform_grid(e,1,480,g,&(WaveInfo){0}));assert(!deck_waveform_grid(e,512,7,g,&(WaveInfo){0}));
 fractional_coverage(g);
 /* Saturated peaks and silence each coalesce to a single opaque quad. */
 for(int peak=0;peak<=32768;peak+=32768){
  for(int i=0;i<3;i++)g->bars[i].peak=peak;
  DeckVertex flat[6];
  assert(deck_scope_grid(g,0,0,8,20,1,0,1,2,3,flat,6)==6);
  assert(flat[0].x==0 && flat[2].x==8 && flat[0].a==255);
 }
 file_cache_free(&e->files);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);free(g);
 printf("PASS: %u exact source-grid cases, stationary cache reuse, signed fractional translation, pixel coverage, gain/orientation, live growth/rewind and long FILE epochs\n",cases);
}
