# SPDX-License-Identifier: MIT
"""Reproduce/check the owned RIAA allpass phase correction and finite inverse.

The checked parameters come from an eighth-power phase-error fit at 48 kHz.
--refit reruns the original finite-difference/damped least-squares search;
ordinary builds only check the committed constants, never run an optimizer.
No external filter coefficients or design implementation are used.
"""
import argparse
import cmath
import math
from pathlib import Path
import random
import re

ROOT=Path(__file__).resolve().parents[1]
RATE=48000
DELAY=4
TAPS=128
PARAMETERS=[.79420292376405,.29325093183608014,.6370183046453519,.35511264538427434,1.9470910946454085]
NUMBER=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
def array(text,name):
    return [float(x) for x in re.findall(NUMBER,re.search(name+r'[^=]*=(.*?);',text,re.S).group(1))]
source=(ROOT/'app/phono.h').read_text();B=array(source,'phono_b');A=array(source,'phono_a')
freq=sorted(set([20*1000**(i/255) for i in range(256)]+[5000+15000*i/100 for i in range(101)]))
omega=[math.tau*f/RATE for f in freq]
unit=[cmath.exp(-1j*w) for w in omega]
def analog(f):
    s=1j*math.tau*f
    return (1+s*.000318)/((1+s*.00318)*(1+s*.000075))
def biquad(z):return (B[0]+B[1]*z+B[2]*z*z)/(1+A[1]*z+A[2]*z*z)
phase=[cmath.phase(biquad(z)/analog(f)) for z,f in zip(unit,freq)]
def sections(p):return [[-2*p[k]*math.cos(p[k+1]),p[k]*p[k]] for k in (1,3)]
def allpass(p,z):
    value=(p[0]+z)/(1+p[0]*z)
    for a1,a2 in sections(p):value*=(a2+a1*z+z*z)/(1+a1*z+a2*z*z)
    return value

def errors(p):
    result=[]
    for z,w,target in zip(unit,omega,phase):
        e=cmath.phase(allpass(p,z))+target+DELAY*w
        result.append(math.atan2(math.sin(e),math.cos(e)))
    return result

def residual(p):return [math.copysign((abs(e)/.01)**4,e) for e in errors(p)]
def solve(a,b):
    matrix=[row[:]+[value] for row,value in zip(a,b)]
    for i in range(len(b)):
        k=max(range(i,len(b)),key=lambda k:abs(matrix[k][i]));matrix[i],matrix[k]=matrix[k],matrix[i]
        d=matrix[i][i]
        if abs(d)<1e-20:raise ValueError('singular')
        matrix[i]=[x/d for x in matrix[i]]
        for k in range(len(b)):
            if k!=i:
                d=matrix[k][i];matrix[k]=[x-d*y for x,y in zip(matrix[k],matrix[i])]
    return [row[-1] for row in matrix]

def refit():
    rng=random.Random(1)
    p=[x+rng.uniform(-.002,.002) for x in [.7820040772677932,.2551725647366189,.607904422426753,.32648666922603403,1.913298158060188]]
    damping=.001
    for _ in range(250):
        r=residual(p);cost=sum(x*x for x in r);jacobian=[]
        for k in range(5):
            q=p[:];q[k]+=1e-5;jacobian.append([(y-x)/1e-5 for x,y in zip(r,residual(q))])
        normal=[[sum(a*b for a,b in zip(jacobian[x],jacobian[y]))+(damping if x==y else 0) for y in range(5)] for x in range(5)]
        step=solve(normal,[-sum(a*b for a,b in zip(jacobian[x],r)) for x in range(5)])
        candidate=[x+y for x,y in zip(p,step)]
        candidate=[max(-.9,min(.95,candidate[0]))]+[max(.001,min(.95 if k%2 else math.pi-.001,q)) for k,q in enumerate(candidate[1:],1)]
        if sum(x*x for x in residual(candidate))<cost:p=candidate;damping=max(1e-12,damping*.3)
        else:damping=min(1e12,damping*10)
    return p

def impulse(p):
    state=[0.]*5;result=[]
    for n in range(TAPS):
        x=1. if n==0 else 0.;y=p[0]*x+state[0];state[0]=x-p[0]*y
        for j,(a1,a2) in enumerate(sections(p)):
            x=y;k=1+2*j;y=a2*x+state[k];state[k]=a1*(x-y)+state[k+1];state[k+1]=x-a2*y
        result.append(y)
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group();group.add_argument('--check',action='store_true');group.add_argument('--refit',action='store_true');args=parser.parse_args()
    p=refit() if args.refit else PARAMETERS
    h=impulse(p);maximum=max(abs(x) for x in errors(p))*180/math.pi
    print('parameters',p);print('allpass sections',p[0],sections(p));print('maximum grid phase error degrees',maximum)
    if args.check:
        checked=(ROOT/'app/phono_phase.h').read_text()
        if int(re.search(r'#define PHONO_PHASE_DELAY (\d+)',checked).group(1))!=DELAY or int(re.search(r'#define PHONO_PHASE_TAPS (\d+)',checked).group(1))!=TAPS:raise ValueError('Phase delay/tap declaration mismatch')
        for name,expected in [('phono_phase_first',[p[0]]),('phono_phase_pairs',[x for pair in sections(p) for x in pair]),('phono_phase_impulse',h)]:
            actual=array(checked,name)
            if len(actual)!=len(expected) or max(abs(a-b) for a,b in zip(actual,expected))>2e-15:raise ValueError('Coefficient mismatch: '+name)
        if maximum>=.65:raise ValueError('Phase fit exceeds its checked bound')
        print('PASS: committed phase coefficients and finite inverse reproduce the checked design')
    else:print('inverse impulse',h)
