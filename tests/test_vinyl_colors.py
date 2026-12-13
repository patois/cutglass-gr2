# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from display import Display
from vinyl_colors import VINYLS,VINYL_COLORS
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_theme_changes_coordinate_materials_without_changing_sound(self):
        from palette import THEMES
        from labels import PRESSINGS
        from geometry import SETTINGS_KEYS
        a,b=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls((a,b))
        original=[(dict(c.values),dict(c.geometry.__dict__),c.source) for c in (a,b)]
        for c in (a,b):c.audio.calls.clear()
        for theme in THEMES:
            a.theme=b.theme=theme;a.visuals_linked=True;r.sync_shared(0)
            self.assertEqual((a.vinyl_color,b.vinyl_color),PRESSINGS[theme][3])
            for i,c in enumerate((a,b)):
                self.assertEqual((c.values,c.geometry.__dict__,c.source),original[i])
                self.assertFalse(c.audio.calls)
        self.assertFalse({'label','label_target','vinyl_color'}&set(sum(SETTINGS_KEYS,())))
    def test_black_override_is_app_wide_and_survives_theme_and_scope_changes(self):
        a,b=[Controls(Audio(),lambda _:None) for _ in range(2)];r=SessionControls((a,b))
        a.theme='PAPER';b.theme='NOIR';a.visuals_linked=False
        labels=(a.label,b.label);values=[dict(c.values) for c in (a,b)]
        for c in (a,b):c.audio.calls.clear()
        a.setting('black_vinyl');r.sync_shared(0)
        self.assertEqual((a.vinyl_color,b.vinyl_color),('BLACK','BLACK'))
        self.assertEqual((a.label,b.label),labels)
        a.setting('theme');r.sync_shared(0)
        self.assertEqual((a.vinyl_color,b.vinyl_color),('BLACK','BLACK'))
        self.assertEqual([c.values for c in (a,b)],values)
        self.assertFalse(a.audio.calls or b.audio.calls)
        b.setting('black_vinyl');r.sync_shared(1)
        self.assertFalse(a.black_vinyl or b.black_vinyl)
        from labels import vinyl_color
        self.assertEqual((a.vinyl_color,b.vinyl_color),(vinyl_color(a.theme,0),vinyl_color(b.theme,1)))
        for saved in (True,False,None,'true',1):
            a.restore(dict(theme='PAPER',black_vinyl=saved))
            self.assertIs(a.black_vinyl,saved is True)
        a.restore(dict(black_vinyl=True));a.restore({});self.assertFalse(a.black_vinyl)

    def test_material_tint_is_passed_as_vertex_color(self):
        d=Display.__new__(Display);d.renderer=None;d.flush=lambda:None;runs=[]
        def geometry(renderer,texture,vertices,count,indices,length):
            runs.append([(v.r,v.g,v.b,v.a) for v in vertices]);return 0
        d.geometry_text=geometry
        points=((0,0),(10,0),(10,10),(0,10))
        for name,tint in VINYL_COLORS.items():
            if tint is None:continue
            self.assertTrue(d.textured_quad(None,points,tint))
            self.assertEqual(runs[-1],[(*tint,255)]*6)

if __name__=='__main__':unittest.main()
