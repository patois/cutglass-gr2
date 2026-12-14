/* SPDX-License-Identifier: MIT */
#include <dlfcn.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {
 uint64_t magic;
 int count,gil,kind;
 double values[6];
} Probe;

size_t input_probe_size(void){return sizeof(Probe);}
static void record(Probe *p,int kind){
 int (*check)(void)=dlsym(RTLD_DEFAULT,"PyGILState_Check");
 p->count++;p->kind=kind;p->gil=check?check():-1;
 if(p->magic!=UINT64_C(0x9fe5310212abc678))p->gil=-2;
}
void deck_stream_motion_delivery(Probe *p,double frames,double seconds,double velocity,double sigma,double half,double age){
 record(p,1);p->values[0]=frames;p->values[1]=seconds;p->values[2]=velocity;p->values[3]=sigma;p->values[4]=half;p->values[5]=age;
}
void deck_stream_motion(Probe *p,double frames,double seconds,double velocity,double sigma,double half){
 deck_stream_motion_delivery(p,frames,seconds,velocity,sigma,half,0);
}
void deck_platter_drag(Probe *p,double radians,double seconds,double velocity){
 record(p,2);p->values[0]=radians;p->values[1]=seconds;p->values[2]=velocity;p->values[3]=p->values[4]=p->values[5]=0;
}
