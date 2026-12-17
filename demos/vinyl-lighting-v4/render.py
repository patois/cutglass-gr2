#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""All-theme options 1/2/3 through actual application artwork, with no audio."""
import argparse,ctypes as C,ctypes.util,io,json,math,os,sys,subprocess,signal
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'));sys.path.insert(0,str(ROOT/'demos/appearance-redesign'))
os.environ['CUTGLASS_VISUAL_REVIEW']='0'
os.environ['CUTGLASS_THEME_ART_PATH']=str(ROOT/'build/approved-theme-art')
os.environ['GR2_SDL_LIBRARY']=ctypes.util.find_library('SDL2-2.0') or '/opt/homebrew/lib/libSDL2-2.0.dylib'
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_RENDER_DRIVER']='software'
from display import Display
from audio import Audio
from artwork import PhysicalArtwork
from geometry import Geometry
from palette import RETAINED_THEMES as THEMES
from labels import PRESSINGS
import importlib.util
spec=importlib.util.spec_from_file_location('vinyl_geometry_reference',ROOT/'demos/appearance-redesign/render.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
GeometryReference=reference.Renderer

class PriorGraphics:
 def __init__(self,native):self.native=native
 def __getattr__(self,name):
  if name=='deck_pressing_surface_vertices':raise AttributeError(name)
  return getattr(self.native,name)

class Renderer:
 def __init__(self,option):
  self.option=option;self.d=Display();self.a=Audio.__new__(Audio)
  lib=C.CDLL(str(ROOT/'build/appearance-prototype/option4-lighting.dylib'))
  self.a.lib=PriorGraphics(lib) if option==1 else lib;self.d.audio=self.a
  lib.deck_artwork.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]+[C.c_double]*5;lib.deck_vinyl.argtypes=[C.c_void_p,C.c_int,C.c_double]
  self.a.prepare_scratch_markers();self.a.prepare_reference_surface();self.a.prepare_pixel_surface();self.a.prepare_print_surface();self.a.prepare_pixel_strobes()
  if option==1:
   # Use the unchanged original native artwork branches with approved caps.
   self.d.record_atlas_supported=True;self.d.renderer_info['name']='original-renderer-visual-check';self.a.prepare_record_surface()
  self.art={size:PhysicalArtwork(self.d,Geometry(size=size)) for size in (7,10,12)}
  if option==3:
   from pressing_light import load
   prep=lib.option4_prepare;prep.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];prep.restype=C.c_int
   for ti,theme in enumerate(THEMES):
    for deck in (0,1):
     for black in (0,1):assert prep(ti,deck,black,load(f'{theme.lower()}-{deck+1}-{black}-light',248),248)
   fn=lib.option4_surface;fn.argtypes=self.d.pressings.fn.argtypes;fn.restype=C.c_int;self.d.pressings.fn=fn
  self.readback=(C.c_uint32*(1024*600))();self.d.s.SDL_RenderReadPixels.argtypes=[C.c_void_p,C.c_void_p,C.c_uint32,C.c_void_p,C.c_int]
  self.d.palette['background']=(15,17,21)
 def frame(self,theme='RISOGRAPH',angle=0.,full=1,black=0,size=12,view='combined',deck=0,zoom=1.):
  from PIL import Image
  self.d.clear()
  for side in ((0,1) if view=='combined' else (deck,)):
   g=GeometryReference.geometry(self,theme,side,size,view,zoom,'OFF')
   clip=(side*512,34,512,566) if view=='combined' else (0,34,1024,566)
   with self.d.clip(clip):self.art[size].draw(self.d,g,float(angle),float(angle),overview=True,base=True,label=f'{theme}/{side+1}',vinyl_color='BLACK' if black else PRESSINGS[theme][3][side],record_lines=0,visual_quality='FULL' if full else 'PERFORMANCE')
  self.d.flush()
  assert not self.d.s.SDL_RenderReadPixels(self.d.renderer,None,0x16362004,self.readback,4096)
  return Image.frombytes('RGB',(1024,600),C.string_at(self.readback,C.sizeof(self.readback)),'raw','BGRX')
 def close(self):self.d.close()

