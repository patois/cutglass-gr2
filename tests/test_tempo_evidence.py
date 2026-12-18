# SPDX-License-Identifier: MIT
"""Whole-track ambiguity and confidence coverage, independent of PCM fixtures."""
from pathlib import Path
import importlib.util
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo_analysis import TrackEvidence


def result(*rows):return dict(candidates=rows)


class Tests(unittest.TestCase):
    def test_silent_intro_outro_do_not_outvote_rhythmic_music(self):
        evidence=TrackEvidence()
        for _ in range(10):evidence.add(result())
        for bpm in (127.9,128.1,128.,128.03):evidence.add(result((bpm,.8,2),(64,.75,.9)))
        value,confidence=evidence.result();self.assertLess(abs(value-128),.05);self.assertGreater(confidence,.7)
        for _ in range(10):evidence.add(result())
        self.assertEqual(evidence.regions,4);self.assertEqual(evidence.result(),(value,confidence))
    def test_equally_supported_metrical_hypotheses_stay_unknown(self):
        evidence=TrackEvidence()
        for _ in range(8):evidence.add(result((70,.9,1),(140,.9,1)))
        self.assertEqual(evidence.result(),(None,0.))
    def test_changing_tempo_and_unrelated_regions_do_not_average(self):
        evidence=TrackEvidence()
        for _ in range(4):
            evidence.add(result((90,.9,1)));evidence.add(result((128,.9,1)))
        self.assertEqual(evidence.result(),(None,0.))
    def test_invalid_candidates_are_ignored_and_storage_is_bounded(self):
        evidence=TrackEvidence();evidence.add(result((math.nan,.9,1),(120,math.inf,1),(80,.8,-1),(900,.9,1)))
        self.assertEqual(evidence.result(),(None,0.))
        for n in range(10000):evidence.add(result((40+(n%200),.8,1)))
        self.assertLess(len(evidence.bins),365)
    def test_benchmark_reports_strict_and_octave_accuracy_separately(self):
        spec=importlib.util.spec_from_file_location('benchmark_tempo',Path(__file__).resolve().parents[1]/'tools/benchmark-tempo.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        metrics=module.metrics([dict(reference=120,estimated=60),dict(reference=120,estimated=120),dict(reference=90,estimated=None)])
        self.assertEqual(metrics['strict'],1/3);self.assertEqual(metrics['octave_tolerant'],2/3);self.assertEqual(metrics['coverage'],2/3)


if __name__=='__main__':unittest.main()
