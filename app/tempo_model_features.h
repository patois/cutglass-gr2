/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_TEMPO_MODEL_FEATURES_H
#define CUTGLASS_TEMPO_MODEL_FEATURES_H
/* Background-process frontend for the published Beat This! small model.
 * Source clock is 48 kHz stereo. Power pooling preserves anti-phase material;
 * no resampling, allocation or inference runs in an audio callback. */
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace cutglass_tempo_model {
constexpr int fft_size=1024, bands=128, ticks=800, source_rate=48000;
constexpr double pi=3.14159265358979323846;
inline int reflect(int index,int length){
 if(length<2)return 0;
 int period=2*(length-1);index%=period;if(index<0)index+=period;
 return index<length?index:period-index;
}
inline double mel(double hz){return hz<1000?hz/(200./3.):15+std::log(hz/1000)/(std::log(6.4)/27);}
inline double hz(double value){return value<15?value*(200./3.):1000*std::exp((value-15)*(std::log(6.4)/27));}
using Phases=std::array<std::complex<double>,fft_size>;
inline Phases fft_phases(){
  Phases phases{};
  // Retain the original recurrence and its rounding at each FFT stage.
  for(int length=2;length<=fft_size;length*=2){
   std::complex<double> step=std::polar(1.,-2*pi/length),phase=1.;
   for(int j=0;j<length/2;j++){
    phases[length/2+j]=phase;
    phase*=step;
   }
  }
  return phases;
}
inline void fft(std::array<std::complex<double>,fft_size>& data,const Phases &phases){
 for(int i=1,j=0;i<fft_size;i++){
  int bit=fft_size>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;
  if(i<j)std::swap(data[i],data[j]);
 }
 for(int length=2;length<=fft_size;length*=2){
  const auto *phase=phases.data()+length/2;
  for(int start=0;start<fft_size;start+=length){
   for(int j=0;j<length/2;j++){
    auto a=data[start+j],b=data[start+j+length/2]*phase[j];
    data[start+j]=a+b;data[start+j+length/2]=a-b;
   }
  }
 }
}
class Frontend {
 Phases phases=fft_phases();
 std::array<double,fft_size> window{};
 std::array<std::array<float,fft_size/2+1>,bands> filters{};
 std::array<int,bands> first{},last{};
 std::array<std::array<double,96>,147> resampler{};
 public:
 Frontend(){
  for(int i=0;i<fft_size;i++)window[i]=.5-.5*std::cos(2*pi*i/fft_size);
  double lower=mel(30),upper=mel(11000);
  for(int b=0;b<bands;b++){
   double left=hz(lower+(upper-lower)*b/(bands+1));
   double center=hz(lower+(upper-lower)*(b+1)/(bands+1));
   double right=hz(lower+(upper-lower)*(b+2)/(bands+1));
   first[b]=std::max(0,(int)std::ceil(left*fft_size/22050));
   last[b]=std::min(fft_size/2,(int)std::floor(right*fft_size/22050));
   for(int i=first[b];i<=last[b];i++){
    double frequency=i*22050./fft_size;
    filters[b][i]=(float)std::max(0.,std::min((frequency-left)/(center-left),(right-frequency)/(right-center)));
   }
  }
  /* Exact rational phase cycle, 48 kHz -> 22.05 kHz = 320/147.
   * A normalized windowed sinc provides anti-alias filtering. */
  constexpr double cutoff=.49*22050/source_rate;
  for(int p=0;p<147;p++){
   double sum=0;
   for(int j=0;j<96;j++){
    double x=j-47-p/147.;
    double sinc=std::abs(x)<1e-12?2*cutoff:std::sin(2*pi*cutoff*x)/(pi*x);
    double value=sinc*(.5+.5*std::cos(pi*x/48));
    resampler[p][j]=value;sum+=value;
   }
   for(double &value:resampler[p])value/=sum;
  }
 }
 std::vector<float> from_22050(const float *stereo,int frames)const{
  if(!stereo || frames!=22050*16)throw std::invalid_argument("Expected 16 seconds of model input");
  for(int i=0;i<frames*2;i++)if(!std::isfinite(stereo[i]))throw std::invalid_argument("Nonfinite model input");
  // Check the whole snapshot. A single stereo transient needs both transforms.
  bool mono=true;
  for(int i=0;i<frames;i++)if(stereo[2*i]!=stereo[2*i+1]){mono=false;break;}
  std::vector<float> result(ticks*bands);
  std::array<std::complex<double>,fft_size> data;
  for(int t=0;t<ticks;t++){
   std::array<double,fft_size/2+1> power{};
   int center=t*441;
   for(int ch=0;ch<(mono?1:2);ch++){
    for(int i=0;i<fft_size;i++)data[i]=stereo[2*reflect(center-fft_size/2+i,frames)+ch]*window[i];
    fft(data,phases);
    for(int i=0;i<=fft_size/2;i++)power[i]+=(mono?1.:.5)*std::norm(data[i]);
   }
   for(double &value:power)value=std::sqrt(value)/std::sqrt((double)fft_size);
   for(int b=0;b<bands;b++){
    double value=0;for(int i=first[b];i<=last[b];i++)value+=power[i]*filters[b][i];
    result[t*bands+b]=(float)std::log1p(1000*value);
   }
  }
  return result;
 }
 std::vector<float> operator()(const float *stereo,int frames)const{
  if(!stereo || frames!=source_rate*16)throw std::invalid_argument("Expected 16 seconds of source input");
  for(int i=0;i<frames*2;i++)if(!std::isfinite(stereo[i]))throw std::invalid_argument("Nonfinite source snapshot");
  int count=(int)((int64_t)frames*147/320);std::vector<float> samples(count*2);
  for(int i=0;i<count;){
   // Interleave four independent sums, keeping all 96 taps in source
   // order per output. Only boundary samples need reflected addressing.
   if(i*320/147>=47 && (i+3)*320/147+48<frames){
    const float *src[4];
    const double *weights[4];
    double acc[4][2]={};
    for(int k=0;k<4;k++){
     int pos=(i+k)*320;
     src[k]=stereo+2*(pos/147-47);
     weights[k]=resampler[pos%147].data();
    }
    for(int j=0;j<96;j++){
     for(int k=0;k<4;k++){
      acc[k][0]+=src[k][2*j]*weights[k][j];
      acc[k][1]+=src[k][2*j+1]*weights[k][j];
     }
    }
    for(int k=0;k<4;k++)for(int ch=0;ch<2;ch++)samples[2*(i+k)+ch]=(float)acc[k][ch];
    i+=4;continue;
   }
   int64_t position=(int64_t)i*320;int base=(int)(position/147),phase=(int)(position%147);
   double values[2]={0,0};
   for(int j=0;j<96;j++){
    int at=reflect(base+j-47,frames);
    for(int ch=0;ch<2;ch++)values[ch]+=stereo[2*at+ch]*resampler[phase][j];
   }
   for(int ch=0;ch<2;ch++)samples[2*i+ch]=(float)values[ch];
   i++;
  }
  return from_22050(samples.data(),count);
 }
};
}
#endif
