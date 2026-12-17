/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Application availability policy, separate from the mechanical model.
 * Only free-running LIVE playback may follow the incoming clock. A hand,
 * reverse motion, stopped motor and FILE retain their original trajectories.
 */
#ifndef CUTGLASS_LIVE_EDGE_H
#define CUTGLASS_LIVE_EDGE_H
typedef struct {int enabled,limited;double lag,ceiling,requested,effective;} LiveEdge;
static double live_edge_rate(LiveEdge *g,int eligible,double requested,double velocity,double lag,double clock){
 g->requested=requested;g->effective=velocity;
 if(!g->enabled || !eligible || velocity<=0){g->limited=0;return velocity;}
 clock=fmax(.998,fmin(1.002,clock));
 double excess=fmax(0,velocity-clock),reserve=1024.;
 if(!g->limited){
  if(excess<.00001 || lag>reserve+excess*48000*.2)return velocity;
  g->limited=1;g->lag=lag;g->ceiling=velocity;
 }else if((requested<clock-.0005 && velocity<clock-.0005) || lag>reserve+4800+excess*48000*.2){
  g->limited=0;return velocity;
 }
 /* A 50 ms lag observation and 200 ms return form a critically damped
  * reserve controller, suppressing capture-block phase instead of following
  * every producer burst. The separate exit threshold prevents chatter. */
 g->lag+=(lag-g->lag)/(48000*.05);
 double ceiling=fmax(0,clock+(g->lag-reserve)/(48000*.2));
 /* Ease onset too: enabling at a capture-block trough must not step speed. */
 g->ceiling+=(ceiling-g->ceiling)/(48000*.002);
 g->effective=fmin(velocity,g->ceiling);return g->effective;
}
#endif
