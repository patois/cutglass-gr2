/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static Engine *fixture(void){
 Engine *e=calloc(1,sizeof(*e));assert(e);e->capacity=RATE*8;e->ring=calloc((size_t)e->capacity*2,sizeof(float));assert(e->ring);
 pthread_mutex_init(&e->lock,NULL);mechanics_init(&e->mechanics);e->tracking=1;e->mix=e->mix_current=1;e->written=e->capacity;e->head_ready=e->held=1;
 e->position=e->target=RATE*4;e->rpm=100./3;e->torque=1/.7;e->brake=1/.3;return e;
}
static void render(Engine *e,int n){int16_t data[BLOCK*2];while(n){int count=n>BLOCK?BLOCK:n;deck_render(e,data,count);n-=count;}}
static void destroy(Engine *e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}
/* A held outward step followed by the same measured return used to
 * drift a few frames on every re-grab. Exercise both sources of anchor. */
static void held_returns(void){
 for(int sign=-1;sign<=1;sign+=2)for(int regrab=0;regrab<=1;regrab++){
  Engine *e=fixture();deck_set(e,10,1);
  double origin=e->position;
  for(int n=0;n<64;n++){
   if(regrab)deck_set(e,10,1);
   for(int i=0;i<2;i++){
    double delta=(i?-sign:sign)*407.224155,dt=i?.0128:.020;
    double target=e->position+delta,rate=delta/(RATE*dt);
    deck_stream_motion(e,delta,dt,rate,i?7.586286:7.598543,i?13.220247:15.472221);
    int16_t out[2];
    for(int j=0;j<DRAG_MIN_TIMELINE_DELAY;j++){
     deck_render(e,out,1);
     assert(delta*e->velocity>=-1e-6 && fabs(e->velocity)<=1.05*fabs(rate));
    }
    assert(fabs(e->position-target)<1e-6);
    render(e,3000);
    assert(e->velocity==0 && fabs(e->position-target)<1e-6);
   }
   assert(fabs(e->position-origin)<1e-6);
   if(regrab)deck_set(e,13,0);
  }
  assert(e->tracked_nodes==128 && !e->tracking_failures);
  destroy(e);
 }
}
/* A change-only successor arrives during the final 32 samples of a
 * held stop. Check both isolated and established strokes. The successor
 * must still play, on time and in the requested direction. */
