/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * UI-owned source-aligned peak bins. Included after Engine/WaveInfo helpers.
 * No allocation, reduction or graphics work runs in an audio callback. */
#ifndef CUTGLASS_MONITOR_GRID_H
#define CUTGLASS_MONITOR_GRID_H
#define MONITOR_BINS 258
#define MONITOR_CACHE 512
_Static_assert(MONITOR_CACHE>=MONITOR_BINS,"Visible bins must occupy distinct cache slots");
#define MONITOR_COPY (HIST*2+8)
typedef struct {
 int64_t id,first,end;
 int peak;uint8_t valid,complete;
} MonitorBin;
typedef struct {
 double offset,width;
 int peak;
} MonitorBar;
typedef struct {
 int frames,columns,mode,count;
 double head;
 int64_t window_first,window_end,retained_first,retained_end;
 uint64_t epoch,written,reductions,copied_frames,revision;
 const float *source;
 MonitorBin cache[MONITOR_CACHE];
 MonitorBar bars[MONITOR_BINS];
 float samples[MONITOR_COPY*2];
} MonitorGrid;
unsigned deck_waveform_grid_size(void){return sizeof(MonitorGrid);}
uint64_t deck_waveform_grid_reductions(const MonitorGrid *g){return g?g->reductions:0;}
static int64_t monitor_floor_div(int64_t a,int64_t b){
 int64_t q=a/b,r=a%b;return q-(r<0);
}
static int monitor_slot(int64_t id){return (int)((id%MONITOR_CACHE+MONITOR_CACHE)%MONITOR_CACHE);}
static int monitor_peak(const float *samples,int count){
 if(!count)return 0;
 double low[2],high[2];waveform_range(samples,0,count,low,high);
 int peak=0;
 for(int ch=0;ch<2;ch++){
  int a=(int)lrint(clamp(low[ch]*32768,-32768,32767));
  int b=(int)lrint(clamp(high[ch]*32768,-32768,32767));
  if(a<0)a=-a;
  if(b<0)b=-b;
  if(a>peak)peak=a;
  if(b>peak)peak=b;
 }
 return peak;
}
/* Called with the engine locked. Retained data spans at most one ring. */
static void monitor_copy(float *dest,const float *source,int capacity,int64_t first,int n){
 size_t at=(uint64_t)first%(uint64_t)capacity,part=(size_t)n;
 if(part>(size_t)capacity-at)part=(size_t)capacity-at;
 memcpy(dest,source+at*2,part*2*sizeof(float));
 if(part<(size_t)n)memcpy(dest+part*2,source,((size_t)n-part)*2*sizeof(float));
}
static int monitor_grid_read(Engine *e,int frames,int columns,MonitorGrid *g,WaveInfo *info,uint64_t file_epoch,double position){
 if(!e || !g || !info || frames<2 || frames>HIST || columns<8 || columns>1024)return 0;
 /* Four display pixels per fixed rational bin, or one sample per bin at
  * close zoom. Integer arithmetic preserves source phase on long timelines. */
 int64_t unit=frames*4>columns?frames*4:columns;
 int offsets[MONITOR_BINS],used=0,count=0,dirty=0;
 MonitorBin next[MONITOR_BINS];
 pthread_mutex_lock(&e->lock);
 copy_wave_info(e,info);
 /* Playback can advance several blocks while drawing the records. Use
  * the frame head only if its source and samples are still available.
  * Retention, cue and cache metadata always come from this locked read. */
 if(file_epoch && info->file_mode && file_epoch==info->file_epoch &&
    position>=e->files.first && position<e->files.end)info->vinyl_head=position;
 double head=info->vinyl_head;
 if(!isfinite(head) || head<0 || head>(double)(UINT64_C(1)<<52)){
  pthread_mutex_unlock(&e->lock);return 0;
 }
 int64_t base=(int64_t)floor(head)-frames/2;
 double fraction=head-floor(head)-(frames%2)*.5;
 if(fraction<0){base--;fraction+=1;}
 int64_t id=monitor_floor_div(base*columns,unit);
 int64_t remainder=base*columns-id*unit;
 if(remainder+fraction*columns>=unit){id++;remainder-=unit;}
 double offset=-(remainder/(double)frames+fraction*columns/frames);
 double width=unit/(double)frames;
 const float *source=record_raw(e);int capacity=record_capacity(e);
 int64_t retained_first=(int64_t)record_cached_first(e),retained_end=(int64_t)record_cached_end(e);
 uint64_t epoch=e->file_mode?e->files.epoch:0;
 int changed=g->frames!=frames || g->columns!=columns || g->mode!=e->file_mode ||
             g->epoch!=epoch || g->source!=source || (!e->file_mode && e->written<g->written);
 /* A stationary deck still receives live capture or FILE prefetch.
  * Reuse the entire window only when retention changes stay outside
  * its outermost bins. WaveInfo above remains fresh, including cues. */
 int reusable=!changed && g->count && g->head==head &&
    (retained_first==g->retained_first || (retained_first<=g->window_first && g->retained_first<=g->window_first)) &&
    (retained_end==g->retained_end || (retained_end>=g->window_end && g->retained_end>=g->window_end));
 g->written=e->written;
 if(reusable){pthread_mutex_unlock(&e->lock);return g->count;}
 g->frames=frames;g->columns=columns;g->mode=e->file_mode;g->epoch=epoch;g->source=source;
 g->count=0;g->head=head;g->retained_first=retained_first;g->retained_end=retained_end;
 /* After a zoom, layout or source change every bin needs rebuilding.
  * Snapshot their union once at common zoom levels. Wide contiguous
  * copies held the audio lock longer on the instrument, so leave large
  * windows on the per-bin path. Match the fractional edge walk below so
  * the last subpixel bin is present even at a rounding boundary. */
 int64_t snapshot=0;
 int bulk=changed && frames<=8192;
 if(bulk){
  int64_t last=id;
  for(double x=offset;x<columns && last-id<MONITOR_BINS;x+=width)last++;
  snapshot=monitor_floor_div(id*unit,columns);
  int64_t stop=-monitor_floor_div(-last*unit,columns);
  if(snapshot<retained_first)snapshot=retained_first;
  if(stop>retained_end)stop=retained_end;
  if(stop>snapshot){
   if(!source || capacity<=0 || stop-snapshot>MONITOR_COPY || stop-snapshot>capacity){
    g->frames=0;
    pthread_mutex_unlock(&e->lock);return 0;
   }
   used=(int)(stop-snapshot);
   monitor_copy(g->samples,source,capacity,snapshot,used);
  }
  pthread_mutex_unlock(&e->lock);
 }
 if(changed)memset(g->cache,0,sizeof(g->cache));
 int64_t initial=id;double origin=offset;
 for(;offset<columns && count<MONITOR_BINS;count++,id++,offset+=width){
  /* A complete cached bin remains valid while both of its raw
   * boundaries are retained. Revisit clipped and empty bins. */
  MonitorBin *cached=&g->cache[monitor_slot(id)];
  int hit=cached->valid && cached->id==id;
  if(hit && cached->complete && cached->first>=retained_first && cached->end<=retained_end)continue;
  int64_t first=monitor_floor_div(id*unit,columns);
  int64_t end=-monitor_floor_div(-(id+1)*unit,columns);
  int complete=first>=retained_first && end<=retained_end;
  if(first<retained_first)first=retained_first;
  if(end>retained_end)end=retained_end;
  if(end<=first)first=end=0;
  if(hit && cached->first==first && cached->end==end)continue;
  int n=(int)(end-first);
  next[dirty]=(MonitorBin){.id=id,.first=first,.end=end,.valid=1,.complete=complete};
  if(bulk){
   offsets[dirty++]=n?(int)(first-snapshot):0;
   continue;
  }
  offsets[dirty++]=used;
  if(n){
   if(!source || capacity<=0 || n>MONITOR_COPY-used){pthread_mutex_unlock(&e->lock);return 0;}
   monitor_copy(g->samples+used*2,source,capacity,first,n);
   used+=n;
  }
 }
 if(!bulk)pthread_mutex_unlock(&e->lock);
 g->window_first=monitor_floor_div(initial*unit,columns);
 g->window_end=-monitor_floor_div(-id*unit,columns);
 for(int i=0;i<dirty;i++){
  next[i].peak=monitor_peak(g->samples+offsets[i]*2,(int)(next[i].end-next[i].first));
  g->cache[monitor_slot(next[i].id)]=next[i];g->reductions++;
 }
 for(int i=0;i<count;i++,origin+=width){
  g->bars[i]=(MonitorBar){.offset=origin,.width=width,.peak=g->cache[monitor_slot(initial+i)].peak};
 }
 g->copied_frames+=(uint64_t)used;g->count=count;
 if(++g->revision==0)g->revision=1;
 return count;
}
int deck_waveform_grid(Engine *e,int frames,int columns,MonitorGrid *g,WaveInfo *info){
 return monitor_grid_read(e,frames,columns,g,info,0,0);
}
uint64_t deck_waveform_frame(Engine *e,int frames,int columns,MonitorGrid *g,WaveInfo *info,uint64_t epoch,double position){
 return monitor_grid_read(e,frames,columns,g,info,epoch,position)>0?g->revision:0;
}
/* UI-owned revision includes fractional translation even if no peaks changed.
 * Always refresh WaveInfo, including on a stationary window. */
