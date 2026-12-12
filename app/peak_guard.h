/* SPDX-License-Identifier: MIT */
#ifndef CUTGLASS_PEAK_GUARD_H
#define CUTGLASS_PEAK_GUARD_H
#include <math.h>
#define PEAK_LOOKAHEAD 64
#define PEAK_SLOTS (PEAK_LOOKAHEAD+1)
#define PEAK_CEILING .999
/* Linked stereo sample-peak protection, not an analog reconstruction or
 * true-peak guarantee. Only peaks above the ceiling reduce gain. The delay
 * lets each future peak impose a linear attack deadline; release cannot
 * override any deadline, including an isolated peak about to leave the FIFO. */
typedef struct {
 double audio[PEAK_SLOTS][2],ceiling[PEAK_SLOTS],gain;
 int cursor,ready;
} PeakGuard;
static int peak_guard(PeakGuard *p,const double in[2],double out[2]){
 if(!p->ready){p->gain=1;for(int k=0;k<PEAK_SLOTS;k++)p->ceiling[k]=1;p->ready=1;}
 int write=p->cursor;
 p->audio[write][0]=in[0];p->audio[write][1]=in[1];
 double peak=fmax(fabs(in[0]),fabs(in[1]));
 p->ceiling[write]=peak>PEAK_CEILING?PEAK_CEILING/peak:1;
 int first=(write+1)%PEAK_SLOTS;
 double step=(1-p->gain)/2400; /* 50 ms exponential recovery at 48 kHz. */
 for(int k=0,slot=first;k<PEAK_SLOTS;k++,slot=(slot+1)%PEAK_SLOTS){
  double deadline=(p->ceiling[slot]-p->gain)/(k+1);
  if(deadline<step)step=deadline;
 }
 p->gain=fmax(0,fmin(1,p->gain+step));
 for(int ch=0;ch<2;ch++)out[ch]=p->audio[first][ch]*p->gain;
 p->cursor=first;return first;
}
#endif
