/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <errno.h>
#include <limits.h>
#include <float.h>
#include <time.h>
#include <sched.h>
#if defined(__linux__) && defined(__GLIBC__)
#if __GLIBC_PREREQ(2,34)
#define CUTGLASS_SPAWN_DECODER 1
#include <spawn.h>
#include <fcntl.h>
#include <signal.h>
#endif
#endif
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
#include "resampler.h"
#include "mechanics.h"
#include "beat_features.h"
#include "tempo.h"
#include "spectral_tempo.h"
#include "live_pulse.h"
#include "graphics.h"
#include "pressing_light.h"
#include "peak_guard.h"
#include "hf_limiter.h"
#include "scratch_prediction.h"
#include "sparse_scratch.h"
#include "trajectory.h"
#include "platter_gesture.h"
#include "phono.h"
#include "phono_phase.h"
#include "accurate.h"
#include "touch_tracker.h"
#include "hand_observer.h"
#include "live_edge.h"
#include "crossfader.h"
#include "file_cache.h"
#include "deck_routing.h"
static uint64_t audio_clock_ns(clockid_t clock){
 struct timespec value;if(clock_gettime(clock,&value))return 0;
 return (uint64_t)value.tv_sec*1000000000U+(uint64_t)value.tv_nsec;
}
static int audio_mutex_init(pthread_mutex_t *mutex){
 #ifdef __linux__
 pthread_mutexattr_t attr;
 if(!pthread_mutexattr_init(&attr)){
  if(!pthread_mutexattr_setprotocol(&attr,PTHREAD_PRIO_INHERIT)){
   int result=pthread_mutex_init(mutex,&attr);pthread_mutexattr_destroy(&attr);return result;
  }
  pthread_mutexattr_destroy(&attr);
 }
 #endif
 return pthread_mutex_init(mutex,NULL);
}
#define RATE 48000
#define BLOCK 128
/* Keep the original float rounding at phono_step. On ARM64 widen once
 * before storage, so every overlapping FIR tap can load a stereo pair
 * at accumulator precision without repeating the conversion. */
#if defined(__aarch64__)
typedef double PhaseSample;
#else
typedef float PhaseSample;
#endif
#define HIST 65536
#define LIVE_DELAY 1024
#define MAX_FRAMES (RATE*84*60)
#define DIAGNOSTIC_FRAMES (RATE*4)
/* A full four-second read needs room for output arriving during its copy.
 * This is retained diagnostic storage, independent of PCM/touch buffering. */
#define DIAGNOSTIC_STORAGE_FRAMES (DIAGNOSTIC_FRAMES+RATE/2)
#define DRAG_QUEUE 64
#define DRAG_BACKLOG_FRAMES (RATE/10)
#ifndef DRAG_MIN_TIMELINE_DELAY
#define DRAG_MIN_TIMELINE_DELAY (RATE*28/1000)
#endif
#define DRAG_TERMINAL_BRAKE (BLOCK*2)
_Static_assert(PHONO_PHASE_DELAY>0 && PHONO_PHASE_DELAY<PEAK_LOOKAHEAD,"Phase alignment must fit the transport budget");
_Static_assert(PHONO_CAPTURE_LAG>=0 && PHONO_CAPTURE_LAG<LIVE_DELAY,"Phase capture advance must fit behind the live clock");
typedef struct {double target,frames,velocity,source_frames,raw_target,half;uint64_t sequence;int delivered_late,stationary;} DragPoint;
typedef struct {double position;float velocity,gain,raw_left,raw_right;int16_t left,right;uint32_t reserved;} DiagnosticFrame;
typedef struct {DiagnosticFrame tag;double digital[2],live[2],phono_gain,wet;CrossfaderGains fader;} AlignedFrame;
#define SOURCE_TRANSITION_FRAMES 64
#define SOURCE_TRANSITION_HISTORY 64
#define SOURCE_TRANSITION_ID_MASK UINT32_C(0x1ffffff)
typedef struct {uint64_t id;DiagnosticFrame old[SOURCE_TRANSITION_FRAMES];} SourceTransition;

typedef struct {
 void *lib; int (*open)(void**,const char*,int,int);
 int (*params)(void*,int,int,unsigned,unsigned,int,unsigned);
 long (*read)(void*,void*,unsigned long); long (*write)(void*,const void*,unsigned long);
 int (*recover)(void*,int,int); int (*start)(void*); int (*close)(void*);
 int (*resume)(void*);int (*prepare)(void*);
 int (*get_params)(void*,unsigned long*,unsigned long*);int (*avail_delay)(void*,long*,long*);
 const char *(*error)(int);
} Alsa;
typedef struct {
 pthread_mutex_t lock; pthread_t capture,output; int ct,ot,stop,capture_stop;unsigned panel_bits;
 PeakGuard guard;HFLimiter hf_limiter;DiagnosticFrame delayed[PEAK_SLOTS];float delayed_vinyl[PEAK_SLOTS][2];
 int diagnostics_off;DiagnosticFrame *diagnostics,rendered[BLOCK];float rendered_vinyl[BLOCK*2];uint64_t diagnostics_written;
 unsigned output_latency_us;unsigned long io_buffer[2],io_period[2];long io_delay[2],io_avail[2];int io_valid[2];
 FileCache files;uint64_t file_epoch;int file_mode,vinyl_pending;
 FileCache *file_queued,*file_retired;uint64_t file_queue_id,file_queue_consumed;
 double file_queue_boundary,file_queue_target;int file_queue_wait,file_queue_replace;
 void *transition_snapshot;SourceTransition *transitions;
 float transition_audio[SOURCE_TRANSITION_FRAMES*2];int transition_remaining;
 uint64_t transition_id,transition_clock;
 unsigned *routing_state;int routing_deck;
 double source_position[2],source_cue[2];int source_ready[2],source_cue_set[2];
 /* The performance session estimates source BPM on its own worker.
  * Legacy users can still request callback-generated feature streams. */
 uint64_t tempo_epoch;int source_tempo_only;
 Alsa a; Mechanics mechanics;PlatterGesture platter;BeatFeatures live_beats,vinyl_beats; char input[128],error[256];
 float wave_snapshot[2][(HIST+2)*2];
 float *groove;PhonoFilter encoder,decoder;int cartridge;double phono_wet,phono_gain;
 AccuratePickup accurate;double accurate_wet;int accurate_ready;
 PhaseSample phase_history[PHONO_PHASE_TAPS-1+BLOCK][2];PhonoPhase phase_decoder;uint64_t groove_written;
 AlignedFrame alignment[PHONO_PHASE_DELAY];int align_cursor;
 float *ring,last_filtered[2]; int16_t history[HIST*2],playback_history[HIST*2];int playback_hpos; uint64_t written,played,xruns,clipped,limited;int clip_hold,limit_hold;
 HandObserver hand;int hand_follow,hand_follow_pending;
 SparseScratch sparse;int sparse_ineligible;double sparse_run_frames,sparse_last_delta;
 int capacity,recording,playing,held,pending_release,head_ready,boundary;
 int source_jump_pending;uint64_t source_jump_epoch;
 double position,target,remaining,velocity,cue; int cue_set;
 double drag_start,drag_end,drag_v0,drag_v1,drag_length,drag_elapsed;int terminal_braked;uint64_t terminal_brakes,flat_holds,motion_extensions,motion_added_frames,motion_max_extension;int curved_drag,drag_boundary;double prior_delta,prior_frames,prior_target;int prior_valid;uint64_t render_clock,trajectory_replans,trajectory_resumes;double drag_extension,drag_deadline,drag_source_fraction,delivery_age_base;int recovery_span,active_late,drag_stop;double active_rate_bound;
 double node_older_delta,node_older_frames,node_velocity;int node_older_valid,drag_waiting_tangent;TrajectoryShape drag_shape;
 TouchTracker tracker;int tracking,tracking_replan_needed;double active_anchor_position,active_anchor_raw,active_raw_target,active_half;uint64_t touch_sequence,active_sequence,tracked_nodes,tracking_replans,tracking_failures,tracking_first_sequence;double touch_sigma,tracking_last_target;
 DragPoint drag_queue[DRAG_QUEUE];int drag_first,drag_count,drag_wait,streamed,live_blocked;
 double bend;int bend_frames;
 double pitch,rpm,torque,brake,level,input_gain,monitor,cut;
 ScratchPrediction prediction;int scratch_prediction,pending_scratch_prediction;LiveEdge live_edge;uint64_t capture_render_clock;int capture_clock_ready;
 double gain,motor_velocity,rotation,platter_rotation,release_velocity;
 double mix,mix_current,live_read,live_rate,live_gain,live_level;int live_ready,live_wait;float live_filtered[2]; int hpos;
 CrossfaderGains fader_gains;int fader_curve,fader_transition;double fader_lag;
} Engine;
typedef struct {
 double position,velocity,seconds,rotation,motor_velocity,capacity_seconds,lag_seconds,platter_rotation,live_lag_seconds,live_rate,mix,reduction_db,phono_wet,touch_sigma,fader_live,fader_vinyl,fader_lag,nudge_pressure,nudge_load,push_pressure,scratch_prediction_offset;
 uint64_t captured,played,xruns,clipped,limited,trajectory_replans,trajectory_resumes,tracked_nodes,tracking_replans,tracking_failures,terminal_brakes,flat_holds,motion_extensions,motion_added_frames,motion_max_extension;
 int recording,playing,held,boundary,cue_valid,clipping,limiting,tracking_enabled,tracking_active,fader_curve,platter_held;
 int scratch_prediction_enabled,scratch_prediction_active;
 int hand_follow_enabled,hand_follow_active;
 int interpolation_previous,interpolation_active_previous;
 int output_buffer_frames,output_period_frames,capture_buffer_frames,capture_period_frames,output_delay_frames,capture_delay_frames,output_avail_frames,capture_avail_frames,output_delay_valid,capture_delay_valid,output_latency_us;
 char error[256];
 double live_requested_rate,live_effective_rate;int live_guard_enabled,live_guard_active;
} Status;
static uint64_t oldest(const Engine *e){return e->written>(uint64_t)e->capacity?e->written-e->capacity:0;}
static double clamp(double x,double lo,double hi){return fmax(lo,fmin(hi,x));}
/* Called at least once per render block under the mixer or deck lock.
 * Controls cannot change mid-block. A settled position alone is insufficient:
 * a sharp cut or curve switch can still be in its 1 ms gain ramp. */
static inline int crossfader_step(double target,double *position,int curve,double lag,
                                 CrossfaderGains *gains,int *transition){
 *position+=clamp(target-*position,-1./128,1./128);
 CrossfaderGains wanted=crossfader_gains(*position,curve,lag);
 if(curve || *transition){
  gains->live+=clamp(wanted.live-gains->live,-1./48,1./48);
  gains->vinyl+=clamp(wanted.vinyl-gains->vinyl,-1./48,1./48);
  if(gains->live!=wanted.live || gains->vinyl!=wanted.vinyl)return 0;
  *transition=0;
 }else *gains=wanted;
 return *position==target;
}

static double capture_position(const Engine *e){return e->written>LIVE_DELAY?(double)e->written-LIVE_DELAY:(double)oldest(e);}
static double live_position(const Engine *e){return e->live_ready?clamp(e->live_read,(double)oldest(e),e->written>1?(double)e->written-2:0):capture_position(e);}
static uint64_t record_first(const Engine *e){return e->file_mode?0:oldest(e);}
static uint64_t record_end(const Engine *e){return e->file_mode?e->files.total:e->written;}
static double record_last(const Engine *e){uint64_t end=record_end(e);return end>1?(double)end-2:(double)record_first(e);}
static int deck_cue_valid(const Engine *e){
 return e->cue_set && e->cue>=(double)record_first(e) && e->cue<=record_last(e);
}
/* LEDs need a coherent transport/cue pair even while audio owns the deck.
 * Publish from the writer under its deck lock, once per completed change.
 * No other state travels with this word. */
_Static_assert(__atomic_always_lock_free(sizeof(unsigned),0),"Panel bits must be lock-free");
unsigned deck_panel_bits(const Engine *e){return __atomic_load_n(&e->panel_bits,__ATOMIC_RELAXED);}
static void publish_panel(Engine *e){
 unsigned bits=(e->playing!=0) | (deck_cue_valid(e)<<1);
 if(deck_panel_bits(e)!=bits)__atomic_store_n(&e->panel_bits,bits,__ATOMIC_RELAXED);
}
static uint64_t record_cached_first(const Engine *e){return e->file_mode?e->files.first:oldest(e);}
static uint64_t record_cached_end(const Engine *e){return e->file_mode?e->files.end:e->written;}
static int record_capacity(const Engine *e){return e->file_mode?e->files.capacity:e->capacity;}
static float *record_raw(const Engine *e){return e->file_mode?e->files.raw:e->ring;}
static float *record_groove(const Engine *e){return e->file_mode?e->files.groove:e->groove;}
static uint64_t record_groove_end(const Engine *e){return e->file_mode?e->files.end:e->groove_written;}
static int record_available(const Engine *e,double position,int support){
 if(!e->file_mode)return e->written>2;
 double center=floor(position);
 uint64_t first=(uint64_t)fmax(0,center-support);
 uint64_t end=(uint64_t)fmin((double)e->files.total,center+support+2);
 return end>first && file_cache_contains(&e->files,first,end-first);
}
static void prepare_source_transition(Engine *e);
static void file_queue_tick(Engine *e);


static void reset_scratch_prediction(Engine *e){e->rotation-=e->prediction.offset/(RATE*1.8);scratch_prediction_reset(&e->prediction);}
static void clear_drag_queue(Engine *e){e->hand=(HandObserver){0};e->sparse=(SparseScratch){0};reset_scratch_prediction(e);e->drag_first=e->drag_count=e->drag_wait=e->streamed=0;e->prior_valid=0;e->drag_extension=0;e->drag_deadline=0;e->drag_source_fraction=0;e->drag_waiting_tangent=0;e->tracker.count=0;e->touch_sequence=0;e->tracking_replan_needed=0;e->active_raw_target=e->position;e->drag_boundary=0;e->recovery_span=e->active_late=e->drag_stop=0;e->active_rate_bound=e->delivery_age_base=0;}
/* Maximum absolute polynomial velocity on the whole interval, including
 * its interior extremum. Recovery changes time, never clips played samples. */
static double recovery_peak(double distance,double frames,double v0,double v1){
 double slope=distance/frames,a=3*(v0+v1)-6*slope,b=6*slope-4*v0-2*v1;
 double peak=fmax(fabs(v0),fabs(v1));
 if(a!=0){double u=-b/(2*a);if(u>0 && u<1)peak=fmax(peak,fabs((a*u+b)*u+v0));}
 return peak;
}
/* The source-derived envelope includes observed travel, the source fit and
 * current velocity. Find a feasible integer duration only for late spans.
 * Normal source deadlines, including sparse reports, retain their policy. */
static double recovery_frames(double distance,double frames,double v0,double v1,double limit){
 if(distance==0 || limit<=0 || recovery_peak(distance,frames,v0,v1)<=limit*(1+1e-12))return frames;
 double lo=frames,hi=frames;
 for(int i=0;i<32 && recovery_peak(distance,hi,v0,v1)>limit*(1+1e-12);i++)hi*=2;
 for(int i=0;i<48;i++){double mid=(lo+hi)/2;if(recovery_peak(distance,mid,v0,v1)>limit*(1+1e-12))lo=mid;else hi=mid;}
 return ceil(hi);
}
static void extend_motion(Engine *e,double duration,double prior){
 double added=duration-prior;if(added<=0)return;
 e->drag_extension+=added;e->drag_deadline+=added;e->motion_extensions++;
 uint64_t frames=(uint64_t)ceil(added);e->motion_added_frames+=frames;
 if(frames>e->motion_max_extension)e->motion_max_extension=frames;
}
/* Same-endpoint/time C1 finish: a short smooth transition to a plateau,
 * then constant deceleration to rest. A cubic whole-span stop can produce
 * a large compensating speed hump. Prepare this finish two blocks ahead;
 * no output buffer or endpoint deadline is extended. */
static double stop_position(double start,double end,double frames,double v0,double u){
 if(u<=0)return start;
 if(u>=1)return end;
 const double ramp=fmin(1./8,12/frames),brake=fmin(1./6,16/frames);double mean=(end-start)/frames,plateau=(mean-ramp*v0/2)/(1-(ramp+brake)/2),travel;
 if(u<ramp){double t=u/ramp,integral=t*t*t*(1-t/2);travel=v0*u+(plateau-v0)*ramp*integral;}
 else if(u<=1-brake)travel=ramp*(v0+plateau)/2+plateau*(u-ramp);
 else{double t=(u-(1-brake))/brake;travel=ramp*(v0+plateau)/2+plateau*(1-ramp-brake)+plateau*brake*(t-t*t/2);}
 return start+frames*travel;
}
/* A tracked endpoint is an estimate inside a measured cell. At a held stop,
 * intersect that cell with the distances reachable by the fixed-time finish
 * inside the source/current-speed envelope. Choose the closest feasible
 * estimate before rendering; raw measured travel and the deadline stay intact.
 * Opposing tangents and an empty intersection retain their original path. */
