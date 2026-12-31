# SPDX-License-Identifier: MIT
"""End-to-end source votes through a real capture ring, without a device."""
import math
import random
import shutil
import unittest
from array import array
from live_benchmark import BUSY,RATE,STRAIGHT,Stream,score,worker
from tempo_signals import impulses
from tempo_analysis import Analyzer
from live_tempo import LiveTempoLock


class ScoreTests(unittest.TestCase):
    def test_require_five_seconds_after_a_change(self):
        rows=[(i/2,120 if i>=111 else 90,120 if i>=110 else 90) for i in range(1,121)]
        self.assertIsNone(score(rows,120,1,30))
        self.assertEqual(score(rows,120,2,30),25)


@unittest.skipUnless(shutil.which('cc'),'C compiler unavailable')
class LivePulseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        context=worker()
        cls.lib=context.__enter__()
        cls.addClassCleanup(context.__exit__,None,None,None)

    def stream(self):
        value=Stream(self.lib)
        self.addCleanup(value.close)
        return value

    def close_to(self,rows,bpm,after):
        checked=[v for t,_,v in rows if t>=after]
        self.assertTrue(checked)
        for v in checked:self.assertLessEqual(abs((v or 0)-bpm),.02*bpm,(bpm,rows))

    def test_causal_float_replay_matches_live_capture_even_after_a_gap(self):
        capture=self.stream()
        tracker=LiveTempoLock()
        with Analyzer(self.lib) as replay:
            replay.live=True
            source=impulses(90,8,**BUSY)+bytes(4*RATE*2)+impulses(128,8,**STRAIGHT)
            for i in range(0,len(source),4*24000):
                pcm=source[i:i+4*24000]
                now,_,current=capture.poll(pcm)
                samples=array('f',(value/32768 for value in array('h',pcm)))
                replay.push(samples)
                replay.cursor[0]=replay.frames
                result=replay.result()
                self.assertEqual(result['live_window'],capture.analyzer.native_result()['live_window'])
                self.assertEqual(tracker.observe(result,now,replay.epoch)[0],current)
            self.assertAlmostEqual(current,128,delta=1)
            before=replay.native_result()
            samples[-1]=math.nan
            with self.assertRaises(ValueError):replay.push(samples)
            self.assertEqual(replay.native_result(),before)

    def test_strong_offbeats_missing_kicks_and_subdivisions(self):
        for bpm in (50,74,96,120,174,210):
            with self.subTest(bpm=bpm):
                s=self.stream()
                rows=s.play(impulses(bpm,12,**BUSY))
                self.close_to(rows,bpm,7)
                self.assertTrue(s.current.locked)
                # The first sparse group has a tempting 100 BPM hat train.
                if bpm==50:self.assertTrue(all(v is None or v<60 for _,_,v in rows))

    def test_real_clock_change_and_stable_texture_change(self):
        for start,end in ((90,180),(180,90),(120,90),(90,120)):
            with self.subTest(start=start,end=end):
                s=self.stream()
                rows=s.play(impulses(start,20,**STRAIGHT))
                self.close_to(rows,start,6)
                rows=s.play(impulses(end,26,**STRAIGHT))
                self.close_to(rows,end,42 if max(start,end)==180 else 34)
        s=self.stream()
        for options in (STRAIGHT,BUSY,{}):
            self.close_to(s.play(impulses(120,12,**options)),120,6)

    def test_brief_octave_fill_and_sustained_change_are_distinct(self):
        for start,end in ((90,180),(180,90)):
            with self.subTest(start=start):
                s=self.stream()
                self.close_to(s.play(impulses(start,16,**STRAIGHT)),start,6)
                fill=impulses(end,4,**STRAIGHT)+impulses(start,16,**STRAIGHT)
                self.close_to(s.play(fill),start,16)
                self.close_to(s.play(impulses(end,16,**STRAIGHT)),end,45)

    def test_octave_fill_between_polls_with_displaced_downbeats(self):
        # Start partway through the pattern. The fast hits then align with
        # the slow pulse, a strong but misleading cue for a tempo change.
        for bpm,offset,delay in ((90,3.2,0.),(85,0.,0.),(96,1.1294,0.),(90,.52,.28)):
            with self.subTest(bpm=bpm,offset=offset):
                s=self.stream()
                first=round(offset*RATE)*4
                slow=impulses(bpm,36,**STRAIGHT)
                fast=impulses(2*bpm,36,**STRAIGHT)
                before=first+16*RATE*4
                after=before+4*RATE*4
                pcm=slow[first:before]+fast[before:after]+slow[after:after+10*RATE*4]
                lead=4*round(delay*RATE)
                if lead:s.poll(pcm[:lead])
                self.close_to(s.play(pcm[lead:]),bpm,8)

    def test_capture_rollover_after_long_gesture_needs_current_support(self):
        s=self.stream()
        self.close_to(s.play(impulses(120,12,**BUSY)),120,7)
        before=s.analyzer.epoch
        def resume(pcm):
            s.current.update(None,0.,s.frames/RATE+19.5,s.analyzer.epoch)
            return s.poll(pcm)[2]
        self.assertAlmostEqual(resume(impulses(120,20,**BUSY)),120,delta=1)
        self.assertNotEqual(s.analyzer.epoch,before)
        self.assertIsNone(resume(impulses(90,20,**BUSY)))
        self.assertIsNone(resume(bytes(RATE*20*4)))

    def test_new_source_and_long_gap_need_fresh_support(self):
        s=self.stream()
        self.close_to(s.play(impulses(90,8)),90,6)
        before=s.analyzer.epoch
        silence=bytes(4*RATE*3)
        rows=s.play(silence)
        self.assertAlmostEqual(rows[-1][2],90,delta=1)
        self.assertEqual(s.analyzer.epoch,before)
        rows=s.play(impulses(128,9,offset=.13))
        self.assertNotEqual(s.analyzer.epoch,before)
        self.assertIsNone(rows[0][2])
        self.assertLess(s.analyzer.native_result()['context_seconds'],9)
        self.close_to(rows,128,18)
        self.lib.test_capture_reset(s.engine)
        rows=s.play(impulses(85,8))
        self.assertIsNone(rows[0][2])
        self.close_to(rows,85,27)

    def test_duplicate_polls_and_pressure_cannot_refresh_a_lock(self):
        s=self.stream()
        self.close_to(s.play(impulses(90,9)),90,6)
        evidence=s.analyzer.result()
        when=s.current.last_good
        for now in (10,15,20):
            self.assertAlmostEqual(s.current.observe(evidence,now,s.analyzer.epoch)[0],90,delta=1)
            self.assertEqual(s.current.last_good,when)
        self.assertIsNone(s.current.update(None,0.,when+30,s.analyzer.epoch)[0])
        self.assertFalse(s.current.locked)

    def test_stationary_tone_silence_and_noise_cannot_start_a_clock(self):
        tone=array('h',[round(10000*math.sin(math.tau*i*440/RATE)) for i in range(RATE) for _ in range(2)])
        for signal in (tone.tobytes()*10,bytes(RATE*40),random.Random(309).randbytes(RATE*40)):
            self.assertFalse(any(v for _,_,v in self.stream().play(signal)))

    def test_unaligned_capture_and_expiry_without_stale_votes(self):
        s=self.stream()
        rows=s.play(impulses(128,12,**BUSY),frames=24091)
        self.close_to(rows,128,7)
        s.analyzer.discard(s.engine)
        self.assertIsNone(s.poll(bytes(4*24000))[2])
        self.assertFalse(s.current.locked)
