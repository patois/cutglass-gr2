/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include "../app/platter_gesture.h"
int main(void){
 PlatterGesture g;
 for(int sign=-1;sign<=1;sign+=2){
  platter_grab(&g);double travel=0;
  for(int n=0;n<20;n++)assert(platter_enqueue(&g,sign*48,48,sign));
  platter_release(&g,sign*1.25);
  for(int n=0;n<960;n++)travel+=platter_tick(&g);
  assert(fabs(travel-sign*960)<1e-8 && g.held);
  double release=platter_tick(&g);assert(!g.held && release==sign*1.25);
  platter_grab(&g);assert(platter_enqueue(&g,sign*100,12,sign*10));
  travel=0;for(int n=0;n<12;n++)travel+=platter_tick(&g);
  assert(fabs(travel-sign*100)<1e-8);assert(platter_tick(&g)==0 && g.held);
  platter_cancel(&g);assert(!g.held && !g.count && g.speed==0);
 }
 platter_grab(&g);
 for(int n=0;n<PLATTER_POINTS;n++)assert(platter_enqueue(&g,1,1,1));
 assert(!platter_enqueue(&g,1,1,1) && !g.held && !g.count);
 assert(!platter_enqueue(&g,1,1,1));
 puts("PASS: signed platter travel, queued release momentum, stationary hold and bounded overflow cancellation");
}
