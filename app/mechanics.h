/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * SL-1200MK2-inspired averaged mechanical model. Published constraints and
 * assumptions are distinguished in MODEL.md. This is not an IC netlist model. */
#ifndef CUTGLASS_MECHANICS_H
#define CUTGLASS_MECHANICS_H
#define MK2_OMEGA (3.14159265358979323846*2*(100.0/3)/60)
#define MK2_TORQUE (1.5*9.80665*.01)
#define MK2_PLATTER_INERTIA (.5*2*.166*.166)
typedef struct {
 double platter_omega,record_omega,integral,drive_torque,slip_torque;
 double record_mass,record_radius,friction;
 double nudge_pressure,nudge_load;int nudge_held;
 double push_request,push_pressure,push_torque,platter_hand_speed;int platter_held;
 int was_playing,braking;
} Mechanics;
static void mechanics_init(Mechanics *m){
 memset(m,0,sizeof(*m));m->record_mass=.14;m->record_radius=.1508;m->friction=.16;
}
static double mechanics_bound(double v,double lo,double hi){return fmax(lo,fmin(hi,v));}
static double record_inertia(const Mechanics *m){return .5*m->record_mass*(m->record_radius*m->record_radius+.00363*.00363);}
typedef struct {
 double inertia,peak,brake,friction,reduced_inertia;
} MechanicsLimits;
static inline MechanicsLimits mechanics_limits(const Mechanics *m,double startup,double brake){
 const double ip=MK2_PLATTER_INERTIA,ir=record_inertia(m);
 return (MechanicsLimits){ir,MK2_TORQUE*.7/fmax(.1,startup),ip*MK2_OMEGA/fmax(.05,brake),
  m->friction*m->record_mass*9.80665*(2.0/3)*m->record_radius,ip*ir/(ip+ir)};
}
/* For |x| >= 22 the gap between tanh(x) and signed unity is
 * less than 2 exp(-44), below half a binary64 ulp at unity. */
static inline double mechanics_tanh(double x){
 return fabs(x)>=22?copysign(1.,x):tanh(x);
}
static inline void mechanics_tick(Mechanics *m,int playing,double set_speed,int hand,double hand_speed,const MechanicsLimits *limits,double dt){
 const double ip=MK2_PLATTER_INERTIA,ir=limits->inertia;
 double wp=m->platter_held?m->platter_hand_speed*MK2_OMEGA:m->platter_omega,wr=hand_speed*MK2_OMEGA;
 if(playing!=m->was_playing){m->integral=0;m->braking=!playing;m->was_playing=playing;}
 double peak=limits->peak,torque=0;
 if(playing){
  double error=set_speed*MK2_OMEGA-wp;
  double command=.8*error+m->integral;
  torque=mechanics_bound(command,-peak,peak);
  if(fabs(command)<peak || command*error<0)m->integral=mechanics_bound(m->integral+2*error*dt,-peak,peak);
 }else if(m->braking){
  double limit=limits->brake;
  torque=-mechanics_bound(wp*ip/.02,-limit,limit);
  if(fabs(wp)<.003){wp=0;m->braking=0;torque=0;}
 }
 /* Custom rim-pressure macro: audio-clock attack/release, dissipative load.
  * Its force envelope is an application policy, not manufacturer calibration. */
 m->nudge_load=0;
 if(m->nudge_held || m->nudge_pressure>0){
  double target=m->nudge_held?1:0;
  m->nudge_pressure+=(target-m->nudge_pressure)*(-expm1(-dt/(m->nudge_held?.4:.06)));
  if(!m->nudge_held && m->nudge_pressure<1e-8)m->nudge_pressure=0;
  double reference=MK2_OMEGA*fmax(.1,fabs(set_speed));
  m->nudge_load=m->nudge_pressure*1.5*peak*tanh(wp/(reference*.8));
 }
 m->push_torque=0;
 if(m->push_request || m->push_pressure){
  m->push_pressure+=(m->push_request-m->push_pressure)*(-expm1(-dt/(m->push_request?.25:.06)));
  if(!m->push_request && fabs(m->push_pressure)<1e-8)m->push_pressure=0;
  double reference=MK2_OMEGA*fmax(.1,fabs(set_speed));
  m->push_torque=peak*(1.6*m->push_pressure-.35*fabs(m->push_pressure)*wp/reference);
 }
 double bearing=.0003*mechanics_tanh(wp/.01)+.00005*wp+m->nudge_load-m->push_torque;
 double friction_limit=limits->friction;
 double slip=wp-wr;
 double transfer=friction_limit*mechanics_tanh(slip/.02);
 double locked_acceleration=(torque-bearing)/(ip+ir);
 /* Joining two velocities needs an impulse as well as steady drive torque.
  * Permit static lock only when the complete one-step transfer fits the mat. */
 double locked_transfer=locked_acceleration*ir+slip*limits->reduced_inertia/dt;
 if(m->platter_held){
  if(!hand){
   wr+=transfer/ir*dt;
   if(slip*(wp-wr)<0)wr=wp;
  }
 }else if(!hand && fabs(slip)<.02 && fabs(locked_transfer)<=friction_limit*1.25){
  double shared=(wp*ip+wr*ir)/(ip+ir)+locked_acceleration*dt;
  wp=wr=shared;transfer=locked_transfer;
 }else{
  double before=slip;
  wp+=(torque-bearing-transfer)/ip*dt;
  if(!hand){
   wr+=transfer/ir*dt;
   if(before*(wp-wr)<0 && fabs(locked_transfer)<=friction_limit*1.25){wp=wr=(wp*ip+wr*ir)/(ip+ir);transfer=locked_transfer;}
  }
 }
 if(!playing && !m->braking && fabs(wp)<.003 && fabs(wr)<.003)wp=wr=0;
 m->platter_omega=wp;m->record_omega=wr;m->drive_torque=torque;m->slip_torque=transfer;
}
static inline void mechanics_step(Mechanics *m,int playing,double set_speed,int hand,double hand_speed,double startup,double brake,double dt){
 MechanicsLimits limits=mechanics_limits(m,startup,brake);
 mechanics_tick(m,playing,set_speed,hand,hand_speed,&limits,dt);
}
#endif
