# SPDX-License-Identifier: MIT
"""Pressed relief remains visible without changing cap print or geometry."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from theme_art import ART_THEMES,load

class Tests(unittest.TestCase):
    def test_retained_caps_keep_normal_print_and_pack_pressed_art_inside_the_record_hole(self):
        import ctypes as C,math
        from types import SimpleNamespace
        from legacy_caps import prepare
        pixels=(C.c_uint32*(1024*600))(*([0xffaaa099]*(1024*600)))
        calls=[]
        audio=SimpleNamespace(prepare_theme_chassis=lambda:None,prepare_theme_controls=lambda theme,index,spec:calls.append(spec))
        display=SimpleNamespace(audio=audio)
        prepare(display,pixels,'SILVER')
        self.assertTrue(display.legacy_controls_ready);self.assertEqual(len(calls[0]),24)
        for n in range(2):
            spec=calls[0][n*12:(n+1)*12]
            self.assertEqual(pixels[round(spec[5]*600)*1024+round(spec[4]*1024)],0xffaaa099)
            for u,v in ((spec[8],spec[9]),(spec[10],spec[11])):
                self.assertLess(math.hypot(u*453-190,v*360-170),150)
        packed=[pixels[y*1024+x] for y in range(204,359) for x in range(358,498)]
        self.assertTrue(any(p!=0xffaaa099 for p in packed))

    def test_inset_shadow_and_reflected_edge_preserve_print_outline_and_alpha(self):
        for theme in ART_THEMES:
            for side in ('','-b'):
                for name in ('fwd','rev'):
                    with self.subTest(theme=theme,side=side,name=name):
                        normal=load(theme,name+side);pressed=load(theme,name+'-down'+side)
                        changed=darker=lighter=0
                        for y in range(72):
                            for x in range(112):
                                a,b=normal[y*112+x],pressed[y*112+x]
                                self.assertEqual(a>>24,b>>24)
                                if x<6 or x>=106 or y<6 or y>=66 or 24<=x<88 and 18<=y<56:
                                    self.assertEqual(a,b)
                                if a!=b:
                                    changed+=1
                                    delta=sum((b>>k)&255 for k in (0,8,16))-sum((a>>k)&255 for k in (0,8,16))
                                    darker+=delta<0;lighter+=delta>0
                        self.assertGreater(changed,100)
                        self.assertGreater(darker+lighter,100)
                        self.assertLessEqual(max(abs(((a>>k)&255)-((b>>k)&255)) for k in (0,8,16)),42)
