# SPDX-License-Identifier: GPL-3.0-or-later
# Adapted from dragonfly-reverb-gr2 integration; see tools/provenance.json.
"""Checksummed standalone app bundles; preserve user data across installation."""
import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import gzip
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import tempfile

APP_ID='cutglass-gr2'


def digest(data):return hashlib.sha256(data).hexdigest()


def pack(source,output):
    files={}
    modes={}
    for path in sorted(source.rglob('*')):
        if '__pycache__' in path.relative_to(source).parts or path.suffix in ('.pyc','.pyo'):continue
        if path.is_symlink():raise ValueError('Bundle must contain dereferenced regular files: '+str(path))
        if path.is_file():
            name=path.relative_to(source).as_posix()
            files[name]=path.read_bytes()
            # Builder umask must not make installed runtime files unreadable.
            modes[name]=0o755 if path.stat().st_mode&0o111 else 0o644
    if any(b'SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0' in data[:1000] for name,data in files.items() if name.endswith('.py')) and 'licensing.json' not in files:raise ValueError('Missing careware license boundary documents')
    if b'from live_tempo import' in files.get('source_tempo.py',b'') and not {'live_tempo.py','LICENSES/Audio-Station-MIT.txt'}<=files.keys():
        raise ValueError('Missing LIVE tempo module or license')
    if b'from record_angle import' in files.get('controls.py',b'') and 'record_angle.py' not in files:
        raise ValueError('Missing record-angle integration module')
    if b'from ui_batch import' in files.get('display.py',b'') and 'ui_batch.py' not in files:raise ValueError('Missing UI batching integration module')
    if b'from tap_tempo import' in files.get('controls.py',b'') and not {'tap_tempo.py','tempo_ui.py'}<=files.keys():raise ValueError('Missing tap-tempo integration modules')
    if b'from multi_grip import' in files.get('controls.py',b'') and 'multi_grip.py' not in files:
        raise ValueError('Missing multi-grip integration module')
    if b'from loading import' in files.get('cutglass.py',b'') and 'loading.py' not in files:raise ValueError('Missing early loading screen')
    if b'from shared_vinyl import' in files.get('pixel_material.py',b'') and 'shared_vinyl.py' not in files:raise ValueError('Missing shared vinyl integration module')
    if b'from startup_cache import' in files.get('artwork.py',b'') and 'startup_cache.py' not in files:
        raise ValueError('Missing startup graphics integration module')
    for module in ('settings_scope','settings_migration','vinyl_config','state_writer','menu_cache','menu_transition'):
        if any(('from '+module+' import').encode() in files.get(name,b'') for name in ('session_app.py','session_controls.py','settings_ui.py')) and module+'.py' not in files:
            raise ValueError('Missing settings integration module: '+module)
    manifest=dict(format=1,app=APP_ID,files={n:digest(d) for n,d in files.items()})
    identity=digest(json.dumps(manifest,sort_keys=True).encode())
    manifest['identity']=identity
    files['bundle.json']=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
    output.parent.mkdir(parents=True,exist_ok=True)
    temporary=output.with_suffix(output.suffix+'.tmp')
    try:
        # Stable gzip metadata makes equal runtime inputs byte-reproducible,
        # independently of packaging time and output archive filename.
        with temporary.open('wb') as raw, gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=3) as compressed:
            with tarfile.open(fileobj=compressed,mode='w') as archive:
                for name,data in files.items():
                    info=tarfile.TarInfo(name);info.size=len(data);info.mode=modes.get(name,0o644)
                    archive.addfile(info,io.BytesIO(data))
        verify(temporary)
        temporary.replace(output)
    finally:temporary.unlink(missing_ok=True)
    output.with_suffix(output.suffix+'.sha256').write_text(digest(output.read_bytes())+'  '+output.name+'\n')
    return identity


