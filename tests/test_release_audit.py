# SPDX-License-Identifier: MIT
import importlib.util
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
spec=importlib.util.spec_from_file_location('release_audit',ROOT/'tools/release-audit.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


class Tests(unittest.TestCase):
    def archive(self,names):
        data=io.BytesIO()
        with tarfile.open(fileobj=data,mode='w') as archive:
            for name,kind in names:
                info=tarfile.TarInfo(name);info.type=kind
                if kind==tarfile.REGTYPE:info.size=6;archive.addfile(info,io.BytesIO(b'source'))
                else:info.linkname='other';archive.addfile(info)
        data.seek(0)
        return tarfile.open(fileobj=data)

    def test_inventory_rejects_escape_duplicate_symlink_and_generated_inputs(self):
        cases=[('../escape',tarfile.REGTYPE),('/absolute',tarfile.REGTYPE),
               ('cutglass-gr2/app/link.py',tarfile.SYMTYPE),
               ('cutglass-gr2/data/geometry.json',tarfile.REGTYPE),
               ('cutglass-gr2/build/runtime.py',tarfile.REGTYPE),
               ('cutglass-gr2/app/model.onnx',tarfile.REGTYPE)]
        for case in cases:
            with self.subTest(case=case),self.archive([case]) as archive:
                with self.assertRaises(ValueError):audit.source_inventory(archive)
        with self.archive([('cutglass-gr2/app/a.py',tarfile.REGTYPE)]*2) as archive:
            with self.assertRaisesRegex(ValueError,'Duplicate'):audit.source_inventory(archive)

    def test_export_is_compared_to_committed_content_not_just_filenames(self):
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'source.tar'
            with tarfile.open(path,'w') as archive:
                info=tarfile.TarInfo('cutglass-gr2/app/a.py');info.size=7
                archive.addfile(info,io.BytesIO(b'changed'))
            with self.archive([('cutglass-gr2/app/a.py',tarfile.REGTYPE)]) as reference:
                reference.fileobj.seek(0);committed=reference.fileobj.read()
            with patch.object(audit.subprocess,'check_output',return_value=committed):
                with self.assertRaisesRegex(ValueError,'differs from committed'):audit.audit_source(path)
