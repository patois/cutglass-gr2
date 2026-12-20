/* SPDX-License-Identifier: MIT
 * The scalar curvature reference below retains the original MIT grant. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../demos/vinyl-lighting-v4/lighting.c"
#include "pressing_reference.h"
static int reference_curvature_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1 || !uneven_ready[(theme*2+deck)*2+black])return 0;
 int count=reference_pressing_surface(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black);
 if(!count || flat_reference || profile_params[theme*2+deck][0]==0)return count;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 if(ri==3)return 0;
 uint8_t colors[STYLE_CORNERS][3];double co=cos(angle),si=sin(angle);
 for(int index=0;index<STYLE_CORNERS;index++){
  int ring=index/(STYLE_SECTORS+1);
  /* PERFORMANCE never reads intermediate rings: retain every used sample,
   * including all four outer bands, without shading discarded corners. */
  if(!full && ring<STYLE_RINGS-4 && ring%4)continue;
  double x=style_xy[ri][index][0]/radius,y=style_xy[ri][index][1]/radius;
  /* Sample a material-space slope and turn that normal with the real record. */
  double u=fmax(0,fmin(255,((x*co+y*si)/2.16+.5)*NORMAL_SIZE-.5)),v=fmax(0,fmin(255,((-x*si+y*co)/2.16+.5)*NORMAL_SIZE-.5));
  int x0=(int)u,y0=(int)v,x1=x0<255?x0+1:x0,y1=y0<255?y0+1:y0;double fx=u-x0,fy=v-y0,shape[3];
  for(int c=0;c<3;c++)shape[c]=(uneven_shape[theme*2+deck][ri][y0][x0][c]*(1-fx)+uneven_shape[theme*2+deck][ri][y0][x1][c]*fx)*(1-fy)+(uneven_shape[theme*2+deck][ri][y1][x0][c]*(1-fx)+uneven_shape[theme*2+deck][ri][y1][x1][c]*fx)*fy;
  double gx=co*shape[1]-si*shape[2],gy=si*shape[1]+co*shape[2];
  double n[3]={-gx,-gy,1};unit(n);
  /* Geometric height/normal in mm, one point emitter and overhead view.
   * GGX response is evaluated for the curved and flat surfaces under that
   * SAME light. No slope gain, displaced painted map or second light. */
  const UnevenScene *scene=&uneven_scene[deck][ri][index];
  double light[3]={scene->lx,scene->ly,2200-shape[0]};unit(light);
  double half[3]={light[0],light[1],light[2]+1};unit(half);
  double nl=n[0]*light[0]+n[1]*light[1]+n[2]*light[2],nv=n[2],nh=n[0]*half[0]+n[1]*half[1]+n[2]*half[2];
  const double alpha2=.22*.22;
  double denom=nh*nh*(alpha2-1)+1;
  double gl=2*nl/(nl+sqrt(alpha2+(1-alpha2)*nl*nl)),gv=2*nv/(nv+sqrt(alpha2+(1-alpha2)*nv*nv));
  double spec_ratio=scene->denominator_squared/(denom*denom)*gl*gv/(scene->gl*nv);
  double response=.35*nl/scene->z+.65*spec_ratio;
  for(int c=0;c<3;c++)colors[index][c]=(uint8_t)lround(fmax(0,fmin(255,style_light[(theme*2+deck)*2+black][ri][index][c]*response)));
 }
 int at=30;const int order[6]={0,1,2,0,2,3};
 for(int ring=0;ring<STYLE_RINGS;){
  int step=full || ring>=STYLE_RINGS-4?1:4;
  for(int sector=0;sector<STYLE_SECTORS;sector++){
   int corners[4]={ring*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector+1,ring*(STYLE_SECTORS+1)+sector+1};
   for(int j=0;j<6;j++){
    const uint8_t *color=colors[corners[order[j]]];vertices[at].r=color[0];vertices[at].g=color[1];vertices[at++].b=color[2];
   }
  }
  ring+=step;
 }
 return count;
}

int main(void){
 uint32_t *map=malloc(248*248*4);DeckVertex *a=malloc(STYLE_VERTICES*sizeof(*a)),*b=malloc(STYLE_VERTICES*sizeof(*b));assert(map && a && b);
 for(int t=0;t<18;t++)for(int d=0;d<2;d++)for(int black=0;black<2;black++){
  for(int y=0;y<248;y++)for(int x=0;x<248;x++)map[y*248+x]=0xff000000u|((unsigned)(x*3+y+t*17+d*29)&255)<<16|((unsigned)(x+y*5+t*11)&255)<<8|((unsigned)(x*7+y*13+black*41)&255);
  assert(option4_prepare(t,d,black,map,248));
 }
 const double angles[]={0.,-0.,.001,-.001,.713,-1.426,1.5707963267948966,3.141592653589793,6.283185307179586,37*6.283185307179586+.19,-83.713};
 DeckVertex *compact=malloc(STYLE_VERTICES*sizeof(*compact));int indices[STYLE_VERTICES];assert(compact);
 int cases=0;
 for(int t=0;t<18;t++)for(int d=0;d<2;d++)for(int ri=0;ri<3;ri++)for(int black=0;black<2;black++)for(int full=0;full<2;full++)for(unsigned phase=0;phase<sizeof(angles)/sizeof(*angles);phase++){
  double radius=reference_radii[ri],angle=angles[phase];
  int n=reference_curvature_surface(a,STYLE_VERTICES,511.25,-37.5,.287,2.13,radius,angle,t,d,full,black);
  int m=option4_surface(b,STYLE_VERTICES,511.25,-37.5,.287,2.13,radius,angle,t,d,full,black);
  if(n!=m || memcmp(a,b,n*sizeof(*a))){fprintf(stderr,"Mismatch theme=%d deck=%d radius=%g full=%d black=%d angle=%.17g\n",t,d,radius,full,black,angle);return 1;}
  int unique=option4_surface_indexed(compact,STYLE_VERTICES,511.25,-37.5,.287,2.13,radius,angle,t,d,full,black);
  int indexed=deck_pressing_surface_indices(indices,STYLE_VERTICES,full);
  assert(unique==(full?1655:680) && indexed==n);
  for(int j=0;j<n;j++){
   assert(indices[j]>=0 && indices[j]<unique);
   if(memcmp(a+j,compact+indices[j],sizeof(*a))){fprintf(stderr,"Indexed mismatch case=%d vertex=%d\n",cases,j);return 1;}
  }
  cases++;
 }
 assert(!option4_surface(a,STYLE_VERTICES-1,0,0,1,1,150.8,0,0,0,1,0));
 assert(!option4_surface(a,STYLE_VERTICES,0,0,0,1,150.8,0,0,0,1,0));
 assert(!option4_surface(a,STYLE_VERTICES,0,0,1,1,150.8,NAN,0,0,1,0));
 printf("PASS: %d fused/indexed/scalar curvature cases retain every vertex byte\n",cases);
 assert(!deck_pressing_surface_indices(indices,3485,0));
 assert(!deck_pressing_surface_indices(indices,STYLE_VERTICES,2));
 free(compact);free(map);free(a);free(b);return 0;
}
