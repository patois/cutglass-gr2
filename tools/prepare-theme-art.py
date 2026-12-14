# SPDX-License-Identifier: MIT
"""Prepare original PNG asset boards into bounded startup caches, without Pillow."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

ROOT=Path(__file__).resolve().parents[1]
THEMES=('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL','ARCADE')

def png(path):
    data=path.read_bytes()
    if data[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Expected PNG artwork')
    offset=8;compressed=bytearray();shape=None
    while offset<len(data):
        size=struct.unpack_from('>I',data,offset)[0];kind=data[offset+4:offset+8];payload=data[offset+8:offset+8+size]
        if len(payload)!=size or offset+12+size>len(data):raise ValueError('Truncated PNG')
        if zlib.crc32(kind+payload)&0xffffffff!=struct.unpack_from('>I',data,offset+8+size)[0]:raise ValueError('PNG checksum mismatch')
        if kind==b'IHDR':shape=struct.unpack('>IIBBBBB',payload)
        elif kind==b'IDAT':compressed.extend(payload)
        elif kind==b'IEND':break
        offset+=size+12
    if not shape:raise ValueError('Missing PNG header')
    width,height,bits,color,compression,filtering,interlace=shape
    if not 1<=width<=4096 or not 1<=height<=4096 or bits!=8 or color not in (2,6) or compression or filtering or interlace:raise ValueError('Artwork requires non-interlaced RGB/RGBA8 PNG')
    channels=3 if color==2 else 4;stride=width*channels
    decoder=zlib.decompressobj();raw=decoder.decompress(compressed,(stride+1)*height+1)
    if len(raw)!=(stride+1)*height or not decoder.eof:raise ValueError('Invalid PNG payload')
    rgba=bytearray(width*height*4);prior=bytearray(stride)
    for y in range(height):
        mode=raw[y*(stride+1)];row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        if mode>4:raise ValueError('Unknown PNG filter')
        for x in range(stride):
            left=row[x-channels] if x>=channels else 0;above=prior[x];corner=prior[x-channels] if x>=channels else 0
            if mode==1:predict=left
            elif mode==2:predict=above
            elif mode==3:predict=(left+above)//2
            elif mode==4:
                p=left+above-corner;dist=(abs(p-left),abs(p-above),abs(p-corner));predict=(left,above,corner)[dist.index(min(dist))]
            else:predict=0
            row[x]=(row[x]+predict)&255
        if channels==4:rgba[y*width*4:(y+1)*width*4]=row
        else:
            for x in range(width):rgba[(y*width+x)*4:(y*width+x+1)*4]=row[x*3:x*3+3]+b'\xff'
        prior=row
    return width,height,rgba

CONTROL_PARTS=(('fwd',124,90),('rev',124,90),('lamp',96,96),('thumb',144,88),('rail',80,240))

def prepare(output):
    output.mkdir(parents=True,exist_ok=True);manifest={}
    with tempfile.TemporaryDirectory(prefix='cutglass-theme-art-') as td:
        temp=Path(td);helper=temp/'prepare'
        subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(ROOT/'tools/prepare-theme-art.c'),'-o',str(helper),'-lm'],check=True)
        def asset(path,theme,parts,split=None):
            width,height,rgba=png(path)
            raw=temp/'source.rgba';raw.write_bytes(rgba);del rgba
            for part,name,w,h,mask in parts:
                target=temp/'output.argb'
                subprocess.run([str(helper),str(raw),str(width),str(height),str(part),str(w),str(h),str(mask),str(target),str(int(theme=='ARCADE')),str(split or width*2//3)],check=True)
                data=target.read_bytes();assert len(data)==w*h*4
                name=theme.lower()+'-'+name+'.argb.z';(output/name).write_bytes(zlib.compress(data,9))
                manifest[name]=dict(source=str(path.relative_to(ROOT/'app/theme_art')),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=w,height=h,filter='nearest' if theme=='ARCADE' else 'bilinear',aspect='contain' if part>=4 else 'native chassis' if part==3 else 'square sleeve')
        for theme in THEMES:
            path=ROOT/'app/theme_art'/f'{theme.lower()}.png'
            width,height=struct.unpack_from('>II',path.read_bytes(),16)
            split=round(width*1052/1536) if theme=='ARCADE' else round(width*1056/1536) if theme=='RISOGRAPH' else width*2//3
            asset(path,theme,[(1,'a',216,216,1),(2,'b',216,216,1)],split)
            for side,name in (('left','skin'),('right','skin-b')):
                path=ROOT/'app/theme_art/decks'/f'{theme.lower()}-{side}.png'
                width,height=struct.unpack_from('>II',path.read_bytes(),16)
                if abs(width/height/(453/360)-1)>.005:raise ValueError('Chassis artwork must be composed at native 453:360 proportions: '+path.name)
                asset(path,theme,[(3,name,1024,600,0)])
            path=ROOT/'app/theme_art/controls'/f'{theme.lower()}-controls.png'
            asset(path,theme,[(i+4,name,w,h,0) for i,(name,w,h) in enumerate(CONTROL_PARTS)])
            if theme=='ARCADE':
                path=ROOT/'app/theme_art/controls/arcade-right-controls.png'
                asset(path,theme,[(i+4,name+'-b',w,h,0) for i,(name,w,h) in enumerate(CONTROL_PARTS)])
    (output/'provenance.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Prepared 12 independent native-aspect chassis, 12 sleeves and 7 control sets')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    prepare(parser.parse_args().output)
