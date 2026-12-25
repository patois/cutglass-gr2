/* SPDX-License-Identifier: MIT
 * Measure relative record/fader timing in the production shared mixer.
 * No audio/input devices, sensor emulation, or physical latency claims.
 * The cosine trajectory is constructed, not recorded from a performer. */
#include "../app/engine.c"
#include <assert.h>

static double position_at(int frame,int sign){
 const double period=RATE*.576;
 return RATE*4+sign*period/(2*M_PI)*sin(2*M_PI*frame/period);
}
static double velocity_at(int frame){return cos(2*M_PI*frame/(RATE*.576));}

typedef struct {
 int prediction,offset,side,interval,phase,width,pickup,sign,stall,lift;
} Stroke;

enum { DEFAULT, SWEEP, DELIVERY };
static void measure(Stroke test,int sweep){
 const int prediction=test.prediction,offset=test.offset,side=test.side;
 const int period=test.interval,phase=test.phase,width=test.width;
 const int pickup=test.pickup,sign=test.sign;
 DeckSession *s=session_core_open(RATE*8);assert(s);
 Engine *e=s->deck[side];
 for(int deck=0;deck<2;deck++){
  Engine *d=s->deck[deck];
  d->written=d->capacity;d->head_ready=d->held=1;
  d->position=d->target=position_at(-phase,sign);d->level=d->gain=d->cut=deck==side?1:0;
  d->rpm=100./3;d->torque=1/.7;d->brake=1/.3;
 }
 /* Encode a second around the stroke so PHONO reads actual groove data. */
 float *source=malloc(2*RATE*sizeof(*source));assert(source);
 for(int n=0;n<RATE;n++)source[2*n]=source[2*n+1]=(float)(.05*sin(2*M_PI*1000*n/RATE));
 e->written=RATE*7/2;e->input_gain=1;e->cartridge=pickup;
 deck_append_float(e,source,RATE);free(source);
 e->scratch_prediction=e->pending_scratch_prediction=prediction;
 const double unmuted=side?.04:.96;
 s->mix=s->mix_current=unmuted;s->sharp=1;s->lag=1;s->gains=(CrossfaderGains){1,1};
 const int turn=36*576+phase,close=turn-width/2+offset,open=turn+width/2+offset;
 double gain_history[PEAK_SLOTS]={0},previous=0,gain_at_turn=-1;
 int zero_start=-1,zero_end=-1,turn_output=-1,turn_count=0,signal_frames=0;
 /* Delay the first report at or after the turn. Keep source times
  * intact and drain later reports in order at the first opportunity.
  * Fader commands stay on time to isolate motion delivery. */
 const int blocked=(turn+period-1)/period*period, resume=blocked+test.stall;
 int next=period,released=0,opposite=-1;
 const int duration=RATE*(sweep==DELIVERY && !test.lift ? .85 : .6);
 for(int t=0;t<duration;t++){
  while(!released && next<=t && (next<blocked || t>=resume)){
   double displacement=position_at(next-phase,sign)-position_at(next-phase-period,sign);
   double speed=sign*velocity_at(next-phase);
   deck_stream_motion_delivery(e,displacement,period/(double)RATE,speed,0,0,(t-next)/(double)RATE);
   if(test.lift && next==blocked+period){deck_set(e,13,speed);released=1;}
   next+=period;
  }
  if(t==close)session_core_mix(s,side?0:1,1,1);
  if(t==open)session_core_mix(s,unmuted,1,1);
  int write=s->guard.cursor;int16_t out[2];
  assert(session_core_render(s,out,1)==1);
  if(t>RATE/5 && t<close && abs(out[0])>5)signal_frames++;
  gain_history[write]=side?s->gains.vinyl:s->gains.live;
  double gain=gain_history[s->guard.cursor],velocity=sign*e->rendered[0].velocity;
  if(t>=close && gain<1e-10 && zero_start<0)zero_start=t;
  if(zero_start>=0 && zero_end<0 && t>zero_start && gain>=1e-10)zero_end=t;
  if(t>turn-576 && t<turn+RATE/10 && previous<=0 && velocity>0){
   if(turn_output<0){turn_output=t;gain_at_turn=gain;}
   turn_count++;
  }
  if(sweep==DELIVERY && !test.lift && t>turn+RATE/5 && previous>=0 && velocity<0 && opposite<0)opposite=t;
  previous=velocity;
  assert(s->clipped==0 && isfinite(e->position) && isfinite(velocity));
 }
 assert(signal_frames>100);
 assert(!pickup || e->phono_wet==1);
 assert(pickup<2 || e->accurate_wet==1);
 assert(zero_start>=close && zero_end>zero_start && turn_output>=turn && turn_count==1);
 if(sweep==DELIVERY && !test.lift)assert(opposite>=turn+RATE*288/1000);
 if(test.lift)assert(released && !e->held && !e->pending_release);
 printf("{");
 if(sweep==DELIVERY && !test.lift)printf("\"next_delay_ms\":%.6f,",(opposite-turn-RATE*288/1000)*1000./RATE);
 if(sweep==DELIVERY)printf("\"stall_ms\":%d,\"lift\":%d,\"positive_onsets\":%d,\"resumes\":%llu,",
                    test.stall/(RATE/1000),test.lift,turn_count,(unsigned long long)e->trajectory_resumes);
 if(sweep)printf("\"deck\":%d,\"direction\":%d,\"interval_ms\":%d,\"phase_frames\":%d,\"width_ms\":%d,\"pickup\":%d,",
                 side+1,sign,period/(RATE/1000),phase,width/(RATE/1000),pickup);
 printf("\"prediction\":%s,\"fader_test_offset_ms\":%.6f,"
        "\"source_turn_frame\":%d,\"output_turn_frame\":%d,"
        "\"record_turn_delay_ms\":%.6f,\"fader_zero_start_frame\":%d,"
        "\"fader_zero_end_frame\":%d,\"fader_gain_at_record_turn\":%.9f,"
        "\"turn_muted\":%s,\"fader_zero_duration_ms\":%.6f}\n",
        prediction?"true":"false",offset*1000./RATE,turn,turn_output,
        (turn_output-turn)*1000./RATE,zero_start,zero_end,gain_at_turn,
        gain_at_turn<1e-10?"true":"false",(zero_end-zero_start)*1000./RATE);
 session_core_close(s);
}

