#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline asset/geometry gates; no instrument performance claims."""
import argparse
import hashlib
import math
from pathlib import Path
import sys
import unittest
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent))
from render import controls,material_key,THEMES,layout,BASE
ROOT=Path(__file__).resolve().parents[2]
ASSETS=ROOT/'build/appearance-prototype/assets'

class Checks(unittest.TestCase):
    def test_exact_studies_preserved(self):
        expected={'demos/held-controls-preview.html':'7444ad0ad7f533c8222a36b49f68ea8acdf6000d895ef16b1a0e1e5d23aa4839','demos/theme-concepts/held-controls-v2.png':'b9323e90daf1a05cf7edc8d9069a06be84e7d70c6fcee941bd975cdb1d61c54a','demos/theme-concepts/held-controls-originals-v2.png':'3703531f29d2eb0c8f66697e4b7805fe06ce9a98e3dbcf91c591f4beb841ada3'}
        for path,digest in expected.items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)

    def test_all_decks_complete_assemblies_clear_rim_pitch_case_and_each_other(self):
        for theme in THEMES:
            self.assertEqual(controls(theme,0),controls(theme,1))
            for deck in (0,1):
                record=layout(theme,deck);bx,by,bw,bh=record['box'] if record else BASE
                bounds=controls(theme,deck)
                for n,(x,y,w,h) in enumerate(bounds):
                    # Rectangle includes complete sprite, recess, edge and shadow.
                    closest_y=max(y,min(0,y+h));distance=math.hypot(x,closest_y)
                    self.assertGreaterEqual(distance-166,10)
                    self.assertGreaterEqual(bx+bw-x-w,4)
                    self.assertGreater(y,by+10);self.assertLess(y+h,by+bh-10)
                    if n==0:self.assertGreater(bounds[1][1]-(y+h),8)
                    if record:self.assertGreater(record['slot'][1]-(y+h),15)
                    key=material_key(theme,deck,n).lower();name='rev' if n else 'fwd'
                    up=Image.open(ASSETS/f'{key}-{name}-0.png');down=Image.open(ASSETS/f'{key}-{name}-1.png')
                    self.assertEqual(up.size,down.size)
                    a=np.asarray(up);b=np.asarray(down)
                    self.assertGreater(np.mean(np.abs(a[:,:,:3].astype(float)-b[:,:,:3].astype(float))),2)
                    # Transparent exteriors and complete opaque material faces.
                    self.assertGreater((a[:,:,3]==0).sum(),20)
                    self.assertTrue(np.all(a[a.shape[0]//3:2*a.shape[0]//3,a.shape[1]//3:2*a.shape[1]//3,3]==255))

    def test_neutral_black_and_no_painted_directional_glare(self):
        n=352;yy,xx=np.mgrid[:n,:n];x=(xx+.5)*2.08/n-1.04;y=(yy+.5)*2.08/n-1.04;r=np.hypot(x,y);a=np.arctan2(y,x)
        for theme in THEMES:
            for deck in (1,2):
                pixels=np.asarray(Image.open(ASSETS/f'{theme.lower()}-{deck}-material.png'))
                black=pixels[:,n*2:,:3]
                self.assertTrue(np.array_equal(black[:,:,0],black[:,:,1]))
                self.assertTrue(np.array_equal(black[:,:,1],black[:,:,2]))
                body=pixels[:,n:n*2,:3].mean(2);means=[]
                for angle in np.linspace(-math.pi,math.pi,17)[:-1]:
                    mask=(r>.48)&(r<.93)&(np.abs(np.angle(np.exp(1j*(a-angle))))<.15)
                    means.append(float(body[mask].mean()))
                self.assertLess(max(means)-min(means),1.6,(theme,deck,means))

if __name__=='__main__':unittest.main(verbosity=2)