static double stop_target(double start,double end,double frames,double v0,double bound,double raw,double half){
 if(half<=0)return end;
 double sign=end>=start?1:-1;
 if(sign*v0<0)return end;
 double ramp=fmin(1./8,12/frames),brake=fmin(1./6,16/frames),area=1-(ramp+brake)/2;
 double near=start+frames*ramp*v0/2,far=near+sign*frames*fmax(bound,fabs(v0))*area;
 double lo=fmax(raw-half,fmin(near,far)),hi=fmin(raw+half,fmax(near,far));
 return lo<=hi?clamp(end,lo,hi):end;
}
/* The first two spans lack the four-node derivative history. A low-hump
 * C1 onset retains their endpoints and times without accelerating beyond a
 * full-interval Hermite's large compensating peak. */
static double onset_plateau(double distance,double frames,double v0,double v1){
 int stopped=v0==0 && v1==0;
 double up=stopped?fmin(1./16,16/frames):fmin(1./6,64/frames),down=stopped?up:fmin(1./8,48/frames);
 return (distance/frames-up*v0/2-down*v1/2)/(1-(up+down)/2);
}
static double onset_position(double start,double end,double frames,double v0,double v1,double u){
 if(u<=0)return start;
 if(u>=1)return end;
 int stopped=v0==0 && v1==0;
 double up=stopped?fmin(1./16,16/frames):fmin(1./6,64/frames),down=stopped?up:fmin(1./8,48/frames),plateau=onset_plateau(end-start,frames,v0,v1),travel;
 if(u<up){double t=u/up;travel=v0*u+(plateau-v0)*up*(stopped?t*t*t*(1-t/2):t*t/2);}
 else if(u<=1-down)travel=up*(v0+plateau)/2+plateau*(u-up);
 else{double t=(u-(1-down))/down,integral=t*t*t*(1-t/2);travel=up*(v0+plateau)/2+plateau*(1-up-down)+down*(plateau*t+(v1-plateau)*integral);}
 return start+frames*travel;
}
/* Diagnostic velocity is the actual travel of the last sample. At a freshly
 * completed curve node, its analytic endpoint derivative owns the next C1
 * join; the last sample's average can have a tiny contradictory sign. Waiting,
 * idle/free motion and resets clear this state so old momentum cannot revive. */
static double start_tangent(const Engine *e){return e->drag_boundary && e->curved_drag && e->remaining<=0?e->drag_v1:e->velocity;}
static void begin_drag(Engine *e,double target,double frames,double velocity){
 e->drag_stop=0;e->drag_start=e->position;e->drag_end=target;e->drag_v0=start_tangent(e);
 e->drag_v1=velocity;e->drag_length=frames;e->drag_elapsed=0;
 /* Refinement can collapse adjacent nodes to the same position. Same-sign
  * tangents cannot traverse a zero-distance span monotonically: Hermite
  * would invent an excursion and return. Hold there instead. Opposing
  * tangents can describe a genuine turn between equal endpoints and remain
  * intact. Explicit release momentum is still applied after the held span. */
 if(e->streamed && target==e->position && e->drag_v0*e->drag_v1>=0){
  if(e->drag_v0!=0 || e->drag_v1!=0)e->flat_holds++;
  e->drag_v0=e->drag_v1=0;
 }
 e->remaining=frames;e->curved_drag=1;e->drag_boundary=0;
 e->drag_shape=(e->streamed || (e->pending_release && !e->drag_count))?trajectory_shape(target-e->position,frames,e->drag_v0,velocity):(TrajectoryShape){0};
}
/* Keep a piecewise C1 profile through timely endpoint refinement. A
 * stationary successor makes its zero-speed finish known before rendering;
 * neither case needs the compensating hump of a whole-span cubic. Genuine
 * opposing tangents and rational monotone curves retain their own policy. */
static void drag_profile(Engine *e,int profile){
 if(!profile || e->drag_shape.rational)return;
 double distance=e->drag_end-e->drag_start,plateau;
 if(e->drag_v0*distance<0 || e->drag_v1*distance<0)return;
 if(profile==1 && e->drag_v1!=0)profile=2;
 if(profile==1){
  double ramp=fmin(1./8,12/e->drag_length),brake=fmin(1./6,16/e->drag_length);
  plateau=(distance/e->drag_length-ramp*e->drag_v0/2)/(1-(ramp+brake)/2);
 }else plateau=onset_plateau(distance,e->drag_length,e->drag_v0,e->drag_v1);
 if(plateau*distance>=0)e->drag_stop=profile;
}
static double smoothstep(double x){x=clamp(x,0,1);return x*x*(3-2*x);}

/* Differentiate the local nonuniform cubic at this measured node using
 * one already queued future point. This adds no input delay. A backward-only
 * derivative fit carries phase error into even perfectly smooth reversals. */
static double sampled_tangent(double prior_delta,double h0,double h1,double h2,
 double b,double c,double estimate,int central){
 double a=0,ab=0,bc=0;
 if(central){
  a=prior_delta/h0;ab=(b-a)/(h0+h1);bc=(c-b)/(h1+h2);
  estimate=a+ab*(h0+2*h1)+(bc-ab)/(h0+h1+h2)*(h0+h1)*h1;
 }
 /* A measured turn may peak BETWEEN samples. Preserve the central tangent
  * when the outer secants change sign and adjacent curvature agrees.
  * The 4:1 curvature guard is an engineering policy, not a sensor guarantee.
  * Abrupt corners and plateaus retain the direction-preserving policy.
  * Consistent curvature may retain a same-direction tangent bounded by
  * the incoming secant; a following interval can contain the actual peak.
  * Same-direction endpoint constraints use the rational guard if needed. */
 if(central && ab*bc>0 && fmax(fabs(ab),fabs(bc))<=4*fmin(fabs(ab),fabs(bc)) &&
    (a*c<0 || (estimate*b>0 && fabs(estimate)<=3*fabs(b)))){
  double limit=3*fmax(fabs(a),fmax(fabs(b),fabs(c)));
  return clamp(estimate,-limit,limit);
 }
 if(b*c>0){
  double limit=3*fmin(fabs(b),fabs(c));
  if(estimate*b>0 && fabs(estimate)<=limit)return estimate;
  double w1=2*h2+h1,w2=h2+2*h1;
  return (w1+w2)/(w1/b+w2/c);
 }
 return 0;
}

/* Differentiate four completed source positions at the newest node. This
 * is a provisional continuation estimate, not another measured position. */
static double past_tangent(double d0,double h0,double d1,double h1,double d2,double h2){
 double a=d0/h0,b=d1/h1,c=d2/h2,ab=(b-a)/(h0+h1),bc=(c-b)/(h1+h2);
 return c+bc*h2+(bc-ab)/(h0+h1+h2)*h2*(h1+h2);
}
static double provisional_tangent(Engine *e,DragPoint point){
 double slope=(point.target-e->position)/point.source_frames,estimate=point.velocity;
 if(e->prior_valid && e->node_older_valid && fabs(e->position-e->prior_target)<1e-6)
  estimate=past_tangent(e->node_older_delta,e->node_older_frames,e->prior_delta,e->prior_frames,point.target-e->position,point.source_frames);
 if(estimate*slope<=0)estimate=slope;
 return clamp(estimate,-3*fabs(slope),3*fabs(slope));
}

/* A source change may precede the new reader's first samples. Wait until
 * the current-input reserve and reconstruction support belong to that source,
 * and never take a held record away from its contact owner. FILE playback
 * keeps its own position; only its saved LIVE bookmark is updated. */
static void source_jump_ready(Engine *e){
 if(!e->source_jump_pending || e->held)return;
 uint64_t support=(uint64_t)fmax(128,filter_support(e->velocity))+2;
 if(e->written-e->source_jump_epoch<(uint64_t)LIVE_DELAY+support)return;
 double position=capture_position(e);
 if(e->file_mode){e->source_position[0]=position;e->source_ready[0]=1;}
 else{
  prepare_source_transition(e);
  clear_drag_queue(e);e->position=e->target=position;e->head_ready=1;
  e->remaining=0;e->curved_drag=e->live_blocked=0;e->gain=e->phono_gain=0;
 }
 e->source_jump_pending=0;
}

/* This is a mechanical behavior model. Motor buildup and record/platter slip
 * are bounded in speed per second; a hand controls record displacement directly.
 * Continuous capture has its own absolute head and never follows the play head. */
