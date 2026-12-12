/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "../app/mechanics.h"
#define RATE 48000
static void run(Mechanics *m,double seconds,int playing,int hand,double speed){
 for(int i=0;i<(int)(seconds*RATE);i++)mechanics_step(m,playing,1,hand,hand?speed:m->record_omega/MK2_OMEGA,.7,.3,1.0/RATE);
}
int main(void){
 Mechanics m;mechanics_init(&m);double reached=0;
 for(int i=0;i<RATE*2;i++){
  mechanics_step(&m,1,1,0,m.record_omega/MK2_OMEGA,.7,.3,1.0/RATE);
  assert(fabs(m.drive_torque)<=MK2_TORQUE+1e-12);
  if(!reached && m.platter_omega>=MK2_OMEGA*.99)reached=(i+1.0)/RATE;
 }
 printf("Model buildup to 99%% of 33 1/3 RPM: %.4f seconds\n",reached);
 assert(reached>.6 && reached<.8);assert(fabs(m.platter_omega/MK2_OMEGA-1)<.01);
 // A stationary hand holds the record while the powered platter runs below it.
 run(&m,.5,1,1,0);assert(m.record_omega==0);assert(m.platter_omega>MK2_OMEGA*.9);
 assert(m.slip_torque>0);assert(m.drive_torque>0);
 // Release retains signed momentum; it is not replaced by the platter speed.
 mechanics_step(&m,1,1,0,-2,.7,.3,1.0/RATE);assert(m.record_omega< -1.99*MK2_OMEGA);
 run(&m,1.5,1,0,0);assert(fabs(m.record_omega/MK2_OMEGA-1)<.01);
 run(&m,1,0,0,0);assert(m.record_omega==0 && m.platter_omega==0);
 // With the electronic brake finished, an unpowered spin back-drives the platter.
 run(&m,.05,0,1,3);assert(m.platter_omega>0);
 run(&m,.3,0,0,0);assert(m.record_omega>0);
 // With no motor drive, internal slip cannot create energy or momentum.
 mechanics_init(&m);m.platter_omega=1;m.record_omega=5;
 for(int i=0;i<10000;i++){
  double ip=MK2_PLATTER_INERTIA,ir=record_inertia(&m),wp=m.platter_omega,wr=m.record_omega;
  double energy=.5*ip*wp*wp+.5*ir*wr*wr;
  double momentum=ip*wp+ir*wr;
  double bearing=.0003*tanh(wp/.01)+.00005*wp;
  mechanics_step(&m,0,0,0,wr/MK2_OMEGA,.7,.3,1.0/RATE);
  assert(.5*ip*m.platter_omega*m.platter_omega+.5*ir*m.record_omega*m.record_omega<=energy+1e-10);
  assert(fabs((ip*m.platter_omega+ir*m.record_omega)-(momentum-bearing/RATE))<1e-10);
 }
 // The custom corner macro is a dissipative platter load, not a head seek.
 mechanics_init(&m);run(&m,3,1,0,0);m.nudge_held=1;
 run(&m,.25,1,0,0);double short_hold=m.record_omega/MK2_OMEGA;
 assert(short_hold>.95 && short_hold<.995 && m.nudge_pressure>0);
 run(&m,1.25,1,0,0);double longer_hold=m.record_omega/MK2_OMEGA;
 assert(longer_hold<short_hold-.1 && longer_hold>.7);
 run(&m,8,1,0,0);assert(m.record_omega/MK2_OMEGA>.60 && m.record_omega/MK2_OMEGA<.68);
 double prior=m.record_omega;m.nudge_held=0;
 mechanics_step(&m,1,1,0,prior/MK2_OMEGA,.7,.3,1.0/RATE);
 assert(fabs(m.record_omega-prior)<.001);run(&m,3,1,0,0);
 assert(fabs(m.record_omega/MK2_OMEGA-1)<.001 && m.nudge_pressure==0);
 // Reversed/coasting platter motion loses energy to pressure in either direction.
 for(int sign=-1;sign<=1;sign+=2){
  mechanics_init(&m);m.nudge_held=1;m.nudge_pressure=1;
  m.platter_omega=m.record_omega=sign*MK2_OMEGA;
  for(int n=0;n<20000;n++){
   double ip=MK2_PLATTER_INERTIA,ir=record_inertia(&m);
   double energy=.5*ip*m.platter_omega*m.platter_omega+.5*ir*m.record_omega*m.record_omega;
   mechanics_step(&m,0,1,0,m.record_omega/MK2_OMEGA,.7,.3,1.0/RATE);
   assert(m.nudge_load*m.platter_omega>=-1e-10);
   assert(.5*ip*m.platter_omega*m.platter_omega+.5*ir*m.record_omega*m.record_omega<=energy+1e-10);
   assert(sign*m.platter_omega>=-1e-8 && sign*m.record_omega>=-1e-8);
  }
 }
 puts("PASS: torque bound, buildup, hand slip, signed release, braking, unpowered back-drive and progressive dissipative corner load");
}
