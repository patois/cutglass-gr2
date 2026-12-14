# SPDX-License-Identifier: MIT
from pathlib import Path
import ctypes as C
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from artwork import centered_lettering,record_quad
from geometry import Geometry

class Tests(unittest.TestCase):
    def test_record_and_rotating_label_share_spindle_without_pixel_rounding(self):
        for zoom in (.08,.16,1,2.4):
            g=Geometry(width_mm=153.6,height_mm=90,overview_zoom=zoom,pan_x=161.041,pan_y=-32.332)
            spindle=g.overview_project(0,0)
            for extent in (180,50*108/104):
                for angle in (0,.217,math.pi/2,2.413,math.tau):
                    quad=record_quad(g.overview_project,extent,angle)
                    for axis in (0,1):
                        self.assertAlmostEqual(sum(p[axis] for p in quad)/4,spindle[axis],places=9)
                        self.assertAlmostEqual((quad[0][axis]+quad[2][axis])/2,spindle[axis],places=9)
    def test_all_theme_pressings_are_unique_with_transparent_spindle_and_border(self):
        import hashlib
        from labels import PRESSINGS,label_pixels
        hashes=set()
        for theme in PRESSINGS:
            for index in (0,1):
                pixels=label_pixels(theme,index)
                self.assertEqual(pixels[108*216+108],0)
                self.assertEqual(pixels[0],0)
                self.assertNotEqual(pixels[108*216+170],0)
                digest=hashlib.sha256(bytes(pixels)).hexdigest()
                self.assertNotIn(digest,hashes);hashes.add(digest)
        self.assertEqual(len(hashes),2*len(PRESSINGS))

    def test_original_paper_sleeves_are_retained_beside_the_new_version(self):
        import hashlib
        from labels import label_pixels,vinyl_color
        expected=('a2fd56ce3644f579a408644b60d4b6fb5587e97ca21c25e8c7a0309ebdd8f28d',
                  'e5bea7f9fbad12a93b62bafe860cf286608415c0cc3043ba35276a6ae53816c5')
        for index,digest in enumerate(expected):
            self.assertEqual(hashlib.sha256(bytes(label_pixels('PAPER',index))).hexdigest(),digest)
            self.assertNotEqual(bytes(label_pixels('PAPER',index)),bytes(label_pixels('PAPER II',index)))
            self.assertEqual(vinyl_color('PAPER',index),('BLACK','RUBY')[index])
            self.assertEqual(vinyl_color('PAPER II',index),'BLACK')

    def test_lettering_uses_visible_ink_bounds(self):
        for text,scale in (('CUTGLASS',2),('DIRECT DRIVE',1),('MIDNIGHT CUTS',1),('WHITE / 004',1),('CONTINUOUS',1)):
            pixels=(C.c_uint32*(216*40))()
            centered_lettering(pixels,216,40,4,text,(20,30,40),scale)
            xs=[i%216 for i,value in enumerate(pixels) if value]
            self.assertLessEqual(abs((min(xs)+max(xs))/2-107.5),.5)

if __name__=='__main__':unittest.main()
