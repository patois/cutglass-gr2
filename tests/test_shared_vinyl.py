# SPDX-License-Identifier: MIT
"""Shared surface invariants; physical timing and appearance are separate checks."""
import ctypes as C
import importlib.util
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from display import Vertex,VERTEX_BYTES
from geometry import Geometry
from palette import THEMES
from shared_vinyl import SharedVinyl
from techno_art import record

class Tests(unittest.TestCase):
    def test_paper_is_removed_without_touching_techno_annulus_alpha_or_original(self):
        path=Path(__file__).resolve().parents[1]/'tools/prepare-saver-art.py'
        spec=importlib.util.spec_from_file_location('shared_builder',path)
        prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
        size=64;source=bytearray(size*size*3*4)
        for y in range(size):
            for x in range(size*3):
                k=(y*size*3+x)*4
                source[k:k+4]=bytes((x%250,y%250,(x+y)%250,255))
        before=bytes(source);result=prep.shared_vinyl(source,size)
        self.assertEqual(bytes(source),before)
        self.assertEqual(result[3::4],source[3::4])
        for side in range(3):
            core=set()
            for y in range(size):
                for x in range(size):
                    radius=math.hypot(x+.5-size/2,y+.5-size/2)/(size/2-2)
                    k=(y*size*3+side*size+x)*4
                    if radius>=.39:self.assertEqual(result[k:k+4],source[k:k+4])
                    elif radius>.014:core.add(bytes(result[k:k+3]))
            self.assertEqual(len(core),1)
        with self.assertRaises(ValueError):prep.shared_vinyl(b'',size)

    def display(self):
        source=(Vertex*54)()
        for v in source:v.u=.25;v.v=.75
        calls=[];lamps=[]
        def native(*args):return source,54
        def lamp(buffer,capacity,count,*args):
            lamps.append(args[-1]);v=C.cast(buffer,C.POINTER(Vertex))
            for i in range(count,count+3):v[i].u=v[i].v=4094.5/4096
            return count+3
        d=SimpleNamespace(audio=SimpleNamespace(record_surface_vertices=native),pressings=SimpleNamespace(shared=True,pixel=False,texture=object()),
            saver_techno_records=object(),saver_shared_vinyl=object(),saver_reflection=object(),append_lamp_native=lamp,
            renderer_info={},calls=calls,lamps=lamps,profile={})
        d.textured_vertices=lambda texture,buffer,count:(calls.append((texture,C.string_at(buffer,count*20),count)) or True)
        return d

    def test_all_schemes_use_techno_grooves_without_substituting_their_paper(self):
        d=self.display()
        for theme in THEMES:
            for side in (1,2):
                for size in (7,10,12):
                    for full in (False,True):
                        p=SharedVinyl.__new__(SharedVinyl);p.display=d
                        with patch('techno_art.time.monotonic',return_value=12):p.draw(Geometry(size=size),f'{theme}/{side}',-.713,True,full)
                        self.assertEqual([row[2] for row in d.calls[-3:]],[33,6,6])
                        self.assertIs(d.calls[-2][0],d.saver_techno_records if theme=='TECHNO' else d.saver_shared_vinyl)
                        self.assertIs(d.calls[-1][0],d.saver_reflection)
                        self.assertEqual(d.lamps[-1],THEMES.index(theme)*2+side-1)
                        uv=VERTEX_BYTES.unpack_from(d.calls[-3][1]);self.assertEqual(uv[-2:],(.5,.75))
                        uv=VERTEX_BYTES.unpack_from(d.calls[-3][1],30*20)
                        self.assertAlmostEqual(uv[-1],2046.5/2048)
                        self.assertAlmostEqual(uv[-2],2046.5/2048)

    def test_base_caches_are_independent_and_cover_camera_size_and_lamp_changes(self):
        d=self.display();g=Geometry()
        record(d,g,'SUGAR/1',.1);a=d.calls[0][1]
        record(d,g,'SUGAR/2',.2);record(d,g,'SUGAR/1',-.1)
        self.assertEqual(len(d.lamps),2);self.assertEqual(d.calls[6][1],a)
        for field in ('pan_x','pan_y','overview_zoom'):
            setattr(g,field,getattr(g,field)+.1);record(d,g,'SUGAR/1',-.1)
        self.assertEqual(len(d.lamps),5)
        g.size=7;record(d,g,'SUGAR/1',-.1);self.assertEqual(len(d.lamps),6)
        record(d,g,'SILVER/1',-.1);self.assertEqual(len(d.lamps),7)

    def test_software_quad_keeps_bounded_vertices_inside_clip_and_source_tile(self):
        from techno_art import quad
        calls=[]
        d=SimpleNamespace(renderer_info={'name':'software'},clip_region=(100,70,600,400))
        d.textured_vertices=lambda texture,buffer,count:(calls.append((bytes(buffer),count)) or True)
        quad(d,object(),lambda x,y:(512+x*6,300+y*7),151,-.713,(2/3,0,1,1))
        self.assertEqual(len(calls),1)
        raw,count=calls[0];self.assertLessEqual(count,8*8*18)
        for i in range(count):
            x,y,*_,u,v=VERTEX_BYTES.unpack_from(raw,i*20)
            self.assertTrue(99.999<=x<=700.001 and 69.999<=y<=470.001)
            self.assertTrue(2/3-1e-6<=u<=1 and 0<=v<=1)

    def test_settings_preview_keeps_one_light_phase_for_menu_cache(self):
        from pixel_material import reference_preview
        calls=[]
        d=SimpleNamespace(theme_materials={'SILVER/1':object()},pressings=SimpleNamespace(shared=True,preview=lambda *args:calls.append(args)))
        reference_preview(d,'SILVER/1',10,20,54)
        reference_preview(d,'SILVER/1',10,20,54,black=True,performance=True)
        self.assertEqual(calls,[('SILVER/1',10,20,54,0.)]*2)

    def test_initialization_loads_only_shared_assets_and_support_cache(self):
        # No legacy style/curvature/GLES library or material generator is needed.
        from shared_vinyl import prepare
        d=SimpleNamespace(renderer_info={},audio=SimpleNamespace(lib=SimpleNamespace()),texture=lambda *a,**k:object())
        with patch('saver_art.prepare') as saver,patch('startup_cache.pixels',return_value=object()) as cache,patch('lamp_light.prepare') as lamp:
            prepare(d);prepare(d)
        saver.assert_called_once_with(d);lamp.assert_called_once_with(d)
        self.assertEqual(cache.call_args.args[:3],('support-platter',2048,2048))
        self.assertTrue(d.pressings.shared);self.assertEqual(len(d.theme_materials),38)
        self.assertEqual(d.renderer_info['pressing_atlas_bytes'],2048**2*4)

if __name__=='__main__':unittest.main()
