# SPDX-License-Identifier: MIT
"""Known-clock synthesized PCM; this is not a real-music accuracy benchmark."""
import ctypes as C
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo import estimate

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler=shutil.which('cc')
        if not compiler:raise unittest.SkipTest('C compiler unavailable')
        cls.work=tempfile.TemporaryDirectory()
        path=Path(cls.work.name)/'tempo.so'
        subprocess.run([compiler,'-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',str(Path(__file__).with_name('tempo_analysis.c')),'-o',str(path),'-lm'],check=True)
        cls.lib=C.CDLL(str(path))
        cls.lib.fixture.argtypes=[C.POINTER(C.c_float),C.c_int,C.c_double,C.c_int]
        cls.lib.features.argtypes=[C.POINTER(C.c_float),C.c_int,C.POINTER(C.c_float)]
        cls.lib.features.restype=C.c_int
        cls.lib.analyze.argtypes=[C.POINTER(C.c_float),C.c_int,C.POINTER(C.c_double)]
        cls.lib.analyze.restype=C.c_double
        cls.lib.analyze_pcm.argtypes=cls.lib.analyze.argtypes
        cls.lib.analyze_pcm.restype=C.c_double
    @classmethod
    def tearDownClass(cls):cls.work.cleanup()
    def analyze(self,data):
        confidence=C.c_double();buf=(C.c_float*len(data))(*data)
        bpm=self.lib.analyze(buf,len(data),C.byref(confidence))
        return bpm or None,confidence.value
    def pcm(self,bpm,mode=0,seconds=16):
        frames=seconds*48000;pcm=(C.c_float*(frames*2))();out=(C.c_float*1600)()
        self.lib.fixture(pcm,frames,bpm,mode)
        count=self.lib.features(pcm,frames,out)
        return list(out[:count])
    def test_sustained_harmony_and_percussion_native_reference_parity(self):
        for bpm in (40,50,60,70,83.33,90,100,112,123.45,128,140,150,160,174,180,200,210,239):
            with self.subTest(bpm=bpm):
                features=self.pcm(bpm)
                native,confidence=self.analyze(features)
                reference,ref_confidence=estimate(features)
                self.assertIsNotNone(native)
                self.assertLess(abs(native-bpm),.6)
                self.assertGreater(confidence,.32)
                self.assertAlmostEqual(native,reference,places=7)
                self.assertAlmostEqual(confidence,ref_confidence,places=7)
    def test_missing_beats_and_antiphase_stereo(self):
        for mode in (2,3):
            for bpm in (90,128,160):
                with self.subTest(mode=mode,bpm=bpm):
                    result,confidence=self.analyze(self.pcm(bpm,mode))
                    self.assertIsNotNone(result)
                    self.assertLess(abs(result-bpm),.6)
    def test_long_context_uses_recent_window_and_nonfinite_is_rejected(self):
        features=self.pcm(128)
        self.assertEqual(self.analyze([0]*800+features),self.analyze(features))
        for bad in (math.nan,math.inf,-1.):
            features[700]=bad
            self.assertEqual(self.analyze(features),(None,0.))
            self.assertEqual(estimate(features),(None,0.))
    def test_multiband_voting_resists_dominant_offbeat_hats(self):
        for mode in (0,1,2,3):
            for bpm in (40,50,60,70,83.33,90,100,112,123.45,128,140,150,160,174,180,200,210,239):
                with self.subTest(mode=mode,bpm=bpm):
                    frames=48000*16;pcm=(C.c_float*(frames*2))()
                    self.lib.fixture(pcm,frames,bpm,mode)
                    confidence=C.c_double()
                    result=self.lib.analyze_pcm(pcm,frames,C.byref(confidence))
                    self.assertLess(abs(result-bpm),.6)
                    self.assertGreater(confidence.value,.32)
    def test_constant_tone_has_no_periodic_attacks(self):
        frames=8*48000;pcm=(C.c_float*(frames*2))();out=(C.c_float*1600)()
        for i in range(frames):pcm[2*i]=pcm[2*i+1]=.3*math.sin(2*math.pi*220*i/48000)
        count=self.lib.features(pcm,frames,out)
        self.assertIsNone(self.analyze(list(out[:count]))[0])

if __name__=='__main__':unittest.main()
