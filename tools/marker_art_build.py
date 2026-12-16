# SPDX-License-Identifier: MIT
"""Reproducibly crop original cue stickers into a bounded transparent atlas."""
import hashlib
from pathlib import Path
import struct
import zlib

SIZE=(640,256)
TILE=128
# Measured opaque silhouettes in the original five-column image source.
CROPS=((182,125,24,673),(499,125,86,674),(813,119,149,681),
       (1108,375,225,226),(1481,305,164,352))


def prepare(output,decode_png):
    source=Path(__file__).resolve().parents[1]/'app/marker_art/cue-stickers-v1.png'
    width,height,pixels=decode_png(source)
    if (width,height)!=(1774,887):raise ValueError('Unexpected marker source dimensions')
    atlas=bytearray(SIZE[0]*SIZE[1]*4)
    for tile,(left,top,w,h) in enumerate(CROPS):
        # Two transparent pixels on every edge prevent adjacent-style bleed.
        for y in range(2,254):
            sy=top+(y-2+.5)*h/252-.5;y0=max(top,min(top+h-1,int(sy)));y1=min(top+h-1,y0+1);fy=max(0,sy-y0)
            for x in range(2,126):
                sx=left+(x-2+.5)*w/124-.5;x0=max(left,min(left+w-1,int(sx)));x1=min(left+w-1,x0+1);fx=max(0,sx-x0)
                samples=[(pixels[(yy*width+xx)*4:(yy*width+xx)*4+4],weight)
                         for yy,wy in ((y0,1-fy),(y1,fy)) for xx,wx in ((x0,1-fx),(x1,fx)) for weight in (wy*wx,)]
                alpha=sum(p[3]*weight for p,weight in samples)
                if alpha<1:continue
                # Premultiplied filtering avoids pale/black transparent fringes.
                rgb=[round(sum(p[ch]*p[3]*weight for p,weight in samples)/alpha) for ch in range(3)]
                at=(y*SIZE[0]+tile*TILE+x)*4
                struct.pack_into('<I',atlas,at,(round(alpha)<<24)|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2])
    data=bytes(atlas);name='scratch-markers.argb.z';(output/name).write_bytes(zlib.compress(data,9))
    return {name:dict(source='../marker_art/'+source.name,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      pixel_sha256=hashlib.sha256(data).hexdigest(),width=SIZE[0],height=SIZE[1],crops=CROPS,
                      generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),filter='premultiplied bilinear')}
