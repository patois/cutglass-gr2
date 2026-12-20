/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "../app/vinyl_material.h"
int main(void){
 for(int n=248;n<=352;n+=104){
  uint32_t *p=malloc((size_t)n*n*4);assert(p && deck_pvc_albedo(p,n));
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){
   double r=hypot((x+.5)*2.08/n-1.04,(y+.5)*2.08/n-1.04);
   unsigned a=p[y*n+x]>>24;
   /* Every interior pixel is solid; every exterior pixel is transparent.
    * Reflection and 90-degree rotation preserve all material/coverage bytes. */
   if(r<1-1.04/n)assert(a==255);
   if(r>1+1.04/n)assert(a==0);
   assert(p[y*n+x]==p[x*n+y]);
   assert(p[y*n+x]==p[y*n+n-1-x]);
   assert(p[y*n+x]==p[(n-1-y)*n+x]);
  }
  for(int d=0;d<2;d++)for(int c=0;c<256;c+=51){
   assert(deck_pvc_light(p,n,d,c,255-c,51));
   for(int i=0;i<n*n;i++)assert((p[i]>>24)==255);
  }
  free(p);
 }
 uint32_t p;assert(!deck_pvc_albedo(NULL,352));assert(!deck_pvc_albedo(&p,0));
 assert(!deck_pvc_light(NULL,248,0,0,0,0));assert(!deck_pvc_light(&p,1025,0,0,0,0));
 assert(!deck_pvc_light(&p,248,2,0,0,0));assert(!deck_pvc_light(&p,248,0,-1,0,0));
 puts("PASS circular PVC coverage, symmetry, complete interiors and light preparation");
}
