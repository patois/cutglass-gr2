# Source tempo analysis

Cutglass estimates the source's pulse over a series of attacks. It does not
synchronize playback, delay the audio, or infer tempo from scratched output.
The implementation is original and dependency-free. Both LIVE capture routes
and decoded files use the same native analysis.

## Transients and context

At the fixed 48 kHz source clock, stereo one-pole crossovers at 180 and 1800 Hz
form bass, mid and treble energy envelopes. Channels retain separate filter
states and contribute energy independently, so opposite-polarity stereo does
not cancel. Every 480 frames, positive log-RMS differences produce 100 Hz
transient features. Slow per-band level normalization reduces domination by
one loud band. The audio workers only accumulate these bounded features;
period searches and file decoding run in the background worker.

Each band and a weighted aggregate retain up to 16 seconds for analysis. LIVE
uses past audio only, without adding output latency. FILE can read ahead: up
to three 16-second regions cover the beginning, middle and end of the track.
Shorter tracks have overlapping regions; repeatable short loops are tiled.
Each decoder read remains bounded to eight seconds, with adjacent reads joined
before analysis. Consensus is cached by file identity and loop policy.

## Tempo hypotheses and beat sequences

Analysis removes a local onset floor, compresses dominant accents, and smooths
the onset envelope. Normalized autocorrelation examines candidate periods for
40–240 BPM. Harmonics at one, two and three beat intervals contribute to the
score. Fractional-lag evaluation avoids favoring tempos whose periods happen
to fall exactly on a 10 ms feature bin. Supported shorter fundamentals can
replace redundant integer multiples; close unrelated candidates reduce
confidence.

The winning candidate must also support a phase-aligned beat grid: at least
five nearby attacks and 55% of predicted positions. A fit of attack time
against beat number refines the spacing across the window when its residual
and deviation from the periodicity estimate are small. Otherwise the harmonic
period estimate is retained. The Python single-envelope reference and native
implementation have numerical parity tests.

Each band supplies a separate tempo hypothesis. Agreement within 1.5% or
0.8 BPM forms a cluster. Votes weight the correlated aggregate 0.5, bass 2,
mid 1 and treble 0.75. This favors a kick pulse over competing hi-hat
subdivisions without a fixed preferred BPM. It is an explicit musical
heuristic: a bass instrument can also play subdivisions, and intended metre
cannot always be recovered from audio alone. Confidence is evidence strength,
not a calibrated probability or proof of the correct metrical level.

The existing source tracker still requires sustained strong evidence to lock,
resists brief changes, and expires a missing signal. Overlapping LIVE windows
are correlated observations, not independent confirmations. A value can remain
provisional. Longer context improves precision but slows response to actual
tempo changes; ambiguous, sparse, changing or nonperiodic music can remain
unknown or resolve to a half/double interpretation.

## Validation and further work

`tests/test_tempo_analysis.py` compiles the standalone native fixture helper
with the build compiler. It checks generated kick/snare/hat/pad mixtures across
40–239 BPM, dominant offbeats, missing kicks, anti-phase stereo, fractional
tempos, tone rejection, invalid features and native/reference agreement.
Source-router tests cover bounded file reads, shorter-file tail coverage,
loop repetition, caching, source changes and stale-result suppression. The
full build also exercises the actual native capture and output feature paths.
See [VALIDATION.md](VALIDATION.md) for measured instrument results and limits.
These synthetic checks are not a representative real-music benchmark.

Further tuning should use a separate annotated music corpus and the owner's
problem tracks, reporting exact-tempo error separately from octave-tolerant
accuracy. Do not tune against only ideal clicks or claim musical correctness
from a stable display. Variable-tempo beat tracking and learned onset models
are outside this implementation.

Method background: [Ellis, Beat Tracking by Dynamic Programming (2007)](https://www.ee.columbia.edu/~dpwe/pubs/Ellis07-beattrack.pdf)
describes onset periodicity and beat-sequence consistency. Cutglass uses a
bounded grid check rather than that paper's dynamic-programming tracker.
[Essentia's rhythm tutorial](https://essentia.upf.edu/tutorial_rhythm_beatdetection.html)
describes multifeature analysis and explains why its whole-track extractor is
not a real-time detector; Cutglass does not embed that library or its code.


## Manual source-scoped tap tempo

The selected-deck BPM field opens a separate draft counter. Two source-timed
taps yield a preview; at least three consistent intervals enable explicit
application. A bounded twelve-interval history uses median-based outlier
rejection, isolated missed-beat normalization and a mean interval. Sub-160 ms
bounce/duplicate contacts are ignored; a gap over three seconds restarts.
Manual input accepts 30–300 BPM and is not constrained by the automatic range.
The popup compares its draft against the automatic estimator without changing
that estimator or another deck. USE TAPPED BPM stores the tapped value divided
by the current nominal speed, so later pitch/RPM edits scale it exactly once.
Source/track identity changes invalidate the override. Other-deck dependencies
include the upstream source and speed for invalidation, without propagating
manual values. This performance state is not serialized. See
[CONTROLS.md](CONTROLS.md#tap-tempo-and-readable-bpm-field) for ownership and
modal behavior, and VALIDATION.md for software/physical validation boundaries.