static void deck_render_internal(Engine *e,int16_t *out,float *stem,int frames){
 /* The phase fit contains four whole samples. Align dry/live/controls/tags
  * and use the remaining guard lookahead: every branch still totals 64. */
 e->guard.lookahead=PEAK_LOOKAHEAD-PHONO_PHASE_DELAY;
 source_jump_ready(e);
 if(!e->live_ready && e->written>=LIVE_DELAY){e->live_read=capture_position(e);e->live_rate=1;e->live_ready=1;}
 if(!e->file_mode && !e->head_ready && e->written>=LIVE_DELAY){e->position=e->target=live_position(e);e->head_ready=1;}
 /* The block owns the deck lock. Motor settings and the pressing stay
  * fixed even when a queued track crosses its boundary mid-block. */
 const MechanicsLimits limits=mechanics_limits(&e->mechanics,1/e->torque,1/e->brake);
 const double motor_speed=(e->rpm/(100.0/3))*(1+e->pitch);
 int fader_settled=0,decoder_clear=0;
 uint64_t track_epoch=0;double track_lo=0,track_hi=-1;
 for(int i=0;i<frames;i++){
  file_queue_tick(e);
  AlignedFrame aligned=e->alignment[e->align_cursor];
  /* Expire on the audio clock even if input or drawing stalls. */
  if(!e->playing || e->held || e->platter.held)e->bend_frames=0;
  double bend=e->bend_frames>0?e->bend:0;
  if(e->bend_frames>0)e->bend_frames--;
  double desired=e->playing?motor_speed*(1+bend):0;
  if(e->held){
   if(e->sparse.active){
    e->velocity=sparse_scratch_tick(&e->sparse,e->position,e->velocity,(double)record_first(e),record_last(e));
   }else{
   if(e->streamed && e->remaining<=0){
    if(e->drag_wait>0)e->drag_wait--;
    else if(e->drag_count){
     DragPoint point=e->drag_queue[e->drag_first];
     e->drag_first=(e->drag_first+1)%DRAG_QUEUE;e->drag_count--;
     // A terminal segment stops at its measured endpoint. Future points
     // already in the queue permit a continuous nonzero endpoint tangent.
     int initial=!e->prior_valid || !e->node_older_valid;
     double provisional=provisional_tangent(e,point);e->terminal_braked=0;
     e->active_anchor_position=e->position;e->active_anchor_raw=e->active_raw_target;
     e->active_raw_target=point.raw_target;e->active_half=point.half;
     e->active_sequence=point.sequence;e->tracking_replan_needed=0;
     e->node_older_delta=e->prior_delta;e->node_older_frames=e->prior_frames;
     e->node_older_valid=e->prior_valid && fabs(e->position-e->prior_target)<1e-6;
     e->node_velocity=point.velocity;e->drag_waiting_tangent=!e->drag_count && !e->pending_release;
     int flat_following=0;
     double tangent=e->pending_release?e->release_velocity:provisional;
     /* A first tracked report from rest can stand alone after a hold.
      * With no successor by playback time, plan its full stop now.
      * Deferring the brake shifts the endpoint inside its cell on every
      * re-grab. Leave drag_waiting_tangent set for a late continuation. */
     if(!e->prior_valid && e->drag_waiting_tangent && e->tracking && !e->hand_follow &&
        e->tracker.count && point.sequence==e->tracking_first_sequence &&
        !point.delivered_late && !e->recovery_span && start_tangent(e)==0 &&
        e->position==e->active_anchor_raw){
      point.target=e->tracking_last_target=point.raw_target;tangent=0;
     }
     if(e->drag_count){
      DragPoint following=e->drag_queue[e->drag_first];
      flat_following=following.target==point.target;
      double slope=(point.target-e->position)/point.source_frames;
      double next_slope=(following.target-point.target)/following.source_frames;
      tangent=0;
      int central=e->prior_valid && fabs(e->position-e->prior_target)<1e-6;
      tangent=sampled_tangent(e->prior_delta,e->prior_frames,point.source_frames,following.source_frames,
                              slope,next_slope,point.velocity,central);
      /* A refined flat successor will hold if its tangents agree. Brake
       * before reaching it, even when its raw reports still differ. */
      flat_following=flat_following && tangent*following.velocity>=0;
      if(flat_following)tangent=0;
     }
     // Retain the completed interval for the next local four-point fit.
     e->prior_delta=point.target-e->position;e->prior_frames=point.source_frames;e->prior_target=point.target;e->prior_valid=1;
     e->active_late=e->recovery_span || point.delivered_late;
     e->active_rate_bound=fmax(fabs((point.raw_target-e->active_anchor_raw)/point.source_frames),fmax(fabs(point.velocity),fabs(start_tangent(e))));
     if(e->recovery_span || point.delivered_late){
      double bound=fmax(fabs((point.raw_target-e->active_anchor_raw)/point.source_frames),fmax(fabs(point.velocity),fabs(start_tangent(e))));
      tangent=clamp(tangent,-bound,bound);
      double duration=recovery_frames(point.target-e->position,point.frames,start_tangent(e),tangent,bound);
      extend_motion(e,duration,point.frames);point.frames=duration;e->recovery_span=0;
     }
     begin_drag(e,point.target,point.frames,tangent);
     if(flat_following && tangent==0)drag_profile(e,1);
     else if(initial && !e->active_late)drag_profile(e,2);
    }
   }
   // An unseen continuation must not force a full-span stop in advance.
   // If it still has not arrived near the endpoint, join a zero-speed finish
   // without changing the endpoint or deadline. Explicit releases bypass it.
   if(e->streamed && e->curved_drag && e->drag_waiting_tangent && !e->terminal_braked && !e->pending_release && !e->drag_count && e->remaining>0 && e->remaining<=DRAG_TERMINAL_BRAKE && e->drag_v1!=0){
    double endpoint=(e->tracking || (e->hand_follow && e->hand.count))?stop_target(e->position,e->drag_end,e->remaining,e->velocity,e->active_rate_bound,e->active_raw_target,e->active_half):e->drag_end;
    if(endpoint!=e->drag_end){e->prior_delta+=endpoint-e->prior_target;e->prior_target=endpoint;e->tracking_last_target=endpoint;}
    begin_drag(e,endpoint,e->remaining,0);
    drag_profile(e,1);
    e->terminal_braked=1;e->terminal_brakes++;
   }
   if(e->remaining>0){
    if(e->curved_drag){
     double u=(++e->drag_elapsed)/e->drag_length;
     double point=e->drag_stop==1?stop_position(e->drag_start,e->drag_end,e->drag_length,e->drag_v0,u):e->drag_stop==2?onset_position(e->drag_start,e->drag_end,e->drag_length,e->drag_v0,e->drag_v1,u):trajectory_position(e->drag_start,e->drag_end,e->drag_length,e->drag_v0,e->drag_v1,u,e->drag_shape);
     /* FILE has fixed content limits. Derive speed from the reachable point:
      * clipping only the integrated head lets an outward curve accumulate
      * fictitious speed against the boundary and feed it into later joins. */
     if(e->file_mode)point=clamp(point,0,record_last(e));
     e->velocity=point-e->position;
    }else e->velocity=(e->target-e->position)/e->remaining;
    e->remaining--;e->drag_boundary=e->curved_drag && e->remaining<=0;
   }else{e->velocity=0;e->drag_boundary=0;}
  }
  }
  if(e->platter.held){
   double speed=platter_tick(&e->platter);
   e->mechanics.platter_omega=speed*MK2_OMEGA;
   e->mechanics.platter_hand_speed=speed;
  }
  e->mechanics.platter_held=e->platter.held;
  mechanics_tick(&e->mechanics,e->playing,desired,e->held,e->velocity,&limits,1.0/RATE);
  e->motor_velocity=e->mechanics.platter_omega/MK2_OMEGA;
  if(!e->held){e->velocity=e->mechanics.record_omega/MK2_OMEGA;e->drag_boundary=0;}
  /* Keep a deliberate held trajectory exact. The policy acts on free motor
   * playback only; it never seeks/repeats samples or changes requested pitch. */
  double unlimited=e->velocity;
  int eligible=!e->file_mode && e->head_ready && e->playing && !e->held && !e->platter.held
      && e->capture_clock_ready && e->render_clock+(uint64_t)i-e->capture_render_clock<RATE/25;
  e->velocity=live_edge_rate(&e->live_edge,eligible,desired,e->velocity,
      (double)e->written-e->position,e->live_ready?e->live_rate:1);
  if(e->velocity!=unlimited)e->mechanics.record_omega=e->velocity*MK2_OMEGA;
  double lo=(double)record_first(e),hi=record_last(e);
  e->boundary=0;
  if(e->position<lo){e->position=lo;e->gain=0;e->boundary=1;}
  if(e->position>hi){e->position=hi;e->gain=0;e->boundary=2;}
  if(e->target<lo || e->target>hi)e->target=clamp(e->target,lo,hi);
  if(e->file_mode && e->file_queue_wait && !e->held)e->velocity=0;
  double next=e->position+e->velocity;
  if(!e->file_mode && next>hi)e->live_blocked=1;
  if(e->file_mode)e->live_blocked=0;
  if(e->live_blocked){
   if(e->velocity<0 || (!e->held && hi-e->position>=fmax(LIVE_DELAY,fabs(e->velocity)+filter_support(e->velocity))))e->live_blocked=0;
   else if(!e->held)next=e->position;
  }
  double read_position=e->position,read_velocity=e->velocity,old_offset=e->prediction.offset;
  /* Idle playback cannot request lead. A correction passing through zero
   * can still carry velocity and must finish withdrawing normally. */
  int active=e->scratch_prediction && e->held && e->prediction.run>=3 && !e->pending_release && e->streamed && !e->active_late;
  if(active || old_offset!=0 || e->prediction.offset_rate!=0){
   double lower=fmax(lo,(double)record_cached_first(e)),upper=fmin(hi,(double)record_cached_end(e)-2);
   if(e->file_mode){
    /* Reuse this track instance only within the block. The last sample
     * owns its fractional tail up to the next integer boundary. */
    if((track_epoch==e->files.epoch && e->position>=track_lo && e->position<track_hi+1) ||
       file_cache_track(&e->files,e->position,&track_lo,&track_hi)){
     track_epoch=e->files.epoch;lower=fmax(lower,track_lo);upper=fmin(upper,track_hi);
    }
    else{lower=upper=e->position;active=0;} /* Unknown layout: no FILE prediction. */
   }
   double support=filter_support(fmin(64,fabs(e->velocity)+8))+2;
   lower+=support;upper-=support;
   double offset=scratch_prediction_tick(&e->prediction,active,e->held,e->position,e->velocity,e->target,lower,upper,e->render_clock+(uint64_t)i);
   /* The predictor integrates the next correction state. Read the current
    * one so signed pickup speed equals the forward source-position step. */
   read_position+=old_offset;read_velocity+=offset-old_offset;
   e->rotation+=(offset-old_offset)/(RATE*1.8);
  }
  // Cache bounds, edge fades and the pickup share one speed calculation.
  double read_band=filter_band(read_velocity);
  int read_support=filter_band_support(read_band);
  int available=record_available(e,read_position,read_support);
  int valid=e->head_ready && record_end(e)>2 && next>=lo && next<=hi && !e->live_blocked && available;
  if(!valid && e->head_ready)e->boundary=e->file_mode && !available?3:next<lo?1:2;
  if(e->head_ready && read_position<=lo && read_velocity<=0)e->boundary=1;
  if(e->head_ready && read_position>=hi && read_velocity>=0)e->boundary=2;
  int filter_range=fabs(read_velocity)<=FILTER_MAX_SPEED;
  double guard=fmax(128,filter_range?read_support:0);
  double fade=fmax(512,fabs(read_velocity)*96);
  double low_margin=read_position-lo-guard,high_margin=hi-read_position-guard;
  double low_gain=low_margin>=fade?1:smoothstep(low_margin/fade);
  double edge=high_margin>=fade?low_gain:smoothstep(high_margin/fade)*low_gain;
  double speed_gain=fabs(read_velocity)>=.002?1:smoothstep(fabs(read_velocity)/.002);
  double amplitude=valid && filter_range && !e->vinyl_pending?e->level*e->cut*edge*speed_gain:0;
  e->gain+=clamp(amplitude-e->gain,-1.0/64,1.0/64);
  // A pickup change briefly needs raw and encoded reconstruction together.
  // Share their kernels when both windows are retained; otherwise use the
  // original independent paths, including their edge/seam handling.
  int phono_active=record_groove(e) && (e->cartridge || e->phono_wet>0 || aligned.wet>0);
  uint64_t groove_end=phono_active?record_groove_end(e):0;double groove_hi=groove_end?(double)groove_end-1:0;
  int groove_valid=phono_active && valid && groove_end>record_cached_first(e) && read_position>=lo && read_position<=groove_hi;
  float filtered[2]={0,0},encoded[2]={0,0};int paired=0;
  int digital_active=e->head_ready && record_end(e)>2 && e->gain>0 && (!e->cartridge || e->phono_wet<1);
  #if defined(__aarch64__)
  if(digital_active && filter_range && available && phono_active && groove_valid && read_velocity!=0)
   paired=filter_stereo_dual(record_raw(e),record_groove(e),record_capacity(e),record_cached_first(e),groove_end-1,read_position,read_velocity,filtered,encoded);
  #endif
  if(digital_active){
   if(filter_range && available){if(!paired)filter_stereo_band(record_raw(e),record_capacity(e),record_cached_first(e),record_cached_end(e)-1,read_position,read_band,filtered);e->last_filtered[0]=filtered[0];e->last_filtered[1]=filtered[1];}
   else{filtered[0]=e->last_filtered[0];filtered[1]=e->last_filtered[1];}
  }
  // Groove encoding is capture-time pre-emphasis. The signed velocity pickup
  // and replay equalizer still run independently in output time, including
  // their decay when the record stops.
  double physical[2]={0,0};
  if(phono_active){
   decoder_clear=0;
   if(groove_valid && filter_range && read_velocity!=0 && !paired)
    filter_stereo_band(record_groove(e),record_capacity(e),record_cached_first(e),groove_end-1,read_position,read_band,encoded);
   double margin=groove_hi-read_position-guard;
   double groove_edge=margin>=fade?low_gain:smoothstep(margin/fade)*low_gain;
   double wanted=groove_valid && filter_range && !e->vinyl_pending?e->level*e->cut*groove_edge:0;
   e->phono_gain+=clamp(wanted-e->phono_gain,-1.0/64,1.0/64);
   for(int ch=0;ch<2;ch++)physical[ch]=phono_phase_step(&e->phase_decoder,ch,phono_step(&e->decoder,ch,encoded[ch]*read_velocity,0));
  }
  /* Keep the reference PHONO path exact. Warm the extra circuit during its
   * 50 ms fade and let its coupling state decay naturally through stops. */
  if(e->cartridge>=2 || e->accurate_wet>0){
   AccuratePickup *pickup=&e->accurate;
   double previous=pickup->scratch_wet;
   pickup->scratch_wet+=clamp((e->cartridge==3?1:0)-previous,-1.0/2400,1.0/2400);
   if(previous>0 && pickup->scratch_wet==0){
    memset(pickup->arm,0,sizeof(pickup->arm));
    memset(pickup->tip,0,sizeof(pickup->tip));
   }
   e->accurate_ready=1;double modeled[2];accurate_process(&e->accurate,physical,modeled);
   e->accurate_wet+=clamp((e->cartridge>=2?1:0)-e->accurate_wet,-1.0/2400,1.0/2400);
   for(int ch=0;ch<2;ch++)physical[ch]+=(modeled[ch]-physical[ch])*e->accurate_wet;
  }else if(e->accurate_ready){memset(&e->accurate,0,sizeof(e->accurate));e->accurate_ready=0;}
  for(int ch=0;ch<2;ch++)physical[ch]*=aligned.phono_gain;
  e->phono_wet+=clamp((e->cartridge && record_groove(e)?1:0)-e->phono_wet,-1.0/2400,1.0/2400);
  /* Clear once per inactive stretch in this block. A delayed wet sample
   * can still restart the decoder during a pickup transition. */
  if(!phono_active && !decoder_clear){
   memset(&e->decoder,0,sizeof(e->decoder));
   memset(&e->phase_decoder,0,sizeof(e->phase_decoder));
   e->phono_gain=0;decoder_clear=1;
  }
  // The live monitor has an independent, continuous read clock. Re-reading
  // the newest input block on every render would repeat/skip source samples.
  if(e->live_ready){
   int support=filter_support(e->live_rate);
   if(e->live_read<(double)oldest(e)+support){e->live_read=fmax(capture_position(e),(double)oldest(e)+support);e->live_gain=0;e->live_wait=0;}
   if(e->live_wait && (double)e->written-e->live_read>=LIVE_DELAY)e->live_wait=0;
   double error=((double)e->written-e->live_read-LIVE_DELAY)/(RATE*2.0);
   double requested=1+clamp(error,-.002,.002);
   e->live_rate+=(requested-e->live_rate)/(RATE*.5);
   int valid_live=!e->live_wait && e->live_read+e->live_rate<=(double)e->written-1-support;
   if(!valid_live)e->live_wait=1;
   double wanted=valid_live?smoothstep(((double)e->written-1-e->live_read-support)/128):0;
   e->live_gain+=clamp(wanted-e->live_gain,-1.0/128,1.0/128);
   if(!stem && (e->mix_current<1 || e->mix<1) && e->live_gain>0 && !e->live_wait)
    filter_stereo(e->ring,e->capacity,oldest(e),e->written-1,e->live_read,e->live_rate,e->live_filtered);
   if(valid_live)e->live_read+=e->live_rate;
  }
  e->live_level+=clamp(e->monitor-e->live_level,-1.0/128,1.0/128);
  if(!fader_settled)fader_settled=crossfader_step(e->mix,&e->mix_current,e->fader_curve,
                                                  e->fader_lag,&e->fader_gains,&e->fader_transition);
  double mixed[2],vinyl_sample[2];int write=e->guard.cursor;
  int transition=e->transition_remaining?SOURCE_TRANSITION_FRAMES-e->transition_remaining:-1;
  for(int ch=0;ch<2;ch++){
   double vinyl=aligned.digital[ch]+(physical[ch]-aligned.digital[ch])*aligned.wet;
   if(transition>=0){double weight=transition/(double)(SOURCE_TRANSITION_FRAMES-1);vinyl=e->transition_audio[transition*2+ch]*(1-weight)+vinyl*weight;}
   vinyl_sample[ch]=vinyl;
   mixed[ch]=vinyl*aligned.fader.vinyl+aligned.live[ch]*aligned.fader.live;
   e->delayed_vinyl[write][ch]=(float)vinyl;
  }
  if(transition>=0){
   if(!e->diagnostics_off)aligned.tag.reserved=((uint32_t)e->transition_id&SOURCE_TRANSITION_ID_MASK)<<7|(uint32_t)(transition+1);
   e->transition_remaining--;
  }
  uint64_t index=(uint64_t)read_position;double fraction=read_position-index;float raw[2]={0,0};
  if(!e->diagnostics_off && e->head_ready && record_end(e)>2 && available)for(int ch=0;ch<2;ch++){
   float *source=record_raw(e);uint64_t capacity=(uint64_t)record_capacity(e);
   float a=source[(index%capacity)*2+ch],b=source[((index+1)%capacity)*2+ch];raw[ch]=(float)(a+(b-a)*fraction);
  }
  AlignedFrame *fresh=&e->alignment[e->align_cursor];
  fresh->phono_gain=e->phono_gain;fresh->wet=e->phono_wet;fresh->fader=e->fader_gains;
  if(!e->diagnostics_off)fresh->tag=(DiagnosticFrame){.position=read_position,.velocity=(float)read_velocity,.gain=(float)e->gain,.raw_left=raw[0],.raw_right=raw[1]};
  for(int ch=0;ch<2;ch++){
   fresh->digital[ch]=e->head_ready && record_end(e)>2?filtered[ch]*e->gain:0;
   fresh->live[ch]=e->live_filtered[ch]*e->live_gain*e->live_level;
  }
  e->align_cursor=(e->align_cursor+1)%PHONO_PHASE_DELAY;
  if(stem){
   for(int ch=0;ch<2;ch++)stem[i*2+ch]=(float)vinyl_sample[ch];
   if(i<BLOCK && !e->diagnostics_off){e->rendered[i]=aligned.tag;for(int ch=0;ch<2;ch++)e->rendered_vinyl[i*2+ch]=stem[i*2+ch];}
  }else{
  e->delayed[write]=aligned.tag;
  hf_process(&e->hf_limiter,mixed);
  double protected[2];int delivered=peak_guard(&e->guard,mixed,protected),clipped_frame=0;
  for(int ch=0;ch<2;ch++){
   if(protected[ch]>32767.0/32768 || protected[ch]< -1)clipped_frame=1;
   out[i*2+ch]=(int16_t)lrint(clamp(protected[ch]*32768,-32768,32767));
   if(i<BLOCK)e->rendered_vinyl[i*2+ch]=e->delayed_vinyl[delivered][ch];
  }
  if(e->guard.gain<.99999){e->limited++;e->limit_hold=RATE/2;}else if(e->limit_hold>0)e->limit_hold--;
  if(clipped_frame){e->clipped++;e->clip_hold=RATE/2;}else if(e->clip_hold>0)e->clip_hold--;
  if(i<BLOCK){
   e->rendered[i]=e->delayed[delivered];
   e->rendered[i].left=out[i*2];e->rendered[i].right=out[i*2+1];
  }
  }
  double advanced=clamp(next,lo,hi)-e->position;
  e->position+=advanced;e->rotation+=advanced/(RATE*1.8);e->platter_rotation+=e->motor_velocity/(RATE*1.8);
  if(e->held && e->pending_release && e->remaining<=0 && !e->drag_count && !e->drag_wait){e->held=0;e->pending_release=0;e->velocity=e->release_velocity;}
 }
 e->render_clock+=(uint64_t)frames;
}
/* Continue the outgoing source before its cache or bookmark changes. All
 * storage is prepared at construction; no allocation or second reader is
 * needed while the crossfade is emitted. The copy owns no resources and
 * reads FILE data while the caller owns the engine lock protecting its cache.
 * An unrendered replacement keeps the original outgoing tail. */
static void prepare_source_transition(Engine *e){
 if(!e->render_clock || !e->head_ready || !e->transition_snapshot || !e->transitions)return;
 if(e->transition_remaining==SOURCE_TRANSITION_FRAMES && e->transition_clock==e->render_clock)return;
 Engine *old=e->transition_snapshot;
 /* Copy only playback state. UI waveform scratch space, device/thread
  * state and mutexes are unrelated to this reader and may have other owners. */
 size_t offset=offsetof(Engine,capacity);
 memcpy((char*)old+offset,(const char*)e+offset,sizeof(*e)-offset);
 old->diagnostics_off=e->diagnostics_off;old->ring=e->ring;old->groove=e->groove;old->written=e->written;old->groove_written=e->groove_written;
 old->file_mode=e->file_mode;old->vinyl_pending=e->vinyl_pending;
 old->mechanics=e->mechanics;old->platter=e->platter;
 old->accurate=e->accurate;old->accurate_wet=e->accurate_wet;old->accurate_ready=e->accurate_ready;
 old->decoder=e->decoder;old->phase_decoder=e->phase_decoder;old->cartridge=e->cartridge;
 old->phono_wet=e->phono_wet;old->phono_gain=e->phono_gain;
 memcpy(old->last_filtered,e->last_filtered,sizeof(old->last_filtered));
 memcpy(old->alignment,e->alignment,sizeof(old->alignment));old->align_cursor=e->align_cursor;
 memcpy(old->transition_audio,e->transition_audio,sizeof(old->transition_audio));
 old->transition_remaining=e->transition_remaining;old->transition_id=e->transition_id;old->transition_clock=e->transition_clock;
 old->files=e->files;old->file_queued=old->file_retired=NULL;old->file_queue_id=0;old->file_queue_wait=0;
 old->source_jump_pending=0;old->transition_snapshot=NULL;
 deck_render_internal(old,NULL,e->transition_audio,SOURCE_TRANSITION_FRAMES);
 if(!e->diagnostics_off){
  e->transition_id++;SourceTransition *record=&e->transitions[e->transition_id%SOURCE_TRANSITION_HISTORY];
  record->id=e->transition_id;memcpy(record->old,old->rendered,sizeof(record->old));
 }
 e->transition_remaining=SOURCE_TRANSITION_FRAMES;e->transition_clock=e->render_clock;
}
/* A queued cache is prepared off-thread. The sample loop only exchanges
 * owned pointers; its retired cache is reclaimed by the file worker. */
static void file_queue_tick(Engine *e){
 if(!e->file_queue_id || !e->file_mode || e->held || !e->playing || e->velocity<0 || e->position<e->file_queue_boundary){e->file_queue_wait=0;return;}
 if(!e->file_queued || e->file_retired){e->file_queue_wait=1;return;}
 prepare_source_transition(e);
 FileCache previous=e->files;e->files=*e->file_queued;*e->file_queued=previous;
 e->file_retired=e->file_queued;e->file_queued=NULL;
 e->file_queue_consumed=e->file_queue_id;e->file_queue_id=0;e->file_queue_wait=0;
 e->files.epoch=++e->file_epoch;
 clear_drag_queue(e);e->remaining=0;e->curved_drag=e->pending_release=0;
 e->position=e->target=clamp(e->file_queue_target,0,record_last(e));
 if(e->file_queue_replace)e->cue_set=e->source_cue_set[1]=0;
 publish_panel(e);
 e->source_position[1]=e->position;e->gain=e->phono_gain=0;
}
void deck_render(Engine *e,int16_t *out,int frames){deck_render_internal(e,out,NULL,frames);}
void deck_render_stem(Engine *e,float *out,int frames){deck_render_internal(e,NULL,out,frames);}
/* Adjacent outputs share 127 velocity samples. Compute stereo sums in
 * parallel, retaining tap order within each output. Each partial group
 * fits its block. Only completed samples advance the published frontier. */
