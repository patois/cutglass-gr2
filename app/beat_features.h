/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_BEAT_FEATURES_H
#define CUTGLASS_BEAT_FEATURES_H
#define BEAT_HISTORY 2048
#define BEAT_HOP 480
/* 100 Hz positive log-energy differences; independent capture/output clocks. */
typedef struct {float onset[BEAT_HISTORY];uint64_t ticks;double energy,previous;int samples;} BeatFeatures;
static void beat_sample(BeatFeatures *b,double left,double right){
 b->energy+=(left*left+right*right)*.5;
 if(++b->samples==BEAT_HOP){
  double value=log1p(100*sqrt(b->energy/BEAT_HOP));
  b->onset[b->ticks++%BEAT_HISTORY]=(float)fmax(0,value-b->previous);
  b->previous=value;b->energy=0;b->samples=0;
 }
}
#endif
