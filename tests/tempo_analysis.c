/* SPDX-License-Identifier: MIT */
/* Standalone synthetic PCM front-end and estimator, no audio device needed. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include "../app/beat_features.h"
#include "../app/tempo.h"
int features(const float *pcm,int frames,float *out){
 BeatFeatures beats={0};
 for(int i=0;i<frames;i++)beat_sample(&beats,pcm[2*i],pcm[2*i+1]);
 int count=(int)fmin(beats.ticks,TEMPO_HISTORY);
 for(int i=0;i<count;i++)out[i]=beats.onset[(beats.ticks-count+i)%BEAT_HISTORY];
 return count;
}
double analyze(const float *data,int count,double *confidence){return tempo_estimate(data,count,confidence);}
/* Kick, alternating snare, offbeat hats, sustained stereo pad. mode 1 makes
 * hats dominant; mode 2 omits occasional kicks; mode 3 is anti-phase stereo. */
void fixture(float *out,int frames,double bpm,int mode){
 double period=60/bpm;
 uint32_t random=17;
 for(int i=0;i<frames;i++){
  double time=i/48000.,beat=floor(time/period),age=time-beat*period;
  random=random*1664525u+1013904223u;double noise=(random/4294967296.-.5)*2;
  double kick=.7*exp(-age*45)*sin(6.283185307179586*(55*age+1.5*(1-exp(-age*35))));
  if(mode==2 && (int)beat%7==3)kick=0;
  double snare=(int)beat%2?.28*noise*exp(-age*30):0;
  double hat_age=fmod(time+period*.5,period);
  double hat=(mode==1?.7:.09)*noise*exp(-hat_age*160);
  double pad=.24*sin(6.283185307179586*220*time)+.18*sin(6.283185307179586*329.63*time);
  double value=kick+snare+hat+pad;
  if(mode==4)value=.6*noise*exp(-age*45);
  if(mode==5)value=kick;
  out[i*2]=(float)value;out[i*2+1]=(float)(mode==3?-value:value);
 }
}

double analyze_pcm(const float *pcm,int frames,double *confidence){
 BeatFeatures beats={0};float data[4][TEMPO_HISTORY];
 for(int i=0;i<frames;i++)beat_sample(&beats,pcm[2*i],pcm[2*i+1]);
 int count=(int)fmin(beats.ticks,TEMPO_HISTORY);
 for(int i=0;i<count;i++){
  int slot=(beats.ticks-count+i)%BEAT_HISTORY;data[0][i]=beats.onset[slot];
  for(int band=0;band<3;band++)data[band+1][i]=beats.bands[band][slot];
 }
 return tempo_multiband(data,count,confidence);
}
void band_results(const float *pcm,int frames,double *values,double *confidence){
 BeatFeatures beats={0};float data[TEMPO_HISTORY];
 for(int i=0;i<frames;i++)beat_sample(&beats,pcm[2*i],pcm[2*i+1]);
 int count=(int)fmin(beats.ticks,TEMPO_HISTORY);
 for(int band=0;band<4;band++){
  for(int i=0;i<count;i++){int slot=(beats.ticks-count+i)%BEAT_HISTORY;data[i]=band?beats.bands[band-1][slot]:beats.onset[slot];}
  values[band]=tempo_estimate(data,count,&confidence[band]);
 }
}

int candidates(const float *data,int count,TempoCandidate *out){
 TempoResult result;double confidence;tempo_analyze(data,count,&confidence,&result);
 for(int i=0;i<result.count;i++)out[i]=result.candidates[i];
 return result.count;
}

double pulse_bands(const float *data,int count,double *confidence){
 return tempo_multiband_result_mode((const float (*)[TEMPO_HISTORY])data,count,confidence,NULL,1);
}
double metrical_bands(const float *data,int count,double *confidence){
 return tempo_multiband_result_mode((const float (*)[TEMPO_HISTORY])data,count,confidence,NULL,2);
}
