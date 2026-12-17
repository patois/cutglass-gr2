/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_CROSSFADER_H
#define CUTGLASS_CROSSFADER_H
typedef struct {double live,vinyl;} CrossfaderGains;
static CrossfaderGains crossfader_gains(double position,int curve,double lag_mm){
 double x=fmax(0,fmin(1,position));
 if(curve==2){
  if(x==0)return (CrossfaderGains){1,0};
  if(x==1)return (CrossfaderGains){0,1};
  return (CrossfaderGains){cos(x*M_PI*.5),sin(x*M_PI*.5)};
 }
 if(curve==3)return (CrossfaderGains){1-x,x};
 if(curve!=1)return (CrossfaderGains){fmin(1,2*(1-x)),fmin(1,2*x)};
 /* Application contour on nominal 100 mm travel: configurable dead space,
  * then a 1 mm linear opening. This is not a measured mixer transfer curve. */
 double lag=fmax(0,fmin(5,lag_mm))/100.;
 return (CrossfaderGains){fmax(0,fmin(1,(1-x-lag)/.01)),fmax(0,fmin(1,(x-lag)/.01))};
}
#endif
