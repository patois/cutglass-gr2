/* SPDX-License-Identifier: MIT
 * Option 3 all-theme preview: gentle record-fixed compound curvature bend the SAME light.
 * No additional glare layer, geometry wobble, elapsed time or transport state. */
#include "../../app/pressing_light.h"
#include "profiles.h"
#include <string.h>
#define NORMAL_SIZE 256
static float uneven_shape[36][3][NORMAL_SIZE][NORMAL_SIZE][3];
static int uneven_ready[72],normal_ready,flat_reference;
/* Fixed emitter/view terms depend only on deck, radius and mesh corner. */
typedef struct {double lx,ly,z,denominator_squared,gl;} UnevenScene;
static UnevenScene uneven_scene[2][3][STYLE_CORNERS];
static int uneven_scene_ready;
static void uneven_prepare_scene(void);
void option4_flat(int flat){flat_reference=flat!=0;}
double option4_height(int theme,int deck,double radius,double x,double y){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || radius<=50)return 0;
 const double *p=profile_params[theme*2+deck];
 double r=hypot(x,y),t=fmax(0,fmin(1,(r-50)/(radius-50)));
 double smooth=t*t*t*(10+t*(-15+6*t)),a=atan2(y,x);
 double radial=(1-p[8])*smooth+p[8]*smooth*smooth;
 double profile=(1+p[4]*cos(a-p[1])+p[5]*cos(2*a-p[2])+p[6]*sin(3*a-p[3]))/p[7];
 return p[0]*(radius/150.8)*radial*profile;
}
static void uneven_prepare_normals(void){
 for(int identity=0;identity<36;identity++)for(int ri=0;ri<3;ri++)for(int iy=0;iy<NORMAL_SIZE;iy++)for(int ix=0;ix<NORMAL_SIZE;ix++){
  double radius=reference_radii[ri],x=((ix+.5)*2.16/NORMAL_SIZE-1.08)*radius,y=((iy+.5)*2.16/NORMAL_SIZE-1.08)*radius,step=.01;
  float *p=uneven_shape[identity][ri][iy][ix];p[0]=(float)option4_height(identity/2,identity%2,radius,x,y);
  p[1]=(float)((option4_height(identity/2,identity%2,radius,x+step,y)-option4_height(identity/2,identity%2,radius,x-step,y))/(2*step));
  p[2]=(float)((option4_height(identity/2,identity%2,radius,x,y+step)-option4_height(identity/2,identity%2,radius,x,y-step))/(2*step));
 }
 normal_ready=1;
}
/* Exact native-builder float arrays, owned by this library after import.
 * No pointers, padding, process state or audio state are serialized. */
