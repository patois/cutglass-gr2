# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the pinned audio-only FFmpeg tools from source in the native builder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OPTIONS=(
    '--disable-autodetect','--disable-everything','--disable-network',
    '--disable-doc','--disable-debug','--disable-shared','--enable-static',
    '--disable-avdevice','--disable-swscale',
    '--disable-ffplay','--enable-ffmpeg','--enable-ffprobe',
    '--enable-avfilter','--enable-swresample',
    '--enable-protocol=file,pipe',
    '--enable-demuxer=wav,aiff,flac,mp3',
    '--enable-parser=flac,mpegaudio',
    '--enable-decoder=pcm_*,flac,mp3,mp3float,mp3adu,mp3adufloat',
    '--enable-encoder=pcm_f32le,pcm_s16le,pcm_s16be,flac',
    '--enable-muxer=pcm_f32le,wav,aiff,flac',
    '--enable-filter=abuffer,abuffersink,anull,aformat,aresample,atrim,asetpts,apad,pan',
)

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def capabilities(executable):
    required={'-demuxers':('wav','aiff','flac','mp3'),
              '-muxers':('f32le','wav','aiff','flac'),
              '-decoders':('pcm_s16le','flac','mp3float'),
              '-encoders':('pcm_f32le','flac'),
              '-filters':('aresample','atrim','asetpts','apad','pan')}
    for option,names in required.items():
        output=subprocess.check_output([str(executable),'-hide_banner',option],text=True)
        found={fields[1] for line in output.splitlines() if len(fields:=line.split())>1}
        if not set(names)<=found:raise RuntimeError('Decoder build lacks '+option+': '+','.join(set(names)-found))

def unpack(archive,destination):
    """The upstream export contains regular files and directories only."""
    with tarfile.open(archive) as tar:
        entries=tar.getmembers()
        for entry in entries:
            name=Path(entry.name)
            if name.is_absolute() or '..' in name.parts or not (entry.isfile() or entry.isdir()):
                raise ValueError('Unsafe decoder source archive')
        tar.extractall(destination)
    trees=[p.parent for p in destination.glob('*/configure')]
    if len(trees)!=1:raise ValueError('Expected one FFmpeg source tree')
    return trees[0]

def build(output,work,archive=None,sha256=None):
    spec=json.loads((ROOT/'tools/decoder-source.json').read_text())
    if archive:
        if not sha256:raise ValueError('A decoder source override requires its SHA-256')
        spec=dict(spec,url=None,sha256=sha256,version='user-supplied',signature=None,release_key_fingerprint=None)
        archive=Path(archive).resolve()
    else:
        downloads=work/'downloads';downloads.mkdir(parents=True,exist_ok=True)
        archive=downloads/('ffmpeg-'+spec['version']+'.tar.xz')
        if not archive.exists():
            temporary=archive.with_suffix(archive.suffix+'.part')
            try:
                with urllib.request.urlopen(spec['url'],timeout=60) as source,temporary.open('wb') as target:
                    shutil.copyfileobj(source,target)
                if digest(temporary)!=spec['sha256']:raise ValueError('Decoder download checksum mismatch')
                temporary.replace(archive)
            finally:temporary.unlink(missing_ok=True)
    if digest(archive)!=spec['sha256']:raise ValueError('Decoder source checksum mismatch')
    compiler=subprocess.check_output(['cc','--version'],text=True)
    identity=dict(source=spec,options=OPTIONS,compiler=compiler,architecture=os.uname().machine)
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    cache=work/'dependencies'/key;stamp=cache/'complete.json'
    if not stamp.exists():
        if cache.exists():shutil.rmtree(cache)
        tree=unpack(archive,cache/'source');objects=cache/'objects';objects.mkdir()
        jobs=max(1,min(16,int(os.environ.get('CUTGLASS_BUILD_JOBS',os.cpu_count() or 2))))
        subprocess.run([str(tree/'configure'),*OPTIONS],cwd=objects,check=True)
        subprocess.run(['make','-j'+str(jobs),'ffmpeg','ffprobe'],cwd=objects,check=True)
        for name in ('ffmpeg','ffprobe'):
            subprocess.run([str(objects/name),'-version'],check=True)
        capabilities(objects/'ffmpeg')
        spec['upstream_version']=(tree/'RELEASE').read_text().strip() if (tree/'RELEASE').exists() else 'unknown'
        identity['source']=spec
        stamp.write_text(json.dumps(identity,indent=2)+'\n')
    provenance=json.loads(stamp.read_text());output.mkdir(parents=True,exist_ok=True)
    for name in ('ffmpeg','ffprobe'):
        shutil.copy2(cache/'objects'/name,output/name);(output/name).chmod(0o755)
    license_dir=output/'licenses';license_dir.mkdir(exist_ok=True)
    tree=next((cache/'source').glob('*/configure')).parent
    for name in ('COPYING.LGPLv2.1','LICENSE.md'):
        shutil.copy2(tree/name,license_dir/name)
    provenance['artifacts']={name:digest(output/name) for name in ('ffmpeg','ffprobe')}
    (output/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    return output

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--work',type=Path,default=ROOT/'build')
    p.add_argument('--source',type=Path,default=os.environ.get('CUTGLASS_DECODER_SOURCE'))
    p.add_argument('--sha256',default=os.environ.get('CUTGLASS_DECODER_SHA256'))
    args=p.parse_args();build(args.output.resolve(),args.work.resolve(),args.source,args.sha256)
