/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Contiguous retained window on an arbitrarily long file timeline. The caller
 * owns synchronization: allocate off the render thread, then publish under its
 * short engine lock. No file I/O, allocation or decoding occurs while storing
 * a bounded chunk. Epochs invalidate work from replaced playlists/seeks. */
#ifndef CUTGLASS_FILE_CACHE_H
#define CUTGLASS_FILE_CACHE_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <limits.h>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
typedef struct {
 float *raw,*groove;
 int capacity;
 uint64_t *track_starts,track_unit;int track_count;
 uint64_t epoch,total,first,end;
} FileCache;
static inline void file_cache_free(FileCache *c){free(c->raw);free(c->groove);free(c->track_starts);memset(c,0,sizeof(*c));}
static inline int file_cache_init(FileCache *c,int capacity){
 memset(c,0,sizeof(*c));
 if(capacity<1 || capacity>INT_MAX/2)return 0;
 c->raw=calloc((size_t)capacity*2,sizeof(float));c->groove=calloc((size_t)capacity*2,sizeof(float));
 if(!c->raw || !c->groove){file_cache_free(c);return 0;}
 c->capacity=capacity;return 1;
}
static inline int file_cache_reset(FileCache *c,uint64_t epoch,uint64_t total,uint64_t anchor){
 if(!c->capacity || !epoch || epoch<=c->epoch || !total || total>(UINT64_C(1)<<52) || anchor>total)return 0;
 c->epoch=epoch;c->total=total;c->first=c->end=anchor;return 1;
}
/* Configure immutable playlist boundaries on an unpublished worker-owned
 * cache. Adoption/queue swaps transfer this allocation with the audio cache. */
static inline int file_cache_layout(FileCache *c,const uint64_t *starts,int count,uint64_t unit){
 if(!starts || count<1 || !unit || unit>c->total || c->total%unit || starts[0])return 0;
 for(int i=0;i<count;i++)if(starts[i]>=unit || (i && starts[i]<=starts[i-1]))return 0;
 uint64_t *copy=malloc((size_t)count*sizeof(*copy));if(!copy)return 0;
 memcpy(copy,starts,(size_t)count*sizeof(*copy));free(c->track_starts);
 c->track_starts=copy;c->track_count=count;c->track_unit=unit;return 1;
}
static inline int file_cache_track(const FileCache *c,double position,double *lo,double *hi){
 if(!c->track_count || !c->track_unit || !isfinite(position) || position<0 || position>=(double)c->total)return 0;
 uint64_t cycle=(uint64_t)position/c->track_unit*c->track_unit;
 double phase=position-(double)cycle;int left=0,right=c->track_count;
 while(left+1<right){int middle=left+(right-left)/2;if(c->track_starts[middle]<=phase)left=middle;else right=middle;}
 *lo=(double)(cycle+c->track_starts[left]);
 *hi=(double)(cycle+(left+1<c->track_count?c->track_starts[left+1]:c->track_unit))-1;
 return 1;
}
static inline int file_cache_contains(const FileCache *c,uint64_t first,uint64_t count){
 return c->epoch && first>=c->first && first<=c->end && count<=c->end-first;
}
/* Inspect only worker-owned data. Remove the sign bit before reducing
 * the largest binary32 magnitude, so NaNs cannot disappear in a float max. */
static inline int file_samples_finite(const float *data,int samples){
 if(samples<0 || (!data && samples))return 0;
 int i=0;
#if defined(__aarch64__)
 uint32x4_t largest=vdupq_n_u32(0),second=largest;
 for(;i<=samples-8;i+=8){
  uint32x4_t a=vreinterpretq_u32_f32(vld1q_f32(data+i));
  uint32x4_t b=vreinterpretq_u32_f32(vld1q_f32(data+i+4));
  largest=vmaxq_u32(largest,vshlq_n_u32(a,1));
  second=vmaxq_u32(second,vshlq_n_u32(b,1));
 }
 largest=vmaxq_u32(largest,second);
 if(i<=samples-4){
  uint32x4_t bits=vreinterpretq_u32_f32(vld1q_f32(data+i));
  largest=vmaxq_u32(largest,vshlq_n_u32(bits,1));i+=4;
 }
 if(vmaxvq_u32(largest)>=UINT32_C(0xff000000))return 0;
#endif
 for(;i<samples;i++)if(!isfinite(data[i]))return 0;
 return 1;
}
static inline int file_block_finite(int frames,const float *raw,const float *groove){
 return frames>0 && frames<=INT_MAX/2 && raw && groove &&
        file_samples_finite(raw,frames*2) && file_samples_finite(groove,frames*2);
}
/* Buffers remain immutable from validation until this copy returns.
 * All checks of the active ring itself stay under the engine lock. */
static inline int file_cache_store_validated(FileCache *c,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *groove){
 if(epoch!=c->epoch || !epoch || frames<1 || frames>c->capacity || !raw || !groove || start>c->total || (uint64_t)frames>c->total-start)return 0;
 uint64_t end=start+(uint64_t)frames;
 if(start!=c->end && end!=c->first)return 0;
 size_t index=start%(uint64_t)c->capacity,part=(size_t)frames;
 if(part>(size_t)c->capacity-index)part=(size_t)c->capacity-index;
 memcpy(c->raw+index*2,raw,part*2*sizeof(float));memcpy(c->groove+index*2,groove,part*2*sizeof(float));
 if((size_t)frames>part){
  memcpy(c->raw,raw+part*2,((size_t)frames-part)*2*sizeof(float));
  memcpy(c->groove,groove+part*2,((size_t)frames-part)*2*sizeof(float));
 }
 if(start==c->end){
  c->end=end;
  if(c->end-c->first>(uint64_t)c->capacity)c->first=c->end-(uint64_t)c->capacity;
 }else{
  c->first=start;
  if(c->end-c->first>(uint64_t)c->capacity)c->end=c->first+(uint64_t)c->capacity;
 }
 return 1;
}
static inline int file_cache_store(FileCache *c,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *groove){
 return frames<=c->capacity && file_block_finite(frames,raw,groove) &&
        file_cache_store_validated(c,epoch,start,frames,raw,groove);
}
#endif