size_t option4_normals_size(void){return sizeof(uneven_shape);}
int option4_normals_export(void *output,size_t size){
 if(!output || size!=sizeof(uneven_shape) || !normal_ready)return 0;
 memcpy(output,uneven_shape,size);return 1;
}
int option4_normals_import(const void *input,size_t size){
 if(!input || size!=sizeof(uneven_shape) || sizeof(float)!=4)return 0;
 memcpy(uneven_shape,input,size);normal_ready=1;return 1;
}
int option4_prepare(int theme,int deck,int black,const uint32_t *map,int size){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1 || !map || size!=248)return 0;
 if(!normal_ready)uneven_prepare_normals();
 int slot=(theme*2+deck)*2+black;
 if(!style_prepare(slot,map,size))return 0;
 if(!uneven_scene_ready)uneven_prepare_scene();
 uneven_ready[slot]=1;return 1;
}
size_t option4_cache_bytes(void){return sizeof(uneven_shape)+sizeof(uneven_ready)+sizeof(uneven_scene)+sizeof(uneven_scene_ready);}
static void unit(double *v){double length=sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);for(int i=0;i<3;i++)v[i]/=length;}
static void uneven_prepare_scene(void){
 for(int deck=0;deck<2;deck++)for(int ri=0;ri<3;ri++)for(int index=0;index<STYLE_CORNERS;index++){
  double radius=reference_radii[ri],x=style_xy[ri][index][0]/radius,y=style_xy[ri][index][1]/radius;
  UnevenScene *scene=&uneven_scene[deck][ri][index];
  scene->lx=-220-(deck?250:-250)-x*radius;scene->ly=-1800-y*radius;
  double light[3]={scene->lx,scene->ly,2200};unit(light);
  double half[3]={light[0],light[1],light[2]+1};unit(half);
  const double alpha2=.22*.22;double denominator=half[2]*half[2]*(alpha2-1)+1;
  scene->z=light[2];scene->denominator_squared=denominator*denominator;
  scene->gl=2*light[2]/(light[2]+sqrt(alpha2+(1-alpha2)*light[2]*light[2]));
 }
 uneven_scene_ready=1;
}
typedef struct {int identity,deck,ri;double co,si;} UnevenContext;
static void uneven_color(int index,double material_x,double material_y,const uint8_t *base,uint8_t *output,void *opaque){
 const UnevenContext *context=opaque;int deck=context->deck,ri=context->ri;
 double co=context->co,si=context->si;
  /* Sample a material-space slope and turn that normal with the real record. */
  double u=fmax(0,fmin(255,(material_x/2.16+.5)*NORMAL_SIZE-.5)),v=fmax(0,fmin(255,(material_y/2.16+.5)*NORMAL_SIZE-.5));
  int x0=(int)u,y0=(int)v,x1=x0<255?x0+1:x0,y1=y0<255?y0+1:y0;double fx=u-x0,fy=v-y0,shape[3];
  for(int c=0;c<3;c++)shape[c]=(uneven_shape[context->identity][ri][y0][x0][c]*(1-fx)+uneven_shape[context->identity][ri][y0][x1][c]*fx)*(1-fy)+(uneven_shape[context->identity][ri][y1][x0][c]*(1-fx)+uneven_shape[context->identity][ri][y1][x1][c]*fx)*fy;
  /* A zero sampled height/slope is exactly the retained flat response. */
  if(shape[0]==0 && shape[1]==0 && shape[2]==0){memcpy(output,base,3);return;}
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
  for(int c=0;c<3;c++)output[c]=(uint8_t)lround(fmax(0,fmin(255,base[c]*response)));
}
static int option4_surface_mapped(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black,int indexed){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1 || !uneven_ready[(theme*2+deck)*2+black])return 0;
 if(flat_reference || profile_params[theme*2+deck][0]==0)
  return (indexed?deck_pressing_surface_indexed:deck_pressing_surface_vertices)(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black);
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 if(ri==3)return 0;
 UnevenContext context={theme*2+deck,deck,ri,cos(angle),sin(angle)};
 /* Shade shared corners before expanding triangles: identical geometry,
  * UV rounding and colors, with no second full-mesh color rewrite. */
 return pressing_surface_colored(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,uneven_color,&context,indexed);
}
int option4_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 return option4_surface_mapped(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,0);
}
int option4_surface_indexed(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 return option4_surface_mapped(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,1);
}

int option4_gpu_mesh(float *vertices,int maximum,double radius,int theme,int deck,int black){
 int count=deck_pressing_gpu_mesh(vertices,maximum,radius,theme,deck,black);
 if(!count)return 0;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 if(ri==3 || !uneven_scene_ready)return 0;
 for(int i=0;i<count;i++){
  const UnevenScene *scene=&uneven_scene[deck][ri][i];float *v=vertices+i*10;
  v[5]=(float)scene->lx;v[6]=(float)scene->ly;v[7]=(float)scene->z;
  v[8]=(float)scene->denominator_squared;v[9]=(float)scene->gl;
 }
 return count;
}
const float *option4_gpu_normals(double radius,int theme,int deck){
 if(!normal_ready || theme<0 || theme>=18 || deck<0 || deck>1)return NULL;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 return ri<3?&uneven_shape[theme*2+deck][ri][0][0][0]:NULL;
}
int option4_gpu_relief(int theme,int deck){
 return !flat_reference && theme>=0 && theme<18 && deck>=0 && deck<2 && profile_params[theme*2+deck][0]!=0;
}
