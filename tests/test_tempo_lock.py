# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from tempo_lock import TempoLock,consensus

class Tests(unittest.TestCase):
    def established(self):
        lock=TempoLock()
        for i in range(9):lock.update(128+(.06 if i%2 else -.06),.85,i*.5,'usb')
        self.assertTrue(lock.locked);return lock
    def test_solid_number_rejects_jitter_weak_evidence_and_short_octave_errors(self):
        lock=self.established();value=lock.value
        for i in range(24):
            bpm,confidence=lock.update((128.4,127.6,64,140)[i%4],(.8,.8,.9,.2)[i%4],4.5+i*.5,'usb')
            self.assertEqual(bpm,value)
        self.assertTrue(lock.locked)
    def test_sustained_real_change_can_replace_a_lock_but_a_single_peak_cannot(self):
        lock=self.established();old=lock.value
        self.assertEqual(lock.update(140,.95,4.5,'usb')[0],old)
        for i in range(13):value,_=lock.update(140,.85,5+i*.5,'usb')
        self.assertAlmostEqual(value,140)
    def test_sparse_outliers_separated_by_weak_evidence_never_form_a_new_lock(self):
        lock=self.established();old=lock.value
        for i in range(10):
            value,_=lock.update(140,.95,4.5+i*2,'usb');self.assertEqual(value,old)
            value,_=lock.update(None,0,5+i*2,'usb');self.assertEqual(value,old)

    def test_long_break_holds_then_expires_and_source_changes_reset_immediately(self):
        lock=self.established();old=lock.value
        self.assertEqual(lock.update(None,0,20,'usb')[0],old)
        self.assertIsNone(lock.update(None,0,35,'usb')[0])
        self.assertEqual(lock.update(125,.8,36,'analog')[0],125)
        self.assertFalse(lock.locked)
    def test_small_consistent_offset_requires_time_and_only_slews_slowly(self):
        lock=self.established();old=lock.value
        for i in range(14):self.assertEqual(lock.update(128.5,.9,4.5+i*.5,'usb')[0],old)
        for i in range(14,32):
            previous=lock.value;lock.update(128.5,.9,4.5+i*.5,'usb')
            self.assertLessEqual(abs(lock.value-previous),.0400001)
        self.assertGreater(lock.value,old)
    def test_octave_change_needs_longer_than_an_ordinary_tempo_change(self):
        lock=self.established();old=lock.value
        for i in range(30):self.assertEqual(lock.update(64,.95,4.5+i*.5,'usb')[0],old)
        for i in range(30,36):value,_=lock.update(64,.95,4.5+i*.5,'usb')
        self.assertEqual(value,64)
    def test_file_consensus_skips_silent_intro_and_rejects_conflicting_windows(self):
        self.assertEqual(consensus([(None,0),(128,.8),(128.4,.9)])[0],128.2)
        self.assertEqual(consensus([(64,.95),(128,.8),(128.2,.9)])[0],128.1)
        self.assertEqual(consensus([(110,.8),(128,.9),(145,.8)]),(None,0))
        self.assertEqual(consensus([(None,0),(128,.8),(None,0)]),(128,.8))

    @staticmethod
    def evidence(*rows):return dict(candidates=rows)
    def candidate_lock(self):
        lock=TempoLock()
        for i in range(17):lock.observe(self.evidence((90,.8,1.2),(180,.8,.4)),i*.5,'capture')
        self.assertTrue(lock.locked);self.assertAlmostEqual(lock.value,90);return lock
    def test_candidate_tracking_waits_for_support_and_does_not_count_duplicates(self):
        lock=TempoLock();evidence=self.evidence((90,.8,1.2),*((180,.8,.4),)*12)
        self.assertEqual(lock.observe(evidence,0,'capture'),(None,0.))
        for i in range(1,17):value,_=lock.observe(evidence,i*.5,'capture')
        self.assertTrue(lock.locked);self.assertAlmostEqual(value,90)
    def test_brief_candidate_rank_reversal_preserves_the_established_alternative(self):
        lock=self.candidate_lock();old=lock.value
        for i in range(6):
            value,_=lock.observe(self.evidence((180,.9,1.25),(90,.8,1.2)),8.5+i*.5,'capture')
            self.assertEqual(value,old)
        self.assertTrue(lock.locked)
    def test_historical_candidate_cannot_refresh_without_current_source_support(self):
        lock=self.candidate_lock()
        for i in range(70):value,_=lock.observe(self.evidence((90,.25,.1)),8.5+i*.5,'capture')
        self.assertIsNone(value);self.assertFalse(lock.locked)
    def test_candidate_source_epoch_and_clock_reversal_drop_old_evidence(self):
        for key,now in (('new-capture',8.5),('capture',1.)):
            with self.subTest(key=key,now=now):
                lock=self.candidate_lock()
                self.assertEqual(lock.observe(self.evidence((140,.9,1.2)),now,key),(None,0.))
                self.assertFalse(lock.locked)
    def test_sustained_new_candidate_replaces_the_old_tempo(self):
        lock=self.candidate_lock()
        for i in range(40):value,_=lock.observe(self.evidence((140,.9,1.4)),8.5+i*.5,'capture')
        self.assertAlmostEqual(value,140)
    def test_repeated_ambiguous_evidence_is_not_a_confident_tempo(self):
        lock=TempoLock()
        for i in range(80):value,_=lock.observe(self.evidence((90,.9,1),(180,.9,1)),i*.5,'capture')
        self.assertIsNone(value);self.assertFalse(lock.locked)
    def test_short_context_waits_for_backbeat_evidence_before_acquisition(self):
        lock=TempoLock()
        for i in range(16):
            evidence=dict(self.evidence((180,.9,1.4)),context_seconds=i*.5)
            self.assertIsNone(lock.observe(evidence,i*.5,'capture')[0]);self.assertFalse(lock.locked)
    def test_moderate_strength_needs_sustained_separated_support_to_lock(self):
        lock=TempoLock()
        for i in range(16):
            lock.observe(self.evidence((170,.49,1.4),(85,.5,.3)),i*.5,'capture')
            self.assertFalse(lock.locked)
        for i in range(16,25):value,_=lock.observe(self.evidence((170,.49,1.4),(85,.5,.3)),i*.5,'capture')
        self.assertTrue(lock.locked);self.assertAlmostEqual(value,170)
        self.assertLess(lock.confidence,.55)
    def test_moderate_octave_challenger_must_persist_before_replacing_a_lock(self):
        lock=self.candidate_lock();old=lock.value
        for i in range(30):
            value,_=lock.observe(self.evidence((180,.5,1.4)),8.5+i*.5,'capture')
            self.assertEqual(value,old)
        for i in range(30,65):value,_=lock.observe(self.evidence((180,.5,1.4)),8.5+i*.5,'capture')
        self.assertAlmostEqual(value,180);self.assertTrue(lock.locked)
    def test_supported_established_level_survives_a_sustained_octave_rank_reversal(self):
        lock=self.candidate_lock();old=lock.value
        for i in range(90):
            value,_=lock.observe(self.evidence((180,.85,1.4),(90,.7,1.)),8.5+i*.5,'capture')
            self.assertEqual(value,old)
        self.assertTrue(lock.locked)
    def test_strong_but_competing_levels_do_not_become_a_confident_lock(self):
        lock=TempoLock()
        for i in range(90):lock.observe(self.evidence((90,.9,1.4),(180,.9,1.)),i*.5,'capture')
        self.assertFalse(lock.locked)

if __name__=='__main__':unittest.main()