def inspect(archive,stage_member=None):
    # Sequential reads also work with streaming gzip: never seek backwards for
    # each manifest entry, which repeatedly decompresses large sample packs.
    seen=set();total=0;hashes={};metadata={};executables=set();requires_studio=False
    for member in archive:
        path=PurePosixPath(member.name)
        if (path.is_absolute() or '..' in path.parts or str(path)!=member.name or
            member.name in seen or not member.isfile() or member.size<0):
            raise ValueError('Unsafe archive entry: '+member.name)
        total+=member.size;seen.add(member.name)
        if member.mode&0o111:executables.add(member.name)
        if total>2*1024**3 or len(seen)>50000:raise ValueError('Oversized app bundle')
        small=member.name in ('bundle.json','entry/gr2-app.json','licensing.json','shared_vinyl.py')
        if small and member.size>16*1024**2:raise ValueError('Oversized bundle metadata')
        sha=hashlib.sha256();parts=[]
        target=stage_member(member) if stage_member else nullcontext()
        with archive.extractfile(member) as stream, target as output:
            while True:
                block=stream.read(1024*1024)
                if not block:break
                sha.update(block)
                if output is not None:output.write(block)
                if small:parts.append(block)
        hashes[member.name]=sha.hexdigest()
        if member.name=='shared_vinyl.py':requires_studio=b'saver_studio' in b''.join(parts)
        elif small:metadata[member.name]=json.loads(b''.join(parts))
    manifest=metadata.get('bundle.json',{})
    if manifest.get('format')!=1 or manifest.get('app')!=APP_ID:raise ValueError('Wrong bundle format/app')
    if seen!=set(manifest['files'])|{'bundle.json'}:raise ValueError('Manifest does not cover archive')
    required={'entry/launch.sh','entry/gr2-app.json','launch.sh','cutglass.py',
              'audio.py','geometry.py','artwork.py','scratch_markers.py','memory.py','motion.py','tempo.py','palette.py','controls.py','display.py','encoder_response.py',
              'libcutglass.so','LICENSE','NOTICES.md','build-provenance.json'}
    if 'tempo_model.py' in seen:
        required.update(('tempo-model','tempo-model.onnx','libonnxruntime.so.1','tempo-model-provenance.json',
                         'model-licenses/BeatThis-MIT.txt','model-licenses/ONNXRuntime-MIT.txt','model-licenses/ONNXRuntime-ThirdPartyNotices.txt'))
        if 'tempo-model' not in executables:raise ValueError('Missing executable tempo model worker')
    if 'tap_tempo.py' in seen or 'tempo_ui.py' in seen:required.update(('tap_tempo.py','tempo_ui.py'))
    if 'theme_art.py' in seen:
        required.update(('theme-art/provenance.json','theme_layouts.py','pixel_material.py'))
        required.update('theme-art/'+theme+'-'+part+'.argb.z' for theme in ('dub','bauhaus','risograph','orbital','industrial','arcade') for part in ('skin','skin-b','a','b','fwd','fwd-b','rev','rev-b','fwd-down','fwd-down-b','rev-down','rev-down-b','thumb','thumb-b','material','material-b'))
        required.update(('theme-art/arcade-fwd-b.argb.z','theme-art/risograph-lighting.argb.z'))
    if 'techno_art.py' in seen:required.update(('saver_art.py','saver-art/records.argb.z','saver-art/reflection.argb.z','theme-art/techno-skin.argb.z','theme-art/techno-thumb.argb.z','theme-art/techno-a.argb.z','theme-art/techno-b.argb.z','startup-cache/chassis-techno-1.bin.z','startup-cache/label-techno-1.bin.z','startup-cache/label-techno-2.bin.z'))
    if 'saver_art.py' in seen:required.update(('saver-art/manifest.json','saver-art/records.argb.z','saver-art/reflection.argb.z','saver-art/techno-records.argb.z'))
    if 'shared_vinyl.py' in seen:required.update(('saver_art.py','saver-art/shared-vinyl.argb.z','saver-art/shared-vinyl-color.argb.z','startup-cache/support-platter.bin.z'))
    if requires_studio:required.add('saver-art/studio.argb.z')
    if 'marker_assets.py' in seen:required.add('theme-art/scratch-markers.argb.z')
    if 'legacy_caps.py' in seen:required.add('theme-art/orbital-press-gain.argb.z')
    if 'theme-art/sugar-skin.argb.z' in seen:
        required.update('theme-art/sugar-'+part+'.argb.z' for part in ('skin','skin-b','a','b','fwd','fwd-b','rev','rev-b','fwd-down','fwd-down-b','rev-down','rev-down-b','thumb','thumb-b','material','material-b'))
    if 'theme-art/8bit-skin.argb.z' in seen:
        required.update('theme-art/8bit-'+part+'.argb.z' for part in ('skin','skin-b','a','b','fwd','fwd-b','rev','rev-b','fwd-down','fwd-down-b','rev-down','rev-down-b','thumb','thumb-b','material','material-b'))
    if 'playlist.py' in seen:
        required.update(('decoder/ffmpeg','decoder/ffprobe','decoder/provenance.json',
                         'decoder/licenses/COPYING.LGPLv2.1','decoder/licenses/LICENSE.md'))
    if 'pressing_light.py' in seen:
        themes=('silver','club','classic','ember','arctic','plum','signal','desert','paper','noir','dub','bauhaus','risograph','orbital','industrial','arcade','sugar','8bit')
        required.update('theme-art/pressing-'+theme+'-'+str(deck)+'-'+str(black)+'-'+part+'.argb.z' for theme in themes for deck in (1,2) for black in (0,1) for part in ('albedo','light'))
        required.update(('theme-art/pressing-print-platter.argb.z','theme-art/pressing-pixel-platter.argb.z'))
    if 'lamp_light.py' in seen:required.add('theme-art/lamp-layout.json')
    if 'gpu_vinyl.py' in seen:required.update(('libcutglass-gpu.so','gpu_vinyl.vert','gpu_vinyl.frag'))
    if 'curvature-review/ENABLED' in seen:
        required.update(('curvature_review.py','libcutglass-curvature.so','curvature-review/profiles.json'))
    if 'startup_cache.py' in seen:
        required.add('startup-cache/manifest.json')
        themes=('silver','club','classic','ember','arctic','plum','signal','desert','paper','noir','dub','bauhaus','risograph','orbital','industrial','arcade','sugar','8bit')
        required.update(f'startup-cache/label-{theme}-{deck}.bin.z' for theme in themes for deck in (1,2))
        required.update(f'startup-cache/chassis-{theme}-{deck}.bin.z' for theme in themes for deck in ((1,2) if theme in themes[10:] else (1,)))
        if 'curvature-review/ENABLED' in seen:required.add('startup-cache/curvature-normals.bin.z')
    if 'cap_art.py' in seen:
        required.update('theme-art/approved-'+theme+'-'+str(deck)+'.argb.z' for theme in ('silver','club','classic','ember','arctic','plum','signal','desert','paper','noir','dub','bauhaus','risograph','orbital','industrial','arcade','sugar','8bit') for deck in (1,2))
    if 'review-art/ENABLED' in seen:
        required.update(('visual_review.py','libcutglass-review.so','review-art/controls.json','review-art/provenance.json'))
        required.update('review-art/'+theme+'-'+str(deck)+'-'+part+'.argb.z' for theme in ('silver','club','classic','ember','arctic','plum','signal','desert','paper','noir','dub','bauhaus','risograph','orbital','industrial','arcade','sugar','8bit') for deck in (1,2) for part in ('skin','material'))
    if 'licensing.json' in seen:
        required.update(('LICENSING.md','LICENSES/Cutglass-Careware-Source-Available-1.0.txt','LICENSES/MIT.txt','LICENSES/GPL-3.0.txt','LICENSES/FFmpeg-LGPL-2.1.txt'))
        licensing=metadata['licensing.json']
        if 'app/live_tempo.py' in licensing.get('covered_files',()):
            required.update(('live_tempo.py','LICENSES/Audio-Station-MIT.txt'))
        if licensing.get('format')!=1 or licensing.get('primary_license')!='LicenseRef-Cutglass-Careware-Source-Available-1.0' or licensing.get('previous_grants_preserved') is not True:raise ValueError('Invalid runtime licensing boundaries')
        for source,want in licensing.get('external_mit_files',{}).items():
            if not source.startswith('app/') or hashes.get(source[4:])!=want:raise ValueError('Independent MIT runtime module mismatch')
    if not required<=seen:raise ValueError('Incomplete application bundle')
    entry=metadata.get('entry/gr2-app.json',{})
    if entry.get('id')!=APP_ID or entry.get('boot_compatible') is not True:raise ValueError('Wrong launcher entry')
    expected=manifest['identity'];base=dict(manifest);base.pop('identity')
    if digest(json.dumps(base,sort_keys=True).encode())!=expected:raise ValueError('Bundle identity mismatch')
    for name,value in manifest['files'].items():
        if hashes[name]!=value:raise ValueError('Corrupt bundle member: '+name)
    return manifest


