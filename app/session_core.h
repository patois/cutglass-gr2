/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Two independent deck renderers, pre-fader recording taps, and one shared
 * stereo mixer/guard. Device I/O is owned by the session adapter, not decks.
 * Lock order is session -> deck; callers must not hold a deck lock on entry.
 */
#ifndef CUTGLASS_SESSION_CORE_H
#define CUTGLASS_SESSION_CORE_H
#include "deck_routing.h"
#include "dj_eq.h"
typedef struct {
 pthread_mutex_t lock;Engine *deck[2];DeckRouting routing;unsigned routing_word;DJEQ eq[2];
 PeakGuard guard;HFLimiter hf_limiter;DiagnosticFrame tags[2][PEAK_SLOTS];float delayed[2][PEAK_SLOTS][2],stem[2][BLOCK*2];
 float cue_audio[BLOCK*2];PeakGuard cue_guard;double cue_weights[3];int cue_enabled,cue_source;
 double mix,mix_current,lag;CrossfaderGains gains;int sharp,transition;
 uint64_t rendered,played,clipped,limited,render_lock_ns;int clip_hold,limit_hold;
} DeckSession;
void *session_core_open(int capacity){
 DeckSession *s=calloc(1,sizeof(*s));if(!s)return NULL;
 audio_mutex_init(&s->lock);s->deck[0]=deck_core_open(capacity,1,0);s->deck[1]=deck_core_open(capacity,0,0);
 if(!s->deck[0] || !s->deck[1]){deck_close(s->deck[0]);deck_close(s->deck[1]);pthread_mutex_destroy(&s->lock);free(s);return NULL;}
 for(int i=0;i<2;i++)dj_eq_init(&s->eq[i]);
 s->routing=(DeckRouting){{DECK_INPUT_ANALOG,DECK_INPUT_USB},{0,0}};
 s->routing_word=deck_routing_pack(&s->routing);
 for(int i=0;i<2;i++){s->deck[i]->routing_state=&s->routing_word;s->deck[i]->routing_deck=i;}
 s->lag=1;hf_init(&s->hf_limiter);
 s->guard.lookahead=PEAK_LOOKAHEAD-PHONO_PHASE_DELAY;return s;
}
void session_core_close(DeckSession *s){if(!s)return;deck_close(s->deck[0]);deck_close(s->deck[1]);pthread_mutex_destroy(&s->lock);free(s);}
/* Borrowed handle; its owning session must outlive all deck/file controllers. */
void *session_core_deck(DeckSession *s,int deck){return deck==0?s->deck[0]:deck==1?s->deck[1]:NULL;}
/* Restore both routes as one transaction, including inactive FILE captures.
 * Validation failure leaves routing and both source contexts untouched. */
