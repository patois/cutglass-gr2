/* SPDX-License-Identifier: MIT */
#define _GNU_SOURCE
#include <assert.h>
#include <pthread.h>
#include "../app/file_cache.h"
static pthread_mutex_t *watched;
static FileCache *replaced;
static int acquisitions;
static int observed_lock(pthread_mutex_t *lock){
 int rc=pthread_mutex_lock(lock);
 if(!rc && lock==watched){
  ++acquisitions;
  if(replaced && acquisitions==2){
   /* Simulate a seek winning the race just before the second copy.
    * Keep the expected join point so only the epoch can reject it. */
   assert(file_cache_reset(replaced,replaced->epoch+1,replaced->total,replaced->end));
  }
 }
 return rc;
}
static float *read_target;
static int observed_unlock(pthread_mutex_t *lock){
 if(lock==watched && read_target){
  int offset=(acquisitions-1)*1024;
  assert(read_target[offset]==-1);
  if(offset)assert(read_target[offset-1]==(float)(offset-1));
 }
 return pthread_mutex_unlock(lock);
}
#define pthread_mutex_unlock observed_unlock
#define pthread_mutex_lock observed_lock
#include "../app/engine.c"
#undef pthread_mutex_lock
#undef pthread_mutex_unlock
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);
 e->capacity=65536;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 mechanics_init(&e->mechanics);e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
 e->mix=e->mix_current=1;e->monitor=e->live_level=e->input_gain=e->cut=e->level=1;
 e->rpm=100./3;e->playing=1;e->torque=1/.7;e->brake=1/.3;
 return e;
}
static void destroy(Engine *e){file_cache_free(&e->files);free(e->groove);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
static void capture_samples(Engine *e,int count){
 int16_t block[BLOCK*2];
 while(count){int n=count>BLOCK?BLOCK:count;
  for(int i=0;i<n;i++)for(int ch=0;ch<2;ch++)block[i*2+ch]=(int16_t)(9000*sin((e->written+i)*(.043+ch*.017)));
  deck_append(e,block,n);count-=n;
 }
}
static void publish(Engine *e,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *encoded){
 for(int done=0;done<frames;){int n=frames-done;if(n>512)n=512;
  assert(deck_file_publish(e,epoch,start+done,n,raw+done*2,encoded+done*2));done+=n;
 }
}
static void compare_file_encoder(void){
 enum { N=1025 };
 float raw[N*2],expected[N*2],out[N*2];
 PhonoFilter filter={0};PhonoAdvance phase={0};
 uint32_t seed=517;
 for(int i=0;i<N;i++){
  float velocity[2],frame[2];
  for(int ch=0;ch<2;ch++){
   seed=1664525u*seed+1013904223u;
   float x=i>600 && i<900?0:(float)((int32_t)seed/2147483648.);
   raw[i*2+ch]=x;velocity[ch]=(float)phono_step(&filter,ch,x,1);
  }
  phono_advance(&phase,velocity,frame);
  if(i>=PHONO_CAPTURE_LAG)memcpy(expected+2*(i-PHONO_CAPTURE_LAG),frame,sizeof(frame));
 }
 // Compare every partial file block and odd/even tail with the scalar reference.
 for(int size=PHONO_CAPTURE_LAG+1;size<=N;size++){
  int count=size-PHONO_CAPTURE_LAG;
  out[2*count]=42;
  assert(deck_file_encode(raw,size,out)==count);
  assert(!memcmp(expected,out,2*count*sizeof(float)));
  assert(out[2*count]==42);
 }
 // Check every capture size, then vary it across calls. No incomplete
 // output may become readable while the phase filter waits for lookahead.
 for(int size=0;size<=BLOCK;size++){
  Engine *e=fixture();
  e->groove=calloc((size_t)e->capacity*2,sizeof(float));assert(e->groove);
  for(int i=0;i<N;){
   int n=size?size:1+(i*31+17)%BLOCK;
   if(n>N-i)n=N-i;
   deck_append_float(e,raw+i*2,n);i+=n;
   int ready=i>PHONO_CAPTURE_LAG?i-PHONO_CAPTURE_LAG:0;
   assert(e->groove_written==(uint64_t)ready);
  }
  assert(!memcmp(expected,e->groove,2*(N-PHONO_CAPTURE_LAG)*sizeof(float)));
  destroy(e);
 }
 // Preroll must seed the filters without occupying the output buffer.
 for(int i=0;i<PHONO_PHASE_TAPS;i++)assert(fabs(phono_phase_impulse[i])<1.);
 for(int skip=0;skip<N-PHONO_CAPTURE_LAG;skip++){
  int count=N-PHONO_CAPTURE_LAG-skip;
  out[2*count]=42;
  assert(deck_file_encode_window(raw,N,out,skip)==count);
  assert(!memcmp(expected+2*skip,out,2*count*sizeof(float)));
  assert(out[2*count]==42);
 }
 assert(!deck_file_encode_window(raw,N,out,-1));
 assert(!deck_file_encode_window(raw,N,out,N-PHONO_CAPTURE_LAG));
 assert(!deck_file_encode_window(raw,N,out,INT_MAX));
 raw[0]=NAN;assert(!deck_file_encode(raw,N,out));
 assert(!deck_file_encode_window(raw,N,out,512));
 raw[0]=3e38f;assert(!deck_file_encode(raw,N,out));
 assert(!deck_file_encode_window(raw,N,out,512));
}
static void retained_read_locks(void){
 Engine *e=fixture();
 assert(file_cache_init(&e->files,2048));
 assert(file_cache_reset(&e->files,1,16000,0));
 uint64_t first=0;
 assert(file_cache_layout(&e->files,&first,1,2000));
 float raw[2050],out[2052];
 for(int i=0;i<2050;i++)raw[i]=(float)i;
 assert(deck_file_publish(e,1,0,1025,raw,raw));
 watched=&e->lock;read_target=out;
 for(int repeat=0;repeat<2;repeat++){
  for(int i=0;i<2052;i++)out[i]=-1;
  acquisitions=0;
  assert(repeat?deck_file_repeat_read(e,1,2000,0,1025,out):deck_file_tempo_read(e,1,0,1025,out));
  assert(acquisitions==3 && !memcmp(raw,out,sizeof raw) && out[2050]==-1);
 }
 for(int i=0;i<2052;i++)out[i]=-1;
 acquisitions=0;replaced=&e->files;
 assert(!deck_file_repeat_read(e,1,2000,0,1025,out));
 assert(acquisitions==2 && out[1023]==1023 && out[1024]==-1);
 read_target=NULL;watched=NULL;replaced=NULL;acquisitions=0;destroy(e);
 puts("PASS: tempo and repeat destinations written after unlock, replacement stops the next cell");
}
static void publication_locks(void){
 Engine *e=fixture();
 assert(file_cache_init(&e->files,8192));
 assert(file_cache_reset(&e->files,1,16000,0));
 float raw[2050]={0},groove[2050]={0};
 watched=&e->lock;
 for(int i=0;i<1024;i++){
  raw[i]=i%2?INFINITY:-NAN;
  assert(!deck_file_publish(e,1,0,512,raw,groove));
  raw[i]=.25f;
  groove[i]=i%2?NAN:-INFINITY;
  assert(!deck_file_publish(e,1,0,512,raw,groove));
  groove[i]=-.5f;
 }
 assert(acquisitions==0 && e->files.end==0);
 raw[1024]=1;groove[1024]=-1;
 replaced=&e->files;
 assert(!deck_file_publish_batch(e,1,0,1025,raw,groove,0));
 assert(acquisitions==2 && e->files.epoch==2 && e->files.first==512 && e->files.end==512);
 assert(e->files.raw[1024]==0 && e->files.groove[1024]==0);
 replaced=NULL;acquisitions=0;
 assert(deck_file_publish_batch(e,2,512,1025,raw,groove,0));
 assert(acquisitions==3 && e->files.end==1537);
 assert(e->files.raw[2048]==1 && e->files.groove[2048]==-1);
 watched=NULL;destroy(e);
 puts("PASS: invalid cells rejected before locking, epoch rechecked on every 512-frame copy");
}
static void finite_scan(void){
 float buffer[38];
 /* Both signs, every exponent, and nonzero mantissas including
  * signaling NaNs. Exercise both vector halves and the scalar tail. */
 for(unsigned exponent=0;exponent<256;exponent++)for(unsigned sign=0;sign<2;sign++){
  for(int j=0;j<19;j++){
   memset(buffer,0,sizeof(buffer));
   uint32_t bits=(sign<<31)|(exponent<<23)|(j%3==0?0:j%3==1?1:0x7fffff);
   memcpy(buffer+j,&bits,sizeof(bits));
   assert(deck_file_samples_finite(buffer,19)==(exponent!=255));
  }
 }
 const float good[]={0,-0.f,FLT_MAX,-FLT_MAX,FLT_MIN,-FLT_MIN,FLT_TRUE_MIN,-FLT_TRUE_MIN};
 for(int i=0;i<38;i++)buffer[i]=good[i%8];
 for(int offset=0;offset<4;offset++)for(int n=1;n<=33;n++){
  float *p=buffer+offset;
  float tail=p[n];p[n]=NAN;
  assert(deck_file_samples_finite(p,n));
  for(int j=0;j<n;j++){
   float saved=p[j];p[j]=j%2?-NAN:INFINITY;
   assert(!deck_file_samples_finite(p,n));p[j]=saved;
  }
  p[n]=tail;
 }
}
static void loop_encoding(void){
 enum {N=22031};
 float raw[N*2],out[N*2],ref[N*2];
 int units[]={1,3,7,8,127,128,129,513,4703,10001};
 int hits=0;
 for(unsigned i=0;i<sizeof units/sizeof units[0];i++){
  int unit=units[i];
  for(int j=0;j<N*2;j++)raw[j]=.4*sin((j%(unit*2))*.074);
  for(int skip=0;skip<=4800;skip+=4800){
   int frames=N-(int)i,count=frames-PHONO_CAPTURE_LAG-skip;
   int copied=0;out[2*count]=42;
   assert(deck_file_encode_window(raw,frames,ref,skip)==count);
   assert(file_encode_program(raw,frames,out,skip,unit,&copied)==count);
   assert(!memcmp(ref,out,count*2*sizeof(float)) && out[2*count]==42);
   if(copied)hits++;
   raw[2*frames-1]+=.125f;copied=0;
   assert(file_encode_program(raw,frames,out,skip,unit,&copied)==count && !copied);
   assert(deck_file_encode_window(raw,frames,ref,skip)==count);
   assert(!memcmp(ref,out,count*2*sizeof(float)));
   raw[2*frames-1]=.4*sin(((2*frames-1)%(unit*2))*.074);
  }
 }
 // Even an exactly periodic suffix cannot erase a preceding impulse.
 memset(raw,0,sizeof raw);
 int anchor=(PHONO_CAPTURE_LAG+4096+127)/128*128;
 raw[2*anchor-1]=1;
 int copied=0,count=N-PHONO_CAPTURE_LAG;
 assert(file_encode_program(raw,N,out,0,1,&copied)==count && !copied);
 assert(deck_file_encode_window(raw,N,ref,0)==count);
 assert(!memcmp(ref,out,count*2*sizeof(float)));
 assert(deck_file_encode_loop(raw,N,out,0,INT_MAX)==count);
 assert(!memcmp(ref,out,count*2*sizeof(float)));
 raw[N*2-1]=NAN;assert(!deck_file_encode_loop(raw,N,out,0,1));
 assert(hits>=12);
 printf("PASS: %d periodic windows reused, exact encoder output and changed-tail fallback\n",hits);
}
int main(void){
 loop_encoding();
 finite_scan();retained_read_locks();publication_locks();compare_file_encoder();
 float finite[]={0,-0.0f,1,-1,1e30f,1e-30f};
 assert(deck_file_samples_finite(NULL,0) && deck_file_samples_finite(finite,6));
 assert(!deck_file_samples_finite(NULL,1) && !deck_file_samples_finite(finite,-1) && !deck_file_samples_finite(finite,RATE*20+1));
 for(int i=0;i<6;i++){
  float prior=finite[i];finite[i]=NAN;assert(!deck_file_samples_finite(finite,6));
  finite[i]=INFINITY;assert(!deck_file_samples_finite(finite,6));
  finite[i]=-INFINITY;assert(!deck_file_samples_finite(finite,6));finite[i]=prior;
 }
 assert(filters_prepare());const int frames=120000;
 float *raw=calloc(frames*2,sizeof(float)),*encoded=calloc(frames*2,sizeof(float)),*piece=calloc(frames*2,sizeof(float));assert(raw && encoded && piece);
 for(int i=0;i<frames;i++)for(int ch=0;ch<2;ch++)raw[i*2+ch]=(float)(.2*sin(i*(i<20000?.13:.047)+ch*.9));
 assert(deck_file_encode(raw,frames,encoded)==frames-PHONO_CAPTURE_LAG);
 assert(deck_file_encode(raw+32000*2,frames-32000,piece)==frames-32000-PHONO_CAPTURE_LAG);
 for(int i=80000;i<frames-PHONO_CAPTURE_LAG;i++)for(int ch=0;ch<2;ch++)assert(fabs(encoded[i*2+ch]-piece[(i-32000)*2+ch])<1e-6);
 // The selected-file path and the established live-history path must render
 // the same program, including a track join and reverse hand movement.
 for(int phono=0;phono<2;phono++)for(int sign=-1;sign<=1;sign+=2){
  Engine *e=fixture(),*reference=fixture();capture_samples(e,30000);
  uint64_t epoch=deck_file_prepare(e,65536,400000);assert(epoch);publish(e,epoch,0,50000,raw,encoded);
  assert(deck_file_mode(e,1));assert(deck_file_seek(e,sign>0?19000:21000));
  memcpy(reference->ring,raw,50000*2*sizeof(float));reference->written=50000;reference->head_ready=1;reference->position=reference->target=e->position;
  reference->groove=calloc((size_t)reference->capacity*2,sizeof(float));assert(reference->groove);memcpy(reference->groove,encoded,50000*2*sizeof(float));reference->groove_written=50000;
  e->cartridge=reference->cartridge=phono;e->phono_wet=reference->phono_wet=phono;
  deck_set(e,10,1);deck_set(reference,10,1);deck_drag(e,sign*3600,.05,sign*2);deck_drag(reference,sign*3600,.05,sign*2);
  int16_t a[BLOCK*2],b[BLOCK*2];
  for(int block=0;block<24;block++){
   capture_samples(e,BLOCK);deck_render(e,a,BLOCK);deck_render(reference,b,BLOCK);
   for(int i=0;i<BLOCK*2;i++)assert(abs(a[i]-b[i])<=1);
   assert(fabs(e->position-reference->position)<1e-8);
  }
  double held=e->position;uint64_t before=e->written;
  for(int block=0;block<80;block++){capture_samples(e,BLOCK);deck_render(e,a,BLOCK);}
  assert(e->position==held && e->written==before+80*BLOCK);
  int16_t scope[128*4],expected[128*4];WaveInfo info,other;
  assert(deck_waveforms(e,2048,128,NULL,scope,&info));assert(deck_waveforms(reference,2048,128,NULL,expected,&other));
  assert(info.file_mode && info.file_epoch==epoch && !other.file_mode);
  assert(!memcmp(scope,expected,sizeof(scope)));
  destroy(e);destroy(reference);
 }
 // A pending file startup silences only the vinyl branch. Live monitoring
 // remains available, and explicitly selecting LIVE clears the gate.
 Engine *pending=fixture();capture_samples(pending,30000);pending->head_ready=1;pending->position=pending->target=20000;
 deck_set(pending,25,1);int16_t muted[BLOCK*2];
 for(int block=0;block<8;block++){deck_render(pending,muted,BLOCK);for(int i=0;i<BLOCK*2;i++)assert(muted[i]==0);}
 pending->mix=pending->mix_current=0;int audible=0;
 for(int block=0;block<8;block++){capture_samples(pending,BLOCK);deck_render(pending,muted,BLOCK);for(int i=0;i<BLOCK*2;i++)audible|=muted[i]!=0;}
 assert(audible);assert(deck_file_mode(pending,0));assert(!pending->vinyl_pending);destroy(pending);
 // A cache miss silences the branch without snapping the needle to a loaded
 // window or borrowing the unrelated live-capture position.
 Engine *e=fixture();capture_samples(e,30000);e->head_ready=1;e->position=e->target=25000;deck_set(e,1,1);
 uint64_t epoch=deck_file_prepare(e,65536,400000);publish(e,epoch,0,30000,raw,encoded);assert(deck_file_mode(e,1));
 assert(deck_file_seek(e,300000));int16_t output[BLOCK*2];deck_render(e,output,BLOCK);
 assert(e->position>300000 && e->position<300200 && e->boundary==3);
 FileStatus status;deck_file_status(e,&status);assert(status.mode && status.loading);
 assert(status.last_position==(double)e->files.total-2);
 FileStatus quick={.epoch=UINT64_MAX};
 pthread_mutex_lock(&e->lock);
 assert(!deck_file_try_status(e,&quick) && quick.epoch==UINT64_MAX);
 pthread_mutex_unlock(&e->lock);
 assert(deck_file_try_status(e,&quick));
 assert(quick.epoch==epoch && quick.loading && quick.position==status.position && quick.mode);
 double head=e->position;uint64_t replacement=deck_file_window(e,290000);assert(replacement>epoch);
 assert(!deck_file_publish(e,epoch,290000,128,raw,encoded));publish(e,replacement,290000,30000,raw,encoded);
 assert(e->position==head);deck_file_status(e,&status);assert(!status.loading);
 assert(deck_file_try_status(e,&quick));
 assert(quick.epoch==replacement && !quick.loading && quick.first==290000 && quick.end==320000);
 deck_set(e,1,1);double file_cue=e->cue;assert(deck_file_mode(e,0));assert(e->position==25000 && e->cue==25000 && e->cue_set);
 WaveInfo cue_info;int16_t cue_scope[128*4];
 assert(deck_waveforms(e,256,128,NULL,cue_scope,&cue_info));assert(cue_info.cue_valid && cue_info.cue_position==25000 && !cue_info.file_mode);
 deck_set(e,37,1);assert(!e->cue_set && e->position==25000 && e->playing);
 assert(deck_file_mode(e,1));assert(e->position==head && e->cue==file_cue);
 assert(deck_waveforms(e,256,128,NULL,cue_scope,&cue_info));assert(cue_info.cue_valid && cue_info.cue_position==file_cue && cue_info.file_mode && cue_info.file_epoch==replacement);
 deck_set(e,10,1);deck_set(e,37,1);assert(e->held && e->playing && e->position==head);
 assert(deck_waveforms(e,256,128,NULL,cue_scope,&cue_info));assert(!cue_info.cue_valid);
 deck_set(e,10,0);assert(deck_file_mode(e,0));assert(!e->cue_set);
 assert(deck_file_mode(e,1));assert(!e->cue_set);
 deck_set(e,14,1);assert(!e->file_mode && e->position==live_position(e));
 destroy(e);
 // Even with a missing file window and an overwritten capture history, the
 // independent live mixer branch must produce the established monitor signal.
 e=fixture();Engine *reference=fixture();capture_samples(e,90000);capture_samples(reference,90000);
 epoch=deck_file_prepare(e,65536,400000);publish(e,epoch,0,30000,raw,encoded);assert(deck_file_mode(e,1));assert(deck_file_seek(e,300000));
 e->mix=e->mix_current=reference->mix=reference->mix_current=0;
 for(int block=0;block<100;block++){
  capture_samples(e,BLOCK);capture_samples(reference,BLOCK);int16_t a[BLOCK*2],b[BLOCK*2];
  deck_render(e,a,BLOCK);deck_render(reference,b,BLOCK);assert(!memcmp(a,b,sizeof(a)));
 }
 destroy(e);destroy(reference);free(raw);free(encoded);free(piece);
 puts("PASS: file/live source separation, signed DIGITAL/PHONO program equivalence, cross-track movement, held capture, source waveforms, cache-miss clock, epochs, bookmarks and jump live");
}
