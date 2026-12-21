# SPDX-License-Identifier: MIT
"""Whole-frame equality for bounded live monitor/bar compositing."""
import ctypes as C
import ctypes.util
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from audio import Status
from controls import Controls
from cutglass import draw_readouts
from display import Display
from geometry import MONITOR_LAYOUTS
from palette import deck_palette
from test_controls import Audio


class WaveAudio(Audio):
    def scopes(self,count,columns,**kwargs):
        peaks=(C.c_int16*(columns*4))(*(round(30000*math.sin(i*.07)) for i in range(columns*4)))
        return None,peaks,SimpleNamespace(written=9999,vinyl_head=7000,cue_valid=True,cue_position=7200)
    def scope_points(self,peaks,channel,left,baseline,gain,minimum,maximum,vertical=False):
        coordinates=[]
        for i in range(len(peaks)//4):
            for side in range(2):
                point=(left+i,int(max(minimum,min(maximum,baseline-peaks[i*4+channel*2+side]/32768*gain))))
                coordinates.extend(point[::-1] if vertical else point)
        return (C.c_int32*len(coordinates))(*coordinates)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        library=ctypes.util.find_library('SDL2-2.0')
        if not library:raise unittest.SkipTest('SDL2 unavailable')
        cls.environment=patch.dict(os.environ,dict(
            SDL_VIDEODRIVER=os.environ.get('CUTGLASS_TEST_VIDEO_DRIVER','dummy'),
            SDL_RENDER_DRIVER=os.environ.get('CUTGLASS_TEST_RENDERER','software'),
            GR2_SDL_LIBRARY=library))
        cls.environment.start()
    @classmethod
    def tearDownClass(cls):cls.environment.stop()
    def test_all_layouts_styles_bars_opacities_and_feedback_match(self):
        d=Display();self.addCleanup(d.close)
        decks=[Controls(WaveAudio(),lambda _:None) for _ in range(2)]
        c=decks[0];c.monitor_decks=decks;c.beat_values=((123.4,1),(98.7,1))
        s=Status();s.playing=1;s.velocity=1;s.reduction_db=1.2;s.limiting=1
        for i,deck in enumerate(decks):
            deck.deck_index=i;deck.file_info.update(mode=True,names=('SYNTHETIC TRACK',),current=0,logical_position=123456,end=9999)
            deck.beats=True;deck.values['scope_time']=65536
        def image(bounded,opacity):
            c.values["scope_opacity"]=opacity
            from menu_cache import OverlayCache
            if not hasattr(d,'test_cache'):d.test_cache=OverlayCache(d,name='fader',opaque=True)
            d.fader_cache=d.test_cache if bounded else None
            d.palette['background']=(71,113,151);d.clear()
            with (d.readout_opacity(opacity,c) if bounded else d.opacity(opacity)):
                draw_readouts(d,c,s,deck_palette(c.theme))
            d.flush();pixels=(C.c_uint32*(1024*600))()
            self.assertEqual(d.s.SDL_RenderReadPixels(d.renderer,None,0x16362004,pixels,4096),0)
            return bytes(pixels)
        warning=dict(tag='END',text='00:01',pulse=True,warning=True)
        with patch('monitors.waiting_source',return_value=True),patch('monitors.track_warning',return_value=warning):
            for theme in ('SILVER','PAPER'):
                c.theme=theme
                for layout in MONITOR_LAYOUTS:
                    c.monitor_layout=layout
                    for quality in ('PERFORMANCE','FULL'):
                        c.visual_quality=quality
                        for fader,transport in ((False,False),(False,True),(True,False),(True,True)):
                            c.fader_bar=fader;c.transport_bar=transport
                            for opacity in (.01,.4449072297567816,1):
                                with self.subTest(theme=theme,layout=layout,quality=quality,bars=(fader,transport),opacity=opacity):
                                    reference=image(False,opacity)
                                    self.assertEqual(reference,image(True,opacity))
                                    self.assertEqual(reference,image(True,opacity))
        if d.test_cache.texture:self.assertGreater(d.test_cache.hits,0)
