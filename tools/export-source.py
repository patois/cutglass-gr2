# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import subprocess
r=Path(__file__).resolve().parents[1]
if subprocess.check_output(['git','-C',str(r),'status','--porcelain'],text=True).strip():
    raise SystemExit('Commit source changes before exporting HEAD.')
subprocess.run(['python3',str(r/'tools/check-licenses.py'),str(r)],check=True)
out=r/'dist/cutglass-gr2-source.tar.gz';out.parent.mkdir(exist_ok=True)
subprocess.run(['git','-C',str(r),'archive','--format=tar.gz','--prefix=cutglass-gr2/','-o',str(out),'HEAD'],check=True)
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('release_audit',r/'tools/release-audit.py')
audit=module_from_spec(spec);spec.loader.exec_module(audit)
audit.audit_source(out)
out.with_suffix(out.suffix+'.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
print(out)