enum { PHASE_GROUP=8 };
static inline void phase_sums(const PhaseSample velocity[][2],int remaining,double sums[PHASE_GROUP][2]){
 // A one-frame capture or tail needs no parallel partners.
 if(remaining==1){
  for(int k=0;k<PHONO_PHASE_TAPS;k++)for(int ch=0;ch<2;ch++)
   sums[0][ch]+=velocity[k][ch]*phono_phase_impulse[k];
  return;
 }
 #if defined(__aarch64__)
 float64x2_t pairs[PHASE_GROUP]={0};
 // Adjacent taps share seven input pairs. Unroll so GCC can reuse loads.
 #pragma GCC unroll 8
 for(int k=0;k<PHONO_PHASE_TAPS;k++){
  double weight=phono_phase_impulse[k];
  #pragma GCC unroll 8
  for(int j=0;j<PHASE_GROUP;j++){
   float64x2_t frame=vld1q_f64(velocity[k+j]);
   pairs[j]=vaddq_f64(pairs[j],vmulq_n_f64(frame,weight));
  }
 }
 for(int j=0;j<PHASE_GROUP;j++)vst1q_f64(sums[j],pairs[j]);
 #else
 for(int k=0;k<PHONO_PHASE_TAPS;k++){
  double weight=phono_phase_impulse[k];
  for(int j=0;j<PHASE_GROUP;j++)for(int ch=0;ch<2;ch++)sums[j][ch]+=velocity[k+j][ch]*weight;
 }
 #endif
}
static void capture_groove(Engine *e,int count){
 // Publish only epochs whose entire future support has arrived. Both
 // raw and encoded frontiers are visible together at deck unlock.
 uint64_t base=e->written-count;
 _Static_assert(BLOCK%PHASE_GROUP==0,"Capture history must fit a complete group");
 for(int n=0;n<count;n+=PHASE_GROUP){
  double sums[PHASE_GROUP][2]={{0}};
  phase_sums(e->phase_history+n,count-n,sums);
  for(int j=0;j<PHASE_GROUP && n+j<count;j++){
   uint64_t stamp=base+n+j;
   if(stamp<PHONO_CAPTURE_LAG)continue;
   uint64_t epoch=stamp-PHONO_CAPTURE_LAG;
   size_t slot=(epoch%(uint64_t)e->capacity)*2;
   e->groove[slot]=(float)sums[j][0];e->groove[slot+1]=(float)sums[j][1];e->groove_written=epoch+1;
  }
 }
 memmove(e->phase_history,e->phase_history+count,(PHONO_PHASE_TAPS-1)*sizeof(e->phase_history[0]));
}
static void reset_capture_tempo(Engine *e){
 e->tempo_epoch=e->written;
 if(!e->source_tempo_only)memset(&e->live_beats,0,sizeof(e->live_beats));
}
static void deck_append_internal(Engine *e,const int16_t *data,const float *floating,int frames){
 if(frames>0){if(e->render_clock>e->capture_render_clock)e->capture_clock_ready=1;e->capture_render_clock=e->render_clock;}
 for(int i=0;i<frames;i++){
  int n=i%BLOCK;
  for(int ch=0;ch<2;ch++){
   double input=data?data[2*i+ch]/32768.0:floating[2*i+ch];
   if(!isfinite(input))input=0;
   float s=(float)clamp(input*e->input_gain,-1,1);
   size_t slot=(e->written%(uint64_t)e->capacity)*2+ch;
   e->ring[slot]=s;
   if(e->groove)e->phase_history[PHONO_PHASE_TAPS-1+n][ch]=(float)phono_step(&e->encoder,ch,s,1);
   e->history[e->hpos*2+ch]=(int16_t)lrint(clamp(s*32768,-32768,32767));
  }
  if(!e->source_tempo_only)beat_sample(&e->live_beats,e->history[e->hpos*2]/32768.0,e->history[e->hpos*2+1]/32768.0);
  e->hpos=(e->hpos+1)%HIST;e->written++;
  if(e->groove && (n+1==BLOCK || i+1==frames))capture_groove(e,n+1);
 }
 // A LIVE cue may leave the retained ring as capture advances.
 if(!e->file_mode && e->cue_set)publish_panel(e);
}
void deck_append(Engine *e,const int16_t *data,int frames){deck_append_internal(e,data,NULL,frames);}
void deck_append_float(Engine *e,const float *data,int frames){deck_append_internal(e,NULL,data,frames);}
static void fail(Engine *e,int n){pthread_mutex_lock(&e->lock);snprintf(e->error,sizeof(e->error),"%s",e->a.error(n));pthread_mutex_unlock(&e->lock);}
/* ALSA stream state is sampled only by its owning audio thread. These
 * figures describe the PCM handles, not complete finger-to-sound latency. */
static unsigned output_latency_request(const char *text){
 if(!text || !*text)return 6000;
 char *end=NULL;errno=0;unsigned long value=strtoul(text,&end,10);
 if(errno || end==text || *end || value<6000 || value>40000)return 6000;
 return (unsigned)value;
}
static void pcm_sizes(Engine *e,void *pcm,int capture_stream){
 unsigned long buffer=0,period=0;
 if(!e->a.get_params || e->a.get_params(pcm,&buffer,&period)<0 || buffer>INT_MAX || period>INT_MAX)return;
 pthread_mutex_lock(&e->lock);e->io_buffer[capture_stream]=buffer;e->io_period[capture_stream]=period;pthread_mutex_unlock(&e->lock);
}
static void pcm_timing(Engine *e,void *pcm,int capture_stream){
 long avail=0,delay=0;int valid=e->a.avail_delay && e->a.avail_delay(pcm,&avail,&delay)==0;
 valid=valid && avail>=INT_MIN && avail<=INT_MAX && delay>=INT_MIN && delay<=INT_MAX;
 pthread_mutex_lock(&e->lock);
 e->io_valid[capture_stream]=valid;e->io_avail[capture_stream]=valid?avail:0;e->io_delay[capture_stream]=valid?delay:0;
 pthread_mutex_unlock(&e->lock);
}
static void pcm_clear(Engine *e,int capture_stream){
 pthread_mutex_lock(&e->lock);e->io_buffer[capture_stream]=e->io_period[capture_stream]=0;
 e->io_valid[capture_stream]=0;e->io_avail[capture_stream]=e->io_delay[capture_stream]=0;pthread_mutex_unlock(&e->lock);
}
static void *capture(void *v){
 Engine *e=v;void *p=NULL;int n=e->a.open(&p,e->input,1,1);
 if(n<0){fail(e,n);return NULL;}
 n=e->a.params(p,2,3,2,RATE,1,40000);if(n<0){fail(e,n);goto done;}
 pcm_sizes(e,p,1);n=e->a.start(p);if(n<0){fail(e,n);goto done;}
 pthread_mutex_lock(&e->lock);e->recording=1;pthread_mutex_unlock(&e->lock);
 int16_t buf[BLOCK*2];unsigned timing_frames=0;
 while(!__atomic_load_n(&e->stop,__ATOMIC_RELAXED) && !__atomic_load_n(&e->capture_stop,__ATOMIC_RELAXED)){
  long got=e->a.read(p,buf,BLOCK);
  if(got>0){pthread_mutex_lock(&e->lock);deck_append(e,buf,(int)got);pthread_mutex_unlock(&e->lock);timing_frames+=(unsigned)got;if(timing_frames>=2048){pcm_timing(e,p,1);timing_frames=0;}}
  else if(got<0 && got!=-EAGAIN){pthread_mutex_lock(&e->lock);e->xruns++;pthread_mutex_unlock(&e->lock);n=e->a.recover(p,got,1);if(n<0){fail(e,n);break;}e->a.start(p);}
  else usleep(1000);
 }
 done:pcm_clear(e,1);pthread_mutex_lock(&e->lock);e->recording=0;pthread_mutex_unlock(&e->lock);e->a.close(p);return NULL;
}
static void output_diagnostics(Engine *e,int offset,int count){
 if(e->source_tempo_only && e->diagnostics_off)return;
 for(int i=0;i<count;i++){
  if(!e->source_tempo_only)beat_sample(&e->vinyl_beats,e->rendered_vinyl[(offset+i)*2],e->rendered_vinyl[(offset+i)*2+1]);
  if(e->diagnostics_off)continue;
  DiagnosticFrame frame=e->rendered[offset+i];
  e->playback_history[e->playback_hpos*2]=frame.left;e->playback_history[e->playback_hpos*2+1]=frame.right;
  e->playback_hpos=(e->playback_hpos+1)%HIST;
  if(e->diagnostics)e->diagnostics[(e->diagnostics_written++)%DIAGNOSTIC_STORAGE_FRAMES]=frame;
 }
}
static void *output(void *v){
 Engine *e=v;void *p=NULL;int n=e->a.open(&p,"default",0,1);
 if(n<0){fail(e,n);return NULL;}
 n=e->a.params(p,2,3,2,RATE,1,e->output_latency_us);if(n<0){fail(e,n);goto done;}
 pcm_sizes(e,p,0);
 int16_t buf[BLOCK*2];int pending=0,offset=0;unsigned timing_frames=0;
 while(!__atomic_load_n(&e->stop,__ATOMIC_RELAXED)){
  if(!pending){pthread_mutex_lock(&e->lock);deck_render(e,buf,BLOCK);pthread_mutex_unlock(&e->lock);pending=BLOCK;offset=0;}
  long got=e->a.write(p,buf+offset*2,pending);
  if(got>0){pthread_mutex_lock(&e->lock);output_diagnostics(e,offset,(int)got);e->played+=got;pthread_mutex_unlock(&e->lock);offset+=got;pending-=got;timing_frames+=(unsigned)got;if(timing_frames>=2048){pcm_timing(e,p,0);timing_frames=0;}}
  else if(got<0 && got!=-EAGAIN){pthread_mutex_lock(&e->lock);e->xruns++;pthread_mutex_unlock(&e->lock);n=e->a.recover(p,got,1);if(n<0){fail(e,n);break;}}
  else usleep(500);
 }
 done:pcm_clear(e,0);e->a.close(p);return NULL;
}
void *deck_core_open(int capacity,int playing,int file_pending){
 if(capacity<LIVE_DELAY*2 || capacity>MAX_FRAMES || !filters_prepare())return NULL;
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 e->vinyl_pending=file_pending!=0;
 e->output_latency_us=output_latency_request(getenv("GR2_OUTPUT_LATENCY_US"));
 e->capacity=capacity;e->ring=calloc((size_t)capacity*2,sizeof(float));
 e->groove=calloc((size_t)capacity*2,sizeof(float));
 if(!e->ring || !e->groove){free(e->groove);free(e->ring);free(e);return NULL;}
 e->diagnostics=calloc(DIAGNOSTIC_STORAGE_FRAMES,sizeof(DiagnosticFrame));
 e->transition_snapshot=calloc(1,sizeof(*e));e->transitions=calloc(SOURCE_TRANSITION_HISTORY,sizeof(SourceTransition));
 if(!e->diagnostics || !e->transition_snapshot || !e->transitions){free(e->transitions);free(e->transition_snapshot);free(e->diagnostics);free(e->groove);free(e->ring);free(e);return NULL;}
 hf_init(&e->hf_limiter);
 audio_mutex_init(&e->lock);mechanics_init(&e->mechanics);e->live_edge.enabled=1;e->playing=playing!=0;e->tracking=1;e->fader_lag=1;e->rpm=100.0/3;e->torque=1/.7;e->brake=1/.3;e->level=.8;e->input_gain=1;e->cut=1;e->mix=e->mix_current=1;e->monitor=e->live_level=1;
 publish_panel(e);return e;
}
void *deck_open_flags(const char *input,int capacity,int file_pending){
 Engine *e=deck_core_open(capacity,1,file_pending);if(!e)return NULL;
 snprintf(e->input,sizeof(e->input),"%s",input);
 e->a.lib=dlopen("libasound.so.2",RTLD_NOW);if(!e->a.lib)goto bad;
 #define LOAD(field,symbol) *(void**)(&e->a.field)=dlsym(e->a.lib,symbol);if(!e->a.field)goto bad
 *(void**)(&e->a.get_params)=dlsym(e->a.lib,"snd_pcm_get_params");*(void**)(&e->a.avail_delay)=dlsym(e->a.lib,"snd_pcm_avail_delay");
 LOAD(open,"snd_pcm_open");LOAD(params,"snd_pcm_set_params");LOAD(read,"snd_pcm_readi");LOAD(write,"snd_pcm_writei");LOAD(recover,"snd_pcm_recover");LOAD(start,"snd_pcm_start");LOAD(close,"snd_pcm_close");LOAD(error,"snd_strerror");
 e->ct=pthread_create(&e->capture,NULL,capture,e)==0;e->ot=pthread_create(&e->output,NULL,output,e)==0;
 if(!e->ct||!e->ot)snprintf(e->error,256,"Audio thread could not start");
 return e;
 bad:if(e->a.lib)dlclose(e->a.lib);free(e->transitions);free(e->transition_snapshot);free(e->diagnostics);free(e->groove);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);return NULL;
}
void *deck_open(const char *input,int capacity){return deck_open_flags(input,capacity,0);}
void deck_close(Engine *e){if(!e)return;__atomic_store_n(&e->stop,1,__ATOMIC_RELAXED);if(e->ct)pthread_join(e->capture,NULL);if(e->ot)pthread_join(e->output,NULL);if(e->a.lib)dlclose(e->a.lib);pthread_mutex_destroy(&e->lock);free(e->transitions);free(e->transition_snapshot);free(e->diagnostics);free(e->groove);free(e->ring);file_cache_free(&e->files);if(e->file_queued){file_cache_free(e->file_queued);free(e->file_queued);}if(e->file_retired){file_cache_free(e->file_retired);free(e->file_retired);}free(e);}

static int source_mode_authorize_locked(Engine *e,int mode){
 if(e->routing_state && !deck_routing_change(e->routing_state,e->routing_deck,-1,mode,NULL)){
  snprintf(e->error,sizeof(e->error),"FEEDBACK LOOP / CHANGE AN INPUT BEFORE LIVE");return 0;
 }
 if(!strncmp(e->error,"FEEDBACK LOOP",13))e->error[0]=0;
 return 1;
}
static void source_mode_apply_locked(Engine *e,int mode){
 if(mode==e->file_mode)return;
 prepare_source_transition(e);
 int old=e->file_mode;e->source_position[old]=e->position;e->source_cue[old]=e->cue;
 e->source_ready[old]=e->head_ready;e->source_cue_set[old]=e->cue_set;
 e->file_queue_id=0;e->file_queue_wait=0;
 e->file_mode=mode;clear_drag_queue(e);e->held=e->pending_release=0;e->remaining=0;e->curved_drag=0;e->live_blocked=0;
 e->position=e->target=clamp(e->source_position[mode],(double)record_first(e),record_last(e));
 e->cue=e->source_cue[mode];e->cue_set=e->source_cue_set[mode];e->head_ready=mode?1:e->source_ready[mode];
 e->gain=e->phono_gain=0;memset(&e->vinyl_beats,0,sizeof(e->vinyl_beats));
}
static int source_mode_locked(Engine *e,int mode){
 if(!source_mode_authorize_locked(e,mode))return 0;
 source_mode_apply_locked(e,mode);publish_panel(e);return 1;
}
FileCache *deck_file_stage(int capacity,uint64_t total){
 if(capacity<8192 || !total || total>(UINT64_C(1)<<52))return NULL;
 FileCache *cache=calloc(1,sizeof(*cache));if(!cache)return NULL;
 if(!file_cache_init(cache,capacity)){free(cache);return NULL;}
 file_cache_reset(cache,1,total,0);return cache;
}
int deck_file_stage_layout(FileCache *cache,const uint64_t *starts,int count,uint64_t unit){return cache && file_cache_layout(cache,starts,count,unit);}
void deck_file_discard(FileCache *cache){if(cache){file_cache_free(cache);free(cache);}}
int deck_file_stage_window(FileCache *cache,uint64_t anchor){return cache && file_cache_reset(cache,cache->epoch+1,cache->total,anchor);}
int deck_file_stage_publish(FileCache *cache,uint64_t start,int frames,const float *raw,const float *groove){
 return cache && frames<=2048?file_cache_store(cache,cache->epoch,start,frames,raw,groove):0;
}
/* The caller retains the staging handle in both cases. Success leaves
 * the old buffers there so their release can wait until playlist metadata
 * is published and readers have been unlocked. Failure leaves it intact. */
