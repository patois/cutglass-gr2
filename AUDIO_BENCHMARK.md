# Repeatable audio benchmark

Use this record for roadmap items 1, 7 and 10. A numerical PCM pass, continuous
analog delivery, manual listening and physical touch latency need separate
evidence. Record failures as well as passes; a restart does not clear a result.

## Known material

Generate fresh files outside the source checkout. These deterministic synthetic
signals contain no recordings and need no third-party media. Each tone has
amplitude 0.0125; the sum is quantized once to stereo 16-bit, 48 kHz. Deck 1
uses only the left channel and Deck 2 only the right channel.

```sh
python3 tools/make-audio-fixture.py /tmp/deck1.wav --channel 0 --seconds 120 --tone 181:0.0125 --tone 997:0.0125 --tone 3001:0.0125 --tone 5003:0.0125
python3 tools/make-audio-fixture.py /tmp/deck2.wav --channel 1 --seconds 120 --tone 223:0.0125 --tone 1291:0.0125 --tone 3253:0.0125 --tone 5431:0.0125
python3 tools/make-audio-fixture.py /tmp/replacement.wav --channel 1 --seconds 180 --tone 271:0.0125 --tone 1429:0.0125 --tone 3529:0.0125 --tone 5323:0.0125
```

Retain the printed manifests and file hashes with the measurement. Each file
repeats at one-second boundaries with a continuous phase. Compare ordinary
musical material separately, using the same recording and cue positions for
every build/reference; do not distribute personal recordings with the source.

## Frozen setup and workloads

Back up all application data and launcher entry/metadata before changing
preferences. Retain capture checksums and brightness for restoration. Record
runtime/package identity, actual ALSA geometry, scheduling, firmware, source
hashes, source routing, gain, physical Master/Phones positions and output
recording chain. Use DIGITAL, flat EQ/trim, level/cut 1, pitch 0, nominal
33⅓ RPM, BLEND centered at 0.5, repeat ALL/FORWARD and the saved 6-ms output
request for the numerical baseline. Both deck gains must actually be unity;
check pickup rather than assuming physical fader position equals software mix.
Record tracking mode and REAL MM/FIXED travel explicitly. Change one variable
at a time for comparison. PHONO needs its own transfer reference.

1. Play both files for 60 seconds. Capture each deck's source tags and mixed
   output, with start/end output counters and render timing.
2. With generated input, use continuous 5-Hz sinusoidal source displacement,
   amplitude 4,800 frames at 48 kHz, for 60 seconds on both decks. Use 100-mm
   contact radius, approximately 8-ms source reports and actual final-point
   releases. Retain source timestamps, actual submission gaps and captured
   velocity range. Require source-report gaps below 20 ms for this 8-ms
   continuous-gesture fixture and captured absolute speed below 3.5× for the
   declared multitone range. Reject an out-of-range window rather than omitting
   its bad frames. Source-generation stalls and application arrival latency
   are separate: record both. Application input delays remain test evidence,
   even with a correctly paced producer. This exercises the application
   without measuring sensors.
3. Keep Deck 1 scratching while loading the replacement on Deck 2. Hold Deck 2
   through adoption, release it, confirm it adopts stopped, then play it. Keep
   the peer's held/transport state, counters and output evidence.
4. On the physical controls, compare short forward/reverse strokes, slow
   reversals, stop-before-lift, moving releases and ordinary cue/load/mixing
   workflows. Record the chosen material/cue points, tracking/travel, listening
   observations and a matched reference performance. Generated trajectories
   cannot establish manual feel or the accuracy of physical gestures.

Collect counters before diagnostic dumps. Retain four-second windows wholly
inside each continuous source segment. For explicit cue/adoption fades,
include the exported `transitions.json` references and check both branches
through every sample; legacy captures without those references need separate
transition analysis and cannot establish a waveform pass across a jump. Longer
analog recordings must cover transitions and the entire workload as well.
Do not treat four-second retained PCM as continuous coverage of a minute.

## Numerical check

For Deck 1's continuous multitone diagnostic:

```sh
python3 tests/output_probe.py /path/to/playback.frames --channel 0 --maximum-rate 3.5 --tone 181:0.0125 --tone 997:0.0125 --tone 3001:0.0125 --tone 5003:0.0125
```

Use Deck 2's declared components and channel 1 for its diagnostic. Forward-only
windows require `--directions positive` and can use `--maximum-rate 1.1`.
The checker verifies every PCM frame using declared source position/gain and
the sum of zero-phase tones; it fits neither phase nor amplitude. Both motion
signs are required by default. Keep each tone's maximum output frequency below
19.2 kHz; this wideband fixture is inappropriate for extreme-rate sweeps.
The fixed peak-error gate is 0.0001 full scale. Report frame counts, RMS/peak
errors and actual speed separately from underruns and sampled cache boundaries.

