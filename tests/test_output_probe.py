# SPDX-License-Identifier: MIT
import math
import unittest
from output_probe import FRAME, analyze, analyze_motion, analyze_multitone_motion


def fixture(*, channel=0, position_error=0, gain=1, silent=False):
    rows = bytearray()
    for sign in (-1, 1):
        for n in range(600):
            position = 48000 + sign * n * 3.83
            sample = 0 if silent else round(.05 * 32767 * math.sin(math.tau * 100 * position / 48000))
            channels = (sample, 0) if channel == 0 else (0, sample)
            rows.extend(FRAME.pack(position + position_error, sign * 3.83, gain, 0, 0, *channels, 0))
    return rows


class Tests(unittest.TestCase):
    def check(self, data, **options):
        return analyze(data, **(dict(frequency=100, rate=3.83, channel=0) | options))

    def test_signed_stereo_channels_use_declared_phase_without_search(self):
        for channel in (0, 1):
            result = self.check(fixture(channel=channel), channel=channel)
            self.assertEqual(result['counts']['positive'], 600)
            self.assertEqual(result['counts']['negative'], 600)
            self.assertLess(result['pcm_peak_error'], 1 / 32768)
        with self.assertRaisesRegex(ValueError, 'match'):
            self.check(fixture(position_error=40))

    def test_empty_truncated_invalid_and_unsupported_inputs_fail(self):
        for data in (b'', fixture()[:-1], FRAME.pack(math.nan, 3.83, 1, 0, 0, 0, 0, 0)):
            with self.assertRaises(ValueError):
                self.check(data)
        for options in (dict(rate=64), dict(frequency=10000), dict(rate=0),
                        dict(minimum_per_direction=0), dict(channel=2)):
            with self.assertRaises(ValueError):
                self.check(fixture(), **options)

    def test_silence_muting_wrong_rate_and_one_direction_cannot_pass(self):
        for data in (fixture(silent=True), fixture(gain=0), fixture()[:600 * FRAME.size]):
            with self.assertRaises(ValueError):
                self.check(data)
        with self.assertRaises(ValueError):
            self.check(fixture(), rate=11.73)

    def test_skipped_frames_are_counted_and_cannot_replace_active_evidence(self):
        reduced = FRAME.pack(48000, 3.83, .5, 0, 0, 0, 0, 0)
        idle = FRAME.pack(48000, 0, 0, 0, 0, 0, 0, 0)
        result = self.check(fixture() + reduced * 100 + idle * 100)
        self.assertEqual(result['counts']['reduced_gain'], 100)
        self.assertEqual(result['counts']['off_rate'], 100)
        self.assertEqual(result['counts']['total'], 1400)

    def test_constant_source_position_cannot_masquerade_as_rate_evidence(self):
        # A constant quarter-wave sample matches the sine oracle but proves
        # neither motion nor active reconstruction at the declared velocity.
        data = b''.join(FRAME.pack(48120, sign * 3.83, 1, 0, 0, 1638, 0, 0)
                        for sign in (-1, 1) for _ in range(600))
        with self.assertRaisesRegex(ValueError, 'source travel'):
            self.check(data)

    def test_continuous_variable_motion_checks_gain_and_both_directions(self):
        data = bytearray()
        position = 48000.
        for sign in (-1, 1):
            for n in range(600):
                velocity = sign * (.5 + .2 * math.sin(n * .03))
                gain = 1 if n < 500 else .2
                pcm = round(.05 * 32767 * gain * math.sin(math.tau * 100 * position / 48000))
                data.extend(FRAME.pack(position, velocity, gain, 0, 0, pcm, 0, 0))
                position += velocity
        result = analyze_motion(data, frequency=100, channel=0)
        self.assertEqual(result['counts']['total'], 1200)
        self.assertEqual(result['counts']['reduced_gain'], 200)
        self.assertLess(result['pcm_peak_error'], 1 / 32768)

    def test_continuous_playback_requires_an_explicit_one_way_scope(self):
        data = fixture()[600 * FRAME.size:]
        with self.assertRaisesRegex(ValueError, 'directions'):
            analyze_motion(data, frequency=100, channel=0)
        result = analyze_motion(data, frequency=100, channel=0, directions=(1,))
        self.assertEqual(result['counts']['positive'], 600)

    def test_continuous_window_rejects_jumps_wrong_gain_and_hidden_bad_frames(self):
        data = bytearray(fixture()[600 * FRAME.size:])
        # A bad frame cannot hide outside the requested steady rate/gain subset.
        row = list(FRAME.unpack_from(data, 300 * FRAME.size))
        for index, value in ((0, row[0] + 1), (2, .5), (5, 0)):
            bad = data.copy();changed = row.copy();changed[index] = value
            FRAME.pack_into(bad, 300 * FRAME.size, *changed)
            with self.assertRaises(ValueError):
                analyze_motion(bad, frequency=100, channel=0, directions=(1,))
        with self.assertRaises(ValueError):
            analyze_motion(data, frequency=100, channel=0, directions=(1,), maximum_rate=1)

    def test_multitone_reversals_check_each_component_and_channel(self):
        tones = ((181, .0125), (997, .0125), (3001, .0125), (5003, .0125))
        data = bytearray()
        position = 48000.
        for sign in (-1, 1):
            for n in range(600):
                velocity = sign * (1.3 + .8 * math.sin(n * .03))
                gain = 1 if n < 500 else .2
                pcm = round(32767 * gain * sum(a * math.sin(math.tau * f * position / 48000) for f, a in tones))
                data.extend(FRAME.pack(position, velocity, gain, 0, 0, 0, pcm, 0))
                position += velocity
        report = analyze_multitone_motion(data, tones=tones, channel=1, maximum_rate=3.5)
        self.assertEqual(report['counts']['total'], 1200)
        self.assertLess(report['pcm_peak_error'], 1 / 32768)
        for declaration, channel in ((tones[:-1], 1), (tones, 0), (((182, .0125),) + tones[1:], 1)):
            with self.assertRaises(ValueError):
                analyze_multitone_motion(data, tones=declaration, channel=channel, maximum_rate=3.5)
        for declaration in ((), ((100, .3), (200, .3)), ((100, .01), (100, .02)),
                            ((math.nan, .05),), ((5003, .05),)):
            with self.assertRaises(ValueError):
                analyze_multitone_motion(data, tones=declaration, channel=1)

    def transition_fixture(self):
        old=[[48000+n,1,1,0] for n in range(64)]
        metadata=dict(format=1,frames=64,id_bits=25,events=[dict(id=1,old=old)])
        rows=bytearray()
        for n in range(700):
            position=48000+n if n<4 else 49013+n-4
            gain=1 if n<4 else min(1,(n-3)/128)
            value=.05*gain*math.sin(math.tau*1000*position/48000)
            token=0
            if n<64:
                token=128+n+1
                value=.05*math.sin(math.tau*1000*(48000+n)/48000)*(1-n/63)+value*n/63
            rows.extend(FRAME.pack(position,1,gain,0,0,round(value*32767),0,token))
        return rows,metadata

    def test_cue_crossfade_checks_every_frame_and_outgoing_reference(self):
        data,metadata=self.transition_fixture()
        options=dict(tones=((1000,.05),),channel=0,maximum_rate=3.5,directions=(1,))
        result=analyze_multitone_motion(data,transition_metadata=metadata,**options)
        self.assertEqual(result['counts']['total'],700)
        self.assertEqual(result['counts']['transition_frames'],64)
        self.assertEqual(result['source_transitions'],1)
        self.assertLess(result['pcm_peak_error'],1/32768)
        for n in (0,4,32,63,64,699):
            changed=data.copy();row=list(FRAME.unpack_from(changed,n*FRAME.size));row[5]+=100
            FRAME.pack_into(changed,n*FRAME.size,*row)
            with self.assertRaises(ValueError):
                analyze_multitone_motion(changed,transition_metadata=metadata,**options)
        with self.assertRaisesRegex(ValueError,'Missing'):
            analyze_multitone_motion(data,**options)
        metadata['events'][0]['old'][0][1]=4
        with self.assertRaisesRegex(ValueError,'range'):
            analyze_multitone_motion(data,transition_metadata=metadata,**options)

    def test_transition_metadata_rejects_missing_cyclic_and_malformed_references(self):
        from output_probe import SourceTransitions
        for metadata in ([],dict(),dict(format=1,frames=64,id_bits=25,events=[None])):
            with self.assertRaises(ValueError):SourceTransitions(metadata,((1000,.05),),3.5)
        for change in (None,[0,1,1,129],[0,1,1,0]*2,[0,1,1,128],[0,1,1,257]):
            _,metadata=self.transition_fixture();metadata['events'][0]['old'][0]=change
            with self.assertRaises(ValueError):SourceTransitions(metadata,((1000,.05),),3.5)
        # A newer event can contain an older fade, but never itself or a cycle.
        _,metadata=self.transition_fixture()
        metadata['events'].append(dict(id=2,old=[[49000+n,1,1,129+n] for n in range(64)]))
        model=SourceTransitions(metadata,((1000,.05),),3.5)
        self.assertTrue(math.isfinite(model.value((50000,1,1,257))))
        self.assertEqual(model.used,{1,2})


if __name__ == '__main__':
    unittest.main()
