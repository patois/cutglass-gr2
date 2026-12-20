/* SPDX-License-Identifier: MIT
 * Measure relative record/fader timing in the production shared mixer.
 * No audio/input devices, sensor emulation, or physical latency claims.
 * The cosine trajectory is constructed, not recorded from a performer. */
#include "../app/engine.c"
#include <assert.h>

static double position_at(int frame){
 const double period=RATE*.576;
 return RATE*4+period/(2*M_PI)*sin(2*M_PI*frame/period);
}
static double velocity_at(int frame){return cos(2*M_PI*frame/(RATE*.576));}

static void measure(int prediction,int offset){
 DeckSession *s=session_core_open(RATE*8);assert(s);
 Engine *e=s->deck[0];
 for(int deck=0;deck<2;deck++){
  Engine *d=s->deck[deck];
  d->written=d->capacity;d->head_ready=d->held=1;
  d->position=d->target=position_at(0);d->level=d->gain=d->cut=deck?0:1;
  d->rpm=100./3;d->torque=1/.7;d->brake=1/.3;
  for(int n=0;n<d->capacity;n++)
   d->ring[2*n]=d->ring[2*n+1]=deck?0:(float)(.05*sin(2*M_PI*1000*n/RATE));
 }
 e->scratch_prediction=e->pending_scratch_prediction=prediction;
 s->mix=s->mix_current=.96;s->sharp=1;s->lag=1;s->gains=(CrossfaderGains){1,1};
 const int turn=36*576,close=turn-240+offset,open=turn+240+offset;
 double gain_history[PEAK_SLOTS]={0},previous=0,gain_at_turn=-1;
 int zero_start=-1,zero_end=-1,turn_output=-1,turn_count=0;
 for(int t=0;t<RATE*.6;t++){
  if(t>0 && t%576==0){
   double displacement=position_at(t)-position_at(t-576);
   deck_stream_drag(e,displacement,576./RATE,velocity_at(t));
  }
  if(t==close)session_core_mix(s,1,1,1);
  if(t==open)session_core_mix(s,.96,1,1);
  int write=s->guard.cursor;int16_t out[2];
  assert(session_core_render(s,out,1)==1);
  gain_history[write]=s->gains.live;
  double gain=gain_history[s->guard.cursor],velocity=e->rendered[0].velocity;
  if(t>turn-1000 && gain<1e-10 && zero_start<0)zero_start=t;
  if(zero_start>=0 && zero_end<0 && t>zero_start && gain>=1e-10)zero_end=t;
  if(t>turn-576 && t<turn+RATE/10 && previous<=0 && velocity>0){
   if(turn_output<0){turn_output=t;gain_at_turn=gain;}
   turn_count++;
  }
  previous=velocity;
  assert(s->clipped==0 && isfinite(e->position) && isfinite(velocity));
 }
 assert(zero_start>=close && zero_end>zero_start && turn_output>=turn && turn_count==1);
 printf("{\"prediction\":%s,\"fader_test_offset_ms\":%.6f,"
        "\"source_turn_frame\":%d,\"output_turn_frame\":%d,"
        "\"record_turn_delay_ms\":%.6f,\"fader_zero_start_frame\":%d,"
        "\"fader_zero_end_frame\":%d,\"fader_gain_at_record_turn\":%.9f,"
        "\"turn_muted\":%s,\"fader_zero_duration_ms\":%.6f}\n",
        prediction?"true":"false",offset*1000./RATE,turn,turn_output,
        (turn_output-turn)*1000./RATE,zero_start,zero_end,gain_at_turn,
        gain_at_turn<1e-10?"true":"false",(zero_end-zero_start)*1000./RATE);
 session_core_close(s);
}

int main(void){
 assert(filters_prepare());
 for(int prediction=0;prediction<2;prediction++){
  measure(prediction,0);
  /* Diagnostic comparator only: delaying fader commands changes the user's
   * gesture and is not a proposed production latency policy. */
  measure(prediction,DRAG_MIN_TIMELINE_DELAY);
 }
 return 0;
}