## Delivered sound, reference and latency

Record the physical line output using an identified analog loopback or external
recorder. Document channel wiring, recording gain/rate and any clipping. USB
device enumeration and application-accepted PCM do not establish analog
delivery. Keep the existing shared volume path and avoid a reciprocal LIVE
route. Compare steady signal level/spectrum, silent-channel leakage, waveform
continuity and clicks/gaps during each transition. Preserve the unedited
recording with the run record outside source deliverables. Listen at matched
level against the same material/reference and record concrete defects or
acceptance; numerical agreement alone cannot close listening acceptance.

For complete physical touch-to-output latency, acquire actual physical-contact
onset and analog-output change on a common calibrated timebase. State how each
onset is detected, synchronization error and measurement resolution. Measure
repeated trials while idle, dual-playing and loading; report the distribution
and outliers. Event timestamps, render duration and ALSA queue depth are useful
components but cannot substitute for this end-to-end measurement.

Restore original data/preferences, launcher entry/metadata and brightness;
recheck recording hashes after reopening. Record pending gates explicitly.
The dated results and acceptance status belong in VALIDATION.md and ROADMAP.md.

### Device-free delivery-delay and whole-gesture checks

Use the source-built `tests/controller_audio.c` harness to isolate motion
planning from touch sensors and audio devices:

```sh
python3 tests/queue_delivery.py build/controller-audio-test --mapped --whole-gesture
```

This required build gate retains the 5-Hz, 4,800-source-frame trajectory and
unchanged 3.5× rate bound. It checks 72 cases: six analytic delivery delays,
two constant-transport baselines, and 16 complete Controls/Geometry/Motion/
tracking phases through the real combined-view router and both deck geometries,
with delivery jitter at four delays. Every gesture frame is
checked, including onset, final held stop and reduced gain; the initial fixed
64-frame output guard must be zero. The checker verifies position continuity,
PCM against the declared tone and actual source position/gain, and substantial
full-gain motion in both directions. No phase/gain fitting is permitted.

The analytic cases also match all 19 ordered source crossings. The nominal
source timeline stays at 28 ms; recovery lag must stay within the declared
fixture bound, allowing one sample for deadline rounding and one for crossing
measurement. A 60-ms stall can retain about 71.625 ms of source-to-render lag
before the fixed output guard. Constant 12/35-ms transport baselines must not
accumulate additional timeline drift. These are software timing measurements,
not physical sensor-to-analog-output latency.

Omit `--whole-gesture` for the historical mid-stroke comparison. Source
`a2c2761` failed 20–60-ms delivery delays around 4.156–4.178×; that failure is
retained in Git/VALIDATION.md. Separate onset and quick-release checks exposed
4.15× and 4.71× startup humps before correction. Do not raise rate, waveform,
release, smoothness or deadline limits to call recovery fixed.

### Continuous phase coverage

Each diagnostic snapshot now reports `first_output_frame` and exclusive
`end_output_frame`, from the same immutable accepted-output range as its PCM.
Counters restart with the application; never combine snapshots from separate
runs. Capture overlapping windows for each deck throughout the declared phase,
including enough preroll/postroll to cover both boundaries. Reject any missing
range, compare every overlap byte for byte, and append only previously unseen
frames. Record the requested and covered frame ranges, overlap count and stream
checksums. Run the existing continuous multitone checker on the entire stitched
phase, including reduced-gain portions; selected passing windows cannot replace
that coverage. These diagnostics remain application-accepted PCM evidence.
Independent analog delivery, reference listening and physical touch onset still
need their separate acceptance measurements.


For same-profile DIGITAL cue comparisons, keep the declared tone and gain
fixed, preserve the unedited full accepted-output stream, and merge transition
metadata from all contributing snapshots. Require identical overlapping frames
and identical records for repeated event IDs. Pass `--transitions FILE` with
`--maximum-rate`; the checker includes outgoing motion and gain, rejects
missing/cyclic references and never fits phase to measured PCM. The four-frame
source-tag alignment is the only explicit coordinate-jump allowance. This is
application-output evidence, separate from analog listening and physical touch
latency. A quiet 0.05-amplitude 1 kHz fixture additionally uses a declared 0.008
adjacent-sample seam bound; that fixture-specific bound is not a general music
quality metric.


Timing runs must state which diagnostic collectors are active. Compare an
instrumented capture workload with a no-capture workload before attributing
input-age peaks to loading. Never hold a Python mixer/source-control lock across
diagnostic filesystem writes. Native snapshots protect their reads internally;
a collector using borrowed handles must stop and join before the owning audio
session closes. Preserve exact frame ranges and reject overwritten history.
Instrumentation failures and incomplete captures do not establish acceptance;
retain them separately from completed workload results.
