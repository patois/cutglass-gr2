#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Recompose unchanged approved cap faces over the corrected BAUHAUS chassis."""
import hashlib,json,sys,zlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'app'))
from cap_art import bounds
from theme_layouts import layout
cache=ROOT/'build/lamp-fixed-theme-art';assets=ROOT/'build/appearance-prototype/assets';out=ROOT/'app/theme_art/approved-controls';path=out/'bauhaus-2.png'
skin=Image.frombytes('RGBA',(1024,600),zlib.decompress((cache/'bauhaus-skin-b.argb.z').read_bytes()),'raw','BGRA');board=Image.new('RGBA',(224,112));old=Image.open(path).convert('RGBA');bx,by,bw,bh=layout('BAUHAUS',1)['box']
for n,rect in enumerate(bounds('BAUHAUS',1)):
 x,y,w,h=rect
 for down in (0,1):
  face=Image.open(assets/f'bauhaus-{"blue" if n else "red"}-{"rev" if n else "fwd"}-{down}.png').convert('RGBA').resize((112,56),Image.Resampling.LANCZOS)
  background=skin.crop((round((x-bx)*1024/bw),round((y-by)*600/bh),round((x+w-bx)*1024/bw),round((y+h-by)*600/bh))).resize((112,56))
  previous=old.crop((down*112,n*56,down*112+112,n*56+56));background.alpha_composite(face)
  for yy in range(56):
   for xx in range(112):
    if face.getpixel((xx,yy))[3]==255:assert previous.getpixel((xx,yy))==background.getpixel((xx,yy)),(n,down,xx,yy)
  board.paste(background,(down*112,n*56))
board.save(path);manifest_path=out/'provenance.json';manifest=json.loads(manifest_path.read_text());manifest['files'][path.name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(board.tobytes('raw','BGRA')).hexdigest(),width=224,height=112,chassis_recomposition='Owner-requested raised rule/blue-box boundary; every opaque approved cap/letter pixel verified unchanged')
manifest_path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print('Corrected BAUHAUS deck 2 surround; opaque faces and lettering unchanged')
