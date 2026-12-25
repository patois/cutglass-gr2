/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static double tone(float *ring,int capacity,double speed,double frequency){
 const double pi=3.14159265358979323846;
 for(int i=0;i<capacity;i++){ring[i*2]=(float)(.7*sin(2*pi*frequency*i/RATE));ring[i*2+1]=.25f;}
 double power=0;
 for(int i=0;i<512;i++){
  float out[2];filter_stereo(ring,capacity,0,capacity-1,capacity/2.0+i*speed+.333,speed,out);
  assert(isfinite(out[0]));assert(fabs(out[1]-.25)<1e-6);power+=out[0]*out[0];
 }
 return sqrt(power/512);
}
static void check_speed(double velocity){
 double reference=log(fmax(1,fabs(velocity)))/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
 int upper=(int)floor(reference)+1;
 if(upper>=FILTER_BANDS)upper=FILTER_BANDS-1;
 int expected=filter_banks[upper].taps/2+1;
 assert(filter_support(velocity)==expected);
 assert(filter_band_support(filter_band(velocity))==expected);
 if(fabs(velocity)<=FILTER_MAX_SPEED)assert(filter_band(velocity)==reference);
}
static void check_bands(void){
 for(int sign=-1;sign<=1;sign+=2){
  check_speed(sign*1.002);check_speed(sign*.998);check_speed(sign*65.);
  for(int n=0;n<FILTER_BANDS;n++){
   double edge=exp(log(FILTER_MAX_SPEED)*n/(FILTER_BANDS-1));
   check_speed(sign*edge);
   check_speed(sign*nextafter(edge,0));
   check_speed(sign*nextafter(edge,INFINITY));
  }
 }
}
int main(void){
 assert(filters_prepare());check_bands();const int capacity=131072;float *ring=calloc(capacity*2,sizeof(float));assert(ring);
 double pass=tone(ring,capacity,1,1000);assert(pass>.48 && pass<.51);
 for(int sign=-1;sign<=1;sign+=2)for(int rate=2;rate<=64;rate*=2){
  double speed=sign*rate;
  double kept=tone(ring,capacity,speed,16000.0/rate);
  double rejected=tone(ring,capacity,speed,36000.0/rate);
  printf("rate %+3d: pass %.6f stop %.9f\n",sign*rate,kept,rejected);
  assert(kept>.47 && kept<.52);assert(rejected<pass*.0031623);
 }
 // Interpolation must follow chronology across the ring's physical seam.
 uint64_t first=4096,last=capacity+4095;
 for(uint64_t i=first;i<=last;i++){
  ring[(i%capacity)*2]=(float)sin(i*.1);ring[(i%capacity)*2+1]=(float)cos(i*.1);
 }
 for(int i=-20;i<=20;i++){
  double position=capacity+i*.125;float out[2];filter_stereo(ring,capacity,first,last,position,-1.25,out);
  assert(fabs(out[0]-sin(position*.1))<.001);assert(fabs(out[1]-cos(position*.1))<.001);
 }
 // Coefficients near the retained limits cannot read stale or future cells.
 for(int i=0;i<capacity*2;i++)ring[i]=NAN;
 for(uint64_t i=first;i<first+16;i++)ring[(i%capacity)*2]=ring[(i%capacity)*2+1]=.2f;
 for(int side=0;side<2;side++){
  float out[2];filter_stereo(ring,capacity,first,first+15,first+(side?15:0),16,out);
  assert(fabs(out[0]-.2)<1e-6 && fabs(out[1]-.2)<1e-6);
 }
 float out[2];filter_stereo(ring,capacity,first,last,first,65,out);assert(out[0]==0 && out[1]==0);
 free(ring);puts("PASS: signed-rate passband, >50 dB alias-tone rejection, stereo, cyclic seam, retained limits");
}
