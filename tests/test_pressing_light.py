# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from pressing_light import CELLS,load
from palette import RETAINED_THEMES as THEMES
class Tests(unittest.TestCase):
 def test_all_approved_source_pairs_survive_preparation_exactly(self):
  source=Path(__file__).resolve().parents[1]/'app/theme_art/approved-pressings'
  manifest=json.loads((source/'provenance.json').read_text());self.assertTrue(manifest['owner_approved'])
  for theme in THEMES:
   for side in (1,2):
    for black in (0,1):
     for part,size in (('albedo',352),('light',248)):
      name=f'{theme.lower()}-{side}-{black}-{part}';raw=bytes(load(name,size));rgba=bytearray(len(raw));rgba[0::4]=raw[2::4];rgba[1::4]=raw[1::4];rgba[2::4]=raw[0::4];rgba[3::4]=raw[3::4]
      self.assertEqual(hashlib.sha256(rgba).hexdigest(),manifest['pixel_sha256'][name+'.png'])
      if black:self.assertEqual(raw[0::4],raw[1::4]);self.assertEqual(raw[1::4],raw[2::4])
 def test_atlas_tiles_have_gutters_and_clear_the_full_resolution_platter(self):
  self.assertGreaterEqual(len(CELLS),74)
  for i,(x,y) in enumerate(CELLS[:74]):
   self.assertTrue(x>=2160 or y>=2160)
   self.assertLess(x+352,4096);self.assertLess(y+352,4096)
   for xx,yy in CELLS[:i]:self.assertTrue(abs(x-xx)>=360 or abs(y-yy)>=360)
class GeometryCacheTests(unittest.TestCase):
 def test_gpu_failure_falls_back_and_subsequent_frames_stay_on_cpu(self):
  from types import SimpleNamespace
  from geometry import Geometry
  p,calls=self.fixture();failures=[];draws=[]
  def fail(*args):failures.append(args);raise RuntimeError('allocation failed')
  p.gpu=SimpleNamespace(enabled=True,draw=fail)
  p.display.profile=dict(surface_prepare_ms=0,surface_submit_ms=0)
  p.display.renderer_info={}
  def draw(texture,vertices,count):draws.append(count);return True
  p.display.textured_vertices=draw
  for _ in range(2):p.draw(Geometry(),'ORBITAL/1',.7,False,True)
  self.assertFalse(p.gpu.enabled);self.assertEqual(len(failures),1)
  self.assertEqual(draws,[10398,10398])
  self.assertIn('allocation failed',p.display.renderer_info['gpu_vinyl'])

 def fixture(self):
  import ctypes as C
  from types import SimpleNamespace
  from pressing_light import Pressings
  calls=[]
  def native(buffer,capacity,*args):
   calls.append(args);C.memset(buffer,42,11000*20);return 9246 if args[-2] else 3486
  def lamp(buffer,capacity,count,*args):
   C.memset(C.addressof(buffer)+count*20,71,1152*20);return count+1152
  d=SimpleNamespace(assembly_lamp_ready=True,append_lamp_native=lamp,flush=lambda:None,
     s=SimpleNamespace(SDL_SetTextureScaleMode=lambda *a:0))
  p=Pressings.__new__(Pressings);p.fn=native;p.display=d;p.pixel=False;p.texture=object()
  p.buffer=C.create_string_buffer(11000*20)
  p.surface_buffers=[C.create_string_buffer(11000*20) for _ in range(2)]
  p.surface_slots=[None,None]
  return p,calls

 def test_full_cache_is_exact_per_deck_and_invalidates_every_input(self):
  import ctypes as C
  p,calls=self.fixture();args=[512.,300.,1.2,1.3,150.8,.7,'ORBITAL/1',False,True]
  a,n=p.vertices(*args);expected=bytes(a)[:n*20]
  self.assertEqual(bytes(p.vertices(*args)[0])[:n*20],expected);self.assertEqual(len(calls),1)
  other=args.copy();other[6]='ORBITAL/2';b,_=p.vertices(*other)
  C.memset(p.buffer,0,11000*20);C.memset(b,0,11000*20)
  self.assertEqual(bytes(p.vertices(*args)[0])[:n*20],expected)
  for index,value in enumerate((513.,301.,1.4,1.5,125.4,-.7,'SUGAR/1',True,False)):
   changed=args.copy();changed[index]=value;before=len(calls);p.vertices(*changed)
   self.assertEqual(len(calls),before+1)
   p.vertices(*args)
  # Signed zero is a distinct native input, even though Python float == merges it.
  args[5]=0.;p.vertices(*args);before=len(calls);args[5]=-0.;p.vertices(*args)
  self.assertEqual(len(calls),before+1)

 def test_performance_keeps_lit_mesh_and_exact_angle_cache(self):
  p,calls=self.fixture();args=[512.,300.,1.2,1.3,150.8,.7,'ORBITAL/1',False,False]
  a,n=p.vertices(*args);self.assertEqual(n,4638);self.assertEqual(len(calls),1)
  self.assertEqual(calls[-1][-2],0)
  self.assertEqual(bytes(p.vertices(*args)[0]),bytes(a));self.assertEqual(len(calls),1)
  args[5]=-.7;p.vertices(*args);self.assertEqual(len(calls),2)
  args[8]=True;p.vertices(*args);self.assertEqual(len(calls),3)
  args[8]=False;p.vertices(*args);self.assertEqual(len(calls),4)

class StrobeCacheTests(unittest.TestCase):
 def test_two_decks_have_independent_exact_strobe_caches(self):
  import ctypes as C
  from types import SimpleNamespace
  from geometry import Geometry
  from lamp_light import strobes
  calls=[]
  def native(buffer,capacity,*args):
   calls.append(args);C.memset(buffer,7+len(calls),60);return 3
  d=SimpleNamespace(assembly_lamp_native=native,assembly_lamp_slots=[None,None],
      assembly_lamp_buffers=[C.create_string_buffer(5280*20) for _ in range(2)])
  g=Geometry();a,n=strobes(d,g,.7,600,'SILVER/1',False);expected=bytes(a)[:n*20]
  strobes(d,g,.3,600,'SILVER/2',False)
  self.assertEqual(bytes(strobes(d,g,.7,600,'SILVER/1',False)[0])[:60],expected)
  self.assertEqual(len(calls),2)
  strobes(d,g,-.7,600,'SILVER/1',False);self.assertEqual(len(calls),3)
  g.pan_x+=1;strobes(d,g,-.7,600,'SILVER/1',False);self.assertEqual(len(calls),4)
  strobes(d,g,-.7,500,'SILVER/1',False);self.assertEqual(len(calls),5)
  strobes(d,g,-.7,500,'SILVER/1',True);self.assertEqual(len(calls),6)
  strobes(d,g,-.7,500,'PAPER/1',True);self.assertEqual(len(calls),7)

if __name__=='__main__':unittest.main()
