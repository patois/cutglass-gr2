/* SPDX-License-Identifier: MIT
 * Synthetic display fixture. Never opens audio, panel or touch devices. */
#include "../app/engine.c"
Engine *monitor_fixture_open(void){
 Engine *e=calloc(1,sizeof(*e));if(!e)return NULL;
 e->capacity=131072;e->written=131072;e->position=64000.25;
 e->ring=calloc((size_t)e->capacity*2,sizeof(float));
 if(!e->ring){free(e);return NULL;}
 pthread_mutex_init(&e->lock,NULL);
 for(int i=0;i<e->capacity;i++)for(int ch=0;ch<2;ch++){
  double envelope=.12+.48*(.5+.5*sin(i*.0017));
  e->ring[i*2+ch]=(float)(envelope*sin(i*(ch?.0371:.0523)));
  if(i%257==(ch?71:13))e->ring[i*2+ch]=ch?-1:1;
 }
 return e;
}
void monitor_fixture_close(Engine *e){if(e){free(e->ring);pthread_mutex_destroy(&e->lock);free(e);}}
void monitor_fixture_position(Engine *e,double position){e->position=position;}
void monitor_fixture_compare(const unsigned char *a,const unsigned char *b,int vertical,int shift,int left,int top,int width,int height,unsigned long long *out){
 for(int i=0;i<3;i++)out[i]=0;
 for(int y=top+8;y<top+height-8;y++)for(int x=left+8;x<left+width-8;x++){
  int before=((y+(vertical?shift:0))*1024+x+(vertical?0:shift))*4,after=(y*1024+x)*4;
  int maximum=0;
  for(int ch=0;ch<3;ch++){
   int d=abs(a[before+ch]-b[after+ch]);out[1]+=(unsigned)d;if(d>maximum)maximum=d;
  }
  out[0]+=maximum>1;if((unsigned)maximum>out[2])out[2]=(unsigned)maximum;
 }
}
