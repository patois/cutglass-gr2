# SPDX-License-Identifier: MIT
import ctypes as C
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from artwork import draw_paper,record_quad,overview_paper
from audio import Audio,WaveInfo
from display import Display,Vertex
from geometry import Geometry,overview_transform


class RenderReuse(unittest.TestCase):
    def test_colored_submission_rechecks_geometry_after_flush(self):
        from performance_batch import PerformanceDisplay
        d=PerformanceDisplay.__new__(PerformanceDisplay)
        d.renderer=None;d.s=Mock();d._colored=Mock(return_value=1)
        d.geometry_text=Mock()
        d.flush=Mock(side_effect=lambda:setattr(d,'geometry_text',None))
        vertices=(Vertex*6)()
        with patch.object(Display,'colored_vertices') as direct:
            d.colored_vertices(vertices,6)
            d._colored.assert_not_called()
            direct.assert_called_once_with(vertices,6)
            d.flush=Mock();d.geometry_text=Mock();direct.reset_mock()
            d._colored.return_value=0
            d.colored_vertices(vertices,6)
            direct.assert_called_once_with(vertices,6)
            direct.reset_mock();d._colored.return_value=1
            d.colored_vertices(vertices,6)
            direct.assert_not_called()

    def test_missing_submission_helpers_leave_direct_drawing_available(self):
        from performance_batch import PerformanceDisplay
        def init(display):
            display.geometry_text=Mock()
            display.renderer_info={'name':'opengles2'}
        with patch.object(Display,'__init__',init),patch('performance_batch.C.CDLL',side_effect=OSError):
            d=PerformanceDisplay()
            self.assertIsNone(d.record_layers)
            self.assertIsNone(d._colored)

    def test_paper_matches_display_vertex_bytes_and_keeps_copy_path(self):
        d=Display.__new__(Display)
        d.paper_vertices=(Vertex*18)()
        d.renderer=None
        d.flush=Mock()
        calls=[]
        def draw(renderer,texture,buffer,count,*args):
            calls.append(C.string_at(buffer,count*C.sizeof(Vertex)))
            return 0
        d.geometry_text=draw
        for size in (7,10,12):
            for zoom in (.18,.65,1,2.4):
                for pan in (-110,0,85):
                    g=Geometry(size=size,overview_zoom=zoom,pan_x=pan)
                    for d.clip_region in (None,(0,0,512,600),(512,0,512,600)):
                        for angle in (-2.47,.37,.7853981633974483,1.57,3.8):
                            points=record_quad(g.overview_project,min(50,g.radius/2)*108/104,angle)
                            transform=overview_transform(g.width_mm,g.height_mm,size,zoom,pan,g.pan_y)
                            fast=overview_paper(transform,min(50,g.radius/2)*108/104,angle)
                            self.assertEqual(fast,tuple(points))
                            calls.clear()
                            self.assertTrue(d.textured_quad(1,points))
                            reference=calls[:]
                            calls.clear()
                            self.assertTrue(draw_paper(d,1,fast))
                            self.assertEqual(calls,reference)
        d.s=Mock()
        d.s.SDL_RenderCopyF.return_value=0
        self.assertTrue(draw_paper(d,1,record_quad(Geometry().overview_project,50)))
        d.s.SDL_RenderCopyF.assert_called_once()

    def test_waveform_cache_requires_identical_grid_and_draw_inputs(self):
        a=Audio.__new__(Audio)
        a._monitor_grid=object()
        a._monitor_vertices=object()
        a._monitor_info=WaveInfo()
        a.handle=None
        a._monitor_geometry=None
        a._update_grid=Mock(return_value=4)
        a.scope_grid=Mock(return_value=48)
        def render(**changes):
            grid,info=a.stable_scopes(512,480)
            params=dict(grid=grid,left=11,top=21,width=480,height=60,gain=1,color=(3,5,7),vertical=False)
            params.update(changes)
            return a.stable_scope_vertices(**params)
        self.assertEqual(render(),(a._monitor_vertices,48))
        render()
        self.assertEqual(a._update_grid.call_count,2)
        self.assertEqual(a.scope_grid.call_count,1)
        for key,value in dict(left=10,top=22,width=481,height=61,gain=2,color=(3,5,6),vertical=True,grid=object()).items():
            before=a.scope_grid.call_count
            render(**{key:value})
            render()
            self.assertEqual(a.scope_grid.call_count,before+2)
        a.scope_grid=Mock(return_value=36)
        self.assertEqual(render()[1],36)
        a._update_grid.return_value=5
        a.scope_grid.return_value=-1
        with self.assertRaises(ValueError):render()
        a.scope_grid.return_value=42
        self.assertEqual(render()[1],42)
        a._update_grid.return_value=0
        with self.assertRaises(ValueError):render()
