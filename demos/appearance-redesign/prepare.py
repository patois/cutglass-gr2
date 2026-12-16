#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline preparation for the isolated material/control renderer candidate."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys
import zlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'))
from palette import THEMES
from labels import PRESSINGS
from theme_art import ART_THEMES
from vinyl_colors import VINYL_COLORS
from display import glyph_rectangles


def pixels(path,size):
    return Image.frombytes('RGBA',size,zlib.decompress(path.read_bytes()),'raw','BGRA')


def remove_ink(image,light=False,sugar=False):
    """Repair generated glyphs only; the complete generated relief is retained.

    This is artwork preparation, never a runtime mask or pressed-state shader.
    Fixed typography is subsequently stamped identically into both full faces.
    """
    a=np.asarray(image.convert('RGB')).astype(float).copy();h,w=a.shape[:2]
    yy,xx=np.mgrid[:h,:w]
    interior=(xx>w*.23)&(xx<w*.77)&(yy>h*.17)&(yy<h*.83)
    ink=a.mean(2)>160 if light else a.mean(2)<(115 if sugar else 95)
    mask=ink&interior
    for _ in range(2):
        mask=mask|np.roll(mask,1,0)|np.roll(mask,-1,0)|np.roll(mask,1,1)|np.roll(mask,-1,1)
    known=~mask
    for _ in range(150):
        if known.all():break
        total=np.zeros_like(a);weight=np.zeros((h,w))
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ok=np.roll(known,(dy,dx),(0,1));total+=np.roll(a,(dy,dx),(0,1))*ok[:,:,None];weight+=ok
        fill=~known&(weight>0)
        a[fill]=total[fill]/weight[fill,None];known|=fill
    if not known.all():raise ValueError('Unfilled glyph repair')
    return Image.fromarray(np.uint8(a)).convert('RGBA')


def lettering(image,text,material,fontdir,pixel=False):
    im=image.copy();w,h=im.size
    ink=(101,27,46) if material=='SUGAR' else (239,228,203) if material in ('NOIR','INDUSTRIAL','8BIT','BAUHAUS-RED','BAUHAUS-BLUE') else (24,30,30)
    sub='x1.0' if material in ('RISOGRAPH','ORBITAL') else 'K.U.' if material=='DUB' else 'KILL' if material.startswith('BAUHAUS-') else 'x2' if material=='INDUSTRIAL' else '' if material in ('SUGAR','ARCADE-A','ARCADE-B','8BIT') else 'HOLD'
    if pixel:
        draw=ImageDraw.Draw(im);scale=11
        left=(w-(len(text)*6-1)*scale)//2;top=(h-7*scale)//2
        for i,ch in enumerate(text):
            for x,y in glyph_rectangles(ch,scale):draw.rectangle((left+i*6*scale+x,top+y,left+i*6*scale+x+scale-1,top+y+scale-1),fill=ink)
    else:
        font=fontdir/('LiberationSerif-Bold.ttf' if material=='SUGAR' else 'LiberationSans-Bold.ttf')
        draw=ImageDraw.Draw(im)
        main=ImageFont.truetype(str(font),round(h*(.37 if sub else .42)))
        draw.text((w/2,h*(.36 if sub else .50)),text,font=main,fill=ink,anchor='mm',stroke_width=0)
        if material=='INDUSTRIAL':draw.rounded_rectangle((w*.43,h*.79,w*.57,h*.83),radius=1,fill=(229,136,51))
        if sub:draw.text((w/2,h*.67),sub,font=ImageFont.truetype(str(fontdir/'LiberationSans-Bold.ttf'),round(h*.18)),fill=ink,anchor='mm')
    return im


