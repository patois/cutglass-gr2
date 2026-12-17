# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import bundle
spec=importlib.util.spec_from_file_location('license_check',Path(__file__).resolve().parents[1]/'tools/check-licenses.py')
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)

class Tests(unittest.TestCase):
    def source(self,root):
        def put(name,text):
            p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);return hashlib.sha256(p.read_bytes()).hexdigest()
        for name in ('LICENSE','LICENSING.md','NOTICES.md','LICENSES/careware.txt'):put(name,'fixture')
        put('app/original.py','# SPDX-License-Identifier: '+checks.REF+'\n')
        external=put('app/display.py','# SPDX-License-Identifier: MIT\n')
        license_hash=put('LICENSES/MIT.txt','Retained third-party fixture license')
        put('tools/build.py','# SPDX-License-Identifier: GPL-3.0-or-later\n')
        info=dict(format=1,primary_license=checks.REF,previous_grants_preserved=True,previous_revision='a'*40,covered_files=['app/original.py'],external_mit_files={'app/display.py':external},independent_gpl_tools=['tools/build.py'],retained_license_hashes={'LICENSES/MIT.txt':license_hash},license_file='LICENSES/careware.txt')
        put('licensing.json',json.dumps(info));return info
    def test_component_markers_and_prior_grants_are_verified(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);info=self.source(root);checks.check(root)
            (root/'app/display.py').write_text('# SPDX-License-Identifier: '+checks.REF)
            with self.assertRaisesRegex(ValueError,'MIT module'):checks.check(root)
            self.source(root);(root/'tools/build.py').write_text('# SPDX-License-Identifier: '+checks.REF)
            with self.assertRaisesRegex(ValueError,'GPL tool'):checks.check(root)
            self.source(root);info['previous_grants_preserved']=False;(root/'licensing.json').write_text(json.dumps(info))
            with self.assertRaisesRegex(ValueError,'boundary manifest'):checks.check(root)
    def test_source_scope_and_retained_license_text_cannot_drift(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);self.source(root)
            (root/'app/extra.py').write_text('# SPDX-License-Identifier: '+checks.REF)
            with self.assertRaisesRegex(ValueError,'Unlisted'):checks.check(root)
            (root/'app/extra.py').unlink();(root/'LICENSES/MIT.txt').write_text('changed')
            with self.assertRaisesRegex(ValueError,'license text changed'):checks.check(root)
    def test_runtime_careware_headers_require_license_payload(self):
        # The ordinary packaging fixture is sufficient; it gains new boundaries
        # only when original runtime code carries the careware identifier.
        from test_bundle import Tests as BundleTests
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);src=root/'src';BundleTests().source(src)
            (src/'cutglass.py').write_text('# SPDX-License-Identifier: '+checks.REF)
            with self.assertRaisesRegex(ValueError,'boundary documents'):bundle.pack(src,root/'app.tar.gz')

if __name__=='__main__':unittest.main()
