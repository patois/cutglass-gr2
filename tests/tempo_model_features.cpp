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
