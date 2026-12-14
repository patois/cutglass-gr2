# SPDX-License-Identifier: MIT
"""Check channel-isolated sine or multitone playback diagnostics.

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


class SourceTransitions:
    """Independent linear-crossfade reference for one declared DIGITAL profile.

    Only source positions, velocities, gains and reference tokens are used.
    Recorded output samples are never used to fit the expected waveform.
    """
    def __init__(self,metadata,tones,maximum_rate):
        self.tones=tones;self.limit=maximum_rate;self.events={};self.cache={};self.used=set();self.maximum_rate=0
        if metadata is None:return
        if not isinstance(metadata,dict) or metadata.get('format')!=1 or metadata.get('frames')!=64 or metadata.get('id_bits')!=25:
            raise ValueError('Unsupported source transition metadata')
        if not isinstance(metadata.get('events'),list):raise ValueError('Invalid source transition events')
        for event in metadata['events']:
            if not isinstance(event,dict):raise ValueError('Invalid source transition event')
            ident=event.get('id');old=event.get('old',())
            if type(ident) is not int or not 0<ident<2**64 or not isinstance(old,(list,tuple)) or len(old)!=64 or ident&0x1ffffff in self.events:
                raise ValueError('Invalid or ambiguous source transition metadata')
            self.events[ident&0x1ffffff]=(ident,old)
        for ident,old in self.events.values():
            for frame in old:
                self.validate(frame)
                if frame[3]:
                    parent,_=self.event(frame[3])
                    if parent>=ident:raise ValueError('Cyclic source transition reference')

    @staticmethod
    def validate(frame):
        if (not isinstance(frame,(list,tuple)) or len(frame)!=4 or not all(type(v) in (float,int) and math.isfinite(v) for v in frame[:3])
                or not 0<=frame[0]<2**52 or not 0<=frame[2]<=1.00001
                or type(frame[3]) is not int or not 0<=frame[3]<2**32):
            raise ValueError('Invalid source transition frame')

    def event(self,token):
        offset=(token&127)-1
        if not 0<=offset<64 or token>>7 not in self.events:
            raise ValueError('Missing source transition reference')
        return self.events[token>>7]

    def value(self,frame):
        self.validate(frame);position,velocity,gain,token=frame
        if abs(velocity)>self.limit:raise ValueError('Outgoing source motion exceeds declared range')
        self.maximum_rate=max(self.maximum_rate,abs(velocity))
        result=32767/32768*gain*sum(level*math.sin(math.tau*frequency*position/RATE) for frequency,level in self.tones)
        if token:
            ident,old=self.event(token);offset=(token&127)-1;key=(ident,offset);self.used.add(ident)
            if key not in self.cache:self.cache[key]=self.value(old[offset])
            weight=offset/63
            result=self.cache[key]*(1-weight)+result*weight
        return result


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


def analyze_motion(data, *, frequency, channel, maximum_rate=8, amplitude=.05,
                   minimum_per_direction=500, directions=(-1, 1), error_limit=.0001):
    """Check every frame of a continuous DIGITAL sine window, including gain.

    Explicitly request one direction for ordinary playback. The default still
    requires both directions. Cue/load jumps need separate windows: no fitted
    phase or hidden discontinuity exemption is used. This does not measure
    real output time lost across PCM recovery.
    """
    return analyze_multitone_motion(data, tones=((frequency, amplitude),), channel=channel,
                                    maximum_rate=maximum_rate,
                                    minimum_per_direction=minimum_per_direction,
                                    directions=directions, error_limit=error_limit)


def analyze_multitone_motion(data, *, tones, channel, maximum_rate=8,
                             minimum_per_direction=500, directions=(-1, 1), error_limit=.0001,
                             transition_metadata=None):
    """Use declared zero-phase sine components; never fit output phase or gain."""
    tones = tuple(tones)
    if (not 1 <= len(tones) <= 16
            or any(len(tone) != 2 for tone in tones)
            or not all(math.isfinite(x) for tone in tones for x in tone)
            or not all(math.isfinite(x) for x in (maximum_rate, error_limit))
            or not 0 < maximum_rate < 64 or error_limit <= 0
            or any(frequency <= 0 or amplitude <= 0
                   or frequency * maximum_rate >= RATE * .4 for frequency, amplitude in tones)
            or len({frequency for frequency, _ in tones}) != len(tones)
            or not 0 < sum(amplitude for _, amplitude in tones) < .5
            or channel not in (0, 1) or type(minimum_per_direction) is not int
            or minimum_per_direction < 1 or directions not in ((-1, 1), (-1,), (1,))):
        raise ValueError('Invalid motion fixture or insufficient reconstruction headroom')
    model = SourceTransitions(transition_metadata, tones, maximum_rate)
    amplitude = sum(amplitude for _, amplitude in tones)
    if not data or len(data) % FRAME.size:
        raise ValueError('Incomplete 32-byte playback diagnostic frames')
    counts = dict(total=0, positive=0, negative=0, reduced_gain=0, transition_frames=0)
    previous = None
    squared_error = power = peak_error = maximum_seen = 0.
    for row in FRAME.iter_unpack(data):
        position, velocity, gain = row[:3]
        if (not all(math.isfinite(x) for x in row[:5]) or not 0 <= position < 2**52
                or not 0 <= gain <= 1.00001 or abs(velocity) > maximum_rate):
            raise ValueError('Invalid tag or motion exceeds declared range')
        counts['total'] += 1
        counts['transition_frames'] += bool(row[7])
        # Source coordinates switch after the existing four-frame phase delay.
        # Only that explicitly referenced frame may jump; waveform and rate
        # checks still include it and every outgoing branch.
        if previous is not None and (row[7]&127)!=5 and abs(position - previous[0] - previous[1]) > max(.0001, maximum_rate * .000001):
            raise ValueError('Inconsistent source travel in continuous motion window')
        previous = position, velocity
        maximum_seen = max(maximum_seen, abs(velocity))
        if gain > .999 and abs(velocity) > .02:
            counts['positive' if velocity > 0 else 'negative'] += 1
        elif gain <= .999:
            counts['reduced_gain'] += 1
        actual = row[5 + channel] / 32768
        expected = model.value((position,velocity,gain,row[7]))
        error = actual - expected
        squared_error += error * error
        power += actual * actual
        peak_error = max(peak_error, abs(error))
    for sign in directions:
        if counts['positive' if sign > 0 else 'negative'] < minimum_per_direction:
            raise ValueError('Insufficient full-gain moving samples in declared directions')
    if peak_error > error_limit or math.sqrt(power / counts['total']) < amplitude * .1:
        raise ValueError('Continuous PCM does not match the declared source/gain')
    return dict(counts=counts, maximum_rate=max(maximum_seen,model.maximum_rate),
                source_transitions=len(model.used),
                pcm_rms=math.sqrt(power / counts['total']),
                pcm_rms_error=math.sqrt(squared_error / counts['total']),
                pcm_peak_error=peak_error, checks='all continuous-window PCM frames')


def tone_argument(value):
    try:
        frequency, amplitude = map(float, value.split(':'))
    except ValueError:
        raise argparse.ArgumentTypeError('Use HZ:AMPLITUDE, for example 997:0.0125') from None
    if not all(math.isfinite(x) and x > 0 for x in (frequency, amplitude)):
        raise argparse.ArgumentTypeError('Tone frequency and amplitude must be finite and positive')
    return frequency, amplitude


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames', type=Path)
    signal = parser.add_mutually_exclusive_group(required=True)
    signal.add_argument('--frequency', type=float)
    signal.add_argument('--tone', type=tone_argument, action='append', metavar='HZ:AMPLITUDE')
    rates = parser.add_mutually_exclusive_group(required=True)
    rates.add_argument('--rate', type=float)
    rates.add_argument('--maximum-rate', type=float)
    parser.add_argument('--transitions',type=Path,help='Outgoing-source references from transitions.json')
    parser.add_argument('--channel', type=int, choices=(0, 1), required=True)
    parser.add_argument('--minimum-per-direction', type=int, default=500)
    parser.add_argument('--directions', choices=('both', 'positive', 'negative'), default='both')
    args = parser.parse_args()
    options = dict(channel=args.channel,
                   minimum_per_direction=args.minimum_per_direction)
    if args.maximum_rate is not None:
        signs = dict(both=(-1, 1), positive=(1,), negative=(-1,))
        tones = args.tone if args.tone is not None else ((args.frequency, .05),)
        sidecar=args.transitions or args.frames.parent/'transitions.json'
        metadata=json.loads(sidecar.read_text()) if sidecar.exists() else None
        result = analyze_multitone_motion(args.frames.read_bytes(), tones=tones, transition_metadata=metadata,
                                          maximum_rate=args.maximum_rate,
                                          directions=signs[args.directions], **options)
    else:
        if args.transitions is not None:parser.error('--transitions requires --maximum-rate')
        if args.tone is not None:
            parser.error('--tone requires --maximum-rate continuous windows')
        if args.directions != 'both':
            parser.error('--directions applies only to --maximum-rate continuous windows')
        result = analyze(args.frames.read_bytes(), frequency=args.frequency, rate=args.rate, **options)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
