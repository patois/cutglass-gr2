# SPDX-License-Identifier: MIT
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/release-tag.sh'


class ReleaseTagTests(unittest.TestCase):
    def check_tag(self, version, tag):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'VERSION').write_text(version + '\n')
            return subprocess.run(['bash', str(SCRIPT), tag], cwd=directory,
                                  text=True, capture_output=True)

    def test_release_channels(self):
        for suffix in ('', '-alpha.1', '-beta.1', '-rc.12'):
            version = '0.3.0' + suffix
            result = self.check_tag(version, 'v' + version)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'prerelease=' + ('true' if suffix else 'false'))

    def test_invalid_or_mismatched_tags(self):
        for version in ('00.3.0', '0.3.0-beta', '0.3.0-beta.0', '0.3.0-other.1', '0x3x0'):
            self.assertNotEqual(self.check_tag(version, 'v' + version).returncode, 0)
        self.assertNotEqual(self.check_tag('0.3.0-beta.1', 'v0.3.0').returncode, 0)
