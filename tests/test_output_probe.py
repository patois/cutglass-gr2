# SPDX-License-Identifier: MIT
import math
import unittest
from output_probe import FRAME, analyze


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


if __name__ == '__main__':
    unittest.main()
