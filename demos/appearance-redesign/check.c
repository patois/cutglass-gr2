/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "lighting.c"
int main(void){
 DeckVertex *a=calloc(DESIGN_VERTICES,sizeof(*a)),*b=calloc(DESIGN_VERTICES,sizeof(*b)),*c=calloc(DESIGN_VERTICES,sizeof(*c));
 assert(a && b && c);assert(!design_surface(a,DESIGN_VERTICES,0,0,1,1,150.8,0,0,0,0,0));assert(design_prepare());
 int cases=0;
 for(int theme=0;theme<18;theme++)for(int deck=0;deck<2;deck++)for(int ri=0;ri<3;ri++)for(int black=0;black<2;black++)for(int full=0;full<2;full++){
  double radius=reference_radii[ri];
  int count=design_surface(a,DESIGN_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black);
  assert(count==(full?13854:5214));
  assert(count==design_surface(b,DESIGN_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,full,black));
  assert(!memcmp(a,b,(size_t)count*sizeof(*a))); /* Stopped is bit-identical. */
  assert(count==design_surface(b,DESIGN_VERTICES,512,300,1.3,1.1,radius,.713+DESIGN_TAU,theme,deck,full,black));
  for(int j=0;j<count;j++){
   assert(fabs(a[j].x-b[j].x)<1e-4 && fabs(a[j].y-b[j].y)<1e-4);
   assert(fabs(a[j].u-b[j].u)<1e-5 && fabs(a[j].v-b[j].v)<1e-5);
   assert(abs(a[j].r-b[j].r)<=1);
   assert(isfinite(a[j].x+a[j].y+a[j].u+a[j].v));
   assert(a[j].u>=0 && a[j].u<=1 && a[j].v>=0 && a[j].v<=1);
  }
  /* Signed motion is texture rotation, never the light's position. */
  assert(count==design_surface(b,DESIGN_VERTICES,512,300,1.3,1.1,radius,-.713,theme,deck,full,black));
  for(int j=30;j<count;j++){
   assert(a[j].x==b[j].x && a[j].y==b[j].y);
   if(!full)assert(a[j].r==b[j].r && a[j].g==b[j].g && a[j].b==b[j].b);
   else assert(abs(a[j].r-b[j].r)<=4);
  }
  /* FULL cannot introduce a separate lobe. Compare common corner samples. */
  int nf=design_surface(c,DESIGN_VERTICES,512,300,1.3,1.1,radius,.713,theme,deck,1,black);
  assert(nf==13854);
  if(!full)for(int j=30;j<count;j++){
   int found=0;
   for(int k=30;k<nf;k++)if(a[j].x==c[k].x && a[j].y==c[k].y){assert(abs(a[j].r-c[k].r)<=2);found=1;break;}
   assert(found);
  }
  cases++;
 }
 assert(!design_surface(a,DESIGN_VERTICES-1,0,0,1,1,150.8,0,0,0,0,0));
 assert(!design_surface(a,DESIGN_VERTICES,0,0,1,1,150.8,NAN,0,0,0,0));
 assert(!design_surface(a,DESIGN_VERTICES,0,0,1,1,150.8,0,18,0,0,0));
 assert(!design_surface(a,DESIGN_VERTICES,0,0,1,1,150.8,0,0,2,0,0));
 assert(!design_surface(a,DESIGN_VERTICES,0,0,1,1,99,0,0,0,0,0));
 int n=design_surface(a,DESIGN_VERTICES,0,0,1,1,150.8,0,0,0,0,0);
 assert(n==design_surface(b,DESIGN_VERTICES,0,0,1,1,150.8,0,0,1,0,0));
 int distinct=0;for(int j=30;j<n;j++)if(a[j].r!=b[j].r)distinct++;assert(distinct>n/3);
 printf("PASS: %d material/deck/size/black/quality cases; stopped determinism, angle periodicity, signed texture motion, bounded same-light FULL response, paired source direction and invalid inputs.\n",cases);
 free(a);free(b);free(c);return 0;
}
