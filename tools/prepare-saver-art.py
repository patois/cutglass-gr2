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

def circular_records(pixels,size=SIZE):
    """Reconstruct only the groove annulus from the photo's radial average.

    Paper, spindle, circular coverage and original screensaver remain exact.
    Ring colour depends solely on distance from the registered spindle, so a
    painted off-centre/oval groove cannot wobble as the sprite rotates. This
    happens in the builder, never on a display or audio thread.
    """
    if size<32 or len(pixels)!=size*size*3*4:
        raise ValueError('Expected three square ARGB record sprites')
    result=bytearray(pixels);scale=size/2-2;bins=size+1
    for design in range(3):
        sums=[[0.,0.,0.,0.] for _ in range(bins)]
        for y in range(size):
            for x in range(size):
                r=math.hypot(x+.5-size/2,y+.5-size/2)/scale
                if not .36<=r<1:continue
                offset=(y*size*3+design*size+x)*4
                b,g,red,a=pixels[offset:offset+4]
                if a<255:continue
                index=min(bins-1,round(r*size))
                sums[index][0]+=b;sums[index][1]+=g;sums[index][2]+=red;sums[index][3]+=1
        profile=[];last=None
        for row in sums:
            color=[v/row[3] for v in row[:3]] if row[3] else None
            profile.append(color)
            if color is not None:last=color
        if last is None:raise ValueError('Record has no opaque groove annulus')
        # Empty endpoint bins use their nearest populated neighbour.
        for i in range(bins-1,-1,-1):
            if profile[i] is None:profile[i]=last
            else:last=profile[i]
        for y in range(size):
            for x in range(size):
                r=math.hypot(x+.5-size/2,y+.5-size/2)/scale
                if not .36<r<1:continue
                position=r*size;lo=min(bins-2,int(position));fraction=position-lo
                offset=(y*size*3+design*size+x)*4
                # Keep the complete photographed label and blend only outside
                # its edge, before the fully circular groove field begins.
                blend=max(0.,min(1.,(r-.36)/.03));blend=blend*blend*(3-2*blend)
                # Angular averaging removes the photographed off-centre rings
                # and their fine grain together. Restore quiet concentric
                # microgrooves, below the sprite's radial Nyquist limit, so
                # circularisation does not turn the pressing into a flat disc.
                grooves=(1.8*math.sin(math.tau*(r*105+.1*math.sin(r*11)))+
                         .75*math.sin(math.tau*r*79)+.35*math.sin(math.tau*r*47))
                for channel in range(3):
                    value=profile[lo][channel]*(1-fraction)+profile[lo+1][channel]*fraction+grooves
                    value=max(0.,min(255.,value))
                    result[offset+channel]=round(pixels[offset+channel]*(1-blend)+value*blend)
    return result

def shared_vinyl(pixels,size=SIZE):
    """Keep the exact TECHNO groove annulus; replace only its paper core.

    The centre continues the innermost complete circular groove colour so
    transparent or differently sized scheme labels never reveal another label.
    Original full records and the screensaver remain separate exact assets.
    """
    if size<32 or len(pixels)!=size*size*3*4:raise ValueError('Expected three circular record sprites')
    result=bytearray(pixels);scale=size/2-2
    for design in range(3):
        sx=min(size-1,round(size/2+scale*.405-.5));sy=size//2
        start=(sy*size*3+design*size+sx)*4
        colour=pixels[start:start+3]
        for y in range(size):
            for x in range(size):
                radius=math.hypot(x+.5-size/2,y+.5-size/2)/scale
                if radius>=.39:continue
                offset=(y*size*3+design*size+x)*4
                result[offset:offset+3]=bytes((5,4,3)) if radius<.014 else colour
    return result

def neutral_vinyl(pixels,size=SIZE):
    """Normalize the same label-free grooves for palette tinting.

    One achromatic atlas serves every colored pressing. Relative diffuse
    luminance and circular alpha are source-derived; reflection stays separate.
    Black vinyl continues to use its original exact dark texture.
    """
    if size<32 or len(pixels)!=size*size*3*4:raise ValueError('Expected three shared record sprites')
    result=bytearray(len(pixels));scale=size/2-2
    for design in range(3):
        def luminance(offset):
            b,g,red=pixels[offset:offset+3]
            return (54*red+183*g+19*b)/256
        offsets=[(y*size*3+design*size+x)*4 for y in range(size) for x in range(size)]
        peak=max((luminance(i) for i in offsets if pixels[i+3]),default=0)
        if peak<=0:raise ValueError('Record has no diffuse groove field')
        for y in range(size):
            for x in range(size):
                i=(y*size*3+design*size+x)*4;alpha=pixels[i+3]
                radius=math.hypot(x+.5-size/2,y+.5-size/2)/scale
                value=3 if radius<.014 else round(luminance(i)*255/peak) if alpha else 0
                result[i:i+4]=bytes((value,value,value,alpha))
    return result

def prepare(output):
    from studio_light_build import studio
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
    circular=circular_records(pixels)
    shared=shared_vinyl(circular)
    for name,data in (('records',pixels),('reflection',light),('studio',studio(SIZE)),('techno-records',circular),('shared-vinyl',shared),('shared-vinyl-color',neutral_vinyl(shared))):
        (output/(name+'.argb.z')).write_bytes(zlib.compress(data,6))
        files[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    info.update(source_sha256=hashlib.sha256((source/info['source']).read_bytes()).hexdigest(),size=SIZE,files=files,
                techno_grooves='spindle-centred photo radial colour and band-limited microgrooves; exact photo core <=0.36 radius; circular field >=0.39 radius')
    (output/'manifest.json').write_text(json.dumps(info,sort_keys=True,indent=2)+'\n')
    print('Prepared three dedicated diffuse screensaver records and independent reflection.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=Path)
    prepare(parser.parse_args().output)