def make_controls(out,fontdir):
    art=Path(__file__).with_name('art');atlas=Image.open(art/'study-materials-v1.png')
    # Deliberate complete assembly bounds, including the shallow recess and
    # shadow. Both states share an identical output footprint, never alpha-fit.
    first={
      'SUGAR':((325,118,590,252),(1062,118,1327,252)),
      'RISOGRAPH':((326,345,590,486),(1063,345,1327,486)),
      'ORBITAL':((326,578,590,718),(1063,578,1327,718)),
      'SILVER':((326,809,590,949),(1063,809,1327,949)),
    }
    pairs={k:[atlas.crop(box) for box in boxes] for k,boxes in first.items()}
    atlas=Image.open(art/'additional-materials-v1.png')
    ys=((24,171),(188,337),(354,502),(519,666),(675,812),(822,943),(950,1078),(1091,1234))
    for key,(top,bottom) in zip(('NOIR','DUB','BAUHAUS-RED','BAUHAUS-BLUE','INDUSTRIAL','ARCADE-A','ARCADE-B','8BIT'),ys):
        pairs[key]=[atlas.crop((left,top,left+450,bottom)) for left in (118,689)]
    sizes={};materials={}
    for key,pair in pairs.items():
        pixel=key.startswith('ARCADE') or key=='8BIT'
        size=(448,192)
        sizes[key]=size
        for down,image in enumerate(pair):
            image=remove_ink(image,light=key in ('NOIR','INDUSTRIAL','8BIT','BAUHAUS-RED','BAUHAUS-BLUE'),sugar=key=='SUGAR')
            # Keep source recess edges; replace only the external gray field by
            # transparency. Flood from the crop edges, never through the face.
            a=np.asarray(image).copy();h,w=a.shape[:2]
            # Complete material/recess coverage is retained. A registered outer
            # silhouette removes the surrounding sheet, never darkens the face.
            # Color-threshold flood fills would punch holes in graphite metal.
            matte=Image.new('L',(w*4,h*4),0);draw=ImageDraw.Draw(matte)
            if pixel:
                outline=((.06,.02),(.94,.02),(.94,.08),(.98,.08),(.98,.18),(1,.18),(1,.82),(.98,.82),(.98,.92),(.94,.92),(.94,.98),(.06,.98),(.06,.92),(.02,.92),(.02,.82),(0,.82),(0,.18),(.02,.18),(.02,.08),(.06,.08))
                draw.polygon([(round(x*w*4),round(y*h*4)) for x,y in outline],fill=255)
            else:
                draw.rounded_rectangle((6*4,3*4,(w-7)*4,(h-3)*4),radius=(13 if key in ('SUGAR','RISOGRAPH') else 10)*4,fill=255)
            a[:,:,3]=np.asarray(matte.resize((w,h),Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS))
            if key not in first:
                # Remove only the connected, nearly uniform sheet gray. Unlike
                # a broad luminance predicate, this cannot eat a graphite face.
                corner=np.median(a[[0,0,h-1,h-1],[0,w-1,0,w-1],:3],axis=0)
                gray=(np.max(np.abs(a[:,:,:3].astype(float)-corner),axis=2)<11)&(np.ptp(a[:,:,:3].astype(float),axis=2)<9)
                seen=np.zeros((h,w),bool);stack=[(x,y) for x in range(w) for y in (0,h-1)]+[(x,y) for y in range(h) for x in (0,w-1)]
                while stack:
                    x,y=stack.pop()
                    if not 0<=x<w or not 0<=y<h or seen[y,x] or not gray[y,x]:continue
                    seen[y,x]=True;stack.extend(((x-1,y),(x+1,y),(x,y-1),(x,y+1)))
                a[seen,3]=0
            image=Image.fromarray(a).resize(size,Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS)
            # All pixel surfaces are sampled on one common logical grid.
            if pixel:image=image.resize((112,38),Image.Resampling.NEAREST).resize(size,Image.Resampling.NEAREST)
            for text in ('FWD','REV'):
                result=lettering(image,text,key,fontdir,pixel)
                result.save(out/f'{key.lower()}-{text.lower()}-{down}.png')
                materials[key]=dict(size=size,source='art/'+('study-materials-v1.png' if key in first else 'additional-materials-v1.png'))
    (out/'controls.json').write_text(json.dumps(materials,indent=2)+'\n')