uint64_t deck_file_exchange(Engine *e,FileCache *cache,int activate,double position,int replace){
 if(!cache || !isfinite(position) || cache->first==cache->end)return 0;
 position=clamp(position,0,cache->total>1?(double)cache->total-2:0);
 if(!file_cache_contains(cache,(uint64_t)floor(position),1))return 0;
 pthread_mutex_lock(&e->lock);
 if(!strncmp(e->error,"FEEDBACK LOOP",13))e->error[0]=0;
 if(e->held || !source_mode_authorize_locked(e,activate!=0)){pthread_mutex_unlock(&e->lock);return 0;}
 /* The final graph has been authorized. The temporary bookmark switch stays
  * inside this deck lock; no reader can observe it before final adoption. */
 source_mode_apply_locked(e,0);FileCache previous=e->files;e->files=*cache;
 e->files.epoch=++e->file_epoch;e->source_position[1]=position;
 if(replace&1)e->source_cue_set[1]=0;
 if(replace&2){
  e->playing=0;e->velocity=e->motor_velocity=0;
  e->mechanics.record_omega=e->mechanics.platter_omega=0;
  e->mechanics.integral=0;e->mechanics.was_playing=0;e->mechanics.braking=0;
 }
 if(activate)source_mode_apply_locked(e,1);
 publish_panel(e);
 e->vinyl_pending=0;uint64_t epoch=e->files.epoch;pthread_mutex_unlock(&e->lock);
 *cache=previous;return epoch;
}
uint64_t deck_file_adopt(Engine *e,FileCache *cache,int activate,double position,int replace){
 uint64_t epoch=deck_file_exchange(e,cache,activate,position,replace);
 if(epoch)deck_file_discard(cache);
 return epoch;
}
uint64_t deck_file_prepare(Engine *e,int capacity,uint64_t total){
 if(capacity<8192 || !total || total>(UINT64_C(1)<<52))return 0;
 FileCache next;if(!file_cache_init(&next,capacity))return 0;
 pthread_mutex_lock(&e->lock);
 if(!source_mode_locked(e,0)){pthread_mutex_unlock(&e->lock);file_cache_free(&next);return 0;}
 uint64_t epoch=++e->file_epoch;file_cache_reset(&next,epoch,total,0);
 FileCache previous=e->files;e->files=next;e->source_position[1]=0;e->source_cue_set[1]=0;
 pthread_mutex_unlock(&e->lock);file_cache_free(&previous);return epoch;
}
uint64_t deck_file_window(Engine *e,uint64_t anchor){
 pthread_mutex_lock(&e->lock);uint64_t epoch=0;
 if(e->files.capacity && anchor<=e->files.total){epoch=++e->file_epoch;file_cache_reset(&e->files,epoch,e->files.total,anchor);}
 pthread_mutex_unlock(&e->lock);return epoch;
}
int deck_file_publish(Engine *e,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *groove){
 if(!e || !epoch || frames>2048 || !file_block_finite(frames,raw,groove))return 0;
 pthread_mutex_lock(&e->lock);
 int ok=file_cache_store_validated(&e->files,epoch,start,frames,raw,groove);
 pthread_mutex_unlock(&e->lock);
 return ok;
}
/* Workers only. Both tempo and repeat refills can target fresh mappings.
 * Keep the first write to each destination page outside the audio lock.
 * The caller discards the whole read on any failed cell. */
static int file_read_retained(Engine *e,uint64_t epoch,uint64_t unit,uint64_t start,int frames,float *out){
 if(!e || !epoch || !out || frames<1 || frames>8192)return 0;
 float scratch[512*2];
 for(int offset=0;offset<frames;){
  pthread_mutex_lock(&e->lock);
  FileCache *c=&e->files;
  if(c->epoch!=epoch || (unit && (c->track_unit!=unit || unit>=c->total)) ||
     !file_cache_contains(c,start,frames)){
   pthread_mutex_unlock(&e->lock);return 0;
  }
  int index=(int)((start+offset)%c->capacity),count=frames-offset;
  if(count>512)count=512;
  if(count>c->capacity-index)count=c->capacity-index;
  memcpy(scratch,c->raw+2*index,count*2*sizeof(float));
  pthread_mutex_unlock(&e->lock);
  memcpy(out+2*offset,scratch,count*2*sizeof(float));
  offset+=count;
 }
 return 1;
}
int deck_file_repeat_read(Engine *e,uint64_t epoch,uint64_t unit,uint64_t start,int frames,float *out){
 return unit && file_read_retained(e,epoch,unit,start,frames,out);
}
int deck_file_tempo_read(Engine *e,uint64_t epoch,uint64_t start,int frames,float *out){
 return file_read_retained(e,epoch,0,start,frames,out);
}
/* One bounded UI-language call, keeping the established 512-frame native
 * lock/validation boundary and reverse prepend order. Epochs are rechecked
 * under every lock, so a replacement cannot receive stale samples. */
int deck_file_publish_batch(Engine *e,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *groove,int prepend){
 if(!e || !raw || !groove || frames<1 || frames>8192 || (prepend!=0 && prepend!=1))return 0;
 int offset=prepend?(frames-1)/512*512:0;
 for(;prepend?offset>=0:offset<frames;offset+=prepend?-512:512){
  int count=frames-offset;if(count>512)count=512;
  if(!deck_file_publish(e,epoch,start+offset,count,raw+offset*2,groove+offset*2))return 0;
 }
 return 1;
}
int deck_file_stage_publish_batch(FileCache *cache,uint64_t start,int frames,const float *raw,const float *groove){
 if(!cache || !raw || !groove || frames<1 || frames>8192)return 0;
 for(int offset=0;offset<frames;offset+=512){
  int count=frames-offset;if(count>512)count=512;
  if(!deck_file_stage_publish(cache,start+offset,count,raw+offset*2,groove+offset*2))return 0;
 }
 return 1;
}

int deck_file_mode(Engine *e,int enabled){
 pthread_mutex_lock(&e->lock);
 if(!strncmp(e->error,"FEEDBACK LOOP",13))e->error[0]=0;
 int mode=enabled!=0,ok=(!mode || (e->files.capacity && e->files.end>e->files.first)) && !(e->held && mode!=e->file_mode);
 if(ok){ok=source_mode_locked(e,mode);if(ok)e->vinyl_pending=0;}
 pthread_mutex_unlock(&e->lock);return ok;
}
int deck_file_clear(Engine *e){
 pthread_mutex_lock(&e->lock);
 if(e->held){pthread_mutex_unlock(&e->lock);return 0;}
 if(e->file_mode){prepare_source_transition(e);clear_drag_queue(e);e->head_ready=0;e->position=e->target=0;e->velocity=0;e->remaining=0;e->curved_drag=0;}
 FileCache previous=e->files;e->files=(FileCache){.epoch=++e->file_epoch};
 e->source_position[1]=0;e->source_cue_set[1]=0;e->file_queue_id=0;e->file_queue_wait=0;
 publish_panel(e);pthread_mutex_unlock(&e->lock);file_cache_free(&previous);return 1;
}
void deck_file_error(Engine *e,char *error,int maximum){
 if(!error || maximum<1)return;
 pthread_mutex_lock(&e->lock);snprintf(error,(size_t)maximum,"%s",e->error);pthread_mutex_unlock(&e->lock);
}
int deck_file_seek(Engine *e,double position){
 if(!isfinite(position))return 0;
 pthread_mutex_lock(&e->lock);int ok=e->file_mode && !e->held;
 if(ok){e->file_queue_id=0;e->file_queue_wait=0;}
 if(ok){prepare_source_transition(e);clear_drag_queue(e);e->held=e->pending_release=0;e->remaining=0;e->curved_drag=0;e->live_blocked=0;e->position=e->target=clamp(position,0,record_last(e));e->gain=e->phono_gain=0;}
 pthread_mutex_unlock(&e->lock);return ok;
}
typedef struct {uint64_t epoch,total,first,end;double position,last_position;int mode,loading,capacity;uint64_t queued,queue_consumed;int queue_ready;} FileStatus;
unsigned deck_file_status_size(void){return sizeof(FileStatus);}
static void file_status_locked(const Engine *e,FileStatus *status){
 *status=(FileStatus){e->files.epoch,e->files.total,e->files.first,e->files.end,e->file_mode?e->position:e->source_position[1],e->files.total>1?(double)e->files.total-2:0,e->file_mode,(e->vinyl_pending || e->file_queue_wait || (e->file_mode && !record_available(e,e->position,filter_support(e->velocity)))),e->files.capacity,e->file_queue_id,e->file_queue_consumed,e->file_queued!=NULL};
}
int deck_file_try_status(Engine *e,FileStatus *status){
 if(pthread_mutex_trylock(&e->lock))return 0;
 file_status_locked(e,status);pthread_mutex_unlock(&e->lock);return 1;
}
void deck_file_status(Engine *e,FileStatus *status){
 pthread_mutex_lock(&e->lock);file_status_locked(e,status);pthread_mutex_unlock(&e->lock);
}
/* Request/cancel is a bounded control operation; the returned pending cache
 * belongs to the caller and must be discarded off the input/audio threads. */
FileCache *deck_file_queue_request(Engine *e,double boundary,uint64_t ident){
 pthread_mutex_lock(&e->lock);
 FileCache *old=e->file_queued;e->file_queued=NULL;
 e->file_queue_id=e->file_mode && isfinite(boundary) && boundary>=0 && boundary<=record_end(e)?ident:0;
 e->file_queue_boundary=fmin(boundary,record_last(e));e->file_queue_wait=0;
 pthread_mutex_unlock(&e->lock);return old;
}
int deck_file_queue_arm(Engine *e,FileCache *stage,double target,uint64_t ident,uint64_t epoch,int replace){
 if(!stage || !isfinite(target) || target<0 || !file_cache_contains(stage,(uint64_t)target,1))return 0;
 pthread_mutex_lock(&e->lock);
 int ok=e->file_mode && e->file_queue_id==ident && e->files.epoch==epoch && !e->file_queued && !e->file_retired;
 if(ok){e->file_queued=stage;e->file_queue_target=target;e->file_queue_replace=replace!=0;}
 pthread_mutex_unlock(&e->lock);return ok;
}
FileCache *deck_file_queue_retired(Engine *e){
 pthread_mutex_lock(&e->lock);FileCache *old=e->file_retired;e->file_retired=NULL;
 if(!e->file_queue_id && e->file_queued){
  if(old)e->file_retired=e->file_queued;else old=e->file_queued;
  e->file_queued=NULL;
 }
 pthread_mutex_unlock(&e->lock);return old;
}
#if defined(CUTGLASS_SPAWN_DECODER)
/* Worker only. CDLL drops the interpreter lock across process creation.
 * Keep just the stdout pipe and null stdin/stderr, including when the
 * launcher or a library left a descriptor inheritable. No shell involved. */
int deck_spawn_decoder(int output,char *const argv[]){
 if(output<0 || !argv || !argv[0])return -EINVAL;
 /* A caller with closed standard streams can get a pipe in fd 1 or 2. */
 if(output<=2){
  int copy=fcntl(output,F_DUPFD_CLOEXEC,3);
  if(copy<0)return -errno;
  int status=deck_spawn_decoder(copy,argv);
  close(copy);return status;
 }
 posix_spawn_file_actions_t io;posix_spawnattr_t attr;pid_t pid;
 int status=posix_spawn_file_actions_init(&io);
 if(status)return -status;
 status=posix_spawnattr_init(&attr);
 if(!status){
  sigset_t defaults;
  sigemptyset(&defaults);sigaddset(&defaults,SIGPIPE);sigaddset(&defaults,SIGXFSZ);
  status=posix_spawnattr_setsigdefault(&attr,&defaults);
  if(!status)status=posix_spawnattr_setflags(&attr,POSIX_SPAWN_SETSIGDEF);
  if(!status)status=posix_spawn_file_actions_addopen(&io,0,"/dev/null",O_RDONLY,0);
  if(!status)status=posix_spawn_file_actions_adddup2(&io,output,1);
  if(!status)status=posix_spawn_file_actions_addopen(&io,2,"/dev/null",O_WRONLY,0);
  if(!status)status=posix_spawn_file_actions_addclosefrom_np(&io,3);
  if(!status)status=posix_spawn(&pid,argv[0],&io,&attr,argv,environ);
  posix_spawnattr_destroy(&attr);
 }
 posix_spawn_file_actions_destroy(&io);
 return status?-status:pid;
}
#endif

/* Only the decoder worker owns this blocking pipe. Keep the interpreter
 * released across short kernel reads. Terminating the writer still wakes
 * a cancelled read, and a short result never reaches publication. */
static int file_read_exact(int fd,unsigned char *dst,size_t remaining){
 while(remaining){
  ssize_t n=read(fd,dst,remaining);
  if(n<0 && errno==EINTR)continue;
  if(n<=0)return 0;
  remaining-=(size_t)n;dst+=n;
 }
 return 1;
}
int deck_file_read_stereo(int fd,float *out,int frames){
 if(fd<0 || !out || frames<1 || frames>RATE*8)return 0;
 return file_read_exact(fd,(unsigned char *)out,(size_t)frames*2*sizeof(float));
}
/* Cutglass exports interleaved little-endian PCM16. Worker only, up
 * to one second on a little-endian host between cancellation checks. */
int deck_file_read_pcm16(int fd,float *out,int frames){
 if(fd<0 || !out || frames<1 || frames>RATE)return 0;
 int16_t block[4096];
 while(frames){
  int take=frames>2048?2048:frames;
  if(!file_read_exact(fd,(unsigned char *)block,(size_t)take*4))return 0;
  for(int j=0;j<take*2;j++)*out++=block[j]*(1.f/32768.f);
  frames-=take;
 }
 return 1;
}
/* Match the pinned decoder's mono pan exactly. Expand once on the
 * file worker so rendering and analysis use the same stereo layout. */
int deck_file_read_mono16(int fd,float *out,int frames){
 if(fd<0 || !out || frames<1 || frames>RATE)return 0;
 int16_t block[4096];
 while(frames){
  int take=frames>4096?4096:frames;
  if(!file_read_exact(fd,(unsigned char *)block,(size_t)take*sizeof(*block)))return 0;
  for(int j=0;j<take;j++){
   float sample=block[j]*(1.f/32768.f);
   *out++=sample;*out++=sample;
  }
  frames-=take;
 }
 return 1;
}
int deck_file_samples_finite(const float *raw,int samples){
 return samples<=RATE*20 && pcm_samples_finite(raw,samples);
}
static int file_encode_program(const float *raw,int frames,float *groove,int skip,int unit,int *copied){
 if(!raw || !groove || frames<=PHONO_CAPTURE_LAG || frames>RATE*10 || skip<0 || skip>=frames-PHONO_CAPTURE_LAG || !deck_file_samples_finite(raw,frames*2))return 0;
 /* Adjacent outputs share 127 of 128 velocity samples. Keep one block
  * and its history contiguous for the same phase calculation as capture. */
 enum { HISTORY=PHONO_PHASE_TAPS-1, BLOCK_SIZE=128 };
 _Static_assert(BLOCK_SIZE%PHASE_GROUP==0,"File history must fit a complete group");
 PhaseSample velocity[HISTORY+BLOCK_SIZE][2]={{0}};
 PhonoFilter encoder={0};
 int warmup=skip+PHONO_CAPTURE_LAG;
 /* A loop hint alone never authorizes reuse. Compare all remaining raw
  * stereo samples and the actual double-precision encoder state a period
  * apart. Leave the scalar one-sample tail on its original path. */
 int anchor=(warmup+4096+BLOCK_SIZE-1)/BLOCK_SIZE*BLOCK_SIZE;
 int check=-1,repeat_from=frames;
 PhonoFilter saved={0};
 if(unit>0 && unit<frames-anchor-HISTORY-BLOCK_SIZE && frames%PHASE_GROUP!=1 &&
    !memcmp(raw+2*anchor,raw+2*(anchor+unit),(size_t)(frames-anchor-unit)*2*sizeof(float)))
  check=anchor+unit;
 for(int base=0;base<frames;base+=BLOCK_SIZE){
  int count=frames-base<BLOCK_SIZE?frames-base:BLOCK_SIZE;
  if(base==anchor && check>=0)saved=encoder;
  if(base>=repeat_from){
   /* The entire FIR history now comes from the verified cycle. Double
    * the copied span each pass, even for one-frame loops. */
   int dest=base-skip-PHONO_CAPTURE_LAG;
   if(copied)*copied=frames-base;
   for(int span=unit; base<frames; span*=2){
    int n=frames-base<span?frames-base:span;
    memcpy(groove+2*dest,groove+2*(dest-span),(size_t)n*2*sizeof(float));
    dest+=n;base+=n;
   }
   break;
  }
  for(int n=0;n<count;n++){
   if(base+n==check && !memcmp(&saved,&encoder,sizeof saved)){
    repeat_from=check+HISTORY;
   }
   for(int ch=0;ch<2;ch++)
    velocity[HISTORY+n][ch]=(float)phono_step(&encoder,ch,raw[2*(base+n)+ch],1);
  }
  /* Keep the IIR and velocity history running through preroll. Whole
   * discarded blocks need no FIR output. Each tap has magnitude below
   * one, so ordinary velocities cannot overflow a discarded float. For
   * extreme or nonfinite values retain full validation from this block. */
  if(base+count<=warmup){
   for(int n=0;n<count;n++)for(int ch=0;ch<2;ch++)
    if(!(fabs(velocity[HISTORY+n][ch])<=FLT_MAX/(2*PHONO_PHASE_TAPS)))warmup=0;
  }
  if(base+count>warmup)for(int n=0;n<count;n+=PHASE_GROUP){
   double sums[PHASE_GROUP][2]={{0}};
   phase_sums(velocity+n,count-n,sums);
   for(int j=0;j<PHASE_GROUP && n+j<count;j++){
    int dest=base+n+j-PHONO_CAPTURE_LAG-skip;
    float l=(float)sums[j][0],r=(float)sums[j][1];
    if(!isfinite(l) || !isfinite(r))return 0;
    if(dest>=0){groove[2*dest]=l;groove[2*dest+1]=r;}
   }
  }
  if(base+count<frames)memmove(velocity,velocity+count,HISTORY*sizeof(velocity[0]));
 }
 return frames-PHONO_CAPTURE_LAG-skip;
}
int deck_file_encode_window(const float *raw,int frames,float *groove,int skip){
 return file_encode_program(raw,frames,groove,skip,0,NULL);
}
int deck_file_encode_loop(const float *raw,int frames,float *groove,int skip,int unit){
 return file_encode_program(raw,frames,groove,skip,unit,NULL);
}
int deck_file_encode(const float *raw,int frames,float *groove){
 return deck_file_encode_window(raw,frames,groove,0);
}

