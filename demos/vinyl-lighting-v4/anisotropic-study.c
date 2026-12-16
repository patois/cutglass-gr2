/* SPDX-License-Identifier: MIT; isolated study, not the current device renderer.
 * Retained empirical groove response, reoriented by the physical half vector.
 * This is a material-response approximation, not a measured PVC BRDF. */
#include "lighting.c"
static double study_peaks[36];static int study_normals_ready;
static double study_angular(int identity,double a){
 const double *p=profile_params[identity];
 double edge=.5+.5*cos(a-p[1]),opposite=.5+.5*cos(2*a-p[2]);
 double mix=.12+.08*(identity%4);
 return (1-mix)*edge*edge+mix*opposite*opposite;
}
double option3_study_height(int theme,int deck,double radius,double x,double y){
 int identity=theme*2+deck;if(identity<0 || identity>=36 || radius<=50)return 0;
 const double *p=profile_params[identity];double r=hypot(x,y),t=fmax(0,fmin(1,(r-50)/(radius-50)));
 double smooth=t*t*t*(10+t*(-15+6*t));
 double radial=(1-p[8])*smooth+p[8]*smooth*smooth;
 return p[0]*(radius/150.8)*radial*study_angular(identity,atan2(y,x))/study_peaks[identity];
}
int option3_study_prepare(int theme,int deck,int black,const uint32_t *map,int size){
 int result=option4_prepare(theme,deck,black,map,size);if(!result || study_normals_ready)return result;
 for(int id=0;id<36;id++)for(int a=0;a<7200;a++)study_peaks[id]=fmax(study_peaks[id],study_angular(id,a*6.283185307179586/7200));
 for(int id=0;id<36;id++)for(int ri=0;ri<3;ri++)for(int iy=0;iy<NORMAL_SIZE;iy++)for(int ix=0;ix<NORMAL_SIZE;ix++){
  double radius=reference_radii[ri],x=((ix+.5)*2.16/NORMAL_SIZE-1.08)*radius,y=((iy+.5)*2.16/NORMAL_SIZE-1.08)*radius,step=.01;
  float *p=uneven_shape[id][ri][iy][ix];p[0]=(float)option3_study_height(id/2,id%2,radius,x,y);
  p[1]=(float)((option3_study_height(id/2,id%2,radius,x+step,y)-option3_study_height(id/2,id%2,radius,x-step,y))/(2*step));
  p[2]=(float)((option3_study_height(id/2,id%2,radius,x,y+step)-option3_study_height(id/2,id%2,radius,x,y-step))/(2*step));
 }
 study_normals_ready=1;return result;
}
static void study_field(int slot,int ri,double distance,double angle,double *rgb){
 double ring=fmax(0,fmin(STYLE_RINGS,(distance-3.6)/(reference_radii[ri]+3-3.6)*STYLE_RINGS));
 double sector=fmod(angle/6.2831853071795864769,1.);if(sector<0)sector+=1;sector*=STYLE_SECTORS;
 int r0=(int)ring,r1=r0<STYLE_RINGS?r0+1:r0,s0=(int)sector,s1=s0+1;
 double fr=ring-r0,fs=sector-s0;
 for(int c=0;c<3;c++)rgb[c]=(style_light[slot][ri][r0*(STYLE_SECTORS+1)+s0][c]*(1-fs)+style_light[slot][ri][r0*(STYLE_SECTORS+1)+s1][c]*fs)*(1-fr)+(style_light[slot][ri][r1*(STYLE_SECTORS+1)+s0][c]*(1-fs)+style_light[slot][ri][r1*(STYLE_SECTORS+1)+s1][c]*fs)*fr;
}
int option3_groove_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1 || !uneven_ready[(theme*2+deck)*2+black])return 0;
 int count=deck_pressing_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black);
 if(!count || flat_reference || profile_params[theme*2+deck][0]==0)return count;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 if(ri==3)return 0;
 uint8_t colors[STYLE_CORNERS][3];double co=cos(angle),si=sin(angle);
 for(int index=0;index<STYLE_CORNERS;index++){
  double px=style_xy[ri][index][0],py=style_xy[ri][index][1],x=px/radius,y=py/radius;
  double u=fmax(0,fmin(255,((x*co+y*si)/2.16+.5)*NORMAL_SIZE-.5)),v=fmax(0,fmin(255,((-x*si+y*co)/2.16+.5)*NORMAL_SIZE-.5));
  int x0=(int)u,y0=(int)v,x1=x0<255?x0+1:x0,y1=y0<255?y0+1:y0;double fx=u-x0,fy=v-y0,shape[3];
  for(int c=0;c<3;c++)shape[c]=(uneven_shape[theme*2+deck][ri][y0][x0][c]*(1-fx)+uneven_shape[theme*2+deck][ri][y0][x1][c]*fx)*(1-fy)+(uneven_shape[theme*2+deck][ri][y1][x0][c]*(1-fx)+uneven_shape[theme*2+deck][ri][y1][x1][c]*fx)*fy;
  double gx=co*shape[1]-si*shape[2],gy=si*shape[1]+co*shape[2],n[3]={-gx,-gy,1};unit(n);
  double light[3]={-220-(deck?250:-250)-px,-1800-py,2200-shape[0]};unit(light);
  double half[3]={light[0],light[1],light[2]+1};unit(half);
  /* Rotate the actual half vector into the curved tangent plane using the
   * shortest rotation n -> z. This redirects the SAME empirical reflection
   * field instead of adding another lobe or exaggerating the normal. */
  double ax=n[1],ay=-n[0],k=1/(1+n[2]);
  double hx=half[0]+ay*half[2]+ay*(ax*half[1]-ay*half[0])*k;
  double hy=half[1]-ax*half[2]-ax*(ax*half[1]-ay*half[0])*k;
  double delta=atan2(hy,hx)-atan2(half[1],half[0]);
  double rgb[3];study_field((theme*2+deck)*2+black,ri,hypot(px,py),atan2(py,px)-delta,rgb);
  for(int c=0;c<3;c++)colors[index][c]=(uint8_t)lround(fmax(0,fmin(255,rgb[c])));
 }
 int at=30;const int order[6]={0,1,2,0,2,3};
 for(int ring=0;ring<STYLE_RINGS;){int step=full || ring>=STYLE_RINGS-4?1:4;
  for(int sector=0;sector<STYLE_SECTORS;sector++){
   int corners[4]={ring*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector+1,ring*(STYLE_SECTORS+1)+sector+1};
   for(int j=0;j<6;j++){const uint8_t *color=colors[corners[order[j]]];vertices[at].r=color[0];vertices[at].g=color[1];vertices[at++].b=color[2];}
  }ring+=step;
 }return count;
}
