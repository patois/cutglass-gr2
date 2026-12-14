/* SPDX-License-Identifier: MIT
 * Known-tone cue seams and immutable outgoing-source references. No devices. */
#include "../app/engine.c"
#include <assert.h>
static double expected(Engine *e,DiagnosticFrame f,int depth){
 assert(depth<SOURCE_TRANSITION_HISTORY && isfinite(f.position) && isfinite(f.gain));
 double value=.5*sin(2*M_PI*1000*f.position/RATE)*f.gain;
 if(f.reserved){
  unsigned n=(f.reserved&127)-1,id=f.reserved>>7;
  assert(n<SOURCE_TRANSITION_FRAMES);
  SourceTransition *r=&e->transitions[id%SOURCE_TRANSITION_HISTORY];
  assert(r->id && (r->id&SOURCE_TRANSITION_ID_MASK)==id);
  if(r->old[n].reserved){SourceTransition *parent=&e->transitions[(r->old[n].reserved>>7)%SOURCE_TRANSITION_HISTORY];assert(parent->id<r->id);}
  double w=n/(double)(SOURCE_TRANSITION_FRAMES-1);
  value=expected(e,r->old[n],depth+1)*(1-w)+value*w;
 }
 return value;
}
static void render(Engine *e,int frames){int16_t out[BLOCK*2];while(frames){int n=frames>BLOCK?BLOCK:frames;deck_render(e,out,n);frames-=n;}}
static FileCache *file_fixture(Engine *e){
 FileCache *f=deck_file_stage(e->capacity,e->capacity);assert(f);
 for(int i=0;i<e->capacity;i+=2048){int n=e->capacity-i;if(n>2048)n=2048;assert(deck_file_stage_publish(f,i,n,e->ring+i*2,e->ring+i*2));}
 return f;
}
int main(void){
 Engine *e=deck_core_open(RATE*8,1,0);assert(e);e->written=e->capacity;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.5*sin(2*M_PI*1000*i/RATE));
 SourceTransition *records=calloc(SOURCE_TRANSITION_HISTORY,sizeof(*records));assert(records);
 DiagnosticFrame invalid={.reserved=1};assert(deck_transition_snapshot(e,&invalid,1,records,SOURCE_TRANSITION_HISTORY)==-2);
 double worst=0,error=0;int cases=0;DiagnosticFrame captured[BLOCK*3];int16_t block[BLOCK*2];
 for(int a=0;a<48;a++)for(int b=0;b<48;b++){
  memset(e->alignment,0,sizeof(e->alignment));memset(e->delayed,0,sizeof(e->delayed));memset(&e->guard,0,sizeof(e->guard));e->align_cursor=0;
  clear_drag_queue(e);mechanics_init(&e->mechanics);e->mechanics.platter_omega=e->mechanics.record_omega=MK2_OMEGA;
  e->position=e->target=RATE*4+a;e->held=e->pending_release=e->curved_drag=0;e->head_ready=e->playing=1;
  e->velocity=1;e->mix=e->mix_current=1;e->level=e->cut=e->gain=e->input_gain=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
  render(e,BLOCK*4);int16_t previous=e->rendered[BLOCK-1].left;
  e->cue=RATE*4+9600+b;e->cue_set=1;deck_set(e,15,1);
  assert(e->position==e->cue && e->target==e->cue && e->playing && !e->remaining && e->gain==0);
  for(int n=0;n<3;n++){
   deck_render(e,block,BLOCK);memcpy(captured+n*BLOCK,e->rendered,sizeof(e->rendered));
   for(int i=0;i<BLOCK;i++){
    assert(block[2*i]==block[2*i+1]);double step=fabs((block[2*i]-previous)/32768.);previous=block[2*i];worst=fmax(worst,step);
    assert(abs(block[2*i])<16420);error=fmax(error,fabs(block[2*i]/32768.-expected(e,e->rendered[i],0)));
   }
  }
  assert(captured[PEAK_LOOKAHEAD].position==e->cue);
  assert((captured[PEAK_LOOKAHEAD].reserved&127)==PHONO_PHASE_DELAY+1);
  assert(deck_transition_snapshot(e,captured,BLOCK*3,records,SOURCE_TRANSITION_HISTORY)==1);
  assert(worst<.08 && error<.0001);cases++;
 }
 /* Several unrendered commands form one audible transition to the final cue. */
 e->cue=RATE*4+11;deck_set(e,15,1);uint64_t id=e->transition_id;
 float saved[SOURCE_TRANSITION_FRAMES*2];memcpy(saved,e->transition_audio,sizeof(saved));
 e->cue=RATE*4+23;deck_set(e,15,1);
 assert(e->transition_id==id && !memcmp(saved,e->transition_audio,sizeof(saved)) && e->position==e->cue);
 deck_render(e,block,BLOCK);assert(e->rendered[PEAK_LOOKAHEAD].position==e->cue);
 /* A jump inside an existing fade keeps its outgoing blend and recursively
  * exports every referenced source. No sample is waived as a transition. */
 e->cue=RATE*4+3;deck_set(e,15,1);render(e,16);e->cue=RATE*4+37;deck_set(e,15,1);
 double nested_error=0;
 for(int n=0;n<2;n++){deck_render(e,block,BLOCK);memcpy(captured+n*BLOCK,e->rendered,sizeof(e->rendered));for(int i=0;i<BLOCK;i++)nested_error=fmax(nested_error,fabs(block[2*i]/32768.-expected(e,e->rendered[i],0)));}
 assert(nested_error<.0001 && deck_transition_snapshot(e,captured,BLOCK*2,records,SOURCE_TRANSITION_HISTORY)==2);
 /* Old FILE cache storage can be freed after adoption: audio and reference
  * tails are already materialized, through the original cache reader. */
 FileCache *first=file_fixture(e);assert(deck_file_adopt(e,first,1,RATE*4+7,0));render(e,BLOCK*3);
 e->cue=RATE*4+19;e->cue_set=1;deck_set(e,15,1);render(e,BLOCK*2);
 FileCache *replacement=file_fixture(e);assert(deck_file_adopt(e,replacement,1,RATE*4+31,1));
 double file_error=0;
 for(int n=0;n<2;n++){deck_render(e,block,BLOCK);for(int i=0;i<BLOCK;i++)file_error=fmax(file_error,fabs(block[2*i]/32768.-expected(e,e->rendered[i],0)));}
 assert(file_error<.0001);
 /* Frozen output needs all referenced records even after the live log wraps. */
 e->cue=RATE*4+5;e->cue_set=1;deck_set(e,15,1);deck_render(e,block,BLOCK);memcpy(captured,e->rendered,sizeof(e->rendered));
 for(int i=0;i<SOURCE_TRANSITION_HISTORY+1;i++){uint64_t before=e->transition_id;deck_set(e,15,1);assert(e->transition_id==before+1);render(e,BLOCK);}
 assert(deck_transition_snapshot(e,captured,BLOCK,records,SOURCE_TRANSITION_HISTORY)==-2);
 invalid.reserved=129;assert(deck_transition_snapshot(e,&invalid,1,records,SOURCE_TRANSITION_HISTORY)==-2);
 assert(deck_transition_size()==sizeof(SourceTransition) && sizeof(DiagnosticFrame)==32);
 printf("PASS: %d cue phase pairs, peak step %.9g < .08, every-frame PCM error %.9g; unchanged cue timing/guard, coalescing, nested fades (error %.9g), FILE adoption (error %.9g), immutable references and overwrite rejection\n",cases,worst,error,nested_error,file_error);
 free(records);deck_close(e);
}
