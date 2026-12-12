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
            self.assertIn('RECORD INPUT',seen);self.assertIn('INPUT GAIN',seen)
            self.assertFalse(any(value in ('TOP1','TOP2','RIGHT1','RIGHT2') for value in seen))
            self.assertFalse(any(value.startswith(('PCH','XFADE','MOTOR ON')) for value in seen))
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
