# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the CPU model worker and ONNX Runtime from pinned source inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
FLAGS=['--config','Release','--update','--build','--build_shared_lib','--skip_tests',
       '--skip_submodule_sync','--disable_ml_ops','--disable_rtti','--compile_no_warning_as_error',
       '--allow_running_as_root',
       '--cmake_extra_defines','onnxruntime_BUILD_UNIT_TESTS=OFF']


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda:stream.read(1024*1024),b''):h.update(data)
    return h.hexdigest()


def download(spec,path):
    if path.exists() and digest(path)==spec['sha256']:return path
    temporary=path.with_suffix(path.suffix+'.partial')
    try:
        with urllib.request.urlopen(spec['url'],timeout=60) as source,temporary.open('wb') as target:shutil.copyfileobj(source,target)
        if digest(temporary)!=spec['sha256']:raise ValueError('Model build input checksum mismatch: '+path.name)
        temporary.replace(path)
    finally:temporary.unlink(missing_ok=True)
    return path


def select(name,spec,downloads):
    prefix={'beat_this':'CUTGLASS_BEAT','checkpoint':'CUTGLASS_BEAT_CHECKPOINT','onnxruntime':'CUTGLASS_TEMPO_ORT'}[name]
    archive=os.environ.get(prefix+'_SOURCE' if name!='checkpoint' else prefix)
    revision=os.environ.get(prefix+'_REF') if name!='checkpoint' else None
    checksum=os.environ.get(prefix+'_SHA256')
    if archive or revision:
        if not checksum:raise ValueError(prefix+' override requires its SHA256')
        spec=dict(spec,sha256=checksum)
        if archive:
            path=Path(archive).resolve()
            if digest(path)!=checksum:raise ValueError('Input override checksum mismatch: '+name)
            spec=dict(spec,url=None)
            if name=='checkpoint':spec['name']='user-supplied compatible small model'
            else:spec['revision']='user-supplied'
            return path,spec
        repository='CPJKU/beat_this' if name=='beat_this' else 'microsoft/onnxruntime'
        spec.update(revision=revision,url=f'https://codeload.github.com/{repository}/tar.gz/{revision}')
    suffix='.ckpt' if name=='checkpoint' else '.tar.gz'
    return download(spec,downloads/(name+'-'+spec['sha256'][:16]+suffix)),spec


def unpack(archive,destination,checksum):
    marker=destination/'.source-sha256'
    if marker.is_file() and marker.read_text()==checksum:
        trees=[p for p in destination.iterdir() if p.is_dir()]
        if len(trees)==1:return trees[0]
    if destination.exists():shutil.rmtree(destination)
    destination.mkdir(parents=True)
    with tarfile.open(archive) as tar:
        entries=tar.getmembers()
        for entry in entries:
            path=Path(entry.name)
            if path.is_absolute() or '..' in path.parts or not(entry.isfile() or entry.isdir()):raise ValueError('Unsafe model source archive')
        tar.extractall(destination)
    trees=[p for p in destination.iterdir() if p.is_dir()]
    if len(trees)!=1:raise ValueError('Expected one model source tree')
    marker.write_text(checksum);return trees[0]


