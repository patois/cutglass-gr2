/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../app/graphics.h"
int main(void){
 DeckVertex *v=calloc(11000,sizeof(*v));assert(v);
 assert(!deck_prepare_assembly_lamp(LAMP_SLOTS,-156,134));
 int cases=0;
 for(int slot=0;slot<LAMP_SLOTS;slot++){
  double lx=slot==34 || slot==35?-133:-150-slot%6*5,ly=slot==34 || slot==35?138:123+slot%7*4;
  assert(deck_prepare_assembly_lamp(slot,lx,ly));
  DeckVertex original[30+LAMP_RING_VERTICES];
  for(int size=0;size<3;size++){
   double radius=(double[]){87.3,125.4,150.8}[size],x=400.125-slot*6.75,y=300.625+slot;
   assert(deck_record_surface_vertices(original,1182,x,y,.8,1.2,radius,2048,255,255,255,1)==54);
   for(int i=0;i<30;i++)original[i].u*=2;
   assert(deck_append_lamp_reflection(original,1182,30,x,y,.8,1.2,slot)==1182);
   for(int i=30;i<1182;i++)original[i].u=original[i].v=2046.5f/2048;
   assert(!deck_shared_support(v,1181,x,y,.8,1.2,radius,slot));
   assert(deck_shared_support(v,1182,x,y,.8,1.2,radius,slot)==1182);
   assert(!memcmp(v,original,sizeof(original)));
  }
  for(int pixel=0;pixel<2;pixel++)for(int phase=0;phase<12;phase++){
   int n=deck_assembly_strobe_vertices(v,11000,400,300,.8,1.2,phase*.713,34,600,slot,pixel);assert(n==(pixel?768:5280));
   double xx=0,yy=0,total=0;
   for(int i=0;i<n;i+=6){
    double x=(v[i].x+v[i+1].x+v[i+2].x+v[i+5].x)*.25,y=(v[i].y+v[i+1].y+v[i+2].y+v[i+5].y)*.25;
    double wx=(x-400)/.8,wy=(y-300)/1.2,w=fmax(0,(double)v[i].r-v[i].g);w*=w;
    xx+=wx*w;yy+=wy*w;total+=w;
   }
   assert(total>0);double actual=atan2(yy,xx),expected=atan2(ly,lx);assert(fabs(actual-expected)<.08);cases++;
  }
  int count=deck_append_lamp_reflection(v,11000,54,400,300,.8,1.2,slot);assert(count==54+LAMP_RING_VERTICES);
  for(int i=54;i<count;i++){double r=hypot((v[i].x-400)/.8,(v[i].y-300)/1.2);assert(r>153.99 && r<166.01);assert(v[i].u>.999 && v[i].v>.999);assert(v[i].r==255 && v[i].g==(slot>=36?170:34) && v[i].b==(slot>=36?28:8));}
 }
 uint32_t *a=calloc(256*512,4),*b=calloc(256*512,4);assert(a && b);assert(deck_record_atlas(a,256,3.600001));assert(deck_neutral_record_atlas(b,256,3.600001));
 int changed=0;for(int y=0;y<256;y++)for(int x=0;x<256;x++){if(a[y*512+x]!=b[y*512+x])changed++;if(x>128 && y<128)assert(a[y*512+x]==b[y*512+x]);}assert(changed);
 printf("PASS: %d per-assembly moving-strobe cases; fixed source direction, pixel/metal, signed angles, single-batch rim-only reflection, neutral base without baked LED.\n",cases);free(v);free(a);free(b);return 0;
}
