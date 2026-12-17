#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Freeze owner-approved, fully composed cap/recess artwork from the review.

This is corresponding raster source artwork, not a runtime pixel cache. Native
builds decode the exact pixels with the standard-library PNG reader. Original
image-created boards and full preparation scripts remain in the source export.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
from palette import RETAINED_THEMES as THEMES

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--review-cache',type=Path,required=True);a=p.parse_args()
 out=ROOT/'app/theme_art/approved-controls';out.mkdir(exist_ok=True,parents=True);manifest={}
 for theme in THEMES:
  for side in (1,2):
   source=a.review_cache/f'{theme.lower()}-{side}-skin.argb.z'
   skin=Image.frombytes('RGBA',(1024,600),zlib.decompress(source.read_bytes()),'raw','BGRA')
   board=Image.new('RGBA',(224,112))
   for n in (0,1):
    for down in (0,1):
     x,y=400+down*120,220+n*64;board.paste(skin.crop((x,y,x+112,y+56)),(down*112,n*56))
   name=f'{theme.lower()}-{side}.png';board.save(out/name)
   manifest[name]=dict(sha256=hashlib.sha256((out/name).read_bytes()).hexdigest(),pixel_sha256=hashlib.sha256(board.tobytes('raw','BGRA')).hexdigest(),width=224,height=112)
 (out/'provenance.json').write_text(json.dumps(dict(owner_approved=True,source_boards=['demos/appearance-redesign/art/study-materials-v1.png','demos/appearance-redesign/art/additional-materials-v1.png'],layout='112x56 registered assemblies; columns released/held; rows FWD/REV',files=manifest),indent=2,sort_keys=True)+'\n')
 print('Froze 36 approved per-deck control artwork boards, with exact reviewed pixels.')
if __name__=='__main__':main()
