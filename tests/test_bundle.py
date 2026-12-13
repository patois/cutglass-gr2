# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import tempfile
import unittest
import json
import io
import tarfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import bundle
class Tests(unittest.TestCase):
    def source(self,root):
        root.mkdir()
        for name in ('entry/launch.sh','launch.sh','cutglass.py','audio.py','geometry.py','artwork.py','scratch_markers.py','memory.py','motion.py','tempo.py','palette.py','controls.py','display.py','encoder_response.py','libcutglass.so','LICENSE','NOTICES.md','build-provenance.json'):
            p=root/name;p.parent.mkdir(exist_ok=True);p.write_text('fixture')
        (root/'entry/gr2-app.json').write_text(json.dumps(dict(id='cutglass-gr2',boot_compatible=True,command=['/bin/bash','launch.sh'])))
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
if __name__=='__main__':unittest.main()
