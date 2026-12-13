# SPDX-License-Identifier: MIT
"""Selected build rules run in a real child process without compiling fixtures."""
from pathlib import Path
import importlib.util
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cutglass_build',ROOT/'tools/build.py')
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)

class Tests(unittest.TestCase):
    def run_selected(self,script,expected=None,error=None,embedded=False):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'selected revision';output=root/'caller output'
            (source/'tools').mkdir(parents=True);(output/'dist').mkdir(parents=True)
            target=output/'dist/cutglass-gr2.tar.gz';target.write_bytes(b'previous bundle')
            if embedded:
                (source/'dist').mkdir()
                (source/'dist/cutglass-gr2.tar.gz').write_bytes(b'embedded prebuilt')
            (source/'tools/build.py').write_text(script)
            with patch.object(build,'ROOT',output):
                if error:
                    with self.assertRaises(error):build.build_selected(source)
                    self.assertEqual(target.read_bytes(),b'previous bundle')
                else:
                    build.build_selected(source)
                    self.assertEqual(target.read_bytes(),expected)
            self.assertEqual(sorted(p.name for p in (output/'dist').iterdir()),[target.name])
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
out=Path(__file__).resolve().parents[1]/'dist'
out.mkdir()
(out/'cutglass-gr2.tar.gz').write_bytes(b'legacy rules')
''',b'legacy rules')
    def test_failure_removes_partial_and_restores_previous_bundle(self):
        self.run_selected('''import os,sys
from pathlib import Path
(Path(os.environ['CUTGLASS_BUILD_OUTPUT_ROOT'])/'dist/cutglass-gr2.tar.gz').write_bytes(b'partial')
sys.exit(7)
''',error=subprocess.CalledProcessError)
    def test_embedded_prebuilt_cannot_substitute_for_source_build_output(self):
        self.run_selected('pass\n',error=RuntimeError,embedded=True)
    def test_success_without_an_artifact_cannot_reuse_previous_bundle(self):
        self.run_selected('pass\n',error=RuntimeError)

if __name__=='__main__':unittest.main()