void deck_set(Engine *e,int key,double value){
 if(!isfinite(value))return;
 pthread_mutex_lock(&e->lock);
 switch(key){
 case 0:e->playing=value!=0;if(!e->playing)e->bend_frames=0;break;
 case 43:
  e->bend=clamp(value,-.08,.08);
  e->bend_frames=e->playing && value!=0?RATE*160/1000:0;
  break;
 case 1:e->cue=e->position;e->cue_set=e->head_ready;break;
 case 37:e->cue=0;e->cue_set=0;e->source_cue[e->file_mode]=0;e->source_cue_set[e->file_mode]=0;break;
 case 2:e->pitch=clamp(value,-.10,.10);break;
 case 3:e->rpm=value>40?45:100.0/3;break;
 case 4:e->torque=1/fmax(.1,value);break;
 case 5:e->brake=1/fmax(.05,value);break;
 case 6:e->level=clamp(value,0,1);break;
 case 7:e->input_gain=clamp(value,0,4);break;
 case 8:e->monitor=clamp(value,0,1);break;
 case 9:e->cut=clamp(value,0,1);break;
 case 40:e->pending_scratch_prediction=value!=0;if(!e->held)e->scratch_prediction=e->pending_scratch_prediction;break;
 case 41:e->hand_follow_pending=value==1;break;
 case 42:e->live_edge.enabled=value!=0;if(!value)e->live_edge.limited=0;break;
 case 39:e->hf_limiter.enabled=value!=0;break;
 case 38:/* Retired A/B request: CURRENT is the sole motion policy. */
  break;
 case 10:if(value!=0)e->hand_follow=e->hand_follow_pending;e->sparse_ineligible=0;e->sparse_run_frames=e->sparse_last_delta=0;if(e->prediction.offset!=0)prepare_source_transition(e);clear_drag_queue(e);e->scratch_prediction=e->pending_scratch_prediction;e->held=value!=0;e->curved_drag=0;e->pending_release=0;e->remaining=0;e->target=e->position;e->velocity=0;break;
 case 11:clear_drag_queue(e);e->target+=value;e->remaining=384;e->curved_drag=0;break;
 case 12:prepare_source_transition(e);clear_drag_queue(e);e->live_blocked=0;e->position=(double)record_first(e)+clamp(value,0,1)*((e->file_mode?record_last(e):live_position(e))-(double)record_first(e));e->target=e->position;e->remaining=0;e->gain=e->phono_gain=0;break;
 case 13:e->release_velocity=clamp(value,-12,12);
  if(e->sparse.active && e->held && fabs(e->velocity)>1e-6){
   e->sparse=(SparseScratch){0};e->pending_release=1;
   double finish=clamp(e->position+48*(e->velocity+e->release_velocity),(double)record_first(e),record_last(e));
   begin_drag(e,finish,96,e->release_velocity);break;
  }
  e->sparse=(SparseScratch){0};
  if(e->held && (e->remaining>0 || e->drag_count || e->drag_wait)){
   e->pending_release=1;
   if(e->streamed && !e->drag_count && e->remaining>0)begin_drag(e,e->drag_end,e->remaining,e->release_velocity);
  }
  else{e->held=0;e->velocity=e->release_velocity;e->remaining=0;e->target=e->position;}
  break;
 case 14:if(!source_mode_locked(e,0))break;prepare_source_transition(e);e->vinyl_pending=0;clear_drag_queue(e);e->live_blocked=0;e->position=e->target=live_position(e);e->remaining=0;e->gain=e->phono_gain=0;break;
 case 16:e->mechanics.record_mass=clamp(value,.035,.25);break;
 case 17:e->mechanics.friction=clamp(value,.01,.35);break;
 case 19:e->mix=clamp(value,0,1);break;
 case 20:e->cartridge=value==3?3:value==2?2:value==1?1:0;break;
 case 21:e->tracking=value!=0;e->tracker.count=0;break;
 case 22:e->hand=(HandObserver){0};if(e->sparse.active){e->target=e->position;sparse_scratch_report(&e->sparse,e->position,0,480,e->sparse.half);}
  e->sparse_run_frames=e->sparse_last_delta=0;if(e->prediction.offset!=0)prepare_source_transition(e);e->tracker.count=0;reset_scratch_prediction(e);break;
 case 23:{int curve=value>=0 && value<=3?(int)value:0;if(e->fader_curve!=curve)e->fader_transition=1;e->fader_curve=curve;break;}
 case 24:e->fader_lag=clamp(value,0,5);break;
 case 25:e->vinyl_pending=value!=0;break;
 case 26:if(!value)e->source_jump_pending=0;break;
 case 29:e->mechanics.push_request=clamp(value,-1,1);break;
 case 30:if(value)platter_grab(&e->platter);else{platter_cancel(&e->platter);e->mechanics.platter_omega=0;}break;
 case 31:platter_release(&e->platter,clamp(value,-12,12));break;
 case 28:e->mechanics.nudge_held=value!=0;break;
 case 27:if(value && !e->source_jump_pending){e->source_jump_pending=1;e->source_jump_epoch=0;}break;
 case 18:e->mechanics.record_radius=clamp(value,.08,.16);break;
 case 15:{if(!deck_cue_valid(e))break;
  prepare_source_transition(e);clear_drag_queue(e);e->live_blocked=0;
  e->held=e->pending_release=e->curved_drag=0;e->remaining=0;e->release_velocity=0;
  e->position=e->target=e->cue;e->gain=e->phono_gain=0;
  /* A cue recall is a transport seek, not another scratch release. Old
   * record/platter momentum must not immediately carry it off the cue. */
  if(!e->playing){e->mechanics.platter_omega=0;e->motor_velocity=0;e->mechanics.integral=0;e->mechanics.braking=0;}
  e->velocity=e->playing?e->mechanics.platter_omega/MK2_OMEGA:0;
  e->mechanics.record_omega=e->velocity*MK2_OMEGA;
  break;}
 }
 if(key==0 || key==1 || key==37)publish_panel(e);
 pthread_mutex_unlock(&e->lock);
}
void deck_platter_drag(Engine *e,double radians,double seconds,double velocity){
 if(!isfinite(radians) || !isfinite(seconds) || !isfinite(velocity) || seconds<=0)return;
 pthread_mutex_lock(&e->lock);
 if(!platter_enqueue(&e->platter,clamp(radians,-M_PI,M_PI)/MK2_OMEGA*RATE,clamp(round(seconds*RATE),1,RATE*.05),clamp(velocity,-12,12)) && !e->platter.held)
  e->mechanics.platter_omega=0;
 pthread_mutex_unlock(&e->lock);
}
void deck_drag(Engine *e,double displacement,double seconds,double end_velocity){
 if(!isfinite(displacement) || !isfinite(seconds) || !isfinite(end_velocity))return;
 pthread_mutex_lock(&e->lock);
 if(e->held && !e->pending_release){
  e->target=clamp(e->target+displacement,(double)record_first(e),record_last(e));
  begin_drag(e,e->target,clamp(round(seconds*RATE),96,2400),clamp(end_velocity,-64,64));
 }
 pthread_mutex_unlock(&e->lock);
}
/* A bounded source-interval queue absorbs ordinary contact delivery jitter.
 * An uncontinued stroke lands with zero speed instead of cutting a nonzero
 * Hermite tangent to zero on the next audio sample. No render allocation. */
/* Retarget only an unplayed endpoint. A bounded late correction joins from
 * the current head/velocity; it never rewrites already delivered audio. */
static void tracked_target(Engine *e,uint64_t sequence,double target){
 if(!sequence)return;
 target=clamp(target,(double)record_first(e),record_last(e));
 for(int i=0;i<e->drag_count;i++){
  DragPoint *point=&e->drag_queue[(e->drag_first+i)%DRAG_QUEUE];
  if(point->sequence==sequence){if(fabs(point->target-target)<1e-9)return;point->target=target;if(i==0)e->tracking_replan_needed=1;return;}
 }
 if(e->curved_drag && e->remaining>0 && e->active_sequence==sequence){
  if(fabs(target-e->prior_target)<1e-9)return;
  e->prior_delta+=target-e->prior_target;e->prior_target=target;e->drag_end=target;e->tracking_replan_needed=1;
 }
}
/* Project unplayed endpoints into their encoded cells while retaining the
 * order of measured positions. Forward bounds propagation and a backward
 * selection solve the scalar chain; a completed audio anchor is fixed.
 * This prevents a noisy model from inventing turns in monotone reports. */
static void observed_velocity(Engine *e,uint64_t sequence,double velocity){
 for(int i=0;i<e->drag_count;i++){
  DragPoint *point=&e->drag_queue[(e->drag_first+i)%DRAG_QUEUE];
  if(point->sequence==sequence){point->velocity=velocity;if(i==0)e->tracking_replan_needed=1;return;}
 }
 if(e->curved_drag && e->remaining>0 && e->active_sequence==sequence){e->node_velocity=velocity;e->tracking_replan_needed=1;}
}
static int tracking_order(Engine *e,double old_end,int fixed_stop){
 double *target[DRAG_QUEUE+1],raw[DRAG_QUEUE+1],lo[DRAG_QUEUE+1],hi[DRAG_QUEUE+1],value[DRAG_QUEUE+1];int n=0,active=e->curved_drag && e->remaining>0;
 double anchor=active?e->active_anchor_position:e->position,previous_raw=active?e->active_anchor_raw:e->active_raw_target;
 if(active){
  target[n]=&e->drag_end;raw[n]=e->active_raw_target;
  lo[n]=raw[n]-e->active_half;hi[n]=raw[n]+e->active_half;
  if(fixed_stop)lo[n]=hi[n]=old_end;
  n++;
 }
 for(int i=0;i<e->drag_count;i++){
  DragPoint *point=&e->drag_queue[(e->drag_first+i)%DRAG_QUEUE];
  target[n]=&point->target;raw[n]=point->raw_target;lo[n]=raw[n]-point->half;hi[n]=raw[n]+point->half;n++;
 }
 // Do not pull an active endpoint back through audio already played in a
 // monotone run. Retain at least its existing braking allowance. Genuine
 // neighboring measured turns still permit a peak between the nodes.
 if(active && n>1){
  if(raw[0]>previous_raw+1e-8 && raw[1]>=raw[0] && e->velocity>=0)
   lo[0]=fmax(lo[0],fmin(old_end,e->position+e->velocity*e->remaining/3));
  else if(raw[0]<previous_raw-1e-8 && raw[1]<=raw[0] && e->velocity<=0)
   hi[0]=fmin(hi[0],fmax(old_end,e->position+e->velocity*e->remaining/3));
 }
 double lower=anchor,upper=anchor;
 for(int i=0;i<n;i++){
  if(raw[i]>previous_raw+1e-8)lo[i]=fmax(lo[i],lower);
  else if(raw[i]<previous_raw-1e-8)hi[i]=fmin(hi[i],upper);
  else{lo[i]=fmax(lo[i],lower);hi[i]=fmin(hi[i],upper);}
  if(lo[i]>hi[i]+1e-8)return 0;
  lower=lo[i];upper=hi[i];previous_raw=raw[i];
 }
 for(int i=n-1;i>=0;i--){
  if(i+1<n){
   if(raw[i+1]>raw[i]+1e-8)hi[i]=fmin(hi[i],value[i+1]);
   else if(raw[i+1]<raw[i]-1e-8)lo[i]=fmax(lo[i],value[i+1]);
   else lo[i]=hi[i]=value[i+1];
  }
  value[i]=clamp(*target[i],lo[i],hi[i]);
 }
 for(int i=0;i<n;i++)if(fabs(value[i]-*target[i])>1e-9){
  if(active && i==0){e->prior_delta+=value[i]-e->prior_target;e->prior_target=value[i];}
  *target[i]=value[i];if(i<1+active)e->tracking_replan_needed=1;
 }
 return 1;
}
static void stream_motion(Engine *e,double displacement,double seconds,double end_velocity,double sigma,double half,double delivery_age){
 if(!isfinite(displacement) || !isfinite(seconds) || !isfinite(end_velocity) || !isfinite(delivery_age) || delivery_age<0)return;
 pthread_mutex_lock(&e->lock);
 if(e->held && !e->pending_release){
  double old_active_end=e->drag_end;int sparse_handoff=e->sparse.active;
  double source_frames=clamp(seconds*RATE,96,48000);
  /* Sparse, sub-cell movement needs a bounded continuous head rather than
   * repeatedly replaying a long quiet interval as a short burst. It shares
   * the measured target and is used only with coordinate-cell metadata. */
  HandObserver hand=e->hand;double hand_targets[3]={0};int hand_count=0;
  if(e->hand_follow && sigma>1e-6 && half>=sigma && half<43200){
   if(!hand.count)hand_observer_init(&hand,e->target,half,sigma);
   hand_count=hand_observer_step(&hand,clamp(e->target+displacement,(double)record_first(e),record_last(e)),source_frames,sigma,half,hand_targets);
   if(hand_count)end_velocity=hand.velocity;
  }else if(e->hand_follow)hand=(HandObserver){0};
  double measured_rate=displacement/source_frames;
  if(fabs(displacement)>1e-8 && displacement*e->sparse_last_delta<0){e->sparse_ineligible=1;e->sparse_run_frames=0;}
  if(fabs(measured_rate)<.5)e->sparse_run_frames+=source_frames;else{e->sparse_ineligible=1;e->sparse_run_frames=0;}
  if(fabs(displacement)>1e-8)e->sparse_last_delta=displacement;
  if(e->sparse_run_frames>=48000)e->sparse_ineligible=0;
  if(!e->sparse_ineligible && (e->sparse.active || end_velocity*displacement>0) && half>0 && isfinite(half) && half<43200 &&
     ((source_frames>1200 && e->sparse_run_frames>=14400) || e->sparse.active)){
   if(fabs(measured_rate)<.5 && delivery_age<.035){
    if(!e->sparse.active){clear_drag_queue(e);e->remaining=0;e->curved_drag=0;e->sparse.active=1;}
    e->target=clamp(e->target+displacement,(double)record_first(e),record_last(e));
    sparse_scratch_report(&e->sparse,e->target,displacement,source_frames,half);
    if(hand_count){
     double direction=hand.velocity>=0?1:-1;
     e->sparse.target=hand.target;e->sparse.half=fmax(0,half+direction*(e->target-hand.target));e->sparse.rate=hand.velocity;
    }
    e->hand=hand;
    pthread_mutex_unlock(&e->lock);return;
   }
  }
  if(e->sparse.active){e->sparse=(SparseScratch){0};clear_drag_queue(e);e->remaining=0;e->curved_drag=0;}

  int empty=!e->drag_count && e->remaining<=0 && !e->drag_wait;
  int starting=!e->streamed;
  if(starting){clear_drag_queue(e);e->streamed=1;e->delivery_age_base=delivery_age;}
  else e->delivery_age_base=fmin(e->delivery_age_base,delivery_age);
  int delayed=(delivery_age-e->delivery_age_base)*RATE>source_frames+1;
  /* Leave room for both a new transition and the final brake.
   * In the last two ramp lengths (at most 32 samples), squeezing a
   * cell correction into the remaining time can produce a speed spike.
   * Keep the stop fixed while refining the queued successor.
   * Delayed packets retain their separate bounded recovery path. */
  int fixed_stop=!delayed && !e->active_late && !e->hand_follow && e->tracking &&
      e->active_half>0 && e->curved_drag && e->remaining>0 && e->drag_v1==0 &&
      ((e->drag_stop==1 && e->remaining<=2*fmin(16,e->drag_length/6)) ||
       (e->drag_stop==2 && e->drag_v0==0 && e->remaining<=2*fmin(16,e->drag_length/16)));
  int recovery=!starting && empty && delayed;
  int fresh=starting || (!recovery && empty && e->drag_deadline+source_frames<=(double)e->render_clock);
  double requested=e->target+displacement;
  e->target=clamp(requested,(double)record_first(e),record_last(e));
  if(fresh)e->drag_source_fraction=0;
  // Round cumulative source time, not each report independently. Otherwise
  // a steady fractional-sample cadence accumulates clock error indefinitely.
  double scheduled=source_frames+e->drag_source_fraction,scheduled_frames=floor(scheduled+.5);
  e->drag_source_fraction=scheduled-scheduled_frames;
  DragPoint point={.target=e->target,.frames=scheduled_frames,.velocity=clamp(end_velocity,-64,64),.source_frames=source_frames,.raw_target=e->target,.half=isfinite(half) && half>=0 && half<43200?half:0,.sequence=++e->touch_sequence,.delivered_late=delayed};
  point.stationary=!delayed && !hand_count && displacement==0 && end_velocity==0;
  e->touch_sigma=isfinite(sigma) && sigma>0?sigma:0;
  if(hand_count){
   e->tracked_nodes++;
   for(int k=hand_count-1;k>0;k--)if(point.sequence>(uint64_t)k){tracked_target(e,point.sequence-k,hand_targets[k]);observed_velocity(e,point.sequence-k,hand.node_velocity[k]);}
   point.target=hand_targets[0];point.velocity=hand.velocity;
  }else if(e->tracking && e->tracker.count && fabs(displacement)<1e-8){
   point.target=e->tracking_last_target;e->tracker.count=0;
  }else if(e->tracking && e->target==requested && isfinite(sigma) && isfinite(half) && sigma>1e-6 && half>=sigma && half<43200){
   if(fresh || !e->tracker.count){touch_tracker_init(&e->tracker,e->target-displacement,sigma,half);e->tracking_first_sequence=point.sequence;}
   double targets[3];int count=touch_tracker_step(&e->tracker,e->target,source_frames,sigma,half,targets);
   if(count){
    e->tracked_nodes++;
    for(int k=count-1;k>0;k--){
     uint64_t seq=point.sequence-k;
     if(seq>=e->tracking_first_sequence && !(fixed_stop && seq==e->active_sequence))
      tracked_target(e,seq,targets[k]);
    }
    point.target=clamp(targets[0],(double)record_first(e),record_last(e));
   }else e->tracking_failures++;
  }else e->tracker.count=0;
  scratch_prediction_report(&e->prediction,displacement,source_frames,e->render_clock,delayed || delivery_age>.035);
  e->tracking_last_target=point.target;
  // A verified late feed resumes over its source interval. A timely sparse
  // report retains deadline joining, so missing unchanged coordinates do not
  // masquerade as delivery loss. Reserve only at stroke startup. A change-only feed can omit unchanged
  // coordinates near a turn. Reapplying that reserve after every underrun
  // accumulates artificial delay. Retain the source endpoint's deadline and
  // join its remaining interval from the current held position instead.
  if(fresh){
   /* Source time stays intact even when the first changed cell took longer
    * than the buffer to arrive. Land that measured anchor at the declared
    * delay; replaying its entire quiet interval would add permanent latency. */
   e->prior_valid=0;point.frames=fmin(point.frames,DRAG_MIN_TIMELINE_DELAY);
   if(sparse_handoff)point.frames=DRAG_MIN_TIMELINE_DELAY;
   e->drag_wait=(int)fmax(0,DRAG_MIN_TIMELINE_DELAY-point.frames);
   e->drag_extension=0;e->drag_deadline=e->render_clock+e->drag_wait+point.frames;
  }else{
   e->drag_deadline+=scheduled_frames;
   if(empty){
    point.frames=recovery?scheduled_frames:clamp(e->drag_deadline-e->render_clock,96,48000);
    /* A confirmed stationary report after the queue has drained
     * can absorb extra recovery time without retiming any movement.
     * Keep the ordinary reserve, even after long input gaps. */
    if(!delayed && e->drag_extension>0 && point.frames>DRAG_MIN_TIMELINE_DELAY &&
       displacement==0 && end_velocity==0 && e->velocity==0 &&
       point.target==e->position && point.raw_target==e->position){
     double saved=fmin(e->drag_extension,point.frames-DRAG_MIN_TIMELINE_DELAY);
     point.frames-=saved;e->drag_deadline-=saved;e->drag_extension-=saved;
    }
    if(recovery){extend_motion(e,e->render_clock+point.frames,e->drag_deadline);e->recovery_span=1;}
    e->trajectory_resumes++;
   }else if(e->drag_extension>0 && point.stationary && e->drag_count && point.target==point.raw_target){
    /* Two stationary reports can bracket a hold even while the queue
     * is busy. Spend only recovery time above the ordinary reserve.
     * Preserve source time for the tangent fit and keep the minimum
     * segment duration. Never squeeze a moving or refined interval. */
    const DragPoint *last=&e->drag_queue[(e->drag_first+e->drag_count-1)%DRAG_QUEUE];
    double slack=e->drag_deadline-e->render_clock-DRAG_MIN_TIMELINE_DELAY;
    if(last->target==point.target && last->raw_target==point.target &&
       last->stationary && last->velocity==0 && slack>0 && point.frames>96){
     double saved=fmin(e->drag_extension,fmin(slack,point.frames-96));
     point.frames-=saved;e->drag_deadline-=saved;e->drag_extension-=saved;
    }
   }
  }
  double pending=point.frames;
  for(int i=0;i<e->drag_count;i++)pending+=e->drag_queue[(e->drag_first+i)%DRAG_QUEUE].frames;
  if(pending>DRAG_BACKLOG_FRAMES || e->drag_count==DRAG_QUEUE){
   // Catch up to the latest geometric anchor when delayed input exceeds the
   // scheduling window. Never queue seconds of stale hand movement.
   e->prior_valid=e->node_older_valid=0;e->drag_source_fraction=0;e->tracker.count=0;
   point.frames=fmin(pending,DRAG_BACKLOG_FRAMES);point.source_frames=point.frames;
   e->drag_extension=0;e->drag_deadline=e->render_clock+e->remaining+e->drag_wait+point.frames;
   e->drag_first=0;e->drag_count=1;e->drag_queue[0]=point;
  }else{e->drag_queue[(e->drag_first+e->drag_count)%DRAG_QUEUE]=point;e->drag_count++;}
  if((e->tracking || hand_count) && point.half>0 && !tracking_order(e,old_active_end,fixed_stop))e->tracker.count=0;
  /* Once the stop is committed, the successor starts from rest.
   * Do not extrapolate a moving tangent through that stationary join. */
  if(fixed_stop)e->prior_valid=0;
  // Earlier continuations can still revise the tangent at the same deadline.
  else if((e->drag_waiting_tangent || e->tracking_replan_needed) && e->remaining>0 && e->curved_drag && e->drag_count){
   DragPoint following=e->drag_queue[e->drag_first];
   double tangent=sampled_tangent(e->node_older_delta,e->node_older_frames,e->prior_frames,following.source_frames,
                                 e->prior_delta/e->prior_frames,(following.target-e->prior_target)/following.source_frames,
                                 e->node_velocity,e->node_older_valid);
   int flat_following=following.target==e->prior_target && tangent*following.velocity>=0;
   if(flat_following)tangent=0;
   if(e->drag_waiting_tangent)e->trajectory_replans++;
   if(e->tracking_replan_needed)e->tracking_replans++;
   e->drag_waiting_tangent=e->tracking_replan_needed=0;
   int profile=e->drag_stop;
   double duration=e->remaining;
   if(e->active_late || delayed){
    e->active_late=1;
    double bound=fmax(e->active_rate_bound,fmax(fabs(e->velocity),fabs(following.velocity)));
    bound=fmax(bound,fabs((following.raw_target-e->active_raw_target)/following.source_frames));
    tangent=clamp(tangent,-bound,bound);
    duration=recovery_frames(e->prior_target-e->position,e->remaining,e->velocity,tangent,bound);
    extend_motion(e,duration,e->remaining);
   }
   begin_drag(e,e->prior_target,duration,tangent);
   if(!e->active_late)drag_profile(e,flat_following?1:profile);
  }
  e->hand=hand;
 }
 pthread_mutex_unlock(&e->lock);
}
/* Legacy source-only callers retain ordinary deadline joining. Application
 * input supplies measured source-to-enqueue age so a delayed feed can be
 * distinguished from a sparse, timely coordinate-change report. */
