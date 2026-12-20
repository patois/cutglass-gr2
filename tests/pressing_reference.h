/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Scalar pressing geometry retained from 7256868 for exact-output checks. */
static int reference_style_surface_mapped(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black,int tile_x,int tile_y){
 if(!vertices || maximum<STYLE_VERTICES || !isfinite(cx+cy+sx+sy+radius+angle) || sx<=0 || sy<=0 || theme<0 || theme>=18 || deck<0 || deck>1 || (full!=0 && full!=1) || (black!=0 && black!=1))return 0;
 int slot=(theme*2+deck)*2+black;
 if(!style_ready[slot])return 0;
 int ri=-1;for(int j=0;j<3;j++)if(fabs(radius-reference_radii[j])<1e-6)ri=j;
 if(ri<0 || !deck_reference_surface_vertices(vertices,maximum,cx,cy,sx,sy,radius,black))return 0;
 double co=cos(angle),si=sin(angle);int count=30;const int order[6]={0,1,2,0,2,3};
 /* Shared corners have identical source coordinates, UVs and colors. Evaluate
  * each used corner once, then retain the original triangle order and bytes. */
 DeckVertex corners_vertex[STYLE_CORNERS];
 for(int ring=0;ring<=STYLE_RINGS;ring++){
  if(!full && ring<STYLE_RINGS-4 && ring%4)continue;
  for(int sector=0;sector<=STYLE_SECTORS;sector++){
   int index=ring*(STYLE_SECTORS+1)+sector;const float *p=style_xy[ri][index];
   double x=p[0]/radius,y=p[1]/radius;const uint8_t *light=style_light[slot][ri][index];
   DeckVertex v={(float)(cx+p[0]*sx),(float)(cy+p[1]*sy),light[0],light[1],light[2],255,(float)(((black?2.5:1.5)+(x*co+y*si)/2.08)/3),(float)(.5+(-x*si+y*co)/2.08)};
   if(tile_x>=0){
    /* Preserve the original intermediate float rounding before atlas mapping. */
    v.u=(float)((tile_x+(v.u*3-(black?2:1))*352)/4096.);
    v.v=(float)((tile_y+v.v*352)/4096.);
   }
   corners_vertex[index]=v;
  }
 }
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

static int reference_pressing_surface(DeckVertex *vertices,int maximum,double cx,double cy,double sx,double sy,double radius,double angle,int theme,int deck,int full,int black){
 if(theme<0 || theme>=18 || deck<0 || deck>1 || black<0 || black>1)return 0;
 int slot=(theme*2+deck)*2+black,x=0,y=0;pressing_tile(slot,&x,&y);
 int count=reference_style_surface_mapped(vertices,maximum,cx,cy,sx,sy,radius,angle,theme,deck,full,black,x,y);
 if(!count)return 0;
 if(theme<10){
  DeckVertex platter[54];
  if(!deck_record_surface_vertices(platter,54,cx,cy,sx,sy,radius,2048,255,255,255,1))return 0;
  for(int i=0;i<30;i++){vertices[i]=platter[i];vertices[i].v*=.5f;}
 }else{
  /* The approved support-surface change keeps reference geometry/coverage
   * while selecting the common 2048px base instead of a small platter tile. */
  for(int i=0;i<30;i++){vertices[i].u*=1.5f;vertices[i].v*=.5f;}
 }
 return count;
}
