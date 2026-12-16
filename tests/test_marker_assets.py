# SPDX-License-Identifier: MIT
from pathlib import Path
import ctypes as C
import math
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Vertex
from marker_assets import prepare,draw,corners,TEXTURE_BYTES
from scratch_markers import MARKER_POSITIONS,MARKER_STYLES,marker_radii


class Drawing:
    geometry_text=True
    def __init__(self):self.uploads=[];self.batches=[]
    def texture(self,w,h,pixels,linear):
        self.uploads.append((w,h,bytes(pixels),linear));return object()
    def textured_vertices(self,texture,buffer,count):
        self.batches.append([(v.x,v.y,v.u,v.v) for v in buffer[:count]]);return True


class Tests(unittest.TestCase):
    def test_startup_atlas_is_bounded_transparent_and_uploaded_only_once(self):
        d=Drawing();prepare(d);prepare(d)
        self.assertEqual(len(d.uploads),1)
        w,h,raw,linear=d.uploads[0]
        self.assertEqual((w,h,len(raw),linear),(640,256,TEXTURE_BYTES,True))
        self.assertLessEqual(TEXTURE_BYTES,1024**2)
        for tile in range(5):
            self.assertTrue(any(raw[(y*w+tile*128+64)*4+3]>200 for y in range(4,252)))
            self.assertTrue(all(raw[(y*w+tile*128)*4+3]==0 for y in range(h)))
        self.assertTrue(all(raw[x*4+3]==0 for x in range(w)))
    def test_every_style_stays_inside_radial_placement_at_every_size_and_rotation(self):
        for radius in (87.3,125.4,150.8):
            for position in MARKER_POSITIONS:
                inner,outer=marker_radii(radius,min(60,radius*.5),position)
                for style in MARKER_STYLES:
                    for angle in (0,.217,math.pi/2,2.413,math.tau):
                        points=corners(radius,inner,outer,style,angle)
                        for x,y in points:
                            self.assertGreaterEqual(math.hypot(x,y),inner-1e-8)
                            self.assertLessEqual(math.hypot(x,y),outer+1e-8)
                        wrapped=corners(radius,inner,outer,style,angle+math.tau)
                        for a,b in zip(points,wrapped):
                            for x,y in zip(a,b):self.assertAlmostEqual(x,y,places=8)
    def test_all_markers_share_one_batch_reuse_storage_and_rotate_with_the_record(self):
        d=Drawing();prepare(d);buffer=d.marker_vertices
        project=lambda x,y:(x*1.7+512,y*.9+300)
        with patch.object(Path,'read_bytes',side_effect=AssertionError('frame-time artwork read')):
            for style in MARKER_STYLES:
                for count in (0,1,4,8):
                    for angle in (0,.37,math.pi):
                        before=len(d.batches)
                        self.assertTrue(draw(d,project,150.8,114.6,144.7,angle,count,style))
                        self.assertIs(d.marker_vertices,buffer)
                        self.assertEqual(len(d.batches)-before,int(count>0))
                        if not count:continue
                        self.assertEqual(len(d.batches[-1]),count*6)
                        for marker in range(count):
                            expected=[project(x,y) for x,y in corners(150.8,114.6,144.7,style,angle+marker*math.tau/count)]
                            for j,k in enumerate((0,1,2,0,2,3)):
                                actual=d.batches[-1][marker*6+j]
                                self.assertAlmostEqual(actual[0],expected[k][0],places=4)
                                self.assertAlmostEqual(actual[1],expected[k][1],places=4)
                                self.assertTrue(0<actual[2]<1 and 0<actual[3]<1)
    def test_corrupt_or_overlong_atlas_is_rejected(self):
        import tempfile,zlib
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,CUTGLASS_THEME_ART_PATH=folder):
            path=Path(folder)/'scratch-markers.argb.z'
            for raw in (bytes(TEXTURE_BYTES-1),bytes(TEXTURE_BYTES+1)):
                path.write_bytes(zlib.compress(raw))
                with self.assertRaises(ValueError):prepare(Drawing())
    def test_unsupported_geometry_retains_compatibility_renderer(self):
        d=Drawing();d.geometry_text=False
        with patch.object(Path,'read_bytes',side_effect=AssertionError('unsupported upload')):prepare(d)
        self.assertFalse(draw(d,lambda x,y:(x,y),150.8,110,140,0,1,'LINE'))

if __name__=='__main__':unittest.main()
