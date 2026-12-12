/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static double run(Engine *e,double seconds){
 double energy=0;int samples_count=0;
 float samples[BLOCK*2];int frames=(int)(seconds*RATE);
 while(frames){int n=frames>BLOCK?BLOCK:frames;deck_render_stem(e,samples,n);frames-=n;
  for(int i=0;i<n*2;i++){assert(isfinite(samples[i]));energy+=samples[i]*samples[i];samples_count++;}
 }
 return energy/fmax(1,samples_count);
}
int main(void){
 Engine *e=deck_core_open(RATE*40,1,0);assert(e);
 int16_t input[BLOCK*2];
 for(int n=0;n<11250;n++){
  for(int i=0;i<BLOCK;i++)input[2*i]=input[2*i+1]=(int16_t)(10000*sin((n*BLOCK+i)*.13));
  deck_append(e,input,BLOCK);
 }
 e->head_ready=1;e->position=e->target=RATE*15;run(e,2);
 double pitch=e->pitch;
 deck_set(e,29,1);assert(run(e,4)>1e-6);assert(e->motor_velocity>1.5 && e->motor_velocity<1.8);
 deck_set(e,29,-1);assert(run(e,6)>1e-6);assert(e->motor_velocity< -1.5 && e->motor_velocity> -1.8);
 deck_set(e,29,0);run(e,4);assert(fabs(e->motor_velocity-1)<.01 && e->pitch==pitch);
 // The rim hand constrains the platter; the record decelerates through friction.
 deck_set(e,30,1);run(e,1./RATE);assert(e->motor_velocity==0 && e->velocity>.9);
 run(e,.3);assert(fabs(e->velocity)<1e-6);
 double start=e->platter_rotation;
 deck_platter_drag(e,-.4,.02,-.4/(.02*MK2_OMEGA));run(e,.02);
 assert(fabs((e->platter_rotation-start)*2*M_PI+.4)<1e-8);
 assert(e->motor_velocity<0 && e->velocity<0 && e->velocity>e->motor_velocity);
 // Two hands can hold the record while moving the platter in either direction.
 deck_set(e,10,1);double head=e->position;
 deck_platter_drag(e,.2,.02,.2/(.02*MK2_OMEGA));run(e,.02);assert(e->position==head && e->motor_velocity>0);
 deck_set(e,31,-1);run(e,1./RATE);assert(!e->platter.held && e->motor_velocity<-.99);
 deck_set(e,13,0);run(e,3);assert(fabs(e->motor_velocity-1)<.01 && fabs(e->velocity-1)<.01);
 deck_set(e,30,1);deck_platter_drag(e,1,.05,1);deck_set(e,30,0);run(e,1./RATE);
 assert(!e->platter.held && !e->platter.count && fabs(e->motor_velocity)<.001);
 Status s;deck_status(e,&s,NULL);assert(!s.platter_held && s.push_pressure==0);
 deck_close(e);
 puts("PASS: bidirectional force, unchanged pitch, rim angle conservation, record/platter slip, separate hand holds and motor recovery");
}
