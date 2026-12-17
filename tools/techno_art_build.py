# SPDX-License-Identifier: MIT
"""Prepare original TECHNO housing; reuse exact approved hardware and records."""
import hashlib,json,math,struct,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def prepare(output,manifest,decode_png):
    source=ROOT/'app/theme_art/techno/case-v3.png';w,h,rgba=decode_png(source)
    from theme_layouts import layout
    crop=layout('TECHNO')['crop'];left,top,cw,ch=crop
    def sample(x,y):
        x=max(0,min(w-1.001,x));y=max(0,min(h-1.001,y));x0=int(x);y0=int(y);fx=x-x0;fy=y-y0
        return [round(sum(rgba[(yy*w+xx)*4+c]*wx*wy for yy,wy in ((y0,1-fy),(y0+1,fy)) for xx,wx in ((x0,1-fx),(x0+1,fx)))) for c in range(4)]
    data=bytearray(1024*600*4)
    for y in range(600):
        sy=(y+.5)*ch/600-.5
        for x in range(1024):
            sx=(x+.5)*cw/1024-.5;red,green,blue,alpha=sample(left+sx,top+sy)
            # Corresponding source-art extraction only: rounded case silhouette.
            dx=max(26-sx,0,sx-(cw-27));dy=max(26-sy,0,sy-(ch-27))
            alpha=round(alpha*max(0,min(1,26.5-math.hypot(dx,dy))))
            struct.pack_into('<I',data,(y*1024+x)*4,(alpha<<24)|(red<<16)|(green<<8)|blue)
    def save(name,raw,width,height,origin):
        (output/(name+'.argb.z')).write_bytes(zlib.compress(raw,6))
        manifest[name+'.argb.z']=dict(width=width,height=height,pixel_sha256=hashlib.sha256(raw).hexdigest(),source=origin,filter='bilinear',aspect='image-native uniform housing; complete screensaver records')
    for suffix in ('','-b'):save('techno-skin'+suffix,data,1024,600,'techno/case-v3.png')
    for suffix in ('','-b'):
        raw=zlib.decompress((output/'orbital-thumb.argb.z').read_bytes())
        save('techno-thumb'+suffix,raw,128,64,'shared original satin-silver thumb')
    # The full registered approved silver assemblies supply exact released/held
    # faces and lettering; no recolor, synthetic held mask or copied case frame.
    board=zlib.decompress((output/'approved-silver-1.argb.z').read_bytes())
    for n,name in enumerate(('fwd','rev')):
        for down in (0,1):
            pixels=bytearray(112*72*4)
            for row in range(56):
                start=((n*56+row)*224+down*112)*4
                pixels[((row+8)*112)*4:((row+9)*112)*4]=board[start:start+112*4]
            for suffix in ('','-b'):save('techno-'+name+('-down' if down else '')+suffix,pixels,112,72,'approved-controls/silver-1.png')
    # Small source paper previews come from the same selected whole-record board.
    sw,sh,source_rgba=decode_png(ROOT/'app/saver_art/vinyl-designs.png')
    for part,cx in (('a',258),('b',1278)):
        pixels=bytearray(216*216*4);radius=84
        for y in range(216):
            yy=(y+.5-108)/104
            for x in range(216):
                xx=(x+.5-108)/104
                if not .025<=math.hypot(xx,yy)<=1:continue
                sx=round(cx+xx*radius);sy=round(254+yy*radius)
                red,green,blue,alpha=source_rgba[(sy*sw+sx)*4:(sy*sw+sx)*4+4]
                struct.pack_into('<I',pixels,(y*216+x)*4,(alpha<<24)|(red<<16)|(green<<8)|blue)
        save('techno-'+part,pixels,216,216,'../saver_art/vinyl-designs.png')