int session_core_restore(DeckSession *s,const DeckRouting *routes){
 if(!routes || !deck_routing_valid(routes))return 0;
 pthread_mutex_lock(&s->lock);
 for(int i=0;i<2;i++)pthread_mutex_lock(&s->deck[i]->lock);
 int ok=1;
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];
  if((e->held && routes->file[i]!=e->file_mode) || (routes->file[i] && (!e->files.capacity || e->files.end<=e->files.first)))ok=0;
 }
 if(ok){
  for(int i=0;i<2;i++)if(s->routing.capture[i]!=routes->capture[i])s->deck[i]->source_jump_pending=0;
  __atomic_store_n(&s->routing_word,deck_routing_pack(routes),__ATOMIC_RELEASE);
  s->routing=*routes;
  for(int i=0;i<2;i++){source_mode_locked(s->deck[i],routes->file[i]);s->deck[i]->vinyl_pending=0;}
 }
 for(int i=1;i>=0;i--)pthread_mutex_unlock(&s->deck[i]->lock);
 pthread_mutex_unlock(&s->lock);return ok;
}
int session_core_route(DeckSession *s,int deck,int capture,int file){
 if(deck<0 || deck>1)return 0;
 pthread_mutex_lock(&s->lock);DeckRouting next;
 Engine *e=deck==0?s->deck[0]:s->deck[1];
 pthread_mutex_lock(&e->lock);
 int ok=deck>=0 && deck<2 && capture>=DECK_INPUT_ANALOG && capture<=DECK_INPUT_OTHER && file>=0 && file<=1;
 if(ok){
  ok=!(e->held && file!=e->file_mode) && (!file || (e->files.capacity && e->files.end>e->files.first)) && deck_routing_change(&s->routing_word,deck,capture,file,&next);
  if(ok){
   if(s->routing.capture[deck]!=capture)e->source_jump_pending=0;
   s->routing=next;source_mode_apply_locked(e,file);e->vinyl_pending=0;
  }
 }
 pthread_mutex_unlock(&e->lock);
 pthread_mutex_unlock(&s->lock);return ok;
}
int session_core_routes(DeckSession *s,DeckRouting *routes){
 if(!routes)return 0;
 pthread_mutex_lock(&s->lock);*routes=deck_routing_load(&s->routing_word);
 pthread_mutex_unlock(&s->lock);return 1;
}
int session_core_capture_flags(DeckSession *s,int deck,int capture,int jump_live){
 if(deck<0 || deck>1)return 0;
 pthread_mutex_lock(&s->lock);DeckRouting next;
 int ok=capture>=DECK_INPUT_ANALOG && capture<=DECK_INPUT_OTHER && deck_routing_change(&s->routing_word,deck,capture,-1,&next);
 if(ok){
  if(s->routing.capture[deck]!=capture){
   Engine *e=deck==0?s->deck[0]:s->deck[1];pthread_mutex_lock(&e->lock);
   e->source_jump_pending=jump_live!=0;e->source_jump_epoch=e->written;
   memset(&e->live_beats,0,sizeof(e->live_beats));pthread_mutex_unlock(&e->lock);
  }
  s->routing=next;
 }
 pthread_mutex_unlock(&s->lock);return ok;
}
int session_core_capture(DeckSession *s,int deck,int capture){return session_core_capture_flags(s,deck,capture,0);}
void session_core_mix(DeckSession *s,double position,int sharp,double lag){
 if(!isfinite(position) || !isfinite(lag))return;
 pthread_mutex_lock(&s->lock);s->mix=clamp(position,0,1);s->lag=clamp(lag,0,5);
 int curve=sharp>=0 && sharp<=3?sharp:0;
 if(s->sharp!=curve)s->transition=1;
 s->sharp=curve;pthread_mutex_unlock(&s->lock);
}
/* Prepare targets under the same lock as render, never in the sample loop. */
void session_core_eq(DeckSession *s,int deck,int parameter,double value){
 if(deck<0 || deck>1 || parameter<0 || parameter>4 || !isfinite(value))return;
 pthread_mutex_lock(&s->lock);
 if(parameter==4){for(int i=0;i<2;i++)dj_eq_set(&s->eq[i],parameter,value);}
 else dj_eq_set(&s->eq[deck],parameter,value);
 pthread_mutex_unlock(&s->lock);
}
void session_core_hf_limiter(DeckSession *s,int enabled){
 pthread_mutex_lock(&s->lock);s->hf_limiter.enabled=enabled!=0;pthread_mutex_unlock(&s->lock);
}
int session_core_append(DeckSession *s,int input,const int16_t *samples,int frames){
 if(!samples || frames<1 || frames>BLOCK || (input!=DECK_INPUT_ANALOG && input!=DECK_INPUT_USB))return 0;
 pthread_mutex_lock(&s->lock);unsigned mask=deck_routing_subscribers(&s->routing,input);
 for(int deck=0;deck<2;deck++)if(mask&(1U<<deck)){
  Engine *e=s->deck[deck];pthread_mutex_lock(&e->lock);deck_append(e,samples,frames);e->recording=1;pthread_mutex_unlock(&e->lock);
 }
 pthread_mutex_unlock(&s->lock);return 1;
}
int session_core_render(DeckSession *s,int16_t *out,int frames){
 if(!out || frames<1 || frames>BLOCK)return 0;
 uint64_t wait_start=audio_clock_ns(CLOCK_MONOTONIC);
 pthread_mutex_lock(&s->lock);s->render_lock_ns=audio_clock_ns(CLOCK_MONOTONIC)-wait_start;int order[2];
 for(int i=0;i<2;i++){
  wait_start=audio_clock_ns(CLOCK_MONOTONIC);pthread_mutex_lock(&s->deck[i]->lock);
  s->render_lock_ns+=audio_clock_ns(CLOCK_MONOTONIC)-wait_start;
 }
 s->routing=deck_routing_load(&s->routing_word);
 if(!deck_routing_order(&s->routing,order)){
  for(int i=1;i>=0;i--)pthread_mutex_unlock(&s->deck[i]->lock);
  pthread_mutex_unlock(&s->lock);return 0;
 }
 unsigned rendered=0,deferred=0;
 for(int k=0;k<2;k++){
  int deck=order[k];Engine *e=s->deck[deck];
  if(s->routing.capture[deck]==DECK_INPUT_OTHER){
   if(rendered&(1U<<(1-deck))){deck_append_float(e,s->stem[1-deck],frames);e->recording=1;}
   else deferred|=1U<<deck;
  }
  deck_render_stem(e,s->stem[deck],frames);dj_eq_process(&s->eq[deck],s->stem[deck],frames);rendered|=1U<<deck;
 }
 /* A FILE source can be rendered before the deck it records in the
  * background. Append that current block after both independent stems exist. */
 for(int i=0;i<2;i++)if(deferred&(1U<<i)){deck_append_float(s->deck[i],s->stem[1-i],frames);s->deck[i]->recording=1;}
 for(int i=0;i<frames;i++){
  s->mix_current+=clamp(s->mix-s->mix_current,-1./128,1./128);
  CrossfaderGains wanted=crossfader_gains(s->mix_current,s->sharp,s->lag);
  if(s->sharp || s->transition){
   s->gains.live+=clamp(wanted.live-s->gains.live,-1./48,1./48);
   s->gains.vinyl+=clamp(wanted.vinyl-s->gains.vinyl,-1./48,1./48);
   if(s->gains.live==wanted.live && s->gains.vinyl==wanted.vinyl)s->transition=0;
  }else s->gains=wanted;
  int write=s->guard.cursor;
  for(int deck=0;deck<2;deck++){
   s->tags[deck][write]=s->deck[deck]->rendered[i];
   for(int ch=0;ch<2;ch++)s->delayed[deck][write][ch]=s->stem[deck][i*2+ch];
  }
  double mixed[2],protected[2];for(int ch=0;ch<2;ch++)mixed[ch]=s->stem[0][i*2+ch]*s->gains.live+s->stem[1][i*2+ch]*s->gains.vinyl;
  hf_process(&s->hf_limiter,mixed);
  int delivered=peak_guard(&s->guard,mixed,protected),clipping=0;
  for(int ch=0;ch<2;ch++){
   if(protected[ch]>32767./32768 || protected[ch]< -1)clipping=1;
   out[i*2+ch]=(int16_t)lrint(clamp(protected[ch]*32768,-32768,32767));
  }
  if(s->cue_enabled){
   double cue_in[2]={0},cue_out[2];
   for(int bus=0;bus<3;bus++){
    s->cue_weights[bus]+=clamp((bus==s->cue_source?1.:0.)-s->cue_weights[bus],-1./240,1./240);
    for(int ch=0;ch<2;ch++)cue_in[ch]+=s->cue_weights[bus]*(bus?s->delayed[bus-1][delivered][ch]:protected[ch]);
   }
   peak_guard(&s->cue_guard,cue_in,cue_out);
   for(int ch=0;ch<2;ch++)s->cue_audio[i*2+ch]=(float)cue_out[ch];
  }
  if(s->guard.gain<.99999){s->limited++;s->limit_hold=RATE/2;}else if(s->limit_hold)s->limit_hold--;
  if(clipping){s->clipped++;s->clip_hold=RATE/2;}else if(s->clip_hold)s->clip_hold--;
  for(int deck=0;deck<2;deck++){
   Engine *e=s->deck[deck];e->rendered[i]=s->tags[deck][delivered];e->rendered[i].left=out[i*2];e->rendered[i].right=out[i*2+1];
   for(int ch=0;ch<2;ch++)e->rendered_vinyl[i*2+ch]=s->delayed[deck][delivered][ch];
  }
 }
 s->rendered+=(uint64_t)frames;
 for(int i=1;i>=0;i--)pthread_mutex_unlock(&s->deck[i]->lock);
 pthread_mutex_unlock(&s->lock);return frames;
}
int session_core_commit(DeckSession *s,int offset,int frames){
 if(offset<0 || frames<0 || offset+frames>BLOCK)return 0;
 pthread_mutex_lock(&s->lock);
 for(int deck=0;deck<2;deck++){
  Engine *e=s->deck[deck];pthread_mutex_lock(&e->lock);output_diagnostics(e,offset,frames);e->played+=(uint64_t)frames;pthread_mutex_unlock(&e->lock);
 }
 s->played+=(uint64_t)frames;pthread_mutex_unlock(&s->lock);return frames;
}
#endif
