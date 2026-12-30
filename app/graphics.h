/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_GRAPHICS_H
#define CUTGLASS_GRAPHICS_H
#include <stdlib.h>
#include "vinyl_material.h"
static uint32_t artwork_rgba(double r,double g,double b,int a){return ((uint32_t)a<<24)|((uint32_t)r<<16)|((uint32_t)g<<8)|(uint32_t)b;}
static double artwork_shine(double dx,double dy,double radius){double a=fabs((dx+dy)/(fmax(1,radius)*1.4142135623730951));double a2=a*a,a4=a2*a2,a8=a4*a4;return a8*a8*a8;}
/* Heritage pressing: a lead-in, four track divisions, fine concentric grooves
 * and a quieter runout. Prepared in the original startup textures; the same
 * material underlies all ten original themes and their colored pressings. */
static double artwork_record_value(double dx,double dy,double r,double radius,double footprint){
 double a=atan2(dy,dx),fan=pow(fabs(cos(a+.64)),10),runout=fmin(50,radius*.5)+4;
 double attenuation=fmax(0,1-footprint/1.4);
 double groove=cos(r*6.2831853071795864769/1.4)*1.8*attenuation;
 double value=13+fan*12+artwork_shine(dx,dy,r)*5+groove;
 if(r<runout){
  value=8+fan*5+groove*.25;
  value+=fmax(0,1-fabs(r-(runout-2.5))/.8)*3;
 }else{
  double span=fmax(1,radius-3-runout),position=(r-runout)/span;
  /* Broad, low-contrast density changes read at small camera sizes too. */
  value+=1.2*cos(position*6.2831853071795864769*4);
  const double joins[4]={.19,.43,.70,.90};
  for(int i=0;i<4;i++)value-=5.5*fmax(0,1-fabs(r-(runout+span*joins[i]))/.95);
 }
 if(r>radius-2.6){
  double edge=fmax(0,fmin(1,(radius-r)/2.6));
  value=(7+fan*4)*(1-edge)+value*edge;
 }
 return fmax(3,fmin(35,value));
}
/* Fixed lamp at the original chassis' angled strobe aperture. Evaluated only
 * while preparing artwork and angular lookup tables, never by audio workers. */
static int artwork_neutral_lamp;
static void artwork_strobe_light(double x,double y,double *diffuse,double *specular){
 if(artwork_neutral_lamp){*diffuse=*specular=0;return;}
 double r=hypot(x,y),lx=-156-x,ly=134-y,lz=4,d=hypot(hypot(lx,ly),lz);
 double ux=lx/d,uy=ly/d,uz=lz/d,nx=x/fmax(1,r)*.72,ny=y/fmax(1,r)*.72,nz=.694;
 double beam=pow(fmax(0,(lx*-156+ly*134)/(d*hypot(156,134))),12);
 double falloff=2900/(d*d+700)*beam,half=hypot(hypot(ux,uy),uz+1);
 *diffuse=falloff*fmax(0,nx*ux+ny*uy+nz*uz);
 *specular=falloff*pow(fmax(0,(nx*ux+ny*uy+nz*(uz+1))/half),36);
}
static uint32_t artwork_red_reflection(uint32_t color,double amount){
 double a=fmin(1,fmax(0,amount));
 double r=(color>>16)&255,g=(color>>8)&255,b=color&255;
 return artwork_rgba(r+(255-r)*a,g+(255-g)*a*.078,b+(255-b)*a*.012,255);
}
/* SDL-compatible colored vertices. UI-thread owned, with no render-time allocation. */
typedef struct {float x,y;uint8_t r,g,b,a;float u,v;} DeckVertex;
_Static_assert(sizeof(DeckVertex)==20,"Graphics vertex ABI");
/* The two moving record layers share one transform and vertex order.
 * Emit the same six SDL vertices as the scalar reference for each layer. */
int deck_record_quads(DeckVertex *out,int capacity,double cx,double cy,double sx,double sy,
                      double extent,double angle,double reflection,int slot,int r,int g,int b){
 if(!out || capacity<12 || slot<0 || slot>2)return 0;
 static const int dx[]={-1,1,1,-1,1,-1},dy[]={-1,-1,1,-1,1,1};
 for(int layer=0;layer<2;layer++){
  double theta=layer?reflection:angle,co=cos(theta),si=sin(theta);
  for(int i=0;i<6;i++){
   double x=dx[i]*extent,y=dy[i]*extent;
   double u=layer?(dx[i]>0):(slot+(dx[i]>0))/3.;
   out[layer*6+i]=(DeckVertex){cx+(x*co-y*si)*sx,cy+(x*si+y*co)*sy,
       layer?255:r,layer?255:g,layer?255:b,255,u,dy[i]>0};
  }
 }
 return 12;
}
/* One atlas batch. Python owns the fitted sticker dimensions and UVs.
 * Preserve the reference projection's separate double rounding at axes. */
int deck_sticker_quads(DeckVertex *out,int capacity,int count,double cx,double cy,double sx,double sy,
                       double angle,double half,double top,double bottom,double u0,double u1,double v0,double v1){
 if(!out || count<1 || count>8 || capacity<count*6)return 0;
 const int order[]={0,1,2,0,2,3};
 for(int marker=0;marker<count;marker++){
  double theta=angle+marker*6.2831853071795864769/count,co=cos(theta),si=sin(theta);
  DeckVertex corner[4];
  for(int j=0;j<4;j++){
   int right=j==1 || j==2;
   double x=right?half:-half,y=j<2?top:bottom;
   volatile double xc=x*co,ys=y*si,xs=x*si,yc=y*co;
   volatile double dx=(xc-ys)*sx,dy=(xs+yc)*sy;
   corner[j]=(DeckVertex){cx+dx,cy+dy,255,255,255,255,right?u1:u0,j<2?v0:v1};
  }
  for(int j=0;j<6;j++)out[marker*6+j]=corner[order[j]];
 }
 return count*6;
}
/* Screen-space points for the 60 degree contact guide. Keep the same
 * rounding boundaries as the scalar projection before truncation to int. */
int deck_contact_arc(int *points,int capacity,double cx,double cy,double sx,double sy,double radius,double angle){
 if(!points || capacity<17)return 0;
 for(int i=0;i<17;i++){
  double a=angle+(i-8)*3.14159265358979323846/48;
  volatile double dx=radius*cos(a)*sx,dy=radius*sin(a)*sy;
  double x=cx+dx,y=cy+dy;
  if(!(x>=INT32_MIN && x<=INT32_MAX && y>=INT32_MIN && y<=INT32_MAX))return 0;
  points[2*i]=(int)x;points[2*i+1]=(int)y;
 }
 return 17;
}
unsigned deck_strobe_vertex_size(void){return sizeof(DeckVertex);}
/* A cached chassis ring avoids sampling metal underneath the opaque platter.
 * Its inscribed hole is slightly smaller than the platter: no camera cracks. */
int deck_chassis_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy){
 if(!vertices || maximum<216 || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || sx<=0 || sy<=0)return 0;
 static double world[216][4];static int ready;
 const double tau=6.2831853071795864769;
 if(!ready){
  double angles[36];for(int i=0;i<32;i++)angles[i]=i*tau/32;
  const double corners[4][2]={{-190,-170},{263,-170},{263,190},{-190,190}};
  for(int i=0;i<4;i++){double a=atan2(corners[i][1],corners[i][0]);angles[32+i]=a<0?a+tau:a;}
  for(int i=1;i<36;i++){double a=angles[i];int j=i;while(j>0 && angles[j-1]>a){angles[j]=angles[j-1];j--;}angles[j]=a;}
  for(int i=0;i<36;i++){
   double points[4][2];
   for(int end=0;end<2;end++){
    double a=angles[(i+end)%36],x=cos(a),y=sin(a);
    double edge=fmin(fabs(x)<1e-12?1e20:(x>0?263:-190)/x,fabs(y)<1e-12?1e20:(y>0?190:-170)/y);
    int inner=end?3:0,outer=end?2:1;
    points[inner][0]=165*x;points[inner][1]=165*y;
    points[outer][0]=edge*x;points[outer][1]=edge*y;
   }
   const int order[6]={0,1,2,0,2,3};
   for(int j=0;j<6;j++){double x=points[order[j]][0],y=points[order[j]][1];double *v=world[i*6+j];v[0]=x;v[1]=y;v[2]=(x+190)/453;v[3]=(y+170)/360;}
  }
  ready=1;
 }
 for(int i=0;i<216;i++)vertices[i]=(DeckVertex){(float)(cx+world[i][0]*sx),(float)(cy+world[i][1]*sy),255,255,255,255,(float)world[i][2],(float)world[i][3]};
 return 216;
}
/* Prepare each reference's chassis outline once; only projection runs per frame. */
static double theme_chassis[32][216][4];
static int theme_chassis_ready[32];
int deck_prepare_theme_chassis(int id,double left,double top,double width,double height){
 if(id<0 || id>=32 || !isfinite(left) || !isfinite(top) || !isfinite(width) || !isfinite(height) ||
    left>=-165 || top>=-165 || width<330 || height<330 || left+width<=165 || top+height<=165 || width>1024 || height>1024)return 0;
 double angles[36];const double tau=6.2831853071795864769;
 for(int i=0;i<32;i++)angles[i]=i*tau/32;
 const double corners[4][2]={{left,top},{left+width,top},{left+width,top+height},{left,top+height}};
 for(int i=0;i<4;i++){double a=atan2(corners[i][1],corners[i][0]);angles[32+i]=a<0?a+tau:a;}
 for(int i=1;i<36;i++){double a=angles[i];int j=i;while(j>0 && angles[j-1]>a){angles[j]=angles[j-1];j--;}angles[j]=a;}
 for(int i=0;i<36;i++){
  double points[4][2]={{0}};
  for(int end=0;end<2;end++){
   double a=angles[(i+end)%36],x=cos(a),y=sin(a);
   double edge=fmin(fabs(x)<1e-12?1e20:(x>0?left+width:left)/x,fabs(y)<1e-12?1e20:(y>0?top+height:top)/y);
   int inner=end?3:0,outer=end?2:1;
   points[inner][0]=165*x;points[inner][1]=165*y;points[outer][0]=edge*x;points[outer][1]=edge*y;
  }
  const int order[6]={0,1,2,0,2,3};
  for(int j=0;j<6;j++){double x=points[order[j]][0],y=points[order[j]][1],*v=theme_chassis[id][i*6+j];v[0]=x;v[1]=y;v[2]=fmax(0,fmin(1,(x-left)/width));v[3]=fmax(0,fmin(1,(y-top)/height));}
 }
 theme_chassis_ready[id]=1;return 1;
}
int deck_theme_chassis_vertices(DeckVertex *vertices,int maximum,int id,double cx,double cy,double sx,double sy){
 if(!vertices || maximum<216 || id<0 || id>=32 || !theme_chassis_ready[id] || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || sx<=0 || sy<=0)return 0;
 for(int i=0;i<216;i++){double *v=theme_chassis[id][i];vertices[i]=(DeckVertex){(float)(cx+v[0]*sx),(float)(cy+v[1]*sy),255,255,255,255,(float)v[2],(float)v[3]};}
 return 216;
}
/* Both cap states share the chassis texture and geometry batch. The pixels
 * live inside its unused platter hole; no extra texture or render pass. */
