/* SPDX-License-Identifier: MIT */
#ifndef CUTGLASS_GRAPHICS_H
#define CUTGLASS_GRAPHICS_H
static uint32_t artwork_rgba(double r,double g,double b,int a){return ((uint32_t)a<<24)|((uint32_t)r<<16)|((uint32_t)g<<8)|(uint32_t)b;}
static double artwork_shine(double dx,double dy,double radius){double a=fabs((dx+dy)/(fmax(1,radius)*1.4142135623730951));double a2=a*a,a4=a2*a2,a8=a4*a4;return a8*a8*a8;}
/* SDL-compatible colored vertices. UI-thread owned, with no render-time allocation. */
typedef struct {float x,y;uint8_t r,g,b,a;float u,v;} DeckVertex;
_Static_assert(sizeof(DeckVertex)==20,"Graphics vertex ABI");
unsigned deck_strobe_vertex_size(void){return sizeof(DeckVertex);}
int deck_strobe_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double angle,int top,int bottom){
 if(!vertices || maximum<6 || !isfinite(cx) || !isfinite(cy) || !isfinite(sx) || !isfinite(sy) || !isfinite(angle) || sx<=0 || sy<=0)return 0;
 static double directions[4][220][2];static int ready;
 const double tau=6.2831853071795864769;
 if(!ready){for(int row=0;row<4;row++)for(int i=0;i<220;i++){double a=(i+(row%2)*.5)*tau/220;directions[row][i][0]=cos(a);directions[row][i][1]=sin(a);}ready=1;}
 double co=cos(angle),si=sin(angle);int count=0;
 for(int row=0;row<4;row++)for(int i=0;i<220;i++){
  double ca=directions[row][i][0]*co-directions[row][i][1]*si;
  double sa=directions[row][i][0]*si+directions[row][i][1]*co,radius=160.2+row*1.35;
  double x=cx+radius*ca*sx,y=cy+radius*sa*sy;
  if(x< -4 || x>1028 || y<top-4 || y>bottom+4)continue;
  double tx=-sa*sx*.225,ty=ca*sy*.225,rx=ca*sx*.14,ry=sa*sy*.14;
  double width=2*hypot(tx,ty),height=2*hypot(rx,ry),alpha=1;
  // Preserve subpixel marker area with a one-pixel footprint rather than
  // keeping constant-sized dots as the real-world camera zooms out.
  if(width<1){tx/=width;ty/=width;alpha*=width;}
  if(height<1){rx/=height;ry/=height;alpha*=height;}
  double corners[4][2]={{x+tx+rx,y+ty+ry},{x-tx+rx,y-ty+ry},{x-tx-rx,y-ty-ry},{x+tx-rx,y+ty-ry}};
  const int order[6]={0,1,2,0,2,3};int red=row==1?209:133,green=row==1?214:142,blue=row==1?211:137;
  if(count+6>maximum)return count;
  for(int j=0;j<6;j++){int k=order[j];vertices[count++]=(DeckVertex){(float)corners[k][0],(float)corners[k][1],red,green,blue,(uint8_t)lrint(alpha*255),0,0};}
 }
 return count;
}
void deck_metal(uint32_t *pixels,int width,int height){
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  double metal=166+(x*7+y*3)%9-4+10*sin(y*.003);
  pixels[y*width+x]=artwork_rgba(metal,metal+3,metal+1,255);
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
   if(r>(physical?159:481)){
    value=physical?42+shine*50+4*cos(r*3.14159265358979323846*3):55+shine*65+10*cos(r*3.14159265358979323846);
    color=artwork_rgba(value,value+4,value+5,255);
   }else if(r>(physical?record_radius:459)){
    value=19+(fmod(r,physical?.9:4)<(physical?.2:1)?5:0);color=artwork_rgba(value,value+1,value,255);
   }else if(physical && r<3.6){
    color=artwork_rgba(178,184,184,255);
   }else{
    double groove=fmod(r,physical?.35:3.8)<(physical?.07:.8)?4:0;
    value=17+shine*19+groove+1.5*sin(r*(physical?.8:.18));color=artwork_rgba(value,value+3,value+4,255);
   }
  }
  pixels[y*width+x]=color;
 }
}
/* Neutral groove material for GPU tinting. The platter and spindle stay original. */
void deck_vinyl(uint32_t *pixels,int size,double radius){
 if(!pixels || size<1 || !isfinite(radius) || radius<=3.6 || radius>166)return;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*360./size-180,dy=(y+.5)*360./size-180,r=hypot(dx,dy);
  if(r>=radius || r<3.6){pixels[y*size+x]=0;continue;}
  double groove=fmod(r,.35)<.07?-9:0;
  double value=172+artwork_shine(dx,dy,r)*65+groove+2*sin(r*.8);
  if(r>radius-1.2)value-=18;
  int alpha=(int)fmin(255,(radius-r)*size/360.*255);
  pixels[y*size+x]=artwork_rgba(value,value,value,alpha);
 }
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
void deck_scope_points_vertical(const int16_t *peaks,int columns,int channel,int top,int baseline,double gain,int minimum,int maximum,int32_t *points){
 deck_scope_points(peaks,columns,channel,top,baseline,gain,minimum,maximum,points);
 for(int i=0;i<columns*2;i++){int32_t time=points[i*2];points[i*2]=points[i*2+1];points[i*2+1]=time;}
}
#endif
