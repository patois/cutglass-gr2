/* SPDX-License-Identifier: MIT
 * Compute-only shared-output timing probe. Opens no audio/input devices.
 * Synthetic held trajectories keep both reconstruction paths active. */
#include "../app/engine.c"
static double seconds(void){return audio_clock_ns(CLOCK_MONOTONIC)/1e9;}
int main(int argc,char **argv){
 int phono=0,transition=0;
 for(int i=1;i<argc;i++){
  if(!strcmp(argv[i],"--phono"))phono=1;
  else if(!strcmp(argv[i],"--transition"))phono=transition=1;
  else{fprintf(stderr,"Usage: %s [--phono] [--transition]\n",argv[0]);return 2;}
 }
 const int capacity=RATE*8,loops=160;
 DeckSession *s=session_core_open(capacity);if(!s)return 2;
 int16_t input[BLOCK*2],out[BLOCK*2];
 for(int n=0;n<capacity;n+=BLOCK){
  for(int j=0;j<BLOCK;j++)input[j*2]=input[j*2+1]=(int16_t)(9000*sin((n+j)*.13));
  if(!session_core_append(s,DECK_INPUT_ANALOG,input,BLOCK) ||
     !session_core_append(s,DECK_INPUT_USB,input,BLOCK)){session_core_close(s);return 2;}
 }
 session_core_mix(s,.5,0,1);s->mix_current=.5;
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];e->head_ready=e->held=1;e->level=e->cut=e->gain=1;
  e->cartridge=phono;e->phono_wet=e->phono_gain=phono;
 }
 const double rates[][2]={{1,1},{1,3.83},{3.83,-3.83},{11.73,-11.73},
                         {31.71,-31.71},{63.83,1},{63.83,-63.83}};
 printf("Shared two-deck %s; %d frames; budget %.3f ms; %d blocks/case\n",
        transition?"DIGITAL/PHONO midpoint":phono?"PHONO":"DIGITAL",BLOCK,BLOCK*1000./RATE,loops);
 for(unsigned r=0;r<sizeof(rates)/sizeof(rates[0]);r++){
  double sum=0,cpu_sum=0,maximum=0;int over=0;
  for(int n=-8;n<loops;n++){
   for(int i=0;i<2;i++){
    Engine *e=s->deck[i];double rate=rates[r][i];
    e->position=capacity/2.+fmod((n+8)*BLOCK*fabs(rate),capacity/4.);
    e->target=e->position+rate*BLOCK;e->remaining=BLOCK;
    if(transition)e->phono_wet=.5;
   }
   uint64_t cpu_start=audio_clock_ns(CLOCK_THREAD_CPUTIME_ID);
   double start=seconds();int got=session_core_render(s,out,BLOCK);double elapsed=seconds()-start;
   double cpu=(audio_clock_ns(CLOCK_THREAD_CPUTIME_ID)-cpu_start)/1e9;
   if(got!=BLOCK){session_core_close(s);return 2;}
   session_core_commit(s,0,BLOCK);
   if(n>=0){sum+=elapsed;cpu_sum+=cpu;maximum=fmax(maximum,elapsed);over+=elapsed>BLOCK/(double)RATE;}
  }
  printf("%+6.2fx / %+6.2fx: wall mean %.4f ms; CPU mean %.4f ms; sampled wall max %.4f ms; over budget %d/%d\n",
         rates[r][0],rates[r][1],sum/loops*1000,cpu_sum/loops*1000,maximum*1000,over,loops);
 }
 session_core_close(s);return 0;
}