int main(int argc,char **argv){
 assert(filters_prepare());
 if(argc==2 && !strcmp(argv[1],"--sweep")){
  const int cuts[]={6,10,40,60};
  for(int side=0;side<2;side++)for(int prediction=0;prediction<2;prediction++)
   for(int pickup=0;pickup<=3;pickup++)for(int interval=8;interval<=12;interval+=2)
    for(int half=0;half<2;half++)for(int sign=-1;sign<=1;sign+=2){
     /* Center the turn on or halfway between reports. For 10 ms reports
      * the original 432 ms turn needs another 8 ms to reach the grid. */
     int period=interval*(RATE/1000);
     Stroke test={.prediction=prediction,.side=side,.interval=period,
                  .phase=(period-36*576%period)%period+half*period/2,
                  .pickup=pickup,.sign=sign};
     for(size_t w=0;w<sizeof(cuts)/sizeof(*cuts);w++){
      test.width=cuts[w]*(RATE/1000);
      measure(test,SWEEP);
     }
    }
  return 0;
 }
 if(argc==2 && !strcmp(argv[1],"--delivery")){
  const int stalls[]={0,12,24,36,48};
  for(int prediction=0;prediction<2;prediction++)for(int lift=0;lift<2;lift++)
   for(int interval=8;interval<=12;interval+=2)for(int half=0;half<2;half++)
    for(int sign=-1;sign<=1;sign+=2){
     int period=interval*(RATE/1000);
     Stroke test={.prediction=prediction,.lift=lift,.interval=period,.width=60*(RATE/1000),
                  .phase=(period-36*576%period)%period+half*period/2,.sign=sign};
     for(size_t n=0;n<sizeof(stalls)/sizeof(*stalls);n++){
      test.stall=stalls[n]*(RATE/1000);
      measure(test,DELIVERY);
     }
    }
  return 0;
 }
 if(argc!=1)return 2;
 for(int prediction=0;prediction<2;prediction++){
  Stroke test={.prediction=prediction,.interval=576,.width=480,.sign=1};
  measure(test,DEFAULT);
  /* Diagnostic comparator only: delaying fader commands changes the user's
   * gesture and is not a proposed production latency policy. */
  test.offset=DRAG_MIN_TIMELINE_DELAY;
  measure(test,DEFAULT);
 }
 return 0;
}
