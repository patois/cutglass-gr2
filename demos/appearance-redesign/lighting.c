/* SPDX-License-Identifier: MIT
 * Isolated renderer candidate. Not linked by the performance application.
 * One scene area lamp, distinct molded/pressed surfaces, no additive pass. */
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#include "../../app/graphics.h"
#define DESIGN_SECTORS 96
#define DESIGN_RINGS 24
#define DESIGN_CORNERS ((DESIGN_SECTORS+1)*(DESIGN_RINGS+1))
#define DESIGN_VERTICES (30+DESIGN_SECTORS*DESIGN_RINGS*6)
#define DESIGN_TAU 6.2831853071795864769
/* Width, polished response, diffuse return, microscopic slope. Same light for
 * every material; finishes change how that light is reflected. */
static const double design_finish[18][4]={
 {.34,.72,.24,.55}, /* SILVER: quiet heritage pressing */
 {.29,.85,.23,.62}, /* CLUB: translucent club pressing */
 {.36,.66,.27,.48}, /* CLASSIC: archival satin */
 {.32,.74,.28,.56}, /* EMBER: warm translucent resin */
 {.31,.77,.30,.48}, /* ARCTIC: cool clean resin */
 {.36,.72,.28,.62}, /* PLUM: softly polished */
 {.30,.80,.24,.52}, /* SIGNAL: firm studio sheen */
 {.41,.65,.31,.60}, /* DESERT: warm subdued grain */
 {.43,.60,.29,.68}, /* PAPER: archival quiet */
 {.35,.72,.20,.48}, /* NOIR: dense graphite black */
 {.39,.64,.24,.72}, /* DUB: warm worn pressing */
 {.36,.70,.24,.48}, /* BAUHAUS: graphic black */
 {.43,.72,.30,.82}, /* RISOGRAPH: visible printed/grained pressing */
 {.29,.85,.24,.45}, /* ORBITAL: refined polished blue/violet */
 {.42,.66,.24,.80}, /* INDUSTRIAL: dense working pressing */
 {.38,.72,.22,.35}, /* ARCADE: stepped resin */
 {.30,.82,.30,.55}, /* SUGAR: glazed rose / dark burgundy vinyl */
 {.32,.82,.25,.30}, /* 8BIT: crisp red/blue pressings */
};
typedef struct {float x,y,r,g,b,dr[3],di[3];} DesignCorner;
static DesignCorner design_corner[18][2][3][DESIGN_CORNERS];
static int design_ready;
/* Physical deck offsets stay in the shared scene even in a single-deck view.
 * An area emitter centered above/left of the pair produces convergent, slightly
 * different reflection directions. Cameras never move the illumination. */
