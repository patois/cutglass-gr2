# SPDX-License-Identifier: MIT
import hashlib
from pathlib import Path
import runpy
import struct
import tempfile
import unittest
import wave

from output_probe import FRAME, analyze_multitone_motion

write_fixture = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'tools/make-audio-fixture.py'))['write_fixture']


class Tests(unittest.TestCase):
    def test_generated_wav_and_declared_oracle_agree_across_second_boundary(self):
        tones = ((223, .0125), (1291, .0125), (3253, .0125), (5431, .0125))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixture.wav'
            manifest = write_fixture(path, tones=tones, seconds=2, channel=1)
            self.assertEqual(manifest['sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
            with wave.open(str(path)) as audio:
                self.assertEqual((audio.getnchannels(), audio.getsampwidth(), audio.getframerate(), audio.getnframes()), (2, 2, 48000, 96000))
                pcm = audio.readframes(96000)
            self.assertEqual(pcm[:48000 * 4], pcm[48000 * 4:])
            diagnostic = bytearray()
            for position, (left, right) in enumerate(struct.iter_unpack('<hh', pcm)):
                self.assertEqual(left, 0)
                diagnostic.extend(FRAME.pack(position, 1, 1, 0, right / 32768, left, right, 0))
            result = analyze_multitone_motion(diagnostic, tones=tones, channel=1,
                                              maximum_rate=1.1, directions=(1,))
            self.assertEqual(result['counts']['total'], 96000)
            self.assertLess(result['pcm_peak_error'], 1 / 32768)

    def test_unsupported_fixture_is_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixture.wav'
            for options in (dict(seconds=0), dict(channel=2), dict(tones=((100.5, .05),)),
                            dict(tones=((100, .3), (200, .3))), dict(tones=((100, .05), (100, .05)))):
                with self.assertRaises(ValueError):
                    write_fixture(path, **(dict(tones=((100, .05),), seconds=1, channel=0) | options))
                self.assertFalse(path.exists())
