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
if __name__=='__main__':unittest.main()
