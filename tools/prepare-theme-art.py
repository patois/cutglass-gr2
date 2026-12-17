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
THEMES=('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL','ARCADE','SUGAR','8BIT')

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

def prepare(output):
    output.mkdir(parents=True,exist_ok=True);manifest={};lights=[]
    with tempfile.TemporaryDirectory(prefix='cutglass-theme-art-') as td:
        temp=Path(td);helper=temp/'prepare'
        subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(ROOT/'tools/prepare-theme-art.c'),'-o',str(helper),'-lm'],check=True)
        def asset(path,theme,parts,split=None):
            width,height,rgba=png(path)
            raw=temp/'source.rgba';raw.write_bytes(rgba);del rgba
            for part,name,w,h,mask in parts:
                target=temp/'output.argb'
                subprocess.run([str(helper),str(raw),str(width),str(height),str(part),str(w),str(h),str(mask),str(target),str(int(theme in ('ARCADE','8BIT'))),str(split or width*2//3)],check=True)
                data=target.read_bytes();assert len(data)==w*h*4
                name=theme.lower()+'-'+name+'.argb.z';(output/name).write_bytes(zlib.compress(data,9))
                manifest[name]=dict(source=str(path.relative_to(ROOT/'app/theme_art')),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=w,height=h,filter='nearest' if theme in ('ARCADE','8BIT') else 'bilinear',aspect='contain' if part>=4 else 'native chassis' if part==3 else 'square sleeve')

        import sys
        sys.path.insert(0,str(ROOT/'app'))
        from theme_layouts import REFERENCE_LAYOUTS
        for theme,pair in REFERENCE_LAYOUTS.items():
            if theme=='TECHNO':continue
            path=ROOT/'app/theme_art/reference'/f'{theme.lower()}.png'
            width,height,rgba=png(path);raw=temp/'reference.rgba';raw.write_bytes(rgba);del rgba
            controls_path=ROOT/'app/theme_art/controls'/f"{theme.lower()}-original-caps-v{3 if theme=='BAUHAUS' else 2}.png"
            controls=None
            if controls_path.exists():
                pw,ph,controls=png(controls_path);control_raw=temp/'controls.rgba';control_raw.write_bytes(controls)

            for index,record in enumerate(pair):
                fallback=ROOT/'app/theme_art/decks'/f"{theme.lower()}-{'right' if index else 'left'}.png"
                if record.get('same_source_underlay'):
                    fw,fh=record['crop'][2:];underlay=path.with_name(record.get('control_underlay',path.name))
                    uw,uh,source_pixels=png(underlay);assert (uw,uh)==(width,height);left,top=record['crop'][:2]
                    underlay_raw=temp/'underlay.rgba';underlay_raw.write_bytes(source_pixels)
                    rgba=bytearray().join(source_pixels[((top+y)*width+left)*4:((top+y)*width+left+fw)*4] for y in range(fh))
                else:fw,fh,rgba=png(fallback)
                fallback_raw=temp/'fallback.rgba';fallback_raw.write_bytes(rgba);del rgba
                side='-b' if index else ''
                cx,cy,radius=record['label_source'];radius*=108/104;label_box=(round(cx-radius),round(cy-radius),round(radius*2),round(radius*2))
                jobs=[(0,'skin'+side,record['crop'],1024,600,0),(1,('b' if index else 'a'),label_box,216,216,1),(2,'thumb'+side,record['thumb_source'],128,64,0),(3,'material'+side,label_box,1056,352,0)]
                if theme in ('RISOGRAPH','ORBITAL','SUGAR','8BIT'):jobs.append((8,'lighting',label_box,248,248,0))
                scale=166/record['outer_radius'];cx,cy=record['center'];buttons=[]
                for n,(x,y,w,h) in enumerate(record['buttons']):
                    box=record.get('button_sources',())[n] if 'button_sources' in record else (round(cx+x/scale),round(cy+y/scale),round(w/scale),round(h/scale));buttons.extend(box)
                    cap_box=pair[1]['button_sources'][n] if theme=='SUGAR' else box
                    for down in (0,1):jobs.append((4+n*2+down,('rev' if n else 'fwd')+('-down' if down else '')+side,cap_box,112,72,0))
                for kind,name,box,w,h,mask in jobs:
                    source_path,source_raw,source_width,source_height=path,raw,width,height
                    if kind==0 and record.get('control_underlay'):
                        source_path,source_raw,source_width,source_height=underlay,underlay_raw,uw,uh
                    if 4<=kind<=7 and controls is not None:
                        col=int(kind>=6);x0=col*pw//2;x1=(col+1)*pw//2;y0=index*ph//2;y1=(index+1)*ph//2
                        occupied=[(x,y) for y in range(y0,y1) for x in range(x0,x1) if controls[(y*pw+x)*4+3]>200]
                        l=min(x for x,y in occupied);rr=max(x for x,y in occupied);t=min(y for x,y in occupied);bb=max(y for x,y in occupied)
                        box=(max(x0,l-3),max(y0,t-3),min(x1,rr+4)-max(x0,l-3),min(y1,bb+4)-max(y0,t-3))
                        source_path,source_raw,source_width,source_height=controls_path,control_raw,pw,ph
                    config=temp/'reference.txt'
                    values=[kind,*box,*record['thumb_source'],*record['slot_source'],*record['overlay'],int(theme in ('DUB','ORBITAL','INDUSTRIAL','ARCADE'))]
                    material_geometry=record.get('material_source_geometry',(*record['center'],record['outer_radius'])) if kind in (3,8) else (*record['center'],record['outer_radius'])
                    config.write_text(' '.join(map(str,values))+' '+str(fallback_raw)+' '+str(fw)+' '+str(fh)+' '+' '.join(map(str,(*material_geometry,*buttons,(-1 if 4<=kind<=7 and controls is not None else THEMES.index(theme)),index,*(record.get('repair_grid') or (0,0,0,0,0,0))))) )
                    target=temp/'output.argb'
                    subprocess.run([str(helper),str(source_raw),str(source_width),str(source_height),'3',str(w),str(h),str(mask),str(target),str(int(theme in ('ARCADE','8BIT'))),str(source_width*2//3),str(config)],check=True)
                    data=target.read_bytes()
                    if kind==8:
                        lights.append((data,str(path.relative_to(ROOT/'app/theme_art')),hashlib.sha256(path.read_bytes()).hexdigest()));continue
                    name=theme.lower()+'-'+name+'.argb.z';(output/name).write_bytes(zlib.compress(data,9))
                    manifest[name]=dict(source=str(source_path.relative_to(ROOT/'app/theme_art')),source_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=w,height=h,filter='nearest' if theme in ('ARCADE','8BIT') else 'bilinear',aspect='reference cap; identical pressed typography' if kind>=4 else 'reference pressing atlas' if kind==3 else 'reference crop; uniform physical scale',crop=box,generator_sha256=hashlib.sha256((ROOT/'tools/prepare-theme-art.c').read_bytes()).hexdigest())
    from sugar_layout_build import prepare as prepare_sugar
    prepare_sugar(output,manifest,REFERENCE_LAYOUTS['SUGAR'])
    packed=bytearray(b'\xff'*(496*992*4))
    assert len(lights)==8, len(lights)
    for slot,(raw,source,digest) in enumerate(lights):
        for y in range(248):
            at=((slot//2*248+y)*496+slot%2*248)*4;packed[at:at+248*4]=raw[y*248*4:(y+1)*248*4]
    name='risograph-lighting.argb.z';(output/name).write_bytes(zlib.compress(packed,9))
    manifest[name]=dict(width=496,height=992,sources=[(source,digest) for raw,source,digest in lights],pixel_sha256=hashlib.sha256(packed).hexdigest(),filter='bilinear',aspect='eight fixed illumination maps')
    from pressed_art_build import prepare as prepare_pressed
    manifest.update(prepare_pressed(output,png,THEMES))
    from marker_art_build import prepare as prepare_markers
    manifest.update(prepare_markers(output,png))
    approved=ROOT/'app/theme_art/approved-controls'
    for path in sorted(approved.glob('*.png')):
        width,height,rgba=png(path)
        if (width,height)!=(224,112):raise ValueError('Approved control dimensions changed')
        data=bytearray(len(rgba));data[0::4]=rgba[2::4];data[1::4]=rgba[1::4];data[2::4]=rgba[0::4];data[3::4]=rgba[3::4]
        name='approved-'+path.stem+'.argb.z';(output/name).write_bytes(zlib.compress(data,9))
        manifest[name]=dict(source='approved-controls/'+path.name,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=224,height=112,aspect='exact approved full assemblies; no resampling')
    for path in sorted((ROOT/'app/theme_art/approved-pressings').glob('*.png')):
        width,height,rgba=png(path)
        expected=(248,248) if path.stem.endswith('-light') else (352,352)
        if (width,height)!=expected:raise ValueError('Approved pressing dimensions changed')
        data=bytearray(len(rgba));data[0::4]=rgba[2::4];data[1::4]=rgba[1::4];data[2::4]=rgba[0::4];data[3::4]=rgba[3::4]
        name='pressing-'+path.stem+'.argb.z';(output/name).write_bytes(zlib.compress(data,9))
        manifest[name]=dict(source='approved-pressings/'+path.name,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(data).hexdigest(),width=width,height=height,aspect='exact approved separated material or illumination')
    from techno_art_build import prepare as prepare_techno
    prepare_techno(output,manifest,png)
    from lamp_layout_build import prepare as prepare_lamps
    prepare_lamps(output,manifest,REFERENCE_LAYOUTS)
    (output/'provenance.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Prepared reference-derived chassis/labels/caps, with per-deck geometry and uniform scale')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    prepare(parser.parse_args().output)
