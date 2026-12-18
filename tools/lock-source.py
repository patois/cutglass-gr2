from pathlib import Path
import hashlib
r=Path(__file__).resolve().parents[1]
paths={p for folder in ('app','tests','patches','tools','docs','profiles','skills','LICENSES','demos/appearance-redesign','demos/vinyl-lighting-v2','demos/vinyl-lighting-v3','demos/vinyl-lighting-v4','demos/vinyl-raytrace') for p in (r/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store'}
# Corresponding build/install instructions and the manual/profile are release
# inputs too, including root scripts that were absent from the earlier lock.
paths.update(p for p in r.iterdir() if p.is_file() and (p.suffix in ('.py','.sh','.md') or p.name in ('Dockerfile','VERSION','LICENSE','licensing.json')))
paths=sorted(paths)
(r/'sources.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(r).as_posix()+'\n' for p in paths))
