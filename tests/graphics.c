/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../app/graphics.h"
int main(void){
 uint32_t *pixels=calloc(1024*480,sizeof(uint32_t));assert(pixels);
 deck_artwork(pixels,1024,480,0,1,1,0,0,0);assert((pixels[0]>>24)==255);
 assert((pixels[390*1024+512]&255)<40);
 // The physical record edge changes with selected vinyl radius; the platter
 // stays the same size, and the pixel/mm axes are independent.
 double px=1024./154,py=600./86;
 deck_artwork(pixels,1024,480,1,px,py,0,0,150.8);uint32_t vinyl=pixels[0*1024+600];
 deck_artwork(pixels,1024,480,1,px,py,0,0,87.3);assert(pixels[600]!=vinyl);
 deck_label(pixels,216);assert(pixels[0]==0);assert(pixels[108*216+108]==0);assert(pixels[108*216+140]>>24);
 deck_artwork(pixels,360,360,2,1,1,180,180,150.8);
 assert(pixels[0]==0);assert(pixels[180*360+180]>>24);
 deck_metal(pixels,360,360);assert(pixels[0]>>24);assert(pixels[180*360+180]>>24);
 int16_t peaks[8]={-32768,32767,0,0,-100,100,0,0};int32_t points[8];
 deck_scope_points(peaks,2,0,16,539,30,507,570,points);
 assert(points[0]==16 && points[1]==569 && points[2]==16 && points[3]==509);
 deck_scope_points(peaks,2,1,16,539,30,507,570,points);assert(points[1]==539 && points[3]==539);
 deck_scope_points(peaks,2,0,16,539,240,507,570,points);assert(points[1]==570 && points[3]==507);
 int32_t horizontal[8];
 deck_scope_points(peaks,2,0,152,834,60,784,884,horizontal);
 deck_scope_points_vertical(peaks,2,0,152,834,60,784,884,points);
 for(int i=0;i<4;i++){assert(points[i*2]==horizontal[i*2+1]);assert(points[i*2+1]==horizontal[i*2]);}
 DeckVertex markers[5280];assert(deck_strobe_vertex_size()==20);
 int n=deck_strobe_vertices(markers,5280,512,300,1,1,0,0,600);assert(n==5280);
 double x=0,y=0;for(int i=0;i<6;i++){x+=markers[i].x/6.;y+=markers[i].y/6.;}
 assert(fabs(x-672.2)<1e-4 && fabs(y-300)<1e-4);
 n=deck_strobe_vertices(markers,5280,512,300,1,1,1.5707963267948966,0,600);assert(n==5280);
 x=y=0;for(int i=0;i<6;i++){x+=markers[i].x/6.;y+=markers[i].y/6.;}
 assert(fabs(x-512)<1e-4 && fabs(y-460.2)<1e-4);
 assert(deck_strobe_vertices(markers,5,0,0,1,1,0,0,600)==0);
 assert(deck_strobe_vertices(markers,5280,0,0,NAN,1,0,0,600)==0);
 free(pixels);puts("PASS: native artwork, independent record/platter radii, stereo scope geometry and gain clipping");
}