static double theme_controls[32][2][12];
static int theme_controls_ready[32];
int deck_prepare_theme_controls(int id,const double *spec,int length){
 if(id<0 || id>=32 || !spec || length!=24)return 0;
 for(int n=0;n<2;n++){
  const double *s=spec+n*12;
  for(int k=0;k<12;k++)if(!isfinite(s[k]))return 0;
  if(s[2]<=0 || s[3]<=0 || s[6]<=s[4] || s[7]<=s[5] || s[10]<=s[8] || s[11]<=s[9])return 0;
  for(int k=4;k<12;k++)if(s[k]<0 || s[k]>1)return 0;
 }
 for(int n=0;n<2;n++)for(int k=0;k<12;k++)theme_controls[id][n][k]=spec[n*12+k];
 theme_controls_ready[id]=1;return 1;
}
int deck_theme_chassis_controls_vertices(DeckVertex *vertices,int maximum,int id,double cx,double cy,double sx,double sy,int held){
 if(maximum<228 || held<0 || held>3)return 0;
 int count=deck_theme_chassis_vertices(vertices,maximum,id,cx,cy,sx,sy);if(!count)return 0;
 if(!theme_controls_ready[id])return count;
 for(int n=0;n<2;n++){
  const double *s=theme_controls[id][n],*uv=s+4+((held>>n)&1)*4;
  const int order[6]={0,1,2,0,2,3};
  for(int j=0;j<6;j++){
   int k=order[j],right=k==1 || k==2,bottom=k>=2;
   vertices[count++]=(DeckVertex){(float)(cx+(s[0]+right*s[2])*sx),(float)(cy+(s[1]+bottom*s[3])*sy),255,255,255,255,(float)uv[right?2:0],(float)uv[bottom?3:1]};
  }
 }
 return count;
}
typedef struct {DeckVertex *vertices;int count;double cx,cy,sx,sy,radius,co,si;} ScratchMesh;
static void scratch_vertex(ScratchMesh *m,double x,double y,const uint8_t rgb[3]){
 m->vertices[m->count++]=(DeckVertex){(float)(m->cx+(x*m->co-y*m->si)*m->radius*m->sx),(float)(m->cy+(x*m->si+y*m->co)*m->radius*m->sy),rgb[0],rgb[1],rgb[2],255,0,0};
}
static void scratch_triangle(ScratchMesh *m,double x0,double y0,double x1,double y1,double x2,double y2,const uint8_t rgb[3]){
 scratch_vertex(m,x0,y0,rgb);scratch_vertex(m,x1,y1,rgb);scratch_vertex(m,x2,y2,rgb);
}
static void scratch_quad(ScratchMesh *m,double left,double top,double right,double bottom,const uint8_t rgb[3]){
 scratch_triangle(m,left,top,right,top,right,bottom,rgb);scratch_triangle(m,left,top,right,bottom,left,bottom,rgb);
}
int deck_scratch_marker_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int count,int style){
 const int per_marker[5]={6,12,18,96,18};
 if(!vertices || count<1 || count>8 || style<0 || style>4 || maximum<per_marker[style]*count || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || !isfinite(radius) || !isfinite(angle) || sx<=0 || sy<=0 || radius<=0 || radius>166)return 0;
 const uint8_t ink[3]={23,28,21},paper[3]={236,228,198},line[3]={137,137,123};
 const double tau=6.2831853071795864769;
 ScratchMesh m={vertices,0,cx,cy,sx,sy,radius,1,0};
 for(int i=0;i<count;i++){
  double a=angle+i*tau/count;m.co=cos(a);m.si=sin(a);
  if(style==0){
   double dx=m.si*sx,dy=-m.co*sy,length=hypot(dx,dy),nx=-dy/length*.5,ny=dx/length*.5;
   double x0=cx+dx*radius*.38,y0=cy+dy*radius*.38,x1=cx+dx*radius*.95,y1=cy+dy*radius*.95;
   const double p[4][2]={{x0+nx,y0+ny},{x0-nx,y0-ny},{x1-nx,y1-ny},{x1+nx,y1+ny}};const int order[6]={0,1,2,0,2,3};
   for(int j=0;j<6;j++){int k=order[j];vertices[m.count++]=(DeckVertex){(float)p[k][0],(float)p[k][1],line[0],line[1],line[2],255,0,0};}
  }else if(style==1){
   scratch_quad(&m,-.026,-.95,.026,-.38,ink);scratch_quad(&m,-.018,-.94,.018,-.39,paper);
  }else if(style==2){
   scratch_quad(&m,-.022,-.85,.022,-.46,ink);scratch_triangle(&m,-.083,-.80,0,-.98,.083,-.80,ink);
   scratch_quad(&m,-.013,-.85,.013,-.47,paper);scratch_triangle(&m,-.062,-.814,0,-.955,.062,-.814,paper);
  }else if(style==3){
   static const double unit[17][2]={{1,0},{.9238795325,.3826834324},{.7071067812,.7071067812},{.3826834324,.9238795325},{0,1},{-.3826834324,.9238795325},{-.7071067812,.7071067812},{-.9238795325,.3826834324},{-1,0},{-.9238795325,-.3826834324},{-.7071067812,-.7071067812},{-.3826834324,-.9238795325},{0,-1},{.3826834324,-.9238795325},{.7071067812,-.7071067812},{.9238795325,-.3826834324},{1,0}};
   for(int layer=0;layer<2;layer++){
    double r=layer?.039:.048;const uint8_t *rgb=layer?paper:ink;
    for(int j=0;j<16;j++)scratch_triangle(&m,0,-.87,r*unit[j][0],-.87+r*unit[j][1],r*unit[j+1][0],-.87+r*unit[j+1][1],rgb);
   }
  }else{
   for(int layer=0;layer<2;layer++){
    double f=layer?.86:1;const uint8_t *rgb=layer?paper:ink;
    double p[4][2]={{-.075,-.93},{.055,-.95},{.075,-.79},{-.055,-.77}};
    for(int j=0;j<4;j++){p[j][0]*=f;p[j][1]=-.86+(p[j][1]+.86)*f;}
    scratch_triangle(&m,p[0][0],p[0][1],p[1][0],p[1][1],p[2][0],p[2][1],rgb);
    scratch_triangle(&m,p[0][0],p[0][1],p[2][0],p[2][1],p[3][0],p[3][1],rgb);
   }
   scratch_quad(&m,-.004,-.91,.004,-.81,ink);
  }
 }
 return m.count;
}
/* Reposition the existing style without changing its angle, count or phase. */
int deck_scratch_marker_position_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int count,int style,double inner,double outer){
 if(!isfinite(inner+outer) || inner<3.6 || outer<=inner || outer>radius)return 0;
 int length=deck_scratch_marker_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,count,style);
 if(!length)return 0;
 const double bounds[5][2]={{.38,.95},{.38,.95},{.46,.98},{.822,.918},{.77,.95}};
 double low=bounds[style][0],high=bounds[style][1];
 double scale=fmin(1,(outer-inner)/(radius*(high-low))),center=radius*(low+high)*.5;int per_marker=length/count;
 for(int marker=0;marker<count;marker++){
  double a=angle+marker*6.2831853071795864769/count,co=cos(a),si=sin(a);
  for(int j=0;j<per_marker;j++){
   DeckVertex *v=vertices+marker*per_marker+j;
   double x=(v->x-cx)/sx,y=(v->y-cy)/sy;
   double tangent=(x*co+y*si)*(style?scale:1),distance=(inner+outer)*.5+(x*si-y*co-center)*scale;
   v->x=(float)(cx+(tangent*co+distance*si)*sx);v->y=(float)(cy+(tangent*si-distance*co)*sy);
  }
 }
 return length;
}
/* Screen-space reference for snapped dots and phases close to a color
 * boundary. Summing the four rounded corners in float is intentional. */
