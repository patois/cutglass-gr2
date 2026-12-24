/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_PEAK_GUARD_H
#define CUTGLASS_PEAK_GUARD_H
#include <math.h>
#include <stdint.h>
#define PEAK_LOOKAHEAD 64
#define PEAK_SLOTS (PEAK_LOOKAHEAD+1)
#define PEAK_CEILING .999
_Static_assert(PEAK_LOOKAHEAD<=64,"Pending peak deadlines must fit in one word");
/* Linked stereo sample-peak protection, not an analog reconstruction or
 * true-peak guarantee. Only peaks above the ceiling reduce gain. The delay
 * lets each future peak impose a linear attack deadline; release cannot
 * override any deadline, including an isolated peak about to leave the FIFO. */
typedef struct {
 double audio[PEAK_SLOTS][2],ceiling[PEAK_SLOTS],gain;
 int cursor,ready,lookahead;
 uint64_t pending;
} PeakGuard;
static int peak_guard(PeakGuard *p,const double in[2],double out[2]){
 /* Configure once before use; zero keeps the original default. Storage is
  * fixed, so a shorter guard can share a declared total transport delay. */
 int slots=1+(p->lookahead>0 && p->lookahead<=PEAK_LOOKAHEAD?p->lookahead:PEAK_LOOKAHEAD);
 if(!p->ready){p->gain=1;p->pending=0;p->ready=1;}
 int write=p->cursor;
 p->audio[write][0]=in[0];p->audio[write][1]=in[1];
 double peak=fmax(fabs(in[0]),fabs(in[1]));
 int first=write+1;if(first==slots)first=0;
 double step=(1-p->gain)/2400; /* 50 ms exponential recovery at 48 kHz. */
 /* Unity ceilings cannot constrain recovery: every deadline divides by
  * at most 65, versus 2400 for release. Bit k tracks a constrained
  * sample at distance k+1 from the output. Only those slots have a
  * meaningful ceiling. Handle the incoming sample separately so the
  * full 65-slot ring needs only 64 bits of history. */
 if(p->pending || peak>PEAK_CEILING){
  uint64_t mask=p->pending;
  while(mask){
   int k=__builtin_ctzll(mask);
   int slot=first+k;if(slot>=slots)slot-=slots;
   double deadline=(p->ceiling[slot]-p->gain)/(k+1);
   if(deadline<step)step=deadline;
   mask&=mask-1;
  }
  p->pending>>=1;
  if(peak>PEAK_CEILING){
   p->ceiling[write]=PEAK_CEILING/peak;
   double deadline=(p->ceiling[write]-p->gain)/slots;
   if(deadline<step)step=deadline;
   p->pending|=UINT64_C(1)<<(slots-2);
  }
 }
 p->gain=fmax(0,fmin(1,p->gain+step));
 for(int ch=0;ch<2;ch++)out[ch]=p->audio[first][ch]*p->gain;
 p->cursor=first;return first;
}
#endif
