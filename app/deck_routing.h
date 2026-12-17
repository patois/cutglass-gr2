/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Shared-session routing. FILE playback breaks an audible dependency even
 * while background capture continues. Returning both reciprocal decks to LIVE
 * must fail atomically, including simultaneous file-worker mode changes.
 */
#ifndef CUTGLASS_DECK_ROUTING_H
#define CUTGLASS_DECK_ROUTING_H
#include <string.h>
enum {DECK_INPUT_ANALOG,DECK_INPUT_USB,DECK_INPUT_OTHER};
typedef struct {int capture[2],file[2];} DeckRouting;
static inline int deck_routing_valid(const DeckRouting *r){
 for(int i=0;i<2;i++)if(r->capture[i]<DECK_INPUT_ANALOG || r->capture[i]>DECK_INPUT_OTHER || r->file[i]<0 || r->file[i]>1)return 0;
 return !(r->capture[0]==DECK_INPUT_OTHER && r->capture[1]==DECK_INPUT_OTHER && !r->file[0] && !r->file[1]);
}
static inline int deck_routing_restore(DeckRouting *r,const DeckRouting *candidate){
 if(!deck_routing_valid(candidate))return 0;
 *r=*candidate;return 1;
}
static inline int deck_routing_set(DeckRouting *r,int deck,int capture,int file){
 if(deck<0 || deck>1)return 0;
 DeckRouting next=*r;next.capture[deck]=capture;next.file[deck]=file;
 return deck_routing_restore(r,&next);
}
static inline int deck_routing_order(const DeckRouting *r,int order[2]){
 if(!deck_routing_valid(r))return 0;
 order[0]=r->capture[0]==DECK_INPUT_OTHER?(r->capture[1]==DECK_INPUT_OTHER?(r->file[0]?0:1):1):0;
 order[1]=1-order[0];return 1;
}
static inline unsigned deck_routing_pack(const DeckRouting *r){
 return (unsigned)r->capture[0]|((unsigned)r->capture[1]<<2)|((unsigned)r->file[0]<<4)|((unsigned)r->file[1]<<5);
}
static inline DeckRouting deck_routing_unpack(unsigned word){
 return (DeckRouting){{(int)(word&3),(int)((word>>2)&3)},{(int)((word>>4)&1),(int)((word>>5)&1)}};
}
static inline DeckRouting deck_routing_load(const unsigned *word){return deck_routing_unpack(__atomic_load_n(word,__ATOMIC_ACQUIRE));}
/* A negative field retains its current value. One CAS protects the complete
 * graph without taking the session lock from inside a deck/file lock. */
static inline int deck_routing_change(unsigned *word,int deck,int capture,int file,DeckRouting *applied){
 if(deck<0 || deck>1 || capture< -1 || capture>DECK_INPUT_OTHER || file< -1 || file>1)return 0;
 unsigned prior=__atomic_load_n(word,__ATOMIC_ACQUIRE);
 for(;;){
  DeckRouting next=deck_routing_unpack(prior);
  if(capture>=0)next.capture[deck]=capture;
  if(file>=0)next.file[deck]=file;
  if(!deck_routing_valid(&next))return 0;
  unsigned desired=deck_routing_pack(&next);
  if(__atomic_compare_exchange_n(word,&prior,desired,0,__ATOMIC_ACQ_REL,__ATOMIC_ACQUIRE)){
   if(applied)*applied=next;
   return 1;
  }
 }
}
static inline unsigned deck_routing_subscribers(const DeckRouting *r,int hardware_input){
 if(hardware_input!=DECK_INPUT_ANALOG && hardware_input!=DECK_INPUT_USB)return 0;
 unsigned mask=0;for(int deck=0;deck<2;deck++)if(r->capture[deck]==hardware_input)mask|=1U<<deck;
 return mask;
}
#endif