static const uint8_t *strobe_color(const DeckVertex *vertices,double cx,double cy,double sx,double sy,int pixel,
                                   const uint8_t colors[6][2048][3]){
  double x=(vertices[0].x+vertices[1].x+vertices[2].x+vertices[5].x)*.25,y=(vertices[0].y+vertices[1].y+vertices[2].y+vertices[5].y)*.25;
  double wx=(x-cx)/sx,wy=(y-cy)/sy,r=hypot(wx,wy),a=atan2(wy,wx);if(a<0)a+=6.2831853071795864769;
  int row=pixel?4+(fabs(r-155)<fabs(r-160)):(int)lround((164-r)/2.7);if(row<0)row=0;if(row>5)row=5;
  int phase=(int)lround(a*2048/6.2831853071795864769)&2047;
  return colors[row][phase];
}
static int strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom,double xmin,double xmax,const uint8_t colors[6][2048][3]){
 if(!vertices || maximum<6 || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || !isfinite(angle) || sx<=0 || sy<=0)return 0;
 static double directions[4][220][2];static unsigned phases[4][220];
 static uint8_t light[4][2048][3];static int ready;
 const double tau=6.2831853071795864769;
 if(!ready){
  for(int row=0;row<4;row++){
   for(int i=0;i<220;i++){double a=(i+(row%2)*.5)*tau/220;directions[row][i][0]=cos(a);directions[row][i][1]=sin(a);phases[row][i]=(unsigned)lrint(a*2048/tau);}
   for(int i=0;i<2048;i++){
    double a=i*tau/2048,radius=164-row*2.7,diffuse,specular;
    artwork_strobe_light(radius*cos(a),radius*sin(a),&diffuse,&specular);
    double base=(row==1?192:138)+25*cos(a+2.25),energy=diffuse*.65+specular*1.1;
    light[row][i][0]=(uint8_t)fmin(255,base+energy*220);
    light[row][i][1]=(uint8_t)fmin(255,base+4+energy*22);
    light[row][i][2]=(uint8_t)fmin(255,base+energy*5);
   }
  }
  ready=1;
 }
 /* For visible dots with these scales each corner is below 2048 px in
  * magnitude. Four float corners and three additions contribute <0.0005
  * px per axis to their mean, or <0.008 mm radial error at minimum scale.
  * This cannot cross a row boundary. At r >=155 mm the angular error
  * is <0.02 bins. Leave extra room for angle reduction. */
 int direct=colors && sx>=.1 && sy>=.1 && sx<=128 && sy<=128 && top>=0 && bottom<=600 && fabs(angle)<=1e6;
 // Dot width is at least 1.8 times the smaller scale, height at
 // least 1.1 times. Only measure axes that could need a pixel floor.
 int measure_width=!colors || sx<.56 || sy<.56;
 int measure_height=!colors || sx<.91 || sy<.91;
 double rotation=(fmod(angle,tau)+tau)*2048/tau;unsigned phase=(unsigned)lrint(rotation);
 double co=cos(angle),si=sin(angle);int count=0;
 for(int row=0;row<4;row++)for(int i=0;i<220;i++){
  double ca=directions[row][i][0]*co-directions[row][i][1]*si;
  double sa=directions[row][i][0]*si+directions[row][i][1]*co,radius=164-row*2.7;
  double x=cx+radius*ca*sx,y=cy+radius*sa*sy;
  if(x<xmin || x>xmax || y<top-4 || y>bottom+4)continue;
  double tx=-sa*sx*.9,ty=ca*sy*.9,rx=ca*sx*.55,ry=sa*sy*.55;
  double width=measure_width?2*hypot(tx,ty):1;
  double height=measure_height?2*hypot(rx,ry):1,alpha=1;
  // Preserve subpixel marker area with a one-pixel footprint rather than
  // keeping constant-sized dots as the real-world camera zooms out.
  if(width<1){tx/=width;ty/=width;alpha*=width;}
  if(height<1){rx/=height;ry/=height;alpha*=height;}
  const uint8_t *rgb=light[row][(phase+phases[row][i])&2047];
  if(count+6>maximum)return count;
  int resolved=0;
  if(direct){
   double bin=rotation+(i+(row%2)*.5)*(2048./220);
   int nearest=(int)(bin+.5);
   if(fabs(bin-nearest)<.46){rgb=colors[row][nearest&2047];resolved=1;}
  }
  /* Both triangles share their diagonal and one lamp lookup. */
  DeckVertex v={0,0,rgb[0],rgb[1],rgb[2],(uint8_t)lrint(alpha*255),0,0};
  v.x=(float)(x+tx+rx);v.y=(float)(y+ty+ry);vertices[count]=vertices[count+3]=v;
  v.x=(float)(x-tx+rx);v.y=(float)(y-ty+ry);vertices[count+1]=v;
  v.x=(float)(x-tx-rx);v.y=(float)(y-ty-ry);vertices[count+2]=vertices[count+4]=v;
  v.x=(float)(x+tx-rx);v.y=(float)(y+ty-ry);vertices[count+5]=v;
  count+=6;
  if(colors && !resolved){
   rgb=strobe_color(vertices+count-6,cx,cy,sx,sy,0,colors);
   for(int j=count-6;j<count;j++){vertices[j].r=rgb[0];vertices[j].g=rgb[1];vertices[j].b=rgb[2];}
  }
 }
 return count;
}
int deck_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom){
 return strobe_vertices(vertices,maximum,cx,cy,sx,sy,angle,top,bottom,-4,1028,NULL);
}
void deck_metal(uint32_t *pixels,int width,int height){
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double wx=(x+.5)*453/width,wy=(y+.5)*360/height;
  double grain=((x*7+y*3)%9-4)*.26+sin(y*1.7)*.8;
  double metal=200-28*wy/360+12*cos((wx/453+wy/360)*2.1)+grain;
  uint32_t color=artwork_rgba(metal,metal+4,metal+1,255);
  double beam=exp(-pow((wx-43)/26,2)-pow((wy-297)/13,2))*.065;
  color=artwork_red_reflection(color,beam);
  if(wx<1.1 || wy<1.1)color=artwork_rgba(231,237,228,255);
  if(wx>451 || wy>358)color=artwork_rgba(89,101,88,255);
  if(wy>355 && wy<358)color=artwork_rgba(167,180,163,255);
  for(int pad=0;pad<2;pad++){
   double top=100+pad*55;
   if(wx>=374 && wx<=436 && wy>=top-1 && wy<=top+46){
    double v=216-55*(wy-top)/45;
    if(wx<375 || wx>435 || wy<top || wy>top+45)v=71;
    else if(wy<top+2)v=238;
    else if(wy>top+43)v=140;
    color=artwork_rgba(v,v+5,v-2,255);
   }
  }
  if(wx>408 && wx<414 && wy>250 && wy<306)color=artwork_rgba(13,25,17,255);
  if(wx>398 && wx<404 && wy>250 && wy<306 && fmod(wy-251,13)<.6)color=artwork_rgba(91,106,88,255);
  double ux=(wx-26)*.759-(wy-311)*.651,uy=(wx-26)*.651+(wy-311)*.759;
  if(fabs(ux)<11 && fabs(uy)<7){
   double v=42-uy*2;color=artwork_rgba(v,v+12,v+3,255);
   if(ux>7 && fabs(uy)<4)color=artwork_rgba(235,58,22,255);
  }
  const double screws[4][2]={{9,9},{444,9},{9,351},{444,351}};
  for(int i=0;i<4;i++){
   double dx=wx-screws[i][0],dy=wy-screws[i][1];
   if(fabs(dx)>=3.4 || fabs(dy)>=3.4)continue;
   double r=hypot(dx,dy);
   if(r<3.4){double v=151-11*(dx+dy);color=artwork_rgba(v,v+5,v,255);if(fabs(dx+dy)<.45 && r<2.1)color=artwork_rgba(74,87,72,255);}
  }
  pixels[y*width+x]=color;
 }
}
/* Prepare coordinated chassis variants once, retaining the metal caps,
 * screws and red aperture instead of tinting those accents into the panel. */
void deck_chassis_palette(uint32_t *out,const uint32_t *master,int width,int height,int red,int green,int blue){
 if(!out || !master || width<1 || height<1)return;
 int dark=red+green+blue<384;
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double wx=(x+.5)*453/width,wy=(y+.5)*360/height;
  uint32_t color=master[y*width+x];int fixed=0;
  for(int pad=0;pad<2;pad++){double top=100+pad*55;if(wx>=374 && wx<=436 && wy>=top-1 && wy<=top+46)fixed=1;}
  double ux=(wx-26)*.759-(wy-311)*.651,uy=(wx-26)*.651+(wy-311)*.759;
  if(fabs(ux)<11 && fabs(uy)<7)fixed=1;
  const double screws[4][2]={{9,9},{444,9},{9,351},{444,351}};
  for(int i=0;i<4;i++){double dx=wx-screws[i][0],dy=wy-screws[i][1];if(dx*dx+dy*dy<3.4*3.4)fixed=1;}
  if(wx>408 && wx<414 && wy>250 && wy<306)fixed=1;
  if(wx>398 && wx<404 && wy>250 && wy<306 && fmod(wy-251,13)<.6){color=dark?artwork_rgba(169,182,168,255):color;fixed=1;}
  if(!fixed)color=artwork_rgba(fmin(255,((color>>16)&255)*red/200.),fmin(255,((color>>8)&255)*green/204.),fmin(255,(color&255)*blue/201.),255);
  out[y*width+x]=color;
 }
}
/* The original palette path remains available for retained finishes. New
 * materials are prepared before playback, without changing draw geometry. */
void deck_chassis_finish(uint32_t *out,const uint32_t *master,int width,int height,int red,int green,int blue,int finish){
 deck_chassis_palette(out,master,width,height,red,green,blue);
 if(!out || !master || width<1 || height<1 || finish<1 || finish>2)return;
 int dark=red+green+blue<384;
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double wx=(x+.5)*453/width,wy=(y+.5)*360/height;
  int fixed=0,cap=0;
  for(int pad=0;pad<2;pad++){
   double top=100+pad*55;
   if(wx>=374 && wx<=436 && wy>=top-1 && wy<=top+46){
    fixed=1;cap=1;
    if(dark){
     double v=94-30*(wy-top)/45;
     if(wx<375 || wx>435 || wy<top || wy>top+45)v=24;
     else if(wy<top+2)v=128;
     else if(wy>top+43)v=42;
     out[y*width+x]=artwork_rgba(v,v+4,v+5,255);
    }
   }
  }
  double ux=(wx-26)*.759-(wy-311)*.651,uy=(wx-26)*.651+(wy-311)*.759;
  if(fabs(ux)<11 && fabs(uy)<7)fixed=1;
  const double screws[4][2]={{9,9},{444,9},{9,351},{444,351}};
  for(int i=0;i<4;i++){double dx=wx-screws[i][0],dy=wy-screws[i][1];if(dx*dx+dy*dy<3.4*3.4)fixed=1;}
  if(wx>398 && wx<414 && wy>250 && wy<306)fixed=1;
  if(fixed || cap)continue;
  double vertical=1-wy/360,diagonal=wx/453+wy/360;
  double grain=((x*13+y*7)%7-3)*.22+sin(y*.93)*.5;
  double sheen=exp(-pow((diagonal-.70)/.62,2));
  double light=(finish==1?24:dark?10:17)*(vertical-.5)+(finish==1?7:3)*sheen+grain;
  if(wx<1.1 || wy<1.1)light+=dark?18:22;
  if(wx>451 || wy>358)light-=dark?13:45;
  if(wy>355 && wy<358)light-=dark?3:12;
  double r=fmin(255,fmax(0,red+light)),g=fmin(255,fmax(0,green+light)),b=fmin(255,fmax(0,blue+light));
  uint32_t color=artwork_rgba(r,g,b,255);
  double beam=exp(-pow((wx-43)/26,2)-pow((wy-297)/13,2))*.065;
  out[y*width+x]=artwork_red_reflection(color,beam);
 }
}

