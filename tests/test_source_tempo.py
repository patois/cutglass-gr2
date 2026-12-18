# SPDX-License-Identifier: MIT
"""Routing/cache behavior with fake source estimators; native DSP is checked separately."""
from array import array
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from source_tempo import SourceBeatCounters
from playlist import RATE,MAX_READ

class Tests(unittest.TestCase):
    def setUp(self):
        self.reads=[];owner=self
        class Audio:
            source='analog'
            def tempo(self,vinyl):owner.assertFalse(vinyl);return 90,.8
            def estimate_tempo(self,samples):return samples[0],.9
        class File:
            source=SimpleNamespace(samples_finite=lambda _:True)
            track=None;mode=False;looped=False
            def tempo_track(self):return self.mode,self.track,self.looped
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):owner.reads.append(track.path);return array('f',[track.bpm]*count*2)
            def cancel(self):pass
        self.files=[File(),File()];self.audio=[Audio(),Audio()]
        self.controllers=[SimpleNamespace(beats=True,values=dict(pitch=0,rpm=100/3)) for _ in range(2)]
        self.s=SimpleNamespace(files=self.files,audio=SimpleNamespace(decks=self.audio),controllers=self.controllers,router=SimpleNamespace(current=self.controllers[0]))
        self.counter=SourceBeatCounters(self.s,decoder_factory=Decoder,autostart=False)
    def track(self,path='song',bpm=120):return SimpleNamespace(path=Path(path),fingerprint=(1,2,3,4),frames=480,bpm=bpm)
    def test_live_uses_capture_and_target_speed_without_scratch_output(self):
        for held,speed in ((False,1),(True,-12),(False,.1)):
            self.controllers[0].held=held;self.controllers[0].velocity=speed
            self.assertEqual(self.counter.sample()[0],(90,.8))
        self.controllers[0].values.update(rpm=45,pitch=.08)
        self.assertAlmostEqual(self.counter.sample()[0][0],90*1.35*1.08)
    def test_file_uses_cached_original_track_and_ignores_background_input(self):
        self.files[0].mode=True;self.files[0].track=self.track()
        for held,speed in ((True,-8),(False,0),(True,6)):
            self.controllers[0].held=held;self.controllers[0].velocity=speed
            self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(len(self.reads),1)
        self.files[0].track=self.track('next',150);self.assertEqual(self.counter.sample()[0],(150,.9))
    def test_track_changed_during_analysis_does_not_publish_stale_tempo(self):
        self.files[0].mode=True;self.files[0].track=self.track()
        original=self.audio[0].estimate_tempo
        def changed(samples):
            self.files[0].track=self.track('next',150)
            return original(samples)
        self.audio[0].estimate_tempo=changed
        self.assertEqual(self.counter.sample()[0],(None,0))
        self.audio[0].estimate_tempo=original
        self.assertEqual(self.counter.sample()[0],(150,.9))
    def test_cross_deck_source_follows_original_peer_tempo_not_its_scratches(self):
        self.files[0].mode=True;self.files[0].track=self.track();self.audio[0].source='other';self.audio[1].source='other'
        self.controllers[0].values['rpm']=45
        self.assertAlmostEqual(self.counter.sample()[1][0],162)
        self.files[0].mode=False;self.assertEqual(self.counter.sample(),((None,0),(None,0)))

    def test_long_file_uses_three_regions_with_bounded_reads_and_skips_silent_intro(self):
        starts=[];owner=self
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):
                owner.assertLessEqual(count,MAX_READ)
                starts.append(start);return array('f',[128 if start else 0]*count*2)
            def cancel(self):pass
        self.counter.decoder_factory=Decoder
        self.files[0].mode=True;self.files[0].track=self.track();self.files[0].track.frames=48000*90
        self.assertEqual(self.counter.sample()[0],(128,.9))
        self.assertEqual(starts,[0,8*RATE,37*RATE,45*RATE,74*RATE,82*RATE])
        self.counter.sample();self.assertEqual(len(starts),6)
    def test_short_loop_is_repeated_to_analysis_window(self):
        lengths=[]
        self.files[0].mode=True;self.files[0].looped=True;self.files[0].track=self.track()
        original=self.audio[0].estimate_tempo
        def estimate(samples):lengths.append(len(samples));return original(samples)
        self.audio[0].estimate_tempo=estimate
        self.assertEqual(self.counter.sample()[0],(120,.9))
        self.assertEqual(lengths,[RATE*16*2])
    def test_file_between_sixteen_and_thirty_two_seconds_checks_its_tail(self):
        starts=[]
        class Decoder:
            def __init__(self,**kwargs):pass
            def read(self,track,start,count):starts.append(start);return array('f',[128]*count*2)
            def cancel(self):pass
        self.counter.decoder_factory=Decoder
        self.files[0].mode=True;self.files[0].track=self.track();self.files[0].track.frames=RATE*24
        self.assertEqual(self.counter.sample()[0],(128,.9))
        self.assertEqual(starts,[0,RATE*8,RATE*4,RATE*12,RATE*8,RATE*16])
    def test_stalled_capture_cannot_refresh_an_established_bpm_forever(self):
        now=[0.];count=[0]
        self.counter.clock=lambda:now[0]
        self.audio[0].status=lambda:SimpleNamespace(captured=count[0])
        for i in range(9):now[0]=i*.5;count[0]=i*24000;self.counter.sample()
        self.assertTrue(self.counter.trackers[0].locked)
        now[0]=15.;self.assertEqual(self.counter.sample()[0][0],90)
        now[0]=35.;self.assertIsNone(self.counter.sample()[0][0])
        now[0]=36.;count[0]+=48000;self.assertEqual(self.counter.sample()[0][0],90)

if __name__=='__main__':unittest.main()
