/* SPDX-License-Identifier: MIT
 * Builder-only bilinear resampling and the existing sleeve transparency mask. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "../app/graphics.h"
#include "pressed-control.h"
static double bounded(double value,double low,double high){return fmax(low,fmin(high,value));}
static int is_text(const unsigned char *p,int light){
 int lo=p[0],hi=p[0];for(int c=1;c<3;c++){if(p[c]<lo)lo=p[c];if(p[c]>hi)hi=p[c];}
 return light?lo>90 && hi-lo<110:hi<190 && hi-lo<70;
}
static void clean_text(unsigned char *pixels,int sw,int sh,int x0,int y0,int w,int h,int light){
 unsigned char *original=malloc((size_t)sw*sh*4);if(!original)return;
 for(size_t i=0;i<(size_t)sw*sh*4;i++)original[i]=pixels[i];
 for(int y=y0;y<y0+h;y++)for(int x=x0;x<x0+w;x++){
  if(x<0 || y<0 || x>=sw || y>=sh || !is_text(original+((size_t)y*sw+x)*4,light))continue;
  int done=0;
  for(int r=1;r<=12 && !done;r++)for(int dy=-r;dy<=r && !done;dy++)for(int dx=-r;dx<=r;dx++){
   if(abs(dx)!=r && abs(dy)!=r)continue;
   int xx=x+dx,yy=y+dy;if(xx<0 || yy<0 || xx>=sw || yy>=sh)continue;
   const unsigned char *sample=original+((size_t)yy*sw+xx)*4;
   if(is_text(sample,light))continue;
   for(int c=0;c<4;c++)pixels[((size_t)y*sw+x)*4+c]=sample[c];
   done=1;break;
  }
 }
 free(original);
}
static void source_rgb(const unsigned char *source,int sw,int sh,double x,double y,int nearest,double rgb[3]){
 x=bounded(x,0,sw-1);y=bounded(y,0,sh-1);
 int x0=(int)x,y0=(int)y,x1=x0+1<sw?x0+1:x0,y1=y0+1<sh?y0+1:y0;
 if(nearest){x0=x1=(int)round(x);y0=y1=(int)round(y);}
 double fx=x-x0,fy=y-y0;
 for(int c=0;c<3;c++)rgb[c]=(source[((size_t)y0*sw+x0)*4+c]*(1-fx)+source[((size_t)y0*sw+x1)*4+c]*fx)*(1-fy)+(source[((size_t)y1*sw+x0)*4+c]*(1-fx)+source[((size_t)y1*sw+x1)*4+c]*fx)*fy;
}
static int reference_material(FILE *out,const unsigned char *source,int sw,int sh,int size,int pixel,double cx,double cy,double pr,double label,int separated,int lighting){
 if(size<(lighting?128:256) || size>1024 || !isfinite(pr) || pr<=0)return 0;
 uint32_t *base=malloc((size_t)512*512*2*4);if(!base)return 0;
 if(!(pixel?deck_pixel_material(base,512):deck_print_material(base,512))){free(base);return 0;}
 /* Find the baked scratch marker rather than baking a second, stationary one.
  * Its narrow light ray is sampled outside the label and removed locally. */
 double radius=pr*150.8/166,marker=0,best=0;
 for(int i=0;i<1440;i++){
  double angle=i*6.2831853071795864769/1440,score=0;
  for(int j=0;j<24;j++){
   double rr=label+9+(radius-label-17)*j/23,rgb[3];source_rgb(source,sw,sh,cx+cos(angle)*rr,cy+sin(angle)*rr,pixel,rgb);
   double lo=fmin(rgb[0],fmin(rgb[1],rgb[2]));if(lo>105)score+=lo-105;
  }
  if(score>best){best=score;marker=angle;}
 }
 for(int y=0;y<size;y++)for(int tile=0;tile<(lighting?1:3);tile++)for(int x=0;x<size;x++){
  uint32_t color=0;
  if(!tile && !lighting){int xx=(int)((x+.5)*512/size),yy=(int)((y+.5)*512/size);color=base[(size_t)yy*1024+xx];}
  else{
   double nx=(x+.5)*2.08/size-1.04,ny=(y+.5)*2.08/size-1.04,nr=hypot(nx,ny);
   if(nr<1){
    double angle=atan2(ny,nx),rr=fmax(nr*radius,label+10),rgb[3];
    source_rgb(source,sw,sh,cx+cos(angle)*rr,cy+sin(angle)*rr,pixel,rgb);
    double low=fmin(rgb[0],fmin(rgb[1],rgb[2]));
    if((best>300 && fabs(sin(angle-marker))*rr<(pixel?3.5:2.5) && cos(angle-marker)>0) || low>(pixel?80:130)){
     double a[3],b[3],da=(pixel?9:6)/rr;
     source_rgb(source,sw,sh,cx+cos(angle-da)*rr,cy+sin(angle-da)*rr,pixel,a);
     source_rgb(source,sw,sh,cx+cos(angle+da)*rr,cy+sin(angle+da)*rr,pixel,b);
     for(int c=0;c<3;c++)rgb[c]=(a[c]+b[c])/2;
    }
    if((separated && tile==1) || lighting){
     double smooth[3]={0};
     for(int oy=-1;oy<=1;oy++)for(int ox=-1;ox<=1;ox++){
      double dx=cos(angle)*rr+ox*7,dy=sin(angle)*rr+oy*7,r=hypot(dx,dy),a=atan2(dy,dx),sample[3];
      r=bounded(r,label+10,radius*.987);
      if(best>300 && fabs(sin(a-marker))*r<4 && cos(a-marker)>0)a+=7/r;
      source_rgb(source,sw,sh,cx+cos(a)*r,cy+sin(a)*r,0,sample);
      for(int c=0;c<3;c++)smooth[c]+=sample[c]/9;
     }
     for(int c=0;c<3;c++)rgb[c]=lighting?fmin(255,smooth[c]*255/160):bounded(rgb[c]/fmax(8,smooth[c])*160,0,255);
    }
    if(pixel && separated && !lighting){
     /* 8BIT's illustrated glare belongs only to its fixed-light map. Build
      * a neutral rotating groove/grain body, never another painted highlight. */
     int gx=(int)floor(nx*124),gy=(int)floor(ny*124),seed=(int)cx;
     unsigned hash=(unsigned)gx*73856093u^(unsigned)gy*19349663u^(unsigned)seed*83492791u;
     double band=fmod(nr*19,1)<.23?-17:4;
     double fine=fmod(nr*126,1)<.16?-9:0;
     double body=160+band+fine+(int)(hash%9)-4;
     if(nr>.977)body=135;
     for(int c=0;c<3;c++)rgb[c]=tile==2?18:body;
    }
    if(tile==2){double hi=fmax(rgb[0],fmax(rgb[1],rgb[2])),lo=fmin(rgb[0],fmin(rgb[1],rgb[2]));double v=(rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722)*((hi-lo)>hi*.25?.32:.85);for(int c=0;c<3;c++)rgb[c]=v;}
    color=artwork_rgba(rgb[0],rgb[1],rgb[2],(int)fmin(255,(1-nr)*size/2.08*255));
   }
  }
  if(lighting && !color)color=0xffffffffu;
  unsigned char bytes[4]={(unsigned char)color,(unsigned char)(color>>8),(unsigned char)(color>>16),(unsigned char)(color>>24)};
  if(fwrite(bytes,1,4,out)!=4){free(base);return 0;}
 }
 free(base);return 1;
}
static void clean_pixel_panel(unsigned char *pixels,int sw,int sh,int x0,int y0,int w,int h){
 for(int y=y0;y<y0+h;y++){
  if(y<0 || y>=sh)continue;
  int sample=(int)bounded(x0-10,0,sw-1);unsigned char rgb[3];
  for(int c=0;c<3;c++)rgb[c]=pixels[((size_t)y*sw+sample)*4+c];
  for(int x=x0;x<x0+w;x++)if(x>=0 && x<sw){
   unsigned char *p=pixels+((size_t)y*sw+x)*4;
   for(int c=0;c<3;c++)p[c]=rgb[c];
   p[3]=255;
  }
 }
}
static int panel_contains(double x,double y,const int *o){return o[2]>0 && x>=o[0]-2 && x<o[0]+o[2]+2 && y>=o[1]-2 && y<o[1]+o[3]+2;}
static int restore_pressing(unsigned char *pixels,int sw,int sh,double cx,double cy,double pr,const int *overlay,int nearest){
 if(!overlay[2])return 1;
 size_t count=(size_t)sw*sh*4;unsigned char *original=malloc(count);if(!original)return 0;
 for(size_t i=0;i<count;i++)original[i]=pixels[i];
 double radius=pr*150.8/166+2,step=6.2831853071795864769/720;
 for(int y=overlay[1]-2;y<overlay[1]+overlay[3]+2;y++)for(int x=overlay[0]-2;x<overlay[0]+overlay[2]+2;x++){
  if(x<0 || y<0 || x>=sw || y>=sh)continue;
  double dx=x-cx,dy=y-cy,rr=hypot(dx,dy);if(rr>radius)continue;
  double a=atan2(dy,dx),lo=0,hi=0,lrgb[3],hrgb[3];
  for(int n=1;n<=720;n++){lo=n*step;if(!panel_contains(cx+cos(a-lo)*rr,cy+sin(a-lo)*rr,overlay))break;}
  for(int n=1;n<=720;n++){hi=n*step;if(!panel_contains(cx+cos(a+hi)*rr,cy+sin(a+hi)*rr,overlay))break;}
  source_rgb(original,sw,sh,cx+cos(a-lo)*rr,cy+sin(a-lo)*rr,nearest,lrgb);
  source_rgb(original,sw,sh,cx+cos(a+hi)*rr,cy+sin(a+hi)*rr,nearest,hrgb);
  for(int c=0;c<3;c++)pixels[((size_t)y*sw+x)*4+c]=(unsigned char)lround((lrgb[c]*hi+hrgb[c]*lo)/(lo+hi));
 }
 free(original);return 1;
}
int main(int argc,char **argv){
 if(argc!=11 && argc!=12)return 2;
 int sw=atoi(argv[2]),sh=atoi(argv[3]),part=atoi(argv[4]),dw=atoi(argv[5]),dh=atoi(argv[6]),mask=atoi(argv[7]);
 if(sw<3 || sh<2 || sw>4096 || sh>4096 || part<0 || part>8 || dw<1 || dh<1 || dw>2048 || dh>2048)return 2;
 size_t count=(size_t)sw*sh*4;unsigned char *source=malloc(count);if(!source)return 3;
 FILE *input=fopen(argv[1],"rb");if(!input){free(source);return 3;}
 size_t got=fread(source,1,count,input);fclose(input);if(got!=count){free(source);return 3;}
 FILE *output=fopen(argv[8],"wb");if(!output){free(source);return 3;}
 int nearest=atoi(argv[9]);
 int split=atoi(argv[10]);if(split<1 || split>=sw){fclose(output);free(source);return 2;}double left=part?split:0,top=part==2?sh/2.:0,cw=part?sw-split:split,ch=part?sh/2.:sh;
 if(part==3){left=top=0;cw=sw;ch=sh;}
 int kind=-1,control=0,pressed=0;uint32_t *button_cache=NULL;
 if(argc==12){
  FILE *config=fopen(argv[11],"r");int box[4],thumb[4],slot[4],overlay[4],light,fw,fh;double pcx,pcy,pr;int buttons[8],style,side,grid[6];char fallback_path[512];
  if(!config){fclose(output);free(source);return 4;}
  int good=fscanf(config,"%d",&kind)==1;
  for(int i=0;i<4;i++)good=good && fscanf(config,"%d",&box[i])==1;
  for(int i=0;i<4;i++)good=good && fscanf(config,"%d",&thumb[i])==1;
  for(int i=0;i<4;i++)good=good && fscanf(config,"%d",&slot[i])==1;
  for(int i=0;i<4;i++)good=good && fscanf(config,"%d",&overlay[i])==1;
  good=good && fscanf(config,"%d %511s %d %d %lf %lf %lf",&light,fallback_path,&fw,&fh,&pcx,&pcy,&pr)==7;
  for(int i=0;i<8;i++)good=good && fscanf(config,"%d",&buttons[i])==1;
  good=good && fscanf(config,"%d %d",&style,&side)==2;
  for(int i=0;i<6;i++)good=good && fscanf(config,"%d",&grid[i])==1;
  fclose(config);
  if(!good || kind<0 || kind>8 || box[0]<0 || box[1]<0 || box[2]<1 || box[3]<1 || box[0]+box[2]>sw || box[1]+box[3]>sh){fclose(output);free(source);return 4;}
  left=box[0];top=box[1];cw=box[2];ch=box[3];
  if(kind>=4 && kind<=7){
   control=1;pressed=kind%2;kind=2;
   if(style>=0 && box[0]==buttons[0] && box[1]==buttons[1] && overlay[2]>0){
    for(int y=box[1];y<box[1]+box[3];y++)for(int x=box[0];x<box[0]+box[2];x++){
     if(x<overlay[0] || x>=overlay[0]+overlay[2] || y<overlay[1] || y>=overlay[1]+overlay[3])continue;
     int xx=buttons[4]+(x-box[0])*buttons[6]/box[2],yy=buttons[5]+(y-box[1])*buttons[7]/box[3];
     if(xx>=0 && xx<sw && yy>=0 && yy<sh)for(int c=0;c<4;c++)source[((size_t)y*sw+x)*4+c]=source[((size_t)yy*sw+xx)*4+c];
    }
   }
   button_cache=calloc((size_t)dw*dh,sizeof(*button_cache));if(!button_cache){fclose(output);free(source);return 3;}
  }
  if(kind==3 || kind==8){
   if(!restore_pressing(source,sw,sh,pcx,pcy,pr,overlay,nearest)){fclose(output);free(source);return 3;}
   int ok=(kind==8?dw==dh:dw==dh*3) && reference_material(output,source,sw,sh,dh,nearest,pcx,pcy,pr,box[2]/2.,style==2 || style==3 || style==6 || style==7,kind==8);
   if(fclose(output))ok=0;
   free(source);return ok?0:4;
  }
  if(kind==0){
   if(pr>0){
    size_t bytes=(size_t)fw*fh*4;unsigned char *fallback=fw>0 && fh>0 && fw<=4096 && fh<=4096?malloc(bytes):NULL;
    FILE *f=fopen(fallback_path,"rb");if(!fallback || !f){free(fallback);if(f)fclose(f);fclose(output);free(source);return 4;}
    size_t n=fread(fallback,1,bytes,f);fclose(f);if(n!=bytes){free(fallback);fclose(output);free(source);return 4;}
    for(int y=box[1];y<box[1]+box[3];y++)for(int x=box[0];x<box[0]+box[2];x++){
     int occluded=overlay[2]>0 && x>=overlay[0] && x<overlay[0]+overlay[2] && y>=overlay[1] && y<overlay[1]+overlay[3];
     int cap=0;for(int n=0;n<2;n++){int *b=buttons+n*4;if(x>=b[0]-3 && x<b[0]+b[2]+3 && y>=b[1]-3 && y<b[1]+b[3]+3)cap=1;}
     /* These prints already contain the intended surrounding artwork. The
      * fallback pressing is not a replacement for visible grid/hand details. */
     if((style==1 || style==2 || style==6 || style==7) && !occluded && !cap)continue;
     if(!occluded && !cap && (x<box[0]+12 || x>=box[0]+box[2]-12 || y<box[1]+12 || y>=box[1]+box[3]-12 || hypot(x-pcx,y-pcy)>pr*1.04))continue;
     if(x<left || x>=left+cw || y<top || y>=top+ch)continue;
     int fx=(int)bounded((x-left)/cw*fw,0,fw-1),fy=(int)bounded((y-top)/ch*fh,0,fh-1);
     for(int c=0;c<4;c++)source[((size_t)y*sw+x)*4+c]=fallback[((size_t)fy*fw+fx)*4+c];
     if(style==1 && side==1 && occluded)for(int c=0;c<4;c++)source[((size_t)y*sw+x)*4+c]=source[((size_t)grid[5]*sw+grid[4])*4+c];
    }
    free(fallback);
    if(style==1 && side==1){
     /* Match Deck 1's upper control-column rule. Move the blue block's
      * lower edge with the rule, clearing the former band behind the caps.
      * Its vertical grid boundaries are restored immediately below. */
     unsigned char paper[4];for(int c=0;c<4;c++)paper[c]=source[((size_t)grid[5]*sw+grid[4])*4+c];
     for(int y=grid[2];y<=317;y++)for(int x=box[0];x<box[0]+box[2];x++)
      for(int c=0;c<4;c++)source[((size_t)y*sw+x)*4+c]=paper[c];
     for(int y=box[1];y<box[1]+box[3];y++)for(int x=box[0];x<box[0]+box[2];x++)if(x==grid[0] || x==grid[1] || y==grid[2] || y==grid[3]){
      unsigned char *p=source+((size_t)y*sw+x)*4;p[0]=20;p[1]=21;p[2]=18;p[3]=255;
     }
    }
   }
   if(style!=6 && style!=7)clean_text(source,sw,sh,slot[0]-65,slot[1]-34,130,25,light);
   if(style==6 || style==7){
    /* Clear the three fixed source numerals completely, including pale serif
     * antialiasing. Interpolate the adjacent enamel within each small label
     * field; retain the approved PITCH masthead and surrounding illustration. */
    for(int k=0;k<(style==7?1:3);k++){
     int middle=(int)round(slot[1]+thumb[3]/2.+k*(slot[3]-thumb[3])/2.);
     int left=slot[0]-67,right=slot[0]-10;
     int first=style==7?slot[1]+2:middle-14,last=style==7?slot[1]+slot[3]-2:middle+14;
     for(int y=first;y<=last;y++)if(y>=0 && y<sh && left>=0 && right<sw){
      unsigned char a[3],b[3];
      for(int c=0;c<3;c++){a[c]=source[((size_t)y*sw+left)*4+c];b[c]=source[((size_t)y*sw+right)*4+c];}
      for(int x=left+1;x<right;x++)for(int c=0;c<3;c++)source[((size_t)y*sw+x)*4+c]=(unsigned char)lround((a[c]*(right-x)+b[c]*(x-left))/(double)(right-left));
     }
    }
   }else clean_text(source,sw,sh,slot[0]-70,slot[1]-8,60,slot[3]+16,light);
   if(nearest && style!=7){
    clean_pixel_panel(source,sw,sh,slot[0]-78,slot[1]-34,130,25);
    clean_pixel_panel(source,sw,sh,slot[0]-70,slot[1]-8,60,slot[3]+16);
    clean_pixel_panel(source,sw,sh,slot[0]-78,slot[1]+slot[3]+5,130,38);
   }
   for(int k=0;k<3;k++){
    int yy=(int)round(slot[1]+thumb[3]/2.+k*(slot[3]-thumb[3])/2.);
    for(int xx=slot[0]-8;xx<slot[0]-2;xx++)if(xx>=0 && xx<sw && yy>=0 && yy<sh){
     unsigned char *p=source+((size_t)yy*sw+xx)*4;for(int c=0;c<3;c++)p[c]=light?205:45;p[3]=255;
    }
   }
   for(int y=thumb[1]-2;y<thumb[1]+thumb[3]+2;y++)for(int x=thumb[0]-2;x<thumb[0]+thumb[2]+2;x++){
    int yy=2*(thumb[1]-3)-y;
    if(x<0 || y<0 || x>=sw || y>=sh || yy<0 || yy>=sh)continue;
    for(int c=0;c<4;c++)source[((size_t)y*sw+x)*4+c]=source[((size_t)yy*sw+x)*4+c];
   }
  }else if(kind==2 && !control){
   for(int y=box[1];y<box[1]+box[3];y++)for(int x=box[0];x<box[0]+box[2];x++)
    if((x==box[0] || x==box[0]+box[2]-1) && (y==box[1] || y==box[1]+box[3]-1))source[((size_t)y*sw+x)*4+3]=0;
  }
 }
 int sprite=part>=4;
 double pad_x=0,pad_y=0,content_w=dw,content_h=dh;
 if(sprite){
  int column=part==4 || part==5?0:part==8?2:1,row=part==5 || part==7;
  int xlo=column*sw/3,xhi=(column+1)*sw/3,ylo=row*sh/2,yhi=(row+1)*sh/2;
  int minx=xhi,miny=yhi,maxx=xlo-1,maxy=ylo-1;
  for(int yy=ylo;yy<yhi;yy++)for(int xx=xlo;xx<xhi;xx++)if(source[((size_t)yy*sw+xx)*4+3]>96){
   if(xx<minx)minx=xx;
   if(xx>maxx)maxx=xx;
   if(yy<miny)miny=yy;
   if(yy>maxy)maxy=yy;
  }
  if(maxx<minx || maxy<miny){fclose(output);free(source);return 4;}
  left=fmax(xlo,minx-3);top=fmax(ylo,miny-3);cw=fmin(xhi,maxx+4)-left;ch=fmin(yhi,maxy+4)-top;
  double scale=fmin(dw/cw,dh/ch);content_w=cw*scale;content_h=ch*scale;
  pad_x=(dw-content_w)/2;pad_y=(dh-content_h)/2;
 }
 if(kind==2){double scale=fmin(dw/cw,dh/ch);content_w=cw*scale;content_h=ch*scale;pad_x=(dw-content_w)/2;pad_y=(dh-content_h)/2;}
 for(int y=0;y<dh;y++)for(int x=0;x<dw;x++){
  double u=(x+.5-pad_x)/content_w,v=(y+.5-pad_y)/content_h;
  if((sprite || kind==2) && (u<0 || u>=1 || v<0 || v>=1)){
   if(control)continue;
   unsigned char blank[4]={0};if(fwrite(blank,1,4,output)!=4){fclose(output);free(source);return 3;}continue;
  }
  double sx=bounded(left+u*cw-.5,left,left+cw-1),sy=bounded(top+v*ch-.5,top,top+ch-1);
  int x0=(int)sx,y0=(int)sy,x1=(int)fmin(left+cw-1,x0+1),y1=(int)fmin(top+ch-1,y0+1);
  double fx=sx-x0,fy=sy-y0;unsigned c[4];
  for(int k=0;k<4;k++){
   double a=source[((size_t)y0*sw+x0)*4+k]*(1-fx)+source[((size_t)y0*sw+x1)*4+k]*fx;
   double b=source[((size_t)y1*sw+x0)*4+k]*(1-fx)+source[((size_t)y1*sw+x1)*4+k]*fx;
   c[k]=(unsigned)lround(a*(1-fy)+b*fy);
  }
  if(nearest){int nx=(int)bounded(round(sx),left,left+cw-1),ny=(int)bounded(round(sy),top,top+ch-1);for(int k=0;k<4;k++)c[k]=source[((size_t)ny*sw+nx)*4+k];}
  if(mask){double r=hypot((x+.5)*216/dw-108,(y+.5)*216/dh-108);c[3]=r<=7 || r>104?0:(unsigned)lround(fmin(255,(104-r)*dw/216*255));}
  uint32_t color=c[3]?(c[3]<<24|c[0]<<16|c[1]<<8|c[2]):0;
  if(control){if((color>>24)>200)color|=0xff000000u;button_cache[(size_t)y*dw+x]=color;continue;}
  unsigned char bytes[4]={(unsigned char)color,(unsigned char)(color>>8),(unsigned char)(color>>16),(unsigned char)(color>>24)};
  if(fwrite(bytes,1,4,output)!=4){fclose(output);free(source);return 3;}
 }
 if(control){
  int ix=(int)ceil(pad_x+content_w*.08),iy=(int)ceil(pad_y+content_h*.09);
  int right=(int)floor(pad_x+content_w*.92),bottom=(int)floor(pad_y+content_h*.91);
  for(int y=0;y<dh;y++)for(int x=0;x<dw;x++){
   uint32_t color=button_cache[(size_t)y*dw+x];
   if(pressed)color=pressed_control_pixel(color,x,y,ix,iy,right,bottom);
   unsigned char bytes[4]={(unsigned char)color,(unsigned char)(color>>8),(unsigned char)(color>>16),(unsigned char)(color>>24)};
   if(fwrite(bytes,1,4,output)!=4){free(button_cache);fclose(output);free(source);return 3;}
  }
  free(button_cache);
 }
 int failed=fclose(output);free(source);return failed?3:0;
}
