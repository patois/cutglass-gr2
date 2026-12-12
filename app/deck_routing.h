/* SPDX-License-Identifier: MIT
 * Native route-transaction validation for the forthcoming shared two-deck
 * audio session. The session owns synchronization and capture device handles.
 * Capture dependencies persist during FILE playback, preventing latent loops.
 */
#ifndef CUTGLASS_DECK_ROUTING_H
#define CUTGLASS_DECK_ROUTING_H
#include <string.h>
enum {DECK_INPUT_ANALOG,DECK_INPUT_USB,DECK_INPUT_OTHER};
typedef struct {int capture[2],file[2];} DeckRouting;
static inline int deck_routing_valid(const DeckRouting *r){
 for(int i=0;i<2;i++)if(r->capture[i]<DECK_INPUT_ANALOG || r->capture[i]>DECK_INPUT_OTHER || r->file[i]<0 || r->file[i]>1)return 0;
 return !(r->capture[0]==DECK_INPUT_OTHER && r->capture[1]==DECK_INPUT_OTHER);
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
 order[0]=r->capture[0]==DECK_INPUT_OTHER?1:0;order[1]=1-order[0];return 1;
}
static inline unsigned deck_routing_subscribers(const DeckRouting *r,int hardware_input){
 if(hardware_input!=DECK_INPUT_ANALOG && hardware_input!=DECK_INPUT_USB)return 0;
 unsigned mask=0;for(int deck=0;deck<2;deck++)if(r->capture[deck]==hardware_input)mask|=1U<<deck;
 return mask;
}
#endif
