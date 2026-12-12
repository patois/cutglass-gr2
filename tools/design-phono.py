# SPDX-License-Identifier: MIT
"""Reproduce the 48 kHz minimum-phase RIAA magnitude fit using Python stdlib.

Log-spaced least squares, finite-difference Jacobian and damped normal equations.
Roots remain strictly inside the unit circle, permitting a stable exact inverse.
Magnitude fitting does not reproduce the continuous-time phase near Nyquist.
No third-party filter coefficients or design code are used.
"""
import math,cmath
RATE=48000
freq=[20*(1000**(i/255)) for i in range(256)]
def analog(f):
 w=math.tau*f
 return 10*math.log10((1+(w*.000318)**2)/((1+(w*.00318)**2)*(1+(w*.000075)**2)))
target=[analog(f)-analog(1000) for f in freq]
cosines=[math.cos(math.tau*f/RATE) for f in freq];ref=math.cos(math.tau*1000/RATE)
def roots(p):return math.exp(-math.tau*math.exp(p[0])/RATE),math.exp(-math.tau*math.exp(p[1])/RATE),math.exp(-math.tau*math.exp(p[2])/RATE),p[3]
def magnitude(c,roots):
 p0,p1,z0,z1=roots
 return 10*math.log10((1+z0*z0-2*z0*c)*(1+z1*z1-2*z1*c)/((1+p0*p0-2*p0*c)*(1+p1*p1-2*p1*c)))
def residual(p):
 r=roots(p);zero=magnitude(ref,r)
 return [magnitude(c,r)-zero-t for c,t in zip(cosines,target)]
def solve(a,b):
 m=[row[:]+[value] for row,value in zip(a,b)]
 for i in range(len(b)):
  k=max(range(i,len(b)),key=lambda k:abs(m[k][i]));m[i],m[k]=m[k],m[i]
  d=m[i][i]
  if abs(d)<1e-20:raise ValueError('singular')
  m[i]=[x/d for x in m[i]]
  for k in range(len(b)):
   if k!=i:
    d=m[k][i];m[k]=[x-d*y for x,y in zip(m[k],m[i])]
 return [row[-1] for row in m]
p=[math.log(1/(math.tau*.00318)),math.log(1/(math.tau*.000075)),math.log(1/(math.tau*.000318)),-.15];damping=.001
for iteration in range(200):
 r=residual(p);cost=sum(x*x for x in r);j=[]
 for k in range(4):
  q=p[:];q[k]+=1e-5;j.append([(y-x)/1e-5 for x,y in zip(r,residual(q))])
 normal=[[sum(a*b for a,b in zip(j[x],j[y]))+(damping if x==y else 0) for y in range(4)] for x in range(4)]
 step=solve(normal,[-sum(a*b for a,b in zip(j[x],r)) for x in range(4)])
 candidate=[x+y for x,y in zip(p,step)];candidate[3]=max(-.95,min(0,candidate[3]))
 if any(abs(x)>30 for x in candidate[:3]):damping*=10;continue
 new=sum(x*x for x in residual(candidate))
 if new<cost:p=candidate;damping=max(1e-12,damping*.3)
 else:damping=min(1e12,damping*10)
print('parameters',p,'frequencies',[math.exp(x) for x in p[:3]],'roots',roots(p))
r=residual(p);print('max dB error',max(abs(x) for x in r),'RMS',math.sqrt(sum(x*x for x in r)/len(r)))
p0,p1,z0,z1=roots(p);gain=10**(-magnitude(ref,roots(p))/20)
print('b',[gain,-gain*(z0+z1),gain*z0*z1]);print('a',[1,-(p0+p1),p0*p1])
for f in (20,50,100,500,1000,5000,10000,20000):
 z=cmath.exp(-1j*math.tau*f/RATE);h=gain*(1-z0*z)*(1-z1*z)/((1-p0*z)*(1-p1*z))
 analog_phase=math.atan(math.tau*f*.000318)-math.atan(math.tau*f*.00318)-math.atan(math.tau*f*.000075)
 print(f,'gain',20*math.log10(abs(h)),'target',analog(f)-analog(1000),'phase error deg',(cmath.phase(h)-analog_phase)*180/math.pi)
