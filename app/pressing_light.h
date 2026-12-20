/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Retained pressing character, rotating material and one fixed scene emitter. */
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#include "graphics.h"
#define STYLE_SLOTS 72
#define STYLE_RINGS 24
#define STYLE_SECTORS 64
#define STYLE_CORNERS ((STYLE_RINGS+1)*(STYLE_SECTORS+1))
#define STYLE_VERTICES (30+STYLE_RINGS*STYLE_SECTORS*6)
static float style_xy[3][STYLE_CORNERS][2];
static uint8_t style_light[STYLE_SLOTS][3][STYLE_CORNERS][3];
static uint8_t style_ready[STYLE_SLOTS];
static int style_geometry_ready;
size_t style_cache_bytes(void){return sizeof(style_xy)+sizeof(style_light)+sizeof(style_ready);}
int style_prepare(int slot,const uint32_t *map,int size){
 if(slot<0 || slot>=STYLE_SLOTS || !map || size!=248)return 0;
 if(!style_geometry_ready){
  for(int ri=0;ri<3;ri++)for(int ring=0;ring<=STYLE_RINGS;ring++)for(int sector=0;sector<=STYLE_SECTORS;sector++){
   double radius=reference_radii[ri],distance=3.6+(radius+3-3.6)*ring/STYLE_RINGS,a=sector*6.2831853071795864769/STYLE_SECTORS;
   int index=ring*(STYLE_SECTORS+1)+sector;style_xy[ri][index][0]=(float)(distance*cos(a));style_xy[ri][index][1]=(float)(distance*sin(a));
  }
  style_geometry_ready=1;
 }
 for(int ri=0;ri<3;ri++)for(int index=0;index<STYLE_CORNERS;index++){
  double radius=reference_radii[ri];const float *p=style_xy[ri][index];
  double x=fmax(0,fmin(247,(.5+p[0]/radius/2.08)*248-.5)),y=fmax(0,fmin(247,(.5+p[1]/radius/2.08)*248-.5));
  int x0=(int)x,y0=(int)y,x1=x0<247?x0+1:x0,y1=y0<247?y0+1:y0;double fx=x-x0,fy=y-y0;
  for(int channel=0;channel<3;channel++){
   int shift=16-channel*8;
   double top=((map[y0*248+x0]>>shift)&255)*(1-fx)+((map[y0*248+x1]>>shift)&255)*fx,bottom=((map[y1*248+x0]>>shift)&255)*(1-fx)+((map[y1*248+x1]>>shift)&255)*fx;
   style_light[slot][ri][index][channel]=(uint8_t)lround(top*(1-fy)+bottom*fy);
  }
 }
 style_ready[slot]=1;return 1;
}
typedef void (*StyleShade)(int,double,double,const uint8_t *,uint8_t *,void *);
static int style_surface_mapped(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black,int tile_x,int tile_y,StyleShade shade,void *context,int indexed){
 if(!vertices || maximum<STYLE_VERTICES || !isfinite(cx+cy+sx+sy+radius+angle) || sx<=0 || sy<=0 || theme<0 || theme>=18 || deck<0 || deck>1 || (full!=0 && full!=1) || (black!=0 && black!=1))return 0;
 int slot=(theme*2+deck)*2+black;
 if(!style_ready[slot])return 0;
 int ri=-1;for(int j=0;j<3;j++)if(fabs(radius-reference_radii[j])<1e-6)ri=j;
 if(ri<0 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,black))return 0;
 double co=cos(angle),si=sin(angle);int count=30;const int order[6]={0,1,2,0,2,3};
 /* Shared corners have identical source coordinates, UVs and colors. Evaluate
  * each used corner once, then retain the original triangle order and bytes. */
 DeckVertex expanded[STYLE_CORNERS];
 DeckVertex *corners_vertex=indexed?vertices+30:expanded;int corner_count=0;
 for(int ring=0;ring<=STYLE_RINGS;ring++){
  if(!full && ring<STYLE_RINGS-4 && ring%4)continue;
  for(int sector=0;sector<=STYLE_SECTORS;sector++){
   int index=ring*(STYLE_SECTORS+1)+sector;const float *p=style_xy[ri][index];
   double x=p[0]/radius,y=p[1]/radius;const uint8_t *light=style_light[slot][ri][index];
   double material_x=x*co+y*si,material_y=-x*si+y*co;
   DeckVertex v={(float)(cx+p[0]*sx),(float)(cy+p[1]*sy),light[0],light[1],light[2],255,(float)(((black?2.5:1.5)+material_x/2.08)/3),(float)(.5+material_y/2.08)};
   if(tile_x>=0){
    /* Preserve the original intermediate float rounding before atlas mapping. */
    v.u=(float)((tile_x+(v.u*3-(black?2:1))*352)/4096.);
    v.v=(float)((tile_y+v.v*352)/4096.);
   }
   if(shade){
    uint8_t rgb[3];shade(index,material_x,material_y,light,rgb,context);
    v.r=rgb[0];v.g=rgb[1];v.b=rgb[2];
   }
   corners_vertex[indexed?corner_count++:index]=v;
  }
 }
 if(indexed)return 30+corner_count;
 for(int ring=0;ring<STYLE_RINGS;){
  int step=full || ring>=STYLE_RINGS-4?1:4;
  for(int sector=0;sector<STYLE_SECTORS;sector++){
   int corners[4]={ring*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector,(ring+step)*(STYLE_SECTORS+1)+sector+1,ring*(STYLE_SECTORS+1)+sector+1};
   for(int j=0;j<6;j++){
    vertices[count++]=corners_vertex[corners[order[j]]];
   }
  }
  ring+=step;
 }
 return count;
}

