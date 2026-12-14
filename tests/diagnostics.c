/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>

static DiagnosticFrame pattern(uint64_t sequence){
 DiagnosticFrame f={0};f.position=(double)sequence+.125;
 f.velocity=-3.25f+(sequence%7)*.125f;f.gain=.75f;
 f.raw_left=(sequence%1000)/1024.f;f.raw_right=-f.raw_left;
 f.left=(int16_t)(sequence%32768);f.right=(int16_t)-f.left;f.reserved=(uint32_t)sequence;
 return f;
}
static void advance(Engine *e,uint64_t end){
 while(e->diagnostics_written<end){
  int n=(int)fmin(BLOCK,end-e->diagnostics_written);
  for(int i=0;i<n;i++)e->rendered[i]=pattern(e->diagnostics_written+(uint64_t)i);
  output_diagnostics(e,0,n);
 }
}
static void check(DiagnosticFrame *data,uint64_t begin,int count){
 for(int i=0;i<count;i++){
  DiagnosticFrame expected=pattern(begin+(uint64_t)i);
  assert(memcmp(data+i,&expected,sizeof(expected))==0);
 }
}
int main(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);
 e->diagnostics=calloc(DIAGNOSTIC_STORAGE_FRAMES,sizeof(DiagnosticFrame));assert(e->diagnostics);
 DiagnosticFrame *data=calloc(DIAGNOSTIC_FRAMES,sizeof(*data));assert(data);
 uint64_t first=UINT64_MAX;
 assert(deck_diagnostics_range(e,data,DIAGNOSTIC_FRAMES,&first)==0 && first==0);
 assert(deck_diagnostics(e,data,0)==-1 && deck_diagnostics(e,data,DIAGNOSTIC_FRAMES+1)==-1);
 first=UINT64_MAX;assert(deck_diagnostics_range(e,data,0,&first)==-1 && first==UINT64_MAX);
 advance(e,137);assert(deck_diagnostics(e,data,DIAGNOSTIC_FRAMES)==137);check(data,0,137);
 uint64_t end=DIAGNOSTIC_STORAGE_FRAMES+17;
 advance(e,end);
 assert(deck_diagnostics(e,data,DIAGNOSTIC_FRAMES)==DIAGNOSTIC_FRAMES);
 uint64_t begin=end-DIAGNOSTIC_FRAMES;check(data,begin,DIAGNOSTIC_FRAMES);
 first=UINT64_MAX;assert(deck_diagnostics_range(e,data,DIAGNOSTIC_FRAMES,&first)==DIAGNOSTIC_FRAMES && first==begin);check(data,first,DIAGNOSTIC_FRAMES);
 // Freeze the requested range, then advance output before its first copied
 // block. Keep all four seconds, including the split at the storage seam.
 advance(e,end+(DIAGNOSTIC_STORAGE_FRAMES-DIAGNOSTIC_FRAMES)-1);
 assert(copy_diagnostics(e,data,begin,DIAGNOSTIC_FRAMES)==DIAGNOSTIC_FRAMES);
 check(data,begin,DIAGNOSTIC_FRAMES);
 // A genuinely lost oldest frame must be rejected, never mixed with newer PCM.
 advance(e,e->diagnostics_written+1);
 assert(copy_diagnostics(e,data,begin,DIAGNOSTIC_FRAMES)==DIAGNOSTIC_FRAMES);
 check(data,begin,DIAGNOSTIC_FRAMES);
 advance(e,e->diagnostics_written+1);memset(data,0xa5,sizeof(*data));
 assert(copy_diagnostics(e,data,begin,DIAGNOSTIC_FRAMES)==-2);
 unsigned char unchanged[sizeof(*data)];memset(unchanged,0xa5,sizeof(unchanged));
 assert(memcmp(data,unchanged,sizeof(unchanged))==0);
 assert(deck_diagnostics(e,data,DIAGNOSTIC_FRAMES)==DIAGNOSTIC_FRAMES);
 check(data,e->diagnostics_written-DIAGNOSTIC_FRAMES,DIAGNOSTIC_FRAMES);
 free(data);free(e->diagnostics);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: full four-second diagnostics with exact output-frame ranges, immutable selected range across output advance/wrap, exact PCM/tag bytes and genuine-overwrite rejection");
}
