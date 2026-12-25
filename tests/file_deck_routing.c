/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static FileCache *program(double frequency){
 const int frames=32768;FileCache *cache=deck_file_stage(65536,frames);assert(cache);
 float samples[2048*2];
 for(int start=0;start<frames;start+=2048){
  for(int n=0;n<2048;n++)for(int ch=0;ch<2;ch++)samples[n*2+ch]=(float)(.08*sin((start+n)*frequency+ch*.7));
  assert(deck_file_stage_publish(cache,start,2048,samples,samples));
 }
 return cache;
}
static void load(Engine *e,double frequency){
 assert(deck_file_adopt(e,program(frequency),1,8192,1));
 deck_set(e,0,1);e->level=e->cut=1;e->mechanics.record_omega=e->mechanics.platter_omega=MK2_OMEGA;
}
static DeckRouting routes(DeckSession *s){DeckRouting r;assert(session_core_routes(s,&r));return r;}
static void paired_file_capture(int source){
 DeckSession *s=session_core_open(65536);assert(s);int target=1-source;load(s->deck[source],.043);
 assert(session_core_capture(s,source,DECK_INPUT_OTHER));
 assert(session_core_capture(s,target,DECK_INPUT_OTHER));
 DeckRouting r=routes(s);assert(r.file[source] && !r.file[target] && r.capture[0]==DECK_INPUT_OTHER && r.capture[1]==DECK_INPUT_OTHER);
 uint64_t before[2]={s->deck[0]->written,s->deck[1]->written};int16_t out[BLOCK*2];double power=0;
 for(int block=0;block<40;block++){
  assert(session_core_render(s,out,BLOCK)==BLOCK);
  for(int deck=0;deck<2;deck++){
   Engine *e=s->deck[deck];uint64_t first=e->written-BLOCK;
   for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)assert(e->ring[((first+i)%e->capacity)*2+ch]==s->stem[1-deck][i*2+ch]);
  }
  for(int i=0;i<BLOCK*2;i++)power+=s->stem[source][i]*s->stem[source][i];
 }
 assert(power>1);for(int deck=0;deck<2;deck++)assert(s->deck[deck]->written==before[deck]+40*BLOCK);
 Engine *file=s->deck[source];double position=file->position;float *old=file->files.raw;
 deck_set(file,1,1);assert(deck_panel_bits(file)==3);
 assert(!deck_file_mode(file,0));assert(file->file_mode && file->position==position);
 char error[256];deck_file_error(file,error,sizeof(error));assert(strstr(error,"FEEDBACK LOOP"));
 deck_set(file,14,1);assert(file->file_mode && file->position==position);
 assert(!deck_file_prepare(file,65536,32768));assert(file->files.raw==old);
 FileCache *rejected=program(.071);assert(!deck_file_adopt(file,rejected,0,8192,1));assert(file->files.raw==old);deck_file_discard(rejected);
 /* A rejected exchange keeps both buffers. Success transfers the old
  * window to the loader, which can retain it across a render. */
 FileCache *stage=program(.057);float *next=stage->raw;
 uint64_t epoch=file->files.epoch;
 assert(!deck_file_exchange(file,stage,0,8192,1));
 assert(stage->raw==next && file->files.raw==old && file->files.epoch==epoch);
 assert(deck_panel_bits(file)==3);
 assert(deck_file_exchange(file,stage,1,8192,1)>epoch);
 assert(deck_panel_bits(file)==1);
 assert(file->files.raw==next && stage->raw==old && stage->epoch==epoch);
 assert(session_core_render(s,out,BLOCK)==BLOCK);
 deck_file_discard(stage);
 /* Active replacement must not fail on its internal bookmark switch. */
 load(file,.071);assert(file->file_mode && deck_routing_valid(&(DeckRouting){.capture={2,2},.file={1,1}}));
 assert(session_core_render(s,out,BLOCK)==BLOCK);
 deck_set(file,1,1);assert(deck_panel_bits(file)==3);
 assert(session_core_route(s,source,DECK_INPUT_ANALOG,0));assert(deck_panel_bits(file)==1);
 assert(session_core_route(s,source,DECK_INPUT_ANALOG,1));assert(deck_panel_bits(file)==3);
 assert(deck_file_mode(file,0));assert(deck_panel_bits(file)==1);
 deck_file_error(file,error,sizeof(error));assert(!error[0]);
 r=routes(s);assert(!r.file[0] && !r.file[1] && deck_routing_valid(&r));
 r.file[source]=1;assert(session_core_restore(s,&r));assert(deck_panel_bits(file)==3);
 assert(deck_file_adopt(file,program(.057),1,8192,3));assert(!deck_panel_bits(file));
 deck_set(file,1,1);assert(deck_panel_bits(file)==2);
 assert(deck_file_clear(file));assert(!deck_panel_bits(file));
 session_core_close(s);
}
typedef struct {DeckSession *session;int deck,capture,result;unsigned *ready,*start;} Job;
static void *change(void *arg){
 Job *j=arg;__atomic_fetch_add(j->ready,1,__ATOMIC_RELEASE);
 while(!__atomic_load_n(j->start,__ATOMIC_ACQUIRE))sched_yield();
 j->result=j->capture?session_core_capture(j->session,j->deck,DECK_INPUT_OTHER):deck_file_mode(j->session->deck[j->deck],0);
 return NULL;
}
static void race(DeckSession *s,int captures){
 for(int round=0;round<100;round++){
  DeckRouting initial={{DECK_INPUT_OTHER,captures?DECK_INPUT_USB:DECK_INPUT_OTHER},{1,captures?0:1}};
  assert(session_core_restore(s,&initial));unsigned ready=0,start=0;pthread_t threads[2];
  Job jobs[2]={{s,0,0,0,&ready,&start},{s,1,captures,0,&ready,&start}};
  for(int i=0;i<2;i++)assert(!pthread_create(&threads[i],NULL,change,&jobs[i]));
  while(__atomic_load_n(&ready,__ATOMIC_ACQUIRE)!=2)sched_yield();
  __atomic_store_n(&start,1,__ATOMIC_RELEASE);
  for(int i=0;i<2;i++)assert(!pthread_join(threads[i],NULL));
  assert(jobs[0].result+jobs[1].result==1);
  DeckRouting r=routes(s);assert(deck_routing_valid(&r));
  for(int i=0;i<2;i++)assert(r.file[i]==s->deck[i]->file_mode);
 }
}
static void assisted_queue(void){
 DeckSession *s[2]={session_core_open(65536),session_core_open(65536)};
 assert(s[0] && s[1] && stem_worker_start(s[1],-1,0));
 for(int v=0;v<2;v++){
  load(s[v]->deck[0],.035);load(s[v]->deck[1],.047);
  Engine *b=s[v]->deck[1];
  assert(!deck_file_queue_request(b,8192,31));
  assert(deck_file_queue_arm(b,program(.057),12000,31,b->files.epoch,1));
 }
 for(int n=0;n<40;n++){
  int16_t out[2][BLOCK*2];
  for(int v=0;v<2;v++){
   Engine *a=s[v]->deck[0],*b=s[v]->deck[1];
   a->held=1;a->position=13000;a->velocity=n%2?31.71:-31.71;
   a->remaining=BLOCK;a->target=a->position+BLOCK*a->velocity;
   b->held=n<5;
   if(n==5){b->position=8192;b->velocity=1;}
   assert(session_core_render(s[v],out[v],BLOCK)==BLOCK);
   assert(b->file_queue_consumed==(n<5?0:31));
   FileCache *retired=deck_file_queue_retired(b);
   assert((retired!=NULL)==(n==5));if(retired)deck_file_discard(retired);
  }
  assert(!memcmp(out[0],out[1],sizeof(out[0])));
  assert(!memcmp(s[0]->stem,s[1]->stem,sizeof(s[0]->stem)));
  assert(s[0]->deck[1]->position==s[1]->deck[1]->position);
 }
 session_core_close(s[0]);session_core_close(s[1]);
 puts("PASS: serial and assisted FILE queue handoff during opposite high-speed motion");
}
int main(void){
 assisted_queue();
 paired_file_capture(0);paired_file_capture(1);
 DeckSession *s=session_core_open(65536);assert(s);load(s->deck[0],.043);load(s->deck[1],.071);
 race(s,0);race(s,1);session_core_close(s);
 puts("PASS: reciprocal FILE capture, current pre-fader stereo taps, background histories, guarded LIVE/prepare/adoption, active replacement and 200 concurrent graph transitions");return 0;
}
