# SPDX-License-Identifier: MIT
"""Pressed relief remains visible without changing cap print or geometry."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from theme_art import ART_THEMES,load

class Tests(unittest.TestCase):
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
                        self.assertGreater(changed,500)
                        self.assertGreater(darker,200)
                        self.assertGreater(lighter,100)
