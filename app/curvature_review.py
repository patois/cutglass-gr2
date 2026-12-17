# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Explicitly packaged option 3 device review; never a saved preference."""
import ctypes as C
import json
from pathlib import Path
from palette import RETAINED_THEMES as THEMES

ROOT=Path(__file__).resolve().parent

def prepare(pressings,display):
 marker=ROOT/'curvature-review/ENABLED'
 if not marker.is_file():return
 from pressing_light import load
 profiles=json.loads((marker.parent/'profiles.json').read_text())
 rows=profiles['profiles']
 if len(rows)!=36 or {(p['theme'],p['deck']) for p in rows}!={(t,d) for t in THEMES for d in (1,2)} or any(not 0<=p['peak_lift_mm']<=1 for p in rows):raise ValueError('Invalid curvature review profiles')
 lib=C.CDLL(str(ROOT/'libcutglass-curvature.so'))
 from loading import report as boot_progress
 boot_progress(.60,'LOADING THE VINYL SHAPES')
 from startup_cache import load as load_cached
 lib.option4_normals_size.restype=C.c_size_t
 normals=load_cached('curvature-normals',lib.option4_normals_size())
 if normals is not None:
  restore=lib.option4_normals_import;restore.argtypes=[C.c_void_p,C.c_size_t];restore.restype=C.c_int
  if not restore(normals,len(normals)):raise RuntimeError('Cannot load retained curvature normals')
  del normals
 boot_progress(.70,'ALIGNING THE NEEDLES')
 prep=lib.option4_prepare;prep.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
 for ti,theme in enumerate(THEMES):
  for deck in (0,1):
   for black in (0,1):
    if not prep(ti,deck,black,load(f'{theme.lower()}-{deck+1}-{black}-light',248),248):raise RuntimeError('Cannot prepare option 3 curvature')
 fn=lib.option4_surface;fn.argtypes=pressings.fn.argtypes;fn.restype=C.c_int
 pressings.curvature_library=lib;pressings.fn=fn
 lib.option4_cache_bytes.restype=C.c_size_t;lib.style_cache_bytes.restype=C.c_size_t
 display.renderer_info.update(curvature_review=True,curvature_option=3,curvature_accepted=False,curvature_shape_bytes=lib.option4_cache_bytes(),curvature_additional_native_bytes=lib.option4_cache_bytes()+lib.style_cache_bytes(),curvature_peak_lift_mm=1.,theme_material='retained pressing / single fixed light / physical curvature review')