void deck_stream_motion(Engine *e,double displacement,double seconds,double velocity,double sigma,double half){
 stream_motion(e,displacement,seconds,velocity,sigma,half,0);
}
void deck_stream_motion_delivery(Engine *e,double displacement,double seconds,double velocity,double sigma,double half,double age){
 stream_motion(e,displacement,seconds,velocity,sigma,half,age);
}
void deck_stream_drag(Engine *e,double displacement,double seconds,double end_velocity){
 deck_stream_motion(e,displacement,seconds,end_velocity,0,0);
}
void deck_playback_history(Engine *e,int16_t *history){
 pthread_mutex_lock(&e->lock);
 for(int i=0;i<HIST;i++)for(int ch=0;ch<2;ch++)history[2*i+ch]=e->playback_history[((e->playback_hpos+i)%HIST)*2+ch];
 pthread_mutex_unlock(&e->lock);
}
static int status_lock(pthread_mutex_t *lock,int immediate){
 return (immediate?pthread_mutex_trylock(lock):pthread_mutex_lock(lock))==0;
}
static int deck_read_status(Engine *e,Status *s,int16_t *history,FileStatus *file,int immediate){
 if(!status_lock(&e->lock,immediate))return 0;
 *s=(Status){.live_requested_rate=e->live_edge.requested,.live_effective_rate=e->live_edge.effective,.live_guard_enabled=e->live_edge.enabled,.live_guard_active=e->live_edge.limited,.hand_follow_enabled=e->hand_follow_pending,.hand_follow_active=e->hand_follow,.scratch_prediction_offset=e->prediction.offset,.scratch_prediction_enabled=e->pending_scratch_prediction,.scratch_prediction_active=e->scratch_prediction,.interpolation_previous=0,.interpolation_active_previous=0,.platter_held=e->platter.held,.push_pressure=e->mechanics.push_pressure,.nudge_pressure=e->mechanics.nudge_pressure,.nudge_load=e->mechanics.nudge_load,.flat_holds=e->flat_holds,.motion_extensions=e->motion_extensions,.motion_added_frames=e->motion_added_frames,.motion_max_extension=e->motion_max_extension,.fader_live=e->fader_gains.live,.fader_vinyl=e->fader_gains.vinyl,.fader_lag=e->fader_lag,.fader_curve=e->fader_curve,.terminal_brakes=e->terminal_brakes,.touch_sigma=e->touch_sigma,.tracking_enabled=e->tracking,.tracking_active=e->tracking && e->held && e->tracker.count>0,.tracked_nodes=e->tracked_nodes,.tracking_replans=e->tracking_replans,.tracking_failures=e->tracking_failures,.trajectory_replans=e->trajectory_replans,.trajectory_resumes=e->trajectory_resumes,.phono_wet=e->phono_wet,.output_buffer_frames=(int)e->io_buffer[0],.output_period_frames=(int)e->io_period[0],.capture_buffer_frames=(int)e->io_buffer[1],.capture_period_frames=(int)e->io_period[1],.output_delay_frames=(int)e->io_delay[0],.capture_delay_frames=(int)e->io_delay[1],.output_avail_frames=(int)e->io_avail[0],.capture_avail_frames=(int)e->io_avail[1],.output_delay_valid=e->io_valid[0],.capture_delay_valid=e->io_valid[1],.output_latency_us=e->output_latency_us,.reduction_db=e->guard.ready?-20*log10(fmax(e->guard.gain,1e-12)):0,.limited=e->limited,.limiting=e->limit_hold>0,.clipped=e->clipped,.clipping=e->clip_hold>0,.live_lag_seconds=e->live_ready?fmax(0,((double)e->written-e->live_read)/RATE):0,.live_rate=e->live_rate,.mix=e->mix_current,.platter_rotation=e->platter_rotation,.position=e->position,.velocity=e->velocity,.seconds=fmin((double)e->written,e->capacity)/RATE,.rotation=e->rotation,.motor_velocity=e->motor_velocity,.capacity_seconds=e->capacity/(double)RATE,.lag_seconds=fmax(0,((double)record_end(e)-e->position)/RATE),.captured=e->written,.played=e->played,.xruns=e->xruns,.recording=e->recording,.playing=e->playing,.held=e->held,.boundary=e->boundary,.cue_valid=deck_cue_valid(e)};
 snprintf(s->error,256,"%s",e->error);
 if(file)file_status_locked(e,file);
 if(history)for(int i=0;i<HIST;i++)for(int ch=0;ch<2;ch++)history[2*i+ch]=e->history[((e->hpos+i)%HIST)*2+ch];
 pthread_mutex_unlock(&e->lock);
 return 1;
}
void deck_status(Engine *e,Status *s,int16_t *history){
 deck_read_status(e,s,history,NULL,0);
}
/* Keep playlist coordinates and turntable pose on the same audio block. */
int deck_frame_status(Engine *e,Status *s,FileStatus *file,int immediate){
 return deck_read_status(e,s,NULL,file,immediate);
}
void deck_source(Engine *e,const char *input){
 __atomic_store_n(&e->capture_stop,1,__ATOMIC_RELAXED);if(e->ct)pthread_join(e->capture,NULL);
 pthread_mutex_lock(&e->lock);snprintf(e->input,128,"%s",input);reset_capture_tempo(e);e->error[0]=0;pthread_mutex_unlock(&e->lock);
 __atomic_store_n(&e->capture_stop,0,__ATOMIC_RELAXED);e->ct=pthread_create(&e->capture,NULL,capture,e)==0;
}
/* Callers hold the engine lock and validate the retained range.
 * Each short stereo block crosses the ring boundary at most once. */
static void copy_live_block(const Engine *e,uint64_t start,float *out,int frames){
 size_t at=start%(uint64_t)e->capacity;
 size_t tail=(size_t)e->capacity-at;
 size_t first=(size_t)frames<tail?(size_t)frames:tail;
 memcpy(out,e->ring+at*2,first*2*sizeof(float));
 if(first<(size_t)frames)memcpy(out+first*2,e->ring,((size_t)frames-first)*2*sizeof(float));
}
/* Export a bounded recent window in short chunks so capture continues. Check
 * validity at every chunk; an overwritten source fails rather than mixing eras. */
uint64_t deck_snapshot_end(Engine *e){
 pthread_mutex_lock(&e->lock);uint64_t end=e->written;pthread_mutex_unlock(&e->lock);
 return end;
}
int deck_snapshot_at(Engine *e,int16_t *data,int maximum,uint64_t end){
 if(!data || maximum<1 || maximum>RATE*30)return -1;
 int count=maximum<e->capacity?maximum:e->capacity;
 if(end<(uint64_t)count)count=(int)end;
 uint64_t start=end-count;
 for(int offset=0;offset<count;){
  int block=count-offset>BLOCK?BLOCK:count-offset;
  float samples[BLOCK*2];
  pthread_mutex_lock(&e->lock);
  if(end>e->written || start+offset<oldest(e)){pthread_mutex_unlock(&e->lock);return -2;}
  copy_live_block(e,start+offset,samples,block);
  pthread_mutex_unlock(&e->lock);
  for(int i=0;i<block*2;i++)data[offset*2+i]=(int16_t)lrint(clamp(samples[i]*32768,-32768,32767));
  offset+=block;
 }
 return count;
}
int deck_snapshot(Engine *e,int16_t *data,int maximum){
 return deck_snapshot_at(e,data,maximum,deck_snapshot_end(e));
}

unsigned deck_status_size(void){return sizeof(Status);}
unsigned deck_diagnostic_frame_size(void){return sizeof(DiagnosticFrame);}
static int copy_diagnostics(Engine *e,DiagnosticFrame *data,uint64_t begin,int count){
 for(int offset=0;offset<count;){
  int n=count-offset>BLOCK?BLOCK:count-offset;pthread_mutex_lock(&e->lock);
  if(e->diagnostics_written-(begin+offset)>DIAGNOSTIC_STORAGE_FRAMES){pthread_mutex_unlock(&e->lock);return -2;}
  int index=(int)((begin+offset)%DIAGNOSTIC_STORAGE_FRAMES),first=n;
  if(first>DIAGNOSTIC_STORAGE_FRAMES-index)first=DIAGNOSTIC_STORAGE_FRAMES-index;
  memcpy(data+offset,e->diagnostics+index,(size_t)first*sizeof(*data));
  if(first<n)memcpy(data+offset+first,e->diagnostics,(size_t)(n-first)*sizeof(*data));
  pthread_mutex_unlock(&e->lock);offset+=n;
 }
 return count;
}
int deck_diagnostics_range(Engine *e,DiagnosticFrame *data,int maximum,uint64_t *first_frame){
 if(maximum<1 || maximum>DIAGNOSTIC_FRAMES || !e->diagnostics)return -1;
 pthread_mutex_lock(&e->lock);uint64_t end=e->diagnostics_written;
 int count=(int)fmin(end,(uint64_t)maximum);uint64_t begin=end-count;pthread_mutex_unlock(&e->lock);
 int copied=copy_diagnostics(e,data,begin,count);
 if(copied>=0 && first_frame)*first_frame=begin;
 return copied;
}
int deck_diagnostics(Engine *e,DiagnosticFrame *data,int maximum){
 return deck_diagnostics_range(e,data,maximum,NULL);
}
unsigned deck_transition_size(void){return sizeof(SourceTransition);}
/* Snapshot only records referenced by these immutable frames, including
 * nested outgoing tails. Missing/overwritten history is an error, never a
 * reason to silently omit transition samples from a waveform check. */
