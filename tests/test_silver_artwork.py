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
    def test_silver_wordmark_retains_printed_circle_and_spindle_transparency(self):
        for index in (0,1):
            pixels=label_pixels('SILVER',index);before=[p>>24 for p in pixels]
            silver_wordmark(pixels)
            self.assertEqual([p>>24 for p in pixels],before)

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


if __name__=='__main__':unittest.main()
