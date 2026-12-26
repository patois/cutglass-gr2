/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_BEAT_FEATURES_H
#define CUTGLASS_BEAT_FEATURES_H
#define BEAT_HISTORY 2048
#define BEAT_HOP 480
/* Stereo three-band positive log-energy flux at 100 Hz. Filter states are
 * independent per channel: anti-phase stereo must not cancel an attack.
 * Fixed one-pole crossovers at 180 / 1800 Hz (48 kHz source clock).
 * All allocation/period search stays outside the audio workers. */
typedef struct {
 float onset[BEAT_HISTORY],bands[3][BEAT_HISTORY];uint64_t ticks;
 double low[2],mid[2],energy[3],previous[3],floor[3];int samples;
} BeatFeatures;
static void beat_sample(BeatFeatures *b,double left,double right){
 double channels[2]={left,right};
 for(int ch=0;ch<2;ch++){
  b->low[ch]+=.023286529625232*(channels[ch]-b->low[ch]);
  b->mid[ch]+=.209918717062244*(channels[ch]-b->mid[ch]);
  /* Keep the three accumulators explicit on the audio path. Preserve
   * left then right addition order and the full double precision. */
  double low=b->low[ch],mid=b->mid[ch]-low,high=channels[ch]-b->mid[ch];
  b->energy[0]+=.5*low*low;
  b->energy[1]+=.5*mid*mid;
  b->energy[2]+=.5*high*high;
 }
 if(++b->samples==BEAT_HOP){
  double onset=0;const double weights[3]={1.,.8,.6};
  for(int band=0;band<3;band++){
   double value=log1p(100*sqrt(b->energy[band]/BEAT_HOP));
   double flux=fmax(0,value-b->previous[band]);
   b->floor[band]+=.02*(value-b->floor[band]);
   double attack=flux/(.1+b->floor[band]);
   b->bands[band][b->ticks%BEAT_HISTORY]=(float)attack;onset+=weights[band]*attack;
   b->previous[band]=value;b->energy[band]=0;
  }
  b->onset[b->ticks++%BEAT_HISTORY]=(float)onset;b->samples=0;
 }
}
#endif
