# SPDX-License-Identifier: MIT
"""Locate each illustrated lamp aperture in its prepared source skin, offline."""
import json,struct,zlib
from pathlib import Path

def prepare(output,manifest,layouts):
 from palette import THEMES
 rows=[]
 for theme in THEMES:
  for side in (0,1):
   x,y=-156.,134.;evidence='original native assembly'
   if theme in layouts:
    record=layouts[theme][side];bx,by,bw,bh=record['box'];name=theme.lower()+'-skin'+('-b' if side else '')+'.argb.z'
    raw=zlib.decompress((output/name).read_bytes());coords=set()
    for py in range(max(0,int((108-by)*600/bh)),min(600,int((164-by)*600/bh)+1)):
     for px in range(max(0,int((-183-bx)*1024/bw)),min(1024,int((-125-bx)*1024/bw)+1)):
      blue,green,red,alpha=raw[(py*1024+px)*4:(py*1024+px)*4+4]
      if alpha>200 and red>110 and red>green*1.3 and red>blue*1.3:coords.add((py,px))
    candidates=[]
    while coords:
     seed=coords.pop();todo=[seed];comp=[seed]
     while todo:
      yy,xx=todo.pop()
      for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
       q=(yy+dy,xx+dx)
       if q in coords:coords.remove(q);comp.append(q);todo.append(q)
     if len(comp)<3:continue
     xs=[bx+(xx+.5)*bw/1024 for yy,xx in comp];ys=[by+(yy+.5)*bh/600 for yy,xx in comp]
     if max(max(xs)-min(xs),max(ys)-min(ys))>=18:continue
     xx=sum(xs)/len(xs);yy=sum(ys)/len(ys);candidates.append(((xx+156)**2+(yy-134)**2,xx,yy))
    if not candidates:raise ValueError('Lamp aperture not found: '+theme+'/'+str(side+1))
    _,x,y=min(candidates);evidence=name
   rows.append(dict(theme=theme,deck=side+1,x=x,y=y,source=evidence))
 name='lamp-layout.json';data=(json.dumps(dict(profiles=rows),indent=2)+'\n').encode();(output/name).write_bytes(data)
 import hashlib
 manifest[name]=dict(pixel_sha256=hashlib.sha256(data).hexdigest(),aspect='per-deck source aperture in calibrated world mm')