def verify(path):
    with tarfile.open(path,'r:*') as archive:return inspect(archive)


def current_assets(prefix):
    try:
        target=os.readlink(prefix/'current')
    except OSError:
        return None
    identity=target.removeprefix('releases/')
    if (target!='releases/'+identity or len(identity)!=64 or
            any(c not in '0123456789abcdef' for c in identity)):
        return None
    return prefix/target


def reuse_asset(source,destination,size,expected):
    # Never open a shared file for writing or change its permissions. Check
    # the actual staged inode before accepting a link from an older release.
    try:
        if source.resolve(strict=True)!=source:return False
        info=source.lstat()
        if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o444
                or info.st_uid!=os.geteuid() or info.st_size!=size):
            return False
        os.link(source,destination,follow_symlinks=False)
    except (OSError,RuntimeError,NotImplementedError):
        return False
    try:
        if (os.path.samestat(info,destination.lstat()) and
                digest(destination.read_bytes())==expected):
            return True
    except OSError:
        pass
    destination.unlink()
    return False


@contextmanager
def stage_file(stage,previous,files,member):
    path=stage/member.name
    path.parent.mkdir(parents=True,exist_ok=True)
    mode=member.mode&0o755
    parts=PurePosixPath(member.name).parts
    asset=(member.name=='tempo-model.onnx' or
           (len(parts)==2 and parts[0] in ('theme-art','saver-art','startup-cache')
            and parts[1].endswith(('.argb.z','.bin.z'))))
    if asset and mode==0o644:
        mode=0o444
        if previous and reuse_asset(previous/member.name,path,member.size,files.get(member.name)):
            yield None
            return
    with path.open('xb') as output:
        yield output
    path.chmod(mode)


