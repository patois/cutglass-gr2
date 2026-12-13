# SPDX-License-Identifier: MIT
"""Check a channel-isolated sine fixture in committed playback diagnostics.

This checks PCM accepted by the application's output API, not post-DAC audio,
physical input behavior or continuity across ALSA recovery. Read timing/xrun
counters separately. The other deck must contain silence in the checked channel;
use DIGITAL, flat EQ, full deck/mixer gain and no peak reduction.
"""
import argparse
import json
import math
from pathlib import Path
import struct

FRAME = struct.Struct('<dffffhhI')
RATE = 48000


def analyze(data, *, frequency, rate, channel, amplitude=.05,
            minimum_per_direction=500, error_limit=.0001):
    if (not all(math.isfinite(x) for x in (frequency, rate, amplitude, error_limit))
            or not 0 < rate < 64 or not 0 < frequency * rate < RATE * .4
            or frequency <= 0 or not 0 < amplitude < .5 or error_limit <= 0
            or channel not in (0, 1) or type(minimum_per_direction) is not int
            or minimum_per_direction < 1):
        raise ValueError('Invalid fixture or insufficient reconstruction headroom')
    if not data or len(data) % FRAME.size:
        raise ValueError('Incomplete 32-byte playback diagnostic frames')
    counts = dict(total=0, positive=0, negative=0, off_rate=0, reduced_gain=0)
    pairs = dict(positive=0, negative=0)
    previous = None
    squared_error = power = peak_error = 0.
    for row in FRAME.iter_unpack(data):
        position, velocity, gain = row[:3]
        if not all(math.isfinite(x) for x in row[:5]) or not 0 <= position < 2**52:
            raise ValueError('Invalid diagnostic tag')
        counts['total'] += 1
        if abs(abs(velocity) - rate) >= min(.005, rate * .01):
            counts['off_rate'] += 1
            previous = None
            continue
        if not .999 < gain <= 1.00001:
            counts['reduced_gain'] += 1
            previous = None
            continue
        direction = 'positive' if velocity > 0 else 'negative'
        counts[direction] += 1
        if previous is not None and previous[1] * velocity > 0:
            if abs(position - previous[0] - previous[1]) > max(.0001, rate * .000001):
                raise ValueError('Inconsistent source travel between steady-rate frames')
            pairs[direction] += 1
        previous = position, velocity
        actual = row[5 + channel] / 32768
        expected = amplitude * 32767 / 32768 * math.sin(math.tau * frequency * position / RATE)
        error = actual - expected
        squared_error += error * error
        power += actual * actual
        peak_error = max(peak_error, abs(error))
    if min(counts['positive'], counts['negative']) < minimum_per_direction:
        raise ValueError('Insufficient unmuted steady-rate samples in both directions')
    if min(pairs.values()) < max(1, minimum_per_direction - 1):
        raise ValueError('Insufficient consecutive source-travel evidence in both directions')
    active = counts['positive'] + counts['negative']
    rms_error = math.sqrt(squared_error / active)
    rms = math.sqrt(power / active)
    if peak_error > error_limit or rms < amplitude * .4:
        raise ValueError(f'PCM does not match the declared sine: peak error {peak_error:.9g}, RMS {rms:.9g}')
    return dict(counts=counts, motion_pairs=pairs, pcm_rms=rms, pcm_rms_error=rms_error,
                pcm_peak_error=peak_error, checks='unmuted signed steady-rate PCM only')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames', type=Path)
    parser.add_argument('--frequency', type=float, required=True)
    parser.add_argument('--rate', type=float, required=True)
    parser.add_argument('--channel', type=int, choices=(0, 1), required=True)
    parser.add_argument('--minimum-per-direction', type=int, default=500)
    args = parser.parse_args()
    print(json.dumps(analyze(args.frames.read_bytes(), frequency=args.frequency,
                            rate=args.rate, channel=args.channel,
                            minimum_per_direction=args.minimum_per_direction)))


if __name__ == '__main__':
    main()
