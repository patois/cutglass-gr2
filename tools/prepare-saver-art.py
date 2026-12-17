# SPDX-License-Identifier: MIT
"""Prepare selected diffuse record sprites and an independent reflection field."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import zlib

ROOT=Path(__file__).resolve().parents[1]
SIZE=512

def prepare(output):
    source=ROOT/'app/saver_art';info=json.loads((source/'provenance.json').read_text())
    spec=importlib.util.spec_from_file_location('theme_png',ROOT/'tools/prepare-theme-art.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    width,height,rgba=module.png(source/info['source'])
    pixels=bytearray(SIZE*SIZE*3*4);light=bytearray(SIZE*SIZE*4)
    for design,row in enumerate(info['designs']):
        cx,cy=row['center'];radius=row['radius']
        for y in range(SIZE):
            v=(y+.5-SIZE/2)/(SIZE/2-2)
            for x in range(SIZE):
                u=(x+.5-SIZE/2)/(SIZE/2-2);r=math.hypot(u,v)
                if r>=1:continue
                sx=cx+u*radius;sy=cy+v*radius;x0=int(sx);y0=int(sy);fx=sx-x0;fy=sy-y0
                rgb=[round(sum(rgba[(yy*width+xx)*4+c]*wx*wy for yy,wy in ((y0,1-fy),(y0+1,fy)) for xx,wx in ((x0,1-fx),(x0+1,fx)))) for c in range(3)]
                alpha=round(255*min(1,(1-r)*SIZE/2))
                # Remove the tiny printed spindle pixels so its dark aperture
                # stays centered independently of label typography.
                if r<.014:rgb=[3,4,5]
                offset=(y*SIZE*3+design*SIZE+x)*4
                struct.pack_into('<I',pixels,offset,(alpha<<24)|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2])
    # Broad opposed groove-reflection lobes in the stationary light frame.
    # This field excludes paper and lead-out; it rotates independently of albedo.
    for y in range(SIZE):
        for x in range(SIZE):
            u=(x+.5-SIZE/2)/(SIZE/2-2);v=(y+.5-SIZE/2)/(SIZE/2-2);r=math.hypot(u,v)
            if not .36<r<1:continue
            theta=math.atan2(v,u);lobe=abs(math.cos(theta-.78))**18
            edge=min(1,(1-r)*SIZE/2,(r-.36)*32)
            # Quiet annular modulation retains fine groove structure in the light.
            grooves=.91+.09*math.cos(r*950)
            alpha=round(66*lobe*edge*grooves)
            struct.pack_into('<I',light,(y*SIZE+x)*4,(alpha<<24)|0xd1dbe0)
    output.mkdir(parents=True,exist_ok=True)
    files={}
    for name,data in (('records',pixels),('reflection',light)):
        (output/(name+'.argb.z')).write_bytes(zlib.compress(data,6))
        files[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    info.update(source_sha256=hashlib.sha256((source/info['source']).read_bytes()).hexdigest(),size=SIZE,files=files)
    (output/'manifest.json').write_text(json.dumps(info,sort_keys=True,indent=2)+'\n')
    print('Prepared three dedicated diffuse screensaver records and independent reflection.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=Path)
    prepare(parser.parse_args().output)
