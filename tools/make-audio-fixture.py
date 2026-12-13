# SPDX-License-Identifier: MIT
"""Generate a reproducible channel-isolated 48-kHz DIGITAL benchmark WAV.

No instrument access. Integer-Hz, zero-phase tones repeat each second. Keep
the other channel silent and use the declared components with output_probe.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests'))
from output_probe import RATE, tone_argument
import math


def write_fixture(path, *, tones, seconds, channel):
    tones = tuple(tones)
    if (type(seconds) is not int or not 1 <= seconds <= 600 or channel not in (0, 1)
            or not tones or any(len(t) != 2 for t in tones)
            or any(not math.isfinite(f) or f != int(f) or not 0 < f < RATE * .4
                   or not math.isfinite(a) or a <= 0 for f, a in tones)
            or len(tones) > 16 or len({f for f, _ in tones}) != len(tones)
            or not 0 < sum(a for _, a in tones) < .5):
        raise ValueError('Use 1..600 seconds, one channel and distinct integer-Hz tones below 19.2 kHz; summed amplitude < 0.5')
    frames = bytearray()
    for n in range(RATE):
        value = round(32767 * sum(a * math.sin(math.tau * f * n / RATE) for f, a in tones))
        frames.extend(struct.pack('<hh', value if channel == 0 else 0, value if channel == 1 else 0))
    with wave.open(str(path), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        for _ in range(seconds):
            output.writeframes(frames)
    return dict(sample_rate=RATE, frames=seconds * RATE, channel=channel,
                tones=tones, source_scale=32767, phase='zero at source frame 0',
                sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--tone', type=tone_argument, action='append', required=True)
    parser.add_argument('--seconds', type=int, default=120)
    parser.add_argument('--channel', type=int, choices=(0, 1), required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output already exists; choose a fresh fixture path')
    print(json.dumps(write_fixture(args.output, tones=args.tone, seconds=args.seconds, channel=args.channel)))
