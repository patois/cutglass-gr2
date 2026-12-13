/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
#if defined(__aarch64__)
static double worst;
static void compare(const float actual[2],const float expected[2],double scale){
 for(int ch=0;ch<2;ch++){
  assert(isfinite(actual[ch]));double error=fabs(actual[ch]-expected[ch])/scale;
  worst=fmax(worst,error);assert(error<2e-6);
 }
}
static void small_kernels(float *raw,float *groove,int capacity){
 for(int i=0;i<capacity;i++)for(int ch=0;ch<2;ch++){
  raw[i*2+ch]=(float)sin(i*(ch?.071:.13));groove[i*2+ch]=(float)(.8*cos(i*(ch?.019:.11)));
 }
 const int sizes[][2]={{2,2},{2,4},{4,6},{6,8},{6,10},{8,12},{10,14},{4,4}};
 const double fractions[]={0,.125,.333,.8125,.999999},blends[]={0,.13,.83,1};
 for(unsigned n=0;n<sizeof(sizes)/sizeof(sizes[0]);n++){
  FilterBank lo={sizes[n][0],3,NULL},hi={sizes[n][1],5,NULL};
  lo.coeff=calloc((lo.phases+1)*lo.taps,sizeof(float));hi.coeff=calloc((hi.phases+1)*hi.taps,sizeof(float));assert(lo.coeff && hi.coeff);
  for(int j=0;j<(lo.phases+1)*lo.taps;j++)lo.coeff[j]=(float)(.1*sin(j*.7));
  for(int j=0;j<(hi.phases+1)*hi.taps;j++)hi.coeff[j]=(float)(.1*cos(j*.3));
  for(unsigned f=0;f<sizeof(fractions)/sizeof(fractions[0]);f++)for(unsigned t=0;t<sizeof(blends)/sizeof(blends[0]);t++){
   double position=capacity/2+fractions[f],blend=blends[t];float a[2],b[2];
   assert(filter_banks_dual(&lo,&hi,raw,groove,capacity,0,capacity-1,position,blend,a,b));
   const float *sources[]={raw,groove};float *actual[]={a,b};
   for(int stream=0;stream<2;stream++){
    float low[2],high[2],expected[2];
    filter_bank_stereo(&lo,sources[stream],capacity,0,capacity-1,position,low);
    filter_bank_stereo(&hi,sources[stream],capacity,0,capacity-1,position,high);
    for(int ch=0;ch<2;ch++)expected[ch]=(float)(low[ch]+blend*(high[ch]-low[ch]));
    compare(actual[stream],expected,1);
   }
  }
  free(lo.coeff);free(hi.coeff);
 }
}
#endif
int main(void){
 assert(filters_prepare());
 #if defined(__aarch64__)
 const int capacity=131101;const uint64_t first=7000,last=first+capacity-1;
 float *raw=calloc(capacity*2,sizeof(float)),*groove=calloc(capacity*2,sizeof(float));assert(raw && groove);
 unsigned optimized=0,fallback=0;uint32_t seed=1234567;double scales[]={1,32,1./32};
 for(int signal=0;signal<3;signal++)for(unsigned scale=0;scale<sizeof(scales)/sizeof(scales[0]);scale++){
  for(uint64_t n=first;n<=last;n++)for(int ch=0;ch<2;ch++){
   seed=1664525*seed+1013904223;float a=(float)((seed>>8)/8388607.5-1);
   seed=1664525*seed+1013904223;float b=(float)((seed>>8)/8388607.5-1);
   raw[(n%capacity)*2+ch]=signal==0?(ch?-.9f:1):signal==1?a:(n%127==(unsigned)ch?(ch?-1:1):0);
   groove[(n%capacity)*2+ch]=(signal==0?(ch?.7f:-.8f):signal==1?b:(n%129==(unsigned)ch?(ch?1:-1):0))*scales[scale];
  }
  double points[]={first+.125,first+12345.333,capacity-.125,capacity+.8125,last-.333};
  for(int band=0;band<FILTER_BANDS-1;band++)for(int side=0;side<2;side++)for(int sign=-1;sign<=1;sign+=2){
   double speed=sign*exp(log(FILTER_MAX_SPEED)*(band+(side?.83:.27))/(FILTER_BANDS-1));
   for(unsigned p=0;p<sizeof(points)/sizeof(points[0]);p++){
    float a[2]={17,19},b[2]={23,29},expected[2];
    if(filter_stereo_dual(raw,groove,capacity,first,last,points[p],speed,a,b)){
     filter_stereo(raw,capacity,first,last,points[p],speed,expected);compare(a,expected,1);
     filter_stereo(groove,capacity,first,last,points[p],speed,expected);compare(b,expected,scales[scale]);optimized++;
    }else{assert(a[0]==17 && a[1]==19 && b[0]==23 && b[1]==29);fallback++;}
   }
  }
 }
 assert(optimized>2000 && fallback>8000);
 small_kernels(raw,groove,capacity);
 for(int sign=-1;sign<=1;sign+=2){
  float a[2],b[2],expected[2];double position=first+12345.333;
  assert(filter_stereo_dual(raw,groove,capacity,first,last,position,sign*64,a,b));
  filter_stereo(raw,capacity,first,last,position,sign*64,expected);compare(a,expected,1);
  filter_stereo(groove,capacity,first,last,position,sign*64,expected);compare(b,expected,1);
 }
 double invalid[]={0,1,-1,64.01,-64.01,INFINITY,NAN};
 for(unsigned i=0;i<sizeof(invalid)/sizeof(invalid[0]);i++){
  float a[2]={17,19},b[2]={23,29};
  assert(!filter_stereo_dual(raw,groove,capacity,first,last,first+10000.25,invalid[i],a,b));
  assert(a[0]==17 && a[1]==19 && b[0]==23 && b[1]==29);
 }
 free(raw);free(groove);
 printf("PASS: dual reconstruction %u optimized / %u untouched fallback cases, small kernels/blend endpoints, independent stereo and scaled groove; normalized max error %.9g\n",optimized,fallback,worst);
 #else
 puts("PASS: dual reconstruction uses the original non-ARM64 fallback (optimized path requires ARM64)");
 #endif
 return 0;
}