/* One recessed pitch track for every chassis, prepared before playback.
 * Keep the original fader centre, travel and hit geometry. */
void deck_chassis_pitch_track(uint32_t *pixels,int width,int height,int light){
 if(!pixels || width<1 || height<1)return;
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double wx=(x+.5)*453/width,wy=(y+.5)*360/height;
  if(wy<248 || wy>308 || wx<397 || wx>417)continue;
  uint32_t color=pixels[y*width+x];
  if(wx>406.5 && wx<415.5){
   double v=wx<408?104:wx>414?61:20+8*(wy-248)/60;
   color=artwork_rgba(v,v+5,v+3,255);
  }
  if(wx>398 && wx<404 && wy>250 && wy<306 && fmod(wy-251,13)<.8)
   color=light?artwork_rgba(74,85,80,255):artwork_rgba(202,211,198,255);
  pixels[y*width+x]=color;
 }
}

void deck_artwork(uint32_t *pixels,int width,int height,int physical,double px,double py,double cx,double cy,double record_radius){
 double sample_center=physical==2?.5:0;
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double dx=physical?(x+sample_center)/px-cx:x-512,dy=physical?(y+sample_center)/py-cy:y-390,r=hypot(dx,dy);
  int grain=(x*7+y*3)%9-4;double metal=166+grain+10*sin(y*.003);
  uint32_t color=artwork_rgba(metal,metal+3,metal+1,255);
  if(physical==2 && r>=166){pixels[y*width+x]=0;continue;}
  if(r<(physical?166:505)){
   double shine=artwork_shine(dx,dy,r),value;
   if(r>(physical?153:481)){
    double directional=(cos(atan2(dy,dx)+2.25)+1)*.5;
    value=physical?52+directional*63+shine*30+4*cos(r*3.14159265358979323846*3):55+shine*65+10*cos(r*3.14159265358979323846);
    color=artwork_rgba(value,value+4,value+5,255);
    if(physical){double diffuse,specular;artwork_strobe_light(dx,dy,&diffuse,&specular);color=artwork_red_reflection(color,fmin(1,diffuse*.5+specular*(r>163.5?.65:.21))*.86);}
   }else if(r>(physical?record_radius:459)){
    value=19+(fmod(r,physical?.9:4)<(physical?.2:1)?5:0);color=artwork_rgba(value,value+1,value,255);
   }else if(physical && r<3.6){
    color=artwork_rgba(178,184,184,255);
   }else{
    double groove=fmod(r,3.8)<.8?4:0;
    value=physical?artwork_record_value(dx,dy,r,record_radius,1/fmax(px,py)):17+shine*19+groove+1.5*sin(r*.18);color=artwork_rgba(value,value+3,value+1,255);
   }
  }
  pixels[y*width+x]=color;
 }
}
/* Startup-only alpha composition in calibrated chassis coordinates. */
int deck_chassis_control_clip(uint32_t *pixels,int width,int height,const uint32_t *sprite,int sw,int sh,
                         double left,double top,double ww,double hh,double bx,double by,double bw,double bh,double cl,double ct,double cw,double ch){
 if(!pixels || !sprite || width<1 || height<1 || sw<1 || sh<1 || sw>512 || sh>512 ||
    !isfinite(left) || !isfinite(top) || !isfinite(ww) || !isfinite(hh) || ww<=0 || hh<=0 || !isfinite(bx) || !isfinite(by) || !isfinite(bw) || !isfinite(bh) || bw<=0 || bh<=0)return 0;
 int x0=(int)fmax(0,floor((left-bx)*width/bw)),x1=(int)fmin(width,ceil((left+ww-bx)*width/bw));
 int y0=(int)fmax(0,floor((top-by)*height/bh)),y1=(int)fmin(height,ceil((top+hh-by)*height/bh));
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
  double wx=bx+(x+.5)*bw/width,wy=by+(y+.5)*bh/height;
  if(cw>0 && ch>0 && (wx<cl || wx>=cl+cw || wy<ct || wy>=ct+ch))continue;
  double u=(wx-left)/ww,v=(wy-top)/hh;
  if(u<0 || u>=1 || v<0 || v>=1)continue;
  uint32_t front=sprite[(int)(v*sh)*sw+(int)(u*sw)],back=pixels[y*width+x];
  unsigned a=front>>24,inv=255-a;
  unsigned r=(((front>>16)&255)*a+((back>>16)&255)*inv+127)/255;
  unsigned g=(((front>>8)&255)*a+((back>>8)&255)*inv+127)/255;
  unsigned b=((front&255)*a+(back&255)*inv+127)/255;
  pixels[y*width+x]=0xff000000u|(r<<16)|(g<<8)|b;
 }
 return 1;
}
int deck_chassis_control_bounds(uint32_t *pixels,int width,int height,const uint32_t *sprite,int sw,int sh,double left,double top,double ww,double hh,double bx,double by,double bw,double bh){
 return deck_chassis_control_clip(pixels,width,height,sprite,sw,sh,left,top,ww,hh,bx,by,bw,bh,0,0,0,0);
}
int deck_chassis_control(uint32_t *pixels,int width,int height,const uint32_t *sprite,int sw,int sh,double left,double top,double ww,double hh){
 return deck_chassis_control_bounds(pixels,width,height,sprite,sw,sh,left,top,ww,hh,0,0,453,360);
}
void deck_chassis_fasteners(uint32_t *pixels,const uint32_t *master,int width,int height){
 if(!pixels || !master || width<1 || height<1)return;
 const double points[4][2]={{9,9},{444,9},{9,351},{444,351}};
 for(int i=0;i<4;i++)for(int y=(int)fmax(0,(points[i][1]-4)*height/360);y<(int)fmin(height,(points[i][1]+4)*height/360+1);y++)
  for(int x=(int)fmax(0,(points[i][0]-4)*width/453);x<(int)fmin(width,(points[i][0]+4)*width/453+1);x++){
   double dx=(x+.5)*453/width-points[i][0],dy=(y+.5)*360/height-points[i][1];
   if(dx*dx+dy*dy<3.4*3.4)pixels[y*width+x]=master[y*width+x];
  }
}

/* Neutral groove material for GPU tinting. The platter and spindle stay original. */
void deck_vinyl(uint32_t *pixels,int size,double radius){
 if(!pixels || size<1 || !isfinite(radius) || radius<=3.6 || radius>166)return;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*360./size-180,dy=(y+.5)*360./size-180,r=hypot(dx,dy);
  if(r>=radius || r<3.6){pixels[y*size+x]=0;continue;}
  double value=145+artwork_record_value(dx,dy,r,radius,360./size)*3.1;
  int alpha=(int)fmin(255,(radius-r)*size/360.*255);
  pixels[y*size+x]=artwork_rgba(value,value,value,alpha);
 }
}
/* Prepare both halves together, reusing the groove value only when their
 * original coordinate calculations agree exactly. Keep compatibility with
 * deck_artwork/deck_vinyl, including their different floating-point mappings. */
int deck_record_atlas(uint32_t *pixels,int size,double radius){
 if(!pixels || size<1 || size>2048 || !isfinite(radius) || radius<=3.6 || radius>166)return 0;
 double scale=size/360.;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)/scale-180,dy=(y+.5)/scale-180,r=hypot(dx,dy),record=0;int have_record=0;
  uint32_t base=0,tint=0;
  if(r<166){
   if(r>153){
    double shine=artwork_shine(dx,dy,r),directional=(cos(atan2(dy,dx)+2.25)+1)*.5;
    double value=52+directional*63+shine*30+4*cos(r*3.14159265358979323846*3);
    base=artwork_rgba(value,value+4,value+5,255);
    double diffuse,specular;artwork_strobe_light(dx,dy,&diffuse,&specular);
    base=artwork_red_reflection(base,fmin(1,diffuse*.5+specular*(r>163.5?.65:.21))*.86);
   }else if(r>radius){
    double value=19+(fmod(r,.9)<.2?5:0);base=artwork_rgba(value,value+1,value,255);
   }else if(r<3.6)base=artwork_rgba(178,184,184,255);
   else{
    record=artwork_record_value(dx,dy,r,radius,360./size);have_record=1;
    base=artwork_rgba(record,record+3,record+1,255);
   }
  }
  double tx=(x+.5)*360./size-180,ty=(y+.5)*360./size-180;
  double tr=dx==tx && dy==ty?r:hypot(tx,ty);
  if(tr<radius && tr>=3.6){
   double value=145+(have_record && dx==tx && dy==ty?record:artwork_record_value(tx,ty,tr,radius,360./size))*3.1;
   int alpha=(int)fmin(255,(radius-tr)*size/360.*255);
   tint=artwork_rgba(value,value,value,alpha);
  }
  size_t slot=(size_t)y*size*2+x;pixels[slot]=base;pixels[slot+size]=tint;
 }
 return 1;
}
/* Reuse RISOGRAPH's separated groove texture as neutral reflectance. The
 * original platter, atlas dimensions and theme tint remain independent. */
int deck_risograph_record_atlas(uint32_t *pixels,int size,double radius,const uint32_t *source,int tile){
 if(!source || tile!=352 || !deck_record_atlas(pixels,size,radius))return 0;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*360./size-180,dy=(y+.5)*360./size-180,r=hypot(dx,dy);
  if(r>=radius || r<3.6)continue;
  double u=fmax(0,fmin(tile-1,(.5+dx/radius/2.08)*tile-.5));
  double v=fmax(0,fmin(tile-1,(.5+dy/radius/2.08)*tile-.5));
  int x0=(int)u,y0=(int)v,x1=x0<tile-1?x0+1:x0,y1=y0<tile-1?y0+1:y0;
  double fx=u-x0,fy=v-y0,gray[2]={0,0};
  for(int material=1;material<=2;material++){
   const int xx[4]={x0,x1,x0,x1},yy[4]={y0,y0,y1,y1};
   const double weights[4]={(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy};
   for(int k=0;k<4;k++){
    uint32_t color=source[(size_t)yy[k]*tile*3+material*tile+xx[k]];
    int red=(color>>16)&255,green=(color>>8)&255,blue=color&255;
    gray[material-1]+=fmax(red,fmax(green,blue))*weights[k];
   }
  }
  double rim=fmin(1,(radius-r)/2.6),albedo=35+(fmin(255,gray[0]*1.4)-35)*rim;
  size_t slot=(size_t)y*size*2+x;
  pixels[slot+size]=artwork_rgba(albedo,albedo,albedo,pixels[slot+size]>>24);
  double black=7+(gray[1]*.27-7)*rim;
  pixels[slot]=artwork_rgba(black,black+2,black+1,255);
 }
 return 1;
}
static void record_surface_quad(DeckVertex *vertices,int *count,double cx,double cy,double sx,double sy,
                                double left,double top,double right,double bottom,double half,int red,int green,int blue){
 const double points[4][2]={{left,top},{right,top},{right,bottom},{left,bottom}};
 const int order[6]={0,1,2,0,2,3};
 for(int i=0;i<6;i++){
  double x=points[order[i]][0],y=points[order[i]][1];
  vertices[(*count)++]=(DeckVertex){(float)(cx+x*sx),(float)(cy+y*sy),red,green,blue,255,(float)(half+(x+180)/720),(float)((y+180)/360)};
 }
}
/* Omit only pixels covered by fully opaque vinyl. Two texels of margin keep
 * the original base beneath both filtered edges; the spindle stays original. */