def clips_one(renderers,out,theme):
 out.mkdir(exist_ok=True,parents=True)
 for full in (0,1):
  for option,r in renderers.items():
   path=out/f'option{option}-{full}.mp4'
   proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1024x600','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
   try:
    for phase in range(54):proc.stdin.write(r.frame(theme=theme,angle=phase*math.tau/54,full=full).tobytes())
   finally:proc.stdin.close()
   if proc.wait():raise RuntimeError('Preview video encoding failed')
   print('Rendered',path.name,flush=True)
   reverse=out/f'option{option}-{full}-reverse.mp4'
   subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(path),'-vf','reverse','-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(reverse)],check=True)
   scratch=out/f'option{option}-{full}-scratch.mp4'
   proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1024x600','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(scratch)],stdin=subprocess.PIPE)
   try:
    for phase in range(54):
     t=phase*math.tau/54;angle=1.1*math.sin(t)+.21*math.sin(t*3)
     proc.stdin.write(r.frame(theme=theme,angle=angle,full=full).tobytes())
   finally:proc.stdin.close()
   if proc.wait():raise RuntimeError('Scratch video encoding failed')
   print('Rendered reverse/scratch',option,full,flush=True)
 for option,r in renderers.items():r.frame(theme=theme,angle=.713).save(out/f'option{option}.png')

def clips(renderers,out,themes):
 for theme in themes:
  print('SCHEME',theme,flush=True);clips_one(renderers,out/theme.lower(),theme)

def serve(renderers,out,port,index_name='index.html'):
 from http.server import BaseHTTPRequestHandler,HTTPServer
 from urllib.parse import urlparse,parse_qs
 @lru_cache(maxsize=24)
 def frame(query):
  q={k:v[0] for k,v in parse_qs(query).items()};option=int(q.pop('option','3'))
  if option not in (1,2,3) or q.keys()-{'theme','angle','full','black','size','view','deck','zoom'}:raise ValueError('Unknown option/argument')
  for name in ('full','black','size','deck'):
   if name in q:q[name]=int(q[name])
  for name in ('angle','zoom'):
   if name in q:q[name]=float(q[name])
  if q.get('theme','RISOGRAPH') not in THEMES:raise ValueError('Unknown scheme')
  if q.get('full',1) not in (0,1) or q.get('black',0) not in (0,1) or q.get('size',12) not in (7,10,12) or q.get('view','combined') not in ('combined','single') or q.get('deck',0) not in (0,1) or not math.isfinite(q.get('angle',0)) or not .5<=q.get('zoom',1)<=2:raise ValueError('Invalid frame')
  image=renderers[option].frame(**q);stream=io.BytesIO();image.save(stream,format='PNG',compress_level=1);return stream.getvalue()
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_GET(self):
   url=urlparse(self.path)
   try:
    if url.path=='/frame.png':data=frame(url.query);kind='image/png'
    elif url.path=='/':data=Path(__file__).with_name(index_name).read_bytes();kind='text/html'
    elif url.path=='/profiles.json':data=Path(__file__).with_name('profiles.json').read_bytes();kind='application/json'
    elif url.path.startswith('/clips/'):
     name=url.path.removeprefix('/clips/')
     if name not in {theme.lower()+'/'+f'option{o}-{f}{suffix}.mp4' for theme in THEMES for o in (1,2,3) for f in (0,1) for suffix in ('','-reverse','-scratch')}:raise ValueError('Unknown clip')
     data=(out/name).read_bytes();kind='video/mp4'
    elif url.path.startswith('/gallery/'):
     name=url.path.removeprefix('/gallery/')
     if name not in {theme.lower()+'/option3.png' for theme in THEMES}:raise ValueError('Unknown gallery image')
     data=(out/name).read_bytes();kind='image/png'
    else:raise ValueError('Unknown path')
    self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
   except (ValueError,FileNotFoundError) as e:self.send_error(400,str(e))
 print(f'Option 3 all-theme lift preview: http://127.0.0.1:{port}',flush=True)
 class PreviewServer(HTTPServer):allow_reuse_address=True
 PreviewServer(('127.0.0.1',port),Handler).serve_forever()

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--clips',action='store_true');p.add_argument('--port',type=int,default=8776);p.add_argument('--theme',choices=THEMES);a=p.parse_args()
 renderers={option:Renderer(option) for option in (1,2,3)};out=ROOT/'build/vinyl-lighting-v4/clips'
 def stop(*_):raise SystemExit(0)
 signal.signal(signal.SIGTERM,stop)
 try:
  if a.clips:clips(renderers,out,(a.theme,) if a.theme else THEMES)
  else:serve(renderers,out,a.port)
 except KeyboardInterrupt:pass
 finally:
  for renderer in renderers.values():renderer.close()
