# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Source-registered lamp reflections and moving strobes, prepared before audio."""
import ctypes as C,json,os,struct
from pathlib import Path
from palette import THEMES

def prepare(display):
 if hasattr(display,'assembly_lamp_ready'):return
 lib=display.audio.lib
 if not hasattr(lib,'deck_prepare_assembly_lamp'):return
 root=Path(os.environ.get('CUTGLASS_THEME_ART_PATH') or Path(__file__).with_name('theme-art'))
 rows=json.loads((root/'lamp-layout.json').read_text())['profiles']
 if len(rows)!=len(THEMES)*2:raise ValueError('Incomplete assembly lamp geometry')
 prep=lib.deck_prepare_assembly_lamp;prep.argtypes=[C.c_int,C.c_double,C.c_double];prep.restype=C.c_int
 for p in rows:
  slot=THEMES.index(p['theme'])*2+p['deck']-1
  if not prep(slot,p['x'],p['y']):raise ValueError('Invalid assembly lamp geometry')
 display.assembly_lamp_native=lib.deck_assembly_strobe_vertices
 display.assembly_lamp_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int]*4;display.assembly_lamp_native.restype=C.c_int
 if hasattr(lib,'deck_clipped_strobe_vertices'):
  clipped=lib.deck_clipped_strobe_vertices
  clipped.argtypes=display.assembly_lamp_native.argtypes+[C.c_int,C.c_int];clipped.restype=C.c_int
  display.clipped_lamp_native=clipped
 display.assembly_lamp_buffer=C.create_string_buffer(5280*20)
 display.assembly_lamp_buffers=[C.create_string_buffer(5280*20) for _ in range(2)]
 display.assembly_lamp_slots=[None,None]
 display.append_lamp_native=lib.deck_append_lamp_reflection
 display.append_lamp_native.argtypes=[C.c_void_p,C.c_int,C.c_int]+[C.c_double]*4+[C.c_int];display.append_lamp_native.restype=C.c_int
 if hasattr(lib,'deck_shared_support'):
  display.shared_support_native=lib.deck_shared_support
  display.shared_support_native.argtypes=[C.c_void_p,C.c_int]+[C.c_double]*5+[C.c_int]
  display.shared_support_native.restype=C.c_int
 display.assembly_lamp_ready=True
 display.renderer_info['lamp_alignment']='per-deck source aperture / fixed world illumination'

def strobes(display,g,angle,bottom,label,pixel,overview=True):
 theme,side=label.split('/');project=g.overview_project if overview else g.project;cx,cy=project(0,0);zoom=g.actual_zoom(0 if overview else 1)
 index=int(side)-1;buffer=display.assembly_lamp_buffers[index]
 clip=getattr(display,'clip_region',None)
 native=display.assembly_lamp_native
 edges=()
 if clip and hasattr(display,'clipped_lamp_native'):
  native=display.clipped_lamp_native
  edges=(clip[0],clip[0]+clip[2])
 key=(native,edges,struct.pack('=5di',cx,cy,g.px*zoom,g.py*zoom,angle,int(bottom)),label,pixel)
 slot=display.assembly_lamp_slots[index]
 if slot is not None and slot[0]==key:return buffer,slot[1]
 n=native(buffer,5280,cx,cy,g.px*zoom,g.py*zoom,angle,34,int(bottom),THEMES.index(theme)*2+index,int(pixel),*edges)
 if n<0:raise RuntimeError('Invalid assembly strobe geometry')
 display.assembly_lamp_slots[index]=(key,n)
 return buffer,n
