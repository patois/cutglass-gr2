# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import subprocess
r=Path(__file__).resolve().parents[1]
subprocess.run(['python3',str(r/'tools/check-licenses.py'),str(r)],check=True)
out=r/'dist/cutglass-gr2-source.tar.gz';out.parent.mkdir(exist_ok=True)
subprocess.run(['git','-C',str(r),'archive','--format=tar.gz','--prefix=cutglass-gr2/','-o',str(out),'HEAD'],check=True)
out.with_suffix(out.suffix+'.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
print(out)
