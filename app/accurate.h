/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_ACCURATE_H
#define CUTGLASS_ACCURATE_H
#include "accurate_coefficients.h"
/* Eight-times oversampled, linear loaded-MM circuit and IEC replay coupling.
 * Minimum-phase converters avoid a new scheduling delay. Their phase response
 * is part of this approximation, not an extra delay on DIGITAL or PHONO.
 * Both channels retain independent states. No allocation or signal detector. */
typedef struct {
 double input[33][2],output[ACCURATE_TAPS][2],coil[2][2],coupling[2];
 int input_cursor,output_cursor;
} AccuratePickup;
static void accurate_process(AccuratePickup *s,const double input[2],double result[2]){
 result[0]=result[1]=0;
 for(int ch=0;ch<2;ch++)s->input[s->input_cursor][ch]=input[ch];
 for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
  double up[2]={0,0};int slot=s->input_cursor;
  for(int k=phase;k<ACCURATE_TAPS;k+=ACCURATE_OVERSAMPLE){
   for(int ch=0;ch<2;ch++)up[ch]+=ACCURATE_OVERSAMPLE*accurate_fir[k]*s->input[slot][ch];
   if(--slot<0)slot=32;
  }
  for(int ch=0;ch<2;ch++){
   double x=up[ch],y=accurate_b[0]*x+s->coil[ch][0];
   s->coil[ch][0]=accurate_b[1]*x-accurate_a[1]*y+s->coil[ch][1];
   s->coil[ch][1]=accurate_b[2]*x-accurate_a[2]*y;
   double hp=accurate_hp_b[0]*y+s->coupling[ch];
   s->coupling[ch]=accurate_hp_b[1]*y-accurate_hp_a[1]*hp;
   /* Avoid denormals after a stop; well below any stored PCM precision. */
   if(fabs(s->coil[ch][0])+fabs(s->coil[ch][1])<1e-30)s->coil[ch][0]=s->coil[ch][1]=0;
   if(fabs(s->coupling[ch])<1e-30)s->coupling[ch]=0;
   s->output[s->output_cursor][ch]=hp;
  }
  if(phase==0){
   slot=s->output_cursor;
   for(int k=0;k<ACCURATE_TAPS;k++){
    for(int ch=0;ch<2;ch++)result[ch]+=accurate_fir[k]*s->output[slot][ch];
    if(--slot<0)slot=ACCURATE_TAPS-1;
   }
  }
  if(++s->output_cursor==ACCURATE_TAPS)s->output_cursor=0;
 }
 if(++s->input_cursor==33)s->input_cursor=0;
}
#endif
