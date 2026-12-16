/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../app/graphics.h"
static void record_atlas_pixel_checks(void){
 const struct {int size;double radius;} cases[]={
  {1,87.3},{31,3.6000001},{63,166},{127,153},{127,87.3},{255,155},
  {256,50},{511,125.4},{1023,150.8},{2048,87.3},{2048,125.4},{2048,150.8}
 };
 for(unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  int size=cases[i].size;double radius=cases[i].radius;size_t bytes=(size_t)size*size*sizeof(uint32_t);
  uint32_t *atlas=malloc(bytes*2),*base=malloc(bytes),*tint=malloc(bytes);assert(atlas && base && tint);
  assert(deck_record_atlas(atlas,size,radius));
  deck_artwork(base,size,size,2,size/360.,size/360.,180,180,radius);deck_vinyl(tint,size,radius);
  for(int y=0;y<size;y++){
   assert(!memcmp(atlas+(size_t)y*size*2,base+(size_t)y*size,size*sizeof(uint32_t)));
   assert(!memcmp(atlas+(size_t)y*size*2+size,tint+(size_t)y*size,size*sizeof(uint32_t)));
  }
  free(atlas);free(base);free(tint);
 }
}
static void record_atlas_checks(void){
 for(int ri=0;ri<3;ri++)for(int size=64;size<=128;size*=2){
  double radius=(double[]){87.3,125.4,150.8}[ri];size_t bytes=(size_t)size*size*sizeof(uint32_t);
  uint32_t *atlas=malloc(bytes*2),*base=malloc(bytes),*tint=malloc(bytes);assert(atlas && base && tint);
  assert(deck_record_atlas(atlas,size,radius));
  deck_artwork(base,size,size,2,size/360.,size/360.,180,180,radius);deck_vinyl(tint,size,radius);
  for(int y=0;y<size;y++){
   assert(!memcmp(atlas+(size_t)y*size*2,base+(size_t)y*size,size*sizeof(uint32_t)));
   assert(!memcmp(atlas+(size_t)y*size*2+size,tint+(size_t)y*size,size*sizeof(uint32_t)));
  }
  DeckVertex v[54];assert(deck_record_surface_vertices(v,54,0,0,1,1,radius,size,211,56,68,1)==54);
  for(int i=0;i<54;i++){
   assert(v[i].a==255 && v[i].u>=0 && v[i].u<=1 && v[i].v>=0 && v[i].v<=1);
   assert(fabs(v[i].u-((i<30?0:.5)+(v[i].x+180)/720))<1e-6);
   assert(fabs(v[i].v-(v[i].y+180)/360)<1e-6);
   assert(v[i].r==(i<30?255:211) && v[i].g==(i<30?255:56) && v[i].b==(i<30?255:68));
  }
  for(int i=0;i<54;i+=3){
   assert((v[i+1].x-v[i].x)*(v[i+2].y-v[i].y)-(v[i+1].y-v[i].y)*(v[i+2].x-v[i].x)>0);
  }
  /* Every sample touching a transparent/filtered pressing edge still has
   * its original world pixel underneath. Only opaque interiors are omitted. */
  for(int y=1;y<size-1;y++)for(int x=1;x<size-1;x++)for(int ox=0;ox<2;ox++)for(int oy=0;oy<2;oy++){
   double px=x+ox*.49,py=y+oy*.49,wx=(px+.5)*360/size-180,wy=(py+.5)*360/size-180;
   int filtered=(tint[y*size+x]>>24)<255 || (tint[y*size+x+1]>>24)<255 ||
                (tint[(y+1)*size+x]>>24)<255 || (tint[(y+1)*size+x+1]>>24)<255;
   int covered=0;
   for(int q=0;q<30;q+=6)if(wx>=v[q].x-1e-4 && wx<=v[q+1].x+1e-4 && wy>=v[q].y-1e-4 && wy<=v[q+2].y+1e-4)covered=1;
   int base_visible=(base[y*size+x]>>24)>0 || (base[y*size+x+1]>>24)>0 ||
                    (base[(y+1)*size+x]>>24)>0 || (base[(y+1)*size+x+1]>>24)>0;
   assert(!filtered || !base_visible || covered);
   int overlay_visible=(tint[y*size+x]>>24)>0 || (tint[y*size+x+1]>>24)>0 ||
                       (tint[(y+1)*size+x]>>24)>0 || (tint[(y+1)*size+x+1]>>24)>0;
   if(overlay_visible){
    int inside=0;
    for(int q=30;q<54;q+=3){
     double a=(v[q+1].x-v[q].x)*(wy-v[q].y)-(v[q+1].y-v[q].y)*(wx-v[q].x);
     double b=(v[q+2].x-v[q+1].x)*(wy-v[q+1].y)-(v[q+2].y-v[q+1].y)*(wx-v[q+1].x);
     double c=(v[q].x-v[q+2].x)*(wy-v[q+2].y)-(v[q].y-v[q+2].y)*(wx-v[q+2].x);
     if(a>=-1e-4 && b>=-1e-4 && c>=-1e-4)inside=1;
    }
    assert(inside);
   }
  }
  assert(deck_record_surface_vertices(v,54,100,200,.5,2,radius,size,0,0,0,0)==6);
  for(int i=0;i<6;i++)assert(v[i].r==255 && v[i].g==255 && v[i].b==255 && v[i].u<=.5);
  free(atlas);free(base);free(tint);
 }
 DeckVertex v[54];uint32_t pixel[2];
 assert(!deck_record_atlas(pixel,0,150.8));assert(!deck_record_atlas(NULL,128,150.8));
 assert(!deck_record_atlas(pixel,1,NAN));
 assert(!deck_record_surface_vertices(v,53,0,0,1,1,150.8,2048,255,255,255,1));
 assert(!deck_record_surface_vertices(v,54,0,0,0,1,150.8,2048,255,255,255,1));
 assert(!deck_record_surface_vertices(v,54,0,0,1,1,NAN,2048,255,255,255,1));
 assert(!deck_record_surface_vertices(v,54,0,0,1,1,150.8,2048,256,255,255,1));
 assert(deck_record_surface_vertices(v,54,0,0,1,1,5,16,255,255,255,1)==12);
}
static void risograph_heritage_checks(void){
 int tile=352,size=128;uint32_t *source=malloc((size_t)tile*tile*3*4),*atlas=malloc((size_t)size*size*2*4),*base=malloc((size_t)size*size*2*4),*light=malloc((size_t)496*496*4);
 assert(source && atlas && base && light);
 for(int y=0;y<tile;y++)for(int x=0;x<tile*3;x++)source[y*tile*3+x]=artwork_rgba(80,x/tile==1?120:80,x/tile==1?160:80,255);
 for(int n=0;n<496*496;n++)light[n]=artwork_rgba(80,140,200,255);
 assert(deck_reference_prepare_lighting(light,496));
 DeckVertex v[REFERENCE_VERTICES],cycle[REFERENCE_VERTICES];
 const int colors[4][3]={{42,45,43},{211,56,68},{49,109,214},{238,229,205}};
 for(int ri=0;ri<3;ri++){
  double radius=reference_radii[ri];assert(deck_record_atlas(base,size,radius));assert(deck_risograph_record_atlas(atlas,size,radius,source,tile));
  int changed=0;
  for(int y=0;y<size;y++)for(int x=0;x<size;x++){
   double r=hypot((x+.5)*360/size-180,(y+.5)*360/size-180);int a=y*size*2+x;
   if(r>=radius || r<3.6){assert(atlas[a]==base[a] && atlas[a+size]==base[a+size]);continue;}
   uint32_t material=atlas[a+size];int red=(material>>16)&255,green=(material>>8)&255,blue=material&255;
   assert(red==green && green==blue && (material>>24)==(base[a+size]>>24));
   if(r<radius-3)assert(red>=223 && red<=224);
   changed+=atlas[a]!=base[a];
  }
  assert(changed>100);
  for(int full=0;full<=1;full++)for(int slot=0;slot<2;slot++)for(int color=0;color<4;color++){
   const int *rgb=colors[color];int count=deck_heritage_surface_vertices(v,REFERENCE_VERTICES,512,300,1.3,.8,radius,.37,slot,rgb[0],rgb[1],rgb[2],full);
   assert(count==(full?REFERENCE_VERTICES:REFERENCE_FAST_VERTICES));
   assert(deck_heritage_surface_vertices(cycle,REFERENCE_VERTICES,512,300,1.3,.8,radius,.37+6.283185307179586,slot,rgb[0],rgb[1],rgb[2],full)==count);
   for(int j=0;j<count;j++){
    assert(!memcmp(v+j,cycle+j,sizeof(DeckVertex)));
    if(j<30){assert(v[j].u<=.5 && v[j].r==255);continue;}
    assert(v[j].u>=.5 && v[j].u<=1 && v[j].v>=0 && v[j].v<=1);
    assert(v[j].r==200*rgb[0]/255 && v[j].g==200*rgb[1]/255 && v[j].b==200*rgb[2]/255);
   }
  }
 }
 assert(!deck_risograph_record_atlas(atlas,size,150.8,NULL,tile));
 assert(!deck_heritage_surface_vertices(v,REFERENCE_VERTICES,0,0,1,1,150.8,0,2,255,255,255,1));
 free(source);free(atlas);free(base);free(light);
}
static void marker_position_checks(void){
 DeckVertex v[1024],cycle[1024];
 const double radii[3]={87.3,125.4,150.8};
 for(int size=0;size<3;size++)for(int style=0;style<5;style++)for(int place=0;place<3;place++)for(int phase=0;phase<8;phase++){
  double radius=radii[size],label=fmin(50,radius*.5),inner=place==0?radius*.76:place==1?fmax(label+3,radius*.44):label*.45;
  double outer=place==0?radius*.96:place==1?fmin(radius*.73,inner+radius*.22):label*.88,angle=phase*.71;
  int count=deck_scratch_marker_position_vertices(v,1024,512,300,1.3,.8,radius,angle,8,style,inner,outer);
  assert(count>0 && count<=1024);
  assert(deck_scratch_marker_position_vertices(cycle,1024,512,300,1.3,.8,radius,angle+6.283185307179586,8,style,inner,outer)==count);
  for(int j=0;j<count;j++){
   double r=hypot((v[j].x-512)/1.3,(v[j].y-300)/.8);
   assert(isfinite(r) && r>=inner-1 && r<=outer+1);
   assert(fabs(v[j].x-cycle[j].x)<.0001 && fabs(v[j].y-cycle[j].y)<.0001);
   if(place==2)assert(r<label);
   else assert(r>label);
  }
 }
 assert(!deck_scratch_marker_position_vertices(v,1024,0,0,1,1,150.8,0,1,0,100,50));
 assert(!deck_scratch_marker_position_vertices(v,1024,0,0,1,1,150.8,0,1,0,NAN,50));
}
static void heritage_structure_checks(void){
 const double radii[3]={87.3,125.4,150.8},joins[4]={.19,.43,.70,.90};
 for(int size=0;size<3;size++){
  double radius=radii[size],runout=fmin(50,radius*.5)+4,span=radius-3-runout;
  for(int track=0;track<4;track++){
   double r=runout+span*joins[track];
   double gap=artwork_record_value(r,0,r,radius,.17578125);
   double sides=(artwork_record_value(r-2.4,0,r-2.4,radius,.17578125)+artwork_record_value(r+2.4,0,r+2.4,radius,.17578125))/2;
   assert(gap<sides-1);
  }
  for(int a=0;a<64;a++){
   double angle=a*6.2831853071795864769/64;
   double inner=artwork_record_value(radius*.8*cos(angle),radius*.8*sin(angle),radius*.8,radius,.17578125);
   double edge=artwork_record_value(radius*cos(angle),radius*sin(angle),radius,radius,.17578125);
   assert(edge<inner && edge<12);
   for(int r=4;r<radius;r++){
    double value=artwork_record_value(r*cos(angle),r*sin(angle),r,radius,.17578125);
    assert(isfinite(value) && value>=3 && value<=35 && 145+value*3.1<255);
   }
  }
 }
}
static void vinyl_sheen_checks(void){
 DeckVertex a[SHEEN_VERTICES],b[SHEEN_VERTICES],cycle[SHEEN_VERTICES];
 assert(deck_prepare_vinyl_sheen());
 for(int size=0;size<3;size++){
  double radius=reference_radii[size];
  for(int phase=0;phase<12;phase++){
   double angle=phase*.37;
   assert(deck_vinyl_sheen_vertices(a,SHEEN_VERTICES,512,300,1.3,.8,radius,angle)==SHEEN_VERTICES);
   assert(deck_vinyl_sheen_vertices(b,SHEEN_VERTICES,512,300,1.3,.8,radius,angle+3.141592653589793)==SHEEN_VERTICES);
   assert(deck_vinyl_sheen_vertices(cycle,SHEEN_VERTICES,512,300,1.3,.8,radius,angle+6.283185307179586)==SHEEN_VERTICES);
   int changed=0,peak=0,delta=0;
   for(int j=0;j<SHEEN_VERTICES;j++){
    assert(a[j].x==b[j].x && a[j].y==b[j].y);
    assert(!memcmp(a+j,cycle+j,sizeof(DeckVertex)));
    assert(a[j].a<=48 && a[j].r==255 && a[j].g==255 && a[j].b==255);
    double r=hypot((a[j].x-512)/1.3,(a[j].y-300)/.8)/radius;
    assert(r<=1.000001 && r>=.299999);
    if(r>.98499 || r<.30001)assert(a[j].a==0);
    changed+=a[j].a!=b[j].a;
    if(a[j].a>peak)peak=a[j].a;
    if(abs(a[j].a-b[j].a)>delta)delta=abs(a[j].a-b[j].a);
   }
   assert(changed>100 && peak>=30 && delta>=10);
  }
 }
 assert(deck_vinyl_sheen_vertices(a,SHEEN_VERTICES,0,0,1,1,150.8,-1e-18)==SHEEN_VERTICES);
 assert(deck_vinyl_sheen_vertices(b,SHEEN_VERTICES,0,0,1,1,150.8,0)==SHEEN_VERTICES);
 assert(!memcmp(a,b,sizeof(a)));
 assert(!deck_vinyl_sheen_vertices(a,SHEEN_VERTICES-1,0,0,1,1,150.8,0));
 assert(!deck_vinyl_sheen_vertices(a,SHEEN_VERTICES,0,0,1,1,150.8,NAN));
}
static void sugar_extension_checks(void){
 uint32_t *light=malloc((size_t)496*992*4);assert(light);
 for(int y=0;y<992;y++)for(int x=0;x<496;x++){
  int slot=y/248*2+x/248;unsigned shade=80+slot*20;
  light[y*496+x]=0xff000000u|(shade<<16)|((shade/2)<<8)|(shade/3);
 }
 assert(deck_reference_prepare_lighting(light,992));
 uint32_t *material=malloc((size_t)352*352*3*4);assert(material);
 for(int slot=4;slot<8;slot++){
  for(int n=0;n<352*352*3;n++)material[n]=0xff808080u;
  assert(deck_reference_apply_lighting_slots(material,light,352,slot,8));
  assert(material[176*1056+528]!=0xff808080u);
 }
 free(material);
 DeckVertex *a=malloc((REFERENCE_VERTICES+1)*sizeof(*a)),*b=malloc((REFERENCE_VERTICES+1)*sizeof(*b));assert(a && b);
 for(int slot=4;slot<8;slot++)for(int size=0;size<3;size++){
  a[REFERENCE_VERTICES].x=b[REFERENCE_VERTICES].x=12345;
  assert(deck_reference_lit_vertices(a,REFERENCE_VERTICES,512,300,1.3,.8,reference_radii[size],.37,slot)==REFERENCE_VERTICES);
  assert(deck_reference_relief_vertices(b,REFERENCE_VERTICES,512,300,1.3,.8,reference_radii[size],.37,slot)==REFERENCE_VERTICES);
  for(int j=0;j<REFERENCE_VERTICES;j++)assert(a[j].x==b[j].x && a[j].y==b[j].y && isfinite(a[j].u+a[j].v));
  assert(a[REFERENCE_VERTICES].x==12345 && b[REFERENCE_VERTICES].x==12345);
  assert(deck_reference_fast_vertices(a,REFERENCE_VERTICES,512,300,1.3,.8,reference_radii[size],-.73,slot)==REFERENCE_FAST_VERTICES);
 }
 assert(!deck_reference_lit_vertices(a,REFERENCE_VERTICES,512,300,1,1,150.8,0,8));
 for(int id=12;id<14;id++){
  assert(deck_prepare_theme_chassis(id,-200,-172,456,366));
  assert(deck_theme_chassis_vertices(a,REFERENCE_VERTICES,id,512,300,1,1)==216);
 }
 free(a);free(b);free(light);
}
int main(void){
 vinyl_sheen_checks();
 heritage_structure_checks();
 marker_position_checks();
 risograph_heritage_checks();
 record_atlas_pixel_checks();
 record_atlas_checks();
 uint32_t labels[5][216*216];
 for(int style=0;style<5;style++){
  deck_label_style(labels[style],216,style);
  assert(!labels[style][0] && !labels[style][108*216+108]);
  assert((labels[style][108*216+130]>>24)==255);
  for(int i=0;i<216*216;i++)assert((labels[style][i]>>24)==(labels[style][216*216-1-i]>>24));
  for(int prior=0;prior<style;prior++)assert(memcmp(labels[style],labels[prior],sizeof(labels[style])));
 }
 uint32_t *pixels=calloc(1024*480,sizeof(uint32_t));assert(pixels);
 deck_vinyl(pixels,360,150.8);
 assert(!pixels[0] && !pixels[180*360+180]);
 uint32_t material=pixels[180*360+280];assert(material>>24);
 assert(((material>>16)&255)==((material>>8)&255) && ((material>>8)&255)==(material&255));
 deck_vinyl(pixels,360,87.3);assert(!pixels[180*360+280]);

 deck_artwork(pixels,512,512,2,512./360,512./360,180,180,150.8);
 for(int i=0;i<512*512;i++)assert((pixels[i]>>24)==(pixels[512*512-1-i]>>24));
 assert(((pixels[256*512+276]>>16)&255)<60); /* no fixed paper disc beneath the label */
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
 uint32_t lit=pixels[285*360+57],unlit=pixels[74*360+302];
 assert(((lit>>16)&255)>((lit>>8)&255)+40);
 assert(abs((int)((unlit>>16)&255)-(int)((unlit>>8)&255))<12);
 deck_metal(pixels,360,360);assert(pixels[0]>>24);assert(pixels[180*360+180]>>24);
 uint32_t *colored=calloc(360*360,sizeof(uint32_t));assert(colored);
 deck_chassis_palette(colored,pixels,360,360,14,18,26);
 assert(colored[180*360+180]!=pixels[180*360+180]);
 /* Palette variants retain the same red lamp and machined cap pixels. */
 int lamp=310*360+25,cap=120*360+322;
 assert(colored[lamp]==pixels[lamp]);assert(colored[cap]==pixels[cap]);
 /* Retained PAPER uses the original material byte for byte. */
 deck_chassis_palette(colored,pixels,360,360,226,223,215);
 uint32_t *finished=calloc(360*360,sizeof(uint32_t));assert(finished);
 deck_chassis_finish(finished,pixels,360,360,226,223,215,0);
 assert(!memcmp(colored,finished,360*360*sizeof(uint32_t)));
 /* Satin and brushed variants keep the lamp, screws and surface opacity;
  * dark cap faces remain separate from the panel finish. */
 for(int finish=1;finish<=2;finish++){
  deck_chassis_finish(finished,pixels,360,360,35,39,44,finish);
  assert(finished[lamp]==pixels[lamp]);
  assert(finished[9*360+7]==pixels[9*360+7]);
  assert(finished[cap]!=pixels[cap]);
  assert(finished[60*360+180]!=finished[300*360+180]);
  for(int i=0;i<360*360;i++)assert(finished[i]>>24==255);
 }
 memcpy(finished,pixels,360*360*sizeof(uint32_t));
 deck_chassis_pitch_track(finished,360,360,0);
 int track_changed=0;
 for(int y=0;y<360;y++)for(int x=0;x<360;x++){
  double wx=(x+.5)*453/360,wy=y+.5;
  if(finished[y*360+x]!=pixels[y*360+x]){
   assert(wx>=397 && wx<=417 && wy>=248 && wy<=308);track_changed++;
  }
 }
 assert(track_changed>100);
 free(finished);
 free(colored);

 /* Prepared controls alpha-compose without changing the underlying print. */
 uint32_t panel[64],control[4]={0x80ff0000u,0x80ff0000u,0x80ff0000u,0x80ff0000u};
 for(int i=0;i<64;i++)panel[i]=0xff0000ffu;
 assert(deck_chassis_control(panel,8,8,control,2,2,0,0,453,360));
 for(int i=0;i<64;i++)assert(panel[i]==0xff80007fu);
 assert(!deck_chassis_control(panel,8,8,control,2,2,0,0,0,360));
 assert(!deck_chassis_control(panel,8,8,control,2,2,NAN,0,453,360));

 for(int i=0;i<64;i++)panel[i]=0xff0000ffu;
 assert(deck_chassis_control_clip(panel,8,8,control,2,2,0,0,453,360,0,0,453,360,0,0,226.5,360));
 assert(panel[0]==0xff80007fu && panel[7]==0xff0000ffu);
 DeckVertex themed[217];themed[216].x=12345;
 assert(!deck_theme_chassis_vertices(themed,216,11,0,0,1,1));
 assert(!deck_prepare_theme_chassis(0,-209,-171,0,349));
 assert(deck_prepare_theme_chassis(0,-209,-171,497,349));
 assert(deck_theme_chassis_vertices(themed,216,0,512,300,1,1)==216);
 assert(themed[216].x==12345);
 for(int i=0;i<216;i++){
  assert(isfinite(themed[i].x) && isfinite(themed[i].y));
  assert(themed[i].u>=-1e-6 && themed[i].u<=1.000001 && themed[i].v>=-1e-6 && themed[i].v<=1.000001);
 }
 /* Real reference bounds previously produced UVs near -6e-17. SDL rejects
  * those values and falls back without the packed button quads. */
 const double reference_boxes[3][4]={{-192.97326,-173.35876,475.76448,359.64344},{-198.63406,-172.7635,478.00701,358.33997},{-193.23532,-174.68285,455.93344,370.11067}};
 for(int id=0;id<3;id++){
  const double *box=reference_boxes[id];assert(deck_prepare_theme_chassis(id,box[0],box[1],box[2],box[3]));
  assert(deck_theme_chassis_vertices(themed,216,id,512,300,1,1)==216);
  for(int j=0;j<216;j++)assert(themed[j].u>=0 && themed[j].u<=1 && themed[j].v>=0 && themed[j].v<=1);
 }
 /* States keep precisely the same quad positions, colors and border scale;
  * only UVs select a second copy of the same cap artwork in the chassis atlas. */
 double controls[24]={180,-80,70,44,.2,.3,.3,.4,.4,.3,.5,.4,180,-20,70,44,.2,.5,.3,.6,.4,.5,.5,.6};
 assert(deck_prepare_theme_controls(0,controls,24));
 assert(!deck_prepare_theme_controls(32,controls,24));
 DeckVertex up[229],down[229];up[228].x=down[228].x=12345;
 assert(deck_theme_chassis_controls_vertices(up,228,0,512,300,1,1,0)==228);
 assert(deck_theme_chassis_controls_vertices(down,228,0,512,300,1,1,1)==228);
 assert(up[228].x==12345 && down[228].x==12345);
 for(int j=0;j<228;j++){
  assert(up[j].x==down[j].x && up[j].y==down[j].y && up[j].r==down[j].r && up[j].a==down[j].a);
  assert(up[j].v==down[j].v);
  if(j<216 || j>=222)assert(up[j].u==down[j].u);else assert(down[j].u>up[j].u);
 }
 assert(!deck_theme_chassis_controls_vertices(up,227,0,512,300,1,1,0));
 assert(!deck_theme_chassis_controls_vertices(up,228,0,512,300,1,1,4));
 uint32_t *pixel_material=calloc(1024*512,sizeof(uint32_t));assert(pixel_material);
 assert(deck_pixel_material(pixel_material,512));
 assert(!pixel_material[0]);
 assert(pixel_material[256*1024+256]>>24==255);
 assert(pixel_material[256*1024+768]>>24==255);
 assert(pixel_material[120*1024+600]==pixel_material[121*1024+601]);
 uint32_t *orbital=calloc(1024*512,sizeof(uint32_t));assert(orbital);
 assert(deck_orbital_material(orbital,512));
 assert(!orbital[0] && orbital[256*1024+256]>>24==255);
 assert(orbital[256*1024+768]>>24==255);
 free(orbital);
 DeckVertex pixel_mesh[223];pixel_mesh[222].x=12345;
 const double pixel_radii[3]={87.3,125.4,150.8};
 for(int i=0;i<3;i++){
  assert(deck_pixel_surface_vertices(pixel_mesh,222,512,300,1,1,pixel_radii[i])==222);
  assert(pixel_mesh[222].x==12345);
  for(int j=0;j<222;j++){
   assert(isfinite(pixel_mesh[j].x) && isfinite(pixel_mesh[j].y));
   assert(pixel_mesh[j].u>=0 && pixel_mesh[j].u<=1 && pixel_mesh[j].v>=0 && pixel_mesh[j].v<=1);
  }
 }
 assert(!deck_pixel_surface_vertices(pixel_mesh,221,512,300,1,1,150.8));
 for(int black=0;black<2;black++){
  assert(deck_reference_surface_vertices(pixel_mesh,222,512,300,1,1,150.8,black)==222);
  assert(pixel_mesh[222].x==12345);
  for(int j=0;j<222;j++){
   assert(pixel_mesh[j].u>=0 && pixel_mesh[j].u<=1 && pixel_mesh[j].v>=0 && pixel_mesh[j].v<=1);
   if(j<30)assert(pixel_mesh[j].u<=1./3+1e-7);
   else assert(pixel_mesh[j].u>=(black?2.:1.)/3 && pixel_mesh[j].u<=(black?3.:2.)/3);
  }
 }
 assert(!deck_reference_surface_vertices(pixel_mesh,221,512,300,1,1,150.8,0));
 assert(!deck_reference_surface_vertices(pixel_mesh,222,512,300,1,1,150.8,2));
 DeckVertex still[223],turned[223];still[222].x=turned[222].x=12345;
 assert(deck_reference_motion_vertices(still,222,512,300,1,1,150.8,0,0)==222);
 assert(deck_reference_motion_vertices(turned,222,512,300,1,1,150.8,0,1.5707963267948966)==222);
 for(int j=0;j<222;j++){
  assert(still[j].x==turned[j].x && still[j].y==turned[j].y);
  if(j<30)assert(still[j].u==turned[j].u && still[j].v==turned[j].v);
 }
 assert(still[30].u>.5 && fabs(turned[30].u-.5)<1e-6 && turned[30].v<.5);
 assert(still[222].x==12345 && turned[222].x==12345);
 assert(!deck_reference_motion_vertices(turned,222,512,300,1,1,150.8,0,NAN));
 /* Fallback bakes just the colored pressing and selects each deck's light. */
 uint32_t *fallback=malloc(352*352*3*sizeof(uint32_t)),*lights=malloc(496*496*sizeof(uint32_t));assert(fallback && lights);
 const uint32_t colors[4]={0xffffffffu,0xff808080u,0xff4080ffu,0xff000000u};
 for(int y=0;y<496;y++)for(int x=0;x<496;x++)lights[y*496+x]=colors[(y/248)*2+x/248];
 for(int slot=0;slot<4;slot++){
  for(int j=0;j<352*352*3;j++)fallback[j]=0xa0804020u;
  assert(deck_reference_apply_lighting(fallback,lights,352,slot));
  uint32_t light=colors[slot],expected=0xa0000000u;
  for(int shift=0;shift<=16;shift+=8)expected|=((((0xa0804020u>>shift)&255)*((light>>shift)&255)+127)/255)<<shift;
  for(int y=0;y<352;y++)for(int x=0;x<352*3;x++)assert(fallback[y*352*3+x]==(x>=352 && x<704?expected:0xa0804020u));
 }
 assert(!deck_reference_prepare_lighting(NULL,496));
 assert(!deck_reference_prepare_lighting(lights,495));
 assert(deck_reference_prepare_lighting(lights,496));
 DeckVertex *lit0=malloc((REFERENCE_VERTICES+1)*sizeof(DeckVertex)),*lit1=malloc((REFERENCE_VERTICES+1)*sizeof(DeckVertex));assert(lit0 && lit1);
 for(int slot=0;slot<4;slot++)for(int size_index=0;size_index<3;size_index++){
  double radius=reference_radii[size_index];lit0[REFERENCE_VERTICES].x=lit1[REFERENCE_VERTICES].x=12345;
  assert(deck_reference_lit_vertices(lit0,REFERENCE_VERTICES,512,300,1,1,radius,0,slot)==REFERENCE_VERTICES);
  assert(deck_reference_lit_vertices(lit1,REFERENCE_VERTICES,512,300,1,1,radius,.7,slot)==REFERENCE_VERTICES);
  for(int j=0;j<REFERENCE_VERTICES;j++){
   assert(lit0[j].x==lit1[j].x && lit0[j].y==lit1[j].y);
   assert(lit0[j].r==lit1[j].r && lit0[j].g==lit1[j].g && lit0[j].b==lit1[j].b);
   if(j<30){assert(lit0[j].u==lit1[j].u && lit0[j].v==lit1[j].v);}
   else{
    assert(lit0[j].r==((colors[slot]>>16)&255) && lit0[j].g==((colors[slot]>>8)&255) && lit0[j].b==(colors[slot]&255));
    assert(lit1[j].u>1./3 && lit1[j].u<2./3 && lit1[j].v>=0 && lit1[j].v<=1);
    assert(hypot(lit0[j].x-512,lit0[j].y-300)>=3.6-1e-4);
   }
  }
  assert(lit0[REFERENCE_VERTICES].x==12345 && lit1[REFERENCE_VERTICES].x==12345);
 }
 assert(!deck_reference_lit_vertices(lit0,REFERENCE_VERTICES-1,512,300,1,1,150.8,0,0));
 assert(!deck_reference_lit_vertices(lit0,REFERENCE_VERTICES,512,300,1,1,150.8,NAN,0));
 assert(!deck_reference_lit_vertices(lit0,REFERENCE_VERTICES,512,300,1,1,150.8,0,4));
 /* A nonuniform stationary light responds to rotating surface normals only
  * on the two reference-lit themes. Full revolutions close and direction follows record phase. */
 for(int y=0;y<496;y++)for(int x=0;x<496;x++){
  double px=(x%248)/247.,py=(y%248)/247.;
  unsigned shade=(unsigned)(60+130*px+35*sin(py*6.283185307179586));
  lights[y*496+x]=0xff000000u|(shade<<16)|(shade<<8)|shade;
 }
 assert(deck_reference_prepare_lighting(lights,496));
 DeckVertex *cycle=malloc(REFERENCE_VERTICES*sizeof(DeckVertex));assert(cycle);
 for(int slot=0;slot<4;slot++)for(int ri=0;ri<3;ri++){
  double radius=reference_radii[ri];int changed=0;
  assert(deck_reference_relief_vertices(lit0,REFERENCE_VERTICES,512,300,1,1,radius,.37,slot));
  assert(deck_reference_relief_vertices(lit1,REFERENCE_VERTICES,512,300,1,1,radius,-.73,slot));
  assert(deck_reference_relief_vertices(cycle,REFERENCE_VERTICES,512,300,1,1,radius,.37+6.2831853071795864769,slot));
  for(int j=0;j<REFERENCE_VERTICES;j++){
   assert(lit0[j].x==lit1[j].x && lit0[j].y==lit1[j].y);
   assert(lit0[j].r==cycle[j].r && lit0[j].g==cycle[j].g && lit0[j].b==cycle[j].b);
   assert(fabs(lit0[j].u-cycle[j].u)<1e-6 && fabs(lit0[j].v-cycle[j].v)<1e-6);
   if(j<30)assert(!memcmp(lit0+j,lit1+j,sizeof(DeckVertex)));
   else {
    changed+=lit0[j].r!=lit1[j].r;
    int base=reference_lit_cache[slot][ri][j-30].r;
    assert(abs((int)lit0[j].r-base)<=18 && abs((int)lit1[j].r-base)<=18);
   }
  }
  assert(changed>100);
  {
   assert(deck_reference_relief_vertices(cycle,REFERENCE_VERTICES,512,300,1,1,radius,.37+3.14159265358979323846,slot));
   for(int j=30;j<REFERENCE_VERTICES;j++){
    int base=reference_lit_cache[slot][ri][j-30].r;
    assert(abs((int)lit0[j].r+cycle[j].r-2*base)<=1);
   }
  }
  /* OFF retains the original stationary light, including every RGB value. */
  assert(deck_reference_lit_vertices(cycle,REFERENCE_VERTICES,512,300,1,1,radius,.37,slot));
  for(int j=30;j<REFERENCE_VERTICES;j++){
   DeckVertex v=reference_lit_cache[slot][ri][j-30];
   assert(cycle[j].r==v.r && cycle[j].g==v.g && cycle[j].b==v.b);
  }
  /* Returning to a previous phase has no timing/history dependency. */
  assert(deck_reference_relief_vertices(lit1,REFERENCE_VERTICES,512,300,1,1,radius,.37,slot));
  assert(!memcmp(lit0,lit1,REFERENCE_VERTICES*sizeof(DeckVertex)));
 }
 /* Performance preserves the full angular silhouette and sampled texture
  * coordinates, while reducing interior lighting detail and preserving the outer rings. */
 for(int slot=0;slot<4;slot++)for(int ri=0;ri<3;ri++){
  double radius=reference_radii[ri];
  assert(deck_reference_lit_vertices(lit0,REFERENCE_VERTICES,512,300,1,1,radius,.37,slot));
  cycle[REFERENCE_FAST_VERTICES].x=12345;
  assert(deck_reference_fast_vertices(cycle,REFERENCE_FAST_VERTICES,512,300,1,1,radius,.37,slot)==REFERENCE_FAST_VERTICES);
  assert(cycle[REFERENCE_FAST_VERTICES].x==12345);
  /* Keep the outside annulus byte-for-byte identical to the original mesh:
   * otherwise outside-map white leaks inward over a wide coarse triangle. */
  assert(!memcmp(cycle+30+5*REFERENCE_SECTORS*6,lit0+30+20*REFERENCE_SECTORS*6,4*REFERENCE_SECTORS*6*sizeof(DeckVertex)));
  assert(!memcmp(cycle,lit0,30*sizeof(DeckVertex)));
  int rim[REFERENCE_SECTORS]={0};
  for(int j=30;j<REFERENCE_FAST_VERTICES;j++){
   double x=cycle[j].x-512,y=cycle[j].y-300,distance=hypot(x,y);
   assert(distance>=3.6-1e-4 && distance<=radius+3+1e-4);
   if(fabs(distance-(radius+3))<1e-4){int k=(int)lround((atan2(y,x)+6.283185307179586)*REFERENCE_SECTORS/6.283185307179586)%REFERENCE_SECTORS;rim[k]=1;}
   if(j%257==30){int found=0;for(int k=30;k<REFERENCE_VERTICES;k++)if(!memcmp(cycle+j,lit0+k,sizeof(DeckVertex))){found=1;break;}assert(found);}
  }
  for(int k=0;k<REFERENCE_SECTORS;k++)assert(rim[k]);
 }
 assert(!deck_reference_fast_vertices(cycle,REFERENCE_FAST_VERTICES-1,512,300,1,1,150.8,0,0));
 assert(!deck_reference_fast_vertices(cycle,REFERENCE_FAST_VERTICES,512,300,1,1,150.8,NAN,0));
 assert(!deck_reference_fast_vertices(cycle,REFERENCE_FAST_VERTICES,512,300,1,1,150.8,0,4));
 free(cycle);
 free(lit0);free(lit1);
 assert(!deck_reference_apply_lighting(NULL,lights,352,0));
 assert(!deck_reference_apply_lighting(fallback,lights,351,0));
 assert(!deck_reference_apply_lighting(fallback,lights,352,4));
 free(fallback);free(lights);
 DeckVertex pixel_strobes[769];pixel_strobes[768].x=12345;
 int pixel_count=deck_pixel_strobe_vertices(pixel_strobes,768,512,300,1,1,.3,34,600);
 assert(pixel_count>0 && pixel_count<=768 && pixel_count%6==0 && pixel_strobes[768].x==12345);
 assert(deck_print_material(pixel_material,512));
 assert(!pixel_material[0]);
 assert(deck_print_surface_vertices(pixel_mesh,222,512,300,1,1,150.8,51,69,126)==222);
 assert(pixel_mesh[0].r==255 && pixel_mesh[0].g==255 && pixel_mesh[0].b==255);
 for(int i=30;i<222;i++)assert(pixel_mesh[i].r==51 && pixel_mesh[i].g==69 && pixel_mesh[i].b==126);
 assert(!deck_print_surface_vertices(pixel_mesh,222,512,300,1,1,150.8,256,69,126));
 free(pixel_material);

 /* Two-pixel stereo envelopes retain either column's extreme, an odd tail,
  * clipping and exact horizontal/vertical transposition without overrun. */
 int16_t grouped[20]={-32768,0,-200,100,0,32767,-1000,2000,0,0,0,0,0,32767,0,0,-32768,0,0,0};
 int32_t horizontal[13],vertical_rects[13];horizontal[12]=vertical_rects[12]=12345;
 assert(deck_scope_envelopes(grouped,5,0,10,50,20,30,70,0,horizontal)==3);
 assert(horizontal[0]==10 && horizontal[1]==30 && horizontal[2]==2 && horizontal[3]==40);
 assert(horizontal[8]==14 && horizontal[10]==1 && horizontal[11]==20);
 assert(deck_scope_envelopes(grouped,5,0,10,50,20,30,70,1,vertical_rects)==3);
 for(int i=0;i<3;i++){assert(horizontal[i*4]==vertical_rects[i*4+1]);assert(horizontal[i*4+1]==vertical_rects[i*4]);assert(horizontal[i*4+2]==vertical_rects[i*4+3]);assert(horizontal[i*4+3]==vertical_rects[i*4+2]);}
 assert(horizontal[12]==12345 && vertical_rects[12]==12345);
 assert(deck_scope_envelopes(grouped,5,1,10,50,20,30,70,0,horizontal)==3);
 assert(horizontal[1]>30 && horizontal[3]<5);
 assert(!deck_scope_envelopes(grouped,5,2,10,50,20,30,70,0,horizontal));
 assert(!deck_scope_envelopes(grouped,5,0,10,50,-1,30,70,0,horizontal));
 int16_t solid[32]={0};solid[15]=-32768;int32_t solid_rects[9];solid_rects[8]=12345;
 assert(deck_scope_solid(solid,8,0,0,8,20,1,0,solid_rects)==2);
 assert(solid_rects[0]==0 && solid_rects[1]==0 && solid_rects[2]==4 && solid_rects[3]==20);
 assert(solid_rects[4]==4 && solid_rects[5]==9 && solid_rects[6]==4 && solid_rects[7]==1 && solid_rects[8]==12345);
 assert(deck_scope_solid(solid,8,0,0,20,8,1,1,solid_rects)==2);
 assert(solid_rects[0]==0 && solid_rects[1]==0 && solid_rects[2]==20 && solid_rects[3]==4);
 assert(solid_rects[4]==9 && solid_rects[5]==4 && solid_rects[6]==1 && solid_rects[7]==4);
 int16_t peaks[8]={-32768,32767,0,0,-100,100,0,0};int32_t points[8];
 deck_scope_points(peaks,2,0,16,539,30,507,570,points);
 assert(points[0]==16 && points[1]==569 && points[2]==16 && points[3]==509);
 deck_scope_points(peaks,2,1,16,539,30,507,570,points);assert(points[1]==539 && points[3]==539);
 deck_scope_points(peaks,2,0,16,539,240,507,570,points);assert(points[1]==570 && points[3]==507);
 int32_t original_horizontal[8];
 deck_scope_points(peaks,2,0,152,834,60,784,884,original_horizontal);
 deck_scope_points_vertical(peaks,2,0,152,834,60,784,884,points);
 for(int i=0;i<4;i++){assert(points[i*2]==original_horizontal[i*2+1]);assert(points[i*2+1]==original_horizontal[i*2]);}
 DeckVertex markers[5280];assert(deck_strobe_vertex_size()==20);
 DeckVertex scratch[1024];
 const int lengths[5]={6,12,18,96,18};
 for(int style=0;style<5;style++)for(int contacts=1;contacts<=8;contacts++){
  int length=deck_scratch_marker_vertices(scratch,1024,512,300,1,1,150.8,.31,contacts,style);
  assert(length==lengths[style]*contacts);
  for(int j=0;j<length;j++){
   assert(isfinite(scratch[j].x) && isfinite(scratch[j].y) && scratch[j].a==255);
   assert(hypot(scratch[j].x-512,scratch[j].y-300)<151);
  }
  for(int j=0;j<length;j+=3){
   double ax=scratch[j+1].x-scratch[j].x,ay=scratch[j+1].y-scratch[j].y;
   double bx=scratch[j+2].x-scratch[j].x,by=scratch[j+2].y-scratch[j].y;
   assert(ax*by-ay*bx>0);
  }
 }
 assert(deck_scratch_marker_vertices(scratch,1024,512,300,1,1,150.8,0,0,0)==0);
 assert(deck_scratch_marker_vertices(scratch,4,512,300,1,1,150.8,0,1,4)==0);
 assert(deck_scratch_marker_vertices(scratch,1024,512,300,1,1,NAN,0,1,0)==0);
 assert(deck_scratch_marker_vertices(scratch,1024,512,300,1,1,150.8,0,1,5)==0);
 for(int size=0;size<3;size++){
  double radius=(double[]){87.3,125.4,150.8}[size];
  int length=deck_scratch_marker_vertices(scratch,1024,512,300,1,1,radius,1.5707963267948966,1,0);
  double mx=0,my=0;for(int j=0;j<length;j++){mx+=scratch[j].x/length;my+=scratch[j].y/length;}
  assert(fabs(mx-(512+radius*.665))<1e-3 && fabs(my-300)<1e-3);
 }
 DeckVertex chassis[216];assert(deck_chassis_vertices(chassis,216,512,300,1,1)==216);
 for(int i=0;i<216;i++){
  assert(chassis[i].u>=-1e-6 && chassis[i].u<=1.000001 && chassis[i].v>=-1e-6 && chassis[i].v<=1.000001);
  assert(chassis[i].x>=322-1e-4 && chassis[i].x<=775+1e-4 && chassis[i].y>=130-1e-4 && chassis[i].y<=490+1e-4);
 }
 assert(deck_chassis_vertices(chassis,215,0,0,1,1)==0);
 assert(deck_chassis_vertices(chassis,216,0,0,NAN,1)==0);
 int n=deck_strobe_vertices(markers,5280,512,300,1,1,0,0,600);assert(n==5280);
 double x=0,y=0;for(int i=0;i<6;i++){x+=markers[i].x/6.;y+=markers[i].y/6.;}
 assert(fabs(x-676)<1e-4 && fabs(y-300)<1e-4);
 n=deck_strobe_vertices(markers,5280,512,300,1,1,1.5707963267948966,0,600);assert(n==5280);
 x=y=0;for(int i=0;i<6;i++){x+=markers[i].x/6.;y+=markers[i].y/6.;}
 assert(fabs(x-512)<1e-4 && fabs(y-464)<1e-4);
 assert(deck_strobe_vertices(markers,5,0,0,1,1,0,0,600)==0);
 assert(deck_strobe_vertices(markers,5280,0,0,NAN,1,0,0,600)==0);
 /* Dot normals follow the lamp in scene space, not their rotating index. */
 for(int pass=0;pass<2;pass++){
  n=deck_strobe_vertices(markers,5280,512,300,1,1,pass*.73,0,600);
  int red=0,neutral=0;
  for(int i=0;i<n;i+=6){
   double dx=markers[i].x-512,dy=markers[i].y-300;
   if(dx< -100 && dy>75 && markers[i].r>markers[i].g+25)red++;
   if(dx>100 && dy< -75 && abs((int)markers[i].r-markers[i].g)<12)neutral++;
  }
  assert(red>4 && neutral>4);
 }
 sugar_extension_checks();
 free(pixels);puts("PASS: native artwork, independent record/platter radii, stereo scope geometry and gain clipping");
}