int deck_record_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,
                                int size,int red,int green,int blue,int colored){
 if(!vertices || maximum<(colored?54:6) || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) ||
    sx<=0 || sy<=0 || !isfinite(radius) || radius<=3.6 || radius>166 || size<1 || size>2048 ||
    red<0 || red>255 || green<0 || green>255 || blue<0 || blue>255 || colored<0 || colored>1)return 0;
 int count=0;
 double inset=720./size,cut=radius/sqrt(2.)-inset,core=3.6+inset;
 double rim=fmin(180,166+inset),edge=fmin(180,radius+inset);
 if(!colored || cut<=core){
  record_surface_quad(vertices,&count,cx,cy,sx,sy,-rim,-rim,rim,rim,0,255,255,255);
 }else{
  record_surface_quad(vertices,&count,cx,cy,sx,sy,-rim,-rim,-cut,rim,0,255,255,255);
  record_surface_quad(vertices,&count,cx,cy,sx,sy,cut,-rim,rim,rim,0,255,255,255);
  record_surface_quad(vertices,&count,cx,cy,sx,sy,-cut,-rim,cut,-cut,0,255,255,255);
  record_surface_quad(vertices,&count,cx,cy,sx,sy,-cut,cut,cut,rim,0,255,255,255);
  record_surface_quad(vertices,&count,cx,cy,sx,sy,-core,-core,core,core,0,255,255,255);
 }
 if(colored){
  if(edge>=180 || cut<=core)record_surface_quad(vertices,&count,cx,cy,sx,sy,-180,-180,180,180,.5,red,green,blue);
  else{
   /* A circumscribed octagon retains the entire filtered circle while
    * avoiding the transparent corners of its old full-square overlay. */
   double q=(sqrt(2.)-1)*edge;
   const double points[8][2]={{edge,q},{q,edge},{-q,edge},{-edge,q},{-edge,-q},{-q,-edge},{q,-edge},{edge,-q}};
   for(int i=0;i<8;i++)for(int j=0;j<3;j++){
    double x=j?points[(i+j-1)%8][0]:0,y=j?points[(i+j-1)%8][1]:0;
    vertices[count++]=(DeckVertex){(float)(cx+x*sx),(float)(cy+y*sy),red,green,blue,255,(float)(.5+(x+180)/720),(float)((y+180)/360)};
   }
  }
 }
 return count;
}
/* One small, size-independent ARCADE atlas. Left: platter in world mm;
 * right: normalized pressing with padded edges. No per-frame texture work. */
int deck_pixel_material(uint32_t *pixels,int size){
 if(!pixels || size<128 || size>1024 || size%128)return 0;
 double step=size/128.;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double qx=(floor((x+.5)/step)+.5)*step,qy=(floor((y+.5)/step)+.5)*step;
  double dx=qx*360/size-180,dy=qy*360/size-180,r=hypot(dx,dy);uint32_t plate=0,vinyl=0;
  if(r<166){
   int light=dx+dy<0?14:-9,v=19;
   if(r>162)v=35;else if(r>158)v=126+light;else if(r>154)v=58+light;else if(r>150)v=28;
   plate=artwork_rgba(v,v+5,v+13,255);
   if(r<3.6)plate=artwork_rgba(187,203,208,255);
  }
  double nx=qx*2.08/size-1.04,ny=qy*2.08/size-1.04,nr=hypot(nx,ny);
  if(nr<1){
   double groove=fmod(nr*17,1);int v=groove<.26?11:20;
   if(nr>.975)v=9;
   if(nr>.30 && nr<.96){double fan=fabs((nx-ny)/fmax(.001,nr*1.4142135623730951));v+=(int)(pow(fan,8)*3)*3;}
   vinyl=artwork_rgba(v,v+5,v+15,255);
  }
  size_t slot=(size_t)y*size*2+x;pixels[slot]=plate;pixels[slot+size]=vinyl;
 }
 return 1;
}
/* Illustrated themes use a smooth, band-limited pressing in the same normalized UV
 * layout. The fixed light is baked, while its printed sleeve follows audio. */
int deck_print_material(uint32_t *pixels,int size){
 if(!pixels || size<256 || size>1024)return 0;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*360/size-180,dy=(y+.5)*360/size-180,r=hypot(dx,dy);uint32_t plate=0,vinyl=0;
  if(r<166){
   double v=17+(fmod(r,.9)<.2?4:0);
   if(r>153){double directional=(cos(atan2(dy,dx)+2.25)+1)*.5;v=52+directional*63+artwork_shine(dx,dy,r)*30+4*cos(r*9.42477796076938);}
   plate=artwork_rgba(v,v+4,v+5,255);
   if(r>153){double diffuse,specular;artwork_strobe_light(dx,dy,&diffuse,&specular);plate=artwork_red_reflection(plate,fmin(1,diffuse*.5+specular*(r>163.5?.65:.21))*.86);}
   if(r<3.6)plate=artwork_rgba(187,194,194,255);
  }
  double nx=(x+.5)*2.08/size-1.04,ny=(y+.5)*2.08/size-1.04,nr=hypot(nx,ny);
  if(nr<1){
   double fan=pow(fabs(cos(atan2(ny,nx)+.69)),4),groove=sin(nr*603.185789489)*3+sin(nr*1206.371578978)*1.5;
   double v=89+fan*136+artwork_shine(nx,ny,nr)*13+groove;
   const double joins[5]={.411,.557,.716,.855,.962};
   for(int i=0;i<5;i++)if(fabs(nr-joins[i])<.003)v-=13;
   if(nr<.35)v=80+fan*28+groove*.4;
   if(nr>.985)v-=8;
   int alpha=(int)fmin(255,(1-nr)*size/2.08*255);
   vinyl=artwork_rgba(fmin(250,fmax(0,v)),fmin(250,fmax(0,v)),fmin(250,fmax(0,v)),alpha);
  }
  size_t slot=(size_t)y*size*2+x;pixels[slot]=plate;pixels[slot+size]=vinyl;
 }
 return 1;
}

/* The observatory pressing has blue/violet sheen in its cached material. */
int deck_orbital_material(uint32_t *pixels,int size){
 if(!deck_print_material(pixels,size))return 0;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  size_t slot=(size_t)y*size*2+size+x;uint32_t color=pixels[slot];
  if(!(color>>24))continue;
  double nx=(x+.5)*2.08/size-1.04,ny=(y+.5)*2.08/size-1.04;
  double blend=(1+cos(atan2(ny,nx)-.4))*.5,value=(color&255)*.55;
  double red=28+blend*71,green=92-blend*23,blue=142+blend*7;
  pixels[slot]=artwork_rgba(red*value/180,green*value/180,blue*value/180,color>>24);
 }
 return 1;
}

int deck_pixel_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius){
 if(!vertices || maximum<222 || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || !isfinite(radius) || sx<=0 || sy<=0 || radius<=3.6 || radius>153)return 0;
 int count=0;double cut=radius/sqrt(2.)-3;
 record_surface_quad(vertices,&count,cx,cy,sx,sy,-180,-180,-cut,180,0,255,255,255);
 record_surface_quad(vertices,&count,cx,cy,sx,sy,cut,-180,180,180,0,255,255,255);
 record_surface_quad(vertices,&count,cx,cy,sx,sy,-cut,-180,cut,-cut,0,255,255,255);
 record_surface_quad(vertices,&count,cx,cy,sx,sy,-cut,cut,cut,180,0,255,255,255);
 record_surface_quad(vertices,&count,cx,cy,sx,sy,-4,-4,4,4,0,255,255,255);
 const double tau=6.2831853071795864769;
 for(int i=0;i<32;i++){
  double a=i*tau/32,b=(i+1)*tau/32;
  double p[4][2]={{3.6*cos(a),3.6*sin(a)},{(radius+3)*cos(a),(radius+3)*sin(a)},
                  {(radius+3)*cos(b),(radius+3)*sin(b)},{3.6*cos(b),3.6*sin(b)}};
  const int order[6]={0,1,2,0,2,3};
  for(int j=0;j<6;j++){double x=p[order[j]][0],y=p[order[j]][1];
   vertices[count++]=(DeckVertex){(float)(cx+x*sx),(float)(cy+y*sy),255,255,255,255,(float)(.75+x/radius/4.16),(float)(.5+y/radius/2.08)};
  }
 }
 return count;
}
int deck_print_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,int red,int green,int blue){
 if(red<0 || red>255 || green<0 || green>255 || blue<0 || blue>255)return 0;
 int count=deck_pixel_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius);
 for(int i=30;i<count;i++){vertices[i].r=(uint8_t)red;vertices[i].g=(uint8_t)green;vertices[i].b=(uint8_t)blue;}
 return count;
}

int deck_reference_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,int black){
 if(black!=0 && black!=1)return 0;
 int count=deck_pixel_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius);
 for(int i=0;i<count;i++)vertices[i].u=i<30?vertices[i].u*2/3:((black?2:1)+(vertices[i].u*2-1))/3;
 return count;
}

/* UI-only UV rotation and fixed illumination; source motion/audio are untouched. */
int deck_reference_motion_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,int black,double angle){
 if(!isfinite(angle))return 0;
 int count=deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,black);
 double co=cos(angle),si=sin(angle),tile=black?2:1;
 for(int i=30;i<count;i++){
  double x=(vertices[i].u*3-tile-.5)*2.08,y=(vertices[i].v-.5)*2.08;
  vertices[i].u=(float)((tile+.5+(x*co+y*si)/2.08)/3);
  vertices[i].v=(float)(.5+(-x*si+y*co)/2.08);
 }
 return count;
}
/* Full-quality sheen for artwork with baked illumination, including black vinyl.
 * Shared normalized corners are prepared before playback. The stationary light
 * bends with a counter-rotating slope for the direction trial; the rim stays dark. */
