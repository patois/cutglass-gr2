/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "lighting.c"
int main(void){
 uint32_t *map=malloc(248*248*4);DeckVertex *a=calloc(STYLE_VERTICES,sizeof(*a)),*b=calloc(STYLE_VERTICES,sizeof(*b));assert(map && a && b);
 for(int t=0;t<18;t++)for(int d=0;d<2;d++)for(int black=0;black<2;black++){
  for(int y=0;y<248;y++)for(int x=0;x<248;x++){unsigned v=60+(x+y+t*3+d)%180;map[y*248+x]=0xff000000u|v<<16|v<<8|v;}
  assert(option4_prepare(t,d,black,map,248));
 }
 int cases=0;
 /* Import into cleared storage, preserving the original float bits exactly. */
 size_t bytes=option4_normals_size();void *normals=malloc(bytes);assert(normals);
 assert(option4_normals_export(normals,bytes));
 memset(uneven_shape,0,sizeof(uneven_shape));normal_ready=0;
 assert(!option4_normals_import(NULL,bytes));assert(!normal_ready);
 assert(!option4_normals_import(normals,bytes-1));assert(!normal_ready);
 assert(option4_normals_import(normals,bytes));assert(normal_ready);
 assert(!memcmp(normals,uneven_shape,bytes));free(normals);
 for(int t=0;t<18;t++)for(int d=0;d<2;d++)for(int ri=0;ri<3;ri++)for(int black=0;black<2;black++)for(int full=0;full<2;full++)for(int phase=0;phase<5;phase++){
  double radius=reference_radii[ri],angle=phase*.713;
  int n=option4_surface(a,STYLE_VERTICES,512,300,1.3,1.1,radius,angle,t,d,full,black);assert(n==(full?9246:3486));
  assert(n==option4_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,angle,t,d,full,black));assert(!memcmp(a,b,n*sizeof(*a)));
  assert(n==option4_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,-angle,t,d,full,black));
  assert(n==option4_surface(b,STYLE_VERTICES,512,300,1.3,1.1,radius,angle,t,d,full,black));assert(!memcmp(a,b,n*sizeof(*a)));
  option4_flat(1);assert(n==option4_surface(a,STYLE_VERTICES,512,300,1.3,1.1,radius,angle,t,d,full,black));
  assert(n==deck_pressing_surface_vertices(b,STYLE_VERTICES,512,300,1.3,1.1,radius,angle,t,d,full,black));assert(!memcmp(a,b,n*sizeof(*a)));option4_flat(0);
  for(int r=0;r<=24;r++)for(int theta=0;theta<64;theta++){
   double distance=radius*r/24,an=theta*6.2831853071795864769/64,z=option4_height(t,d,radius,distance*cos(an),distance*sin(an));assert(z>=0 && z<=1.00001);
  }
  cases++;
 }
 printf("PASS: %d option 3 native theme/deck/size/black/quality/angle cases, stopped/reverse return, exact flat and bounded physical heights. Shape arrays %zu bytes.\n",cases,option4_cache_bytes());free(map);free(a);free(b);return 0;
}
