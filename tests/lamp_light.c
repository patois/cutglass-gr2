/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../app/graphics.h"
/* Compare the complete batch with the original screen-space lookup.
 * Inject distinct colors so a one-bin error cannot hide in a flat region. */
static void compare_strobes(DeckVertex *actual){
 DeckVertex expected[5280];
 const double tau=6.2831853071795864769;
 const double cameras[][4]={
  {512,300,1,1},{94.25,297.35,.1,.1},{994,100,.099,1.3},
  {255,233.8,1.73,1.08},{-720,112.5,6.35,2.1},{512,20100,.35,128},
  {512,300,.56,.91},{512,300,.91,.91},{512,300,.12,1.96},{-16000,325,101.2,.1},{512,300,.1,.11}
 };
 for(int row=0;row<6;row++)for(int k=0;k<2048;k++){
  uint8_t *color=lamp_colors[0][row][k];color[0]=row;color[1]=k>>8;color[2]=k&255;
 }
 for(unsigned j=0;j<sizeof(cameras)/sizeof(*cameras);j++)for(int step=-96;step<96;step++){
  double cx=cameras[j][0],cy=cameras[j][1],sx=cameras[j][2],sy=cameras[j][3];
  double angle=step%3==0?(step+.5)*tau/2048:step%3==1?999999+step*.023:step*.713;
  int bottom=step%2?600:423,limit=step%7?5280:785,pixel=step%5==0;
  actual[limit].x=12345;
  int n=deck_assembly_strobe_vertices(actual,limit,cx,cy,sx,sy,angle,34,bottom,0,pixel);
  assert(n<=limit && n%6==0 && actual[limit].x==12345);
  assert(n==(pixel?deck_pixel_strobe_vertices:deck_strobe_vertices)(expected,limit,cx,cy,sx,sy,angle,34,bottom));
  for(int i=0;i<n;i+=6){
   DeckVertex *v=expected+i;
   /* The shared diagonal must be bit-identical in both triangles. */
   assert(!memcmp(actual+i,actual+i+3,sizeof(*actual)));
   assert(!memcmp(actual+i+2,actual+i+4,sizeof(*actual)));
   for(int k=1;k<6;k++)assert(actual[i].a==actual[i+k].a);
   double x=(v[0].x+v[1].x+v[2].x+v[5].x)*.25,y=(v[0].y+v[1].y+v[2].y+v[5].y)*.25;
   double wx=(x-cx)/sx,wy=(y-cy)/sy,r=hypot(wx,wy),a=atan2(wy,wx);
   if(a<0)a+=tau;
   int row=pixel?4+(fabs(r-155)<fabs(r-160)):(int)lround((164-r)/2.7);
   row=row<0?0:row>5?5:row;
   int bin=(int)lround(a*2048/tau)&2047;
   for(int k=0;k<6;k++){v[k].r=row;v[k].g=bin>>8;v[k].b=bin&255;}
  }
  assert(!memcmp(expected,actual,n*sizeof(*actual)));
 }
}
static void compare_clips(DeckVertex *full){
 DeckVertex clipped[5280];
 const double scales[]={.1,.7,1.,1.8,3.8,9.,60.};
 int removed[2]={0};
 for(int pixel=0;pixel<2;pixel++)for(int half=0;half<2;half++)
 for(unsigned i=0;i<sizeof(scales)/sizeof(*scales);i++)for(int j=-32;j<32;j++){
  int left=half*512,right=left+512;
  double sx=scales[i],cx=512.25+sx*j*5,angle=.123*j;
  int n=deck_assembly_strobe_vertices(full,5280,cx,284,sx,1.3,angle,34,600,0,pixel);
  int m=deck_clipped_strobe_vertices(clipped,5280,cx,284,sx,1.3,angle,34,600,0,pixel,left,right);
  assert(m>=0 && m<=n && m%6==0);
  int offset=0;
  for(int k=0;k<n;k+=6){
   if(offset<m && !memcmp(full+k,clipped+offset,6*sizeof(*full))){offset+=6;continue;}
   int before=1,after=1;
   for(int v=k;v<k+6;v++){before&=full[v].x<left;after&=full[v].x>right;}
   assert(before || after);
   removed[pixel]++;
  }
  assert(offset==m);
 }
 assert(removed[0] && removed[1]);
 printf("PASS: 1792 split strobe batches, %d metal and %d pixel dots outside clip removed\n",removed[0],removed[1]);
}
int main(void){
 DeckVertex *v=calloc(11000,sizeof(*v));assert(v);
 assert(!deck_prepare_assembly_lamp(LAMP_SLOTS,-156,134));
 int cases=0;
 for(int slot=0;slot<LAMP_SLOTS;slot++){
  double lx=slot==34 || slot==35?-133:-150-slot%6*5,ly=slot==34 || slot==35?138:123+slot%7*4;
  assert(deck_prepare_assembly_lamp(slot,lx,ly));
  DeckVertex original[30+LAMP_RING_VERTICES];
  for(int size=0;size<3;size++){
   double radius=(double[]){87.3,125.4,150.8}[size],x=400.125-slot*6.75,y=300.625+slot;
   assert(deck_record_surface_vertices(original,1182,x,y,.8,1.2,radius,2048,255,255,255,1)==54);
   for(int i=0;i<30;i++)original[i].u*=2;
   assert(deck_append_lamp_reflection(original,1182,30,x,y,.8,1.2,slot)==1182);
   for(int i=30;i<1182;i++)original[i].u=original[i].v=2046.5f/2048;
   assert(!deck_shared_support(v,1181,x,y,.8,1.2,radius,slot));
   assert(deck_shared_support(v,1182,x,y,.8,1.2,radius,slot)==1182);
   assert(!memcmp(v,original,sizeof(original)));
  }
  for(int pixel=0;pixel<2;pixel++)for(int phase=0;phase<12;phase++){
   int n=deck_assembly_strobe_vertices(v,11000,400,300,.8,1.2,phase*.713,34,600,slot,pixel);assert(n==(pixel?768:5280));
   double xx=0,yy=0,total=0;
   for(int i=0;i<n;i+=6){
    double x=(v[i].x+v[i+1].x+v[i+2].x+v[i+5].x)*.25,y=(v[i].y+v[i+1].y+v[i+2].y+v[i+5].y)*.25;
    double wx=(x-400)/.8,wy=(y-300)/1.2,w=fmax(0,(double)v[i].r-v[i].g);w*=w;
    xx+=wx*w;yy+=wy*w;total+=w;
   }
   assert(total>0);double actual=atan2(yy,xx),expected=atan2(ly,lx);assert(fabs(actual-expected)<.08);cases++;
  }
  int count=deck_append_lamp_reflection(v,11000,54,400,300,.8,1.2,slot);assert(count==54+LAMP_RING_VERTICES);
  for(int i=54;i<count;i++){double r=hypot((v[i].x-400)/.8,(v[i].y-300)/1.2);assert(r>153.99 && r<166.01);assert(v[i].u>.999 && v[i].v>.999);assert(v[i].r==255 && v[i].g==(slot>=36?170:34) && v[i].b==(slot>=36?28:8));}
 }
 compare_strobes(v);compare_clips(v);
 uint32_t *a=calloc(256*512,4),*b=calloc(256*512,4);assert(a && b);assert(deck_record_atlas(a,256,3.600001));assert(deck_neutral_record_atlas(b,256,3.600001));
 int changed=0;for(int y=0;y<256;y++)for(int x=0;x<256;x++){if(a[y*512+x]!=b[y*512+x])changed++;if(x>128 && y<128)assert(a[y*512+x]==b[y*512+x]);}assert(changed);
 printf("PASS: %d per-assembly moving-strobe cases; fixed source direction, pixel/metal, signed angles, single-batch rim-only reflection, neutral base without baked LED.\n",cases);free(v);free(a);free(b);return 0;
}
