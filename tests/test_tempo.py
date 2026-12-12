# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import random
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo import estimate
class Tests(unittest.TestCase):
    def pulses(self,bpm):
        period=6000/bpm
        return [sum(math.exp(-.5*((i-n*period)/.75)**2) for n in range(30)) for i in range(800)]
    def test_regular_pulses_and_signed_speed_magnitude(self):
        for bpm in (70,90,120,150,180):
            measured,confidence=estimate(self.pulses(bpm))
            self.assertIsNotNone(measured);self.assertLess(abs(measured-bpm),1)
            self.assertGreater(confidence,.32)
    def test_silence_constant_noise_and_warmup(self):
        rng=random.Random(12)
        for features in ([0]*800,[.3]*800,[rng.random()*.1 for _ in range(800)],[0]*300):
            self.assertIsNone(estimate(features)[0])
    def test_recent_silence_clears_old_estimate(self):
        self.assertIsNone(estimate(self.pulses(120)[:600]+[0]*200)[0])
if __name__=='__main__':unittest.main()
