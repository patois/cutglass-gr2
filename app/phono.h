/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
#ifndef CUTGLASS_PHONO_H
#define CUTGLASS_PHONO_H
/* Magnitude biquad of the owned 3180/318/75 us playback model at 48 kHz;
 * tools/design-phono.py reproduces these coefficients. The exact
 * stable inverse encodes groove velocity, not groove displacement. Multiply
 * the resampled encoded signal by signed record speed before decoding.
 * phono_phase.h supplies the paired phase correction and finite advance.
 * This is a linear pickup approximation, not a particular cartridge circuit. */
typedef struct {double s[2][2];} PhonoFilter;
static const double phono_b[3]={.21709624132703723,-.17032556380772285,-.03084014448456977};
static const double phono_a[3]={1,-1.7472427005873477,.7488531979325328};
static double phono_step(PhonoFilter *f,int ch,double x,int encode){
 if(x>-1e-30 && x<1e-30 && f->s[ch][0]>-1e-30 && f->s[ch][0]<1e-30 && f->s[ch][1]>-1e-30 && f->s[ch][1]<1e-30){
  f->s[ch][0]=f->s[ch][1]=0;return 0;
 }
 double b0=encode?1/phono_b[0]:phono_b[0];
 double b1=encode?phono_a[1]/phono_b[0]:phono_b[1];
 double b2=encode?phono_a[2]/phono_b[0]:phono_b[2];
 double a1=encode?phono_b[1]/phono_b[0]:phono_a[1];
 double a2=encode?phono_b[2]/phono_b[0]:phono_a[2];
 double y=b0*x+f->s[ch][0];
 f->s[ch][0]=b1*x-a1*y+f->s[ch][1];f->s[ch][1]=b2*x-a2*y;
 return y;
}
#endif
