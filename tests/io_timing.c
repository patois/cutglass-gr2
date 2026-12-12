/* SPDX-License-Identifier: MIT */
#include "../app/engine.c"
#include <assert.h>
static int fail_query;
static int sizes(void *pcm,unsigned long *buffer,unsigned long *period){
 int capture_stream=(int)(intptr_t)pcm;*buffer=capture_stream?1920:288;*period=capture_stream?240:72;return fail_query?-EINVAL:0;
}
static int timing(void *pcm,long *avail,long *delay){
 int capture_stream=(int)(intptr_t)pcm;*avail=capture_stream?48:78;*delay=capture_stream?48:210;return fail_query?-EPIPE:0;
}
int main(void){
 for(unsigned value=6000;value<=40000;value+=2000){char text[32];snprintf(text,sizeof(text),"%u",value);assert(output_latency_request(text)==value);}
 const char *invalid[]={NULL,"","0","-1","5999","40001","12000x","nan","9999999999999999999999999"};
 for(unsigned i=0;i<sizeof(invalid)/sizeof(invalid[0]);i++)assert(output_latency_request(invalid[i])==6000);
 Engine *e=calloc(1,sizeof(*e));assert(e);pthread_mutex_init(&e->lock,NULL);e->capacity=4096;
 e->a.get_params=sizes;e->a.avail_delay=timing;e->output_latency_us=6000;
 pcm_sizes(e,(void*)0,0);pcm_sizes(e,(void*)1,1);pcm_timing(e,(void*)0,0);pcm_timing(e,(void*)1,1);
 Status s;deck_status(e,&s,NULL);
 assert(s.output_buffer_frames==288 && s.output_period_frames==72 && s.output_delay_frames==210 && s.output_avail_frames==78);
 assert(s.capture_buffer_frames==1920 && s.capture_period_frames==240 && s.capture_delay_frames==48 && s.capture_avail_frames==48);
 assert(s.output_delay_valid && s.capture_delay_valid && s.output_latency_us==6000);
 fail_query=1;pcm_timing(e,(void*)0,0);deck_status(e,&s,NULL);
 assert(!s.output_delay_valid && s.output_delay_frames==0 && s.capture_delay_valid && s.capture_delay_frames==48);
 pcm_clear(e,0);deck_status(e,&s,NULL);assert(!s.output_buffer_frames && s.capture_buffer_frames==1920);
 e->a.get_params=NULL;e->a.avail_delay=NULL;pcm_sizes(e,NULL,0);pcm_timing(e,NULL,0);deck_status(e,&s,NULL);
 assert(!s.output_delay_valid && !s.output_buffer_frames);pcm_clear(e,1);deck_status(e,&s,NULL);assert(!s.capture_buffer_frames && !s.capture_delay_valid);
 pthread_mutex_destroy(&e->lock);free(e);
 puts("PASS: bounded latency request, independent PCM geometry/timing, failed-query validity, optional telemetry and stream shutdown");
}
