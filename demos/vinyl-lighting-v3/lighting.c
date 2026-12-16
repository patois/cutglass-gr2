/* SPDX-License-Identifier: MIT
 * Option 3: gentle record-fixed compound curvature bend the SAME light.
 * No additional glare layer, geometry wobble, elapsed time or transport state. */
#include "../../app/pressing_light.h"
#define NORMAL_SIZE 256
static float uneven_normal[2][NORMAL_SIZE][NORMAL_SIZE][2];
static float uneven_gradient[4][3][STYLE_CORNERS][3][2];
static int uneven_ready[4],normal_ready;
static double uneven_sample(const uint32_t *map,double x,double y,int channel){
 double u=fmax(0,fmin(247,(.5+x/2.08)*248-.5)),v=fmax(0,fmin(247,(.5+y/2.08)*248-.5));
 int x0=(int)u,y0=(int)v,x1=x0<247?x0+1:x0,y1=y0<247?y0+1:y0,shift=16-channel*8;double fx=u-x0,fy=v-y0;
 return ((((map[y0*248+x0]>>shift)&255)*(1-fx)+((map[y0*248+x1]>>shift)&255)*fx)*(1-fy)+(((map[y1*248+x0]>>shift)&255)*(1-fx)+((map[y1*248+x1]>>shift)&255)*fx)*fy);
}
static void uneven_prepare_normals(void){
 /* A gentle compound bow, with a different axis and asymmetric curl on
  * each pressing. The centre remains seated; this changes normals only.
  * Effective height coefficients are art-directed, not a measured scan. */
 for(int deck=0;deck<2;deck++)for(int iy=0;iy<NORMAL_SIZE;iy++)for(int ix=0;ix<NORMAL_SIZE;ix++){
  double x=(ix+.5)*2.16/NORMAL_SIZE-1.08,y=(iy+.5)*2.16/NORMAL_SIZE-1.08;
  double axis=deck?-.63:.32,co=cos(axis),si=sin(axis),u=co*x+si*y,v=-si*x+co*y,du,dv;
  if(!deck){
   /* Blue: shallow cylindrical bow with a modest asymmetric outer curl. */
   du=2*.0048*u+3*.0014*u*u+.00065*v*v-2*.0004*u*v;
   dv=2*.0009*v+2*.00065*u*v-.0004*u*u;
  }else{
   /* Red: the opposite principal curvature, a different curl and soft twist. */
   du=2*.0012*u+2*.00085*u*v-.00075*v;
   dv=2*.0042*v-3*.0010*v*v+.00085*u*u-.00075*u;
  }
  uneven_normal[deck][iy][ix][0]=(float)(co*du-si*dv);
  uneven_normal[deck][iy][ix][1]=(float)(si*du+co*dv);
 }
 normal_ready=1;
}
int option3_prepare(int deck,int black,const uint32_t *map,int size){
 if(deck<0 || deck>1 || black<0 || black>1 || !map || size!=248)return 0;
 if(!normal_ready)uneven_prepare_normals();
 int slot=deck*2+black;if(!style_prepare(48+slot,map,size))return 0;
 double step=2.08*3/248.;
 for(int ri=0;ri<3;ri++)for(int index=0;index<STYLE_CORNERS;index++){
  double x=style_xy[ri][index][0]/reference_radii[ri],y=style_xy[ri][index][1]/reference_radii[ri];
  for(int c=0;c<3;c++){
   uneven_gradient[slot][ri][index][c][0]=(float)((uneven_sample(map,x+step,y,c)-uneven_sample(map,x-step,y,c))/(2*step));
   uneven_gradient[slot][ri][index][c][1]=(float)((uneven_sample(map,x,y+step,c)-uneven_sample(map,x,y-step,c))/(2*step));
  }
 }
 uneven_ready[slot]=1;return 1;
}
size_t option3_cache_bytes(void){return sizeof(uneven_normal)+sizeof(uneven_gradient)+sizeof(uneven_ready);}
int option3_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 if(theme!=12 || deck<0 || deck>1 || black<0 || black>1 || !uneven_ready[deck*2+black])return 0;
 int count=deck_pressing_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black);
 if(!count)return 0;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 if(ri==3)return 0;
 uint8_t colors[STYLE_CORNERS][3];double co=cos(angle),si=sin(angle);
 for(int index=0;index<STYLE_CORNERS;index++){
  double x=style_xy[ri][index][0]/radius,y=style_xy[ri][index][1]/radius;
  /* Sample a material-space slope and turn that normal with the real record. */
  double u=fmax(0,fmin(255,((x*co+y*si)/2.16+.5)*NORMAL_SIZE-.5)),v=fmax(0,fmin(255,((-x*si+y*co)/2.16+.5)*NORMAL_SIZE-.5));
  int x0=(int)u,y0=(int)v,x1=x0<255?x0+1:x0,y1=y0<255?y0+1:y0;double fx=u-x0,fy=v-y0,n[2];
  for(int c=0;c<2;c++)n[c]=(uneven_normal[deck][y0][x0][c]*(1-fx)+uneven_normal[deck][y0][x1][c]*fx)*(1-fy)+(uneven_normal[deck][y1][x0][c]*(1-fx)+uneven_normal[deck][y1][x1][c]*fx)*fy;
  double nx=co*n[0]-si*n[1],ny=si*n[0]+co*n[1];
  for(int c=0;c<3;c++){
   const float *g=uneven_gradient[deck*2+black][ri][index][c];
   double delta=fmax(-18,fmin(18,-5*(g[0]*nx+g[1]*ny)));
   colors[index][c]=(uint8_t)lround(fmax(0,fmin(255,style_light[48+deck*2+black][ri][index][c]+delta)));
  }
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
