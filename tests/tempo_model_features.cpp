// SPDX-License-Identifier: MIT
#include "../app/tempo_model_features.h"
#include <limits>
extern "C" int fixture_model_features(float *out,int anti,int corrupt,int rate){
 try{
  using namespace cutglass_tempo_model;
  int frames=rate*16;std::vector<float> pcm(frames*2);
  double frequency=22050.*20/1024;
  for(int i=0;i<frames;i++){
   float value=(float)(.1*std::sin(2*pi*frequency*i/rate));
   pcm[2*i]=value;pcm[2*i+1]=anti?-value:value;
  }
  if(corrupt)pcm[1000]=std::numeric_limits<float>::quiet_NaN();
  Frontend f;auto values=rate==22050?f.from_22050(pcm.data(),frames):f(pcm.data(),frames);
  std::copy(values.begin(),values.end(),out);return 1;
 }catch(const std::invalid_argument&){return 0;}
}
extern "C" int reject_short_model_input(){
 using namespace cutglass_tempo_model;
 std::vector<float> pcm(48000*2);Frontend f;
 try{f(pcm.data(),48000);return 0;}catch(const std::invalid_argument&){return 1;}
}

// Independent original scalar phase recurrence and reflected addressing.
extern "C" int check_model_frontend(){
 using namespace cutglass_tempo_model;
 Frontend frontend;
 Phases actual{};
 for(int i=0;i<fft_size;i++)actual[i]=std::sin(.037*i)+.1*std::cos(.713*i);
 auto expected=actual;
 for(int i=1,j=0;i<fft_size;i++){
  int bit=fft_size>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;
  if(i<j)std::swap(expected[i],expected[j]);
 }
 for(int length=2;length<=fft_size;length*=2){
  auto step=std::polar(1.,-2*pi/length);
  for(int start=0;start<fft_size;start+=length){
   std::complex<double> phase=1.;
   for(int j=0;j<length/2;j++){
    auto a=expected[start+j],b=expected[start+j+length/2]*phase;
    expected[start+j]=a+b;expected[start+j+length/2]=a-b;phase*=step;
   }
  }
 }
 fft(actual,fft_phases());
 // Fused complex multiplies can differ at double precision between
 // the cached and scalar recurrence. Compare final float features exactly.
 for(int i=0;i<fft_size;i++)if(!(std::abs(actual[i]-expected[i])<2e-11))return 0;
 constexpr int n=source_rate*16,m=22050*16;
 std::vector<float> pcm(2*n),samples(2*m);
 uint32_t seed=1021;
 for(float &v:pcm){seed=1664525*seed+1013904223;v=float(seed)/2147483648.f-1.f;}
 std::array<std::array<double,96>,147> weights{};
 for(int p=0;p<147;p++){
  double sum=0;
  constexpr double cutoff=.49*22050/source_rate;
  for(int j=0;j<96;j++){
   double x=j-47-p/147.;
   double sinc=std::abs(x)<1e-12?2*cutoff:std::sin(2*pi*cutoff*x)/(pi*x);
   weights[p][j]=sinc*(.5+.5*std::cos(pi*x/48));
   sum+=weights[p][j];
  }
  for(double &value:weights[p])value/=sum;
 }
 for(int i=0;i<m;i++)for(int ch=0;ch<2;ch++){
  double sum=0;
  for(int j=0;j<96;j++)sum+=pcm[2*reflect(i*320/147+j-47,n)+ch]*weights[i*320%147][j];
  samples[2*i+ch]=(float)sum;
 }
 return frontend(pcm.data(),n)==frontend.from_22050(samples.data(),m);
}
