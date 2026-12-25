/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static void separate(const float *ring,int capacity,uint64_t first,uint64_t last,double position,double speed,float out[2]){
 double band=log(fmax(1,fabs(speed)))/log(FILTER_MAX_SPEED)*(FILTER_BANDS-1);
 int low=(int)floor(band);if(low>=FILTER_BANDS-1)low=FILTER_BANDS-2;
 double blend=band-low;float a[2],b[2];
 filter_bank_stereo(&filter_banks[low],ring,capacity,first,last,position,a);
 filter_bank_stereo(&filter_banks[low+1],ring,capacity,first,last,position,b);
 for(int ch=0;ch<2;ch++)out[ch]=(float)(a[ch]+blend*(b[ch]-a[ch]));
}
#if defined(__aarch64__)
static void short_kernels(float *ring,int capacity,uint64_t first,uint64_t last){
 /* Small kernels expose every vector/scalar overlap, including a lower
  * vector ending in the larger bank's scalar tail. */
 for(uint64_t n=first;n<=last;n++)for(int ch=0;ch<2;ch++)ring[(n%capacity)*2+ch]=(float)sin(n*(ch?.071:.13));
 const int sizes[][2]={{2,4},{4,6},{6,8},{6,10},{8,12},{10,14},{4,4},{8,10},{12,16},{14,20},{16,24},{22,32},{20,32},{24,38},{34,54}};
 const double fractions[]={.125,.333,.8125};
 for(unsigned n=0;n<sizeof(sizes)/sizeof(sizes[0]);n++){
  FilterBank lo={sizes[n][0],3,NULL},hi={sizes[n][1],5,NULL};
  lo.coeff=calloc((lo.phases+1)*lo.taps,sizeof(float));hi.coeff=calloc((hi.phases+1)*hi.taps,sizeof(float));assert(lo.coeff && hi.coeff);
  for(int j=0;j<(lo.phases+1)*lo.taps;j++)lo.coeff[j]=(float)(.1*sin(j*.7));
  for(int j=0;j<(hi.phases+1)*hi.taps;j++)hi.coeff[j]=(float)(.1*cos(j*.3));
  for(unsigned k=0;k<sizeof(fractions)/sizeof(fractions[0]);k++){
   double position=first+40+fractions[k];float a[2],b[2],c[2],d[2];
   assert(filter_banks_pair(&lo,&hi,ring,capacity,first,last,position,a,b));
   filter_bank_stereo(&lo,ring,capacity,first,last,position,c);filter_bank_stereo(&hi,ring,capacity,first,last,position,d);
   for(int ch=0;ch<2;ch++){assert(a[ch]==c[ch]);assert(b[ch]==d[ch]);}
  }
  free(lo.coeff);free(hi.coeff);
 }
}
#endif
int main(void){
 assert(filters_prepare());const int capacity=131101;const uint64_t first=7000,last=first+capacity-1;
 float *ring=calloc(capacity*2,sizeof(float));assert(ring);double worst=0;unsigned cases=0;uint32_t seed=1234567;
 for(int signal=0;signal<3;signal++){
  for(uint64_t n=first;n<=last;n++)for(int ch=0;ch<2;ch++){
   seed=1664525*seed+1013904223;float random=(float)((seed>>8)/8388607.5-1);
   ring[(n%capacity)*2+ch]=signal==0?(ch?-.9f:1.f):signal==1?random:(n%127==(unsigned)ch?(ch?-1.f:1.f):0.f);
  }
  double points[]={first+.125,first+12345.333,capacity-.125,capacity+.8125,last-.333};
  for(int band=0;band<FILTER_BANDS-1;band++)for(int side=0;side<2;side++)for(int sign=-1;sign<=1;sign+=2){
   double speed=sign*exp(log(FILTER_MAX_SPEED)*(band+(side?.83:.27))/(FILTER_BANDS-1));
   for(unsigned p=0;p<sizeof(points)/sizeof(points[0]);p++){
    float a[2],b[2];filter_stereo(ring,capacity,first,last,points[p],speed,a);separate(ring,capacity,first,last,points[p],speed,b);
    for(int ch=0;ch<2;ch++){
     assert(isfinite(a[ch]));double delta=fabs(a[ch]-b[ch]);
     if(delta>worst){worst=delta;if(delta>0)fprintf(stderr,"pair mismatch %.9g signal %d band %d position %.9f speed %.9f channel %d\n",delta,signal,band,points[p],speed,ch);}
    }
    cases++;
   }
  }
 }
 printf("PASS: paired-bank equivalence: %u signed DC/noise/impulse interior/wrap/edge cases; max error %.9g\n",cases,worst);
 #if defined(__aarch64__)
 short_kernels(ring,capacity,first,last);
 #endif
 free(ring);assert(worst==0);return 0;
}