static int transition_reference(uint32_t token,uint32_t ids[SOURCE_TRANSITION_HISTORY]){
 if(!token)return 1;
 unsigned offset=token&127;uint32_t id=token>>7;
 if(!offset || offset>SOURCE_TRANSITION_FRAMES)return 0;
 unsigned slot=id%SOURCE_TRANSITION_HISTORY;
 if(ids[slot]!=UINT32_MAX && ids[slot]!=id)return 0;
 ids[slot]=id;return 1;
}
int deck_transition_snapshot(Engine *e,const DiagnosticFrame *data,int count,SourceTransition *out,int maximum){
 if(!data || !out || count<1 || count>DIAGNOSTIC_FRAMES || maximum<1 || maximum>SOURCE_TRANSITION_HISTORY)return -1;
 uint32_t ids[SOURCE_TRANSITION_HISTORY];int copied[SOURCE_TRANSITION_HISTORY]={0},total=0;
 for(int i=0;i<SOURCE_TRANSITION_HISTORY;i++)ids[i]=UINT32_MAX;
 for(int i=0;i<count;i++)if(!transition_reference(data[i].reserved,ids))return -2;
 for(;;){
  int slot=-1;
  for(int i=0;i<SOURCE_TRANSITION_HISTORY;i++)if(ids[i]!=UINT32_MAX && !copied[i]){slot=i;break;}
  if(slot<0)return total;
  if(total==maximum)return -2;
  pthread_mutex_lock(&e->lock);
  if(!e->transitions || !e->transitions[slot].id || (e->transitions[slot].id&SOURCE_TRANSITION_ID_MASK)!=ids[slot]){pthread_mutex_unlock(&e->lock);return -2;}
  out[total]=e->transitions[slot];pthread_mutex_unlock(&e->lock);copied[slot]=1;
  for(int i=0;i<SOURCE_TRANSITION_FRAMES;i++)if(!transition_reference(out[total].old[i].reserved,ids))return -2;
  total++;
 }
}

int deck_beat_features(Engine *e,int vinyl,float *out,int maximum){
 if(maximum<1 || maximum>BEAT_HISTORY)return -1;
 pthread_mutex_lock(&e->lock);BeatFeatures *b=vinyl?&e->vinyl_beats:&e->live_beats;
 int count=(int)fmin(b->ticks,(uint64_t)maximum);
 for(int i=0;i<count;i++)out[i]=b->onset[(b->ticks-count+i)%BEAT_HISTORY];
 pthread_mutex_unlock(&e->lock);return count;
}

/* Peak-preserving time zoom for both stereo scopes, sampled under one lock. */
void deck_scopes(Engine *e,int frames,int columns,int16_t *live,int16_t *vinyl){
 if(frames<2 || frames>HIST || columns<1 || columns>1024)return;
 pthread_mutex_lock(&e->lock);
 for(int stream=0;stream<2;stream++){
  const int16_t *history=stream?e->playback_history:e->history;
  int head=stream?e->playback_hpos:e->hpos;int16_t *out=stream?vinyl:live;
  for(int x=0;x<columns;x++)for(int ch=0;ch<2;ch++){
   int first=x*frames/columns,last=(x+1)*frames/columns;
   int low=32767,high=-32768;
   if(frames<columns){
    double position=x*(frames-1.0)/fmax(1,columns-1);int index=(int)position;
    int a=history[((head+HIST-frames+index)%HIST)*2+ch];
    int b=history[((head+HIST-frames+(index+1<frames?index+1:index))%HIST)*2+ch];
    low=high=(int)lrint(a+(b-a)*(position-index));
   }else for(int i=first;i<last;i++){
    int value=history[((head+HIST-frames+i)%HIST)*2+ch];
    if(value<low)low=value;
    if(value>high)high=value;
   }
   out[x*4+ch*2]=(int16_t)low;out[x*4+ch*2+1]=(int16_t)high;
  }
 }
 pthread_mutex_unlock(&e->lock);
}

/* Live input shows the latest recorded window; vinyl follows source
 * coordinates about its read head, not the outgoing scratch waveform.
 * Only the UI thread copies samples and reduces peaks. Input and display
 * may each request a caller-owned metadata snapshot under the deck lock. */
typedef struct {double oldest,written,live_head,vinyl_head,cue_position;uint64_t file_epoch;int cue_valid,file_mode;} WaveInfo;
unsigned deck_wave_info_size(void){return sizeof(WaveInfo);}
static void copy_wave_info(Engine *e,WaveInfo *info){
 *info=(WaveInfo){.oldest=oldest(e),.written=e->written,.live_head=e->written?e->written-1:0,.vinyl_head=e->position,
  .cue_position=e->cue,.file_epoch=e->files.epoch,.cue_valid=deck_cue_valid(e),.file_mode=e->file_mode};
}
/* Both input and display query cue state. Never write into a waveform
 * reader's scratch storage for a metadata-only request. */
void deck_wave_info(Engine *e,WaveInfo *info){
 pthread_mutex_lock(&e->lock);
 copy_wave_info(e,info);
 pthread_mutex_unlock(&e->lock);
}
/* UI-only reduction of the already locked/copied finite source snapshot.
 * Read each stereo sample once. ARM64 reduces two stereo frames per lane
 * group without dropping any sample, channel or transient. */
static void waveform_range(const float *samples,int first,int last,double *low,double *high){
 int i=first;
 low[0]=low[1]=1;high[0]=high[1]=-1;
#if defined(__aarch64__)
 float32x4_t minimum=vdupq_n_f32(1),maximum=vdupq_n_f32(-1);
 for(;i+1<last;i+=2){
  float32x4_t values=vld1q_f32(samples+i*2);
  minimum=vminnmq_f32(minimum,values);maximum=vmaxnmq_f32(maximum,values);
 }
 float32x2_t lows=vminnm_f32(vget_low_f32(minimum),vget_high_f32(minimum));
 float32x2_t highs=vmaxnm_f32(vget_low_f32(maximum),vget_high_f32(maximum));
 low[0]=vget_lane_f32(lows,0);low[1]=vget_lane_f32(lows,1);
 high[0]=vget_lane_f32(highs,0);high[1]=vget_lane_f32(highs,1);
#endif
 for(;i<last;i++)for(int ch=0;ch<2;ch++){
  double value=samples[i*2+ch];low[ch]=fmin(low[ch],value);high[ch]=fmax(high[ch],value);
 }
}
static void waveform_snapshot(Engine *e,int frames,int include_live,WaveInfo *info,double fractions[2]){
 for(int stream=0;stream<2;stream++)if(stream || include_live)memset(e->wave_snapshot[stream],0,(frames+2)*2*sizeof(float));
 double heads[2];
 pthread_mutex_lock(&e->lock);
 copy_wave_info(e,info);
 heads[0]=info->written-frames*.5;heads[1]=info->vinyl_head;
 for(int stream=0;stream<2;stream++){
  if(!stream && !include_live)continue;
  double start=heads[stream]-frames*.5;int64_t base=(int64_t)floor(start);
  fractions[stream]=start-base;
  uint64_t retained_first=stream?record_cached_first(e):oldest(e),retained_end=stream?record_cached_end(e):e->written;
  int capacity=stream?record_capacity(e):e->capacity;float *source=stream?record_raw(e):e->ring;
  int64_t first=base<(int64_t)retained_first?(int64_t)retained_first:base;
  int64_t last=base+frames+2;if(last>(int64_t)retained_end)last=(int64_t)retained_end;
  if(last>first){
   size_t index=(uint64_t)first%(uint64_t)capacity;
   size_t count=(size_t)(last-first),part=count<(size_t)capacity-index?count:(size_t)capacity-index;
   float *destination=e->wave_snapshot[stream]+(first-base)*2;
   memcpy(destination,source+index*2,part*2*sizeof(float));
   if(count>part)memcpy(destination+part*2,source,(count-part)*2*sizeof(float));
  }
 }
 pthread_mutex_unlock(&e->lock);
}
int deck_waveforms(Engine *e,int frames,int columns,int16_t *live,int16_t *vinyl,WaveInfo *info){
 if(frames<2 || frames>HIST || columns<1 || columns>1024)return 0;
 double fractions[2];waveform_snapshot(e,frames,live!=NULL,info,fractions);
 for(int stream=0;stream<2;stream++){
  if(!stream && !live)continue;
  int16_t *out=stream?vinyl:live;const float *samples=e->wave_snapshot[stream];
  for(int x=0;x<columns;x++){
   double position=fractions[stream]+x*frames/(double)columns;
   if(!stream && frames<columns)position=x*(frames-1.0)/fmax(1,columns-1);
   double low[2],high[2];
   if(frames<columns){
    int a=(int)position;double fraction=position-a;
    for(int ch=0;ch<2;ch++)low[ch]=high[ch]=samples[a*2+ch]+fraction*(samples[(a+1)*2+ch]-samples[a*2+ch]);
   }else{
    int first=(int)floor(position),last=(int)ceil(fractions[stream]+(x+1)*frames/(double)columns);
    if(last>frames+1)last=frames+1;
    waveform_range(samples,first,last,low,high);
   }
   for(int ch=0;ch<2;ch++){
    out[x*4+ch*2]=(int16_t)lrint(clamp(low[ch]*32768,-32768,32767));
    out[x*4+ch*2+1]=(int16_t)lrint(clamp(high[ch]*32768,-32768,32767));
   }
  }
 }
 return 1;
}

/* Exact four-column mono envelope used by the panel. Merge overlapping source
 * ranges before reduction; preserve both signs because int16 clipping is
 * asymmetric. Interpolated zoom still samples every original column. */
int deck_waveform_mono(Engine *e,int frames,int columns,int32_t *peaks,WaveInfo *info){
 if(!e || !peaks || !info || frames<2 || frames>HIST || columns<1 || columns>1024)return 0;
 double fractions[2];waveform_snapshot(e,frames,0,info,fractions);
 const float *samples=e->wave_snapshot[1];
 for(int first=0;first<columns;first+=4){
  int end=first+4<columns?first+4:columns;double low=1,high=-1;
  if(frames<columns){
   for(int x=first;x<end;x++){
    double position=fractions[1]+x*frames/(double)columns;int a=(int)position;double fraction=position-a;
    for(int ch=0;ch<2;ch++){
     double value=samples[a*2+ch]+fraction*(samples[(a+1)*2+ch]-samples[a*2+ch]);
     low=fmin(low,value);high=fmax(high,value);
    }
   }
  }else{
   int a=(int)floor(fractions[1]+first*frames/(double)columns);
   int last=(int)ceil(fractions[1]+end*frames/(double)columns);if(last>frames+1)last=frames+1;
#if defined(__aarch64__)
   float32x4_t minimum=vdupq_n_f32(1),maximum=vdupq_n_f32(-1);
   for(;a+1<last;a+=2){
    float32x4_t values=vld1q_f32(samples+a*2);
    minimum=vminnmq_f32(minimum,values);maximum=vmaxnmq_f32(maximum,values);
   }
   low=vminnmvq_f32(minimum);high=vmaxnmvq_f32(maximum);
#endif
   for(;a<last;a++)for(int ch=0;ch<2;ch++){
    double value=samples[a*2+ch];low=fmin(low,value);high=fmax(high,value);
   }
  }
  int lo=(int)lrint(clamp(low*32768,-32768,32767)),hi=(int)lrint(clamp(high*32768,-32768,32767));
  if(lo<0)lo=-lo;
  if(hi<0)hi=-hi;
  peaks[first/4]=lo>hi?lo:hi;
 }
 return 1;
}

#include "monitor_grid.h"

double deck_pcm_tempo(const float *samples,int frames,double *confidence){
 if(!confidence)return 0;
 *confidence=0;if(!samples || frames<1 || frames>RATE*16)return 0;
 BeatFeatures beats={0};
 for(int i=0;i<frames;i++){
  double left=samples[i*2],right=samples[i*2+1];
  if(!isfinite(left) || !isfinite(right))return 0;
  beat_sample(&beats,left,right);
 }
 float features[4][TEMPO_HISTORY];int count=(int)fmin(beats.ticks,TEMPO_HISTORY);
 for(int i=0;i<count;i++){
  int slot=(beats.ticks-count+i)%BEAT_HISTORY;features[0][i]=beats.onset[slot];
  for(int band=0;band<3;band++)features[band+1][i]=beats.bands[band][slot];
 }
 return tempo_multiband(features,count,confidence);
}
double deck_tempo(Engine *e,int vinyl,double *confidence){
 if(!confidence)return 0;
 float features[4][TEMPO_HISTORY];
 pthread_mutex_lock(&e->lock);BeatFeatures *b=vinyl?&e->vinyl_beats:&e->live_beats;
 int count=(int)fmin(b->ticks,TEMPO_HISTORY);
 for(int i=0;i<count;i++){
  int slot=(b->ticks-count+i)%BEAT_HISTORY;features[0][i]=b->onset[slot];
  for(int band=0;band<3;band++)features[band+1][i]=b->bands[band][slot];
 }
 pthread_mutex_unlock(&e->lock);
 return tempo_multiband(features,count,confidence);
}

#include "session_core.h"
#include "cue_output.h"
#include "session_io.h"

/* Background analyzer ABI: each handle has a single worker owner. */
void *deck_tempo_open(int whiten){
 SpectralTempo *s=malloc(sizeof(*s));if(s)spectral_init(s,whiten);return s;
}
void deck_tempo_close(SpectralTempo *s){if(s){free(s->pulse);free(s->model_pcm);free(s);}}
int deck_tempo_push(SpectralTempo *s,const float *pcm,int frames){return s && spectral_push(s,pcm,frames);}
/* Causal offline replay feeds decoded float chunks through the same LIVE
 * history as a capture. Reject corrupt chunks before advancing any hop. */
int deck_tempo_live_push(SpectralTempo *s,const float *pcm,int frames){
 if(!s || !pcm || frames<0 || frames>RATE*16 || !pcm_samples_finite(pcm,frames*2))return 0;
 if(!s->pulse && !(s->pulse=calloc(1,sizeof(*s->pulse))))return 0;
 return live_push(s,pcm,frames);
}
double deck_tempo_context(SpectralTempo *s){
 if(!s)return 0;
 uint64_t frames=s->pulse?s->ticks*BEAT_HOP+s->hop:s->frames;
 return fmin(16.,frames/48000.);
}
uint64_t deck_tempo_generation(SpectralTempo *s){return s?s->generation:0;}
int deck_tempo_direct_pulse(SpectralTempo *s){return s?s->direct_pulse:0;}
double deck_tempo_bass_support(SpectralTempo *s){return s?s->bass_support:0.;}
int deck_tempo_model_enable(SpectralTempo *s){
 if(!s)return 0;
 if(s->model_pcm)return 1;
 if(s->frames)return 0;
 s->model_pcm=malloc(48000*16*2*sizeof(float));return s->model_pcm!=NULL;
}
int deck_tempo_model_snapshot(SpectralTempo *s,float *out,int frames){
 if(!s || !s->model_pcm || !out || frames!=48000*16 || s->frames<(uint64_t)frames)return 0;
 /* The worker owns the ring. Copy its two contiguous regions in
  * chronological order rather than computing a modulus per frame. */
 size_t start=(size_t)(s->frames%(uint64_t)frames),tail=(size_t)frames-start;
 memcpy(out,s->model_pcm+2*start,2*tail*sizeof(float));
 if(start)memcpy(out+2*tail,s->model_pcm,2*start*sizeof(float));
 return frames;
}
int deck_tempo_discard(Engine *e,SpectralTempo *s,uint64_t *cursor){
 if(!e || !s || !cursor)return 0;
 pthread_mutex_lock(&e->lock);
 uint64_t end=e->written,epoch=e->tempo_epoch;
 pthread_mutex_unlock(&e->lock);
 spectral_reset(s);cursor[0]=end;cursor[1]=epoch;return 1;
}
int deck_tempo_result(SpectralTempo *s,double *rows,double *summary){
 if(!s || !rows || !summary)return 0;
 TempoResult result;summary[0]=spectral_result(s,&summary[1],&result);summary[2]=result.ambiguity;
 for(int i=0;i<result.count;i++){
  rows[3*i]=result.candidates[i].bpm;rows[3*i+1]=result.candidates[i].strength;rows[3*i+2]=result.candidates[i].sequence;
 }
 return result.count;
}
/* Incremental causal worker snapshot. Each short copy releases the engine
 * mutex before FFT work. Cursor also remembers the capture-source epoch. */
int deck_tempo_capture(Engine *e,SpectralTempo *s,uint64_t *cursor){
 if(!e || !s || !cursor)return 0;
 if(!s->pulse && !(s->pulse=calloc(1,sizeof(*s->pulse))))return 0;
 pthread_mutex_lock(&e->lock);
 uint64_t end=e->written,epoch=e->tempo_epoch;
 uint64_t first=oldest(e);if(first<epoch)first=epoch;
 if(end-first>RATE*16)first=end-RATE*16;
 pthread_mutex_unlock(&e->lock);
 if(cursor[1]!=epoch || cursor[0]<first || cursor[0]>end){spectral_reset(s);cursor[0]=first;cursor[1]=epoch;}
 while(cursor[0]<end){
  float pcm[BLOCK*2];int count=(int)fmin(BLOCK,end-cursor[0]);
  pthread_mutex_lock(&e->lock);
  uint64_t current_epoch=e->tempo_epoch;
  if(current_epoch!=epoch || cursor[0]<oldest(e)){pthread_mutex_unlock(&e->lock);spectral_reset(s);return 0;}
  copy_live_block(e,cursor[0],pcm,count);
  pthread_mutex_unlock(&e->lock);
  if(!live_push(s,pcm,count)){spectral_reset(s);return 0;}
  cursor[0]+=count;
 }
 return 1;
}
