/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <pthread.h>
#include <stdio.h>
#include "../app/file_cache.h"
#include "../app/resampler.h"
static void fill(float *raw,float *groove,int64_t start,int count){
 for(int i=0;i<count;i++)for(int ch=0;ch<2;ch++){
  raw[i*2+ch]=(float)(.25*sin((start+i)*(.021+ch*.013)));
  groove[i*2+ch]=raw[i*2+ch]*2;
 }
}
int main(void){
 FileCache c;assert(!file_cache_init(&c,0));assert(file_cache_init(&c,16));
 assert(file_cache_reset(&c,1,UINT64_C(10000000000),100));
 float raw[64],groove[64];fill(raw,groove,100,16);
 assert(file_cache_store(&c,1,100,16,raw,groove));
 fill(raw,groove,116,8);assert(file_cache_store(&c,1,116,8,raw,groove));
 assert(c.first==108 && c.end==124);assert(file_cache_contains(&c,108,16));assert(!file_cache_contains(&c,107,1));
 fill(raw,groove,100,8);assert(file_cache_store(&c,1,100,8,raw,groove));assert(c.first==100 && c.end==116);
 for(uint64_t i=c.first;i<c.end;i++)for(int ch=0;ch<2;ch++){
  float expected=(float)(.25*sin(i*(.021+ch*.013)));
  assert(c.raw[(i%16)*2+ch]==expected);assert(c.groove[(i%16)*2+ch]==expected*2);
 }
 float saved=c.raw[0];raw[0]=NAN;
 assert(!file_cache_store(&c,1,116,8,raw,groove));assert(c.raw[0]==saved && c.first==100 && c.end==116);
 assert(file_cache_reset(&c,2,UINT64_C(10000000000),UINT64_C(9999999992)));
 fill(raw,groove,9999999992LL,8);
 assert(!file_cache_store(&c,1,9999999992ULL,8,raw,groove));
 assert(file_cache_store(&c,2,9999999992ULL,8,raw,groove));
 assert(!file_cache_store(&c,2,10000000000ULL,1,raw,groove));
 assert(!file_cache_reset(&c,1,1000,0));assert(!file_cache_reset(&c,3,UINT64_MAX,0));file_cache_free(&c);
 // The actual signed-rate interpolator must read the same chronological
 // samples across a cache wrap as from an independent contiguous reference.
 assert(filters_prepare());assert(file_cache_init(&c,32768));assert(file_cache_reset(&c,1,131072,20000));
 float *reference=calloc(131072*2,sizeof(float)),*encoded=calloc(131072*2,sizeof(float));assert(reference && encoded);
 fill(reference,encoded,0,131072);
 assert(file_cache_store(&c,1,20000,32768,reference+40000,encoded+40000));
 assert(file_cache_store(&c,1,52768,8192,reference+105536,encoded+105536));
 double speeds[]={.1,-.1,1,-1,3.7,-3.7,64,-64},worst=0;
 for(int speed=0;speed<8;speed++)for(int i=0;i<32;i++){
  double position=35000+i*317.137;float a[2],b[2];
  filter_stereo(c.raw,c.capacity,c.first,c.end-1,position,speeds[speed],a);
  filter_stereo(reference,131072,c.first,c.end-1,position,speeds[speed],b);
  for(int ch=0;ch<2;ch++){double error=fabs(a[ch]-b[ch]);if(error>worst)worst=error;assert(error<2e-6);}
 }
 free(reference);free(encoded);file_cache_free(&c);
 printf("PASS: bounded file retention, two-way eviction, stale epochs, transactional rejection, 10-billion-frame timeline, signed cache-wrap convolution error %.9g\n",worst);
}
