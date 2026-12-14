/* SPDX-License-Identifier: MIT */
/* Builder-only relief for the same cap artwork. Leave the outline, lettering
 * and material print in place; only the narrow inset lighting changes. */
static uint32_t pressed_control_pixel(uint32_t color,int x,int y,int left,int top,int right,int bottom){
 if(!(color>>24) || x<left || x>=right || y<top || y>=bottom)return color;
 /* The fixed 112x72 cache reserves this entire print field, including
  * antialiasing and the small secondary legend, in both cap states. */
 if(x>=24 && x<88 && y>=18 && y<56)return color;
 double north=fmax(0,1-(y-top)/5.),west=fmax(0,1-(x-left)/5.);
 double south=fmax(0,1-(bottom-1-y)/5.),east=fmax(0,1-(right-1-x)/5.);
 double shadow=fmax(north*.44,west*.29),light=fmax(south*.18,east*.10);
 unsigned channels[3];
 for(int i=0;i<3;i++){
  unsigned value=(color>>(16-i*8))&255;
  channels[i]=(unsigned)lround(value*(1-shadow)+(255-value)*light*(1-shadow));
 }
 return (color&0xff000000u)|(channels[0]<<16)|(channels[1]<<8)|channels[2];
}