def build(output,work):
    if platform.system()!='Linux' or platform.machine() not in ('aarch64','arm64'):raise RuntimeError('Use the native Debian 12 ARM64 builder')
    release=dict(line.split('=',1) for line in Path('/etc/os-release').read_text().splitlines() if '=' in line)
    if release.get('ID','').strip('"')!='debian' or release.get('VERSION_ID','').strip('"')!='12':raise RuntimeError('Use the native Debian 12 ARM64 builder')
    if Path('/home/gr2/ursengine').exists() or Path('/usr/local/libexec/gr2-boot-hook.py').exists():raise RuntimeError('Build only in a dedicated builder')
    output.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    downloads=work/'downloads';downloads.mkdir(exist_ok=True)
    specifications=json.loads((ROOT/'tools/tempo-model-source.json').read_text());inputs={};paths={}
    for name,spec in specifications.items():paths[name],inputs[name]=select(name,spec,downloads)
    beat=unpack(paths['beat_this'],work/'beat-source',inputs['beat_this']['sha256'])
    ort=unpack(paths['onnxruntime'],work/'ort-source',inputs['onnxruntime']['sha256'])
    environment=work/'builder-env';python=environment/'bin/python';cmake=environment/'bin/cmake'
    if not python.is_file():subprocess.run(['python3','-m','venv',str(environment)],check=True)
    requirements=ROOT/'tools/tempo-model-requirements.txt';locked=environment/'.requirements-sha256'
    if not locked.is_file() or locked.read_text()!=digest(requirements):
        subprocess.run([str(python),'-m','pip','install','--index-url','https://pypi.org/simple','-r',str(requirements)],check=True)
        locked.write_text(digest(requirements))
    ort_build=work/'ort-build'
    jobs=str(max(1,min(3,os.cpu_count() or 1)))
    subprocess.run([str(python),str(ort/'tools/ci_build/build.py'),'--build_dir',str(ort_build),'--parallel',jobs,
                    '--cmake_path',str(cmake),*FLAGS],check=True)
    libraries=list((ort_build/'Release').glob('libonnxruntime.so.*'))
    libraries=[p for p in libraries if p.is_file() and not p.is_symlink()]
    if len(libraries)!=1:raise ValueError('Expected one source-built ONNX Runtime library')
    shutil.copy2(libraries[0],output/'libonnxruntime.so.1')
    model=work/'tempo-model.onnx';model_key=work/'model-cache.json'
    key=dict(beat=inputs['beat_this']['sha256'],checkpoint=inputs['checkpoint']['sha256'],
             converter=digest(ROOT/'tools/export-tempo-model.py'),requirements=digest(requirements))
    cached=json.loads(model_key.read_text()) if model_key.is_file() else {}
    if not model.is_file() or cached.get('key')!=key or cached.get('sha256')!=digest(model):
        subprocess.run([str(python),str(ROOT/'tools/export-tempo-model.py'),str(beat),str(paths['checkpoint']),str(model)],check=True)
        model_key.write_text(json.dumps(dict(key=key,sha256=digest(model)),sort_keys=True))
    shutil.copy2(model,output/'tempo-model.onnx')
    executable=output/'tempo-model'
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror','-ffile-prefix-map='+str(ROOT)+'=.',
                    '-I'+str(ort/'include/onnxruntime/core/session'),str(ROOT/'app/tempo_model.cpp'),
                    str(output/'libonnxruntime.so.1'),'-Wl,-rpath,$ORIGIN','-o',str(executable)],check=True)
    executable.chmod(0o755)
    licenses=output/'model-licenses';licenses.mkdir(exist_ok=True)
    shutil.copy2(beat/'LICENSE',licenses/'BeatThis-MIT.txt')
    shutil.copy2(ort/'LICENSE',licenses/'ONNXRuntime-MIT.txt')
    shutil.copy2(ort/'ThirdPartyNotices.txt',licenses/'ONNXRuntime-ThirdPartyNotices.txt')
    packages=subprocess.check_output([str(python),'-m','pip','freeze','--all'],text=True).splitlines()
    provenance=dict(format=1,model='Beat This! '+inputs['checkpoint']['name'],inputs=inputs,onnx_sha256=digest(model),
                    runtime='source-built ONNX Runtime CPU',runtime_sha256=digest(output/'libonnxruntime.so.1'),
                    runtime_version=(ort/'VERSION_NUMBER').read_text().strip(),
                    runtime_flags=FLAGS,converter_packages=packages,
                    dependencies_sha256=digest(ort/'cmake/deps.txt'),
                    compiler=subprocess.check_output(['c++','--version'],text=True),
                    pretrained_parameters=True,training_reproduced=False)
    (output/'tempo-model-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--work',type=Path,required=True)
    args=parser.parse_args();build(args.output.resolve(),args.work.resolve())
