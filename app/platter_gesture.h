/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_PLATTER_GESTURE_H
#define CUTGLASS_PLATTER_GESTURE_H
#include <string.h>
#include "trajectory.h"
#define PLATTER_POINTS 32
typedef struct {double delta,frames,velocity;} PlatterPoint;
typedef struct {
 PlatterPoint points[PLATTER_POINTS],segment;
 int first,count,held,releasing;double elapsed,position,speed,v0,release_speed;
 TrajectoryShape shape;
} PlatterGesture;
static void platter_grab(PlatterGesture *g){memset(g,0,sizeof(*g));g->held=1;}
static void platter_cancel(PlatterGesture *g){memset(g,0,sizeof(*g));}
static int platter_enqueue(PlatterGesture *g,double delta,double frames,double velocity){
 if(!g->held || g->releasing)return 0;
 /* Do not discard measured travel or stretch an unbounded stale backlog. */
 if(g->count==PLATTER_POINTS){platter_cancel(g);return 0;}
 int i=(g->first+g->count++)%PLATTER_POINTS;
 g->points[i]=(PlatterPoint){delta,frames,velocity};return 1;
}
static void platter_release(PlatterGesture *g,double speed){
 if(g->held){g->releasing=1;g->release_speed=speed;}
}
static double platter_tick(PlatterGesture *g){
 if(!g->held)return g->speed;
 if(g->elapsed>=g->segment.frames){
  if(!g->count){
   if(g->releasing){g->held=0;g->speed=g->release_speed;}
   else g->speed=0;
   return g->speed;
  }
  g->segment=g->points[g->first];g->first=(g->first+1)%PLATTER_POINTS;g->count--;
  g->v0=g->speed;g->elapsed=g->position=0;
  g->shape=trajectory_shape(g->segment.delta,g->segment.frames,g->v0,g->segment.velocity);
 }
 double p=trajectory_position(0,g->segment.delta,g->segment.frames,g->v0,g->segment.velocity,
                             ++g->elapsed/g->segment.frames,g->shape);
 g->speed=p-g->position;g->position=p;return g->speed;
}
#endif
