# SPDX-License-Identifier: MIT
"""Optional review dispatch must retain one surface and independent hit bounds."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from test_record_surface import Assets
from artwork import PhysicalArtwork
from geometry import Geometry
from labels import PRESSINGS
from palette import RETAINED_THEMES as THEMES
import visual_review

class Tests(unittest.TestCase):
    def test_candidate_uses_one_surface_no_old_sheen_for_all_schemes_decks_and_modes(self):
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g);seen=[]
        def surface(geometry,label,angle,black,full,overview):
            seen.append((label,angle,black,full,overview));return object(),13854 if full else 5214
        d.visual_review=SimpleNamespace(surface=surface,graphics=SimpleNamespace(custom_chassis_vertices=lambda *args:(object(),228)))
        d.audio.vinyl_sheen_native=True;d.audio.vinyl_sheen_vertices=lambda *args:self.fail('Old sheen must not run')
        d.additive_vertices=lambda *args:self.fail('No separate reflection pass')
        d.audio.pixel_strobe_vertices=d.audio.strobe_vertices
        d.chassis_textures={label:object() for theme in THEMES for label in (theme+'/1',theme+'/2')}
        d.theme_materials={key:object() for key in d.chassis_textures}
        d.record_labels.update({key:object() for key in d.chassis_textures})
        for theme in THEMES:
            for side in (1,2):
                label=theme+'/'+str(side)
                for color in (PRESSINGS[theme][3][side-1],'BLACK'):
                    for mode in ('FULL','PERFORMANCE'):
                        d.calls.clear();seen.clear()
                        art.draw(d,g,-.7,.3,base=True,overview=True,label=label,vinyl_color=color,visual_quality=mode)
                        self.assertEqual(seen,[(label,-.7,color=='BLACK',mode=='FULL',True)])
                        self.assertEqual(len([v for v in d.calls if v[0]=='surface']),1)

    def test_candidate_pad_geometry_is_separate_from_default_and_uses_both_deck_identities(self):
        from deck_scene import pad_rects
        g=Geometry();g.overview_zoom=.15
        c=SimpleNamespace(theme='SUGAR',monitor_layout='OFF',fader_bar=False,transport_bar=False)
        config={f'SUGAR/{i}':{'buttons':((176,-78,78,38),(176,-28,78,38))} for i in (1,2)}
        for side in (0,1):
            g.art_theme='SUGAR';g.art_index=side
            with patch.object(visual_review,'REQUESTED',True),patch.object(visual_review,'_config',config):
                result=pad_rects(g,c)
                self.assertEqual(tuple(pad for pad,_ in result),(4,5))
                for (pad,rect),world in zip(result,config[f'SUGAR/{side+1}']['buttons']):
                    x,y,w,h=world;left,top=g.overview_project(x,y);right,bottom=g.overview_project(x+w,y+h)
                    for a,b in zip(rect,(left,top,right-left,bottom-top)):self.assertAlmostEqual(a,b)
        with patch.object(visual_review,'REQUESTED',False):self.assertIsNone(visual_review.button_bounds('SUGAR',0))
