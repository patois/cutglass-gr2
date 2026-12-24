/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Bounded stereo cue transport. Main audio never waits on the USB device.
 * Device configuration is explicit; the independent clock follows queue fill.
 */
#ifndef CUTGLASS_CUE_OUTPUT_H
#define CUTGLASS_CUE_OUTPUT_H
#define CUE_CAPACITY 4096
#define CUE_TARGET 384
#define CUE_COPY (BLOCK+FILTER_BASE_TAPS+8)
typedef struct {
 pthread_mutex_t lock;char device[128];unsigned generation,publication;int source,active,error,buffer,period,delay,valid,profile,scheduler_error;
 float ring[CUE_CAPACITY*2];uint64_t written,frames,xruns,drops,starves,start_after;
 double position,ratio,integral,filtered_error,gain,current_gain,fade;int primed;
} CueOutput;
typedef struct {
 uint64_t frames,xruns,drops,starves;double queued,ratio,gain;int active,error,buffer,period,delay,valid,profile,target,requested_us,block_frames,scheduler_error;
} CueStatus;
/* The main output snapshots this before rendering. Zero bypasses
 * the cue lock entirely when no device is selected. */
static unsigned cue_publication(const CueOutput *q){return __atomic_load_n(&q->publication,__ATOMIC_ACQUIRE);}
static int cue_target(const CueOutput *q){return q->profile?768:CUE_TARGET;}
static unsigned cue_latency_request(const CueOutput *q){return q->profile?12000U:4000U;}
static int cue_block_frames(const CueOutput *q){return q->profile?BLOCK:BLOCK/2;}
#endif
