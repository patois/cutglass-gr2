/* SPDX-License-Identifier: MIT
 * Bounded stereo cue transport. Main audio never waits on the USB device.
 * Device configuration is explicit; the independent clock follows queue fill.
 */
#ifndef CUTGLASS_CUE_OUTPUT_H
#define CUTGLASS_CUE_OUTPUT_H
#define CUE_CAPACITY 4096
#define CUE_TARGET 768
#define CUE_COPY (BLOCK+FILTER_BASE_TAPS+8)
typedef struct {
 pthread_mutex_t lock;char device[128];unsigned generation;int source,active,error,buffer,period,delay,valid;
 float ring[CUE_CAPACITY*2];uint64_t written,frames,xruns,drops,starves,start_after;
 double position,ratio,integral,gain,current_gain,fade;int primed;
} CueOutput;
typedef struct {
 uint64_t frames,xruns,drops,starves;double queued,ratio,gain;int active,error,buffer,period,delay,valid;
} CueStatus;
#endif
