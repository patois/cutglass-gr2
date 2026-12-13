# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from artwork import PhysicalArtwork
from display import Display
from geometry import Geometry
from test_silver_artwork import Drawing
from vinyl_colors import VINYL_COLORS

class Assets(Drawing):
    def __init__(self,fail=False):
        super().__init__();self.chassis_textures={};self.vinyl_preview_base=object();self.record_atlas_supported=True
        self.fail=fail;self.created=[];self.prepared=[]
    def record_atlas(self,radius):self.prepared.append(('atlas',radius));return object()
    def world_artwork(self,radius):self.prepared.append(('world',radius));return object()
    def vinyl_artwork(self,radius):self.prepared.append(('vinyl',radius));return object()
    def texture(self,w,h,pixels,linear=False):
        self.created.append((w,h))
        if self.fail and w==4096:raise RuntimeError('Unsupported atlas')
        return object()
    def record_surface_vertices(self,g,tint,overview):
        self.calls.append(('mesh',g,tint,overview));return object(),54 if tint else 6
    def textured_vertices(self,texture,buffer,count):self.calls.append(('surface',texture,count));return True

class Tests(unittest.TestCase):
    def test_accelerated_cache_uses_same_storage_and_one_surface_draw_for_every_color(self):
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g)
        self.assertEqual(d.created,[(4096,2048)]);self.assertEqual(d.prepared,[('atlas',g.radius)])
        self.assertEqual(4096*2048*4,2*2048*2048*4)
        before=dict(g.__dict__)
        for color,tint in VINYL_COLORS.items():
            d.calls.clear();art.draw(d,g,.3,.2,base=True,overview=True,vinyl_color=color)
            self.assertEqual([c[2] for c in d.calls if c[0]=='surface'],[54 if tint else 6])
            self.assertEqual(len([c for c in d.calls if c[0]=='quad']),1) # Rotating label only.
            self.assertEqual([c[2] for c in d.calls if c[0]=='mesh'],[tint])
        self.assertEqual(g.__dict__,before);self.assertEqual(len(d.created),1)
    def test_texture_limits_or_allocation_failure_retain_layered_renderer(self):
        for supported,fail in ((False,False),(True,True)):
            d=Assets(fail);d.record_atlas_supported=supported;g=Geometry(size=7);art=PhysicalArtwork(d,g)
            self.assertIsNone(art.atlas);self.assertFalse(d.record_atlas_supported)
            self.assertEqual(d.created[-2:],[(2048,2048),(2048,2048)])
            d.calls.clear();art.draw(d,g,0,0,base=True,overview=True,vinyl_color='IVORY')
            self.assertEqual(len([c for c in d.calls if c[0]=='quad']),3)
            self.assertFalse(any(c[0]=='surface' for c in d.calls))
    def test_failed_upload_releases_texture_before_fallback(self):
        d=Display.__new__(Display);d.renderer=None;d.textures=[];d.texture_sizes={};destroyed=[]
        d.s=SimpleNamespace(SDL_CreateTexture=lambda *args:7,SDL_UpdateTexture=lambda *args:-1,
                            SDL_GetError=lambda:b'Upload failed',SDL_DestroyTexture=destroyed.append)
        with self.assertRaisesRegex(RuntimeError,'Upload failed'):d.texture(4096,2048,None)
        self.assertEqual(destroyed,[7]);self.assertEqual(d.textures,[]);self.assertEqual(d.texture_sizes,{})
