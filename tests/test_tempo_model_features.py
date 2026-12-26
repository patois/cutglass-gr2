# SPDX-License-Identifier: MIT
"""Analytic FFT-bin tone, stereo invariance and stateless rejection checks."""
import ctypes as C
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler=shutil.which('c++')
        if not compiler:raise unittest.SkipTest('C++ compiler unavailable')
        cls.work=tempfile.TemporaryDirectory();path=Path(cls.work.name)/'model-features.so'
        subprocess.run([compiler,'-std=c++17','-O3','-Wall','-Wextra','-Werror','-shared','-fPIC',str(Path(__file__).with_name('tempo_model_features.cpp')),'-o',str(path)],check=True)
        cls.lib=C.CDLL(str(path));cls.lib.fixture_model_features.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]
    @classmethod
    def tearDownClass(cls):cls.work.cleanup()
    def features(self,rate=48000,anti=False,corrupt=False):
        out=(C.c_float*(800*128))();ok=self.lib.fixture_model_features(out,anti,corrupt,rate)
        return ok,out
    def test_hann_scaling_and_mel_filters_match_an_analytic_bin_centered_tone(self):
        # A periodic Hann gives magnitude N*A/4 at the tone bin, half that
        # at its two neighbours. The model divides magnitudes by sqrt(N).
        def mel(hz):return hz/(200/3) if hz<1000 else 15+math.log(hz/1000)/(math.log(6.4)/27)
        def hz(m):return m*(200/3) if m<15 else 1000*math.exp((m-15)*(math.log(6.4)/27))
        for rate in (22050,48000):
            ok,out=self.features(rate);self.assertEqual(ok,1)
            lower,upper=mel(30),mel(11000)
            for b in range(128):
                left,center,right=[hz(lower+(upper-lower)*(b+k)/129) for k in (0,1,2)]
                magnitude=0
                for bin_index,amplitude in ((19,.4),(20,.8),(21,.4)):
                    frequency=bin_index*22050/1024
                    magnitude+=amplitude*max(0,min((frequency-left)/(center-left),(right-frequency)/(right-center)))
                expected=math.log1p(1000*magnitude)
                self.assertAlmostEqual(out[400*128+b],expected,delta=.002)
    def test_phase_table_and_grouped_resampling(self):
        self.assertEqual(self.lib.check_model_frontend(),1)
    def test_antiphase_stereo_does_not_cancel_the_signal(self):
        ok,normal=self.features();self.assertEqual(ok,1)
        ok,anti=self.features(anti=True);self.assertEqual(ok,1)
        self.assertEqual(bytes(normal),bytes(anti))
    def test_rejected_input_cannot_poison_subsequent_requests(self):
        ok,before=self.features();self.assertEqual(ok,1)
        self.assertEqual(self.features(corrupt=True)[0],0)
        ok,after=self.features();self.assertEqual(ok,1)
        self.assertEqual(bytes(before),bytes(after))
        self.assertEqual(self.lib.reject_short_model_input(),1)


if __name__=='__main__':unittest.main()
