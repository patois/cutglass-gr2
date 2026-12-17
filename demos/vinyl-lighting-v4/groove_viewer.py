#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Isolated real-groove anisotropic surface-response study; no device change."""
import ctypes as C,importlib.util,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('lift_viewer',Path(__file__).with_name('render.py'));base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
class Renderer(base.Renderer):
 def __init__(self,option):
  super().__init__(option)
  if option==3:
   from pressing_light import load
   from palette import RETAINED_THEMES as THEMES
   self.study=C.CDLL(str(ROOT/'build/appearance-prototype/groove-lighting.dylib'))
   prep=self.study.option3_study_prepare;prep.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
   for ti,theme in enumerate(THEMES):
    for deck in (0,1):
     for black in (0,1):assert prep(ti,deck,black,load(f'{theme.lower()}-{deck+1}-{black}-light',248),248)
   fn=self.study.option3_groove_surface;fn.argtypes=self.d.pressings.fn.argtypes;fn.restype=C.c_int;self.d.pressings.fn=fn
if __name__=='__main__':
 renderers={1:base.Renderer(1),2:base.Renderer(3),3:Renderer(3)}
 try:base.serve(renderers,ROOT/'build/vinyl-lighting-v4/clips',8777,'groove-study.html')
 except KeyboardInterrupt:pass
 finally:
  for r in renderers.values():r.close()
