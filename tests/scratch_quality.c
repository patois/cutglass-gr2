/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(int argc,char **argv){
 int traced=argc>1; (void)argv;
 assert(filters_prepare());const double pi=3.14159265358979323846;
 const int capacity=65536;Engine *e=calloc(1,sizeof(*e));assert(e);
 e->capacity=capacity;e->ring=calloc(capacity*2,sizeof(float));assert(e->ring);pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->mix=e->mix_current=1;
 e->written=capacity;e->head_ready=e->held=1;e->gain=e->level=e->cut=1;
 e->position=e->target=capacity/2;e->velocity=2400*2*pi*4/RATE;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 for(int i=0;i<capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.5*sin(2*pi*1000*i/RATE));
 double smooth_error=0,linear_error=0,event_jump=0,linear_jump=0,last_velocity=e->velocity;int used=0,total=0;
 int16_t block[BLOCK*2];double reference[PEAK_SLOTS][2]={{0}};
 for(int segment=0;segment<100;segment++){
  int count=(int[]){384,480,576}[segment%3];double start=capacity/2.0+2400*sin(2*pi*4*total/RATE);
  double end=capacity/2.0+2400*sin(2*pi*4*(total+count)/RATE);
  double end_velocity=2400*2*pi*4/RATE*cos(2*pi*4*(total+count)/RATE);
  if(traced){start=e->target;if(scanf("%d %lf %lf",&count,&end,&end_velocity)!=3)return 2;assert(count>=96 && count<=2400);}
  double linear_velocity=(end-start)/count;
  if(segment)linear_jump+=fabs(linear_velocity-last_velocity);
  deck_drag(e,end-e->target,count/(double)RATE,end_velocity);
  double previous=e->velocity;
  for(int offset=0;offset<count;){
   int n=!offset?1:count-offset>BLOCK?BLOCK:count-offset;deck_render(e,block,n);
   if(!offset)event_jump=fmax(event_jump,fabs(e->velocity-previous));
   for(int i=0;i<n;i++){
    int t=total+offset+i;double angle=2*pi*4*t/RATE;

    double actual=block[2*i]/32768.;
    double truth=.5*sin(2*pi*1000*(capacity/2.0+2400*sin(angle))/RATE);
    double old=.5*sin(2*pi*1000*(start+(end-start)*(offset+i)/count)/RATE);
    reference[t%PEAK_SLOTS][0]=truth;reference[t%PEAK_SLOTS][1]=old;
    if(t<PEAK_LOOKAHEAD || fabs(cos(2*pi*4*(t-PEAK_LOOKAHEAD)/RATE))<.03)continue;
    truth=reference[(t+1)%PEAK_SLOTS][0];old=reference[(t+1)%PEAK_SLOTS][1];
    smooth_error+=(actual-truth)*(actual-truth);linear_error+=(old-truth)*(old-truth);used++;
   }
   offset+=n;
  }
  assert(fabs(e->position-end)<1e-6);last_velocity=linear_velocity;total+=count;
 }
 double smooth=sqrt(smooth_error/used),linear=sqrt(linear_error/used);
 printf("Synthetic 1 kHz tone / 4 Hz scratch: linear error %.8f, curved error %.8f, ratio %.2fx\n",linear,smooth,linear/smooth);
 if(traced){assert(smooth<linear*.9);}else{assert(smooth<linear*.1);assert(smooth<.003);}
 assert(event_jump<.005 && linear_jump>1);
 free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: curved scratch preserves endpoints and reduces synthetic motion distortion");
}
