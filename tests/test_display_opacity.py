# SPDX-License-Identifier: MIT
"""Numerical SDL software compositing; no instrument/audio devices are opened."""
import ctypes.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Display

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable; native builder installs the software test dependency')
        cls.previous={k:os.environ.get(k) for k in ('SDL_VIDEODRIVER','SDL_RENDER_DRIVER','GR2_SDL_LIBRARY')}
        os.environ.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',GR2_SDL_LIBRARY=library)
    @classmethod
    def tearDownClass(cls):
        for key,value in cls.previous.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    def test_settings_renders_readable_cards_without_performance_bars(self):
        from controls import Controls
        from cutglass import draw
        from types import SimpleNamespace
        class Audio:
            def set(self,*args):pass
        d=Display();c=Controls(Audio(),lambda _:None);c.change_view(2)
        seen=[];original=d.text
        def text(x,y,value,*args):seen.append(str(value));return original(x,y,value,*args)
        d.text=text
        try:
            draw(d,c,SimpleNamespace(),0)
            self.assertIn('INPUT SOURCE',seen);self.assertIn('INPUT GAIN',seen)
            self.assertFalse(any(value in ('TOP1','TOP2','RIGHT1','RIGHT2') for value in seen))
            self.assertFalse(any(value.startswith(('PCH','XFADE','MOTOR ON')) for value in seen))
        finally:d.close()
    def test_files_track_value_wraps_within_its_settings_card(self):
        from controls import Controls
        from cutglass import draw
        from types import SimpleNamespace
        class Audio:
            def set(self,*args):pass
        d=Display();c=Controls(Audio(),lambda _:None);c.change_view(2);c.settings_category(6)
        c.file_info.update(names=('A VERY LONG SYNTHETIC TRACK NAME THAT MUST FIT THE CARD.wav',),selected=0)
        seen=[];original=d.text
        def text(x,y,value,color,scale=2):seen.append((x,y,str(value),scale));return original(x,y,value,color,scale)
        d.text=text
        try:
            draw(d,c,SimpleNamespace(),0)
            lines=[(x,y,value,scale) for x,y,value,scale in seen if x==638 and y in (132,154)]
            self.assertEqual(len(lines),2)
            for x,y,value,scale in lines:self.assertLessEqual(x+len(value)*6*scale,978)
        finally:d.close()
    def test_scene_clip_matches_pixels_and_restores_after_nested_draws(self):
        d=Display()
        try:
            d.palette['background']=(0,0,0);d.clear()
            with d.clip((0,0,20,20)):
                d.rect(0,0,40,40,(200,0,0))
                with d.clip((5,5,5,5)):d.rect(0,0,40,40,(0,0,200))
                d.rect(15,15,2,2,(0,200,0))
            with self.assertRaises(ValueError):
                with d.clip((0,0,1,1)):raise ValueError('Interrupted scene')
            d.rect(30,30,2,2,(200,200,200))
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/'clip.ppm';d.screenshot(path);raw=path.read_bytes().split(b'\n255\n',1)[1]
                def pixel(x,y):return tuple(raw[(y*1024+x)*3:(y*1024+x)*3+3])
                self.assertEqual(pixel(1,1),(200,0,0));self.assertEqual(pixel(6,6),(0,0,200))
                self.assertEqual(pixel(16,16),(0,200,0));self.assertEqual(pixel(25,25),(0,0,0))
                self.assertEqual(pixel(31,31),(200,200,200))
        finally:d.close()

    def test_combined_overlays_reveal_each_deck_instead_of_empty_reserved_space(self):
        from controls import Controls
        from session_controls import SessionControls
        from cutglass import draw
        from types import SimpleNamespace
        from unittest.mock import patch
        class Audio:
            def set(self,*args):pass
        colors=((190,120,60),(70,140,210));overlay=(30,50,70)
        class Artwork:
            def draw(self,d,g,*args,**kwargs):
                index=int(kwargs['label'].rsplit('/',1)[1])-1
                d.rect(0,64,1024,536,colors[index])
        d=Display()
        controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
        router=SessionControls(controllers);router.choose_view(2)
        state=SimpleNamespace(rotation=0,platter_rotation=0)
        d.artwork_cache={c.geometry.size:Artwork() for c in controllers}
        try:
            for layout in ('HORIZONTAL','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R','OFF'):
                for c in controllers:
                    c.monitor_layout=layout;c.monitor_decks=controllers;c.deck_states=(state,state)
                split=sum(controllers[0].content_bounds)/2
                # The bottom readouts and side/horizontal monitor lanes are
                # touch-through overlays, including at the former clip edges.
                points=[(20,590),(990,590)]
                if layout=='HORIZONTAL':points += [(20,500),(990,500)]
                if layout=='VERTICAL L/R':points += [(20,300),(990,300)]
                elif layout.startswith('VERTICAL'):
                    points += [(20 if layout.endswith('LEFT') else 990,300)]
                for amount in (0,.5,1):
                    with self.subTest(layout=layout,opacity=amount):
                        controllers[0].values['scope_opacity']=amount
                        with patch('cutglass.draw_readouts',side_effect=lambda d,*_:d.rect(0,64,1024,536,overlay)):
                            draw(d,controllers[0],state,0)
                        with tempfile.TemporaryDirectory() as root:
                            path=Path(root)/'combined.ppm';d.screenshot(path)
                            raw=path.read_bytes().split(b'\n255\n',1)[1]
                        for x,y in points:
                            actual=tuple(raw[(y*1024+x)*3:(y*1024+x)*3+3])
                            base=colors[int(x>=split)]
                            expected=tuple(round(a*(1-amount)+b*amount) for a,b in zip(base,overlay))
                            self.assertTrue(all(abs(a-b)<=1 for a,b in zip(actual,expected)),(x,y,actual,expected))
        finally:d.close()

    def test_group_opacity_is_uniform_and_restores_canvas_after_exception(self):
        d=Display()
        try:
            d.palette['background']=(10,20,30);d.clear()
            with d.opacity(.5):
                d.rect(0,0,100,100,(210,100,50))
                d.rect(20,20,20,20,(210,100,50))
            # Overlap must not apply opacity twice. An unrelated canvas pixel
            # must remain unchanged, and an aborted layer must restore drawing.
            with self.assertRaises(ValueError):
                with d.opacity(.25):raise ValueError('Interrupted monitor draw')
            d.rect(200,200,2,2,(70,80,90))
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/'screen.ppm';d.screenshot(path)
                data=path.read_bytes().split(b'\n',3)[3]
                pixel=lambda x,y:tuple(data[(y*1024+x)*3:(y*1024+x)*3+3])
                for position in ((5,5),(25,25)):
                    self.assertTrue(all(abs(a-b)<=1 for a,b in zip(pixel(*position),(110,60,40))))
                self.assertEqual(pixel(150,150),(10,20,30))
                self.assertEqual(pixel(200,200),(70,80,90))
        finally:d.close()
