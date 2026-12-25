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
static void check_grip_bound(void){
 const double dt=1.0/RATE;
 const double grips[]={.01,.04,.16,.35},masses[]={.035,.14,.25},radii[]={.0873,.1254,.1508};
 const double differences[]={-.021,-.019,-.001,-.00001,0,.00001,.001,.019,.021};
 const double speeds[]={-1,-.25,.25,1};
 for(unsigned g=0;g<sizeof(grips)/sizeof(*grips);g++)
 for(unsigned m=0;m<sizeof(masses)/sizeof(*masses);m++)
 for(unsigned r=0;r<sizeof(radii)/sizeof(*radii);r++)
 for(unsigned d=0;d<sizeof(differences)/sizeof(*differences);d++)
 for(unsigned v=0;v<sizeof(speeds)/sizeof(*speeds);v++)
 for(int powered=0;powered<2;powered++){
  Mechanics model;mechanics_init(&model);model.friction=grips[g];model.record_mass=masses[m];model.record_radius=radii[r];
  model.was_playing=powered;model.platter_omega=speeds[v]*MK2_OMEGA;model.record_omega=model.platter_omega+differences[d];
  const double limit=1.25*model.friction*model.record_mass*9.80665*(2.0/3)*model.record_radius;
  for(int i=0;i<256;i++){
   double before=model.record_omega,ip=MK2_PLATTER_INERTIA,ir=record_inertia(&model);
   double wp=model.platter_omega,bearing=.0003*tanh(wp/.01)+.00005*wp;
   double energy=.5*ip*wp*wp+.5*ir*before*before;
   mechanics_step(&model,powered,1,0,before/MK2_OMEGA,.7,.3,dt);
   double effective=(model.record_omega-before)*ir/dt;
   assert(fabs(effective)<=limit+1e-10);
   assert(fabs(effective-model.slip_torque)<1e-10);
   double reaction=(model.platter_omega-wp)*ip/dt;
   assert(fabs(reaction-(model.drive_torque-bearing-effective))<1e-10);
   if(!powered)assert(.5*ip*model.platter_omega*model.platter_omega+.5*ir*model.record_omega*model.record_omega<=energy+1e-12);
  }
 }
}
static void check_motor_blocks(void){
 for(int sign=-1;sign<=1;sign+=2){
  double edge=sign*22.;
  assert(mechanics_tanh(edge)==tanh(edge));
  assert(mechanics_tanh(nextafter(edge,0))==tanh(nextafter(edge,0)));
  assert(mechanics_tanh(sign*480.)==tanh(sign*480.));
 }
 Mechanics block;mechanics_init(&block);
 for(int i=0;i<1200;i++){
  block.record_mass=i%2?.035:.25;
  block.record_radius=i%3?.1508:.0873;
  block.friction=i%5?.16:.01;
  block.platter_held=i%13==0;block.platter_hand_speed=i%7-3.;
  block.nudge_held=i%17<3;block.push_request=i%11==0?1:0;
  double startup=i%2?.7:1.6,brake=i%3?.3:.1;
  Mechanics reference=block;
  MechanicsLimits limits=mechanics_limits(&block,startup,brake);
  for(int j=0;j<72;j++){
   int playing=i%120<90,hand=i%19<7;
   double target=playing?(i%2?1.:1.35)*(j<19?1.02:1.):0.;
   double velocity=hand?(j-36)*.08:reference.record_omega/MK2_OMEGA;
   mechanics_step(&reference,playing,target,hand,velocity,startup,brake,1.0/RATE);
   mechanics_tick(&block,playing,target,hand,velocity,&limits,1.0/RATE);
   assert(block.record_omega==reference.record_omega && block.platter_omega==reference.platter_omega);
   assert(block.drive_torque==reference.drive_torque && block.slip_torque==reference.slip_torque);
  }
 }
}
int main(void){
 check_motor_blocks();
 check_grip_bound();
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
 puts("PASS: bounded near-lock friction/reaction across 2592 signed cases, buildup, hand slip, signed release, braking, unpowered back-drive and progressive dissipative corner load");
}
