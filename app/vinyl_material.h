/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_VINYL_MATERIAL_H
#define CUTGLASS_VINYL_MATERIAL_H
#include <math.h>
#include <stdint.h>
/* Startup-only material preparation. The rotating texture contains radial
 * reflectance and a circular coverage mask, never illumination or platter pixels.
 * This is a restrained visual approximation, not a measured PVC BRDF or audio
 * groove simulation. Normalized coordinates match the existing 2.08-wide UVs. */
int deck_pvc_albedo(uint32_t *pixels,int size){
 if(!pixels || size<16 || size>1024)return 0;
 const double step=2.08/size,tau=6.2831853071795864769;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*step-1.04,dy=(y+.5)*step-1.04,r=hypot(dx,dy);
  int a=(int)lround(255*fmax(0,fmin(1,(1-r)/step+.5)));
  double value=248;
  if(r>.43){
   /* Band-limited, low-contrast concentric detail; no angular seams. */
   double attenuation=fmax(0,1-step/.012);
   value-=8*(1+cos(r*tau/.012))*attenuation;
   value-=1.1*(1+cos(r*tau/.063));
   const double joins[3]={.56,.72,.86};
   for(int j=0;j<3;j++)value-=4*fmax(0,1-fabs(r-joins[j])/.006);
  }
  if(r>.982)value-=12*fmin(1,(r-.982)/.015);
  unsigned c=(unsigned)lround(fmax(0,fmin(255,value)));
  pixels[y*size+x]=((uint32_t)a<<24)|(c<<16)|(c<<8)|c;
 }
 return 1;
}
int deck_pvc_light(uint32_t *pixels,int size,int deck,int red,int green,int blue){
 if(!pixels || size<16 || size>1024 || deck<0 || deck>1 || red<0 || red>255 || green<0 || green>255 || blue<0 || blue>255)return 0;
 for(int y=0;y<size;y++)for(int x=0;x<size;x++){
  double dx=(x+.5)*2.08/size-1.04,dy=(y+.5)*2.08/size-1.04,r=hypot(dx,dy);
  double lx=-220-(deck?250:-250)-dx*150.8,ly=-1800-dy*150.8,lz=2200;
  double distance=sqrt(lx*lx+ly*ly+lz*lz);lx/=distance;ly/=distance;lz/=distance;
  double hx=lx,hy=ly,hz=lz+1,h=sqrt(hx*hx+hy*hy+hz*hz);hx/=h;hy/=h;hz/=h;
  double rx=dx/fmax(r,1e-12),ry=dy/fmax(r,1e-12);
  /* Circular grooves broaden the radial lobe. The emitter stays in scene
   * coordinates when the record turns; both decks see the same light. */
  double hr=(hx*rx+hy*ry)/.38,ht=(-hx*ry+hy*rx)/.10;
  double denom=hr*hr+ht*ht+hz*hz;
  double spec=200/(denom*denom);
  if(r<.43)spec*=.7;
  const int colors[3]={red,green,blue};unsigned rgb[3];
  for(int c=0;c<3;c++)rgb[c]=(unsigned)lround(fmax(0,fmin(255,3+colors[c]*(.38+.12*lz)+spec)));
  pixels[y*size+x]=0xff000000u|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2];
 }
 return 1;
}
#endif
