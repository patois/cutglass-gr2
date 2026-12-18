# SPDX-License-Identifier: MIT
"""Pinned-input integrity and source extraction; no dependency build required."""
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('tempo_model_build',Path(__file__).resolve().parents[1]/'tools/build-tempo-model.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)


class Tests(unittest.TestCase):
    def test_download_is_checksum_verified_and_failed_partial_is_removed(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);source=root/'input';source.write_bytes(b'checked upstream input');target=root/'cached'
            wrong=dict(url=source.as_uri(),sha256='0'*64)
            with self.assertRaises(ValueError):builder.download(wrong,target)
            self.assertFalse(target.exists());self.assertFalse(target.with_suffix('.partial').exists())
            checked=dict(wrong,sha256=hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(builder.download(checked,target),target)
            source.unlink();self.assertEqual(builder.download(checked,target),target)
    def test_source_extraction_rejects_traversal_and_links_then_accepts_checked_tree(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);archive=root/'source.tar';destination=root/'tree'
            for path,link in (('../escaped',False),('tree/link',True)):
                with tarfile.open(archive,'w') as tar:
                    member=tarfile.TarInfo(path)
                    if link:member.type=tarfile.SYMTYPE;member.linkname='/outside';tar.addfile(member)
                    else:member.size=1;tar.addfile(member,io.BytesIO(b'x'))
                with self.assertRaises(ValueError):builder.unpack(archive,destination,'fixture')
                self.assertFalse((root/'escaped').exists())
            with tarfile.open(archive,'w') as tar:
                member=tarfile.TarInfo('upstream/VERSION');member.size=2;tar.addfile(member,io.BytesIO(b'v1'))
            tree=builder.unpack(archive,destination,'checked-source')
            self.assertEqual((tree/'VERSION').read_text(),'v1')
            self.assertEqual(builder.unpack(archive,destination,'checked-source'),tree)
    def test_checkpoint_override_requires_checksum_and_records_actual_input(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);checkpoint=root/'model';checkpoint.write_bytes(b'user-supplied weights')
            original=dict(name='small0',url='https://example.invalid/default',sha256='0'*64)
            with patch.dict(os.environ,{'CUTGLASS_BEAT_CHECKPOINT':str(checkpoint),'CUTGLASS_BEAT_CHECKPOINT_SHA256':''}):
                with self.assertRaises(ValueError):builder.select('checkpoint',original,root)
            checksum=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
            with patch.dict(os.environ,{'CUTGLASS_BEAT_CHECKPOINT':str(checkpoint),'CUTGLASS_BEAT_CHECKPOINT_SHA256':checksum}):
                path,actual=builder.select('checkpoint',original,root)
            self.assertEqual(path,checkpoint.resolve());self.assertEqual(actual['sha256'],checksum)
            self.assertIsNone(actual['url']);self.assertIn('user-supplied',actual['name'])


if __name__=='__main__':unittest.main()