static void braking_returns(void){
 Engine *e=fixture();
 for(int sign=-1;sign<=1;sign+=2)for(int prior=0;prior<=4;prior+=4)
 for(int left=1;left<=32;left++)for(int k=0;k<4;k++){
  const int dt=576;
  double first=.7*sign,next=(double[]){.7,1.1,-.7,0}[k]*sign;
  e->position=RATE*4;deck_set(e,10,1);
  for(int n=0;n<prior;n++){
   deck_stream_motion(e,dt*first,.012,first,7,15);render(e,dt);
  }
  deck_stream_motion(e,dt*first,.012,first,7,15);
  render(e,DRAG_MIN_TIMELINE_DELAY-left);
  assert(e->remaining==left && e->drag_v1==0);
  double stop=e->drag_end,raw=e->target;
  deck_stream_motion(e,dt*next,.012,next,7,15);
  assert(e->drag_end==stop && e->remaining==left);
  int16_t out[2];
  for(int j=0;j<left+dt;j++){
   deck_render(e,out,1);
   assert(fabs(e->velocity)<1.25);
   if(j+1==left)assert(fabs(e->position-stop)<1e-6);
  }
  assert(fabs(e->position-raw-dt*next)<=15.000001 && !e->remaining);
  if(next)assert((e->position-stop)*next>0);
 }
 assert(!e->tracking_failures && !e->motion_extensions);
 destroy(e);
}
int main(void){
 // The kinematic prior must reproduce noiseless polynomials without changing
 // their scale; this is independent of quantized gesture quality comparisons.
 for(int degree=1;degree<=3;degree++){
  TouchTracker t;touch_tracker_init(&t,1e9,5,12);double time=0;
  for(int n=0;n<500;n++){
   double frames=(double[]){384,480,576}[n%3];time+=frames/480.;double raw=1e9+pow(time,degree),out[3];
   assert(touch_tracker_step(&t,raw,frames,5,12,out)>0);
   if(n>50)assert(fabs(out[0]-raw)<1e-4);
  }
 }
 // Compare the newest position with the same model at fixed process noise.
 // Both see identical quantized coordinates, including the turns.
 for(int hz=6;hz<=10;hz++){
  TouchTracker fixed,adaptive;
  touch_tracker_init(&adaptive,0,10,24);fixed=adaptive;
  double baseline=0,error=0;
  for(int n=1;n<=400;n++){
   double pos=1400*sin(hz*.06283185307179586*n),raw=round(pos/35)*35,x[3],y[3];
   fixed.turn_noise=0;
   assert(touch_tracker_step(&fixed,raw,480,10,24,x)>0);
   assert(touch_tracker_step(&adaptive,raw,480,10,24,y)>0);
   if(n>20){baseline+=pow(x[0]-pos,2);error+=pow(y[0]-pos,2);}
  }
  assert(error<.95*baseline);
  assert(adaptive.turn_noise>0);
  double out[3];
  for(int n=0;n<100;n++)assert(touch_tracker_step(&adaptive,0,480,10,24,out)>0);
  assert(adaptive.turn_noise==0);
  assert(touch_tracker_step(&adaptive,1400,480,10,24,out)>0 && adaptive.turn_noise==4);
  touch_tracker_init(&adaptive,0,10,24);
  for(int n=1;n<=100;n++){
   assert(touch_tracker_step(&adaptive,n%2?175:0,480,10,24,out)>0);
   assert(adaptive.turn_noise==0);
  }
 }
 // Wide dynamic range, irregular intervals, independent bounds on every past
 // emitted node, finite symmetric covariance and explicit bad-input fallback.
 double sigmas[]={.01,.1,1,5,50,500};uint32_t random=1;int total=0;
 for(unsigned s=0;s<sizeof(sigmas)/sizeof(sigmas[0]);s++){
  double sigma=sigmas[s],half=sigma*sqrt(6),history[3]={1e9,1e9,1e9};TouchTracker t;touch_tracker_init(&t,1e9,sigma,half);
  for(int n=0;n<3000;n++){
   random=random*1664525u+1013904223u;
   double raw=1e9+1000*sin(n*.13)+(int32_t)random/2147483648.*sigma,out[3];
   for(int k=2;k>0;k--)history[k]=history[k-1];
   history[0]=raw;
   int count=touch_tracker_step(&t,raw,(double[]){96,192,384,480,576,1200,2400,4800,9600,48000}[n%10],sigma,half,out);assert(count>0);
   assert(t.turn_noise>=0 && t.turn_noise<=4);
   for(int k=0;k<count;k++)assert(isfinite(out[k]) && fabs(out[k]-history[k])<=half+1e-6);
   for(int i=0;i<TOUCH_STATES;i++){
    assert(t.p[i][i]>=-1e-6);
    for(int j=0;j<TOUCH_STATES;j++)assert(fabs(t.p[i][j]-t.p[j][i])<1e-7*fmax(1,fabs(t.p[i][j])));
   }
   total++;
  }
  double out[3];assert(touch_tracker_step(&t,NAN,480,sigma,half,out)==0 && !t.count);
 }
 assert(filters_prepare());held_returns();braking_returns();Engine *e=fixture();int16_t frame[2];
 for(int sign=-1;sign<=1;sign+=2){
  e->position=e->target=RATE*4;deck_set(e,10,1);
  for(int event=0;event<300;event++){
   random=random*1664525u+1013904223u;double delta=sign*(1.+random%100);
   deck_stream_motion(e,delta,.012,0,10,20);
   for(int n=0;n<576;n++){deck_render(e,frame,1);assert(sign*e->velocity>=-1e-8);}
  }
  render(e,2400);double held=e->position;render(e,4800);assert(e->position==held && e->velocity==0);
  deck_stream_motion(e,0,.012,0,10,20);render(e,4800);assert(e->position==held);
 }
 assert(e->tracked_nodes>0 && e->tracking_replans>0 && !e->tracking_failures);destroy(e);
 // DIRECT with valid grid metadata stays bit-identical to the legacy API.
 Engine *one=fixture(),*two=fixture();deck_set(one,21,0);deck_set(two,21,0);
 for(int i=0;i<one->capacity*2;i++)one->ring[i]=two->ring[i]=.3f*sin(i*.13);
 one->level=two->level=one->gain=two->gain=one->cut=two->cut=1;
 int16_t a[BLOCK*2],b[BLOCK*2];
 for(int i=0;i<100;i++){
  double delta=480*sin(i*.12);deck_stream_motion(one,delta,.012,0,5,12);deck_stream_drag(two,delta,.012,0);
  for(int n=0;n<576;n+=BLOCK){int count=576-n>BLOCK?BLOCK:576-n;deck_render(one,a,count);deck_render(two,b,count);assert(memcmp(a,b,(size_t)count*2*sizeof(int16_t))==0);}
 }
 assert(!one->tracked_nodes && one->position==two->position);destroy(one);destroy(two);
 printf("PASS: held returns, braking continuations, polynomial scale, %d bounded numerical cases, monotone signed motion, held silence, zero movement, DIRECT identity\n",total);
}
