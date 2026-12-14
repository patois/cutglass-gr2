/* SPDX-License-Identifier: MIT
 * The A/B choice changes the next grab, never a queued or sounding stroke.
 * Both policies preserve release and finish endpoints without device access. */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=1;e->mix=e->mix_current=e->gain=e->level=e->cut=1;
 e->position=e->target=RATE*4;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=.3f*sin(i*.13);
 return e;
}
static void dispose(Engine *e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
int main(void){
 assert(filters_prepare());
 for(int mode=0;mode<2;mode++)for(int sign=-1;sign<=1;sign+=2){
  Engine *a=fixture(),*b=fixture();
  deck_set(a,38,mode);deck_set(b,38,mode);deck_set(a,10,1);deck_set(b,10,1);
  for(int n=0;n<3;n++){
   deck_stream_drag(a,sign*384,.008,sign);deck_stream_drag(b,sign*384,.008,sign);
  }
  int16_t pa[2],pb[2];
  for(int n=0;n<DRAG_MIN_TIMELINE_DELAY+200;n++){deck_render(a,pa,1);deck_render(b,pb,1);}
  double p=a->position,v=a->velocity,remaining=a->remaining;int queued=a->drag_count;
  deck_set(a,38,!mode);
  assert(a->position==p && a->velocity==v && a->remaining==remaining && a->drag_count==queued);
  assert(a->interpolation_previous==!mode && a->interpolation_active_previous==mode);
  for(int n=0;n<2000;n++){
   deck_render(a,pa,1);deck_render(b,pb,1);
   assert(a->position==b->position && a->velocity==b->velocity && pa[0]==pb[0] && pa[1]==pb[1]);
  }
  assert(fabs(a->position-(RATE*4+sign*1152))<1e-6 && a->velocity==0);
  /* A queued release still belongs to the old gesture. */
  deck_stream_drag(a,sign*384,.008,sign);deck_set(a,13,sign*.5);
  deck_set(a,38,mode);assert(a->interpolation_active_previous==mode);
  for(int n=0;n<4000;n++)deck_render(a,pa,1);
  assert(!a->held && !a->pending_release && isfinite(a->position));
  deck_set(a,38,!mode);deck_set(a,10,1);assert(a->interpolation_active_previous==!mode);
  Status s;deck_status(a,&s,NULL);assert(s.interpolation_previous==!mode && s.interpolation_active_previous==!mode);
  dispose(a);dispose(b);
 }
 puts("interpolation switch: active strokes/PCM unchanged, next grab applies, release safe");
}
