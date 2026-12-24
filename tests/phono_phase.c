/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
#include <complex.h>
static double complex phase_response(double f){
 double complex z=cexp(-I*2*M_PI*f/RATE),h=(phono_phase_first+z)/(1+phono_phase_first*z);
 for(int j=0;j<2;j++){
  double a1=phono_phase_pairs[j][0],a2=phono_phase_pairs[j][1];h*=(a2+a1*z+z*z)/(1+a1*z+a2*z*z);
 }
 return h;
}
// Compare each published cell to the independent one-sample ring.
// Uneven synthetic chunks alternate integer input with the floating deck tap.
static void capture_blocks(void){
 enum { CAPACITY=389, MAX_COUNT=BLOCK*3+7 };
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=CAPACITY;
 e->ring=calloc(CAPACITY*2,sizeof(float));e->groove=calloc(CAPACITY*2,sizeof(float));
 assert(e->ring && e->groove);
 PhonoFilter filter={0};PhonoAdvance phase={0};uint32_t seed=517;
 float expected[CAPACITY*2]={0},floating[MAX_COUNT*2];int16_t input[MAX_COUNT*2];
 uint64_t written=0;
 for(int pass=0;pass<2;pass++)for(int block=0;block<=BLOCK+1;block++){
  int count=block>BLOCK?MAX_COUNT:block;
  int cross=(pass+block)%2;
  e->input_gain=block%3==0?1.5:.875;
  for(int n=0;n<count;n++){
   float pre[2],frame[2];
   for(int ch=0;ch<2;ch++){
    int i=n*2+ch;
    seed=1664525u*seed+1013904223u;
    input[i]=(int16_t)(seed>>16);
    floating[i]=i%61==0?NAN:(float)((int32_t)seed/2147483648.);
    double x=cross?floating[i]:input[i]/32768.;
    float sample=(float)clamp(isfinite(x)?x*e->input_gain:0,-1,1);
    pre[ch]=(float)phono_step(&filter,ch,sample,1);
   }
   phono_advance(&phase,pre,frame);
   if(written>=PHONO_CAPTURE_LAG)
    memcpy(expected+2*((written-PHONO_CAPTURE_LAG)%CAPACITY),frame,sizeof(frame));
   written++;
  }
  if(cross)deck_append_float(e,floating,count);else deck_append(e,input,count);
  assert(e->written==written);
  assert(e->groove_written==(written>PHONO_CAPTURE_LAG?written-PHONO_CAPTURE_LAG:0));
  assert(!memcmp(expected,e->groove,sizeof(expected)));
 }
 free(e->ring);free(e->groove);free(e);
}
int main(void){
 capture_blocks();
 assert(fabs(phono_phase_first)<1);
 for(int j=0;j<2;j++)assert(phono_phase_pairs[j][1]>=0 && phono_phase_pairs[j][1]<1 && fabs(phono_phase_pairs[j][0])<1+phono_phase_pairs[j][1]);
 double inverse_error=0,allpass_error=0;
 for(int n=0;n<=4000;n++){
  double f=RATE/2.*n/4000,omega=2*M_PI*f/RATE;double complex h=phase_response(f),inverse=0;
  for(int k=0;k<PHONO_PHASE_TAPS;k++)inverse+=phono_phase_impulse[k]*cexp(I*omega*k);
  allpass_error=fmax(allpass_error,fabs(cabs(h)-1));inverse_error=fmax(inverse_error,cabs(h*inverse-1));
 }
 assert(allpass_error<1e-12 && inverse_error<1e-10);
 // Independent full codec measurement after a declared settling prefix.
 // The raw float source includes enough future samples for every stored epoch.
 enum {N=48000};float (*raw)[2]=calloc(N+PHONO_CAPTURE_LAG,sizeof(*raw)),(*groove)[2]=calloc(N,sizeof(*groove));assert(raw && groove);
 PhonoFilter encode={0},decode={0};PhonoAdvance advance={0};PhonoPhase phase={0};uint32_t random=1;
 for(int n=0;n<N+PHONO_CAPTURE_LAG;n++){
  float pre[2],result[2];
  for(int ch=0;ch<2;ch++){
   random=random*1664525u+1013904223u;raw[n][ch]=(float)((int32_t)random/2147483648.);
   pre[ch]=(float)phono_step(&encode,ch,raw[n][ch],1);
  }
  phono_advance(&advance,pre,result);
  if(n>=PHONO_CAPTURE_LAG)for(int ch=0;ch<2;ch++)groove[n-PHONO_CAPTURE_LAG][ch]=result[ch];
 }
 double energy=0,error=0;
 for(int n=0;n<N;n++)for(int ch=0;ch<2;ch++){
  double y=phono_phase_step(&phase,ch,phono_step(&decode,ch,groove[n][ch],0));
  if(n>=24*BLOCK){double x=raw[n-PHONO_PHASE_DELAY][ch];energy+=x*x;error+=(x-y)*(x-y);}
 }
 double inverse_db=10*log10(error/energy);assert(inverse_db< -125);
 free(raw);free(groove);
 // No phase-corrected read may touch the capture frontier's unfilled cells.
 assert(filters_prepare());Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=4099;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));e->groove=malloc((size_t)e->capacity*2*sizeof(float));assert(e->ring && e->groove);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 for(int i=0;i<e->capacity*2;i++)e->groove[i]=NAN;
 e->head_ready=e->held=e->cartridge=1;e->mix=e->mix_current=e->level=e->cut=e->input_gain=1;
 e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;e->phono_wet=1;int16_t input[2]={1000,-1000},output[2];
 for(int n=0;n<e->capacity*3;n++){
  deck_append(e,input,1);e->position=e->target=fmax(oldest(e),(double)e->written-2);e->remaining=1;e->target+=.25;
  deck_render(e,output,1);assert(isfinite(e->rendered_vinyl[0]) && isfinite(e->rendered_vinyl[1]));
  assert(e->groove_written==(e->written>PHONO_CAPTURE_LAG?e->written-PHONO_CAPTURE_LAG:0));
 }
 free(e->groove);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 printf("PASS: stable allpass, full-band inverse error %.3g, phase codec inverse %.2f dBr, finite unfilled/wrapped frontier\n",inverse_error,inverse_db);
}
