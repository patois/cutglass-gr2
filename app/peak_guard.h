/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_PEAK_GUARD_H
#define CUTGLASS_PEAK_GUARD_H
#include <math.h>
#include <stdint.h>
#define PEAK_LOOKAHEAD 64
#define PEAK_SLOTS (PEAK_LOOKAHEAD+1)
#define PEAK_CEILING .999
#define PEAK_RELEASE_FRAMES 2400
_Static_assert(PEAK_SLOTS<=PEAK_RELEASE_FRAMES/32,"Release bound must cover every guard slot");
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
 double step=(1-p->gain)/PEAK_RELEASE_FRAMES; /* 50 ms exponential recovery at 48 kHz. */
 /* Unity ceilings cannot constrain recovery: every deadline divides by
  * at most 65, versus 2400 for release. Bit k tracks a constrained
  * sample at distance k+1 from the output. Only those slots have a
  * meaningful ceiling. Handle the incoming sample separately so the
  * full 65-slot ring needs only 64 bits of history. */
 if(p->pending || peak>PEAK_CEILING){
  uint64_t mask=p->pending;
  int distance=slots;double previous=1;
  while(mask){
   int k=__builtin_ctzll(mask);
   int slot=first+k;if(slot>=slots)slot-=slots;
   /* Scan in time order. Retain the nearest predecessor of the new
    * sample, even if it is due at this very output frame. */
   distance=slots-1-k;previous=p->ceiling[slot];
   double deadline=(previous-p->gain)/(k+1);
   if(deadline<step)step=deadline;
   mask&=mask-1;
  }
  p->pending>>=1;
  if(peak>PEAK_CEILING){
   double ceiling=PEAK_CEILING/peak;
   /* Release alone gives the largest possible future gain. Its first
    * step (1-gain)/2400 bounds each subsequent release step on that
    * trajectory. Even 65 such steps cover less than 1/32 of the gap
    * to unity. Keep a margin for rounding and retain all closer peaks.
    * An intervening attack only lowers the release trajectory. */
   /* With ceiling c due in n steps and incoming peak d steps later,
    * the projected gain g+(n+d)*step cannot exceed either
    * c+d*step or 1-(2400-n-d)*step. Their minimum peaks where
    * step=(1-c)/(2400-n). This bound only tightens as n shrinks.
    * After c leaves, recovery from c is slower still. Use the longest
    * possible n and keep borderline cases. */
   if(ceiling<=p->gain+(1-p->gain)/32+1e-12 &&
      ceiling<=previous+(1-previous)*distance/(PEAK_RELEASE_FRAMES-PEAK_SLOTS)+1e-12){
    p->ceiling[write]=ceiling;
    double deadline=(ceiling-p->gain)/slots;
    if(deadline<step)step=deadline;
    uint64_t bit=UINT64_C(1)<<(slots-2);
    /* During recovery a later, equal or lower ceiling allows a smaller
     * increase and keeps gain below both. Never drop an attack deadline. */
    if(ceiling>=p->gain && distance==1 && previous>=ceiling)
     p->pending&=~(bit>>1);
    p->pending|=bit;
   }
  }
 }
 p->gain=fmax(0,fmin(1,p->gain+step));
 for(int ch=0;ch<2;ch++)out[ch]=p->audio[first][ch]*p->gain;
 p->cursor=first;return first;
}
#endif
