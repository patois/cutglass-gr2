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

if __name__=='__main__':unittest.main()
