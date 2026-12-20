# SPDX-License-Identifier: MIT
from pathlib import Path
from types import SimpleNamespace
import ctypes as C
import math,sys,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Vertex,VERTEX_BYTES
from geometry import Geometry
from theme_layouts import layout
from techno_art import record,RECORDS,label_radius
from cap_art import _load

class Tests(unittest.TestCase):
    def display(self):
        source=(Vertex*54)()
        for i in range(54):source[i].v=.75
        d=SimpleNamespace(audio=SimpleNamespace(record_surface_vertices=lambda *args:(source,54)),pressings=SimpleNamespace(buffer=C.create_string_buffer(11000*20),texture=object()),saver_records=object(),saver_reflection=object(),calls=[])
        def draw(texture,vertices,count):d.calls.append((texture,C.string_at(vertices,count*20),count));return True
        d.textured_vertices=draw;return d
    def test_complete_record_uses_exact_saver_tiles_and_separate_fixed_light(self):
        for size in (7,10,12):
            for side,index in enumerate(RECORDS,1):
                d=self.display();g=Geometry(size=size)
                with patch('techno_art.time.monotonic',return_value=0):record(d,g,f'TECHNO/{side}',1.2)
                self.assertEqual(len(d.calls),3)
                self.assertIs(d.calls[1][0],d.saver_records);self.assertIs(d.calls[2][0],d.saver_reflection)
                points=[VERTEX_BYTES.unpack_from(d.calls[1][1],i*20) for i in range(6)]
                self.assertEqual({round(v[-2]*3,5) for v in points},{float(index),float(index+1)})
                self.assertEqual({v[-1] for v in points},{0.,1.})
                # Record and light share one calibrated centre; the light's
                # vertices remain unrotated even though the label turned 1.2 rad.
                light=[VERTEX_BYTES.unpack_from(d.calls[2][1],i*20) for i in range(6)]
                self.assertNotEqual([(v[0],v[1]) for v in points],[(v[0],v[1]) for v in light])
                for axis in (0,1):
                    centre=(min(v[axis] for v in light)+max(v[axis] for v in light))/2
                    self.assertAlmostEqual(centre,g.overview_project(0,0)[axis],places=3)
                base=VERTEX_BYTES.unpack_from(d.calls[0][1]);self.assertEqual(base[-1],.375)
    def test_performance_keeps_complete_photo_light_and_exact_cached_base(self):
        d=self.display();g=Geometry();original=d.audio.record_surface_vertices
        with patch.object(d.audio,'record_surface_vertices',wraps=original) as source:
            record(d,g,'TECHNO/1',.3,performance=True)
            self.assertEqual(len(d.calls),3);base=d.calls[0][1]
            self.assertIs(d.calls[1][0],d.saver_records)
            record(d,g,'TECHNO/1',-.7,performance=True)
            self.assertEqual(source.call_count,1);self.assertEqual(d.calls[3][1],base)
            record(d,g,'TECHNO/1',-.7,performance=False)
            self.assertEqual(source.call_count,1);self.assertIs(d.calls[-1][0],d.saver_reflection)
            g.pan_x+=1;record(d,g,'TECHNO/1',-.7,performance=True)
            self.assertEqual(source.call_count,2)

    def test_pixel_scheme_transition_restores_linear_sampling_once(self):
        d=self.display();d.pressings.pixel=True;calls=[]
        d.flush=lambda:calls.append('flush')
        d.s=SimpleNamespace(SDL_SetTextureScaleMode=lambda texture,mode:calls.append(mode) or 0)
        with patch('techno_art.time.monotonic',return_value=0):
            record(d,Geometry(),'TECHNO/1',0.)
            record(d,Geometry(),'TECHNO/2',0.)
        self.assertEqual(calls,['flush',1]);self.assertFalse(d.pressings.pixel)
    def test_label_marker_radius_matches_noir_at_every_record_size(self):
        for size in (7,10,12):
            g=Geometry(size=size)
            self.assertEqual(label_radius(g),min(50,g.radius*.5))
    def test_preview_uses_the_same_360mm_frame_as_other_themes(self):
        from techno_art import preview
        from saver_art import SIZE
        with patch('saver_art.draw') as paint:
            preview(object(),0,17,29,54)
        args=paint.call_args.args
        span=54*(150.8*SIZE/(SIZE-4))/180
        self.assertAlmostEqual(args[2]+args[4]/2,17+27)
        self.assertAlmostEqual(args[3]+args[4]/2,29+27)
        self.assertAlmostEqual(args[4],span)
    def test_paired_hardware_is_identical_and_reuses_the_exact_silver_assemblies(self):
        self.assertEqual(layout('TECHNO',0),layout('TECHNO',1))
        self.assertEqual(bytes(_load('TECHNO',0)),bytes(_load('SILVER',0)))
        self.assertEqual(bytes(_load('TECHNO',1)),bytes(_load('SILVER',0)))

if __name__=='__main__':unittest.main()
