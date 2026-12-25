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

def preparation():
    import importlib.util
    spec=importlib.util.spec_from_file_location('prepare_saver_for_test',Path(__file__).resolve().parents[1]/'tools/prepare-saver-art.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

class Tests(unittest.TestCase):
    def test_circular_grooves_preserve_paper_coverage_and_original_saver(self):
        size=64;source=bytearray(size*size*3*4)
        for y in range(size):
            for x in range(size):
                r=math.hypot(x+.5-size/2,y+.5-size/2)/(size/2-2)
                for design in range(3):
                    offset=(y*size*3+design*size+x)*4
                    value=40+design*8+x//3+y//7
                    source[offset:offset+4]=bytes((value,value+2,value+5,255 if r<.98 else 80 if r<1 else 0))
        before=bytes(source);result=preparation().circular_records(source,size)
        self.assertEqual(bytes(source),before)
        changed=0
        for y in range(size):
            for x in range(size):
                r=math.hypot(x+.5-size/2,y+.5-size/2)/(size/2-2)
                for design in range(3):
                    offset=(y*size*3+design*size+x)*4
                    self.assertEqual(result[offset+3],source[offset+3])
                    if r<=.36 or r>=1:self.assertEqual(result[offset:offset+4],source[offset:offset+4])
                    if .39<=r<1:
                        # Same-radius points remain equal under a quarter turn,
                        # including off-axis points and partial-alpha coverage.
                        other=(x*size*3+design*size+(size-1-y))*4
                        self.assertEqual(result[offset:offset+4],result[other:other+4])
                        changed+=result[offset:offset+3]!=source[offset:offset+3]
        self.assertGreater(changed,1000)
        with self.assertRaises(ValueError):preparation().circular_records(b'',size)
    def display(self):
        source=(Vertex*54)()
        for i in range(54):source[i].v=.75
        d=SimpleNamespace(audio=SimpleNamespace(record_surface_vertices=lambda *args:(source,54)),pressings=SimpleNamespace(buffer=C.create_string_buffer(11000*20),texture=object()),saver_techno_records=object(),saver_reflection=object(),saver_studio=object(),calls=[])
        def draw(texture,vertices,count):d.calls.append((texture,C.string_at(vertices,count*20),count));return True
        d.textured_vertices=draw;return d
    def test_complete_record_uses_circular_tiles_and_separate_fixed_light(self):
        for size in (7,10,12):
            for side,index in enumerate(RECORDS,1):
                d=self.display();g=Geometry(size=size)
                with patch('techno_art.time.monotonic',return_value=0):record(d,g,f'TECHNO/{side}',1.2)
                self.assertEqual(len(d.calls),3)
                self.assertIs(d.calls[1][0],d.saver_techno_records);self.assertIs(d.calls[2][0],d.saver_studio)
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
    def test_performance_keeps_complete_circular_art_light_and_exact_cached_base(self):
        d=self.display();g=Geometry();original=d.audio.record_surface_vertices
        with patch.object(d.audio,'record_surface_vertices',wraps=original) as source:
            record(d,g,'TECHNO/1',.3,performance=True)
            self.assertEqual(len(d.calls),3);base=d.calls[0][1]
            self.assertIs(d.calls[1][0],d.saver_techno_records)
            record(d,g,'TECHNO/1',-.7,performance=True)
            self.assertEqual(source.call_count,1);self.assertEqual(d.calls[3][1],base)
            record(d,g,'TECHNO/1',-.7,performance=False)
            self.assertEqual(source.call_count,1);self.assertIs(d.calls[-1][0],d.saver_studio)
            g.pan_x+=1;record(d,g,'TECHNO/1',-.7,performance=True)
            self.assertEqual(source.call_count,2)

    def test_shared_support_survives_focus_but_reprojects_on_camera_change(self):
        d=self.display();g=Geometry();calls=[]
        d.pressings.shared=True
        def support(buf,count,*args):
            calls.append(args)
            return count
        d.shared_support_native=support
        for focus in range(4):
            d.audio=object()
            for label in ('TECHNO/1','TECHNO/2'):record(d,g,label,focus*.12)
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[0][-1]+1,calls[1][-1])
        g.pan_x+=1;record(d,g,'TECHNO/2',0)
        self.assertEqual(len(calls),3)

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
        with patch('saver_art.draw_circular') as paint:
            preview(object(),0,17,29,54)
        args=paint.call_args.args
        self.assertEqual(args[-1],0.)
        d=self.display()
        with patch.object(d,'blit',create=True) as blit:
            preview(d,1,17,29,54)
        self.assertIs(blit.call_args_list[0].args[0],d.saver_techno_records)
        self.assertIs(blit.call_args_list[1].args[0],d.saver_studio)
        span=54*(150.8*SIZE/(SIZE-4))/180
        self.assertAlmostEqual(args[2]+args[4]/2,17+27)
        self.assertAlmostEqual(args[3]+args[4]/2,29+27)
        self.assertAlmostEqual(args[4],span)
    def test_paired_hardware_is_identical_and_reuses_the_exact_silver_assemblies(self):
        self.assertEqual(layout('TECHNO',0),layout('TECHNO',1))
        self.assertEqual(bytes(_load('TECHNO',0)),bytes(_load('SILVER',0)))
        self.assertEqual(bytes(_load('TECHNO',1)),bytes(_load('SILVER',0)))

if __name__=='__main__':unittest.main()
