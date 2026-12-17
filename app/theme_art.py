# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded, startup-only artwork loading; no drawing or audio dependencies."""
import ctypes as C
import os
from pathlib import Path
import sys
import zlib

PHOTO_THEMES=('TECHNO',)
ART_THEMES=('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL','ARCADE','SUGAR','8BIT')
# Chassis print, cap print, light track ticks, native cap treatment.
ART_STYLES={
 'DUB':((244,229,190),(48,41,28),False,0),
 'BAUHAUS':((22,26,29),(248,242,219),True,1),
 'RISOGRAPH':((30,46,87),(30,46,87),True,2),
 'ORBITAL':((229,222,204),(40,48,47),False,3),
 'INDUSTRIAL':((233,225,199),(237,226,194),False,4),
 'ARCADE':((217,244,227),(18,35,32),False,5),
 'SUGAR':((102,27,59),(102,27,59),False,6),
 '8BIT':((21,25,39),(255,237,210),True,7),
}
SKIN_SIZE=(1024,600)
LABEL_SIZE=(216,216)
REFERENCE_MATERIAL_SIZE=352
LIGHTING_SIZE=496
LIGHTING_HEIGHT=992
LIGHTING_BYTES=LIGHTING_SIZE*LIGHTING_HEIGHT*4
LIGHTING_SLOTS={'RISOGRAPH/1':0,'RISOGRAPH/2':1,'ORBITAL/1':2,'ORBITAL/2':3,'SUGAR/1':4,'SUGAR/2':5,'8BIT/1':6,'8BIT/2':7}
REFERENCE_MATERIAL_BYTES=len(ART_THEMES)*2*3*REFERENCE_MATERIAL_SIZE**2*4
PRESSED_CONTROL_BYTES=0  # Cap states occupy the unused chassis texture hole.
CONTROL_SIZES={'press-gain':(112,72),'fwd':(112,72),'rev':(112,72),'fwd-down':(112,72),'rev-down':(112,72),'thumb':(128,64)}
EXTRA_TEXTURE_BYTES=(len(ART_THEMES)*(2*1024*600+2*216*216)+len(ART_THEMES)*2*128*64)*4

def load(theme,part):
    base=part.removesuffix('-b')
    if theme not in ART_THEMES+PHOTO_THEMES or part not in ('skin','skin-b','a','b','material','material-b','lighting') and base not in CONTROL_SIZES:raise ValueError('Unknown theme artwork')
    width,height=(LIGHTING_SIZE,LIGHTING_HEIGHT) if part=='lighting' else (REFERENCE_MATERIAL_SIZE*3,REFERENCE_MATERIAL_SIZE) if part.startswith('material') else SKIN_SIZE if part.startswith('skin') else CONTROL_SIZES[base] if base in CONTROL_SIZES else LABEL_SIZE
    root=Path(os.environ.get('CUTGLASS_THEME_ART_PATH') or Path(__file__).with_name('theme-art'))
    path=root/(theme.lower()+'-'+part+'.argb.z')
    decoder=zlib.decompressobj()
    raw=decoder.decompress(path.read_bytes(),width*height*4+1)
    if len(raw)!=width*height*4 or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError('Invalid cached theme artwork: '+path.name)
    pixels=(C.c_uint32*(width*height)).from_buffer_copy(raw)
    if sys.byteorder!='little':
        import array
        values=array.array('I',raw);values.byteswap();pixels=(C.c_uint32*len(values))(*values)
    return pixels
