# SPDX-License-Identifier: MIT
"""Painter-order and bounded-buffer checks for adjacent font draws."""
import ctypes as C
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Display,Vertex,Rect

class Tests(unittest.TestCase):
    def display(self,capacity=8192,fail=False):
        d=Display.__new__(Display);d.renderer=None;d.font_texture=1
        d.pending=[];d.pending_color=None;d.text_buffer=(Vertex*capacity)();d.text_count=0;d.text_runs=[]
        calls=[]
        def geometry(renderer,texture,vertices,count,*args):
            calls.append(('geometry',texture,C.string_at(vertices,count*C.sizeof(Vertex))))
            return -1 if fail else 0
        def copy(renderer,texture,source,target):
            v=C.cast(target,C.POINTER(Rect)).contents;calls.append(('copy',v.x,v.y,v.w,v.h));return 0
        d.geometry_text=geometry
        d.s=SimpleNamespace(SDL_SetRenderDrawColor=lambda *args:None,
                            SDL_RenderFillRects=lambda *args:calls.append(('rect',)),
                            SDL_SetTextureColorMod=lambda *args:None,SDL_RenderCopy=copy)
        return d,calls
    def test_adjacent_colors_share_one_draw_and_rectangles_keep_painter_order(self):
        d,calls=self.display();d.rect(0,0,50,50,(0,0,0))
        d.text(10,20,'AB',(10,20,30),1);d.text(10,20,'C',(40,50,60),2)
        self.assertEqual(calls,[('rect',)])
        d.rect(0,0,20,20,(0,0,0));d.flush()
        self.assertEqual([c[0] for c in calls],['rect','geometry','rect'])
        v=(Vertex*18).from_buffer_copy(calls[1][2]);self.assertEqual((v[0].x,v[0].y),(10,20))
        self.assertEqual((v[0].r,v[0].g,v[0].b),(10,20,30))
        self.assertEqual((v[12].r,v[12].g,v[12].b),(40,50,60))
        self.assertEqual(d.text_count,0)
    def test_capacity_flush_and_oversized_run_preserve_every_glyph(self):
        d,calls=self.display(capacity=12)
        for word in ('AB','C','DEFG','H'):d.text(0,0,word,(1,2,3),1)
        d.flush()
        self.assertEqual([len(c[2])//C.sizeof(Vertex)//6 for c in calls],[2,1,4,1])
        self.assertEqual(len(d.text_buffer),12)
    def test_failed_batch_replays_all_runs_and_disables_geometry_safely(self):
        d,calls=self.display(fail=True)
        d.text(10,20,'AB',(10,20,30),1);d.text(50,60,'C',(40,50,60),2)
        # A failed font flush must let the following artwork use its fallback.
        self.assertFalse(d.textured_vertices(2,(Vertex*6)(),6))
        self.assertEqual([c[0] for c in calls],['geometry','copy','copy','copy'])
        self.assertEqual([(c[1],c[2]) for c in calls[1:]],[(10,20),(16,20),(50,60)])
        self.assertIsNone(d.geometry_text);self.assertEqual(d.text_count,0)
        d.text(0,0,'D',(1,2,3),1);self.assertEqual(calls[-1][0],'copy')


class Pixels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import ctypes.util,os
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable')
        cls.previous={k:os.environ.get(k) for k in ('SDL_VIDEODRIVER','SDL_RENDER_DRIVER','GR2_SDL_LIBRARY')}
        os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library)
    @classmethod
    def tearDownClass(cls):
        import os
        for key,value in cls.previous.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    def test_batch_pixels_match_immediate_font_draws_through_clip_and_opacity(self):
        from tempfile import TemporaryDirectory
        from types import MethodType
        from display import text_vertices
        def immediate(d,x,y,text,color,scale):
            d.flush();vertices=text_vertices(int(x),int(y),str(text).upper(),scale,color)
            self.assertEqual(d.geometry_text(d.renderer,d.font_texture,vertices,len(vertices),None,0),0)
        d=Display();d.deck_colors=((90,210,180),(230,140,80));normal=d.text_run
        try:
            with TemporaryDirectory() as root:
                for opacity in (0,.4,1):
                    for fine in (False,True):
                        pixels=[]
                        for method in (MethodType(immediate,d),normal):
                            d.text_run=method;d.clear();d.rect(0,0,1024,600,(130,150,180))
                            d.text(30,40,'DECK 1 + DECK 2',(250,250,250),2)
                            d.text(34,43,'OVERLAP',(40,70,100),1.5)
                            d.rect(60,40,25,20,(80,20,10))
                            with d.clip((42,50,400,200)):
                                d.text(20,54,'CLIPPED / 0.0DB',(30,210,80),2)
                                with d.opacity(opacity):
                                    d.rect(0,0,1024,600,(20,30,40))
                                    for i in range(80):d.text((i%8)*70,(i//8)*16,'SHIFT' if fine else 'HIGH',(180,90,120),1)
                                    d.alpha_rect(40,70,70,15,(40,80,140),130)
                                    d.text(45,76,'LAST',(255,210,80),1)
                            d.text(450,90,'OUTSIDE / BOTH DECKS',(90,180,210),2)
                            path=Path(root)/'frame.ppm';d.screenshot(path);pixels.append(path.read_bytes())
                        self.assertEqual(pixels[0],pixels[1])
        finally:d.close()

if __name__=='__main__':unittest.main()