int style_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 return style_surface_mapped(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,-1,-1,NULL,NULL,0);
}

/* Production atlas: a full-resolution common metal platter and guarded
 * 352px source pressing tiles, all in one 4096px batch. */
static void pressing_tile(int slot,int *x,int *y){
 int index=0;
 for(int row=0;row<11;row++)for(int col=0;col<11;col++){
  if(row<6 && col<6)continue;
  if(index++==slot){*x=col*360+4;*y=row*360+4;return;}
 }
}
static int pressing_map_base(DeckVertex *vertices,double cx,double cy,double sx,double sy,double radius,int theme){
 /* The support mat and metal rim use the existing 2048px common base even
  * beneath illustrated/pixel pressings. The old 352px tiles included a 128px
  * stepped circle; filtering that tile cannot recover a smooth outline.
  * Chassis, pressing material and strobe styles keep their own sampling. */
 if(theme<10){
  DeckVertex platter[54];
  if(!deck_record_surface_vertices(platter,54,cx,cy,sx,sy,radius,2048,255,255,255,1))return 0;
  for(int i=0;i<30;i++){vertices[i]=platter[i];vertices[i].v*=.5f;}
 }else{
  /* Retain the illustrated mesh's conservative opaque-interior omission.
   * Only UVs change; its three-mm coverage margin also protects small discs. */
  for(int i=0;i<30;i++){vertices[i].u*=1.5f;vertices[i].v*=.5f;}
 }
 return 1;
}
static int pressing_surface_colored(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black,StyleShade shade,void *context,int indexed){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1)return 0;
 int slot=(theme*2+deck)*2+black,x=0,y=0;pressing_tile(slot,&x,&y);
 int count=style_surface_mapped(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,x,y,shade,context,indexed);
 if(!count)return 0;
 if(!pressing_map_base(vertices,cx,cy,sx,sy,radius,theme))return 0;
 return count;
}

int deck_pressing_surface_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 return pressing_surface_colored(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,NULL,NULL,0);
}

/* Same triangle order and attributes, with shared corners stored only once.
 * The caller prepares the immutable index stream once per quality mode. */
int deck_pressing_surface_indexed(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 return pressing_surface_colored(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,NULL,NULL,1);
}
int deck_pressing_surface_indices(int *indices,int maximum,int full){
 int required=full?STYLE_VERTICES:3486;
 if(!indices || maximum<required || (full!=0 && full!=1))return 0;
 int count=0;for(int i=0;i<30;i++)indices[count++]=i;
 const int order[6]={0,1,2,0,2,3};int row=0;
 for(int ring=0;ring<STYLE_RINGS;){
  int step=full || ring>=STYLE_RINGS-4?1:4;
  for(int sector=0;sector<STYLE_SECTORS;sector++){
   int corners[4]={30+row*65+sector,30+(row+1)*65+sector,30+(row+1)*65+sector+1,30+row*65+sector+1};
   for(int j=0;j<6;j++)indices[count++]=corners[order[j]];
  }
  row++;ring+=step;
 }
 return count;
}

/* Immutable GPU attributes: world XY, byte-valued RGB and five scene terms.
 * Scene terms remain zero for the flat, non-curvature fallback material. */
int deck_pressing_gpu_mesh(float *vertices,int maximum,double radius,int theme,int deck,int black){
 if(!vertices || maximum<STYLE_CORNERS || theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1)return 0;
 int ri=0;while(ri<3 && fabs(radius-reference_radii[ri])>=1e-6)ri++;
 int slot=(theme*2+deck)*2+black;if(ri==3 || !style_ready[slot])return 0;
 for(int i=0;i<STYLE_CORNERS;i++){
  float *v=vertices+i*10;v[0]=style_xy[ri][i][0];v[1]=style_xy[ri][i][1];
  for(int c=0;c<3;c++)v[2+c]=style_light[slot][ri][i][c];
  for(int c=5;c<10;c++)v[c]=0;
 }
 return STYLE_CORNERS;
}
int deck_pressing_base_vertices(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,int theme,int black){
 if(theme<0 || theme>=18 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,black))return 0;
 return pressing_map_base(vertices,cx,cy,sx,sy,radius,theme)?30:0;
}
