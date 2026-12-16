/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
#include <complex.h>
static double complex biquad_response(double f){
 double complex z=cexp(-I*2*M_PI*f/RATE);
 return (phono_b[0]+phono_b[1]*z+phono_b[2]*z*z)/(1+phono_a[1]*z+phono_a[2]*z*z);
}
static double complex response(double f){
 double complex z=cexp(-I*2*M_PI*f/RATE),h=(phono_phase_first+z)/(1+phono_phase_first*z);
 for(int j=0;j<2;j++){
  double a1=phono_phase_pairs[j][0],a2=phono_phase_pairs[j][1];h*=(a2+a1*z+z*z)/(1+a1*z+a2*z*z);
 }
 return biquad_response(f)*h*cexp(I*2*M_PI*f/RATE*PHONO_PHASE_DELAY);
}
static double complex reference(double f){
 double complex s=I*2*M_PI*f;
 return (1+s*.000318)/((1+s*.00318)*(1+s*.000075));
}
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*4;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));e->groove=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring && e->groove);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->input_gain=1;e->mix=e->mix_current=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->level=e->gain=e->cut=1;
 return e;
}
static void destroy(Engine *e){free(e->ring);free(e->groove);pthread_mutex_destroy(&e->lock);free(e);}
int main(void){
 assert(filters_prepare());
 double worst=0,worst_phase=0;
 for(int i=0;i<=2000;i++){
  double f=20*pow(1000,i/2000.);
  double err=fabs(20*log10(cabs(response(f))/(cabs(reference(f))/cabs(reference(1000)))));
  worst=fmax(worst,err);worst_phase=fmax(worst_phase,fabs(carg(response(f)/reference(f)))*180/M_PI);
 }
 assert(worst<.327 && worst_phase<.65);
 // Both filters are stable, including the inverse: poles and zeros < 1.
 double pole_disc=phono_a[1]*phono_a[1]-4*phono_a[2];
 double z1=phono_b[1]/phono_b[0],z2=phono_b[2]/phono_b[0],zero_disc=z1*z1-4*z2;
 for(int sign=-1;sign<=1;sign+=2){
  assert(fabs((-phono_a[1]+sign*sqrt(pole_disc))/2)<1);
  assert(fabs((-z1+sign*sqrt(zero_disc))/2)<1);
 }
 PhonoFilter encode={0},decode={0};double sum=0,energy=0;uint32_t random=1;
 for(int i=0;i<48000;i++)for(int ch=0;ch<2;ch++){
  random=random*1664525u+1013904223u;double x=(int32_t)random/2147483648.;
  float stored=(float)phono_step(&encode,ch,x,1);
  double y=phono_step(&decode,ch,stored,0);sum+=(x-y)*(x-y);energy+=x*x;
 }
 double inverse_db=10*log10(sum/energy);assert(inverse_db<-125);
 // Silence lets both channels' independent replay states decay without denormals.
 for(int i=0;i<48000;i++)for(int ch=0;ch<2;ch++)assert(isfinite(phono_step(&decode,ch,0,0)));
 assert(fabs(decode.s[0][0])+fabs(decode.s[1][0])<1e-100);
 double rates[]={-8,-4,-2,-1,-.5,-.25,.25,.5,1,2,4,8},frequencies[]={100,1000,4000};int cases=0;double worst_pcm=0;
 for(unsigned r=0;r<sizeof(rates)/sizeof(rates[0]);r++)for(unsigned f=0;f<sizeof(frequencies)/sizeof(frequencies[0]);f++){
  double speed=rates[r],frequency=frequencies[f];if(fabs(speed)*frequency>16000)continue;
  Engine *e=fixture();int16_t input[BLOCK*2],out[BLOCK*2];
  for(int n=0;n<e->capacity;n+=BLOCK){
   for(int i=0;i<BLOCK;i++){input[2*i]=(int16_t)lrint(32768*.02*cos(2*M_PI*frequency*(n+i)/RATE));input[2*i+1]=-input[2*i];}
   deck_append(e,input,BLOCK);
  }
  e->head_ready=e->held=e->cartridge=1;e->phono_wet=e->phono_gain=1;e->position=RATE*2;
  double complex h=speed*response(speed*frequency)/response(frequency);sum=energy=0;
  for(int block=0;block<64;block++){
   e->target=e->position+speed*BLOCK;e->remaining=BLOCK;deck_render(e,out,BLOCK);
   if(block<24)continue;
   for(int i=0;i<BLOCK;i++){
    double expected=.02*creal(h*cexp(I*2*M_PI*frequency*e->rendered[i].position/RATE));
    double y=e->rendered_vinyl[2*i],error=y-expected;sum+=error*error;energy+=expected*expected;
    assert(fabs(y+e->rendered_vinyl[2*i+1])<1e-7);
   }
  }
  double relative=sqrt(sum/energy);worst_pcm=fmax(worst_pcm,relative);
  if(relative>=.003){fprintf(stderr,"speed %g f %g residual %g\n",speed,frequency,relative);return 1;}
  // At rest the pickup contributes zero drive; residual replay state decays.
  e->remaining=0;for(int n=0;n<100;n++)deck_render(e,out,BLOCK);
  for(int i=0;i<BLOCK*2;i++)assert(fabs(e->rendered_vinyl[i])<1e-12);
  destroy(e);cases++;
 }
 // Toggling pickup character must not alter the independent live branch.
 Engine *live[2]={fixture(),fixture()};int16_t input[BLOCK*2],pcm[2][BLOCK*2];
 for(int n=0;n<200;n++){
  for(int i=0;i<BLOCK;i++)input[2*i]=input[2*i+1]=(int16_t)(5000*sin((n*BLOCK+i)*.13));
  for(int j=0;j<2;j++)deck_append(live[j],input,BLOCK);
 }
 for(int j=0;j<2;j++){
  live[j]->mix=live[j]->mix_current=0;live[j]->held=live[j]->head_ready=1;live[j]->position=RATE/4;
 }
 deck_set(live[1],20,1);
 for(int n=0;n<60;n++){
  for(int j=0;j<2;j++)deck_render(live[j],pcm[j],BLOCK);
  assert(memcmp(pcm[0],pcm[1],sizeof(pcm[0]))==0);
 }
 destroy(live[0]);destroy(live[1]);
 // The encoded ring keeps the same absolute epoch at a non-power-of-two seam.
 Engine *wrapped=fixture();wrapped->capacity=1001;PhonoFilter check={0};float pre[30*BLOCK][2];
 for(int n=0;n<30;n++){
  for(int i=0;i<BLOCK*2;i++)input[i]=(int16_t)(20000*sin((n*BLOCK*2+i)*.71));
  for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)pre[n*BLOCK+i][ch]=(float)phono_step(&check,ch,input[2*i+ch]/32768.,1);
  deck_append(wrapped,input,BLOCK);
  uint64_t frontier=wrapped->written>PHONO_CAPTURE_LAG?wrapped->written-PHONO_CAPTURE_LAG:0;
  assert(wrapped->groove_written==frontier);
  for(uint64_t epoch=frontier>BLOCK?frontier-BLOCK:0;epoch<frontier;epoch++)for(int ch=0;ch<2;ch++){
   double expected=0;
   for(int k=0;k<PHONO_PHASE_TAPS;k++){
    int64_t source=(int64_t)epoch-PHONO_PHASE_DELAY+k;
    if(source>=0)expected+=phono_phase_impulse[k]*pre[source][ch];
   }
   assert(fabs(wrapped->groove[(epoch%wrapped->capacity)*2+ch]-expected)<2e-6);
  }
  for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)assert(wrapped->ring[(((uint64_t)n*BLOCK+i)%wrapped->capacity)*2+ch]==input[2*i+ch]/32768.f);
 }
 destroy(wrapped);
 // Wet switching is bounded, reversible, and leaves raw capture/export untouched.
 Engine *e=fixture();int16_t data[BLOCK*2],out[BLOCK*2];
 for(int i=0;i<BLOCK*2;i++)data[i]=12000;
 for(int n=0;n<200;n++)deck_append(e,data,BLOCK);
 e->head_ready=e->held=1;e->position=e->target=RATE/4;
 deck_set(e,20,1);deck_render(e,out,BLOCK);assert(fabs(e->phono_wet-BLOCK/2400.)<1e-12);
 deck_set(e,20,0);deck_render(e,out,BLOCK);assert(e->phono_wet<1e-12);
 int16_t exported[BLOCK*2];assert(deck_snapshot(e,exported,BLOCK)==BLOCK);
 for(int i=0;i<BLOCK*2;i++)assert(exported[i]==12000);
 destroy(e);
 printf("PASS: phono fit max %.6f dB / %.6f degrees; biquad inverse %.2f dBr; %d signed-speed engine cases worst residual %.6f\n",worst,worst_phase,inverse_db,cases,worst_pcm);
 return 0;
}
