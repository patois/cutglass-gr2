/* SPDX-License-Identifier: MIT
 * Builder-only bilinear resampling and the existing sleeve transparency mask. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static double bounded(double value,double low,double high){return fmax(low,fmin(high,value));}
int main(int argc,char **argv){
 if(argc!=11)return 2;
 int sw=atoi(argv[2]),sh=atoi(argv[3]),part=atoi(argv[4]),dw=atoi(argv[5]),dh=atoi(argv[6]),mask=atoi(argv[7]);
 if(sw<3 || sh<2 || sw>4096 || sh>4096 || part<0 || part>8 || dw<1 || dh<1 || dw>2048 || dh>2048)return 2;
 size_t count=(size_t)sw*sh*4;unsigned char *source=malloc(count);if(!source)return 3;
 FILE *input=fopen(argv[1],"rb");if(!input){free(source);return 3;}
 size_t got=fread(source,1,count,input);fclose(input);if(got!=count){free(source);return 3;}
 FILE *output=fopen(argv[8],"wb");if(!output){free(source);return 3;}
 int nearest=atoi(argv[9]);
 int split=atoi(argv[10]);if(split<1 || split>=sw){fclose(output);free(source);return 2;}double left=part?split:0,top=part==2?sh/2.:0,cw=part?sw-split:split,ch=part?sh/2.:sh;
 if(part==3){left=top=0;cw=sw;ch=sh;}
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
 for(int y=0;y<dh;y++)for(int x=0;x<dw;x++){
  double u=(x+.5-pad_x)/content_w,v=(y+.5-pad_y)/content_h;
  if(sprite && (u<0 || u>=1 || v<0 || v>=1)){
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
  unsigned char bytes[4]={(unsigned char)color,(unsigned char)(color>>8),(unsigned char)(color>>16),(unsigned char)(color>>24)};
  if(fwrite(bytes,1,4,output)!=4){fclose(output);free(source);return 3;}
 }
 int failed=fclose(output);free(source);return failed?3:0;
}
