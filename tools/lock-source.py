from pathlib import Path
import hashlib
r=Path(__file__).resolve().parents[1]
paths=sorted(p for folder in ('app','tests','patches','tools','demos/appearance-redesign','demos/vinyl-lighting-v2','demos/vinyl-lighting-v3','demos/vinyl-lighting-v4','demos/vinyl-raytrace') for p in (r/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
(r/'sources.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(r).as_posix()+'\n' for p in paths))
