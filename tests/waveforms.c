/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
#include <float.h>
static void check_ranges(void){
 float samples[8194];uint32_t random=0x5ca7c4;
 for(int i=0;i<8194;i++){
  random^=random<<13;random^=random>>17;random^=random<<5;
  samples[i]=((int32_t)(random%200001)-100000)/65536.f;
 }
 const float edges[]={0.f,-0.f,FLT_MIN,-FLT_MIN,FLT_MAX,-FLT_MAX,1.f,-1.f};
 for(int i=0;i<8;i++)samples[4091+i]=edges[i];
 for(int start=0;start<7;start++)for(int length=1;length<=4090;length+=17){
  double low[2],high[2];waveform_range(samples,start,start+length,low,high);
  for(int ch=0;ch<2;ch++){
   double expected_low=1,expected_high=-1;
   for(int i=start;i<start+length;i++){
    expected_low=fmin(expected_low,samples[i*2+ch]);expected_high=fmax(expected_high,samples[i*2+ch]);
   }
   assert(low[ch]==expected_low && high[ch]==expected_high);
  }
 }
}
static void check_mono(Engine *e){
 const int windows[]={2,3,7,128,255,256,512,8192,HIST};
 const int widths[]={1,3,4,5,60,137,480,992,1024};
 const double positions[]={2048.,2048.9,3072.25,4095.9,5000.};
 int16_t stereo[4096];int32_t mono[256],a[1024],b[1024];WaveInfo info,other;
 for(unsigned w=0;w<sizeof(windows)/sizeof(*windows);w++)for(unsigned c=0;c<sizeof(widths)/sizeof(*widths);c++)for(unsigned p=0;p<sizeof(positions)/sizeof(*positions);p++){
  int columns=widths[c];e->position=positions[p];
  assert(deck_waveforms(e,windows[w],columns,NULL,stereo,&info));
  e->wave_snapshot[0][0]=.125f;e->wave_snapshot[1][0]=-.125f;
  deck_wave_info(e,&other);
  assert(e->wave_snapshot[0][0]==.125f && e->wave_snapshot[1][0]==-.125f);
  assert(info.vinyl_head==other.vinyl_head && info.live_head==other.live_head && info.written==other.written && info.oldest==other.oldest);
  assert(info.file_mode==other.file_mode && info.file_epoch==other.file_epoch && info.cue_valid==other.cue_valid && info.cue_position==other.cue_position);
  assert(deck_waveform_mono(e,windows[w],columns,mono,&other));
  assert(info.vinyl_head==other.vinyl_head && info.written==other.written && info.oldest==other.oldest && info.file_mode==other.file_mode && info.file_epoch==other.file_epoch && info.cue_valid==other.cue_valid && info.cue_position==other.cue_position);
  for(int first=0;first<columns;first+=4){
   int end=first+4<columns?first+4:columns,peak=0;
   for(int j=first*4;j<end*4;j++){int value=stereo[j];if(value<0)value=-value;if(value>peak)peak=value;}
   assert(mono[first/4]==peak);
  }
  for(int vertical=0;vertical<2;vertical++)for(int gain=0;gain<5;gain++){
   int width=vertical?57:columns,height=vertical?columns:133;
   int n=deck_scope_solid(stereo,columns,11,39,width,height,gain*.73,vertical,a);
   assert(n==deck_scope_mono(mono,columns,11,39,width,height,gain*.73,vertical,b));
   assert(!memcmp(a,b,n*4*sizeof(*a)));
  }
 }
 assert(!deck_waveform_mono(e,1,60,mono,&info));assert(!deck_waveform_mono(e,128,1025,mono,&info));
}
int main(void){
 check_ranges();
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);
 e->capacity=2048;e->written=4096;e->position=3072.25;e->ring=calloc(4096,sizeof(float));assert(e->ring);
 for(int frame=2048;frame<4096;frame++){
  e->ring[(frame%2048)*2]=(frame-2048)*.0001f;
  e->ring[(frame%2048)*2+1]=-(frame-2048)*.0001f;
 }
 int16_t live[4096],vinyl[4096],previous[4096],live_before[4096];WaveInfo info;
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.live_head==4095 && info.vinyl_head==3072.25 && info.oldest==2048);
 assert(deck_wave_info_size()==sizeof(WaveInfo) && !info.cue_valid && !info.file_mode);
 e->head_ready=1;deck_set(e,1,1);
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.cue_valid && info.cue_position==3072.25);
 assert(vinyl[128*4]>3300 && vinyl[128*4]<3400);
 // The capture head stays fixed while scratch position changes. The source
 // waveform translates by exactly the same distance beneath its center marker.
 memcpy(previous,vinyl,sizeof(previous));memcpy(live_before,live,sizeof(live_before));e->position-=64;
 assert(deck_waveforms(e,256,256,live,vinyl,&info));
 assert(info.cue_valid && info.cue_position==3072.25 && info.vinyl_head==3008.25);
 assert(vinyl[128*4]==previous[64*4]);assert(!memcmp(live,live_before,256*4*sizeof(int16_t)));assert(live[130*4]>0);
 memcpy(previous,vinyl,sizeof(previous));
 assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!memcmp(previous,vinyl,256*4*sizeof(int16_t)));
 // Missing history and unrecorded future are zero-filled, including fractional
 // windows at maximum zoom and cyclic source seams.
 e->position=2048.9;assert(deck_waveforms(e,128,480,live,vinyl,&info));
 assert(vinyl[10*4]==0 && vinyl[350*4]>0);
 assert(deck_waveforms(e,HIST,480,live,vinyl,&info));assert(vinyl[0]==0 && vinyl[479*4]==0);
 assert(deck_waveforms(e,128,992,NULL,vinyl,&info));
 // Omitting an undisplayed live stream must preserve the complete vinyl
 // result, including fractional positions and windows spanning missing data.
 for(int frames=128;frames<=HIST;frames*=2)for(int columns=60;columns<=992;columns+=233){
  assert(deck_waveforms(e,frames,columns,live,vinyl,&info));memcpy(previous,vinyl,columns*4*sizeof(int16_t));
  e->wave_snapshot[0][0]=.12345f;
  assert(deck_waveforms(e,frames,columns,NULL,vinyl,&info));
  assert(!memcmp(previous,vinyl,columns*4*sizeof(int16_t)) && e->wave_snapshot[0][0]==.12345f);
 }
 assert(!deck_waveforms(e,HIST+1,480,live,vinyl,&info));
 e->cue=oldest(e);assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(info.cue_valid);
 e->written++;assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!info.cue_valid);
 e->cue=e->position;deck_set(e,37,1);assert(deck_waveforms(e,256,256,live,vinyl,&info));assert(!info.cue_valid);
 uint32_t random=0xf07a;
 for(int i=0;i<e->capacity*2;i++){
  random^=random<<13;random^=random>>17;random^=random<<5;
  e->ring[i]=((int32_t)(random%200001)-100000)/65536.f;
 }
 check_mono(e);
 uint64_t epoch=deck_file_prepare(e,8192,8192);assert(epoch);
 assert(deck_file_window(e,2048)>epoch);epoch=e->files.epoch;
 assert(deck_file_publish(e,epoch,2048,2048,e->ring,e->ring));assert(deck_file_mode(e,1));
 check_mono(e);file_cache_free(&e->files);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: centered source waveforms, stationary hold, signed scrolling, capture independence, wrap, missing history, fractional zoom and exact LIVE/FILE mono rectangles");
}
