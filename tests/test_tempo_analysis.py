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
from tempo_analysis import Analyzer,TrackEvidence
from array import array

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler=shutil.which('cc')
        if not compiler:raise unittest.SkipTest('C compiler unavailable')
        cls.work=tempfile.TemporaryDirectory()
        path=Path(cls.work.name)/'tempo.so'
        subprocess.run([compiler,'-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',str(Path(__file__).with_name('tempo_worker.c')),'-ldl','-pthread','-o',str(path),'-lm'],check=True)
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
    def test_grouped_lags_match_scalar_through_short_windows_and_quiet_tails(self):
        import random
        compare=self.lib.test_lags
        compare.argtypes=[C.POINTER(C.c_double),C.c_int,C.c_int]
        compare.restype=C.c_int
        rng=random.Random(67)
        # All eight possible scalar tails, plus both lag cutoffs.
        for n in (*range(400,409),454,455,456,457,605,606,607,608,609,799,800,1599,1600):
            samples=[rng.uniform(-1,1) for _ in range(n)]
            for signal in (samples,[1.]+[x*1e-10 for x in samples[1:]],[0.]*n):
                data=(C.c_double*n)(*signal)
                for limit in (454,606):
                    self.assertEqual(compare(data,n,limit),-1,(n,limit))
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
    def test_competing_metrical_hypotheses_survive_before_fusion(self):
        class Candidate(C.Structure):
            _fields_=[('bpm',C.c_double),('strength',C.c_double),('sequence',C.c_double)]
        data=self.pcm(128,2);buf=(C.c_float*len(data))(*data);out=(Candidate*12)()
        count=self.lib.candidates(buf,len(data),out)
        for bpm in (128,64):self.assertTrue(any(abs(row.bpm-bpm)<.6 for row in out[:count]))
        self.assertTrue(all(0<=row.strength<=1 and row.sequence>0 for row in out[:count]))
    def test_digital_silence_matches_full_transform_after_sound_returns(self):
        same=self.lib.test_same_spectral_state
        same.argtypes=[C.c_void_p,C.c_void_p]
        frames=48000
        music=array('f',[0.])*(2*frames)
        self.lib.fixture((C.c_float*len(music)).from_buffer(music),frames,128,3)
        # Negative zero forces the full transform on a silent window.
        # Flush those signed samples from the ring before comparing state.
        for whiten in (False,True):
            with Analyzer(self.lib,whiten=whiten) as fast, Analyzer(self.lib,whiten=whiten) as full:
                for gap in (2049,7919,48000):
                    for worker,zero in ((fast,0.),(full,-0.)):
                        worker.push(music)
                        worker.push(array('f',[zero])*(gap*2))
                        worker.push(music[:2*4096])
                    self.assertTrue(same(fast.handle,full.handle),(whiten,gap))
                self.assertEqual(fast.native_result(),full.native_result())

    def test_spectral_streaming_across_decoder_chunks(self):
        for bpm,mode in ((b,m) for m in (0,1,2,3) for b in (40,50,60,70,83.33,90,100,112,123.45,128,140,150,160,174,180,200,210,239)):
            with self.subTest(bpm=bpm,mode=mode):
                frames=48000*16;pcm=(C.c_float*(frames*2))()
                self.lib.fixture(pcm,frames,bpm,mode);samples=array('f',pcm)
                with Analyzer(self.lib) as analyzer:
                    for start in range(0,len(samples),2*7919):analyzer.push(samples[start:start+2*7919])
                    result=analyzer.result();self.assertIsNotNone(result['bpm'])
                    self.assertLess(abs(result['bpm']-bpm),.6)
                    self.assertTrue(any(abs(row[0]-bpm)<.6 for row in result['candidates']))
                    self.assertTrue(0<=result['ambiguity']<=1)
                    evidence=TrackEvidence();evidence.add(result)
                    value,_=evidence.result()
                    if value is not None:self.assertLess(abs(value-bpm),.6)
    def test_subdivision_votes_need_four_seconds_of_source(self):
        frames=48000*4
        pcm=array('f',[0.])*(frames*2)
        for bpm in (90,176):
            self.lib.fixture((C.c_float*len(pcm)).from_buffer(pcm),frames,bpm,0)
            with Analyzer(self.lib) as analyzer:
                analyzer.push(memoryview(pcm)[:-2])
                early=analyzer.native_result()
                self.assertIsNone(early['bpm'])
                self.assertEqual(early['candidates'],[])
                self.assertEqual(early['confidence'],0)
                analyzer.push(memoryview(pcm)[-2:])
                self.assertLess(abs(analyzer.native_result()['bpm']-bpm),.6)

    def test_single_pass_previews_match_short_native_evidence(self):
        from source_tempo import short_preview
        for seconds,bpm,mode in ((4,70,0),(8,90,3),(12,174,4),(15,112,5)):
            with self.subTest(seconds=seconds,bpm=bpm,mode=mode):
                frames=48000*seconds;pcm=(C.c_float*(frames*2))()
                self.lib.fixture(pcm,frames,bpm,mode)
                with Analyzer(self.lib) as analyzer:
                    analyzer.push(pcm);native=analyzer.native_result()
                result=short_preview(native,False)
                self.assertIsNotNone(result)
                self.assertLess(abs(result[0]-bpm),.6)
                evidence=TrackEvidence();evidence.add(native)
                self.assertEqual(result,evidence.result())
        with Analyzer(self.lib) as analyzer:
            analyzer.push((C.c_float*(48000*8*2))())
            self.assertIsNone(short_preview(analyzer.native_result(),False))

    def test_overlapping_stereo_mono_and_silent_windows_match_direct_spectrum(self):
        import cmath
        value=self.lib.test_spectral_bin
        value.argtypes=[C.c_void_p,C.c_int];value.restype=C.c_double
        n=2048
        history=array('f',[0.]*(2*n))
        weights={k:[(.5-.5*math.cos(math.tau*j/(n-1)))*cmath.exp(-1j*math.tau*k*j/n)
                    for j in range(n)] for k in (1,3,7,8,17,25,26,76,77,213,214,257,1023,1024)}
        # One unmatched sample must survive matching hops until it has
        # actually left the window. Exercise wrap, polarity and silence.
        with Analyzer(self.lib) as analyzer:
            # 480 and 2048 share a 32-frame divisor. Exercise every
            # ring offset, including the final pair before wrap.
            for hop in range(64):
                block=array('f',[0.]*960)
                if 2<=hop<18:
                    for j in range(480):
                        x=math.sin(.043*(480*hop+j))
                        block[2*j]=x
                        block[2*j+1]=-x if hop==12 else x
                # Feed each side alone long enough to expel the peer's
                # last sample. Both single-channel windows still average
                # the active power with the silent channel.
                if 23<=hop<35:block[2*321+int(hop>=29)]=.75
                if hop>=38:
                    block[0]=.25;block[3]=-.5
                    block[-4]=.125;block[-1]=.75
                if hop==1:block[-1]=.9
                analyzer.push(block)
                history=history[960:]+block
                for k,window in weights.items():
                    power=sum(abs(sum(x*w for x,w in zip(history[ch::2],window)))**2 for ch in (0,1))*.5
                    level=math.sqrt(power)*100/n
                    expected=math.log1p(level**2 if k<8 else level)
                    self.assertAlmostEqual(value(analyzer.handle,k),expected,places=9,msg=(hop,k))

    def test_every_positive_bin_with_asymmetric_stereo_impulses(self):
        value=self.lib.test_spectral_bin
        value.argtypes=[C.c_void_p,C.c_int];value.restype=C.c_double
        n=2048
        # Five hops put the FFT window across the circular buffer boundary.
        pcm=array('f',[0.]*(2*2400))
        pairs=(((1,.5),(913,-.75)),((176,.25),(1835,1.)))
        for ch,channel in enumerate(pairs):
            for index,amplitude in channel:
                pcm[2*(2400-n+index)+ch]=amplitude
        with Analyzer(self.lib) as analyzer:
            analyzer.push(pcm)
            for k in range(1,n//2+1):
                power=0.
                for channel in pairs:
                    a,b=(v*(.5-.5*math.cos(math.tau*j/(n-1))) for j,v in channel)
                    phase=math.tau*k*(channel[1][0]-channel[0][0])/n
                    power+=.5*(a*a+b*b+2*a*b*math.cos(phase))
                scaled=math.sqrt(power)*100/n
                expected=math.log1p(scaled**2 if k<8 else scaled)
                self.assertAlmostEqual(value(analyzer.handle,k),expected,places=10,msg=k)

    def test_spectral_invalid_chunk_is_atomic_and_silence_expires(self):
        frames=48000*16;pcm=(C.c_float*(frames*2))();self.lib.fixture(pcm,frames,128,0)
        with Analyzer(self.lib) as analyzer:
            analyzer.push(array('f',pcm));before=analyzer.result()
            for bad in (math.nan,math.inf):
                with self.assertRaises(ValueError):analyzer.push(array('f',[0.,0.,bad,0.]))
                self.assertEqual(analyzer.result(),before)
            analyzer.push(array('f',[0.])*(frames*2));self.assertIsNone(analyzer.result()['bpm'])

    def test_live_capture_incremental_epoch_reset_and_overwritten_history(self):
        lib=self.lib;lib.test_capture_open.restype=C.c_void_p
        lib.deck_append_float.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        lib.test_capture_reset.argtypes=[C.c_void_p];lib.test_capture_close.argtypes=[C.c_void_p]
        engine=lib.test_capture_open();self.assertTrue(engine)
        frames=48000*16;pcm=(C.c_float*(frames*2))()
        try:
            with Analyzer(lib) as live:
                self.lib.fixture(pcm,frames,128,0);lib.deck_append_float(engine,pcm,frames)
                self.assertTrue(live.capture(engine));first=live.result()
                first_epoch=live.epoch
                self.assertLess(abs(first['bpm']-128),.6)
                self.assertEqual(first['context_seconds'],16)
                self.assertTrue(live.capture(engine));self.assertEqual(live.result(),first)
                lib.test_capture_reset(engine);self.assertTrue(live.capture(engine))
                self.assertNotEqual(live.epoch,first_epoch)
                self.assertIsNone(live.result()['bpm'])
                self.assertEqual(live.result()['context_seconds'],0)
                self.lib.fixture(pcm,frames,90,0);lib.deck_append_float(engine,pcm,frames)
                self.assertTrue(live.capture(engine));self.assertLess(abs(live.result()['bpm']-90),.6)
                second_epoch=live.epoch
                # Falling behind the source ring resets analysis instead of
                # combining a stale window with a discontinuous new one.
                self.lib.fixture(pcm,frames,160,0)
                for _ in range(2):lib.deck_append_float(engine,pcm,frames)
                self.assertTrue(live.capture(engine));self.assertLess(abs(live.result()['bpm']-160),.6)
                self.assertNotEqual(live.epoch,second_epoch)
        finally:lib.test_capture_close(engine)

    def test_short_single_pass_keeps_model_policy_without_pcm_storage(self):
        from unittest.mock import Mock,patch
        lib=self.lib;lib.test_model_buffer.argtypes=[C.c_void_p]
        pool=Mock()
        with patch('tempo_analysis.pool_for',return_value=pool):
            for frames in (48000*4,48000*16-1):
                pcm=(C.c_float*(frames*2))()
                lib.fixture(pcm,frames,120,0)
                with Analyzer(lib) as reference,Analyzer(lib,file_frames=frames) as short:
                    self.assertTrue(lib.test_model_buffer(reference.handle))
                    self.assertFalse(lib.test_model_buffer(short.handle))
                    self.assertIsNotNone(short.model)
                    for analyzer in (reference,short):analyzer.push(pcm)
                    self.assertEqual(short.native_result(),reference.native_result())
                    self.assertEqual(short.result(),reference.result())
                    self.assertIsNone(short.snapshot())
            with Analyzer(lib,file_frames=48000*16) as full:
                self.assertTrue(lib.test_model_buffer(full.handle))
            pool.submit.assert_not_called()

    def test_worker_start_failure_does_not_leak_a_native_analyzer(self):
        from unittest.mock import Mock,patch
        lib=Mock()
        with patch('tempo_analysis.pool_for',side_effect=RuntimeError('worker start')):
            with self.assertRaises(RuntimeError):Analyzer(lib)
        lib.deck_tempo_open.assert_not_called()
        lib.deck_tempo_model_enable.return_value=0
        with patch('tempo_analysis.pool_for',return_value=Mock()):
            with self.assertRaises(MemoryError):Analyzer(lib)
        lib.deck_tempo_close.assert_called_once_with(lib.deck_tempo_open.return_value)

    def test_block_transfers_match_scalar_history_at_unaligned_hops_and_wraps(self):
        same=self.lib.test_same_spectral_state
        same.argtypes=[C.c_void_p,C.c_void_p]
        push=self.lib.test_push_scalar
        push.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        for whiten in (False,True):
            with Analyzer(self.lib,whiten=whiten) as block,Analyzer(self.lib,whiten=whiten) as scalar:
                for n in (1,2,3,7,466,1,479,480,481,2047,2048,2049,7919,23999):
                    samples=array('f',((i%193-96)/101 for i in range(2*n)))
                    block.push(samples)
                    self.assertTrue(push(scalar.handle,(C.c_float*len(samples)).from_buffer(samples),n))
                    self.assertTrue(same(block.handle,scalar.handle),(whiten,n))

    def test_nonfinite_samples_cannot_partially_advance_a_tempo_window(self):
        same=self.lib.test_same_spectral_state
        same.argtypes=[C.c_void_p,C.c_void_p]
        with Analyzer(self.lib) as actual,Analyzer(self.lib) as expected:
            # One valid frame would complete the next feature tick.
            before=array('f',[.375,-.125])*479
            for analyzer in (actual,expected):analyzer.push(before)
            for frames in (1,3,7,8,11,17):
                samples=array('f',[.375,-.125])*frames
                for index in range(len(samples)):
                    value=samples[index]
                    for bad in (math.inf,-math.inf,math.nan):
                        samples[index]=bad
                        with self.assertRaises(ValueError):actual.push(samples)
                    samples[index]=value
            self.assertEqual(actual.frames,479)
            self.assertTrue(same(actual.handle,expected.handle))
            for analyzer in (actual,expected):analyzer.push(samples)
            self.assertTrue(same(actual.handle,expected.handle))

    def test_optional_model_snapshot_is_source_ordered_bounded_and_reset_safe(self):
        frames=48000*16;lib=self.lib
        lib.test_capture_open.restype=C.c_void_p
        lib.deck_append_float.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        lib.test_capture_reset.argtypes=[C.c_void_p];lib.test_capture_close.argtypes=[C.c_void_p]
        engine=lib.test_capture_open();self.assertTrue(engine)
        try:
            with Analyzer(lib) as analyzer:
                self.assertEqual(lib.deck_tempo_model_enable(analyzer.handle),1)
                self.assertIsNone(analyzer.snapshot())
                samples=array('f',[0.])*(frames*2)
                samples[0]=.125;samples[700]=.25;samples[-1]=.5
                pointer=(C.c_float*len(samples)).from_buffer(samples)
                lib.deck_append_float(engine,pointer,frames);self.assertTrue(analyzer.capture(engine))
                self.assertEqual(analyzer.snapshot(),samples.tobytes())
                tail=array('f',[.0625,-.0625])*128
                pointer=(C.c_float*len(tail)).from_buffer(tail)
                lib.deck_append_float(engine,pointer,128);self.assertTrue(analyzer.capture(engine))
                self.assertEqual(analyzer.snapshot(),(samples[256:]+tail).tobytes())
                epoch=analyzer.epoch;lib.test_capture_reset(engine);self.assertTrue(analyzer.capture(engine))
                self.assertNotEqual(analyzer.epoch,epoch);self.assertIsNone(analyzer.snapshot())
        finally:lib.test_capture_close(engine)

    def test_unaligned_live_and_model_wraps_preserve_stereo_order(self):
        frames=48000*16;lib=self.lib
        lib.test_capture_open.restype=C.c_void_p
        lib.deck_append_float.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        lib.test_capture_close.argtypes=[C.c_void_p]
        lib.deck_snapshot_at.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_uint64]
        engine=lib.test_capture_open();self.assertTrue(engine)
        try:
            with Analyzer(lib) as analyzer:
                self.assertEqual(lib.deck_tempo_model_enable(analyzer.handle),1)
                history=array('f')
                def append(count):
                    block=array('f',[0.])*(count*2)
                    for i in range(max(0,count-200),count):
                        block[2*i]=(i%97)/128
                        block[2*i+1]=-(i%61)/64
                    history.extend(block)
                    lib.deck_append_float(engine,(C.c_float*len(block)).from_buffer(block),count)
                    self.assertTrue(analyzer.capture(engine))
                append(frames-37)
                self.assertIsNone(analyzer.snapshot())
                append(91)
                self.assertEqual(analyzer.snapshot(),history[-frames*2:].tobytes())
                append(48000*20-len(history)//2-23)
                append(119)
                expected=history[-frames*2:].tobytes()
                self.assertEqual(analyzer.snapshot(),expected)
                out=(C.c_int16*238)()
                self.assertEqual(lib.deck_snapshot_at(engine,out,119,len(history)//2),119)
                self.assertEqual(list(out),[int(x*32768) for x in history[-238:]])
                with self.assertRaises(ValueError):analyzer.push(array('f',[.25,-.25,0.,math.nan]))
                self.assertEqual(analyzer.snapshot(),expected)
        finally:lib.test_capture_close(engine)

    def test_discarded_capture_history_is_not_replayed_when_the_clock_resumes(self):
        lib=self.lib;lib.test_capture_open.restype=C.c_void_p
        lib.deck_append_float.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
        lib.test_capture_close.argtypes=[C.c_void_p]
        engine=lib.test_capture_open();self.assertTrue(engine)
        try:
            with Analyzer(lib) as analyzer:
                frames=48000*16;pcm=(C.c_float*(frames*2))()
                lib.fixture(pcm,frames,128,0);lib.deck_append_float(engine,pcm,frames)
                self.assertTrue(analyzer.capture(engine));self.assertLess(abs(analyzer.result()['bpm']-128),.6)
                before=analyzer.epoch;analyzer.discard(engine)
                self.assertEqual(analyzer.epoch[0],before[0]);self.assertNotEqual(analyzer.epoch[1],before[1])
                self.assertTrue(analyzer.capture(engine));self.assertEqual(analyzer.result()['context_seconds'],0)
                silence=(C.c_float*(48000*2*2))();lib.deck_append_float(engine,silence,48000*2)
                self.assertTrue(analyzer.capture(engine));result=analyzer.result()
                self.assertEqual(result['context_seconds'],2);self.assertIsNone(result['bpm'])
        finally:lib.test_capture_close(engine)

    def test_alternating_accents_keep_the_supported_beat_rate(self):
        import random
        self.lib.pulse_bands.argtypes=[C.c_void_p,C.c_int,C.c_void_p]
        self.lib.pulse_bands.restype=C.c_double
        for bpm in (110,128,148,174,208):
            for weak in (0.,.16,.3):
                with self.subTest(bpm=bpm,weak=weak):
                    rng=random.Random(137);data=[];period=6000/bpm
                    for band in range(4):
                        row=[rng.random()*.0001 for _ in range(1600)]
                        for n in range(math.ceil(1600/period)):
                            center=5.4+n*period+band*.2;amplitude=(1 if n%2==0 else weak)*(1-band*.1)
                            for j in range(max(0,int(center)-5),min(1600,int(center)+6)):
                                row[j]+=amplitude*math.exp(-.5*((j-center)/.9)**2)
                        data.extend(row)
                    buf=(C.c_float*len(data))(*data);confidence=C.c_double()
                    result=self.lib.pulse_bands(buf,1600,C.byref(confidence))
                    self.assertLess(abs(result-(bpm if weak else bpm/2)),.6)
                    self.assertGreaterEqual(confidence.value,.32)
    def test_nonperiodic_features_do_not_gain_a_pulse_from_harmonics(self):
        import random
        rng=random.Random(197);data=(C.c_float*6400)(*[.02+.03*rng.random() for _ in range(6400)])
        self.lib.pulse_bands.argtypes=[C.c_void_p,C.c_int,C.c_void_p];self.lib.pulse_bands.restype=C.c_double
        confidence=C.c_double();self.assertEqual(self.lib.pulse_bands(data,1600,C.byref(confidence)),0)

    def metrical(self,data):
        self.lib.metrical_bands.argtypes=[C.c_void_p,C.c_int,C.c_void_p]
        self.lib.metrical_bands.restype=C.c_double
        confidence=C.c_double();buf=(C.c_float*len(data))(*data)
        value=self.lib.metrical_bands(buf,len(data)//4,C.byref(confidence))
        return value,confidence.value
    @staticmethod
    def attacks(bpm,amplitude=1.,offset=5.4):
        row=[0.]*1600;period=6000/bpm
        for n in range(math.ceil(1600/period)):
            center=offset+n*period
            for j in range(max(0,int(center)-5),min(1600,int(center)+6)):
                row[j]+=amplitude*math.exp(-.5*((j-center)/.9)**2)
        return row
    def test_instrument_timing_disambiguates_subdivision_heavy_hiphop_and_dnb(self):
        for bpm,bass,hats in ((90,180,360),(170,170,340)):
            with self.subTest(bpm=bpm):
                data=self.attacks(bass)+self.attacks(bass)+self.attacks(bpm/2,offset=8.2)+self.attacks(hats)
                value,confidence=self.metrical(data)
                self.assertLess(abs(value-bpm),.6);self.assertGreaterEqual(confidence,.32)
    def test_isolated_noise_cannot_invent_a_double_rate_backbeat(self):
        for bpm in (60,90,128,174):
            with self.subTest(bpm=bpm):
                data=self.attacks(bpm)+[0.]*1600+self.attacks(bpm)+[0.]*1600
                self.assertLess(abs(self.metrical(data)[0]-bpm),.6)
    def test_metrical_profile_retains_alternating_accents_and_real_missing_pulses(self):
        for bpm in (110,128,148,174,208):
            for weak in (0.,.16,.3):
                with self.subTest(bpm=bpm,weak=weak):
                    period=6000/bpm;row=[0.]*1600
                    for n in range(math.ceil(1600/period)):
                        center=5.4+n*period
                        for j in range(max(0,int(center)-5),min(1600,int(center)+6)):
                            row[j]+=(1 if n%2==0 else weak)*math.exp(-.5*((j-center)/.9)**2)
                    self.assertLess(abs(self.metrical(row*4)[0]-(bpm if weak else bpm/2)),.6)
    def test_metrical_profile_rejects_nonperiodic_features(self):
        import random
        rng=random.Random(197)
        self.assertEqual(self.metrical([.02+.03*rng.random() for _ in range(6400)])[0],0)
    def test_spectral_isolated_kicks_and_noise_pulses_keep_their_source_rate(self):
        for mode in (4,5):
            for bpm in (60,90,128,174,208):
                with self.subTest(mode=mode,bpm=bpm):
                    frames=16*48000;pcm=(C.c_float*(frames*2))();self.lib.fixture(pcm,frames,bpm,mode)
                    with Analyzer(self.lib) as analyzer:
                        analyzer.push(array('f',pcm));value=analyzer.result()['bpm']
                    self.assertIsNotNone(value);self.assertLess(abs(value-bpm),.6)

    def test_constant_tone_has_no_periodic_attacks(self):
        frames=8*48000;pcm=(C.c_float*(frames*2))();out=(C.c_float*1600)()
        for i in range(frames):pcm[2*i]=pcm[2*i+1]=.3*math.sin(2*math.pi*220*i/48000)
        count=self.lib.features(pcm,frames,out)
        self.assertIsNone(self.analyze(list(out[:count]))[0])

if __name__=='__main__':unittest.main()
