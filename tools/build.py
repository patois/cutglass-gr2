# SPDX-License-Identifier: GPL-3.0-or-later
"""Build original source; optionally select a Git ref or checked source archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

SOURCE_ROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CUTGLASS_BUILD_OUTPUT_ROOT') or SOURCE_ROOT).resolve()


CPU_TUNES=('cortex-a72','generic')


def engine_flags(cpu_tune):
    """Fixed release choices, independent of the builder's host processor."""
    if cpu_tune not in CPU_TUNES:raise ValueError('Unknown CPU tuning target')
    return ['-O2'] if cpu_tune=='generic' else ['-O2','-mtune='+cpu_tune]


def build(source,cpu_tune=CPU_TUNES[0]):
    flags=engine_flags(cpu_tune)
    print('Engine release flags:',*flags,flush=True)
    subprocess.run(['python3',str(source/'tools/check-licenses.py'),str(source)],check=True)
    # Verify the selected application's source lock before compiling anything.
    for line in (source/'sources.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((source/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Source checksum mismatch: '+name)
    subprocess.run(['python3',str(source/'tools/design-phono-phase.py'),'--check'],check=True)
    subprocess.run(['python3',str(source/'tools/design-accurate.py'),'--check'],check=True)
    out=ROOT/'build/runtime'
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy2(source/'VERSION',out/'VERSION')
    for path in (source/'app').iterdir():
        if path.suffix in ('.py','.vert','.frag'):shutil.copy2(path,out/path.name)
    subprocess.run(['python3',str(source/'tools/build-tempo-model.py'),'--output',str(out),
                    '--work',str(ROOT/'build/tempo-model')],check=True)
    subprocess.run(['python3',str(source/'tools/prepare-theme-art.py'),'--output',str(out/'theme-art')],check=True)
    subprocess.run(['python3',str(source/'tools/prepare-saver-art.py'),str(out/'saver-art')],check=True)
    os.environ['CUTGLASS_THEME_ART_PATH']=str(out/'theme-art')
    review=os.environ.get('CUTGLASS_VISUAL_REVIEW_ASSETS')
    if review:
        cache=Path(review).resolve();manifest=json.loads((cache/'provenance.json').read_text())
        if manifest.get('format')!=1 or manifest.get('design_accepted') is not False:raise ValueError('Not an unapproved review cache')
        for name,want in manifest['sources'].items():
            path=Path(name)
            if path.is_absolute() or '..' in path.parts or hashlib.sha256((source/path).read_bytes()).hexdigest()!=want:raise ValueError('Review cache source mismatch: '+name)
        target=out/'review-art';target.mkdir()
        for name,info in manifest['files'].items():
            if Path(name).name!=name:raise ValueError('Unsafe review cache member')
            data=(cache/name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=info['sha256']:raise ValueError('Review pixel checksum mismatch: '+name)
            (target/name).write_bytes(data)
        shutil.copy2(cache/'provenance.json',target/'provenance.json')
        (target/'ENABLED').write_text('Owner-requested physical preview. Design not accepted.\n')
        subprocess.run(['cc','-std=c11','-O2','-fPIC','-shared','-Wall','-Wextra','-Werror','-ffile-prefix-map='+str(source)+'=.',str(source/'demos/appearance-redesign/lighting.c'),'-o',str(out/'libcutglass-review.so'),'-lm'],check=True)
        review_check=ROOT/'build/visual-review-check'
        subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(source/'demos/appearance-redesign/check.c'),'-o',str(review_check),'-lm'],check=True)
        subprocess.run([str(review_check)],check=True)

    if os.environ.get('CUTGLASS_CURVATURE_REVIEW')=='1':
        review=out/'curvature-review';review.mkdir()
        shutil.copy2(source/'demos/vinyl-lighting-v4/profiles.json',review/'profiles.json')
        (review/'ENABLED').write_text('Owner-requested option 3 physical review; appearance not accepted.\n')
        subprocess.run(['cc','-std=c11','-O2','-fno-math-errno','-fPIC','-shared','-Wall','-Wextra','-Werror','-ffile-prefix-map='+str(source)+'=.',str(source/'demos/vinyl-lighting-v4/lighting.c'),'-o',str(out/'libcutglass-curvature.so'),'-lm'],check=True)
        executable=ROOT/'build/curvature-review-check'
        subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(source/'demos/vinyl-lighting-v4/check.c'),'-o',str(executable),'-lm'],check=True)
        subprocess.run([str(executable)],check=True)

    shutil.copy2(source/'app/launch.sh',out/'launch.sh')
    (out/'entry').mkdir()
    shutil.copy2(source/'app/entry-launch.sh',out/'entry/launch.sh')
    shutil.copy2(source/'app/gr2-app.json',out/'entry/gr2-app.json')
    for path in (out/'launch.sh',out/'entry/launch.sh'):path.chmod(0o755)
    command=['cc','-std=c11',*flags,'-fPIC','-shared','-Wall','-Wextra','-Werror',
             '-ffile-prefix-map='+str(source)+'=.','-o',str(out/'libcutglass.so'),
             str(source/'app/engine.c'),'-lm','-ldl','-pthread']
    subprocess.run(command,check=True)
    subprocess.run(['cc','-std=c11','-O2','-fPIC','-shared','-Wall','-Wextra','-Werror',
                    '-ffile-prefix-map='+str(source)+'=.',str(source/'app/gpu_vinyl.c'),
                    '-o',str(out/'libcutglass-gpu.so'),'-ldl','-lm'],check=True)
    subprocess.run(['python3',str(source/'tools/prepare-startup-cache.py'),str(out)],check=True)
    subprocess.run(['python3',str(source/'tests/startup_graphics.py'),str(out)],check=True)
    monitor_binding=ROOT/'build/monitor-grid-binding.so'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror','-shared','-fPIC',
                    str(source/'tests/monitor_grid_binding.c'),'-o',str(monitor_binding),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/monitor_pixels.py'),str(out),str(monitor_binding)],
                   env=dict(os.environ,SDL_VIDEODRIVER='offscreen',SDL_RENDER_DRIVER='opengles2'),check=True)
    subprocess.run(['python3',str(source/'tests/gpu_pixels.py'),str(out)],
                   env=dict(os.environ,SDL_VIDEODRIVER='offscreen',SDL_RENDER_DRIVER='opengles2'),check=True)
    for renderer in ('software','opengles2'):
        subprocess.run(['python3',str(source/'tests/shared_vinyl_pixels.py'),str(out)],
                       env=dict(os.environ,SDL_VIDEODRIVER='offscreen',SDL_RENDER_DRIVER=renderer),check=True)
    subprocess.run(['python3',str(source/'tools/build-decoder.py'),'--work',str(ROOT/'build'),
                    '--output',str(out/'decoder')],check=True)
    subprocess.run(['python3','-m','unittest','discover','-s',str(source/'tests'),'-v'],
                   env=dict(os.environ),check=True)
    input_binding=ROOT/'build/input-motion-binding.so'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror','-shared','-fPIC',
                    str(source/'tests/input_motion_binding.c'),'-o',str(input_binding),'-ldl'],check=True)
    subprocess.run(['python3',str(source/'tests/input_motion_binding.py'),str(input_binding)],check=True)
    for name in ('live_edge','usb_cue','file_browser_clear','hand_observer','sparse_scratch','scratch_prediction','hf_limiter','hf_limiter_session','dj_eq','dj_eq_session','engine','cue_recall','touch_tracker','accurate','phono','phono_phase','phase_alignment','io_timing','diagnostics','resampler','resampler_bandwidth','resampler_pair','resampler_dual','pickup_transition','scratch_quality','scratch_stream','monotone_scratch','release_trajectory','sampled_trajectory','continuation','flat_spans','mixer','crossfader','peak_guard','trajectory_limits','file_scratch_boundary','file_queue','interpolation_switch','motion_delivery','waveforms','monitor_grid','vinyl_material','curvature_exact','pressing_light','lamp_light','graphics','mechanics','platter_gesture','platter_control','corner_brake','file_cache','file_engine','file_deck_routing','deck_routing','render_stem','session_core','session_io','session_recovery','source_jump','source_transition','cross_deck_boundary'):
        executable=ROOT/'build'/(name+'-test')
        subprocess.run(['cc','-std=c11',*flags,*(['-fno-math-errno'] if name=='curvature_exact' else []),'-Wall','-Wextra','-Werror',str(source/'tests'/(name+'.c')),'-o',str(executable),'-lm','-ldl','-pthread'],check=True)
        subprocess.run([str(executable)],check=True)
    dual_bandwidth=ROOT/'build/resampler-dual-bandwidth-test'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror','-DTEST_DUAL_FILTER',str(source/'tests/resampler_bandwidth.c'),'-o',str(dual_bandwidth),'-lm','-ldl','-pthread'],check=True)
    subprocess.run([str(dual_bandwidth)],check=True)
    subprocess.run(['python3',str(source/'tests/motion_quality.py'),str(ROOT/'build/scratch_quality-test')],check=True)
    controller_test=ROOT/'build/controller-audio-test'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror',str(source/'tests/controller_audio.c'),'-o',str(controller_test),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/controller_audio.py'),str(controller_test)],check=True)
    subprocess.run(['python3',str(source/'tests/slow_audio.py'),str(controller_test)],check=True)
    subprocess.run(['python3',str(source/'tests/observer_audio.py'),str(controller_test)],check=True)
    subprocess.run(['python3',str(source/'tests/short_stroke_audio.py'),str(controller_test)],check=True)
    subprocess.run(['python3',str(source/'tests/multitouch_audio.py'),str(controller_test)],check=True)
    subprocess.run(['python3',str(source/'tests/queue_delivery.py'),str(controller_test),'--mapped','--whole-gesture'],check=True)
    subprocess.run(['python3',str(source/'tests/rate_probe.py'),str(controller_test)],check=True)
    release_test=ROOT/'build/release-controller-test'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror',str(source/'tests/release_controller.c'),'-o',str(release_test),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/release_controller.py'),str(release_test)],check=True)
    beat_test=ROOT/'build/beat-pipeline-test'
    subprocess.run(['cc','-std=c11',*flags,'-Wall','-Wextra','-Werror',str(source/'tests/beat_pipeline.c'),'-o',str(beat_test),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/beat_pipeline.py'),str(beat_test)],check=True)
    lame=shutil.which('lame')
    if not lame:raise RuntimeError('Install the documented builder dependencies (lame)')
    subprocess.run(['python3',str(source/'tests/playlist_decode.py'),str(out/'decoder'),lame],check=True)
    pipeline=ROOT/'build/file-pipeline.so'
    subprocess.run(['cc','-std=c11',*flags,'-fPIC','-shared','-Wall','-Wextra','-Werror',str(source/'tests/file_pipeline.c'),'-o',str(pipeline),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/file_publish.py'),str(pipeline)],check=True)
    subprocess.run(['python3',str(source/'tests/file_prefetch.py'),str(pipeline)],check=True)
    subprocess.run(['python3',str(source/'tests/file_pipeline.py'),str(pipeline),str(out/'decoder')],check=True)
    subprocess.run(['python3',str(source/'tests/file_replacement.py'),str(pipeline),str(out/'decoder')],check=True)
    subprocess.run(['python3',str(source/'tests/file_queue.py'),str(pipeline),str(out/'decoder')],check=True)
    session_pipeline=ROOT/'build/session-pipeline.so'
    subprocess.run(['cc','-std=c11',*flags,'-fPIC','-shared','-Wall','-Wextra','-Werror',str(source/'tests/session_pipeline.c'),'-o',str(session_pipeline),'-lm','-ldl','-pthread'],check=True)
    subprocess.run(['python3',str(source/'tests/session_pipeline.py'),str(session_pipeline),str(out/'decoder')],check=True)
    for name in ('LICENSING.md','licensing.json'):shutil.copy2(source/name,out/name)
    shutil.copy2(source/'LICENSE',out/'LICENSE')
    shutil.copy2(source/'NOTICES.md',out/'NOTICES.md')
    shutil.copytree(source/'LICENSES',out/'LICENSES')
    packages=subprocess.check_output(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n'],text=True)
    provenance=dict(project='cutglass-gr2',source_lock=(source/'sources.sha256').read_text(),
                    engine_optimization=flags,
                    compiler=subprocess.check_output(['cc','--version'],text=True),
                    snapshot=Path('/usr/local/share/port-build-snapshot.txt').read_text().strip(),
                    packages=packages.splitlines())
    (out/'build-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    subprocess.run(['python3',str(source/'tools/bundle.py'),'pack',str(out),str(ROOT/'dist/cutglass-gr2.tar.gz')],check=True)


def build_selected(source,cpu_tune=None):
    """Use the selected revision's build rules and retain the caller's caches."""
    destination=ROOT/'dist'/'cutglass-gr2.tar.gz'
    destination.parent.mkdir(parents=True,exist_ok=True)
    checksum=destination.with_suffix(destination.suffix+'.sha256')
    with tempfile.TemporaryDirectory(prefix='.selected-build-',dir=destination.parent) as tmp:
        previous=[(path,Path(tmp)/path.name,path.exists()) for path in (destination,checksum)]
        try:
            for path,backup,existed in previous:
                if existed:path.replace(backup)
            local=source/'dist'/destination.name
            if local.resolve()!=destination.resolve():local.unlink(missing_ok=True)
            # Preserve the selected revision's defaults unless explicitly overridden.
            options=['--cpu-tune',cpu_tune] if cpu_tune is not None else []
            subprocess.run([sys.executable,str(source/'tools/build.py'),*options],
                           env=dict(os.environ,CUTGLASS_BUILD_OUTPUT_ROOT=str(ROOT)),check=True)
            # Older revisions predate the output-root override and build locally.
            if not destination.is_file() and local.is_file() and local.resolve()!=destination.resolve():
                shutil.copy2(local,destination)
            if not destination.is_file():
                raise RuntimeError('Selected source produced no runtime bundle')
            checksum.write_text(hashlib.sha256(destination.read_bytes()).hexdigest()+'  '+destination.name+'\n')
        except BaseException:
            for path,backup,existed in previous:
                if backup.exists():
                    path.unlink(missing_ok=True);backup.replace(path)
                elif not existed:path.unlink(missing_ok=True)
            raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--ref',help='Build source from this repository Git ref')
    group.add_argument('--source',type=Path,help='Build a source-only export')
    parser.add_argument('--sha256',help='Required SHA256 for a supplied archive')
    parser.add_argument('--visual-review-assets',type=Path,help='Optional source-verified pixel caches for the unapproved physical review')
    parser.add_argument('--curvature-review',action='store_true',help='Include the owner-requested option 3 physical review, without changing preferences')
    parser.add_argument('--cpu-tune',choices=CPU_TUNES,
                        help='Engine scheduling target (default cortex-a72 for this revision)')
    args=parser.parse_args()
    if args.curvature_review:os.environ['CUTGLASS_CURVATURE_REVIEW']='1'
    if args.visual_review_assets:os.environ['CUTGLASS_VISUAL_REVIEW_ASSETS']=str(args.visual_review_assets.resolve())
    if not args.ref and not args.source:build(SOURCE_ROOT,args.cpu_tune or CPU_TUNES[0])
    else:
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);archive=tmp/'source.tar'
            if args.ref:
                subprocess.run(['git','-C',str(SOURCE_ROOT),'archive','--format=tar','--output',str(archive),args.ref],check=True)
            else:
                if not args.sha256 or hashlib.sha256(args.source.read_bytes()).hexdigest()!=args.sha256:
                    raise ValueError('Supply the matching source archive --sha256')
                archive=args.source
            tree=tmp/'source';tree.mkdir()
            with tarfile.open(archive) as tar:
                for member in tar.getmembers():
                    p=Path(member.name)
                    if p.is_absolute() or '..' in p.parts or not (member.isfile() or member.isdir()):
                        raise ValueError('Unsafe source archive')
                tar.extractall(tree)
            candidates=[tree]+list(tree.iterdir())
            source=next((p for p in candidates if (p/'sources.sha256').is_file()),None)
            if source is None:raise ValueError('Not an Cutglass source archive')
            build_selected(source,args.cpu_tune)
