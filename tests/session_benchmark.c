/* SPDX-License-Identifier: MIT
 * Compute-only shared-output timing probe. Opens no audio/input devices.
 * Synthetic held trajectories keep both reconstruction paths active. */
#include "../app/engine.c"
static double seconds(void){return audio_clock_ns(CLOCK_MONOTONIC)/1e9;}
static int integer_option(const char *text,int minimum,int maximum,int *value){
 char *end=NULL;errno=0;long parsed=strtol(text,&end,10);
 if(errno || end==text || *end || parsed<minimum || parsed>maximum)return 0;
 *value=(int)parsed;return 1;
}
static int placement(int cpu){
 #ifdef __linux__
 cpu_set_t allowed;
 if(sched_getaffinity(0,sizeof(allowed),&allowed)){perror("Read CPU placement");return 0;}
 if(cpu>=0){
  if(cpu>=CPU_SETSIZE || !CPU_ISSET(cpu,&allowed)){fprintf(stderr,"Requested CPU is outside the allowed set\n");return 0;}
  cpu_set_t wanted;CPU_ZERO(&wanted);CPU_SET(cpu,&wanted);
  if(sched_setaffinity(0,sizeof(wanted),&wanted)){perror("Set CPU placement");return 0;}
  if(sched_getaffinity(0,sizeof(allowed),&allowed)){perror("Verify CPU placement");return 0;}
  if(CPU_COUNT(&allowed)!=1 || !CPU_ISSET(cpu,&allowed))return 0;
 }
 int policy=0;struct sched_param param={0};
 if(pthread_getschedparam(pthread_self(),&policy,&param))return 0;
 printf("CPU affinity:");for(int i=0;i<CPU_SETSIZE;i++)if(CPU_ISSET(i,&allowed))printf(" %d",i);
 printf("; initial CPU %d; scheduler policy %d priority %d\n",sched_getcpu(),policy,param.sched_priority);
 #else
 if(cpu>=0){fprintf(stderr,"Explicit CPU placement requires Linux\n");return 0;}
 puts("CPU placement: OS selected; explicit affinity is unavailable on this platform");
 #endif
 return 1;
}
int main(int argc,char **argv){
 int phono=0,transition=0,switching=0,cpu=-1,helper=-1,loops=0;
 for(int i=1;i<argc;i++){
  if(!strcmp(argv[i],"--phono"))phono=1;
  else if(!strcmp(argv[i],"--phono-ii"))phono=2;
  else if(!strcmp(argv[i],"--phono-iii"))phono=3;
  else if(!strcmp(argv[i],"--transition"))transition=1;
  else if(!strcmp(argv[i],"--switch") && i+1<argc){if(!integer_option(argv[++i],1,2,&switching))return 2;}
  else if(!strcmp(argv[i],"--cpu") && i+1<argc){if(!integer_option(argv[++i],0,INT_MAX,&cpu))return 2;}
  else if(!strcmp(argv[i],"--helper") && i+1<argc){if(!integer_option(argv[++i],0,INT_MAX,&helper))return 2;}
  else if(!strcmp(argv[i],"--blocks") && i+1<argc){if(!integer_option(argv[++i],1,100000,&loops))return 2;}
  else{fprintf(stderr,"Usage: %s [--phono|--phono-ii|--phono-iii] [--transition|--switch 1|2] [--cpu N] [--helper N] [--blocks 1..100000]\n",argv[0]);return 2;}
 }
 if(!loops)loops=switching?192:160;
 if(switching && (transition || loops%64)){
  fprintf(stderr,"Use --switch without --transition and measure complete 64-block cycles\n");return 2;
 }
 if((transition || switching) && !phono)phono=1;
 if(helper>=0){
  if(cpu<0 || helper==cpu)return 2;
 #ifdef __linux__
  cpu_set_t allowed;
  if(sched_getaffinity(0,sizeof(allowed),&allowed) || helper>=CPU_SETSIZE || !CPU_ISSET(helper,&allowed))return 2;
 #endif
 }
 if(!placement(cpu))return 2;
 const int capacity=RATE*8;
 DeckSession *s=session_core_open(capacity);if(!s)return 2;
 if(helper>=0 && !stem_worker_start(s,helper,0)){session_core_close(s);return 2;}
 int16_t input[BLOCK*2],out[BLOCK*2];
 for(int n=0;n<capacity;n+=BLOCK){
  for(int j=0;j<BLOCK;j++)input[j*2]=input[j*2+1]=(int16_t)(9000*sin((n+j)*.13));
  if(!session_core_append(s,DECK_INPUT_ANALOG,input,BLOCK) ||
     !session_core_append(s,DECK_INPUT_USB,input,BLOCK)){session_core_close(s);return 2;}
 }
 session_core_mix(s,.5,0,1);s->mix_current=.5;
 for(int i=0;i<2;i++){
  Engine *e=s->deck[i];e->head_ready=e->held=1;e->level=e->cut=e->gain=1;
  if(i<switching)continue;
  e->cartridge=phono;e->phono_wet=e->phono_gain=phono!=0;
  e->accurate_wet=phono>=2;e->accurate.scratch_wet=phono==3;
 }
 const double rates[][2]={{1,1},{1,3.83},{3.83,-3.83},{11.73,-11.73},
                         {31.71,-31.71},{63.83,1},{63.83,-63.83}};
 printf("Shared two-deck %s%s; %d frames; budget %.3f ms; %d blocks/case\n",
        transition?"DIGITAL midpoint / ":"",((const char *[]){"DIGITAL","PHONO","PHONO II","PHONO III"})[phono],BLOCK,BLOCK*1000./RATE,loops);
 if(switching)printf("Switching %d deck(s) between DIGITAL and pickup every 32 blocks\n",switching);
 for(unsigned r=0;r<sizeof(rates)/sizeof(rates[0]);r++){
  double debt=0,peak=0;
  double sum=0,helper_sum=0,cpu_sum=0,maximum=0,cpu_maximum=0;int over=0,cpu_over=0,assisted=0;uint64_t checksum=1469598103934665603ULL;
  for(int n=-8;n<loops;n++){
   for(int i=0;i<2;i++){
    Engine *e=s->deck[i];double rate=rates[r][i];
    e->position=capacity/2.+fmod((n+8)*BLOCK*fabs(rate),capacity/4.);
    e->target=e->position+rate*BLOCK;e->remaining=BLOCK;
    if(transition)e->phono_wet=.5;
    if(i<switching && n>=0 && n%32==0)deck_set(e,20,n%64==0?phono:0);
   }
   uint64_t cpu_start=audio_clock_ns(CLOCK_THREAD_CPUTIME_ID);
   double start=seconds();int got=session_core_render(s,out,BLOCK);double elapsed=seconds()-start;
   double cpu=(audio_clock_ns(CLOCK_THREAD_CPUTIME_ID)-cpu_start)/1e9;
   if(got!=BLOCK){session_core_close(s);return 2;}
   for(int i=0;i<2;i++){
    Engine *e=s->deck[i];
    if(i<switching && n>=0 && n%32==18 && e->phono_wet!=(n%64<32?1.:0.)){
     fprintf(stderr,"Pickup fade did not finish in 19 blocks\n");session_core_close(s);return 2;
    }
    if(e->remaining!=0 || fabs(e->position-e->target)>1e-7 || e->gain<.999 || e->boundary){
     fprintf(stderr,"Synthetic trajectory left its active retained region\n");session_core_close(s);return 2;
    }
   }
   session_core_commit(s,0,BLOCK);
   if(n>=0){
    // Assume a deadline every BLOCK frames, with no credit for finishing
    // early once the queue is full. Excludes writes and device scheduling.
    debt=fmax(0,debt+elapsed*RATE-BLOCK);peak=fmax(peak,debt);
    assisted+=s->helper_cpu_ns!=0;helper_sum+=s->helper_cpu_ns/1e9;
    sum+=elapsed;cpu_sum+=cpu;maximum=fmax(maximum,elapsed);over+=elapsed>BLOCK/(double)RATE;
    cpu_maximum=fmax(cpu_maximum,cpu);cpu_over+=cpu>BLOCK/(double)RATE;
    for(int j=0;j<BLOCK*2;j++){checksum^=(uint16_t)out[j];checksum*=1099511628211ULL;}
   }
  }
  if(switching)printf("Peak render deficit %.1f frames (%.4f ms)\n",peak,peak*1000/RATE);
  if(helper>=0)printf("Helper %d blocks %d/%d mean %.4f ms\n",helper,assisted,loops,helper_sum*1000/loops);
  printf("%+6.2fx / %+6.2fx: wall mean %.4f ms; CPU mean %.4f ms; sampled wall max %.4f ms; over budget %d/%d; PCM %016llx; sampled CPU max %.4f ms; CPU over budget %d/%d\n",
         rates[r][0],rates[r][1],sum/loops*1000,cpu_sum/loops*1000,maximum*1000,over,loops,(unsigned long long)checksum,cpu_maximum*1000,cpu_over,loops);
 }
 session_core_close(s);return 0;
}
