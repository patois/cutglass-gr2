# SPDX-License-Identifier: MIT
from pathlib import Path
import ctypes as C
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import text_vertices,text_quads,Vertex,Display
from tempfile import TemporaryDirectory
from types import SimpleNamespace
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
    def test_screenshot_channel_order_and_complete_atomic_file(self):
        d=Display.__new__(Display);d.renderer=None;d.flush=lambda:None
        def read(renderer,rect,format,pixels,pitch):
            pixels[0]=0x00123456;pixels[1]=0x00ff0000;pixels[2]=0x0000ff00;pixels[3]=0x000000ff
            pixels[-1]=0x00abcdef
            return 0
        d.s=SimpleNamespace(SDL_RenderReadPixels=read)
        with TemporaryDirectory() as root:
            path=Path(root)/'screen.ppm';path.write_bytes(b'old')
            d.screenshot(path);data=path.read_bytes();header=b'P6\n1024 600\n255\n'
            self.assertTrue(data.startswith(header));self.assertEqual(len(data),len(header)+1024*600*3)
            self.assertEqual(data[len(header):len(header)+12],bytes.fromhex('123456ff000000ff000000ff'))
            self.assertEqual(data[-3:],bytes.fromhex('abcdef'));self.assertFalse(path.with_suffix('.tmp').exists())
if __name__=='__main__':unittest.main()
