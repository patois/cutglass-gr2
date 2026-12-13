/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include "../app/deck_routing.h"
int main(void){
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int fa=0;fa<2;fa++)for(int fb=0;fb<2;fb++){
  DeckRouting r={{DECK_INPUT_USB,DECK_INPUT_USB},{0,0}},before=r,candidate={{a,b},{fa,fb}};
  int valid=!(a==DECK_INPUT_OTHER && b==DECK_INPUT_OTHER && !fa && !fb);
  assert(deck_routing_restore(&r,&candidate)==valid);
  if(!valid){assert(!memcmp(&r,&before,sizeof(r)));continue;}
  int order[2];assert(deck_routing_order(&r,order));assert(order[0]!=order[1]);
  if(a==DECK_INPUT_OTHER && !fa)assert(order[0]==1);
  if(b==DECK_INPUT_OTHER && !fb)assert(order[0]==0);
  for(int bus=DECK_INPUT_ANALOG;bus<=DECK_INPUT_USB;bus++)assert(deck_routing_subscribers(&r,bus)==((a==bus?1U:0U)|(b==bus?2U:0U)));
 }
 DeckRouting r={{DECK_INPUT_OTHER,DECK_INPUT_USB},{1,0}},before=r;
 assert(deck_routing_set(&r,1,DECK_INPUT_OTHER,1));
 assert(deck_routing_set(&r,0,DECK_INPUT_OTHER,0));before=r;
 assert(!deck_routing_set(&r,1,DECK_INPUT_OTHER,0));assert(!memcmp(&r,&before,sizeof(r)));
 assert(!deck_routing_set(&r,-1,DECK_INPUT_USB,0));assert(!deck_routing_set(&r,2,DECK_INPUT_USB,0));
 assert(!deck_routing_set(&r,0,3,0));assert(!deck_routing_set(&r,0,DECK_INPUT_ANALOG,2));
 assert(deck_routing_set(&r,0,DECK_INPUT_ANALOG,0));assert(deck_routing_set(&r,1,DECK_INPUT_OTHER,0));
 assert(!deck_routing_set(&r,0,DECK_INPUT_OTHER,0));
 puts("PASS: native two-deck routing transactions, topological order, hardware reader fanout, FILE-aware dependency ordering and reciprocal LIVE cycle rejection and unchanged valid routes after rejection");
}
