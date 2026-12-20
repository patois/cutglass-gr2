# SPDX-License-Identifier: MIT
from array import array
import ctypes as C
import gc
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from file_deck import FileDeck,CAPTURE_LAG

class Tests(unittest.TestCase):
    def test_window_views_keep_correct_offset_and_both_backing_buffers_alive(self):
        source=SimpleNamespace()
        def encode(program):
            source.program=program;n=len(program)-CAPTURE_LAG*2
            source.encoded=(C.c_float*n)(*(500+i for i in range(n)))
            return source.encoded
        source.encode=encode;deck=FileDeck.__new__(FileDeck);deck.source=source
        playlist=SimpleNamespace(frames=1000,read=lambda decoder,start,count:array('f',range(count*2)))
        raw,encoded=deck._window(playlist,None,10,5)
        self.assertEqual(list(raw),list(range(20,30)));self.assertEqual(list(encoded),list(range(520,530)))
        source.program[20]=123.5;source.encoded[20]=456.25
        self.assertEqual(raw[0],123.5);self.assertEqual(encoded[0],456.25)
        del source.program,source.encoded;gc.collect()
        self.assertEqual(raw[-1],29);self.assertEqual(encoded[-1],529)