#define SHEEN_SECTORS 64
#define SHEEN_RINGS 8
#define SHEEN_VERTICES (SHEEN_SECTORS*SHEEN_RINGS*6)
#define SHEEN_CORNERS ((SHEEN_RINGS+1)*(SHEEN_SECTORS+1))
#define SHEEN_PHASES 128
static float sheen_corners[SHEEN_CORNERS][2];
static uint8_t sheen_light[SHEEN_PHASES+1][SHEEN_CORNERS];
static int sheen_ready;
int deck_prepare_vinyl_sheen(void){
 /* Keep the last two bands unlit so gloss cannot turn the rim pale. */
 const double rings[SHEEN_RINGS+1]={.30,.42,.55,.68,.80,.90,.96,.985,1.0};
 for(int ring=0;ring<=SHEEN_RINGS;ring++)for(int sector=0;sector<=SHEEN_SECTORS;sector++){
  double r=rings[ring],a=sector*6.2831853071795864769/SHEEN_SECTORS;
  int corner=ring*(SHEEN_SECTORS+1)+sector;
  sheen_corners[corner][0]=(float)(r*cos(a));sheen_corners[corner][1]=(float)(r*sin(a));
  double fade=fmax(0,fmin(1,(.985-r)/.04))*fmax(0,fmin(1,(r-.30)/.12));
  for(int phase=0;phase<SHEEN_PHASES;phase++){
   double relative=a-phase*6.2831853071795864769/SHEEN_PHASES;
   /* One broad normal variation bends the fixed lamp's specular fan. Radial
    * falloff makes a curved gloss band rather than a rotating flat gradient. */
   double bend=.23*(.35+.65*r)*sin(relative),light=cos(a+.64+bend);
   double l2=light*light,l4=l2*l2,l8=l4*l4;
   double energy=(26+22*r)*(.80+.20*cos(relative));
   sheen_light[phase][corner]=(uint8_t)lround(fmin(48,energy*l8*l4*l2*fade));
  }
 }
 for(int corner=0;corner<SHEEN_CORNERS;corner++)sheen_light[SHEEN_PHASES][corner]=sheen_light[0][corner];
 sheen_ready=1;return 1;
}
int deck_vinyl_sheen_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle){
 if(!sheen_ready || !vertices || maximum<SHEEN_VERTICES || !isfinite(cx+cy+sx+sy+radius+angle) || sx<=0 || sy<=0 || radius<=3.6)return 0;
 double turn=-angle/6.2831853071795864769;turn-=floor(turn);
 double phase=turn*SHEEN_PHASES;if(phase>=SHEEN_PHASES)phase=0;
 int lower=(int)phase,count=0;double fraction=phase-lower;
 for(int ring=0;ring<SHEEN_RINGS;ring++)for(int sector=0;sector<SHEEN_SECTORS;sector++){
  int a=ring*(SHEEN_SECTORS+1)+sector,b=a+SHEEN_SECTORS+1,indices[6]={a,b,b+1,a,b+1,a+1};
  for(int j=0;j<6;j++){
   int index=indices[j];const float *v=sheen_corners[index];
   int alpha=(int)lround(sheen_light[lower][index]*(1-fraction)+sheen_light[lower+1][index]*fraction);
   vertices[count++]=(DeckVertex){(float)(cx+v[0]*radius*sx),(float)(cy+v[1]*radius*sy),255,255,255,(uint8_t)alpha,0,0};
  }
 }
 return count;
}

/* Fixed illumination and RISOGRAPH/ORBITAL relief responses are prepared before playback.
 * The Full direction trial reverses only the normal response, not pressing UVs. */
#define REFERENCE_SECTORS 64
#define REFERENCE_RINGS 24
#define REFERENCE_VERTICES (30+REFERENCE_SECTORS*REFERENCE_RINGS*6)
static DeckVertex reference_lit_cache[8][3][REFERENCE_VERTICES-30];
/* One broad, smooth height variation, stored at shared mesh corners. No new texture,
 * geometry, allocation or render pass is needed during playback. */
#define REFERENCE_CORNERS ((REFERENCE_RINGS+1)*(REFERENCE_SECTORS+1))
static float reference_relief[8][3][REFERENCE_CORNERS][3][2];
static uint16_t reference_corner[REFERENCE_VERTICES-30];
static int reference_lit_ready;
static int reference_lighting_slots=4;
static const double reference_radii[3]={87.3,125.4,150.8};
static DeckVertex reference_lit_point(const uint32_t *light,int slot,double radius,double distance,double angle){
 double x=distance*cos(angle),y=distance*sin(angle);
 double u=.5+x/radius/2.08,v=.5+y/radius/2.08;
 double lx=fmax(0,fmin(247,u*248-.5)),ly=fmax(0,fmin(247,v*248-.5));
 int x0=(int)lx,y0=(int)ly,x1=x0<247?x0+1:x0,y1=y0<247?y0+1:y0;double fx=lx-x0,fy=ly-y0;
 int offset=slot/2*248*496+slot%2*248;uint8_t rgb[3];
 for(int c=0;c<3;c++){
  int shift=16-c*8;
  double a=((light[offset+y0*496+x0]>>shift)&255)*(1-fx)+((light[offset+y0*496+x1]>>shift)&255)*fx;
  double b=((light[offset+y1*496+x0]>>shift)&255)*(1-fx)+((light[offset+y1*496+x1]>>shift)&255)*fx;
  rgb[c]=(uint8_t)lround(a*(1-fy)+b*fy);
 }
 return (DeckVertex){(float)x,(float)y,rgb[0],rgb[1],rgb[2],255,(float)((1+u)/3),(float)v};
}
static void reference_prepare_relief(const uint32_t *light,int slot,int size_index){
 double radius=reference_radii[size_index],step=radius*2.08*3/248;
 for(int ring=0;ring<=REFERENCE_RINGS;ring++)for(int sector=0;sector<=REFERENCE_SECTORS;sector++){
  double angle=sector*6.2831853071795864769/REFERENCE_SECTORS;
  double distance=3.6+(radius+3-3.6)*ring/REFERENCE_RINGS;
  double co=cos(angle),si=sin(angle),x=distance*co,y=distance*si,r=distance/radius;
  DeckVertex samples[4];const double dx[4]={step,-step,0,0},dy[4]={0,0,step,-step};
  for(int j=0;j<4;j++)samples[j]=reference_lit_point(light,slot,radius,hypot(x+dx[j],y+dy[j]),atan2(y+dy[j],x+dx[j]));
  double gx[3]={(samples[0].r-samples[1].r)/6.,(samples[0].g-samples[1].g)/6.,(samples[0].b-samples[1].b)/6.};
  double gy[3]={(samples[2].r-samples[3].r)/6.,(samples[2].g-samples[3].g)/6.,(samples[2].b-samples[3].b)/6.};
  /* A single broad rise/fall turns once per revolution. Its radial and
   * tangential slopes bend the stationary light without moving geometry. */
  double height=.010*r*r*(1-.55*r),derivative=.010*(2*r-1.65*r*r);
  double phase=angle+slot*.7,ca=cos(phase),sa=sin(phase);
  for(int c=0;c<3;c++){
   double radial=gx[c]*co+gy[c]*si,tangent=-gx[c]*si+gy[c]*co;
   double a=900*radial*derivative,b=-900*height*tangent/r;
   float *out=reference_relief[slot][size_index][ring*(REFERENCE_SECTORS+1)+sector][c];
   out[0]=(float)(a*ca+b*sa);out[1]=(float)(a*sa-b*ca);
  }
 }
}
/* Fixed 496-pixel stride; size is the height of two, three or four 248-pixel rows. */
int deck_reference_prepare_lighting(const uint32_t *light,int size){
 if(!light || (size!=496 && size!=744 && size!=992))return 0;
 reference_lighting_slots=size/248*2;
 for(int slot=0;slot<reference_lighting_slots;slot++)for(int size_index=0;size_index<3;size_index++){
  double radius=reference_radii[size_index];int count=0;
  for(int ring=0;ring<REFERENCE_RINGS;ring++)for(int sector=0;sector<REFERENCE_SECTORS;sector++){
   double a=sector*6.2831853071795864769/REFERENCE_SECTORS,b=(sector+1)*6.2831853071795864769/REFERENCE_SECTORS;
   double inner=3.6+(radius+3-3.6)*ring/REFERENCE_RINGS,outer=3.6+(radius+3-3.6)*(ring+1)/REFERENCE_RINGS;
   DeckVertex points[4]={reference_lit_point(light,slot,radius,inner,a),reference_lit_point(light,slot,radius,outer,a),reference_lit_point(light,slot,radius,outer,b),reference_lit_point(light,slot,radius,inner,b)};
   const int order[6]={0,1,2,0,2,3};
   for(int j=0;j<6;j++){
    int corner=order[j],rr=ring+(corner==1 || corner==2),ss=sector+(corner>=2);
    reference_corner[count]=(uint16_t)(rr*(REFERENCE_SECTORS+1)+ss);
    reference_lit_cache[slot][size_index][count++]=points[corner];
   }
  }
 }
 for(int slot=0;slot<reference_lighting_slots;slot++)for(int ri=0;ri<3;ri++)reference_prepare_relief(light,slot,ri);
 reference_lit_ready=1;return 1;
}
static int reference_lighting_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int slot,int relief){
 if(!reference_lit_ready || !vertices || maximum<REFERENCE_VERTICES || !isfinite(angle) || slot<0 || slot>=reference_lighting_slots)return 0;
 int size_index=-1;for(int i=0;i<3;i++)if(fabs(radius-reference_radii[i])<1e-6)size_index=i;
 if(size_index<0 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,0))return 0;
 double co=cos(angle),si=sin(angle);
 float response[REFERENCE_CORNERS][3];
 if(relief){
  double phase[2]={co,-si};
  for(int j=0;j<REFERENCE_CORNERS;j++)for(int c=0;c<3;c++){
   const float *a=reference_relief[slot][size_index][j][c];
   double delta=a[0]*phase[0]+a[1]*phase[1];
   response[j][c]=(float)fmax(-18,fmin(18,delta));
  }
 }
 for(int i=0;i<REFERENCE_VERTICES-30;i++){
  DeckVertex v=reference_lit_cache[slot][size_index][i];double x=v.x/radius,y=v.y/radius;
  if(relief){
   const float *delta=response[reference_corner[i]];
   v.r=(uint8_t)fmax(0,fmin(255,v.r+delta[0]+.5));
   v.g=(uint8_t)fmax(0,fmin(255,v.g+delta[1]+.5));
   v.b=(uint8_t)fmax(0,fmin(255,v.b+delta[2]+.5));
  }
  v.x=(float)(cx+v.x*sx);v.y=(float)(cy+v.y*sy);
  v.u=(float)((1.5+(x*co+y*si)/2.08)/3);v.v=(float)(.5+(-x*si+y*co)/2.08);
  vertices[i+30]=v;
 }
 return REFERENCE_VERTICES;
}
/* Keep the original API/path as the default. Relief is opt-in per draw. */
int deck_reference_lit_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int slot){
 return reference_lighting_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,slot,0);
}
int deck_reference_relief_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int slot){
 return reference_lighting_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,slot,1);
}
/* Performance keeps full-resolution textures, the 64-sector silhouette and
 * exact camera/UV mapping. Radial interpolation uses coarse inner bands, retaining all four outer
 * lighting rings to prevent the white outside-map value bleeding inward. */
