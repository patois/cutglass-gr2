# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only build-generated graphics; never write caches during performance."""
import ctypes as C
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import zlib

ROOT=Path(__file__).with_name('startup-cache')
MAX_BYTES=96*1024**2

@lru_cache(maxsize=1)
def manifest():
    # Source-only development retains the original generators. Packaged builds
    # require the complete cache, checked by the builder and bundle verifier.
    if not ROOT.exists():return None
    value=json.loads((ROOT/'manifest.json').read_text())
    if value.get('format')!=1 or value.get('byteorder')!=sys.byteorder or sys.byteorder!='little':
        raise ValueError('Incompatible startup graphics cache')
    return value

def load(name,size):
    if type(size) is not int or not 0<size<=MAX_BYTES or Path(name).name!=name:
        raise ValueError('Invalid startup graphics request')
    info=manifest()
    if info is None:return None
    row=info['files'].get(name)
    if not row or row.get('bytes')!=size:raise ValueError('Missing or incompatible startup graphics: '+name)
    path=ROOT/(name+'.bin.z')
    if path.stat().st_size>MAX_BYTES:raise ValueError('Oversized startup graphics: '+name)
    decoder=zlib.decompressobj()
    raw=decoder.decompress(path.read_bytes(),size+1)
    if (len(raw)!=size or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail
            or hashlib.sha256(raw).hexdigest()!=row['sha256']):
        raise ValueError('Invalid startup graphics: '+name)
    return raw

def pixels(name,width,height,generate):
    raw=load(name,width*height*4)
    return generate() if raw is None else (C.c_uint32*(width*height)).from_buffer_copy(raw)