static double design_light(int theme,int deck,double x,double y,double radius){
 const double *finish=design_finish[theme];
 double lx=-190-(deck?250:-250)-x,ly=-590-y,lz=780;
 double length=sqrt(lx*lx+ly*ly+lz*lz);
 double hx=lx/length,hy=ly/length,hz=lz/length+1;
 double theta=atan2(y,x),r=hypot(x,y)/radius;
 double radial=(cos(theta)*hx+sin(theta)*hy)/hypot(hx,hy);
 /* Concentric grooves form an anisotropic lobe. The source's angular extent
  * softens it; the small opposing return is the SAME lamp's groove flank. */
 double width=finish[0],primary=exp(-(1-radial*radial)/(width*width));
 double flank=radial<0?.69:1.;
 double distance=780/length;
 double edge=fmax(0,fmin(1,(1-r)/.025));
 double lead=.91+.09*fmin(1,r/.48);
 double illumination=finish[2]+finish[1]*primary*flank*distance*lead;
 (void)hz;
 return (18+215*fmin(1.0,illumination))*edge+15*(1-edge);
}
int design_prepare(void){
 for(int theme=0;theme<18;theme++)for(int deck=0;deck<2;deck++)for(int ri=0;ri<3;ri++){
  double radius=reference_radii[ri];
  for(int ring=0;ring<=DESIGN_RINGS;ring++)for(int sector=0;sector<=DESIGN_SECTORS;sector++){
   double a=sector*DESIGN_TAU/DESIGN_SECTORS,r=3.6+(radius-3.6)*ring/DESIGN_RINGS;
   double x=r*cos(a),y=r*sin(a),light=design_light(theme,deck,x,y,radius);
   DesignCorner *p=&design_corner[theme][deck][ri][ring*(DESIGN_SECTORS+1)+sector];
   p->x=(float)x;p->y=(float)y;p->r=(float)light;p->g=(float)(light*.987);p->b=(float)(light*.975);
   /* Irregular tiny slopes, NOT one broad sinusoidal warp. Each harmonic is
    * attached to the record and sampled with its real signed angle. The large
    * stationary lobe is never shifted or modulated by a wall clock. */
   double slope=(design_light(theme,deck,x+.7,y,radius)-design_light(theme,deck,x-.7,y,radius))*.18;
   slope+=(design_light(theme,deck,x,y+.7,radius)-design_light(theme,deck,x,y-.7,radius))*.14;
   for(int h=0;h<3;h++){
    double n=(double[]){7,13,23}[h],phase=a*n+sin(r*.13+h*2.7)*1.8+theme*.73+deck*1.1;
    double amplitude=slope*design_finish[theme][3]/(h+1);
    p->dr[h]=(float)(amplitude*cos(phase));p->di[h]=(float)(amplitude*sin(phase));
   }
  }
 }
 design_ready=1;return 1;
}
size_t design_cache_bytes(void){return sizeof(design_corner);}
int design_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 if(!design_ready || !vertices || maximum<DESIGN_VERTICES || !isfinite(cx+cy+sx+sy+radius+angle) || sx<=0 || sy<=0 || theme<0 || theme>=18 || deck<0 || deck>1 || (full!=0 && full!=1) || (black!=0 && black!=1))return 0;
 int ri=-1;for(int j=0;j<3;j++)if(fabs(radius-reference_radii[j])<1e-6)ri=j;
 if(ri<0 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,black))return 0;
 const int order[6]={0,1,2,0,2,3};double co=cos(angle),si=sin(angle),hc[3],hs[3];
 for(int h=0;h<3;h++){double n=(double[]){7,13,23}[h];hc[h]=cos(n*angle);hs[h]=sin(n*angle);}
 int count=30;
 for(int ring=0;ring<DESIGN_RINGS;){
  int step=full || ring>=DESIGN_RINGS-4?1:4;
  for(int sector=0;sector<DESIGN_SECTORS;sector++){
   int corners[4]={ring*(DESIGN_SECTORS+1)+sector,(ring+step)*(DESIGN_SECTORS+1)+sector,(ring+step)*(DESIGN_SECTORS+1)+sector+1,ring*(DESIGN_SECTORS+1)+sector+1};
   for(int j=0;j<6;j++){
    const DesignCorner *p=&design_corner[theme][deck][ri][corners[order[j]]];
    double delta=0;if(full)for(int h=0;h<3;h++)delta+=p->dr[h]*hc[h]+p->di[h]*hs[h];
    delta=fmax(-1.6,fmin(1.6,delta));
    double x=p->x/radius,y=p->y/radius;
    vertices[count++]=(DeckVertex){(float)(cx+p->x*sx),(float)(cy+p->y*sy),
     (uint8_t)fmax(0,fmin(255,p->r+delta)),(uint8_t)fmax(0,fmin(255,p->g+delta)),(uint8_t)fmax(0,fmin(255,p->b+delta)),255,
     (float)(((black?2.5:1.5)+(x*co+y*si)/2.08)/3),(float)(.5+(-x*si+y*co)/2.08)};
   }
  }
  ring+=step;
 }
 return count;
}