#define REFERENCE_FAST_RINGS (REFERENCE_RINGS/4+3)
#define REFERENCE_FAST_VERTICES (30+REFERENCE_SECTORS*REFERENCE_FAST_RINGS*6)
int deck_reference_fast_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int slot){
 if(!reference_lit_ready || !vertices || maximum<REFERENCE_FAST_VERTICES || !isfinite(angle) || slot<0 || slot>=reference_lighting_slots)return 0;
 int ri=-1;for(int j=0;j<3;j++)if(fabs(radius-reference_radii[j])<1e-6)ri=j;
 if(ri<0 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,0))return 0;
 double co=cos(angle),si=sin(angle);int count=30;
 for(int ring=0;ring<REFERENCE_RINGS;){
  int step=ring<REFERENCE_RINGS-4?4:1;
  for(int sector=0;sector<REFERENCE_SECTORS;sector++){
   const DeckVertex *inner=reference_lit_cache[slot][ri]+(ring*REFERENCE_SECTORS+sector)*6;
   const DeckVertex *outer=reference_lit_cache[slot][ri]+((ring+step-1)*REFERENCE_SECTORS+sector)*6;
   DeckVertex points[4]={inner[0],outer[1],outer[2],inner[5]};const int order[6]={0,1,2,0,2,3};
   for(int j=0;j<6;j++){
    DeckVertex v=points[order[j]];double x=v.x/radius,y=v.y/radius;
    v.x=(float)(cx+v.x*sx);v.y=(float)(cy+v.y*sy);
    v.u=(float)((1.5+(x*co+y*si)/2.08)/3);v.v=(float)(.5+(-x*si+y*co)/2.08);
    vertices[count++]=v;
   }
  }
  ring+=step;
 }
 return count;
}
/* Match RISOGRAPH's rotating grain and lighting while preserving heritage
 * platter UVs and each palette's pressing colors. No extra surface pass. */
int deck_heritage_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int slot,int red,int green,int blue,int full){
 if(red<0 || red>255 || green<0 || green>255 || blue<0 || blue>255 || slot<0 || slot>1 || (full!=0 && full!=1))return 0;
 int count=full?deck_reference_relief_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,slot):deck_reference_fast_vertices(vertices,maximum,cx,cy,sx,sy,radius,angle,slot);
 if(!count)return 0;
 DeckVertex platter[54];
 if(!deck_record_surface_vertices(platter,54,cx,cy,sx,sy,radius,2048,red,green,blue,1))return 0;
 for(int j=0;j<30;j++)vertices[j]=platter[j];
 for(int j=30;j<count;j++){
  DeckVertex *v=vertices+j;int light=v->r>v->g?v->r:v->g;if(v->b>light)light=v->b;
  v->r=(uint8_t)(light*red/255);v->g=(uint8_t)(light*green/255);v->b=(uint8_t)(light*blue/255);
  v->u=(float)(.75+(v->u*3-1.5)*radius*2.08/720);
  v->v=(float)(.5+(v->v-.5)*radius*2.08/360);
 }
 return count;
}

int deck_reference_apply_lighting_slots(uint32_t *material,const uint32_t *light,int size,int slot,int slots){
 if(!material || !light || size!=352 || (slots!=4 && slots!=6 && slots!=8) || slot<0 || slot>=slots)return 0;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  uint32_t *p=material+(size_t)y*size*3+size+x;unsigned a=*p>>24;
  int lx=slot%2*248+(int)((x+.5)*248/size),ly=slot/2*248+(int)((y+.5)*248/size);uint32_t l=light[ly*496+lx];
  unsigned r=(((*p>>16)&255)*((l>>16)&255)+127)/255,g=(((*p>>8)&255)*((l>>8)&255)+127)/255,b=((*p&255)*(l&255)+127)/255;
  *p=(a<<24)|(r<<16)|(g<<8)|b;
 }
 return 1;
}
/* Retain the four-map ABI for independent/older callers. */
int deck_reference_apply_lighting(uint32_t *material,const uint32_t *light,int size,int slot){
 return deck_reference_apply_lighting_slots(material,light,size,slot,4);
}
static int pixel_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom,double xmin,double xmax){
 if(!vertices || maximum<768 || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || !isfinite(angle) || sx<=0 || sy<=0)return 0;
 static double unit[2][64][2];static unsigned phase_offset[2][64];static uint8_t light[2][2048][3];static int ready;
 const double tau=6.2831853071795864769;
 if(!ready){
  for(int row=0;row<2;row++){
   double radius=160-row*5;
   for(int i=0;i<64;i++){double a=(i+row*.5)*tau/64;unit[row][i][0]=cos(a);unit[row][i][1]=sin(a);phase_offset[row][i]=(unsigned)lrint(a*2048/tau);}
   for(int i=0;i<2048;i++){
    double a=i*tau/2048,diffuse,specular;artwork_strobe_light(radius*cos(a),radius*sin(a),&diffuse,&specular);
    double v=154+23*cos(a+2.25),energy=diffuse*.7+specular;
    light[row][i][0]=(uint8_t)fmin(255,v+energy*220);
    light[row][i][1]=(uint8_t)fmin(255,v+4+energy*20);
    light[row][i][2]=(uint8_t)fmin(255,v+13+energy*5);
   }
  }ready=1;
 }
 double co=cos(angle),si=sin(angle),grid=fmax(1,round(fmin(sx,sy)*2.8));unsigned phase=(unsigned)lrint((fmod(angle,tau)+tau)*2048/tau);int count=0;
 for(int row=0;row<2;row++)for(int i=0;i<64;i++){
  double r=160-row*5,dx=(unit[row][i][0]*co-unit[row][i][1]*si)*r,dy=(unit[row][i][0]*si+unit[row][i][1]*co)*r;
  double x=round((cx+dx*sx)/grid)*grid,y=round((cy+dy*sy)/grid)*grid;
  if(x<xmin || x>xmax || y<top-4 || y>bottom+4)continue;
  const uint8_t *rgb=light[row][(phase+phase_offset[row][i])&2047];double half=grid*.5;
  const double p[4][2]={{x-half,y-half},{x+half,y-half},{x+half,y+half},{x-half,y+half}};const int order[6]={0,1,2,0,2,3};
  for(int j=0;j<6;j++){int k=order[j];vertices[count++]=(DeckVertex){(float)p[k][0],(float)p[k][1],rgb[0],rgb[1],rgb[2],255,0,0};}
 }
 return count;
}


int deck_pixel_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom){
 return pixel_strobe_vertices(vertices,maximum,cx,cy,sx,sy,angle,top,bottom,-4,1028);
}

