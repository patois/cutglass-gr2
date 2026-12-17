#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Freeze the approved second study's exact separated source pixels, offline."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
from palette import RETAINED_THEMES as THEMES
source=ROOT/'build/vinyl-lighting-v2/assets';target=ROOT/'app/theme_art/approved-pressings';target.mkdir(parents=True,exist_ok=True)
for theme in THEMES:
 for side in (1,2):
  stem=f'{theme.lower()}-{side}';atlas=Image.open(source/(stem+'-material.png')).convert('RGBA')
  for black in (0,1):
   name=f'{stem}-{black}'
   atlas.crop(((black+1)*352,0,(black+2)*352,352)).save(target/(name+'-albedo.png'))
   (target/(name+'-light.png')).write_bytes((source/(name+'-light.png')).read_bytes())
for theme,name in (('risograph','print'),('8bit','pixel')):
 Image.open(source/f'{theme}-1-material.png').crop((0,0,352,352)).save(target/(name+'-platter.png'))
metadata=json.loads((source/'provenance.json').read_text());metadata.update(owner_approved=True,approval='2026-12-16: second browser lighting study and current GR-2 controls',pixel_sha256={p.name:hashlib.sha256(Image.open(p).convert('RGBA').tobytes()).hexdigest() for p in sorted(target.glob('*.png'))})
(target/'provenance.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
