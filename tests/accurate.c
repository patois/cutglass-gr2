/* SPDX-License-Identifier: MIT */
#define main phono_reference_suite
#include "phono.c"
#undef main
static double complex accurate_analog(double f){
 double complex s=I*2*M_PI*f;
 double h0=750+47000;
 return h0/(.450*47000*400e-12*s*s+(.450+750*47000*400e-12)*s+h0)*(s*.007950)/(1+s*.007950);
}
static double complex accurate_transfer(double f){
 double complex h=0;
 for(int alias=0;alias<ACCURATE_OVERSAMPLE;alias++){
  double complex z=cexp(-I*2*M_PI*(f+alias*RATE)/(ACCURATE_OVERSAMPLE*RATE)),fir=0;
  for(int k=0;k<ACCURATE_TAPS;k++)fir+=accurate_fir[k]*cpow(z,k);
  h+=fir*fir*(accurate_b[0]+accurate_b[1]*z+accurate_b[2]*z*z)/(1+accurate_a[1]*z+accurate_a[2]*z*z)*(accurate_hp_b[0]+accurate_hp_b[1]*z)/(1+accurate_hp_a[1]*z);
 }
 return h;
}
static void scratch_pickup_test(void){
 // Independent bilinear frequency response at small signal levels.
 double frequencies[]={10,50,1000,12000,18000};
 for(int i=0;i<5;i++){
  double f=frequencies[i],w=2*M_PI*f/RATE;
  double complex arm=I*tan(w/16)/tan(M_PI*10/384000);
  double complex tip=I*tan(w/16)/tan(M_PI*18000/384000);
  double complex h=accurate_transfer(f)*arm*arm/(arm*arm+1.4*arm+1)/(tip*tip+1.2*tip+1);
  AccuratePickup p={.scratch_wet=1};
  for(int n=0;n<60000;n++){
   double in[2]={.1*cos(w*n),0},out[2];accurate_process(&p,in,out);
   if(n>=48000)assert(fabs(out[0]-.1*creal(h*cexp(I*w*n)))<1e-7);
   assert(out[1]==0);
  }
  for(int n=0;n<RATE;n++){
   double in[2]={0},out[2];accurate_process(&p,in,out);
   if(n==RATE-1)assert(fabs(out[0])<1e-12);
  }
 }
 assert(pickup_overload(.65)==.65 && pickup_overload(2)<1.05);
 assert(pickup_overload(-2)==-pickup_overload(2));
 Engine *pair[]={fixture(),fixture()};int16_t input[2*BLOCK],pcm[2*BLOCK];
 for(int n=0;n<2*RATE;n+=BLOCK){
  for(int i=0;i<BLOCK;i++){
   double t=2*M_PI*(n+i)/RATE;
   input[2*i]=(int16_t)(14500*sin(165*t)+6500*cos(1120*t)+2800*sin(3150*t));
   input[2*i+1]=-input[2*i];
  }
  for(int j=0;j<2;j++)deck_append(pair[j],input,BLOCK);
 }
 for(int j=0;j<2;j++){
  Engine *e=pair[j];e->head_ready=e->held=1;e->position=RATE;
  deck_set(e,20,2+j);
  for(int n=0;n<2600;n++)deck_render(e,pcm,1);
 }
 for(int fast=0;fast<2;fast++){
  double peak[2]={0},difference=0;
  for(int n=0;n<RATE;n++){
   double speed=(fast?6.:.7)*sin(2*M_PI*n*(fast?10:2)/RATE);
   for(int j=0;j<2;j++){
    Engine *e=pair[j];e->target=e->position+speed;e->remaining=1;deck_render(e,pcm,1);
    double y=e->rendered_vinyl[0];assert(isfinite(y) && fabs(y+e->rendered_vinyl[1])<1e-6);
    peak[j]=fmax(peak[j],fabs(y));
   }
   assert(pair[0]->position==pair[1]->position);
   difference+=fabs(pair[0]->rendered_vinyl[0]-pair[1]->rendered_vinyl[0]);
  }
  printf("PHONO II / III %s peaks %.4f / %.4f\n",fast?"fast":"baby",peak[0],peak[1]);
  assert(difference/RATE>.001 && peak[1]>.05);
  if(fast)assert(peak[1]<peak[0]);
 }
 Engine *e=pair[1];deck_set(e,20,2);deck_render(e,pcm,BLOCK);
 assert(fabs(e->accurate.scratch_wet-(1-BLOCK/2400.))<1e-12);
 deck_set(e,20,3);deck_render(e,pcm,BLOCK);assert(e->accurate.scratch_wet>.99999);
 deck_set(e,20,2);for(int i=0;i<2600;i++)deck_render(e,pcm,1);
 assert(e->accurate.scratch_wet==0 && e->accurate.arm[0].low==0);
 destroy(pair[0]);destroy(pair[1]);
}
static void exact_restart(void){
 // Force one copy to process all FIR taps even during long zero runs.
 for(int mode=0;mode<3;mode++){
  AccuratePickup full={.scratch_wet=mode*.5},fast=full;
  int quiet=0;
  for(int n=0;n<145000;n++){
   double in[2]={0},a[2],b[2];
   if(n<1000 || n>=143000){
    in[0]=1.5*sin(n*.086);in[1]=.9*cos(n*.23);
   }
   if(n==1031 || n==1064 || n==1129)in[n&1]=-.25;
   if(n==142000)in[1]=1e-22;
   full.zero_frames=0;
   accurate_process(&full,in,a);
   accurate_process(&fast,in,b);
   assert(a[0]==b[0] && a[1]==b[1]);
   assert(fast.input_cursor==full.input_cursor && fast.output_cursor==full.output_cursor);
   if(n==142000)assert(quiet && fast.zero_frames==0);
   if(fast.zero_frames==2*PICKUP_HISTORY){
    assert(pickup_empty(&fast) && a[0]==0 && a[1]==0);
    quiet++;
   }
  }
  assert(quiet>1024);
 }
 puts("PASS: exact stereo pickup tails, silence, cursor wrap and restart at three wet values");
}
static void output_history_test(void){
 /* Rebuild a chronological ring independently. Phase zero emits before
  * the next seven writes, including when those writes wrap the cursor. */
 for(int wet=0;wet<=2;wet++){
  AccuratePickup s={.scratch_wet=wet*.5};
  double history[ACCURATE_TAPS][2]={{0}};
  int cursor=0;
  for(int n=0;n<3*ACCURATE_TAPS;n++){
   double in[]={.47*sin(n*.37),-.27*cos(n*.131)},out[2];
   accurate_process(&s,in,out);
   for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
    int slot=ACCURATE_TAPS-1-cursor;
    for(int ch=0;ch<2;ch++){
     history[cursor][ch]=s.output[slot][ch];
     assert(s.output[slot+ACCURATE_TAPS][ch]==history[cursor][ch]);
     if(!phase){
      double expected=0;
      /* Keep Clang from fusing only the scalar reference while the
       * stereo loop uses separate products. Retain exact equality. */
      for(int k=0;k<ACCURATE_TAPS;k++){
       double product=accurate_fir[k]*history[(cursor+ACCURATE_TAPS-k)%ACCURATE_TAPS][ch];
       expected+=product;
      }
      assert(out[ch]==expected);
     }
    }
    cursor=(cursor+1)%ACCURATE_TAPS;
   }
   assert(s.output_cursor==cursor);
  }
 }
 puts("PASS: chronological stereo decimation at every mirrored history cursor");
}
static void stereo_circuit_test(void){
 /* Compare each intermediate phase with the scalar circuit, including
  * quiet-channel decay, overload and partial pickup transitions. */
 AccuratePickup s={0},reference={0};
 for(int n=0;n<8192;n++){
  double input[2]={n<3072?1.7*sin(.29*n):0,n>=2048?.52*cos(.117*n):0},out[2];
  reference.scratch_wet=s.scratch_wet=n<512?0:n<2912?(n-512)/2400.:1;
  int cursor=s.output_cursor;
  double phases[ACCURATE_OVERSAMPLE][2]={{0}};
  reference.input_cursor=s.input_cursor;
  for(int ch=0;ch<2;ch++)reference.input[s.input_cursor][ch]=input[ch];
  pickup_interpolate(&reference,phases);
  accurate_process(&s,input,out);
  for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++){
   for(int ch=0;ch<2;ch++){
    double expected=pickup_channel(&reference,ch,phases[phase][ch]);
    assert(fabs(s.output[ACCURATE_TAPS-1-cursor][ch]-expected)<1e-10);
   }
   if(++cursor==ACCURATE_TAPS)cursor=0;
  }
 }
 puts("PASS: stereo pickup phases match scalar coil, coupling, arm and tip");
}
static void interpolation_test(void){
 AccuratePickup s={0};
 for(int i=0;i<PICKUP_HISTORY;i++){
  s.input[i][0]=sin(i*.5321);s.input[i][1]=cos(i*.752);
 }
 for(int at=0;at<PICKUP_HISTORY;at++){
  double actual[ACCURATE_OVERSAMPLE][2]={{0}};
  s.input_cursor=at;pickup_interpolate(&s,actual);
  for(int phase=0;phase<ACCURATE_OVERSAMPLE;phase++)for(int ch=0;ch<2;ch++){
   double sum=0;
   for(int k=phase;k<ACCURATE_TAPS;k+=ACCURATE_OVERSAMPLE){
    int slot=(at+PICKUP_HISTORY-k/ACCURATE_OVERSAMPLE)%PICKUP_HISTORY;
    sum+=ACCURATE_OVERSAMPLE*accurate_fir[k]*s.input[slot][ch];
   }
   assert(fabs(actual[phase][ch]-sum)<1e-14);
  }
 }
}
int main(void){
 interpolation_test();output_history_test();stereo_circuit_test();
 assert(filters_prepare());exact_restart();scratch_pickup_test();double worst=0,worst_gain=0;
 double frequencies[]={5,20,50,100,1000,4000,8000,12000,15000,18000,20000};
 for(unsigned k=0;k<sizeof(frequencies)/sizeof(*frequencies);k++){
  double f=frequencies[k];AccuratePickup state={0};double sum=0,energy=0;
  double complex h=accurate_transfer(f);
  double gain_error=fabs(20*log10(cabs(h)/(cabs(accurate_analog(f))/cabs(accurate_analog(1000)))));
  worst_gain=fmax(worst_gain,gain_error);
  for(int n=0;n<96000;n++){
   double input[2]={.1*cos(2*M_PI*f*n/RATE),0},out[2];accurate_process(&state,input,out);
   if(n<48000)continue;
   double expected=.1*creal(h*cexp(I*2*M_PI*f*n/RATE));
   sum+=(out[0]-expected)*(out[0]-expected);energy+=expected*expected;
   assert(out[1]==0 && isfinite(out[0]));
  }
  double error=sqrt(sum/energy);worst=fmax(worst,error);assert(error<1e-8);
  if(gain_error>=.25){fprintf(stderr,"frequency %g gain error %g\n",f,gain_error);return 1;}
 }
 // Time-domain stopping: no output drive at rest, coupling and coil decay.
 AccuratePickup stopped={0};double out[2],zero[2]={0,0};
 for(int n=0;n<48000;n++){double input[2]={.1,.2};accurate_process(&stopped,input,out);}
 assert(fabs(out[0])+fabs(out[1])<1e-12);
 for(int n=0;n<48000;n++)accurate_process(&stopped,zero,out);
 assert(fabs(out[0])+fabs(out[1])<1e-12);
 // Entire retained capture/encode/resample/decode path, both directions.
 double rates[]={-4,-1,-.25,.25,1,4};
 for(unsigned k=0;k<sizeof(rates)/sizeof(*rates);k++){
  double speed=rates[k],frequency=1000;Engine *e=fixture();int16_t input[BLOCK*2],pcm[BLOCK*2];
  for(int n=0;n<e->capacity;n+=BLOCK){
   for(int i=0;i<BLOCK;i++){input[2*i]=(int16_t)lrint(32768*.02*cos(2*M_PI*frequency*(n+i)/RATE));input[2*i+1]=-input[2*i];}
   deck_append(e,input,BLOCK);
  }
  e->head_ready=e->held=1;deck_set(e,20,2);e->phono_wet=e->phono_gain=e->accurate_wet=1;e->position=RATE*2;
  double complex h=speed*response(speed*frequency)/response(frequency)*accurate_transfer(speed*frequency);
  double sum=0,energy=0;
  for(int n=0;n<128;n++){
   e->target=e->position+speed*BLOCK;e->remaining=BLOCK;deck_render(e,pcm,BLOCK);
   if(n<64)continue;
   for(int i=0;i<BLOCK;i++){
    double expected=.02*creal(h*cexp(I*2*M_PI*frequency*e->rendered[i].position/RATE));
    double y=e->rendered_vinyl[2*i];sum+=(y-expected)*(y-expected);energy+=expected*expected;
    assert(fabs(y+e->rendered_vinyl[2*i+1])<1e-7);
   }
  }
  assert(sqrt(sum/energy)<.003);
  // Reversible ramps, fixed mode IDs, invalid native requests fail to DIGITAL.
  deck_set(e,20,1);for(int n=0;n<20;n++)deck_render(e,pcm,BLOCK);assert(e->accurate_wet==0 && e->cartridge==1);
  deck_set(e,20,2);deck_render(e,pcm,BLOCK);assert(fabs(e->accurate_wet-BLOCK/2400.)<1e-12);
  deck_set(e,20,NAN);assert(e->cartridge==2); // Nonfinite requests are rejected globally.
  deck_set(e,20,4);assert(e->cartridge==0);
  destroy(e);
 }
 // The new chain follows actual variable-speed PHONO, including reversals,
 // without changing head motion, captured audio or the independent live path.
 Engine *pair[2]={fixture(),fixture()};int16_t input[BLOCK*2],pcm[2][BLOCK*2];
 for(int n=0;n<RATE*2;n+=BLOCK){
  for(int j=0;j<BLOCK;j++){input[2*j]=(int16_t)(1000*sin((n+j)*.13));input[2*j+1]=(int16_t)(700*cos((n+j)*.07));}
  for(int k=0;k<2;k++)deck_append(pair[k],input,BLOCK);
 }
 for(int k=0;k<2;k++){
  Engine *e=pair[k];e->head_ready=e->held=1;e->position=RATE;e->cartridge=k+1;e->phono_wet=e->phono_gain=1;e->accurate_wet=k;
  for(int j=0;j<PHONO_PHASE_DELAY;j++){e->alignment[j].phono_gain=1;e->alignment[j].wet=1;}
 }
 AccuratePickup oracle={0};double moving_error=0;
 for(int n=0;n<10000;n++){
  double speed=4*sin(2*M_PI*n/1500.);
  for(int k=0;k<2;k++){Engine *e=pair[k];e->target=e->position+speed;e->remaining=1;deck_render(e,pcm[k],1);}
  assert(pair[0]->position==pair[1]->position && pair[0]->velocity==pair[1]->velocity);
  double in[2]={pair[0]->rendered_vinyl[0],pair[0]->rendered_vinyl[1]},expected[2];accurate_process(&oracle,in,expected);
  for(int ch=0;ch<2;ch++)moving_error=fmax(moving_error,fabs(expected[ch]-pair[1]->rendered_vinyl[ch]));
 }
 if(moving_error>=2e-8){fprintf(stderr,"variable motion residual %g\n",moving_error);return 1;}
 deck_set(pair[1],9,0);
 for(int n=0;n<10;n++){pair[1]->target=pair[1]->position+BLOCK;pair[1]->remaining=BLOCK;deck_render(pair[1],pcm[1],BLOCK);}
 for(int i=0;i<BLOCK*2;i++)assert(pair[1]->rendered_vinyl[i]==0);
 assert(memcmp(pair[0]->ring,pair[1]->ring,(size_t)pair[0]->capacity*2*sizeof(float))==0);
 for(int k=0;k<2;k++){pair[k]->mix=pair[k]->mix_current=0;pair[k]->fader_gains=crossfader_gains(0,0,0);}
 for(int n=0;n<100;n++){
  for(int k=0;k<2;k++)deck_render(pair[k],pcm[k],BLOCK);
  if(n>4)assert(memcmp(pcm[0],pcm[1],sizeof(pcm[0]))==0);
 }
 destroy(pair[0]);destroy(pair[1]);
 printf("PASS: ACCURATE 8x circuit: spectral residual %.3g, analog magnitude error %.4f dB (5 Hz--20 kHz); signed engine, stop, stereo, mode/ramp checks\n",worst,worst_gain);
}