/* Per-assembly lamp geometry. Prepare once from the source skin's aperture. */
#define LAMP_SLOTS 38
#define LAMP_SECTORS 64
#define LAMP_RING_VERTICES (LAMP_SECTORS*3*6)
static uint8_t lamp_colors[LAMP_SLOTS][6][2048][3];
static DeckVertex lamp_reflections[LAMP_SLOTS][LAMP_RING_VERTICES];
static uint8_t lamp_ready[LAMP_SLOTS];
static void lamp_energy(double lampx,double lampy,double x,double y,double *diffuse,double *specular){
 double r=hypot(x,y),lx=lampx-x,ly=lampy-y,lz=4,d=hypot(hypot(lx,ly),lz);
 double ux=lx/d,uy=ly/d,uz=lz/d,nx=x/fmax(1,r)*.72,ny=y/fmax(1,r)*.72,nz=.694;
 double beam=pow(fmax(0,(lx*lampx+ly*lampy)/(d*hypot(lampx,lampy))),12),falloff=2900/(d*d+700)*beam,half=hypot(hypot(ux,uy),uz+1);
 *diffuse=falloff*fmax(0,nx*ux+ny*uy+nz*uz);
 *specular=falloff*pow(fmax(0,(nx*ux+ny*uy+nz*(uz+1))/half),36);
}
int deck_prepare_assembly_lamp(int slot,double lampx,double lampy){
 if(slot<0 || slot>=LAMP_SLOTS || !isfinite(lampx+lampy) || hypot(lampx,lampy)<170 || hypot(lampx,lampy)>270)return 0;
 const double tau=6.2831853071795864769;
 for(int row=0;row<6;row++)for(int i=0;i<2048;i++){
  double radius=row<4?164-row*2.7:160-(row-4)*5,a=i*tau/2048,di,sp;lamp_energy(lampx,lampy,radius*cos(a),radius*sin(a),&di,&sp);
  double v=(row<4 && row==1?192:row<4?138:154)+(row<4?25:23)*cos(a+2.25),amount=fmin(.92,di*.7+sp);
  /* A red emitter increases red and suppresses neutral white, rather than
   * clipping red to white/pink and creating two displaced saturation peaks. */
  lamp_colors[slot][row][i][0]=(uint8_t)lround(v+(255-v)*amount);
  lamp_colors[slot][row][i][1]=(uint8_t)lround((v+4)*(1-amount)+(slot>=36?170:32)*amount);
  lamp_colors[slot][row][i][2]=(uint8_t)lround((v+(row<4?0:13))*(1-amount)+(slot>=36?28:10)*amount);
 }
 int count=0;const int order[6]={0,1,2,0,2,3};
 for(int ring=0;ring<3;ring++)for(int sector=0;sector<LAMP_SECTORS;sector++){
  DeckVertex points[4];
  for(int j=0;j<4;j++){
   double radius=154+(ring+(j==1 || j==2))*4,a=(sector+(j>=2))*tau/LAMP_SECTORS,di,sp;
   lamp_energy(lampx,lampy,radius*cos(a),radius*sin(a),&di,&sp);
   double fade=radius<=154 || radius>=166?0:1,energy=fmin(.60,(di*.22+sp*.6)*fade);
   points[j]=(DeckVertex){(float)(radius*cos(a)),(float)(radius*sin(a)),255,(uint8_t)(slot>=36?170:34),(uint8_t)(slot>=36?28:8),(uint8_t)lround(energy*255),4094.5f/4096,4094.5f/4096};
  }
  for(int j=0;j<6;j++)lamp_reflections[slot][count++]=points[order[j]];
 }
 lamp_ready[slot]=1;return 1;
}
int deck_clipped_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom,int slot,int pixel,int left,int right){
 if(slot<0 || slot>=LAMP_SLOTS || !lamp_ready[slot] || (pixel!=0 && pixel!=1))return 0;
 /* The tangent and radius span at most 1.45*sx horizontally. Allow
  * for pixel floors, snapped squares and rounding at the clip boundary.
  * Preserve the original screen-edge test even under extreme zoom. */
 if(left>=right)return 0;
 double margin=2*sx+2;
 double xmin=left>0?fmax(-4,left-margin):-4;
 double xmax=right<1024?fmin(1028,right+margin):1028;
 if(!pixel)return strobe_vertices(vertices,maximum,cx,cy,sx,sy,angle,top,bottom,xmin,xmax,lamp_colors[slot]);
 int count=pixel_strobe_vertices(vertices,maximum,cx,cy,sx,sy,angle,top,bottom,xmin,xmax);
 for(int i=0;i<count;i+=6){
  const uint8_t *rgb=strobe_color(vertices+i,cx,cy,sx,sy,1,lamp_colors[slot]);
  for(int j=0;j<6;j++){vertices[i+j].r=rgb[0];vertices[i+j].g=rgb[1];vertices[i+j].b=rgb[2];}
 }
 return count;
}
int deck_assembly_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom,int slot,int pixel){
 return deck_clipped_strobe_vertices(vertices,maximum,cx,cy,sx,sy,angle,top,bottom,slot,pixel,0,1024);
}
int deck_append_lamp_reflection(DeckVertex *vertices,int maximum,int count,double cx,double cy,double sx,double sy,int slot){
 if(!vertices || !isfinite(cx+cy+sx+sy) || sx<=0 || sy<=0 || count<0 || maximum-count<LAMP_RING_VERTICES || slot<0 || slot>=LAMP_SLOTS || !lamp_ready[slot])return 0;
 for(int i=0;i<LAMP_RING_VERTICES;i++){DeckVertex v=lamp_reflections[slot][i];v.x=(float)(cx+v.x*sx);v.y=(float)(cy+v.y*sy);vertices[count+i]=v;}
 return count+LAMP_RING_VERTICES;
}
/* Shared platter UVs address the mat half of the source atlas. The
 * fixed reflection uses the isolated white patch in the cropped mat. */
int deck_shared_support(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,int slot){
 if(maximum<30+LAMP_RING_VERTICES || slot<0 || slot>=LAMP_SLOTS || !lamp_ready[slot])return 0;
 if(deck_record_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,2048,255,255,255,1)!=54)return 0;
 for(int i=0;i<30;i++)vertices[i].u*=2;
 int count=deck_append_lamp_reflection(vertices,maximum,30,cx,cy,sx,sy,slot);
 for(int i=30;i<count;i++)vertices[i].u=vertices[i].v=2046.5f/2048;
 return count;
}
int deck_neutral_record_atlas(uint32_t *pixels,int size,double radius){
 artwork_neutral_lamp=1;int ok=deck_record_atlas(pixels,size,radius);artwork_neutral_lamp=0;return ok;
}
int deck_neutral_reference_platter(uint32_t *pixels,int size,int pixel){
 if(!pixels || size!=352 || (pixel!=0 && pixel!=1))return 0;
 uint32_t *base=malloc(512*1024*4);if(!base)return 0;
 artwork_neutral_lamp=1;int ok=pixel?deck_pixel_material(base,512):deck_print_material(base,512);artwork_neutral_lamp=0;
 if(ok)for(int y=0;y<size;y++)for(int x=0;x<size;x++)pixels[y*size+x]=base[(int)((y+.5)*512/size)*1024+(int)((x+.5)*512/size)];
 free(base);return ok;
}
void deck_label_style(uint32_t *pixels,int size,int style){
 if(!pixels || size<1)return;
 if(style<0 || style>4)style=0;
 const int paper[5][3]={{211,181,137},{154,193,154},{242,152,42},{234,233,221},{29,43,69}};
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double xx=(x+.5)*216./size-108,yy=(y+.5)*216./size-108,r=hypot(xx,yy);uint32_t color=0;
  if(r>7 && r<=104){
   int shade=((r>99 && r<101)||(r>35 && r<36))?-25:0,grain=(x*13+y*19)%7-3;
   int red=paper[style][0],green=paper[style][1],blue=paper[style][2];
   if(style==1 && ((yy< -22 && yy> -29)||(yy>65 && yy<76))){red=34;green=91;blue=64;}
   if(style==2 && yy< -31 && ((int)floor((atan2(yy,xx)+3.141592653589793)*12))%2){red=224;green=91;blue=40;}
   if(style==3 && r>84 && r<87){red=67;green=93;blue=123;}
   if(style==4 && ((r>88 && r<92)||(yy>45 && yy<48))){red=105;green=174;blue=174;}
   color=artwork_rgba(red+shade+grain,green+shade+grain,blue+shade+grain,(int)fmin(255,(104-r)*size/216.*255));
  }
  pixels[y*size+x]=color;
 }
}
void deck_label(uint32_t *pixels,int size){deck_label_style(pixels,size,0);}
void deck_scope_points(const int16_t *peaks,int columns,int channel,int left,int baseline,double gain,int minimum,int maximum,int32_t *points){
 for(int i=0;i<columns;i++)for(int peak=0;peak<2;peak++){
  points[i*4+peak*2]=left+i;
  points[i*4+peak*2+1]=(int32_t)fmax(minimum,fmin(maximum,baseline-peaks[i*4+channel*2+peak]/32768.0*gain));
 }
}
/* Stereo-preserving two-pixel envelopes: aggregate both columns before
 * projection so short transients cannot disappear. SDL_Rect ABI is four ints. */
int deck_scope_envelopes(const int16_t *peaks,int columns,int channel,int left,int baseline,double gain,int minimum,int maximum,int vertical,int32_t *rects){
 if(!peaks || !rects || columns<1 || channel<0 || channel>1 || maximum<=minimum || !isfinite(gain) || gain<0)return 0;
 int count=0;
 for(int i=0;i<columns;i+=2){
  int end=i+2<columns?i+2:columns,lo=32767,hi=-32768;
  for(int j=i;j<end;j++){int a=peaks[j*4+channel*2],b=peaks[j*4+channel*2+1];if(a<lo)lo=a;if(b>hi)hi=b;}
  int y0=(int)fmax(minimum,fmin(maximum-1,baseline-hi/32768.0*gain));
  int y1=(int)fmax(y0+1,fmin(maximum,baseline-lo/32768.0*gain));
  int32_t *r=rects+count++*4;
  r[0]=vertical?y0:left+i;r[1]=vertical?left+i:y0;r[2]=vertical?y1-y0:end-i;r[3]=vertical?end-i:y1-y0;
 }
 return count;
}
/* Identical four-pixel mono shapes to the Simple style, generated natively. */
int deck_scope_solid(const int16_t *peaks,int columns,int left,int top,int width,int height,double gain,int vertical,int32_t *rects){
 if(!peaks || !rects || columns<1 || width<1 || height<1 || !isfinite(gain) || gain<0)return 0;
 int length=vertical?height:width;if(length>columns)length=columns;
 double center=vertical?left+width/2.:top+height/2.,extent=(vertical?width:height)/2.;int count=0;
 for(int first=0;first<length;first+=4){
  int end=first+4<length?first+4:length,peak=0;
  for(int j=first*4;j<end*4;j++){int value=peaks[j];if(value<0)value=-value;if(value>peak)peak=value;}
  double half=fmin(extent,fmax(.5,peak/32768.*extent*gain));int32_t *r=rects+count++*4;
  r[0]=vertical?(int)(center-half):left+first;r[1]=vertical?top+first:(int)(center-half);
  r[2]=vertical?(int)(half*2):end-first;r[3]=vertical?end-first:(int)(half*2);
 }
 return count;
}
/* Pre-reduced mono peaks retain the existing integer rectangle rounding. */
int deck_scope_mono(const int32_t *peaks,int columns,int left,int top,int width,int height,double gain,int vertical,int32_t *rects){
 if(!peaks || !rects || columns<1 || width<1 || height<1 || !isfinite(gain) || gain<0)return 0;
 int length=vertical?height:width;if(length>columns)length=columns;
 double center=vertical?left+width/2.:top+height/2.,extent=(vertical?width:height)/2.;int count=0;
 for(int first=0;first<length;first+=4){
  int end=first+4<length?first+4:length,peak=peaks[first/4];
  double half=fmin(extent,fmax(.5,peak/32768.*extent*gain));int32_t *r=rects+count++*4;
  r[0]=vertical?(int)(center-half):left+first;r[1]=vertical?top+first:(int)(center-half);
  r[2]=vertical?(int)(half*2):end-first;r[3]=vertical?end-first:(int)(half*2);
 }
 return count;
}
void deck_scope_points_vertical(const int16_t *peaks,int columns,int channel,int top,int baseline,double gain,int minimum,int maximum,int32_t *points){
 deck_scope_points(peaks,columns,channel,top,baseline,gain,minimum,maximum,points);
 for(int i=0;i<columns*2;i++){int32_t time=points[i*2];points[i*2]=points[i*2+1];points[i*2+1]=time;}
}
#endif
