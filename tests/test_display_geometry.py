# SPDX-License-Identifier: MIT
from pathlib import Path
import ctypes as C
import hashlib
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import text_vertices,text_quads,Vertex,Display,FloatRect,Rect,clipped_texture_polygon,GLYPHS
from tempfile import TemporaryDirectory
from types import SimpleNamespace
class Tests(unittest.TestCase):
    def test_software_chassis_copies_share_uvs_and_omit_hidden_center(self):
        d=Display.__new__(Display);d.renderer=None;d.renderer_info={'name':'software'}
        d.texture_sizes={1:(453,360)};d.clip_region=None;d.flush=lambda:None;runs=[]
        vertices=(Vertex*216)()
        for i,(x,y,u,v) in enumerate(((677,300,355/453,170/360),(775,300,1,170/360),(775,352,1,222/360))):
            vertices[i]=Vertex(x,y,255,255,255,255,u,v)
        def copy(renderer,texture,source,target):
            s=C.cast(source,C.POINTER(Rect)).contents;t=C.cast(target,C.POINTER(FloatRect)).contents
            runs.append((s.x,s.y,s.w,s.h))
            self.assertAlmostEqual(t.x,322+s.x,places=3);self.assertAlmostEqual(t.y,130+s.y,places=3)
            return 0
        d.s=SimpleNamespace(SDL_RenderCopyF=copy)
        self.assertTrue(d.textured_chassis(1,vertices,216));self.assertEqual(len(runs),4)
        def count(x,y):return sum(sx<=x<sx+w and sy<=y<sy+h for sx,sy,w,h in runs)
        for x,y in ((0,0),(452,359),(50,180),(400,180),(190,20),(190,340)):
            self.assertGreater(count(x,y),0)
        self.assertEqual(count(190,170),0)
        self.assertGreater(count(80,20),1) # No rounding seam between copies.

    def test_rotated_label_clipping_retains_affine_uvs(self):
        points=((-10,50),(50,-10),(110,50),(50,110));before=tuple(points)
        polygon=clipped_texture_polygon(points,(0,0,100,100))
        self.assertEqual(len(polygon),8);self.assertEqual(points,before)
        for x,y,u,v in polygon:
            self.assertTrue(0<=x<=100 and 0<=y<=100)
            self.assertAlmostEqual(u,(x-y+60)/120)
            self.assertAlmostEqual(v,(x+y-40)/120)
        huge=((-100,-100),(200,-100),(200,200),(-100,200))
        self.assertEqual(len(clipped_texture_polygon(huge,(0,0,100,100))),4)

    def test_extreme_zoom_crops_source_before_scaling_without_camera_drift(self):
        d=Display.__new__(Display);d.renderer=None;d.flush=lambda:None;d.texture_sizes={1:(2048,2048)};runs=[]
        def copy(renderer,texture,source,target):
            s=C.cast(source,C.POINTER(Rect)).contents;t=C.cast(target,C.POINTER(FloatRect)).contents
            runs.append(((s.x,s.y,s.w,s.h),(t.x,t.y,t.w,t.h)));return 0
        d.s=SimpleNamespace(SDL_RenderCopyF=copy)
        x,y,w,h=-10000.25,-10000.5,20000.5,20001.
        self.assertTrue(d.textured_quad(1,((x,y),(x+w,y),(x+w,y+h),(x,y+h))))
        source,target=runs[0]
        self.assertLess(source[2],120);self.assertLess(source[3],70)
        self.assertLess(target[2],1045);self.assertLess(target[3],621)
        self.assertAlmostEqual(target[0],x+source[0]/2048*w,places=3)
        self.assertAlmostEqual(target[1],y+source[1]/2048*h,places=3)

    def test_clipped_world_surface_keeps_fractional_camera_coordinates(self):
        d=Display.__new__(Display);d.renderer=None;d.flush=lambda:None;runs=[];mods=[]
        def copy(renderer,texture,source,target):
            r=C.cast(target,C.POINTER(FloatRect)).contents
            runs.append((r.x,r.y,r.w,r.h));return 0
        d.s=SimpleNamespace(SDL_RenderCopyF=copy,SDL_SetTextureColorMod=lambda _,*rgb:mods.append(rgb))
        points=((-100.125,-200.5),(1200.375,-200.5),(1200.375,840.75),(-100.125,840.75))
        self.assertTrue(d.textured_quad(None,points,(20,30,40)))
        self.assertEqual(runs,[(-100.125,-200.5,1300.5,1041.25)])
        self.assertEqual(mods,[(20,30,40),(255,255,255)])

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
        wrapped=text_vertices(0,0,'A',1,(-1,256,511))
        self.assertEqual((wrapped[0].r,wrapped[0].g,wrapped[0].b,wrapped[0].a),(255,0,255,255))
    def test_scalar_text_mesh_has_bounded_python_ownership(self):
        for text in ('+314.2% SPEED','DECK 2 / FILE '*12):
            mesh=text_vertices(17,89,text,1.5,(93,211,183))
            # A scalar mesh may retain a backing buffer, but it must not
            # build a Python ownership graph proportional to vertex count.
            self.assertLessEqual(len(mesh._objects or {}),1)
    def test_text_vertex_bytes_match_preoptimization_reference(self):
        digest=hashlib.sha256()
        # Keep the original byte fixture stable when the font gains new symbols.
        reference="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-+/=%_()?><[] ',;"
        self.assertTrue(set(reference)<=GLYPHS.keys())
        for text in ('+314.2% SPEED','DECK 1 / FILE','', '? \N{SNOWMAN}', reference):
            for scale in (1,1.5,2,2.25):
                for x,y in ((0,0),(-13,511),(1023,-17)):
                    for color in ((0,0,0),(255,128,200)):
                        digest.update(bytes(text_vertices(x,y,text,scale,color)))
        self.assertEqual(digest.hexdigest(),'f28f8e873c814ac4b331cee3eee8b16d55bd94276a336d86974f366dfe9f5356')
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
