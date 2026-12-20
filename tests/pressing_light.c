/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../app/pressing_light.h"
int main(void){
 uint32_t *map=malloc(248*248*4);DeckVertex *a=calloc(STYLE_VERTICES,sizeof(*a)),*b=calloc(STYLE_VERTICES,sizeof(*b));assert(map && a && b);
 assert(!style_surface(a,STYLE_VERTICES,0,0,1,1,150.8,0,0,0,0,0));
 for(int slot=0;slot<72;slot++){
  for(int y=0;y<248;y++)for(int x=0;x<248;x++){int value=40+(x*2+y+slot)%180;map[y*248+x]=0xff000000u|(value<<16)|((value/2)<<8)|value;}
  assert(style_prepare(slot,map,248));
 }
 DeckVertex *compact=calloc(STYLE_VERTICES,sizeof(*compact));int indices[STYLE_VERTICES];assert(compact);
 int cases=0;
 for(int theme=0;theme<18;theme++)for(int deck=0;deck<2;deck++)for(int ri=0;ri<3;ri++)for(int black=0;black<2;black++)for(int full=0;full<2;full++){
  double radius=reference_radii[ri];int n=style_surface(a,STYLE_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black);
  assert(n==(full?9246:3486));assert(n==style_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black));assert(!memcmp(a,b,n*sizeof(*a)));
  assert(n==style_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,-.713,theme,deck,full,black));
  for(int j=30;j<n;j++){assert(a[j].x==b[j].x && a[j].y==b[j].y);assert(a[j].r==b[j].r && a[j].g==b[j].g && a[j].b==b[j].b);assert(isfinite(b[j].u+b[j].v));}
  assert(n==style_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,.713+6.2831853071795864769,theme,deck,full,black));
  for(int j=30;j<n;j++)assert(fabs(a[j].u-b[j].u)<1e-5 && fabs(a[j].v-b[j].v)<1e-5);
  assert(n==deck_pressing_surface_vertices(b,STYLE_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black));
  DeckVertex base[222];
  if(theme<10)assert(deck_record_surface_vertices(base,222,512,300,1.3,1.1,radius,2048,255,255,255,1)==54);
  else assert(deck_reference_surface_vertices(base,222,512,300,1.3,1.1,radius,black)==222);
  for(int j=0;j<30;j++){if(theme>=10)base[j].u*=1.5f;base[j].v*=.5f;assert(!memcmp(b+j,base+j,sizeof(*b)));}
  for(int j=0;j<n;j++){assert(b[j].u>=0 && b[j].u<=1 && b[j].v>=0 && b[j].v<=1);}
  int unique=deck_pressing_surface_indexed(compact,STYLE_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black);
  assert(unique==(full?1655:680));assert(deck_pressing_surface_indices(indices,STYLE_VERTICES,full)==n);
  for(int j=0;j<n;j++){assert(indices[j]>=0 && indices[j]<unique);assert(!memcmp(b+j,compact+indices[j],sizeof(*b)));}
  cases++;
 }
 assert(!style_prepare(72,map,248));assert(!style_surface(a,STYLE_VERTICES,0,0,1,1,150.8,NAN,0,0,0,0));assert(!style_surface(a,STYLE_VERTICES,0,0,1,1,150.8,0,18,0,0,0));
 printf("PASS: %d retained-style/deck/size/black/quality cases; fixed light colors under forward/reverse texture travel, stopped determinism, wrap and exact indexed reconstruction. Cache %zu bytes.\n",cases,style_cache_bytes());free(compact);free(map);free(a);free(b);return 0;
}
