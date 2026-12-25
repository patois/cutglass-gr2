# SPDX-License-Identifier: MIT
"""Appearance draws reuse cached assets and preserve the calibrated camera."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from artwork import PhysicalArtwork,silver_wordmark
from labels import label_pixels
from geometry import Geometry


class Drawing:
    def __init__(self):
        self.metal_texture=object();self.record_labels={'SILVER/1':object(),'CLUB/1':object()}
        self.calls=[];self.audio=self
    def strobe_vertices(self,*args):return None,0
    def chassis_vertices(self,*args):return None,216
    def textured_chassis(self,texture,*args):self.calls.append(('metal',texture));return True
    def colored_vertices(self,*args):pass
    def textured_quad(self,texture,points,*args):self.calls.append(('quad',texture,points));return True
    def blit(self,*args):self.calls.append(('blit',*args))
    def rect(self,*args):self.calls.append(('rect',*args))
    def line(self,*args):pass
    def text(self,*args):pass
    def texture(self,*args,**kwargs):raise AssertionError('render-time texture allocation')


class Tests(unittest.TestCase):
    def test_pitch_layout_matches_uncached_projection_with_signed_zero_and_zoom(self):
        import struct
        from artwork import overview_pitch,pitch_commands,theme_layout
        from geometry import overview_transform
        from palette import THEMES
        overview_pitch.cache_clear()
        for theme in THEMES:
            pixel=theme in ('ARCADE','8BIT')
            for index in (0,1):
                label=f'{theme}/{index+1}'
                record=theme_layout(theme,index)
                for size,zoom in ((7,.08),(10,.25),(12,1.3)):
                    g=Geometry(size=size,overview_zoom=zoom,pan_x=24,pan_y=-16)
                    transform=overview_transform(g.width_mm,g.height_mm,size,zoom,g.pan_x,g.pan_y)
                    for pr,pitch in ((8,-.08),(10,.1),(10,-0.),(10,0.)):
                        for cap in (True,False):
                            expected=tuple(pitch_commands(g.overview_project,theme,record,pitch,pr,pixel,cap))
                            args=transform,label,struct.pack('=d',pitch),pr,pixel,cap
                            actual=overview_pitch(*args)
                            self.assertEqual(actual,expected)
                            self.assertIs(actual,overview_pitch(*args))
        self.assertLessEqual(overview_pitch.cache_info().currsize,4)

    def test_silver_wordmark_retains_printed_circle_and_spindle_transparency(self):
        for index in (0,1):
            pixels=label_pixels('SILVER',index);before=[p>>24 for p in pixels]
            silver_wordmark(pixels)
            self.assertEqual([p>>24 for p in pixels],before)

    def test_deck_stage_timing_is_opt_in_and_accumulates_both_draws(self):
        from unittest.mock import patch
        art=PhysicalArtwork.__new__(PhysicalArtwork);art.texture=object()
        draw=Drawing();g=Geometry()
        def paint():art.draw(draw,g,0.,0.,overview=True,base=True)
        with patch('artwork.time.perf_counter',side_effect=AssertionError):
            draw.profile=None
            paint()
        draw.profile={}
        with patch('artwork.time.perf_counter',side_effect=[0,1,3,6,10,15]*2):
            paint();paint()
        self.assertEqual(draw.profile,dict(chassis_ms=2000,pressing_ms=4000,
            strobe_prepare_ms=6000,strobe_submit_ms=8000,deck_detail_ms=10000))

    def test_silver_reuses_metal_and_spindle_through_camera_changes(self):
        art=PhysicalArtwork.__new__(PhysicalArtwork);art.texture=object();art.vinyl_texture=object()
        for zoom in (.08,.16,.5,1.4):
            for pan in (-80,0,123):
                g=Geometry(overview_zoom=zoom,pan_x=pan,pan_y=-pan/3)
                before=copy.deepcopy(g.__dict__);d=Drawing()
                for angle in (0,.71,2.1):
                    d.calls.clear()
                    art.draw(d,g,angle,angle+.2,overview=True,base=True,label='SILVER/1',pitch=.04)
                    self.assertIs(next(c for c in d.calls if c[0]=='metal')[1],d.metal_texture)
                    quads=[c for c in d.calls if c[0]=='quad']
                    self.assertEqual(len(quads),2) # Stationary world and rotating label.
                    for _,_,points in quads:
                        for axis in (0,1):
                            self.assertAlmostEqual(sum(p[axis] for p in points)/4,g.overview_project(0,0)[axis])
                    self.assertEqual(g.__dict__,before)

    def test_every_theme_uses_noir_paper_size_and_matching_marker_bounds(self):
        import math
        from unittest.mock import patch
        from palette import THEMES
        from labels import paper_radius
        for size in (7,10,12):
            g=Geometry(size=size,overview_zoom=.3,pan_x=17,pan_y=-23)
            before=copy.deepcopy(g.__dict__)
            cx,cy=g.overview_project(0,0)
            sx=g.overview_project(1,0)[0]-cx;sy=g.overview_project(0,1)[1]-cy
            for theme in THEMES:
                for side in (1,2):
                    label=f'{theme}/{side}';d=Drawing();texture=object();d.record_labels[label]=texture
                    art=PhysicalArtwork.__new__(PhysicalArtwork);art.texture=object();art.vinyl_texture=object()
                    with patch('techno_art.record'),patch('artwork.draw_scratch_markers') as markers:
                        art.draw(d,g,.713,.2,overview=True,base=True,label=label)
                    self.assertAlmostEqual(markers.call_args.kwargs['label_radius'],paper_radius(g.radius))
                    quads=[v for v in d.calls if v[0]=='quad' and v[1] is texture]
                    if theme=='TECHNO' and size==12:
                        self.assertFalse(quads) # Original photo already has this paper size.
                    else:
                        self.assertEqual(len(quads),1,(theme,side,size))
                        for x,y in quads[0][2]:
                            world=math.hypot((x-cx)/sx,(y-cy)/sy)/math.sqrt(2)
                            self.assertAlmostEqual(world,min(50,g.radius*.5)*108/104)
                    self.assertEqual(g.__dict__,before)

    def test_settings_and_marker_previews_use_the_common_small_paper(self):
        from types import SimpleNamespace
        from labels import vinyl_color
        from palette import THEMES,deck_palette
        from settings_ui import draw_palette_preview
        from scratch_markers import draw_marker_preview
        for theme in THEMES:
            if theme=='TECHNO':continue # Its embedded photo preview has its own projection check.
            decks=[SimpleNamespace(theme=theme,deck_index=i,vinyl_color=vinyl_color(theme,i),black_vinyl=False,marker_position='LABEL') for i in (0,1)]
            c=decks[0];c.theme_decks=decks;d=Drawing()
            d.record_labels.update({f'{theme}/{i+1}':object() for i in (0,1)})
            draw_palette_preview(d,c,deck_palette(theme),5,7,54)
            paper=[v for v in d.calls if v[0]=='blit']
            self.assertEqual(len(paper),2)
            for call in paper:self.assertAlmostEqual(call[4],54*50/180*108/104)
            d.calls.clear();draw_marker_preview(d,c,'LINE',5,7,128)
            paper=[v for v in d.calls if v[0]=='blit']
            self.assertEqual(len(paper),1)
            self.assertAlmostEqual(paper[0][4],128*50/180*108/104)


if __name__=='__main__':unittest.main()
