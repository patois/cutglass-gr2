/* SPDX-License-Identifier: MIT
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
typedef struct {
 float *raw,*groove;
 int capacity;
 uint64_t epoch,total,first,end;
} FileCache;
static inline void file_cache_free(FileCache *c){free(c->raw);free(c->groove);memset(c,0,sizeof(*c));}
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
static inline int file_cache_contains(const FileCache *c,uint64_t first,uint64_t count){
 return c->epoch && first>=c->first && first<=c->end && count<=c->end-first;
}
static inline int file_cache_store(FileCache *c,uint64_t epoch,uint64_t start,int frames,const float *raw,const float *groove){
 if(epoch!=c->epoch || !epoch || frames<1 || frames>c->capacity || !raw || !groove || start>c->total || (uint64_t)frames>c->total-start)return 0;
 uint64_t end=start+(uint64_t)frames;
 if(start!=c->end && end!=c->first)return 0;
 // Validate before touching retained cells: a rejected job is transactional.
 for(int i=0;i<frames*2;i++)if(!isfinite(raw[i]) || !isfinite(groove[i]))return 0;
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
#endif
