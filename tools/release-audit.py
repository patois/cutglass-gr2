#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run local release engineering gates without implying physical acceptance."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import tarfile
import tempfile

import bundle

ROOT=Path(__file__).resolve().parents[1]
OPEN_GATES=('delivered audio/listening and scratch feel', 'physical touch-to-output latency',
            'LIVE USB receiver reliability', 'full-capacity memory and sustained workflow load',
            'owner control/detent and recommended-profile acceptance', 'physical manual walkthrough')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def source_inventory(archive):
    result={}
    for member in archive:
        path=PurePosixPath(member.name)
        if path.is_absolute() or '..' in path.parts or path.parts[0]!='cutglass-gr2':
            raise ValueError('Unsafe source archive path')
        if member.isdir():continue
        if not member.isfile():raise ValueError('Source archive contains a non-regular file')
        name='/'.join(path.parts[1:])
        if name in result:raise ValueError('Duplicate source member')
        if any(p in ('build','dist','__pycache__','.git','data','userdata') for p in path.parts):
            raise ValueError('Generated/private source member: '+name)
        if path.suffix in ('.so','.dylib','.dll','.pyc','.onnx','.ckpt','.pdf'):
            raise ValueError('Generated/binary source member: '+name)
        result[name]=hashlib.sha256(archive.extractfile(member).read()).hexdigest()
    return result


def audit_source(path):
    with tarfile.open(path,'r:*') as archive:actual=source_inventory(archive)
    committed=subprocess.check_output(['git','archive','--format=tar','--prefix=cutglass-gr2/','HEAD'],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(committed)) as archive:expected=source_inventory(archive)
    if actual!=expected:raise ValueError('Source export differs from committed HEAD')
    for required in ('LICENSE','LICENSING.md','BUILDING.md','build.sh','prepare-build.sh','install.py',
                     'Dockerfile','sources.sha256','CONTROLS.md','docs/manual/MANUAL.md',
                     'profiles/starting-point.json','skills/user-manual/SKILL.md'):
        if required not in actual:raise ValueError('Incomplete corresponding source: '+required)
    return dict(sha256=sha(path),files=len(actual),matches_committed_HEAD=True)


def audit_runtime(path):
    manifest=bundle.verify(path)
    with tempfile.TemporaryDirectory(prefix='cutglass-release-') as name:
        root=Path(name);prefix=root/'installed'
        bundle.install(path,prefix)
        data=prefix/'data';data.mkdir(exist_ok=True)
        (data/'geometry.json').write_text('{"release_fixture":true}\n')
        (data/'capture-deck1.wav').write_bytes(b'synthetic saved-data sentinel')
        (prefix/'userdata/home/preferences').write_text('synthetic preference sentinel\n')
        entry=prefix/'gr2-app.json';custom=json.loads(entry.read_text());custom['release_fixture']='keep'
        entry.write_text(json.dumps(custom))
        before={str(p.relative_to(prefix)):sha(p) for base in (data,prefix/'userdata') for p in base.rglob('*') if p.is_file()}
        bundle.install(path,prefix)
        after={str(p.relative_to(prefix)):sha(p) for base in (data,prefix/'userdata') for p in base.rglob('*') if p.is_file()}
        if before!=after or json.loads(entry.read_text()).get('release_fixture')!='keep':
            raise ValueError('Reinstallation changed saved data/custom launcher metadata')
        # Repack the verified actual runtime, omitting only the generated manifest.
        runtime=root/'runtime';runtime.mkdir()
        with tarfile.open(path) as archive:
            for member in archive:
                if member.name=='bundle.json':continue
                target=runtime/member.name;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(archive.extractfile(member).read());target.chmod(member.mode&0o755)
        first=root/'one.tar.gz';second=root/'two.tar.gz'
        bundle.pack(runtime,first);bundle.pack(runtime,second)
        if sha(first)!=sha(second) or bundle.verify(first)['identity']!=manifest['identity']:
            raise ValueError('Runtime packaging is not reproducible')
    mismatches=[name for name,want in manifest['files'].items()
                if (ROOT/'app'/name).is_file() and sha(ROOT/'app'/name)!=want]
    if mismatches:raise ValueError('Runtime differs from current app sources: '+', '.join(mismatches))
    return dict(identity=manifest['identity'],sha256=sha(path),files=len(manifest['files']),
                verified=True,repack_byte_reproducible=True,reinstall_preserves_data=True,
                matching_present_app_sources=True,
                scope='Packaging/reinstallation of supplied bundle; not a fresh native compilation or physical test')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    subprocess.run(['python3',str(ROOT/'tools/check-licenses.py')],check=True)
    for line in (ROOT/'sources.sha256').read_text().splitlines():
        want,name=line.split('  ',1)
        if sha(ROOT/name)!=want:raise ValueError('Source lock mismatch: '+name)
    dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    report=dict(format=1,revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                working_tree_clean=not dirty,source_lock=True,licenses=True,
                release_accepted=False,open_acceptance_gates=list(OPEN_GATES))
    if args.source:
        if dirty:raise ValueError('Commit source before auditing the source export')
        report['source']=audit_source(args.source)
    if args.bundle:report['runtime']=audit_runtime(args.bundle)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__=='__main__':main()
