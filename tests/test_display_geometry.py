# SPDX-License-Identifier: MIT
from pathlib import Path
import ctypes as C
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import text_vertices,text_quads,Vertex
class Tests(unittest.TestCase):
    def test_text_mesh_matches_existing_glyph_extents(self):
        self.assertEqual(C.sizeof(Vertex),20)
        for scale in (1,2):
            mesh=text_vertices(23,81,"VINYL / 3 O'CLOCK",scale,(93,211,183))
            quads=text_quads(23,81,"VINYL / 3 O'CLOCK",scale)
            for i,(source,target) in enumerate(quads):
                group=mesh[i*6:i*6+6]
                self.assertEqual(min(v.x for v in group),target.x)
                self.assertEqual(max(v.x for v in group),target.x+target.w)
                self.assertEqual(max(v.y for v in group),target.y+target.h)
                self.assertTrue(all(0<=v.u<=1 and 0<=v.v<=1 for v in group))
    def test_vertex_color_and_unknown_glyph_fallback(self):
        mesh=text_vertices(0,0,'a',1,(93,211,183))
        self.assertEqual((mesh[0].r,mesh[0].g,mesh[0].b,mesh[0].a),(93,211,183,255))
        self.assertEqual(bytes(mesh),bytes(text_vertices(0,0,'?',1,(93,211,183))))
if __name__=='__main__':unittest.main()
