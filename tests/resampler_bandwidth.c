/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static unsigned dual_uses;
static void checked_filter(const float *ring,int capacity,double position,double speed,float result[2]){
 #if defined(TEST_DUAL_FILTER) && defined(__aarch64__)
 float other[2];
 if(filter_stereo_dual(ring,ring,capacity,0,capacity-1,position,speed,result,other)){
  assert(result[0]==other[0] && result[1]==other[1]);dual_uses++;return;
 }
 #endif
 filter_stereo(ring,capacity,0,capacity-1,position,speed,result);
}
static void reference(const FilterBank *bank,const float *ring,int capacity,uint64_t first,uint64_t last,double position,float result[2]){
 int64_t center=(int64_t)floor(position);double phase=(position-floor(position))*bank->phases;
 int p=(int)phase;double f=phase-p,left=0,right=0;
 const float *a=bank->coeff+p*bank->taps,*b=a+bank->taps;
 for(int tap=0;tap<bank->taps;tap++){
  int64_t source=center-(bank->taps/2-1)+tap;
  uint64_t index=source<(int64_t)first?first:source>(int64_t)last?last:(uint64_t)source;
  double weight=a[tap]+f*(b[tap]-a[tap]);
  left+=ring[(index%capacity)*2]*weight;right+=ring[(index%capacity)*2+1]*weight;
 }
 result[0]=(float)left;result[1]=(float)right;
}
static void check_clamped(void){
 enum { CAP=5003 };
 float ring[2*CAP];
 const int lengths[]={1,2,17,64,127,2048,CAP};
 int cases=0;
 for(unsigned n=0;n<sizeof(lengths)/sizeof(*lengths);n++){
  int length=lengths[n];
  for(int placement=0;placement<3;placement++){
   uint64_t first=placement==0?0:((uint64_t)1<<34)*CAP-(placement==1?1:length/2);
   uint64_t last=first+length-1;
   for(int i=0;i<2*CAP;i++)ring[i]=NAN;
   for(int i=0;i<length;i++){
    int j=(int)((first+i)%CAP);
    ring[2*j]=(float)sin(i*.047+.23);ring[2*j+1]=(float)cos(i*.071);
   }
   for(int band=0;band<FILTER_BANDS;band++){
    FilterBank *bank=&filter_banks[band];
    double positions[]={(double)first-bank->taps,first+.25,first+2.375,last-.875,last+.75,(double)last+bank->taps};
    for(unsigned j=0;j<sizeof(positions)/sizeof(*positions);j++){
     float actual[2],want[2];
     filter_bank_stereo(bank,ring,CAP,first,last,positions[j],actual);
     reference(bank,ring,CAP,first,last,positions[j],want);
     assert(isfinite(actual[0]) && isfinite(actual[1]) && !memcmp(actual,want,sizeof want));
     cases++;
    }
   }
  }
 }
 printf("PASS: %d byte-exact clamped bank comparisons\n",cases);
}
static void response(float *ring,int capacity,double speed,double frequency,double *gain,double *residual,double *power){
 const double omega=2*3.14159265358979323846*frequency/RATE;
 for(int i=0;i<capacity;i++)ring[2*i]=ring[2*i+1]=(float)(.5*sin(omega*i));
 double ss=0,cc=0,sc=0,ys=0,yc=0,total=0;float actual[512];
 for(int i=0;i<512;i++){
  double position=capacity/2.+i*speed+.333;float y[2];checked_filter(ring,capacity,position,speed,y);
  double s=sin(omega*position),c=cos(omega*position);ss+=s*s;cc+=c*c;sc+=s*c;ys+=y[0]*s;yc+=y[0]*c;
  actual[i]=y[0];total+=(double)y[0]*y[0];assert(fabs(y[0]-y[1])<1e-7);
 }
 double det=ss*cc-sc*sc,a=(ys*cc-yc*sc)/det,b=(yc*ss-ys*sc)/det,error=0;
 for(int i=0;i<512;i++){
  double position=capacity/2.+i*speed+.333;
  double delta=actual[i]-a*sin(omega*position)-b*cos(omega*position);error+=delta*delta;
 }
 *gain=20*log10(hypot(a,b)/.5);*residual=10*log10(fmax(1e-30,error/fmax(1e-30,total)));*power=10*log10(fmax(1e-30,total/512/.125));
}
int main(void){
 assert(filters_prepare());check_clamped();const int capacity=131101;float *ring=calloc(capacity*2,sizeof(float));assert(ring);
 double rates[]={.1,.5,.9,1,1.05,1.1,1.3,1.9,2.1,2.7,3.8,5.1,9.3,12,16,24,32,48,64};
 double tones[]={80,1000,8000,16000,18000,20000},worst_gain=0,worst_alias=-300,worst_residual=-300;
 int passes=0,stops=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned r=0;r<sizeof(rates)/sizeof(rates[0]);r++){
  double speed=sign*rates[r];
  for(unsigned t=0;t<sizeof(tones)/sizeof(tones[0]);t++){
   double gain,residual,power;response(ring,capacity,speed,tones[t]/fmax(1,rates[r]),&gain,&residual,&power);
   worst_gain=fmax(worst_gain,fabs(gain));worst_residual=fmax(worst_residual,residual);passes++;
   if(fabs(gain)>=.2 || residual>=-88)fprintf(stderr,"speed %g tone %g: gain %g dB, residual %g dBr\n",speed,tones[t],gain,residual);
   assert(fabs(gain)<.2);assert(residual< -88);
  }
  for(int target=28000;target<=36000;target+=4000)if(target/rates[r]<23500){
   double gain,residual,power;response(ring,capacity,speed,target/rates[r],&gain,&residual,&power);
   worst_alias=fmax(worst_alias,power);stops++;assert(power< -65);
  }
 }
 // Fractional rates inside every pair of speed bands vary source phase
 // throughout the observation, including the reduced high-speed phase grids.
 // Include both blend sides; do not rely on exact integer rates whose source
 // phase repeats. All original spectral bounds remain unchanged.
 for(int sign=-1;sign<=1;sign+=2)for(int band=0;band<FILTER_BANDS-1;band++)for(int side=0;side<2;side++){
  double ratio=exp(log(FILTER_MAX_SPEED)*(band+(side?.83:.27))/(FILTER_BANDS-1));
  for(int target=1000;target<=20000;target+=19000){
   double gain,residual,power;response(ring,capacity,sign*ratio,target/ratio,&gain,&residual,&power);
   worst_gain=fmax(worst_gain,fabs(gain));worst_residual=fmax(worst_residual,residual);passes++;
   if(fabs(gain)>=.2 || residual>=-88)fprintf(stderr,"fractional speed %g tone %d: gain %g dB, residual %g dBr\n",sign*ratio,target,gain,residual);
   assert(fabs(gain)<.2 && residual< -88);
  }
  double gain,residual,power;response(ring,capacity,sign*ratio,30000/ratio,&gain,&residual,&power);
  if(30000/ratio<23500){worst_alias=fmax(worst_alias,power);stops++;assert(power< -65);}
 }
 size_t coefficients=0;
 for(int band=0;band<FILTER_BANDS;band++){
  double ratio=exp(log(FILTER_MAX_SPEED)*band/(FILTER_BANDS-1));FilterBank *bank=&filter_banks[band];
  assert(bank->phases>=4 && bank->phases<=FILTER_PHASES);
  assert(bank->phases==FILTER_PHASES || bank->phases*ratio>=2*FILTER_PHASES);
  coefficients+=(size_t)(bank->phases+1)*bank->taps*sizeof(float);
 }
 assert(coefficients<5*1024*1024);
 uint64_t first=7000,last=capacity+6999;
 for(uint64_t i=first;i<=last;i++){ring[(i%capacity)*2]=(float)sin(i*.1);ring[(i%capacity)*2+1]=(float)cos(i*.071);}
 double positions[]={first+10000.333,capacity-.125,capacity+.125,last-.333,first+.125};int bands[]={0,17,33,63};
 for(unsigned p=0;p<sizeof(positions)/sizeof(positions[0]);p++)for(unsigned b=0;b<sizeof(bands)/sizeof(bands[0]);b++){
  float a[2],reference_value[2];FilterBank *bank=&filter_banks[bands[b]];
  filter_bank_stereo(bank,ring,capacity,first,last,positions[p],a);reference(bank,ring,capacity,first,last,positions[p],reference_value);
  for(int ch=0;ch<2;ch++)assert(fabs(a[ch]-reference_value[ch])<1e-7);
 }
 printf("PASS: %d signed passband cases (worst |gain| %.4f dB; residual %.2f dBr), %d alias cases (worst %.2f dB), contiguous/wrapped/clamped convolution equivalence\n",passes,worst_gain,worst_residual,stops,worst_alias);
 #if defined(TEST_DUAL_FILTER) && defined(__aarch64__)
 assert(dual_uses>100000);
 #endif
 printf("Dual optimized spectral samples: %u\n",dual_uses);
 free(ring);
}
