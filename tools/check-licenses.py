# SPDX-License-Identifier: MIT
"""Verify declared application/component license boundaries before packaging."""
import argparse
import hashlib
import json
from pathlib import Path

REF='LicenseRef-Cutglass-Careware-Source-Available-1.0'

def check(root):
    info=json.loads((root/'licensing.json').read_text())
    if info.get('format')!=1 or info.get('primary_license')!=REF or info.get('previous_grants_preserved') is not True:raise ValueError('Invalid license boundary manifest')
    if len(info.get('previous_revision',''))!=40:raise ValueError('Missing prior-grant transition revision')
    for name in info['covered_files']:
        path=Path(name)
        if path.is_absolute() or '..' in path.parts or not (root/path).is_file():raise ValueError('Invalid covered source path: '+name)
        if path.suffix in ('.py','.c','.cpp','.h') and 'SPDX-License-Identifier: '+REF not in (root/path).read_text()[:1000]:raise ValueError('Covered source lacks its license marker: '+name)
    for name,want in info['external_mit_files'].items():
        data=(root/name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=want or b'SPDX-License-Identifier: MIT' not in data[:1000]:raise ValueError('Independent MIT module changed/relicensed: '+name)
    covered=set(info['covered_files'])
    for p in (root/'app').rglob('*'):
        if p.suffix in ('.py','.c','.cpp','.h') and p.is_file():
            if REF in p.read_text()[:1000] and p.relative_to(root).as_posix() not in covered:raise ValueError('Unlisted original application source')
    for name in info['independent_gpl_tools']:
        if 'SPDX-License-Identifier: GPL-3.0-or-later' not in (root/name).read_text()[:1000]:raise ValueError('Independent GPL tool lost its marker: '+name)
    for name,want in info['retained_license_hashes'].items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=want:raise ValueError('Third-party license text changed: '+name)
    for name in ('LICENSE','LICENSING.md','NOTICES.md',info['license_file']):
        if not (root/name).is_file():raise ValueError('Missing licensing document')
    print(f"PASS: {len(covered)} original source/art files, unchanged external MIT modules and separate GPL tools/license texts.")

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]);check(parser.parse_args().source.resolve())
