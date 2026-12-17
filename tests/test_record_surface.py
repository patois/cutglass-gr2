# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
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

class PixelAssets(Assets):
    def __init__(self):
        super().__init__();self.renderer_info={};self.regions=[]
        names=('prepare_pixel_surface','prepare_pixel_strobes','pixel_surface_vertices','pixel_strobe_vertices','record_atlas','world_artwork','vinyl_artwork','chassis_vertices','strobe_vertices')
        self.audio=SimpleNamespace(**{name:getattr(self,name) for name in names},pixel_material=self.material_pixels)
    def material_pixels(self,size):return object()
    def prepare_pixel_surface(self):pass
    def prepare_pixel_strobes(self):pass
    def pixel_surface_vertices(self,g,overview):return object(),222
    def pixel_strobe_vertices(self,*args):return None,768
    def blit(self,*args,**kwargs):self.regions.append(kwargs.get('source'))

class PrintedAssets(PixelAssets):
    def __init__(self):
        super().__init__();self.print_tints=[]
        self.audio.print_material=lambda:object()
        self.audio.prepare_print_surface=lambda:None
        self.audio.print_surface_vertices=self.print_surface_vertices
    def print_surface_vertices(self,g,tint,overview):
        self.print_tints.append(tint);return object(),222

class Tests(unittest.TestCase):
    def test_full_reflections_cover_every_theme_and_black_without_changing_performance(self):
        from palette import RETAINED_THEMES
        from labels import PRESSINGS
        from theme_art import ART_THEMES
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g);seen=[]
        d.audio.vinyl_sheen_native=True
        d.audio.vinyl_sheen_vertices=lambda geometry,angle,overview:(seen.append((geometry,angle,overview)) or object(),3072)
        d.additive_vertices=lambda vertices,count:d.calls.append(('reflection',count))
        d.audio.pixel_strobe_vertices=d.audio.strobe_vertices
        d.audio.reference_surface_vertices=lambda *args,**kwargs:(object(),222)
        d.reference_lighting=True
        d.theme_materials={theme+'/'+str(side):object() for theme in ART_THEMES for side in (1,2)}
        for theme in RETAINED_THEMES:
            for side in (1,2):
                label=theme+'/'+str(side);d.record_labels[label]=object()
                for color in (PRESSINGS[theme][3][side-1],'BLACK'):
                    for mode in ('FULL','PERFORMANCE'):
                        d.calls.clear();seen.clear()
                        art.draw(d,g,-.7,.3,base=True,overview=True,label=label,vinyl_color=color,visual_quality=mode)
                        native=theme in ('RISOGRAPH','ORBITAL','SUGAR','8BIT') and color!='BLACK'
                        self.assertEqual(len(seen),int(mode=='FULL' and not native),(theme,side,color,mode))
                        if seen:self.assertEqual(seen,[(g,-.7,True)])
                        self.assertEqual(len([v for v in d.calls if v[0]=='surface']),1)

    def test_original_themes_use_rotating_risograph_grain_with_palette_colors(self):
        from theme_art import ART_THEMES
        from palette import RETAINED_THEMES
        from labels import vinyl_color
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g);seen=[];d.reference_lighting=True
        d.audio.heritage_surface_vertices=lambda geometry,tint,angle,slot,overview,full:(seen.append((tint,angle,slot,overview,full)) or object(),9246 if full else 3486)
        for theme in RETAINED_THEMES:
            if theme in ART_THEMES:continue
            for deck in (0,1):
                d.record_labels[theme+'/'+str(deck+1)]=object()
                for quality in ('PERFORMANCE','FULL'):
                    color=vinyl_color(theme,deck)
                    art.draw(d,g,-.7,.3,base=True,overview=True,label=theme+'/'+str(deck+1),vinyl_color=color,visual_quality=quality)
                    self.assertEqual(seen[-1],(VINYL_COLORS[color],-.7,deck,True,quality=='FULL'))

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
    def test_pixel_trial_reuses_one_small_atlas_across_record_sizes(self):
        d=PixelAssets();d.record_labels['ARCADE/1']=object();g=Geometry();art=PhysicalArtwork(d,g)
        self.assertIn((1024,512),d.created)
        self.assertEqual(len(d.created),2)
        with patch('artwork.load_art',side_effect=AssertionError('draw-time load')):
            for size in (7,10,12):
                g.size=size;d.calls.clear();art.draw(d,g,.3,.2,base=True,overview=True,label='ARCADE/1')
                self.assertEqual([c[2] for c in d.calls if c[0]=='surface'],[222])
                self.assertEqual(len([c for c in d.calls if c[0]=='quad']),1)
        self.assertEqual(len(d.created),2)
        d.textured_vertices=lambda *args:False
        art.draw(d,g,.3,.2,base=True,overview=True,label='ARCADE/1')
        self.assertEqual(d.regions[-2:],[(0,0,512,512),(512,0,512,512)])

    def test_print_trial_preserves_one_surface_pass_and_tints_only_the_pressing(self):
        d=PrintedAssets();d.record_labels['RISOGRAPH/1']=object();g=Geometry();art=PhysicalArtwork(d,g)
        self.assertIn((2048,1024),d.created);created=len(d.created)
        for name,tint in (('PRINT BLUE',(51,69,126)),('PRINT RED',(149,38,43)),('BLACK',(30,32,34))):
            d.calls.clear();art.draw(d,g,.3,.2,base=True,overview=True,label='RISOGRAPH/1',vinyl_color=name)
            self.assertEqual(d.print_tints[-1],tint)
            self.assertEqual([c[2] for c in d.calls if c[0]=='surface'],[222])
            self.assertEqual(len(d.created),created)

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
