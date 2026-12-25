/* SPDX-License-Identifier: MIT */
/* Finite native capture fixture, no audio device or application session. */
#include "../app/engine.c"
#include "tempo_analysis.c"
void *test_capture_open(void){
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 e->capacity=RATE*20;e->input_gain=1;e->ring=calloc((size_t)e->capacity*2,sizeof(float));
 if(!e->ring){free(e);return NULL;}audio_mutex_init(&e->lock);return e;
}
void test_capture_reset(Engine *e){memset(&e->live_beats,0,sizeof(e->live_beats));}
void test_capture_close(Engine *e){pthread_mutex_destroy(&e->lock);free(e->ring);free(e);}
/* Per-bin log magnitude before positive flux, for direct DFT comparisons. */
double test_spectral_bin(const SpectralTempo *s,int bin){return s->previous[bin];}
int test_model_buffer(const SpectralTempo *s){return s->model_pcm!=NULL;}
