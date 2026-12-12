/* SPDX-License-Identifier: MIT */
#ifndef CUTGLASS_CROSSFADER_H
#define CUTGLASS_CROSSFADER_H
typedef struct {double live,vinyl;} CrossfaderGains;
static CrossfaderGains crossfader_gains(double position,int sharp,double lag_mm){
 double x=fmax(0,fmin(1,position));
 if(!sharp)return (CrossfaderGains){fmin(1,2*(1-x)),fmin(1,2*x)};
 /* Application contour on nominal 100 mm travel: configurable dead space,
  * then a 1 mm linear opening. This is not a measured mixer transfer curve. */
 double lag=fmax(0,fmin(5,lag_mm))/100.;
 return (CrossfaderGains){fmax(0,fmin(1,(1-x-lag)/.01)),fmax(0,fmin(1,(x-lag)/.01))};
}
#endif
