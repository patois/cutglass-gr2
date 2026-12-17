# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import json
import os
import sys
import unittest
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from cap_art import bounds,_load
from palette import THEMES,RETAINED_THEMES

class Tests(unittest.TestCase):
 def test_frozen_complete_states_are_exact_for_all_36_deck_identities(self):
  source=Path(__file__).resolve().parents[1]/'app/theme_art/approved-controls'
  manifest=json.loads((source/'provenance.json').read_text());self.assertTrue(manifest['owner_approved'])
  self.assertEqual(len(manifest['files']),36)
  for theme in RETAINED_THEMES:
   for index in (0,1):
    info=manifest['files'][f'{theme.lower()}-{index+1}.png']
    self.assertEqual(hashlib.sha256((source/f'{theme.lower()}-{index+1}.png').read_bytes()).hexdigest(),info['sha256'])
    self.assertEqual(hashlib.sha256(bytes(_load(theme,index))).hexdigest(),info['pixel_sha256'])
    pixels=_load(theme,index)
    self.assertTrue(any(pixels[y*224+x]!=pixels[y*224+x+112] for y in range(112) for x in range(112)))
   self.assertEqual(bounds(theme,0),bounds(theme,1))
 def test_complete_recess_bounds_keep_case_rim_and_peer_clearance(self):
  from theme_layouts import layout
  from deck_scene import BASE
  for theme in THEMES:
   for index in (0,1):
    box=(layout(theme,index) or {'box':BASE})['box'];buttons=bounds(theme,index)
    for x,y,w,h in buttons:
     self.assertGreaterEqual(x-166,10);self.assertGreaterEqual(box[0]+box[2]-x-w,4)
    self.assertGreater(buttons[1][1]-buttons[0][1]-buttons[0][3],8)
if __name__=='__main__':unittest.main()
