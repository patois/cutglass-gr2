# SPDX-License-Identifier: MIT
"""Share SUGAR's right-reference hardware column on one paired housing layout."""
import hashlib
from pathlib import Path
import struct
import zlib


def prepare(output,manifest,records):
    template=output/'sugar-skin-b.argb.z';target=output/'sugar-skin.argb.z'
    right=list(struct.unpack('<614400I',zlib.decompress(template.read_bytes())))
    left=list(struct.unpack('<614400I',zlib.decompress(target.read_bytes())))
    assert records[0]['box']==records[1]['box']
    bx,by,bw,bh=records[0]['box'];region=(174.,-95.,76.,235.)
    x0=max(0,int((region[0]-bx)*1024/bw));x1=min(1024,int((region[0]+region[2]-bx)*1024/bw)+1)
    y0=max(0,int((region[1]-by)*600/bh));y1=min(600,int((region[1]+region[3]-by)*600/bh)+1)
    for y in range(y0,y1):
        wy=by+(y+.5)*bh/600
        for x in range(x0,x1):
            wx=bx+(x+.5)*bw/1024;old=left[y*1024+x];new=right[y*1024+x]
            # Hardware/print is exact; blend only its quiet enamel boundary.
            fade=max(0,min(1,(wx-region[0])/2,(region[0]+region[2]-wx)/2,
                           (wy-region[1])/2,(region[1]+region[3]-wy)/2))
            rgb=[round(((old>>s)&255)*(1-fade)+((new>>s)&255)*fade) for s in (16,8,0)]
            left[y*1024+x]=0xff000000|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2]
    data=struct.pack('<614400I',*left);target.write_bytes(zlib.compress(data,9))
    root=Path(__file__).resolve().parents[1]
    underlay=root/'app/theme_art/reference/sugar-case-underlay-v2.png'
    for name in ('sugar-skin.argb.z','sugar-skin-b.argb.z'):
        manifest[name]['underlay']=dict(source='reference/'+underlay.name,sha256=hashlib.sha256(underlay.read_bytes()).hexdigest())
    manifest[target.name].update(pixel_sha256=hashlib.sha256(data).hexdigest(),
        shared_control_column_world=region,layout_generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
