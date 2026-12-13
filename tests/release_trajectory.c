/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);
 e->written=e->capacity;e->head_ready=e->held=e->playing=1;e->mix=e->mix_current=1;e->position=e->target=RATE*4;
 e->level=e->cut=e->gain=1;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;
 e->mechanics.platter_omega=MK2_OMEGA;e->mechanics.was_playing=1;
 for(int i=0;i<e->capacity;i++)e->ring[2*i]=e->ring[2*i+1]=(float)(.4*sin(2*3.14159265358979323846*1000*i/RATE));
 return e;
}
static void audio_frame(Engine *e){
 int16_t out[2];deck_render(e,out,1);DiagnosticFrame tag=e->rendered[0];
 double expected=.4*sin(2*3.14159265358979323846*1000*tag.position/RATE)*tag.gain;
 assert(fabs(out[0]/32768.-expected)<.00006);assert(out[0]==out[1]);
}
static void check_release_grip(void){
 const double grips[]={.01,.16,.35},speeds[]={-.995,.995,1.005,2};
 for(unsigned g=0;g<sizeof(grips)/sizeof(*grips);g++)
 for(unsigned v=0;v<sizeof(speeds)/sizeof(*speeds);v++){
  Engine *e=fixture();deck_set(e,17,grips[g]);deck_set(e,13,speeds[v]);
  assert(!e->held && e->velocity==speeds[v]);
  const double limit=1.25*e->mechanics.friction*e->mechanics.record_mass*9.80665*(2.0/3)*e->mechanics.record_radius;
  for(int n=0;n<256;n++){
   double before=e->velocity;audio_frame(e);
   double effective=(e->velocity-before)*MK2_OMEGA*record_inertia(&e->mechanics)*RATE;
   assert(fabs(effective)<=limit+1e-10);
   assert(fabs(effective-e->mechanics.slip_torque)<1e-10);
  }
  assert(!e->clipped);free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 }
 puts("PASS: native signed and near-platter releases retain bounded grip transfer and matched stereo PCM phase");
}
int main(void){
 assert(filters_prepare());check_release_grip();double ratios[]={0,.1,.5,1,2,3,4,8,12,24,64,10000};int selected=0;
 for(int sign=-1;sign<=1;sign+=2)for(unsigned a=0;a<sizeof(ratios)/sizeof(ratios[0]);a++)for(unsigned b=0;b<sizeof(ratios)/sizeof(ratios[0]);b++){
  double distance=sign*48.,frames=576,slope=distance/frames,v0=ratios[a]*slope,v1=ratios[b]*slope;
  TrajectoryShape shape=trajectory_shape(distance,frames,v0,v1);selected+=shape.rational;
  double previous=0;
  for(int i=0;i<=2000;i++){
   double position=trajectory_position(0,distance,frames,v0,v1,i/2000.,shape)*sign;
   assert(isfinite(position) && position>=previous-1e-10 && position>=-1e-10 && position<=48+1e-10);previous=position;
  }
  assert(previous==48);
  if(ratios[a]<=64 && ratios[b]<=64){
   double h=1e-8;
   double first=trajectory_position(0,distance,frames,v0,v1,h,shape)/(h*frames);
   double last=(distance-trajectory_position(0,distance,frames,v0,v1,1-h,shape))/(h*frames);
   assert(fabs(first-v0)<.0001*fmax(1,fabs(v0)));assert(fabs(last-v1)<.0001*fmax(1,fabs(v1)));
  }
 }
 assert(selected>0);assert(!trajectory_shape(48,576,48./576,48./576).rational);
 assert(!trajectory_shape(48,576,-1,1).rational);
 TrajectoryShape reverse=trajectory_shape(48,576,-1,1);
 assert(trajectory_position(0,48,576,-1,1,.01,reverse)<0); // Keep an explicitly opposing initial tangent.
 const int releases[]={1,4,12};
 for(int sign=-1;sign<=1;sign+=2)for(int midflight=0;midflight<2;midflight++)for(unsigned r=0;r<sizeof(releases)/sizeof(releases[0]);r++){
  int release=releases[r];
  Engine *e=fixture();double start=e->position;deck_stream_drag(e,sign*48,.012,sign);
  if(midflight)for(int i=0;i<960;i++)audio_frame(e);
  deck_set(e,13,sign*release);
  int count=0;double minimum=100,maximum=-100;
  while(e->held && count++<3000){
   audio_frame(e);double travel=sign*(e->position-start);
   assert(travel>=-1e-7 && travel<=48+1e-7 && e->velocity*sign>=-1e-7);
   minimum=fmin(minimum,e->velocity*sign);maximum=fmax(maximum,e->velocity*sign);
  }
  assert(!e->held && e->drag_shape.rational);assert(fabs(e->position-(start+sign*48))<1e-7);assert(e->velocity==sign*release);
  for(int i=0;i<128;i++)audio_frame(e);
  assert(!e->clipped);
  printf("Signed release %+d, midflight %d: oriented rate %.6f..%.6f; exact 48-frame endpoint and %dx momentum\n",sign,midflight,minimum,maximum,release);
  free(e->ring);pthread_mutex_destroy(&e->lock);free(e);
 }
 printf("PASS: monotone endpoints and derivatives across 288 shape cases (%d rational fallbacks), genuine opposing tangent and matched PCM phase\n",selected);
}
