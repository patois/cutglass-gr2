/* SPDX-License-Identifier: MIT
 * A real file boundary cannot turn a clipped curve into accumulated speed.
 * Synthetic fixtures only; no input or audio devices are opened. */
#include "../app/engine.c"
#include <assert.h>

static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->capacity=RATE*2;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 assert(file_cache_init(&e->files,e->capacity));
 e->files.epoch=1;e->files.total=e->files.end=e->capacity;
 e->file_mode=e->head_ready=e->held=e->streamed=1;
 e->mix=e->mix_current=e->level=e->cut=1;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 return e;
}
static void destroy(Engine *e){
 file_cache_free(&e->files);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
}
int main(void){
 assert(filters_prepare());double peak_rate=0,peak_error=0,interior_travel=0;
 const int lengths[]={96,384,960};const double speeds[]={.5,4,12};
 for(int previous=0;previous<2;previous++)for(int side=0;side<2;side++)
 for(unsigned h=0;h<sizeof(lengths)/sizeof(lengths[0]);h++)
 for(unsigned v=0;v<sizeof(speeds)/sizeof(speeds[0]);v++){
  Engine *e=fixture();int16_t frame[2];double edge=side?record_last(e):0;
  e->interpolation_previous=e->interpolation_active_previous=previous;
  e->position=e->target=edge;e->velocity=(side?1:-1)*speeds[v];
  /* Opposing tangents can legitimately describe an interior turn, but this
   * particular lobe lies wholly beyond the first/last sample of the file. */
  begin_drag(e,edge,lengths[h],-e->velocity);
  for(int n=0;n<lengths[h]+8;n++){
   double before=e->position;deck_render(e,frame,1);
   peak_rate=fmax(peak_rate,fabs(e->velocity));
   peak_error=fmax(peak_error,fabs(e->position-before-e->velocity));
   assert(e->position==edge);
   #ifndef FILE_BOUNDARY_REPORT_ONLY
   assert(e->velocity==0);
   #endif
  }
  /* Moving inward after the boundary hold must remain responsive. */
  e->velocity=0;e->target=edge+(side?-1:1)*32;
  begin_drag(e,e->target,96,0);
  for(int n=0;n<96;n++)deck_render(e,frame,1);
  assert(fabs(e->position-e->target)<1e-8);
  destroy(e);
 }
 /* Preserve genuine opposing-tangent excursions away from file edges. */
 Engine *e=fixture();int16_t frame[2];double middle=e->capacity/2.;
 e->position=e->target=middle;e->velocity=-4;begin_drag(e,middle,384,4);
 for(int n=0;n<384;n++){
  deck_render(e,frame,1);interior_travel=fmax(interior_travel,middle-e->position);
 }
 assert(interior_travel>300 && fabs(e->position-middle)<1e-8);destroy(e);
 #ifndef FILE_BOUNDARY_REPORT_ONLY
 assert(peak_rate==0 && peak_error==0);
 #endif
 printf("FILE boundary curves: peak out-of-file rate %.9g, position/rate error %.9g; interior turn %.9g frames preserved\n",peak_rate,peak_error,interior_travel);
}
