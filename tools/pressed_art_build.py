# SPDX-License-Identifier: MIT
"""Derive bounded, print-preserving press lighting from image-created artwork."""
from collections import deque
import hashlib
from pathlib import Path
import struct
import zlib


def component_box(rgba,width,height,left,top,right,bottom):
    seen=set();best=[]
    for y in range(top,bottom):
        for x in range(left,right):
            at=y*width+x
            if at in seen or rgba[at*4+3]<220:continue
            seen.add(at);queue=deque((at,));component=[]
            while queue:
                n=queue.popleft();component.append(n);xx=n%width;yy=n//width
                for nx,ny in ((xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)):
                    if not left<=nx<right or not top<=ny<bottom:continue
                    k=ny*width+nx
                    if k not in seen and rgba[k*4+3]>=220:seen.add(k);queue.append(k)
            if len(component)>len(best):best=component
    if not best:raise ValueError('Missing pressed cap artwork')
    return min(n%width for n in best),min(n//width for n in best),max(n%width for n in best),max(n//width for n in best)


def prepare(output,decode_png,themes):
    source=Path(__file__).resolve().parents[1]/'app/theme_art/controls/pressed-faces-v1.png'
    width,height,rgba=decode_png(source);manifest={}
    source_rows={theme:row for row,theme in enumerate(('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL','ARCADE','SUGAR'))}
    for theme in themes:
        row=source_rows.get(theme,5)
        maps=[]
        for col,name in enumerate(('fwd','rev')):
            l,t,r,b=component_box(rgba,width,height,col*width//2,row*height//7,(col+1)*width//2,(row+1)*height//7)
            normal_theme='ARCADE' if theme=='8BIT' else theme
            normal=list(struct.unpack('<8064I',zlib.decompress((output/(normal_theme.lower()+'-'+name+'.argb.z')).read_bytes())))
            occupied=[(i%112,i//112) for i,p in enumerate(normal) if p>>24>200]
            nl=min(x for x,y in occupied);nr=max(x for x,y in occupied);nt=min(y for x,y in occupied);nb=max(y for x,y in occupied)
            gain=[]
            for y in range(72):
                for x in range(112):
                    sx=round(l+max(0,min(1,(x-nl)/max(1,nr-nl)))*(r-l));sy=round(t+max(0,min(1,(y-nt)/max(1,nb-nt)))*(b-t))
                    p=normal[y*112+x];base=sum((p>>k)&255 for k in (0,8,16))/3
                    made=sum(rgba[(sy*width+sx)*4:(sy*width+sx)*4+3])/3
                    # The generated art supplies relief only. Preserve each deck's
                    # own hue, paper/metal print and every protected text pixel.
                    ratio=max(.84,min(1.10,made/max(20,base)))
                    outside=max(24-x,0,x-87,14-y,0,y-63)
                    blend=min(1,outside/7)*min(1,max(0,min(x-6,105-x,y-6,65-y))/4)
                    gain.append(round(128*(1+(ratio-1)*blend)))
            maps.append(gain)
            for side in ('','-b'):
                path=output/(theme.lower()+'-'+name+side+'.argb.z')
                pixels=struct.unpack('<8064I',zlib.decompress(path.read_bytes()))
                down=[]
                for i,p in enumerate(pixels):
                    channels=[max(0,min(255,round(((p>>k)&255)*gain[i]/128))) for k in (16,8,0)]
                    down.append((p&0xff000000)|(channels[0]<<16)|(channels[1]<<8)|channels[2])
                name_out=theme.lower()+'-'+name+'-down'+side+'.argb.z'
                data=struct.pack('<8064I',*down);(output/name_out).write_bytes(zlib.compress(data,9))
                manifest[name_out]=dict(source='controls/'+source.name,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=112,height=72,filter='same cap sampling; image-created relief; protected original print/alpha',generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        # One generic steel lighting field also treats the ten retained housings.
        if theme=='ORBITAL':
            data=struct.pack('<8064I',*[0xff000000|(g<<16)|(g<<8)|g for g in maps[0]])
            name='orbital-press-gain.argb.z';(output/name).write_bytes(zlib.compress(data,9))
            manifest[name]=dict(source='controls/'+source.name,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=112,height=72)
    return manifest