uint64_t deck_waveform_revision(Engine *e,int frames,int columns,MonitorGrid *g,WaveInfo *info){
 return deck_waveform_grid(e,frames,columns,g,info)>0?g->revision:0;
}
static int monitor_quad(DeckVertex *out,int count,int maximum,double x,double y,double w,double h,int r,int green,int b,int alpha){
 if(w<=0 || h<=0 || alpha<=0)return count;
 if(count+6>maximum)return -1;
 DeckVertex a={(float)x,(float)y,(uint8_t)r,(uint8_t)green,(uint8_t)b,(uint8_t)alpha,0,0};
 DeckVertex c=a;c.x=(float)(x+w);c.y=(float)(y+h);
 DeckVertex right=a;right.x=c.x;DeckVertex bottom=a;bottom.y=c.y;
 out[count++]=a;out[count++]=right;out[count++]=c;out[count++]=a;out[count++]=c;out[count++]=bottom;return count;
}
static int monitor_strip(DeckVertex *out,int count,int maximum,double time,double length,double low,double high,
                        int left,int top,int vertical,int r,int green,int b,int alpha){
 return monitor_quad(out,count,maximum,left+(vertical?low:time),top+(vertical?time:low),
                     vertical?high-low:length,vertical?length:high-low,r,green,b,alpha);
}
int deck_scope_grid(const MonitorGrid *g,int left,int top,int width,int height,double gain,int vertical,int r,int green,int b,DeckVertex *out,int maximum){
 if(!g || !out || !g->count || width<1 || height<1 || !isfinite(gain) || gain<0 || (vertical!=0 && vertical!=1) || maximum<0)return -1;
 int columns=vertical?height:width;if(columns!=g->columns)return -1;
 double center=(vertical?width:height)*.5,halves[MONITOR_BINS];int count=0;
 for(int i=0;i<g->count;i++)halves[i]=fmin(center,fmax(.5,g->bars[i].peak/32768.*center*gain));
 for(int i=0;i<g->count;i++){
  /* Equal heights form one opaque run. At a fractional edge the
   * shorter run owns the shared pixel. Only the two extensions need
   * separate translucent quads, preserving the original coverage. */
  int begin=i;
  double half=halves[i],start=fmax(0,g->bars[i].offset);
  while(i+1<g->count && halves[i+1]==half)i++;
  double end=fmin(columns,g->bars[i].offset+g->bars[i].width);
  if(fabs(start-round(start))<1e-7)start=round(start);
  if(fabs(end-round(end))<1e-7)end=round(end);
  double first=begin && halves[begin-1]>half?floor(start):ceil(start);
  double last=i+1<g->count && halves[i+1]>half?ceil(end):floor(end);
  if(last>first){
   count=monitor_strip(out,count,maximum,first,last-first,center-half,center+half,left,top,vertical,r,green,b,255);
   if(count<0)return -1;
  }
  /* Exact time-axis pixel coverage at a moving boundary. Its common height
   * is opaque; only the taller extension fades. Adjacent bars never overlap
   * alpha and form dark seams, and no temporal peak smoothing is applied. */
  if(i+1<g->count && end>0 && end<columns){
   double pixel=floor(end),part=end-pixel;
   if(part>1e-9 && part<1-1e-9){
    double other=halves[i+1],lo=fmin(half,other),hi=fmax(half,other);
    int alpha=(int)lrint(255*(half>other?part:1-part));
    count=monitor_strip(out,count,maximum,pixel,1,center-hi,center-lo,left,top,vertical,r,green,b,alpha);
    if(count<0)return -1;
    count=monitor_strip(out,count,maximum,pixel,1,center+lo,center+hi,left,top,vertical,r,green,b,alpha);
    if(count<0)return -1;
   }
  }
 }
 return count;
}
/* SDL's software triangle renderer can round a fractional quad's origin
 * and extent separately. Snap shared endpoints together on that backend
 * only. Time-axis coverage remains in the vertex alpha. */
int deck_scope_grid_software(const MonitorGrid *g,int left,int top,int width,int height,double gain,int vertical,int r,int green,int b,DeckVertex *out,int maximum){
 int count=deck_scope_grid(g,left,top,width,height,gain,vertical,r,green,b,out,maximum);
 for(int i=0;i<count;i++){
  out[i].x=floorf(out[i].x);
  out[i].y=floorf(out[i].y);
 }
 return count;
}
#endif
