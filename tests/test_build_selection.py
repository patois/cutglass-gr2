# SPDX-License-Identifier: MIT
"""Selected build rules run in a real child process without compiling fixtures."""
from pathlib import Path
import hashlib
import importlib.util
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cutglass_build',ROOT/'tools/build.py')
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)

class Tests(unittest.TestCase):
    def run_selected(self,script,expected=None,error=None,embedded=False,previous=True,cpu_tune=None):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'selected revision';output=root/'caller output'
            (source/'tools').mkdir(parents=True);(output/'dist').mkdir(parents=True)
            target=output/'dist/cutglass-gr2.tar.gz';checksum=target.with_suffix('.gz.sha256')
            if previous:
                target.write_bytes(b'previous bundle');checksum.write_bytes(b'previous checksum')
            if embedded:
                (source/'dist').mkdir()
                (source/'dist/cutglass-gr2.tar.gz').write_bytes(b'embedded prebuilt')
            (source/'tools/build.py').write_text(script)
            with patch.object(build,'ROOT',output):
                if error:
                    with self.assertRaises(error):build.build_selected(source,cpu_tune)
                    if previous:
                        self.assertEqual(target.read_bytes(),b'previous bundle')
                        self.assertEqual(checksum.read_bytes(),b'previous checksum')
                    else:self.assertFalse(target.exists() or checksum.exists())
                else:
                    build.build_selected(source,cpu_tune)
                    self.assertEqual(target.read_bytes(),expected)
                    self.assertEqual(checksum.read_text(),hashlib.sha256(expected).hexdigest()+'  '+target.name+'\n')
            wanted=sorted((target.name,checksum.name)) if previous or not error else []
            self.assertEqual(sorted(p.name for p in (output/'dist').iterdir()),wanted)
    def test_engine_release_targets(self):
        self.assertEqual(build.engine_flags(build.CPU_TUNES[0]),['-O2','-mtune=cortex-a72'])
        self.assertEqual(build.engine_flags('generic'),['-O2'])
        for target in ('native','-ffast-math','cortex-a72 -O3'):
            with self.assertRaises(ValueError):build.engine_flags(target)

    def test_explicit_cpu_tune_reaches_selected_build(self):
        self.run_selected('''import os,sys
from pathlib import Path
assert sys.argv[1:]==['--cpu-tune','generic']
(Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])/'dist/cutglass-gr2.tar.gz').write_bytes(b'generic')
''',b'generic',cpu_tune='generic')

    def test_selected_rules_and_caller_output_root(self):
        self.run_selected('''import os
from pathlib import Path
out=Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])
assert out.name=='caller output'
(out/'dist/cutglass-gr2.tar.gz').write_bytes(b'selected rules')
local=Path(__file__).resolve().parents[1]/'dist'
local.mkdir(exist_ok=True)
(local/'cutglass-gr2.tar.gz').write_bytes(b'unrelated local artifact')
''',b'selected rules')
    def test_older_rules_without_output_override(self):
        self.run_selected('''from pathlib import Path
import sys
assert len(sys.argv)==1
out=Path(__file__).resolve().parents[1]/'dist'
out.mkdir()
(out/'cutglass-gr2.tar.gz').write_bytes(b'legacy rules')
''',b'legacy rules')
    def test_failure_removes_partial_and_restores_previous_bundle(self):
        self.run_selected('''import os,sys
from pathlib import Path
(Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])/'dist/cutglass-gr2.tar.gz').write_bytes(b'partial')
(Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])/'dist/cutglass-gr2.tar.gz.sha256').write_bytes(b'partial checksum')
sys.exit(7)
''',error=subprocess.CalledProcessError)
    def test_checksum_backup_failure_restores_archive_and_preserves_checksum(self):
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder);(output/'dist').mkdir()
            archive=output/'dist/cutglass-gr2.tar.gz';archive.write_bytes(b'previous')
            checksum=archive.with_suffix('.gz.sha256');checksum.write_bytes(b'checksum')
            replace=Path.replace
            def fail_checksum(path,target):
                if path==checksum:raise PermissionError('synthetic checksum backup failure')
                return replace(path,target)
            with patch.object(build,'ROOT',output),patch.object(Path,'replace',fail_checksum):
                with self.assertRaises(PermissionError):build.build_selected(output/'unused source')
            self.assertEqual(archive.read_bytes(),b'previous')
            self.assertEqual(checksum.read_bytes(),b'checksum')
            self.assertEqual(len(list((output/'dist').iterdir())),2)
    def test_failed_first_build_removes_new_archive_and_checksum(self):
        self.run_selected('''import os,sys
from pathlib import Path
out=Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])/'dist'
(out/'cutglass-gr2.tar.gz').write_bytes(b'partial')
(out/'cutglass-gr2.tar.gz.sha256').write_bytes(b'partial checksum')
sys.exit(7)
''',error=subprocess.CalledProcessError,previous=False)
    def test_embedded_prebuilt_cannot_substitute_for_source_build_output(self):
        self.run_selected('pass\n',error=RuntimeError,embedded=True)
    def test_success_without_an_artifact_cannot_reuse_previous_bundle(self):
        self.run_selected('pass\n',error=RuntimeError)

if __name__=='__main__':unittest.main()
