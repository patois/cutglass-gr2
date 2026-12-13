/* SPDX-License-Identifier: MIT
 * Compute-only startup artwork probe; opens no display, audio or input devices.
 * CPU time covers generation only, excluding hashing, SDL upload and Python.
 * Pixel hashes compare revisions on the same compiler/platform, not libm ABIs. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "../app/graphics.h"
static double artwork_cpu_seconds(void){
 struct timespec t;if(clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t)){perror("CPU clock");exit(2);}
 return t.tv_sec+t.tv_nsec/1e9;
}
static int artwork_option(const char *text,int limit,int *value){
 char *end=NULL;errno=0;long parsed=strtol(text,&end,10);
 if(errno || end==text || *end || parsed<1 || parsed>limit)return 0;
 *value=(int)parsed;return 1;
}
static uint64_t artwork_hash(const uint32_t *pixels,size_t count){
 uint64_t hash=1469598103934665603ULL;
 for(size_t i=0;i<count;i++){hash^=pixels[i];hash*=1099511628211ULL;}
 return hash;
}
int main(int argc,char **argv){
 int runs=3,size=2048;
 for(int i=1;i<argc;i++){
  if(!strcmp(argv[i],"--runs") && i+1<argc){if(!artwork_option(argv[++i],100,&runs))return 2;}
  else if(!strcmp(argv[i],"--size") && i+1<argc){if(!artwork_option(argv[++i],2048,&size))return 2;}
  else{fprintf(stderr,"Usage: %s [--runs 1..100] [--size 1..2048]\n",argv[0]);return 2;}
 }
 size_t count=(size_t)size*size*2,metal_count=1024*600;
 uint32_t *pixels=malloc((count>metal_count?count:metal_count)*sizeof(*pixels));if(!pixels)return 2;
 for(int kind=0;kind<4;kind++){
  double radius=(double[]){0,87.3,125.4,150.8}[kind],total=0,minimum=INFINITY,maximum=0;
  uint64_t expected=0;
  for(int n=0;n<runs;n++){
   double start=artwork_cpu_seconds();
   if(!kind)deck_metal(pixels,1024,600);
   else if(!deck_record_atlas(pixels,size,radius)){free(pixels);return 2;}
   double elapsed=artwork_cpu_seconds()-start;total+=elapsed;
   minimum=fmin(minimum,elapsed);maximum=fmax(maximum,elapsed);
   uint64_t hash=artwork_hash(pixels,kind?count:metal_count);
   if(n && hash!=expected){fprintf(stderr,"Artwork changed between runs\n");free(pixels);return 1;}
   expected=hash;
  }
  printf("%s radius %.1f size %d runs %d: CPU mean %.6f s min %.6f s max %.6f s pixels %016llx\n",
   kind?"ATLAS":"METAL",radius,kind?size:1024,runs,total/runs,minimum,maximum,(unsigned long long)expected);
 }
 free(pixels);return 0;
}
