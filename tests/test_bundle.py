# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import unittest
import json
import io
import tarfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import bundle
class Tests(unittest.TestCase):
    def test_about_reads_installed_release_and_bundle_identity(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
        from settings_ui import release_info
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'VERSION').write_text('1.2.3\n')
            self.assertEqual(release_info(src),('1.2.3','UNPACKAGED'))
            archive=root/'app.tar.gz'
            identity=bundle.pack(src,archive)
            bundle.install(archive,root/'install')
            self.assertEqual(release_info(root/'install/current'),('1.2.3',identity[:12]))

    def test_live_tempo_needs_the_matcher_and_its_retained_license(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'source_tempo.py').write_text('from live_tempo import LiveTempoLock')
            for path in ('live_tempo.py','LICENSES/Audio-Station-MIT.txt'):
                with self.assertRaisesRegex(ValueError,'LIVE tempo'):bundle.pack(src,archive)
                p=src/path;p.parent.mkdir(exist_ok=True);p.write_text('fixture')
            bundle.pack(src,archive);bundle.verify(archive)

    def test_shared_vinyl_requires_module_and_both_build_generated_assets(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'pixel_material.py').write_text('from shared_vinyl import prepare')
            with self.assertRaisesRegex(ValueError,'shared vinyl'):bundle.pack(src,archive)
            (src/'shared_vinyl.py').write_text('d.saver_studio')
            for path in ('saver_art.py','saver-art/shared-vinyl.argb.z','saver-art/shared-vinyl-color.argb.z','saver-art/studio.argb.z','startup-cache/support-platter.bin.z','saver-art/manifest.json','saver-art/records.argb.z','saver-art/reflection.argb.z','saver-art/techno-records.argb.z'):
                with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
                p=src/path;p.parent.mkdir(exist_ok=True);p.write_text('fixture')
            bundle.pack(src,archive);bundle.verify(archive)

    def test_saver_payload_requires_separate_circular_techno_material(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'saver_art.py').write_text('fixture')
            (src/'saver-art').mkdir()
            for path in ('manifest.json','records.argb.z','reflection.argb.z'):
                (src/'saver-art'/path).write_bytes(b'fixture')
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
            (src/'saver-art/techno-records.argb.z').write_bytes(b'fixture')
            bundle.pack(src,archive);bundle.verify(archive)
    def test_gpu_renderer_requires_library_and_both_shader_sources(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'gpu_vinyl.py').write_text('fixture')
            for path in ('libcutglass-gpu.so','gpu_vinyl.vert','gpu_vinyl.frag'):
                with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
                (src/path).write_text('fixture')
            bundle.pack(src,archive);bundle.verify(archive)

    def source(self,root):
        root.mkdir()
        for name in ('entry/launch.sh','launch.sh','cutglass.py','audio.py','geometry.py','artwork.py','scratch_markers.py','memory.py','motion.py','tempo.py','palette.py','controls.py','display.py','encoder_response.py','libcutglass.so','LICENSE','NOTICES.md','build-provenance.json'):
            p=root/name;p.parent.mkdir(exist_ok=True);p.write_text('fixture')
        (root/'entry/gr2-app.json').write_text(json.dumps(dict(id='cutglass-gr2',boot_compatible=True,command=['/bin/bash','launch.sh'])))
    def test_renderer_requires_its_batching_module(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'display.py').write_text('from ui_batch import UiBatch')
            with self.assertRaisesRegex(ValueError,'UI batching'):bundle.pack(src,root/'app.tar.gz')
            (src/'ui_batch.py').write_text('fixture')
            bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
    def test_model_integration_requires_executable_parameters_runtime_and_notices(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'tempo_model.py').write_text('fixture')
            with self.assertRaisesRegex(ValueError,'executable tempo model'):bundle.pack(src,archive)
            worker=src/'tempo-model';worker.write_text('fixture');worker.chmod(0o755)
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
            for path in ('tempo-model.onnx','libonnxruntime.so.1','tempo-model-provenance.json',
                         'model-licenses/BeatThis-MIT.txt','model-licenses/ONNXRuntime-MIT.txt','model-licenses/ONNXRuntime-ThirdPartyNotices.txt'):
                target=src/path;target.parent.mkdir(exist_ok=True);target.write_text('fixture')
            bundle.pack(src,archive);bundle.verify(archive)
            worker.chmod(0o644)
            with self.assertRaisesRegex(ValueError,'executable tempo model'):bundle.pack(src,archive)
    def test_option3_review_requires_complete_explicit_payload(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'curvature-review').mkdir();(src/'curvature-review/ENABLED').write_text('review')
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,root/'app.tar.gz')
            (src/'curvature_review.py').write_text('fixture');(src/'libcutglass-curvature.so').write_bytes(b'fixture')
            (src/'curvature-review/profiles.json').write_text('{}')
            bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
    def test_startup_graphics_module_and_all_caches_are_required(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archive=root/'app.tar.gz'
            (src/'artwork.py').write_text('from startup_cache import pixels')
            with self.assertRaisesRegex(ValueError,'startup graphics'):bundle.pack(src,archive)
            (src/'startup_cache.py').write_text('fixture')
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
            cache=src/'startup-cache';cache.mkdir();(cache/'manifest.json').write_text('{}')
            themes=('silver','club','classic','ember','arctic','plum','signal','desert','paper','noir','dub','bauhaus','risograph','orbital','industrial','arcade','sugar','8bit')
            for i,theme in enumerate(themes):
                for deck in (1,2):(cache/f'label-{theme}-{deck}.bin.z').write_bytes(b'fixture')
                for deck in ((1,2) if i>=10 else (1,)):(cache/f'chassis-{theme}-{deck}.bin.z').write_bytes(b'fixture')
            bundle.pack(src,archive);bundle.verify(archive)
            (cache/'chassis-silver-1.bin.z').unlink()
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)

    def test_record_angle_dependency_is_required_only_by_new_controllers(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'controls.py').write_text('from record_angle import hold_contact')
            with self.assertRaisesRegex(ValueError,'record-angle'):bundle.pack(src,root/'app.tar.gz')
            (src/'record_angle.py').write_text('fixture')
            bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
    def test_multigrip_module_is_required_by_new_controllers(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'controls.py').write_text('from multi_grip import MultiGrip')
            with self.assertRaisesRegex(ValueError,'multi-grip'):bundle.pack(src,root/'app.tar.gz')
            (src/'multi_grip.py').write_text('fixture');bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
    def test_tap_tempo_modules_are_required_as_a_pair(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            (src/'controls.py').write_text('from tap_tempo import TapTempo')
            with self.assertRaisesRegex(ValueError,'tap-tempo'):bundle.pack(src,root/'app.tar.gz')
            (src/'tap_tempo.py').write_text('fixture')
            with self.assertRaisesRegex(ValueError,'tap-tempo'):bundle.pack(src,root/'app.tar.gz')
            (src/'tempo_ui.py').write_text('fixture');bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
    def test_updates_share_only_matching_read_only_assets(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            archive=root/'app.tar.gz';prefix=root/'install'
            assets=['theme-art/a.argb.z','saver-art/a.argb.z','startup-cache/b.bin.z','tempo-model.onnx']
            for item in assets+['theme-art/other.py','theme-art/c.argb.z']:
                path=src/item;path.parent.mkdir(exist_ok=True);path.write_bytes(b'old')
            bundle.pack(src,archive);old=bundle.install(archive,prefix)
            (src/'theme-art/c.argb.z').write_bytes(b'new')
            bundle.pack(src,archive);new=bundle.install(archive,prefix)
            for item in assets:
                self.assertEqual((new/item).stat().st_mode&0o777,0o444)
                self.assertTrue((old/item).samefile(new/item))
                (old/item).unlink()
                self.assertEqual((new/item).read_bytes(),b'old')
            for item in ('theme-art/other.py','theme-art/c.argb.z','cutglass.py','entry/launch.sh'):
                self.assertFalse((old/item).samefile(new/item))
            self.assertEqual((old/'theme-art/c.argb.z').read_bytes(),b'old')
            self.assertEqual((new/'theme-art/c.argb.z').read_bytes(),b'new')

    def test_asset_link_fallbacks_never_repair_previous_release_in_place(self):
        for case in ('writable','damaged','symlink','parent','external','unsupported'):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as name:
                root=Path(name);src=root/'src';self.source(src)
                archive=root/'app.tar.gz';prefix=root/'install'
                item='theme-art/a.argb.z'
                (src/item).parent.mkdir();(src/item).write_bytes(b'art')
                bundle.pack(src,archive);old=bundle.install(archive,prefix)
                path=old/item
                if case=='writable':path.chmod(0o644)
                if case=='damaged':
                    path.chmod(0o644);path.write_bytes(b'bad');path.chmod(0o444)
                if case in ('symlink','parent'):
                    target=path if case=='symlink' else path.parent
                    target.rename(root/'outside');target.symlink_to(root/'outside')
                if case=='external':
                    (prefix/'current').unlink();(prefix/'current').symlink_to(old)
                (src/'cutglass.py').write_text('v2');bundle.pack(src,archive)
                with patch('bundle.os.link',side_effect=OSError('unsupported') if case=='unsupported' else bundle.os.link) as link:
                    new=bundle.install(archive,prefix)
                    self.assertEqual(link.call_count,int(case in ('damaged','unsupported')))
                self.assertFalse(path.samefile(new/item))
                self.assertEqual((new/item).read_bytes(),b'art')
                self.assertEqual(path.read_bytes(),b'bad' if case=='damaged' else b'art')
                self.assertEqual(path.stat().st_mode&0o777,0o644 if case=='writable' else 0o444)

    def test_archive_replaced_after_verification_cannot_publish(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            archive=root/'app.tar.gz';prefix=root/'install'
            bundle.pack(src,archive);old=bundle.install(archive,prefix)
            (src/'cutglass.py').write_text('v2');bundle.pack(src,archive)
            verified=bundle.verify(archive)
            (src/'cutglass.py').write_text('v3');bundle.pack(src,archive)
            with patch('bundle.verify',return_value=verified),self.assertRaisesRegex(ValueError,'changed'):
                bundle.install(archive,prefix)
            self.assertEqual((prefix/'current').resolve(),old)
            self.assertEqual(list((prefix/'releases').resolve().iterdir()),[old])

    def test_update_preserves_loop_and_custom_settings(self):
        with tempfile.TemporaryDirectory() as name:
            t=Path(name);src=t/'src';self.source(src);archive=t/'app.tar.gz';prefix=t/'install'
            bundle.pack(src,archive);bundle.install(archive,prefix)
            (prefix/'data').mkdir();(prefix/'data/loop.wav').write_bytes(b'saved-user-audio')
            entry=prefix/'gr2-app.json';v=json.loads(entry.read_text());v['name']='My Deck';entry.write_text(json.dumps(v))
            (src/'cutglass.py').write_text('new version')
            bundle.pack(src,archive);bundle.install(archive,prefix)
            self.assertEqual((prefix/'data/loop.wav').read_bytes(),b'saved-user-audio')
            self.assertEqual(json.loads(entry.read_text())['name'],'My Deck')
            self.assertEqual((prefix/'current/cutglass.py').read_text(),'new version')
    def test_same_runtime_is_byte_reproducible_across_times_and_output_names(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src);archives=[];identities=[]
            for filename,stamp in (('first.tar.gz',1700000000),('different-name.tar.gz',1800000000)):
                path=root/filename
                with patch('gzip.time.time',return_value=stamp):identities.append(bundle.pack(src,path))
                archives.append(path.read_bytes())
                self.assertEqual(bundle.verify(path)['identity'],identities[-1])
            self.assertEqual(identities[0],identities[1]);self.assertEqual(archives[0],archives[1])
            self.assertEqual(archives[0][4:8],b'\0'*4)
    def test_generated_python_caches_do_not_change_the_source_runtime_bundle(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            first=root/'first.tar.gz';second=root/'second.tar.gz';bundle.pack(src,first)
            cache=src/'__pycache__';cache.mkdir();(cache/'cutglass.cpython-311.pyc').write_bytes(b'host-specific compiled cache')
            (src/'stray.pyc').write_bytes(b'old cache');bundle.pack(src,second)
            self.assertEqual(first.read_bytes(),second.read_bytes())
            self.assertFalse(any('__pycache__' in n or n.endswith('.pyc') for n in bundle.verify(second)['files']))
    def test_runtime_permissions_are_independent_of_restrictive_builder_umask(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';self.source(src)
            scripts=('launch.sh','entry/launch.sh','libcutglass.so')
            for path in src.rglob('*'):
                if path.is_file():path.chmod(0o755 if path.relative_to(src).as_posix() in scripts else 0o644)
            first=root/'first.tar.gz';second=root/'second.tar.gz';bundle.pack(src,first)
            for path in src.rglob('*'):
                if path.is_file():path.chmod(0o700 if path.relative_to(src).as_posix() in scripts else 0o600)
            bundle.pack(src,second);self.assertEqual(first.read_bytes(),second.read_bytes())
            prefix=root/'install';bundle.install(second,prefix)
            for path in (prefix/'current').rglob('*'):
                if path.is_file():self.assertEqual(path.stat().st_mode&0o777,0o755 if path.relative_to(prefix/'current').as_posix() in scripts else 0o644)
    def test_corruption_and_link_refused(self):
        with tempfile.TemporaryDirectory() as name:
            t=Path(name);src=t/'src';self.source(src);archive=t/'app.tar.gz';bundle.pack(src,archive)
            damaged=t/'damaged.tar.gz'
            with tarfile.open(archive) as inp,tarfile.open(damaged,'w:gz') as out:
                for member in inp:
                    data=inp.extractfile(member).read()
                    if member.name=='cutglass.py':data=b'tampered';member.size=len(data)
                    out.addfile(member,io.BytesIO(data))
            with self.assertRaisesRegex(ValueError,'Corrupt'):bundle.verify(damaged)
            (src/'link').symlink_to('cutglass.py')
            with self.assertRaisesRegex(ValueError,'dereferenced'):bundle.pack(src,t/'linked.tar.gz')
    def test_file_decoder_and_license_are_required_with_playlist_module(self):
        with tempfile.TemporaryDirectory() as name:
            t=Path(name);src=t/'src';self.source(src);archive=t/'app.tar.gz'
            (src/'playlist.py').write_text('fixture')
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,archive)
            for name in ('ffmpeg','ffprobe','provenance.json','licenses/COPYING.LGPLv2.1','licenses/LICENSE.md'):
                path=src/'decoder'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture')
            bundle.pack(src,archive);bundle.verify(archive)
    def test_illustrated_themes_require_all_prepared_assets(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);src=root/'src';self.source(src)
            (src/'theme_art.py').write_text('fixture');(src/'theme_layouts.py').write_text('fixture');(src/'pixel_material.py').write_text('fixture')
            with self.assertRaisesRegex(ValueError,'Incomplete'):bundle.pack(src,root/'app.tar.gz')
            assets=src/'theme-art';assets.mkdir();(assets/'provenance.json').write_text('{}');(assets/'risograph-lighting.argb.z').write_bytes(b'fixture');(assets/'risograph-skin-b.argb.z').write_bytes(b'fixture')
            for theme in ('dub','bauhaus','risograph','orbital','industrial','arcade'):
                for part in ('skin','skin-b','a','b','fwd','fwd-b','rev','rev-b','fwd-down','fwd-down-b','rev-down','rev-down-b','thumb','thumb-b','material','material-b'):(assets/(theme+'-'+part+'.argb.z')).write_bytes(b'fixture')
            for part in ('fwd',):(assets/('arcade-'+part+'-b.argb.z')).write_bytes(b'fixture')
            bundle.pack(src,root/'app.tar.gz');bundle.verify(root/'app.tar.gz')
if __name__=='__main__':unittest.main()