def make_vinyl(out,cache,lib):
    n=352;yy,xx=np.mgrid[:n,:n];x=(xx+.5)*2.08/n-1.04;y=(yy+.5)*2.08/n-1.04;r=np.hypot(x,y);angle=np.arctan2(y,x)
    base=(C.c_uint32*(512*512*2))();fn=lib.deck_print_material;fn.argtypes=[C.c_void_p,C.c_int];fn.restype=C.c_int
    assert fn(base,512)
    platter=Image.frombytes('RGBA',(1024,512),C.string_at(base,C.sizeof(base)),'raw','BGRA').crop((0,0,512,512)).resize((n,n),Image.Resampling.LANCZOS)
    manifest={}
    for ti,theme in enumerate(THEMES):
        for deck in (0,1):
            pixel=theme in ('ARCADE','8BIT');seed=ti*47+deck*317
            rng=np.random.default_rng(seed)
            grain=rng.normal(0,1.1,(n,n))
            if pixel:
                gx=np.floor(x*124);gy=np.floor(y*124);r0=np.hypot(gx/124,gy/124)
                groove=np.where((r0*126)%1<.16,-5,1)+np.where((r0*19)%1<.23,-9,1)
                grain=((gx.astype(np.int64)*73856093)^(gy.astype(np.int64)*19349663)^seed)%7-3
            else:
                groove=2.3*np.cos(r*n*2.7)+1.2*np.sin(r*n*1.1)
                groove-=sum(5*np.exp(-((r-p)/.004)**2) for p in (.48,.61,.77,.91))
                # Small sparse scuffs are albedo, fixed in record coordinates;
                # there is deliberately no low-frequency angular term.
                grain-=np.maximum(0,np.cos(angle*71+np.sin(r*83)*.6)-.998)*450
            structure=np.asarray(groove+grain,dtype=float)
            material=PRESSINGS[theme][3][deck]
            if theme in ART_THEMES:
                src=np.asarray(pixels(cache/f'{theme.lower()}-material{"-b" if deck else ""}.argb.z',(1056,352)))[:,352:704,:3]
                # Recover chromatic identity from the reference, not its painted
                # angular glare. Retain only subpixel-scale residual variation.
                mask=(r>.48)&(r<.92)
                rgb=np.percentile(src[mask],62,axis=0).astype(float)
                if material=='BLACK':rgb=np.array([139,142,140.])
                else:
                    color=np.array(VINYL_COLORS[material],float)
                    rgb=color.copy()
                source=Image.fromarray(src).convert('RGB')
                from PIL import ImageFilter
                residual=np.asarray(source).astype(float)-np.asarray(source.filter(ImageFilter.GaussianBlur(2.2))).astype(float)
                # A bounded high-pass retains print grain, never broad light.
                structure+=np.clip(residual.mean(2),-4,4)*.3
            else:rgb=np.array(VINYL_COLORS.get(material) or (139,142,140),float)
            if material=='BLACK':rgb=np.array([139,142,140.])
            if theme=='NOIR':rgb=np.array([134,139,145.])
            albedo=np.clip(rgb[None,None,:]+structure[:,:,None],0,255)
            # Black is independently neutral. It is not a desaturated version
            # of the colored pressing and contains no colored glare.
            black=np.repeat((np.clip(47+structure*.65,0,255))[:,:,None],3,axis=2)
            alpha=np.uint8(np.clip((1-r)*n/2.08,0,1)*255)
            for data in (albedo,black):data[r>.985]*=.70
            if material=='BLACK':albedo=black.copy()
            if theme in ART_THEMES:
                platter_for_theme=pixels(cache/f'{theme.lower()}-material{"-b" if deck else ""}.argb.z',(1056,352)).crop((0,0,n,n))
            else:
                original=(C.c_uint32*(512*512*2))()
                fn=lib.deck_record_atlas;fn.argtypes=[C.c_void_p,C.c_int,C.c_double];fn.restype=C.c_int
                assert fn(original,512,150.8)
                platter_for_theme=Image.frombytes('RGBA',(1024,512),C.string_at(original,C.sizeof(original)),'raw','BGRA').crop((0,0,512,512)).resize((n,n),Image.Resampling.LANCZOS)
            if theme not in ART_THEMES:
                # Preserve the calibrated metal rim/spindle, but remove the old
                # painted 12-inch record from the underlying platter entirely.
                # Smaller records must reveal mat, never a second lit pressing.
                plate=np.asarray(platter_for_theme).copy();py,px=np.mgrid[:n,:n]
                pr=np.hypot((px+.5)*360/n-180,(py+.5)*360/n-180)
                mat=(pr>=3.6)&(pr<=153)
                value=19+np.where((pr%.9)<.2,5,0)
                for channel,offset in enumerate((0,1,0)):plate[:,:,channel][mat]=np.uint8(value[mat]+offset)
                platter_for_theme=Image.fromarray(plate)
            atlas=Image.new('RGBA',(n*3,n));atlas.paste(platter_for_theme,(0,0))
            for slot,data in enumerate((albedo,black),1):
                a=np.concatenate((np.uint8(data),alpha[:,:,None]),2);atlas.paste(Image.fromarray(a),(slot*n,0))
            atlas.save(out/f'{theme.lower()}-{deck+1}-material.png')
            manifest[f'{theme}/{deck+1}']=dict(pressing=material,seed=seed,albedo_color=list(map(float,rgb)),baked_directional_glare=False)
    (out/'materials.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True);parser.add_argument('--fonts',type=Path,required=True);parser.add_argument('--library',type=Path,required=True)
    a=parser.parse_args();a.output.mkdir(exist_ok=True,parents=True)
    make_controls(a.output,a.fonts);make_vinyl(a.output,a.cache,C.CDLL(str(a.library.resolve())))
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    (a.output/'provenance.json').write_text(json.dumps(sources,indent=2)+'\n')
    print('Prepared 36 neutral/moving pressings, independent black vinyl and 12 complete cap materials.')
if __name__=='__main__':main()
