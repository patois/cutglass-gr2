/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
int main(void){
 int maximum=0;
 for(int phono=0;phono<2;phono++){
  Engine *legacy=deck_core_open(65536,1,0),*core=deck_core_open(65536,1,0);assert(legacy && core);
  int16_t input[BLOCK*2];
  for(int n=0;n<400;n++){
   for(int i=0;i<BLOCK;i++)for(int ch=0;ch<2;ch++)input[i*2+ch]=(int16_t)(16000*sin((n*BLOCK+i)*(.113+ch*.037)));
   deck_append(legacy,input,BLOCK);deck_append(core,input,BLOCK);
  }
  legacy->head_ready=core->head_ready=1;legacy->position=legacy->target=core->position=core->target=20000;
  legacy->mechanics.record_omega=legacy->mechanics.platter_omega=core->mechanics.record_omega=core->mechanics.platter_omega=MK2_OMEGA;
  legacy->cartridge=core->cartridge=phono;PeakGuard master={0};master.lookahead=PEAK_LOOKAHEAD-PHONO_PHASE_DELAY;
  for(int n=0;n<100;n++){
   if(n==10){deck_set(legacy,10,1);deck_set(core,10,1);deck_drag(legacy,1000,.05,1);deck_drag(core,1000,.05,1);}
   if(n==35){deck_set(legacy,13,-2);deck_set(core,13,-2);}
   float stem[BLOCK*2];int16_t expected[BLOCK*2];deck_render(legacy,expected,BLOCK);deck_render_stem(core,stem,BLOCK);
   for(int i=0;i<BLOCK;i++){
    double mixed[2]={stem[i*2],stem[i*2+1]},protected[2];peak_guard(&master,mixed,protected);
    for(int ch=0;ch<2;ch++){int actual=(int)lrint(clamp(protected[ch]*32768,-32768,32767));int error=abs(actual-expected[i*2+ch]);if(error>maximum)maximum=error;assert(error<=1);}
   }
   assert(fabs(legacy->position-core->position)<1e-8);assert(fabs(legacy->rotation-core->rotation)<1e-8);
  }
  deck_close(core);deck_close(legacy);
 }
 printf("PASS: unprotected float deck stems plus one shared guard retain legacy DIGITAL/PHONO PCM within %d LSB, held/released motion and source phase\n",maximum);
}