def install(bundle,prefix):
    manifest=verify(bundle)
    if prefix.is_symlink():raise ValueError('Symlink installation root')
    prefix=prefix.resolve()
    if prefix.exists() and not (prefix/'.cutglass-gr2-install').is_file():
        raise ValueError('Refusing unmarked existing installation directory')
    prefix.mkdir(parents=True,exist_ok=True)
    old_defaults={}
    previous=prefix/'current/entry/gr2-app.json'
    if previous.is_file():
        old_defaults=json.loads(previous.read_text())
        if not isinstance(old_defaults,dict):raise ValueError('Previous launcher defaults must be an object')
    existing=None
    installed_entry=prefix/'gr2-app.json'
    if installed_entry.exists():
        existing=json.loads(installed_entry.read_text())
        if not isinstance(existing,dict):raise ValueError('Installed launcher manifest must be an object')
    for name in ('releases','userdata'):
        if (prefix/name).is_symlink():raise ValueError('Symlink installation directory')
    (prefix/'releases').mkdir(exist_ok=True)
    release=prefix/'releases'/manifest['identity']
    if release.is_symlink():raise ValueError('Symlink runtime directory')
    if release.exists():
        for name,value in manifest['files'].items():
            path=release/name
            if not path.is_file() or path.is_symlink() or digest(path.read_bytes())!=value:
                raise ValueError('Installed cached runtime is damaged: '+str(path))
    if not release.exists():
        with tempfile.TemporaryDirectory(prefix='.install-',dir=prefix/'releases') as name:
            stage=Path(name)
            assets=current_assets(prefix)
            with tarfile.open(bundle,'r:*') as archive:
                # Stage while rechecking every archive byte, including linked
                # assets. Only publish the bundle selected by the first pass.
                if inspect(archive,lambda m:stage_file(stage,assets,manifest['files'],m))!=manifest:
                    raise ValueError('Bundle changed during installation')
            stage.chmod(0o755)
            stage.rename(release)
    for path in ('userdata','userdata/home','userdata/logs'):(prefix/path).mkdir(exist_ok=True)
    # Prepare every entry file before replacing installed files or current.
    # Unique temporary files also avoid following a stale .new symlink.
    prepared=[]
    try:
        for name in ('launch.sh','gr2-app.json'):
            data=(release/'entry'/name).read_bytes()
            if name=='gr2-app.json' and existing is not None:
                template=json.loads(data)
                missing=object()
                for key,value in template.items():
                    if existing.get(key,missing)==old_defaults.get(key,missing):existing[key]=value
                data=(json.dumps(existing,indent=2)+'\n').encode()
            with tempfile.NamedTemporaryFile(prefix='.entry-',dir=prefix,delete=False) as stream:
                temporary=Path(stream.name)
                prepared.append((temporary,prefix/name))
                stream.write(data)
            temporary.chmod(0o755 if name.endswith('.sh') else 0o644)
        for temporary,destination in prepared:os.replace(temporary,destination)
        (prefix/'.cutglass-gr2-install').touch()
        temporary=prefix/'.current-new';temporary.unlink(missing_ok=True)
        temporary.symlink_to('releases/'+manifest['identity']);os.replace(temporary,prefix/'current')
    finally:
        for temporary,_ in prepared:temporary.unlink(missing_ok=True)
    return release


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['pack','verify','install'])
    parser.add_argument('path',type=Path);parser.add_argument('destination',nargs='?',type=Path)
    args=parser.parse_args()
    if args.action=='pack':print(pack(args.path,args.destination))
    elif args.action=='verify':
        result=verify(args.path)
        print(json.dumps(dict(app=result['app'],identity=result['identity'],files=len(result['files'])),indent=2))
    else:print(install(args.path,args.destination))
