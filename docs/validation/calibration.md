# Reconstruction, calibration and performance

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Transition-only dual reconstruction — 2026-12-13

**Implemented, source-validated and installed; extreme deadline limitation and
delivered-audio acceptance remain open.** The combined-kernel experiment is
now applied only when a pickup transition needs both raw and groove
reconstruction. Both windows must have complete, contiguous retained support.
Settled DIGITAL/PHONO, unity and below, retained boundaries and ring seams
keep the original paths. No coefficients, tap support, phase grids, travel
limits, buffer defaults, scheduling policy or physical mappings changed.
No additional filter tables/history allocation or audio helper thread is used.
Float evaluation order changes within the optimized crossfade path; it is not
an exact-PCM-equivalence claim.

Required numerical/build evidence:

- The original 3,780 signed reconstruction checks still require exact equality
  and pass unchanged. The new dual fixture passes 2,268 optimized and 9,072
  untouched-output fallback cases against the original independent filters,
  with distinct stereo DC/noise/impulse inputs and groove scales 1, 32 and 1/32.
  Small kernels, phase/blend endpoints, both directions, 64× and unsupported
  inputs are included. Worst observed normalized error is `7.15255737e-7`
  full scale, below the `2e-6` bound.
- The complete shared-renderer A/B fixture disables only the optimization for
  its reference session. Across signed motion and repeated pickup switches,
  it exercises 65,536 optimized calls; 13 of 98,304 PCM samples differ by one
  16-bit step (maximum 1, RMS 0.011500 steps). Position, velocity, target,
  remaining frames, boundary, gain and pickup state remain exactly equal.
  The required limits are at most two PCM steps and RMS below 0.25 steps.
- Both original and optimized spectral runs pass the unchanged 732 signed
  passband and 312 alias cases: worst absolute gain error 0.1325 dB, residual
  −89.11 dBr and rejection −89.71 dB. The optimized run confirms 517,120 actual
  dual-filter samples. Exact settled-path tests are retained separately from
  bounded-roundoff transition tests; no previous quality gate was relaxed.
- New dual/replay fixtures pass ARM64 ASan/UBSan checks. The complete pinned
  native Debian 12 ARM64 build passes all 350 Python checks and required
  graphics, motor, engine, session, recovery, decoder and file-integration
  gates, including the three newly required dual/transition/spectral runs.
  A header-only cache fixture initially caught an unused static wrapper; the
  wrapper is now inline and the complete source build was repeated successfully
  using the selected source's own rules. A stale cached runner's earlier run
  omitted the new checks and is not the final build evidence.

Installed runtime identity:
`9d3b4e034afae192f1376023d73093a41db9300d7e857f2847a55ec90a4e3eaf`.
Package SHA-256:
`6a7db92449898eb015874d850fe215fad4cddd73a8b4b4c06a2587587b68817b`.
The 51-file package verifies; its provenance source lock matches the final
source and its snapshot is `20261201T000000Z`. The preceding UI/control baseline
is retained. Numerical/build checks do not establish post-DAC fidelity or
manual playing/listening acceptance.

### Corrected physical protocol workload

A fresh full-data/recording backup and launcher entry/metadata/brightness
backup preceded testing; an independent archive copy matches every original
file hash. The baseline uses the existing `f30b9f9…` runtime on the physical
8-GiB GR-2. Both builds use the same channel-isolated 100/137-Hz, 48-kHz FILE
sources and 6-ms output request (actual 288-frame buffer / 72-frame period),
CPU-3 FIFO output worker and preflight-valid 48-ms/four-ms-source-interval
strokes described above. No physical finger or encoder was operated for these
checks; generated input bypasses sensor timing/precision.

The previous pickup helper released contacts at (0,0). Source inspection shows
Cutglass consumes a release's final position, and the launcher normally retains
the contact's last integer/precise point for `up`. The placeholder created an
unintended final stroke/release; one preliminary reuse of that helper also
ended with a FILE-cache boundary indication and was rejected. Older pickup
counts/peaks are historical application-workload evidence, not a valid
controlled transition comparison. No cache defect is claimed fixed here.
The DIGITAL helper already used correct release points.

The corrected pickup helper sends the actual last point and its matching
source timestamp/precise coordinates on release. Each pickup phase starts
from a fresh fixture restart, warms both files, stops them, and checks both
cache margins before the workload. It toggles pickup through real Settings
handlers before creating the performance contacts, with eight alternating
signed strokes per rate. Final boundary flags are zero on both decks; all
pickup cases retain at least 3,000 full-gain steady-rate samples in each
direction on the sampled deck. The DIGITAL sine oracle is not applied to
PHONO/mid-transition PCM because its transfer function differs.

| Absolute paired rate | Baseline / candidate added pickup underruns | Baseline / candidate cumulative render CPU maximum, ms |
| --- | --- | --- |
| 1× | 0 / 0 | 0.864 / 1.056 |
| 11.73× | 0 / 0 | 2.458 / 2.457 |
| 31.71× | 12 / 7 | 5.085 / 4.144 |
| 63.83× | 15 / 20 | 7.043 / 5.833 |

Maxima are cumulative through each ascending rate sequence, not isolated
per-rate cost. Event delivery can still be late: worst submission intervals
reach 127.34 ms in the corrected baseline and 46.09 ms in the candidate run.
These are finite application workloads, not ideal exact-midpoint measurements
or proof that every commanded stroke completed on its intended wall clock.
The highest-rate underrun count rises despite the lower observed render peak;
do not claim a uniform underrun improvement or general deadline fix. Both
extreme pickup workloads remain failures.

Each build also ran ten DIGITAL passes, separately sampling both channels at
1×, 3.83×, 11.73×, 31.71× and 63.83×. All twenty dumps pass the independent
source-phase, consecutive-travel and full-gain checker with at least 3,000
samples per direction. Both builds add zero underruns in the first four
rates. Near 64×, the baseline adds 12/13 and the candidate 9/10 underruns in
its two passes. These counts establish continuing failure, not a statistically
established improvement. Retained PCM cannot contain the missing output time
across recovery; passing it does not prove continuous delivered sound.

### Integrated compute comparison and restoration

The integrated source was also compared with the original compute executable
on the instrument, using CPU 3, normal priority 0, two reversed-order runs of
120 blocks per case and eight warmups. The app stayed stopped and its existing
output xrun count remained 27 before/after this separate comparison. As in
earlier compute probes, it shares CPU 3 with the idle FIFO output worker;
elapsed and thread-CPU values are not output-thread or end-to-end timings.

| Paired midpoint rates | Baseline / integrated mean CPU, ms | Baseline / integrated mean elapsed, ms |
| --- | --- | --- |
| +3.83× / −3.83× | 0.9583 / 0.7408 | 1.2043 / 0.9390 |
| +11.73× / −11.73× | 2.0841 / 1.5780 | 2.6357 / 1.9946 |
| +31.71× / −31.71× | 4.6404 / 3.6083 | 5.8829 / 4.5640 |
| +63.83× / −63.83× | 8.4136 / 6.6658 | 10.7321 / 8.4115 |

This finite comparison reduces midpoint CPU cost about 21–24%. Paired 31.71×
and 63.83× remain above the 2.667-ms duration in every measured midpoint
block. No conclusion about complete physical audio fidelity, latency, motor
feel, sustained source/loading pressure or lower-memory hardware follows.

After testing, original data/preferences, launcher entry/metadata and
brightness were restored while retaining the validated candidate. Every
restored archive member matched before reopening; existing capture WAV hashes
and brightness were rechecked afterward. Synthetic input WAVs were removed.
The new runtime reopened ready/stopped with no contacts and zero new-process
underruns. This does not erase the measured failures or recover the earlier
overwritten recording. Operational helpers, raw captures and personal data
remain outside source deliverables.

Remaining item 1 work: sustained/source-change/loading workloads with known
material, further cost reduction or explicit accepted limits for extreme
paired rates, independent delivered-output capture and manual/reference
listening. This task improves a measured transition cost; it does not close
the broader audio acceptance gate.

## Ordinary workflow and continuous PCM checks — 2026-12-13

Items 1 and 10 receive a finite ordinary-workflow pass on the installed
`9d936ec` runtime/package identified above. Runtime, scheduling and mappings
are unchanged. This task changes only the diagnostic checker and its tests.
All 353 Python checks pass, including eight output-probe checks. The native
build evidence remains the preceding complete 350-check source build; the
installed package source lock belongs to that revision, not this checker update.

### Fixture and protocol scope

Testing uses the physical GR-2 through its normal application input feed and
browser/Settings handlers. Generated events exercise application workflows;
no physical finger, switch, encoder or sensor timing is validated. Existing
application data/recordings, launcher entry/metadata and brightness were backed
up before testing. Sources are generated 48-kHz stereo 16-bit WAVs, amplitude
0.05 with the 32767 multiplier: Deck 1 has 120 seconds of left-only 100 Hz then
180 seconds of left-only 181 Hz; Deck 2 initially has right-only 137 Hz and its
replacement has 180 seconds of right-only 223 Hz. A deliberately invalid WAV
exercises decode failure. DIGITAL, flat EQ/trim, tracking enabled, repeat ALL /
FORWARD, horizontal stacked monitors and the existing 6-ms output request are
used. Scratch motion is a 5-Hz sinusoid at 100-mm radius, source displacement
amplitude 4,800 frames, with approximately 8-ms generated reports. Releases
retain their actual last point. Maximum captured absolute speed is 3.20943×.

The physical crossfader remains at Deck 1's endpoint. Each deck's FILE tone
occupies a separate channel for source checks; the routing case intentionally
makes Deck 1 the audible LIVE receiver of muted Deck 2's pre-fader FILE tap.
The receiving deck's capture input gain is explicitly set to unity. Earlier
routing attempts inherited its saved zero input gain and produced silence;
they are rejected as signal evidence, not reported as a product routing defect.
FILE playback bypasses that input gain, so the preceding FILE checks remain
valid. A stale source-preview polling condition in the operational helper was
also corrected before the final route checks; no runtime fix is claimed.

### Measured workflow phases

Every phase below adds zero output underruns and all sampled cache-boundary
flags are zero. Counts are output-render blocks for each phase, including its
UI operations and waits, rather than equal-duration throughput benchmarks.

| Phase | Blocks | Mean render thread CPU, µs | Minimum sampled UI fps |
| --- | ---: | ---: | ---: |
| Dual FILE playback, 60-second observation | 22,779 | 361.7 | 43.1 |
| Cue to file start, both transports remain playing | 2,650 | 354.3 | 43.3 |
| Replacement load while peer scratches | 5,354 | 417.2 | 33.3 |
| Failed load retains old playing file while peer scratches | 3,470 | 446.5 | 34.2 |
| Valid reload clears decode error | 3,422 | 377.9 | 45.2 |
| FILE to other-deck LIVE, upstream FILE muted | 4,517 | 541.6 | 57.1 |
| Return to FILE retains playback | 3,009 | 547.3 | 57.5 |

Replacement adoption stays pending while its record is held and completes
stopped after release; the peer remains playing/held. Invalid loading leaves
the old file and its playback intact with ERROR visible. A subsequent valid
load recovers READY, adopts stopped, and is explicitly played before routing.
The finite run's cumulative render maxima are 1.224 ms CPU / 1.228 ms wall;
maximum observed write gap is 2.217 ms. These are cumulative session maxima,
not exclusive per-phase costs or physical touch-to-output latency. UI minima
show a loading dip; this is not evidence of sustained 60-fps operation.

### PCM oracle and limits

The new `analyze_motion` mode checks every frame of a continuous diagnostic
window against the declared sine source position and gain, without phase
fitting, rate-based exclusions or reduced-gain exclusions. Adjacent position
travel must agree with the preceding velocity. It requires full-gain moving
samples in both signs by default; forward-only ordinary playback must be
explicitly requested. Cue/adoption/playlist jumps require separate windows.
Tests reject corrupt PCM, inconsistent source travel, wrong gain, excessive
speed and an undeclared single-direction scope. The previous steady-rate mode
and its two-direction requirement remain available.

Eight four-second windows contain 192,000 frames each: both original FILE
signals, the scratching peer during replacement and failed loading, the new
FILE, the retained old FILE after failure, corrected pre-fader LIVE routing,
and the restored FILE. The two scratch windows each include over 95,000
full-gain moving frames per sign and over 1,200 reduced-gain frames; every
frame is checked. The restored FILE oracle selects 100/181 Hz from its declared
position within the 120/180-second playlist, never by fitting the output.
The routing oracle requires silent left raw/output channels, right-channel
223-Hz energy at the declared amplitude, and agreement between the receiving
raw signal, gain and mixed PCM despite the upstream deck being crossfader-muted.

These retained diagnostics are PCM accepted by the output API. They establish
neither DAC output, missing output time, audible crackle absence, PHONO fidelity,
physical touch latency nor manual musical acceptance. Four-second windows do
not provide continuous waveform coverage of every workload phase. Sustained
sessions, broader formats/material, complete touch-to-output latency,
independent delivered-output capture, listening/reference comparisons and
extreme-rate failures remain open; items 1 and 10 are partially validated.

Across the seven sine-oracle windows, worst peak PCM error is 0.000038669
full scale (below the fixed 0.0001 gate). The corrected LIVE window has
right-channel RMS 0.0353542, measured crossing frequency 223.001 Hz,
raw-to-output peak error 0.000019826 and exactly silent left output. The
restored FILE window falls in its declared 181-Hz segment and passes.

After testing, all archived application data matched its original hashes
before reopening. Original capture hashes, launcher entry/ownership/mode and
brightness were rechecked afterward. Preferences were restored, synthetic
WAV inputs removed, and the same installed runtime reopened ready/stopped
with no held contacts and zero new-process output underruns. This restart
does not erase historical failures. No personal recordings or operational
helpers are included in source deliverables.

## Multitone benchmark and delayed-input reproduction — 2026-12-14

The installed `9d936ec` runtime remains unchanged. This source task adds a
reproducible channel-isolated WAV generator and a continuous multitone oracle,
with the run recipe in [AUDIO_BENCHMARK.md](../../AUDIO_BENCHMARK.md). All 356 Python
checks pass on the host and pinned Debian 12 ARM64 environment. This is a
checker/tool validation; the installed native build retains its preceding
350-check provenance. The source lock includes the new tools/tests.

The generator emits integer-Hz, zero-phase tones at 48 kHz, quantizing their
sum once with the 32767 multiplier. Its JSON manifest records components,
channel, duration and WAV SHA-256. Independently generated host and ARM64
Deck 1 fixtures match byte for byte. Tests check the WAV-to-oracle contract
across a one-second repeat, channel isolation, invalid declarations, missing
or shifted components, wrong channel, reversals and reduced-gain portions.
The existing single-tone APIs and strict steady-rate mode remain available.
The multitone mode does not fit phase/amplitude or omit bad frames.

### Frozen material and workload

These checks use the physical GR-2, generated input through the normal app
feed and ordinary browser handlers, DIGITAL, flat EQ/trim, tracking enabled,
REAL MM, BLEND software mix 0.5 with both gains actually unity, input gain 1,
repeat ALL/FORWARD, horizontal stacked monitors and the existing 6-ms output
request. The physical fader remains at its endpoint under pickup; its physical
position does not imply the software mix. The earlier ordinary-workflow
record's initial FILE phases likewise used centered software mix; its later
LIVE routing check moved software mix to Deck 1's endpoint.

Each component has amplitude 0.0125:

| Source | Channel | Frequencies, Hz | Duration |
| --- | --- | --- | --- |
| Deck 1, both playlist entries | Left | 181, 997, 3001, 5003 | 120 / 180 seconds |
| Deck 2 initial | Right | 223, 1291, 3253, 5431 | 120 seconds |
| Deck 2 replacement | Right | 271, 1429, 3529, 5323 | 180 seconds |

Following forward playback, both records receive 60 seconds of 5-Hz sinusoidal
source displacement, amplitude 4,800 frames, using 100-mm contact radius and
approximately 8-ms source reports. The intended derivative peaks near 3.142×.
Deck 1 then keeps scratching while Deck 2 loads its replacement, stays held
through pending adoption, releases and adopts stopped, and is explicitly played.
Final releases use their actual last coordinates. No sensor/physical finger
or switch was operated; these are application protocol checks.

An initial Python-thread producer has 105.9/107.2-ms source-report gaps in the
retained dual-scratch traces and produces captured speed maxima 16.865× and
14.562×. It does not establish a correctly paced continuous-gesture test.
Its zero output-underrun deltas are workload observations, not a clean-audio
pass. The subsequent controlled run uses independently paced native producers,
normal priority on CPU 0, with actual source timestamps and measured maximum
source gaps 13.080 / 13.589 ms over 10,607 / 8,190 moving reports. No application
scheduling, buffer, travel limit, reconstruction support or build flag changes.

### Controlled run results

| Phase | Blocks | Added output underruns | Mean render CPU, µs | Minimum sampled UI fps |
| --- | ---: | ---: | ---: | ---: |
| Dual forward observation, 10 seconds | 3,788 | 0 | 361.6 | 42.3 |
| Dual scratching, 60 seconds | 23,424 | 0 | 516.2 | 22.1 |
| Replacement while peer scratches | 5,346 | 0 | 422.6 | 32.1 |

All sampled cache boundaries are zero; held adoption is observed. Cumulative
render maxima are 1.463 ms thread CPU / 1.472 ms wall and maximum write gap
2.267 ms. These values do not establish complete touch-to-output latency.

Four of six 192,000-frame windows pass the fixed 0.0001-full-scale peak-error
oracle: both forward signals, Deck 1 scratching during replacement, and the
new Deck 2 playing forward. Worst peak error among those four is 0.000039453;
the passing scratch window reaches 3.21528×, with 95,006 / 95,754 full-gain
moving samples in the two directions and 1,233 reduced-gain samples checked.

Both dual-scratch windows fail the declared 3.5× range: Deck 1 reaches
4.17654× with 262 out-of-range frames; Deck 2 reaches 10.5480× with 78.
The wideband oracle intentionally refuses these windows because its declared
reconstruction headroom no longer holds. This is not a measured PCM-error
value or a claim that correct high-speed filtering should retain above-band
components. Do not remove those frames, raise the declaration beyond its
frequency headroom, or call the zero-underrun count audio acceptance.

The retained 4,096-event input traces show source-to-router arrival delay
medians around 2.3–3.2 ms, 95th percentiles around 151–153 ms, and maxima
351–354 ms during the dual cases. These traces cover their retained event
history, not exactly the four-second PCM window; some include diagnostic
activity. They establish an application input-delivery concern, not physical
sensor latency or a complete finger-to-sound measurement. UI fps alone is
also not input latency.

A separate device-free native queue replay isolates a related mechanism:
exact 5-Hz / 4,800-frame sinusoidal commands at 8-ms source intervals, with
analytic endpoint velocities, peak at 3.14183× with no delivery stall. Batching
commands behind one 20-ms arrival stall raises the observed peak to 4.15628×
(255 frames above 3.5×); 28–60-ms stalls reach 4.17780×. Final displacement is
still exact. This demonstrates that delayed delivery can change velocity even
when all source samples are retained; it does not prove that this mechanism
alone explains every physical-run excursion. No runtime fix is claimed.

After each run, original data/preferences, launcher entry/metadata and
brightness were restored and verified. Existing recording hashes were checked
after reopening; the installed runtime returned ready/stopped with no contacts
and zero new-process output underruns. Independent full-data backups matched
all original hashes. Generated WAVs and operational helpers stay outside
source deliverables. These restarts do not erase the recorded failures.

Items 1, 7 and 10 remain partially validated. Next isolate input delivery and
queue timing without masking movement, reducing reconstruction quality or
claiming physical latency from queue depth. Independent analog capture,
reference listening, full physical latency and extreme-rate acceptance remain
open. The new benchmark defines their evidence requirements; it does not
establish that they have passed.

## Input allocation and diagnostic snapshot work — 2026-12-14

The follow-up investigates the delayed-input failures above while retaining
full source displacement, reconstruction support, PCM buffering and scheduling
policy. No travel cap, weaker waveform gate or optional masking noise is used.

### Rejected candidates and profiling

A temporary 1-ms Python thread-switch interval retains zero added underruns
in the three measured phases and passes five of six multitone windows, but
Deck 2 still reaches 7.966× (613 frames above 3.5×). Retained input-arrival
outliers remain about 238 ms. A separate experiment retaining Python execution
around the short native enqueue calls also passes five windows, but Deck 2
reaches 18.757× (992 out-of-range frames). Neither experiment is integrated.
The distinction between foreign-call wrappers is documented by the pinned
[Python 3.11 ctypes API](https://docs.python.org/3.11/library/ctypes.html#ctypes.PYFUNCTYPE);
these trials do not establish an accepted scheduling change.

Device-free replay of the retained source/arrival timings reproduces peaks
13.113× / 17.877× from measured source secants below 3.138×. Freezing active
endpoint refinements leaves those peaks unchanged and fails the existing
stabilized high-frequency controller-quality gate. Giving an empty-queue
resume at least its full source interval reduces the largest peaks to
4.906× / 4.226×, but widens some smaller deviations and fails an existing
sparse inner-radius motion gate. Both trajectory candidates are rejected;
their quality bounds were not relaxed.

A temporary timing profile on the physical instrument reports 18,661 input
messages: mean 2.241 ms elapsed / 1.355 ms thread CPU. Motion enqueue averages
0.728 ms elapsed / 0.151 ms CPU, and motion estimation 0.657 / 0.511 ms.
The longest enqueue return is 92.999 ms elapsed / 1.519 ms CPU. These timings
include instrumentation overhead and do not isolate every source of waiting.
Garbage-collection pauses reach 62.073 ms, including pauses outside diagnostics
and input callbacks. This is application timing, not physical touch latency.

A preliminary build optimizing motion fit and reusing/streaming diagnostic
storage passes its complete 360-check source build, but its physical dual
windows reach 22.633× / 8.585×. It does not establish a fix and was rolled back.
Its runtime was `8418ec2329324fa9f8758688c7da4dd034a4723c062167a26d11c00b16652ea6`;
the normal launcher entry, manifest, original data and brightness were restored.
The speculative reusable Python buffer and whole-object `json.dump` strategy are not in the final source.

### Retained source changes and correctness gates

Cached scalar text meshes previously assigned a temporary ctypes structure
for every vertex. A 1,024-label fixture retains 79,356 per-vertex ownership
entries, although the vertices contain no Python pointers. Packing the same
owned C storage directly eliminates that graph. A 120-case digest from the
preceding implementation verifies identical vertex bytes across all glyphs,
unknown characters, fractional scales, off-screen positions and colors;
unsigned color wrapping and the existing layout/texture checks remain covered.
The ownership regression permits a backing-buffer reference but forbids a
reference graph proportional to vertex count.

The input trace retains the same complete 4,096-event JSON history, encoding
one small event on arrival and retaining immutable bytes. Snapshot metadata
joins those already encoded records rather than reformatting all historical
floats at once. Tests verify event order, exact retained capacity, immutable
history, release of the original mutable event graph, and full metadata
round trips including Unicode and all 4,096 events. The external metadata
schema is unchanged.

Motion fitting forms the same centered normalized normal equations and
curvature regularizer in one traversal. A 6,480-case comparison with the
preceding fit observes maximum absolute differences 2.20e-13 in normalized
velocity and 1.30e-11 in acceleration. The finite host probe takes 176.8 versus
65.7 ms for 10,000 eight-point fits; this is compute evidence, not measured
instrument latency. Independent polynomial-derivative and residual-equation
checks and all existing controller-quality bounds pass.

An isolated renderer trial then hits a diagnostic-read error before reaching
scratching. The native recorder selected exactly its whole four-second ring,
leaving no retention margin for output arriving before the first copy. The
new recorder retains half a second of additional history while preserving the
full 192,000-frame public maximum. It copies in at most 128-frame lock spans
and rejects an actually overwritten range. The extra storage is 1,536,000
bytes across two decks (about 1.46 MiB), independent of PCM/touch buffering.
The required native regression freezes a selected four-second range, advances
output through wrap up to its retention boundary, verifies every PCM/tag byte,
and checks genuine-overwrite rejection. It passes host and pinned ARM64
AddressSanitizer/UndefinedBehaviorSanitizer checks. An overwritten snapshot
now reports its actual condition rather than "no output available."

All 363 Python checks and the complete selected source's pinned Debian 12
ARM64 build pass, including the newly required diagnostic recorder gate,
existing reconstruction/spectral/controller, shared-session, recovery,
decoder and file-workflow gates. No previous gate was removed or weakened.
The verified 52-file candidate is:

- Runtime: `8e8c3e50b74d7c0221244032b6665e4a094c1e30afce8bc3772fbb3995238472`.
- Package SHA-256: `29160712e59f49fa13ab4c3bbcda9c314b8db79e3024f983ba01460e7e6d3cc6`.
- Provenance source lock matches this source; Debian snapshot `20261201T000000Z`.

### Physical protocol retest and remaining failure

The complete candidate ran on the physical CM4 Rev 1.1 instrument with
7,997,324 KiB reported RAM, kernel `6.6.78-v8-fastgoodix+`, Python 3.11.2,
performance governor and 1,500,000-kHz observed CPU frequency. The frozen
multitone material/settings and native source producers above were retained.
This run additionally records the output counter across the entire workload,
including every diagnostic operation: start 0, end 0, delta 0.

| Phase | Blocks | Mean render thread CPU, µs | Minimum sampled UI fps |
| --- | ---: | ---: | ---: |
| Dual forward observation | 3,410 | 359.4 | 43.7 |
| Dual scratching, 60-second observation | 23,554 | 536.3 | 23.6 |
| Replacement while peer scratches | 5,344 | 426.6 | 34.2 |

Every phase has zero added output underruns and sampled cache boundaries zero.
Held adoption is observed. Cumulative render maxima are 1.554 ms CPU /
1.579 ms wall, with maximum write gap 2.225 ms. Status is sampled at its report
cadence; block totals include operation/wait boundaries and are not equal-length
throughput comparisons. These numbers do not establish end-to-end latency.
The two native producers deliver 10,646 / 8,234 moving reports with maximum
source gaps 13.278 / 16.378 ms, within the declared 20-ms source-cadence gate.

All six snapshots successfully retain 192,000 frames each. Both forward
signals, the peer scratching during replacement, and the playing replacement
pass the unchanged all-frame multitone oracle. Worst peak error among those
four is 0.000039453 full scale; the passing peer-scratch window reaches
3.19902×, with 95,378 / 95,392 full-gain moving frames and 1,222 reduced-gain
frames included. The two dual-scratch windows still fail the declared range:
18.43369× / 14.65753×, with 1,114 / 1,280 frames above 3.5×. This remains a
failed audio/motion acceptance result despite the zero output-underrun count.
No waveform error is claimed for the out-of-range windows.

Each retained dual-case input trace contains all 4,096 events. Router-arrival
medians are about 3.5–3.8 ms, 95th percentiles 90–95 ms, and the largest retained
outlier 186.175 ms. The earlier finite baseline showed 151–153-ms 95th
percentiles and maxima near 354 ms. These observations show continuing input
delivery trouble; the finite runs do not establish a uniform improvement or
explain every rate burst. Neither generated-source arrival age nor UI fps is
physical sensor latency. The source changes reduce known allocation/encoding
work and repair recorder consistency; they do not close musical acceptance.

After the retest, the validated allocation/recorder build was retained as the
current installation, with the original data/preferences, launcher entry and
manifest bytes/ownership/mode, recordings and brightness restored. Independent
backup contents matched every original data-file hash. Capture hashes and
brightness were rechecked after reopening; the application returned
ready/stopped with no contacts and zero new-process output underruns. Generated
WAV inputs were removed. The measured dual-motion failures remain recorded;
this restoration and restart do not erase them or establish sound acceptance.

Items 1, 7 and 10 remain partially complete. The recorder and allocation fixes
are implemented and validated within the stated scope; source-arrival delay,
velocity bursts, complete physical touch latency, delivered analog capture,
reference listening and extreme paired-rate deadline failures remain open.

## Rejected input enqueue and lamp feedback trials — 2026-12-14

A repeat of the short native-enqueue wrapper experiment on the allocation/
recorder build still fails both dual-scratch windows: maximum rates 8.75588× /
4.93077×, with 993 / 184 frames above the unchanged 3.5× gate. Four other
192,000-frame multitone windows pass; output underruns remain zero throughout
the entire workload and sampled cache boundaries remain zero. Native producer
maximum source gaps are 13.007 / 13.733 ms. Retained dual-window arrival medians
are about 2.3 ms, 95th percentiles 64.6 / 75.1 ms, maximum 137.850 ms. These are
finite protocol-delivery observations, not physical touch-to-output latency.
The wrapper experiment is not integrated; the normal installation, original
data/captures, launcher entry/manifest and brightness were restored and checked.

The input worker calls lamp feedback before draining each input batch. Session
lamp state obtains audio status, causing extra native reads on input wake-ups.
Two temporary candidates move feedback to the UI frame and reuse its existing
selected-deck status. The first takes the event lock normally; the second skips
feedback until the lock is immediately available. Neither changes source travel,
reconstruction, audio buffers or OS scheduling policy. Both complete selected
source builds pass 364 Python checks and all required pinned Debian 12 ARM64
native/controller/spectral/session/decoder/file gates. A socket-pair regression
also checks input dispatch without a status read or feedback write, cached
PLAY/REC/SHIFT lamps, brightness query/reply, unchanged-state suppression and
input reset on disconnection. Software correctness does not establish a timing
improvement.

Both candidates then run the same frozen multitone material/settings and native
protocol producers on the physical instrument. Each completes all six full
192,000-frame snapshots and the entire workload with zero added output underruns,
zero sampled cache boundaries and held replacement adoption observed. Both
forward windows, scratch during peer replacement and replacement playback pass
the unchanged all-frame oracle, with worst peak error 0.000039453 full scale.
Both dual-scratch windows still fail the declared range in each trial:

| Candidate | Maximum rate, Deck 1 / 2 | Frames above 3.5×, Deck 1 / 2 | Retained arrival p95 / max | Minimum dual-scratch UI fps |
| --- | --- | --- | --- | ---: |
| Frame feedback with blocking lock | 24.2961× / 24.8766× | 5,308 / 6,937 | 479–616 ms / 752.733 ms | 12.35 |
| Frame feedback with immediate-lock-only update | 23.0785× / 9.09604× | 1,430 / 608 | 190.622 ms / 303.766 ms | 23.05 |

Producer maximum source gaps remain below 15 ms in both trials, within the
unchanged 20-ms cadence gate. The second trial has arrival medians 2.7–2.8 ms;
its three phase means are 360.6 / 537.2 / 429.8 µs render CPU, cumulative maximum
1.570 ms CPU / 1.590 ms wall and 2.339-ms write gap. These finite observations
do not demonstrate an input-delay improvement. No waveform error is claimed
for out-of-range windows; no failing frames or gates were omitted.

Temporary runtimes, not retained installations:

- Blocking feedback: `039fe4332f91313d7c039fa1955677d2c0ce65b08af1d003157d6f397d9adb24`.
- Immediate-lock-only feedback: `4089c67590412f4d6d30cb43e598a58c7f671f9cde56bfe7011d89c88cdea39f`;
  package SHA-256 `e10613e97dc6081b9f123e1a27e0a7bceaf13a7f4aa66b97f69b142fffe8ab41`.

Both feedback implementations and their temporary API regression were removed.
The normal allocation/recorder sources remain unchanged; all 363 baseline Python
checks pass after removing the experiments. The last trial was restored to
runtime `8e8c3e50b74d7c0221244032b6665e4a094c1e30afce8bc3772fbb3995238472`.
Independent backup hashes matched every original data file. Restoration checked
all saved data before reopening, original capture hashes afterward, launcher
entry/manifest bytes and ownership/mode, original brightness and ready/stopped
state without contacts. New-process output underruns remain zero; restarting
does not erase the failed trial evidence. Generated WAV inputs were removed.
The next investigation must measure the complete input worker, including analog synchronization and
native-call waits, rather than infer a scheduling fix from fewer status reads.
Items 1, 7 and 10 remain partially complete: delayed dual motion, delivered
analog sound/reference listening and complete physical touch latency remain
open alongside the previously recorded extreme-rate deadline failures.

## Captured-motion input work — 2026-12-14

A complete-worker timing profile includes analog messages, shared-state work,
native calls, rendering and GC on the normal allocation/recorder build. Its
68.2-second dual-motion phase processes 22,399 messages: 16,502 touch, 5,889
analog and eight panel messages. Shared synchronization takes 5.796 seconds of
thread CPU, including 4.395 seconds refreshing scene contacts; motion updates
take 5.994 seconds, including 3.760 seconds fitting derivatives. Feedback takes
1.756 seconds. These are inclusive, instrumented totals, not additive costs or
complete physical touch latency. The profile also disturbs the source producers:
maximum source gaps 242–244 ms violate the unchanged 20-ms cadence gate. Its
waveform windows are not accepted as a controlled continuous-motion comparison.
The normal installation and original data/entry/manifest/brightness were restored
and verified after collecting the profile.

Captured record movement changes its contact trajectory, not shared settings.
The revised router therefore retains every such event and motion update while
skipping the redundant full synchronization afterward. Other touches, parameter
edits, view/focus/camera events, analog state and releases retain synchronization.
A reference-router regression compares complete audio calls, motion histories,
shared values, cameras, contact ownership and source-event order with the old
full-sync path through five contacts, handoff/cancel, linked/unlinked cameras,
focus changes, touch parameter edits and fader movement.

A synchronization-only candidate passes 364 Python checks and all required
pinned native gates, but its unprofiled dual windows still fail: 15.89795× /
18.78421×, with 1,089 / 1,821 frames above 3.5×. Arrival p95 is 99.1 / 128.4 ms,
maximum 216.110 ms. Four other complete multitone windows pass, the whole
workload adds zero output underruns, and producer source gaps stay below 15 ms.
Its temporary runtime is
`18ec2a33e01b8a7a27e1d86da30f2cfb9fc18b1414e21a2c0aeb49c6abb73810`.
The prior normal installation was restored; this is not a sound-fix result.

The follow-up also defers full-window velocity/acceleration fitting until those
properties are read. Playback reads the existing path fit; release already fits
its own signed run. Both remain unchanged. The full-window derivative values
and limits remain available, with cache invalidation on motion, timing reset,
suspension and resume. A 10,000-event comparison with the preceding source has
exactly equal public state, path velocity, sample/bound histories and release
results, including timing gaps, duplicate/backward timestamps and suspensions.
The derivative regression checks cache freshness in both access orders and
through suspension/resume/reset. All 365 host Python checks pass.

In the native Debian 12 ARM64 builder, three alternating replays per version of
6,000 movement events have median process CPU 0.325860 seconds before these two
changes and 0.186200 seconds after them, about 43% less. The synchronization-only
replay measured about 29% less. Every original control call is retained and its
complete digest matches in all runs:
`0bc8e021d247fbf3e89a26e8ecc6b47deb448db0fc7ef5bfb7c33d99cd60bd9f`.
This is finite device-free computation evidence, not measured instrument delay.
No native audio/model, PCM buffer, travel, source-timestamp or OS scheduling
change is included.

The combined candidate passes the complete pinned native build with all 365
Python checks and unchanged controller/spectral/recovery/decoder/file gates.
Its verified 52-file runtime is
`fd921cb5363bac2d9edec1425f146e2eee7205a550226ba9741cb377dab10718`, package SHA-256
`dac8787ab0985319eb7668983e92b9e7c924b121dd50980e29da446922265c15`.
The native library is byte-identical to the allocation/recorder build.

The unprofiled combined candidate completes all three phases and six complete
192,000-frame snapshots with zero added output underruns over the entire run,
zero sampled cache boundaries and held replacement adoption observed. Four
windows pass the unchanged all-frame multitone oracle, with worst peak error
0.000039453 full scale. Both dual windows still fail: 5.86972× / 18.40222×,
with 734 / 2,219 frames above 3.5×. Producers have maximum source gaps
13.841 / 14.630 ms, within the unchanged cadence gate. Phase render CPU means
are 360.8 / 560.3 / 422.4 µs, minimum dual-motion UI rate 23.91 fps, cumulative
maximum render CPU/wall 1.548 / 1.574 ms and maximum write gap 2.172 ms.
Retained input arrival medians are 2.4 / 2.6 ms, p95 84.6 / 93.9 ms, maximum
173.991 ms. The current source reduces demonstrated computation; this finite
run does not establish a uniform latency or sound improvement. Large retained
arrival delays also precede snapshot starts, so diagnostic writing alone does
not explain the failures. The previous installation and original saved data,
captures, launcher entry/manifest and brightness were restored and verified
before the subsequent short-enqueue comparison.

A short-enqueue comparison on that combined candidate then passes all six
complete multitone windows, including both dual-scratch windows. Only the two
bounded record/platter submission calls retain the Python GIL; all existing
motion data, native arguments and source intervals are preserved. No global
thread-switch interval, OS policy or buffer change is used. Maximum observed
rates in the three moving windows are 3.25038× / 3.20293× / 3.20728×, below the
unchanged 3.5× gate. Their full-gain positive/negative counts exceed 94,000 in
each direction; reduced-gain frames are included. Worst peak PCM error among
all six is 0.000039453 full scale. The complete workload adds zero output
underruns, sampled cache boundaries remain zero, held replacement adoption is
observed, and producer source gaps stay below 13.211 ms.

This first passing comparison uses a temporary bootstrap, not the final packaged
implementation. Retained arrival p95 is 56.6–64.2 ms and maximum 146.004 ms, so
source-delivery outliers and complete physical touch latency remain open. The
previous normal installation/data/entry/manifest/brightness were restored and
verified before installing the final source-built candidate.

The production source binds the same two typed foreign functions, retaining
Python execution across their short native enqueue calls. A required native
probe exercises production Audio.drag/platter_drag with pointer-and-double
payloads, signed/default arguments, exact submission counts and the real
interpreter GIL-check function. A releasing CDLL call must report the opposite
GIL state, providing a negative control. All 384 production calls retain the
GIL and match every argument; the control releases it. This passes on the host
and pinned native Debian 12 ARM64 build without Python development headers.
The complete selected-source build passes all 365 Python checks and all required
native/controller/spectral/recovery/decoder/file gates, including the new probe.

### Packaged three-minute retest and retained partial update

The final 52-file source-built runtime is
`146cd154125ce7485dc277fea2502d05aa8998ca24b530855c3e7852b66a294c`, package SHA-256
`3eb088ab0adea969cdcca89b341b7d7685c07994574a10198cb403fa0388f35b`.
Its provenance lock and all changed runtime files match the tested source;
the native library remains byte-identical to the allocation/recorder build.
The normal launcher entry is used, without an experimental bootstrap.

The packaged retest extends dual scratching to a 180-second observation.
The complete workload, including all six snapshots, has output-underrun counter
0 → 0. Sampled cache boundaries remain zero and held replacement adoption is
observed. Native producer maxima are 15.801 / 15.655 ms, within the unchanged
20-ms cadence gate. Phase render means are 361.9 / 543.3 / 428.5 µs CPU; the
three-minute phase spans 68,462 output blocks, with minimum sampled UI rate
23.21 fps. Cumulative maximum render CPU/wall is 1.476 / 1.487 ms, maximum
write gap 2.250 ms. These are finite application observations, not analog output
or sensor-to-output measurements.

All six four-second snapshots succeed. Both forward signals, scratching during
peer replacement and the playing replacement pass the unchanged all-frame
multitone oracle, worst peak error 0.000039453 full scale. **Both dual-scratch
windows fail**: maximum rates 8.55684× / 3.75187×, with 218 / 136 frames above
3.5×. The passing shorter bootstrap comparison is not a consistent sound fix.
No waveform-error claim is made for out-of-range windows; no failing frames or
rate limits were removed. Retained arrival medians are 3.0 / 2.8 ms, p95 about
99.1 ms, maximum 228.898 ms. These retained histories cover only their recent
4,096 events, not the complete three-minute phase. The selected PCM windows
also do not establish continuous waveform cleanliness throughout that phase.

The validated computation/binding update is retained as a **partial input-cost
improvement**, not an accepted fidelity or latency fix. All original data were
restored and checked before reopening; original capture hashes, brightness,
launcher entry/manifest bytes and ownership/mode were rechecked afterward.
Independent backup contents matched every original data-file hash. The normal
updated application reopened ready/stopped without contacts and with zero
new-process output underruns; all installed runtime files match their verified
package. Generated WAV inputs were removed. Restarting does not erase the
longer-run failure above.

Items 1, 7 and 10 remain partially complete. Next: replay the remaining delayed
source/arrival traces and distinguish actual late delivery from change-only
cadence before changing empty-queue continuation timing. Preserve every source
node and existing sparse inner-radius/controller-quality gates; the earlier
unconditional full-span resume already failed those gates. Whole-phase motion
coverage, source-arrival outliers, independent analog/reference listening,
complete physical touch-to-output latency and extreme paired-rate deadlines
remain open.

## Chunked file-cache prepend and delivery-delay investigation — 2026-12-14

Device-free replay of retained source/arrival timings reproduces native peaks
8.16988× / 8.04349× from measured source secants below 3.136× and endpoint hints
below 3.422×. Tracing identifies a stopped segment restarted over a shortened
interval, followed by terminal braking. Per-gap and cumulative source-clock
classifiers preserve the 40 existing controller-quality cases, but do not pass
the rate bound; a further interval-stretch experiment produces a much larger
peak and is rejected. None of these native timing experiments is integrated.

`tests/queue_delivery.py` makes the idealized case reproducible using the actual
source-built controller harness, with no devices. A fixed 5-Hz / 4,800-frame
source trajectory is delivered in 240 unchanged eight-ms commands; only one
mid-stroke arrival batch is delayed. Every frame of the declared observation
window is checked for finite/continuous positions and rate, including reduced
gain, with substantial full-gain motion required in both directions. Zero/12-ms
delays pass at maximum 3.141825×. Delays 20/28/40/60 ms fail the unchanged 3.5×
limit, reaching 4.156279× / 4.177796× (255 / 256 frames above the limit).
Host and pinned native ARM64 runs agree. The CLI returns nonzero for failures;
it is an explicitly known-failing investigation probe, not a required passing
build gate. See AUDIO_BENCHMARK.md. The native continuation defect remains open.

### Cache-publication failure and correction

A lighter instrument profile measures the whole dual-motion phase rather than
only the final input-trace histories. The baseline uses the installed
`a2c2761` application with instrumentation, without altering collection policy.
The 180-second observation and following operations add zero output underruns;
producer source gaps stay below 14.738 ms. Both selected dual windows still
fail (8.27956× / 19.01900×; 216 / 708 frames above 3.5×), while four other full
multitone windows pass. During the dual-motion phase, 8,059 touch messages arrive
more than 20 ms late, including 3,977 over 50 ms; maximum age is 246.924 ms.

The profile records 810 encoding calls exceeding 10 ms, totaling 180.437 seconds
of encoding-thread CPU. Long file-window operations total 195.821 seconds CPU.
These are inclusive instrumented totals and must not be added together. A
42.991-ms generation-2 collection is also observed, but the largest late-input
groups have no nearby GC pause. A proposed startup-freeze trial is therefore
not pursued when the more concrete cache failure is found. No GC policy change
is included.

The native cache accepts only chunks adjoining a retained edge. Python's
publisher previously sent every batch from its lowest address upward. For a
multi-chunk prepend, that first chunk ends before the retained first frame and
is rejected. The worker catches the resulting cancellation and repeatedly
decodes/encodes the same range without completing backward prefetch.

The publisher now submits a prepend's tail chunk first, then extends left.
Samples within each chunk keep their original order and addresses. Appends and
initial staged publication retain forward order. Native epoch checks, 512-frame
lock spans, cancellation and all raw/groove data are preserved; cache capacity,
audio buffering, motion model and OS scheduling policy are unchanged.

A real-native-cache regression fails before the fix on a valid 1,537-frame
prepend. Afterward it verifies every retained raw/groove sample through staged
append, multi-chunk append/prepend, non-multiple chunk lengths, both ring-eviction
directions, partial cancellation and stale-epoch rejection. A second real-worker
regression uses a synthetic repeating source: the old publisher performs 34
encoding jobs without settling during its one-second observation. The corrected
worker fills both sides in exactly three jobs, then idles; left/right movement
each needs one further job and settles. Both are now required source-build gates.
All 365 host Python checks and the complete selected-source pinned Debian 12
ARM64 build pass, including the new gates and all existing binding/controller/
spectral/recovery/decoder/file checks.

### Matched instrument retest and remaining failure

The verified 52-file cache-fix runtime is
`1a203cb915a897eb8a8112f0323c634be95b7d51e2976405e3c483931bc79013`, package SHA-256
`572d6ce53157e4c69def172aef026ef228b873e23b1e6561371e3f180c75697c`.
Its provenance lock and changed runtime source match the tested tree; its native
library remains byte-identical to the preceding build. The matched instrument
run uses the same lightweight instrumentation and frozen material/settings,
including a 180-second dual-scratch observation. It records no decode/encode/
file-window calls exceeding 10 ms during the dual-motion phase. This confirms
removal of the observed repeated background work, not a general latency fix.

The whole workload adds zero output underruns, sampled cache boundaries remain
zero, and held replacement adoption is observed. Producer source gaps stay
below 15.625 ms. All six full four-second snapshots succeed; four pass the
unchanged all-frame multitone oracle, worst peak error 0.000039453 full scale.
**Both dual windows fail**: 18.67381× / 18.67714×, with 1,401 / 1,845 frames above
3.5×. No waveform error is claimed for out-of-range windows.

Input processing becomes more heavily occupied despite removal of background
encoding: 35,611 touch messages exceed 20-ms source-arrival age, including
22,592 over 50 ms; maximum age is 227.123 ms. The retained per-snapshot histories
have medians 79.2 / 84.4 ms and p95 185.9 / 187.0 ms. Long feed-poll calls total
163.408 seconds of thread CPU; the longest is 3.065 seconds wall / 2.734 seconds
CPU and includes an entire drained batch, not one message. Minimum sampled UI
rate during dual motion is 5.67 fps, versus 55.31 fps in forward playback.
A post-restoration read reports performance governor, 1,500,000-kHz clock,
38.946°C and firmware throttle flags zero; this is not continuous in-test thermal
telemetry. The data do not establish an overall input-delay improvement or
explain the remaining input-worker cost. Next: measure cache-complete input
message counts and per-handler CPU, separating user/system time and native
submission from geometry, fitting, tracing and analog synchronization.

The cache correctness fix is retained with the normal launcher entry; the
profiling bootstrap is removed. Original data were restored and checked before
reopening, original capture hashes/brightness and launcher entry/manifest
bytes/ownership/mode rechecked afterward, and every installed runtime file
matches the verified package. Independent backup contents match the original
data hashes. The application is ready/stopped without contacts and with zero
new-process output underruns. Generated WAV inputs were removed. The failed
motion/latency evidence remains recorded. Items 1, 7 and 10 remain partially
complete; delivered analog/reference listening, complete physical touch latency,
whole-phase waveform coverage and extreme paired-rate deadlines remain open.

## Touch-cell transform reuse and handler profile — 2026-12-14

A diagnostic run on the physical instrument, with temporary per-handler
instrumentation and protocol-generated gestures, recorded 18,130 input
messages during its dual-scratch profile phase: 11,031 touch, 7,091 analog and
eight panel messages. Input polling accumulated 33.725 seconds user and
4.186 seconds system CPU over an 83.069-second profile span. Nested measured
CPU includes 7.969 seconds in touch-cell noise/bound geometry, 2.658 seconds in
motion fitting, 1.652 seconds in native motion submission, 2.491 seconds in
input tracing and 3.668 seconds in JSON decoding. These timings include
instrumentation and contention; nested totals must not be added together.

The dual-scratch observation added zero output underruns and sampled no cache
boundary failures. A gesture producer then failed on a socket write before
the replacement phase; the run lacks a valid completed producer cadence report
and complete workflow. It is diagnostic evidence only, not an acceptance pass
or a latency comparison. The normal application was restored ready/stopped;
original data/capture checksums, launcher entry/manifest bytes and metadata,
brightness, installed runtime hashes and zero new-process output underruns
were verified.

`Geometry.touch_noise` now computes the inverse camera constants once per
encoded cell and reuses them for its center and four corners. It retains the
same floating-point operation order, corner bounds, travel modes, spindle
rejection and variance formula. No transform survives an event, so camera or
calibration changes require no cache invalidation. The independent pre-change
calculation is retained in the geometry regression: 7,200 exact result
comparisons cover both views, all record sizes/orientations/travel modes,
random cameras/calibrations/cell widths, spindle points and mutations.

A native Debian 12 ARM64 component replay of 12,000 identical Overview points
produced identical result digests; thread CPU was 130.421 ms before and
56.554 ms after (56.6% less for this calculation). This is a software component
measurement, not physical touch-to-output latency or evidence of improved
sound. Physical sensor, analog/reference listening, whole-phase waveform and
extreme paired-rate acceptance remain open.

The selected-source pinned build passes all 366 Python checks and the complete
required native audio/controller, graphics, routing, decoder, file-publication
and worker-idling gates. Native library SHA-256 remains
`c2419beb72211e8e77e46b0f060562a92b909d9ec7dbd67cba00c94d308cf50b`.
The packaged provenance contains the exact current source lock, and all 52
runtime file hashes were verified. Runtime identity:
`af84da7f770518e24ed322dbc0167908a127a4d17eea59f9787a753d99eb34d2`;
package SHA-256:
`9facfa45d56cd982d2e122f8082328e59b75c301640f3869f1c2a060d43d7510`.

The same 12,000-point component replay on the physical instrument, before
starting the workload, uses 6.372 seconds thread CPU for the old calculation
and 2.859 seconds for the new calculation (55.1% less), with identical result
digests. This remains a component measurement, not delivered-output latency.

A normal-runtime instrument run, without per-handler instrumentation, completes
60 seconds of dual scratching plus forward playback and replacement during
peer scratching. All six four-second, 192,000-frame multitone windows pass the
unchanged continuous-window PCM/direction/gain/rate checks, including reduced
gain. Dual-scratch maxima are 3.216970× / 3.246780× under the existing 3.5× bound;
replacement-time scratch peaks at 3.219938×. Worst PCM peak error across the six
windows is 0.000039453. Both producers complete, with maximum source gaps
16.487 / 14.319 ms, within the unchanged 20-ms cadence gate. The entire workload
adds zero output underruns, all three phases sample only zero cache boundaries,
and held replacement adoption is observed. Phase native render means are
364.3 / 539.6 / 424.8 µs CPU; maximum render CPU/wall is 1.275 / 1.299 ms,
maximum write gap 2.182 ms. Minimum sampled UI frame rates are 43.15 / 9.23 /
39.15 fps; this does not establish smooth UI performance throughout the run.

The retained dual-capture traces contain 4,092 / 4,088 move events. Source-to-
handler arrival age medians are 5.461 / 5.546 ms, p95 11.424 / 12.254 ms and
maxima 29.098 / 32.924 ms. These bounded traces cover selected portions of the
run, not its complete duration or physical sensor-to-analog-output latency.
Original data/capture hashes, launcher entry/manifest bytes and ownership/mode,
brightness, ready/stopped state and all installed runtime hashes were restored
and verified, with zero new-process output underruns.

The matched three-minute follow-up uses the same lightweight diagnostics as the
preceding cache-complete baseline. Both source producers complete, with maximum
gaps 15.648 / 15.798 ms. The whole workload adds zero output underruns; all
three phases sample zero cache boundaries, and replacement stays deferred until
release. Four waveform windows pass, but **both dual-scratch windows fail**:
15.398677× / 18.214218×, with 2,158 / 1,189 frames exceeding the unchanged 3.5×
limit. No frames or reduced-gain portions are omitted. The shorter run's six
passes therefore do not establish sustained sound acceptance.

The full dual phase records 258 touch messages arriving more than 20 ms after
source timestamp, zero above 50 ms, and maximum 44.004 ms at router entry
(previous matched cache-complete baseline: 35,611 / 22,592 / 227.123 ms).
The retained final dual-capture traces have medians 6.806 / 6.741 ms, p95
16.426 / 15.527 ms and maximum 44.631 ms at the later trace append point.
These are software arrival ages on the instrument, not complete physical
latency. Slow input-poll batches total 157.900 seconds thread CPU; the longest
is 488.374 ms wall / 420.458 ms CPU and includes an entire drained batch.
The reduction in this thresholded batch total is not an overall CPU benchmark.
No decode/encode/publication/file-window call exceeds 10 ms in the dual phase.
The largest recorded GC pause is 23.787 ms; the largest late-input group has
no nearby GC event. No GC-policy change is included.

Phase render means are 357.4 / 506.4 / 421.8 µs CPU; cumulative maximum render
CPU/wall is 2.165 / 2.169 ms and maximum write gap 2.992 ms. Minimum sampled UI
frame rates are 55.96 / 9.00 / 39.05 fps. Original data/capture checksums,
launcher entry/manifest bytes and metadata, brightness, ready/stopped state,
all installed runtime hashes and zero new-process output underruns were again
verified after restoration. The validated transform optimization remains
installed. The remaining queue/trajectory failure now reproduces with much
smaller delivery stalls; the device-free 20-ms-delay failure remains relevant.
Whole-phase waveform, extreme paired-rate deadlines, independent analog/
reference listening and physical touch-to-output measurement remain open.

## Delivery-age recovery and complete-phase audit — 2026-12-14

The native motion API now receives source-to-enqueue age through the original
motion timestamp and the typed, GIL-retaining binding. A per-gesture minimum
separates a constant transport baseline from a delivery stall. Timely sparse
reports retain their source deadlines; late empty resumes retain their complete
source interval. Late spans and active refinements extend their timeline only
when needed to fit the raw-source/current-speed envelope. This includes a span
that originally arrived on time but is refined by a later delayed packet.
Rendered velocity is not clipped and raw endpoint travel is not discarded.
Recovery counters report cumulative extensions/added frames and the largest
individual extension, including rebasing; they are not current or physical
latency measurements.

The first two spans use a fixed-time C1 onset; a quick release retains its
endpoint time and inferred momentum. The final held stop uses a C1 plateau/
deceleration profile within the last 256 frames, retaining its deadline.
A tracked final estimate is selected from the intersection of its encoded cell
and distances feasible inside the source/current-speed envelope. Empty
intersections, absent cells and opposing tangents retain their original path.
Raw measurements are unchanged. This numerical interpolation policy is not a
measured hand/motor model.

An earlier candidate (`9b14166d9209eaed1bab808d21b8f3871042130cb00a0ca471f217ff4f538405`)
passed its complete pinned build and all six selected four-second windows on
the physical GR-2, with no added output underruns during dual FILE playback,
three-minute dual scratching and replacement during peer scratching. Producer
maximum source gaps were 17.146 / 17.266 ms, inside the unchanged 20-ms gate.
Those selected passes did **not** establish continuous-phase acceptance:

| Deck | Complete covered output range, exclusive end | Frames / seconds | Result |
| --- | --- | --- | --- |
| 1 | 11,724,288..20,787,328 | 9,063,040 / 188.813333 | Fails: 244 frames above 3.5×; maximum 3.759422×. |
| 2 | 11,724,416..20,787,400 | 9,062,984 / 188.812167 | Passes: maximum 3.477664×; PCM peak error 0.000038719. |

Both streams have 128 overlapping snapshots. All 15,043,152 / 15,043,104
overlap frames match byte for byte, with no gaps. Stream SHA-256 values are
`0f01c0561b5df4eeb746f9b8c184965f3f3a1ef07600be2070d724d4caaf2f0f`
and `3908d56a118941b71e68bc07e46c29ee1d229b25bb9ca673226dce0cf3c6a39d`.
The failure occurs near the end of Deck 1's phase and outside its selected
window. No failed or reduced-gain frames are omitted. Continuous diagnostic
writing adds load: software arrival age reaches 165.016 ms in that run; it is
not a matched normal-runtime latency comparison or a physical touch measurement.
Original saved data, capture hashes, launcher entry/metadata, brightness and
ready/stopped state were restored and verified.

That audit led to two regressions and corrections. A valid late refinement of a
previously timely span with one sample remaining produced a 100.105× spike for
source rates at or below 3×. The corrected planner preserves its current head/
velocity and final raw endpoint, with observed peak 2.998562×. The mapped probe
now uses the real combined-view router, compact stacked monitors, both lower
bars, REAL MM and both deck geometries; its former full-screen scale understated
the measurement cells. Before the final-stop correction, 28 of 72 complete
cases fail, including no-delay cases. An early whole-span stop experiment passes
the rate checks but fails constant-speed continuation (1-kHz PCM RMS 0.041776);
it is rejected. The integrated cell-feasible fixed-deadline finish retains the
existing continuation fixture's PCM RMS 0.000008952 and exact constant speed.

The final pinned Debian 12 ARM64 build passes all 367 Python checks and all
required native/decoder/file-worker gates. This includes 20,000 signed recovery
curves, 64 fixed-deadline stops, 64 cell-constrained stops, 64 onsets, timely
sparse deadlines, late active-cell refinement and eight quick releases. The
existing 40 controller-quality and 76 release cases retain their bounds. All
72 full-gesture delivery cases pass with the combined-view fixture: maximum
rate 3.416713× and PCM peak error 0.000016356. The analytic source-crossing
latency reaches 71.625366 ms for a 60-ms stall before the fixed 64-frame guard;
zero-delay lag remains about 28.000366 ms. Constant 12/35-ms transport baselines
add no cumulative timeline drift. These are software timing checks, not complete
physical touch-to-output measurements. See [the benchmark method](../../AUDIO_BENCHMARK.md).

The installed final candidate is
`0980ae71f88e56a18c237cb7a48a72a8aee1f16981872ca284009ade3ffe4588`;
package SHA-256
`32f32c7b10e356c4906d800b8c48338b0f5171ce6357a8956bbb85e75e0615cf`,
native library SHA-256
`6b99ec3daffa8064d0883b4fa4e9d2e5a308ba91d746f2478dba85b5d892ae39`.
All 52 packaged runtime files and the exact source-lock provenance verify.

Its new physical protocol workload again adds zero output underruns across
forward playback, three-minute dual scratching and replacement during peer
scratching. Both producers complete with maximum source gaps 17.952 / 16.196 ms,
inside the unchanged 20-ms gate. All six selected four-second waveform windows
pass: dual-scratch peaks are 3.201504× / 3.216783×, peer scratch during replacement
3.216916×, and worst PCM peak error across the six windows 0.000039453. Held
replacement adoption is observed; all three phases sample zero cache boundaries.
Native render CPU means are 365.45 / 520.51 / 426.77 µs; cumulative maximum
render CPU/wall is 1.554 / 1.571 ms and write gap 3.894 ms. Minimum sampled UI
rates are 40.07 / 7.69 / 37.44 fps under continuous diagnostic writing. No smooth
UI or normal-runtime latency acceptance follows from this stress workload.

**The complete dual-phase audit still fails on both decks:**

| Deck | Complete covered output range, exclusive end | Frames / seconds | Result |
| --- | --- | --- | --- |
| 1 | 2,208,216..11,283,072 | 9,074,856 / 189.059500 | Fails: 323 frames above 3.5×; maximum 4.116401×. |
| 2 | 2,208,256..11,283,072 | 9,074,816 / 189.058667 | Fails: 1,441 frames above 3.5×; maximum 4.157001×. |

Each stream uses 128 snapshots, with 15,077,720 / 15,075,968 byte-identical
overlap frames and no gaps. SHA-256 values are
`2ce57330c2c4f9cd76d7df8eb4c646535045bfe6c2f5218a6f49f5f1c9969022`
and `37bbaf89bb41543229f3a06e2ced44bab5ed5a9111087688159eac17e3d1304e`.
The first range violations occur about 93.806 / 94.290 seconds into the phase.
The full-stream checker rejects the rate gate; no complete-stream PCM pass is
claimed. Selected passing windows do not waive these failures.

The dual phase records 46,785 touch messages: 6,693 arrive more than 20 ms after
source timestamp, 416 more than 50 ms, and the maximum is 118.795 ms. This
includes continuous capture overhead and is not a matched before/after software
arrival benchmark. End-of-workload motion counters are 91 / 140 extensions,
6,751 / 34,713 cumulative added frames and largest individual extension
1,536 / 7,188 frames (32 / 149.75 ms). They include timeline rebasing and do not
measure current lag or complete physical latency. The idealized software
crossing bound above does not cover this instrument workload.

Original saved data (all files except the live status), capture hashes, exact
preference bytes and ownership/mode, launcher entry/manifest bytes and metadata,
brightness and ready/stopped state are restored and verified. Every installed
runtime file matches the package; the normal reopened process has zero
underruns. Sustained sound acceptance remains open. Next collect exact native
enqueue arguments/source clocks and trajectory state around a residual spike,
reproduce it without devices, and correct the cause before repeating the
continuous phase. Independent analog/reference listening, complete physical
touch-to-output measurements and extreme paired-rate deadlines remain separate
open gates. Items 1, 7 and 10 are partially complete.

## Analytic node joins and replayable backlog spikes — 2026-12-14

A bounded native diagnostic trace of the preceding `d9d1dcc` motion planner
records enqueue arguments, exact render-frame clocks and curve state in memory;
export happens after audio shutdown. Its delayed-gesture check matches normal
PCM, trajectory bytes and counters on both host and native ARM64. The physical
protocol workload completes with correctly paced producers (maximum gaps
16.725 / 15.590 ms), zero added output underruns and gap-free snapshot coverage.
This instrumented run has no traced held-rate violations; it does not reproduce
the preceding normal-runtime failure or establish normal-runtime acceptance.
The normal installed runtime, all saved data/capture hashes, exact preference
bytes, entry/manifest metadata, brightness and ready/stopped state are restored
and verified afterward.

The 149,172 complete trace records include 48,864 native motion submissions.
Replaying the first continuous gestures (25,625 / 23,239 commands) against the
production planner matches its position, velocity, remaining time and deadline
at every enqueue within 0.0001; worst position/velocity difference is
0 / 0.000000029803 source frames/rate, and remaining/deadline differences are
zero. These are command/state replay checks, not sensor or analog measurements.

A controlled 90-ms batch-delivery stall in the first 499 captured synthetic
commands retains every displacement, source interval, velocity hint and cell;
only arrival clocks and corresponding delivery ages change. It deterministically
produces 142 frames above the unchanged 3.5× rate bound, peaking at 3.777584×.
The trace isolates an onset after backlog coalescing/history reset: the previous
curve ends at a zero derivative, while its last sample still has a tiny opposite
average velocity. Treating that average as the next instantaneous tangent
bypasses the onset profile and recreates the cubic speed hump.

At a freshly completed curve node, the next span now uses the completed curve's
analytic endpoint derivative. Sample velocity and diagnostic travel remain
unchanged. Idle/waiting samples, free motion and resets clear this join state;
genuine opposing endpoint tangents retain their existing trajectory policy.
Late feasibility uses the same corrected start tangent. No new scheduling
reserve is introduced; timely deadlines remain unchanged, while late recovery
can choose different durations with the corrected derivative.

The controlled-stall replay falls to 3.299781× with zero over-limit frames on
native ARM64. A host sweep of both captured command streams, 16 stall phases
and seven delays from 12 to 120 ms passes all 224 cases; maximum rate is
3.427444×. Timing-mutated cases intentionally differ from their original
instrument-state samples; those differences are not reported as replay matches.
A smaller source-only required regression drives real coalescing with 13
submissions, then a reversal, in both directions. Its peak falls from
3.820126× to 3.138536×, retaining reverse travel, the exact final endpoint,
the original 6,528-frame deadline and zero added recovery time. Separate checks
keep each sample's actual displacement, carry a real negative endpoint tangent
into its successor, and clear old tangent state after an idle sample.

The complete pinned Debian 12 ARM64 build passes all 367 Python checks and all
required native/decoder/file-worker gates. The 40 controller-quality cases and
76 release cases retain their bounds (worst release PCM RMS 0.000008603).
All 72 required whole-gesture delivery cases pass with the real combined-view
geometry: maximum rate 3.416713× and PCM peak error 0.000016361. The reconstruction,
source-distance mapping, output-buffer choices and ordinary source timing policy
are unchanged. Physical normal-runtime whole-phase acceptance is checked
separately below; independent analog/reference listening, complete physical
touch-to-output measurements and extreme paired-rate deadlines remain open.

The normal installed candidate is
`9768b8d3c1047fbbeb7f7c04dfe64cd90f7f22b076ea9403fbd29d1d39f3b2a0`;
package SHA-256
`30d2a91d2c9ddfae8c9e0c12d6a320cdc7ea6e83791711b7fbdca06551d67c11`,
native library SHA-256
`6833c71327003df85006c2b3ce46b67cbddaace1bb2096510676550985844204`.
All 52 packaged files and exact source-lock provenance verify. The temporary
native tracer is absent from this normal-runtime test and installation.

The physical protocol workload adds zero output underruns across forward
playback, three-minute dual scratching and replacement during peer scratching.
Both producers complete, with maximum source gaps 16.151 / 18.742 ms inside
the unchanged 20-ms gate. Held replacement adoption is observed; all three
phases sample zero cache boundaries. All six selected four-second waveform
windows pass: dual-scratch peaks 3.211318× / 3.226859×, peer scratch during
replacement 3.205724×, and worst PCM peak error 0.000039453 across those windows.

**Both complete dual-phase streams pass the unchanged waveform/rate gates:**

| Deck | Covered output range, exclusive end | Frames / seconds | Maximum rate | PCM peak error |
| --- | --- | --- | --- | --- |
| 1 | 3,985,152..13,044,312 | 9,059,160 / 188.732500 | 3.370109× | 0.000039205 |
| 2 | 3,985,152..13,044,312 | 9,059,160 / 188.732500 | 3.406387× | 0.000037620 |

Each stream has 128 snapshots, with 15,054,840 / 15,053,008 overlap frames
compared byte for byte and no gaps. Their SHA-256 values are
`ea4020ae95029a5eb44f720b8ad6098a60bca442fe2a5a6c753eec683077822c`
and `291de1294c2992206b02e87062d03675d89f1b01fa5254b7fe97fe02220479f1`.
Every frame is checked, including 61,259 / 69,754 reduced-gain frames. Full-gain
positive/negative counts are 4,524,453 / 4,473,136 and 4,559,793 / 4,429,263.
PCM RMS errors are 0.000010875 / 0.000010800. There is no phase/gain fitting,
frame omission or increased rate/error threshold. This finite normal-runtime
pass supersedes the preceding whole-phase failures for this tested candidate
and workload; it does not establish general fidelity or physical touch timing.

Native render CPU means are 360.47 / 515.40 / 420.18 µs for the three phases;
cumulative maximum render CPU/wall is 1.626 / 1.647 ms and write gap 2.197 ms.
Minimum sampled UI rates are 54.44 / 8.38 / 38.43 fps under continuous diagnostic
writing. The dual phase records 46,694 touch messages: 4,530 above 20-ms software
arrival age, 25 above 50 ms, maximum 60.913 ms. Different input stalls and
continuous-capture load prevent treating these figures as a matched latency
improvement or a normal musical-session frame-rate benchmark.

End-of-workload motion counters are 21 / 27 extensions, 1,863 / 1,529 cumulative
added frames and largest individual extension 529 / 276 frames (11.021 / 5.750 ms).
They include timeline rebasing and do not measure current or complete physical
latency. Original saved data (except live status), capture hashes, exact
preference bytes and ownership/mode, launcher entry/manifest bytes and metadata,
brightness and ready/stopped state are restored and verified. Every installed
runtime file matches the package; the normal reopened process has zero
underruns. Independent analog/reference listening, complete physical touch-to-
output measurement, broader ordinary musical workflows and extreme paired-rate
deadlines remain open. Items 1, 7 and 10 remain partially complete.

The final source/provenance package is
`2aa8a10cb1cd1b159bd424bd6a52728cdbaee7152475be870f45102c2f7e490c`,
SHA-256 `0362188a0cc3a78ebcdd6be790eee5e3e525a49f4d7dc460a2af01fbbc7c4485`.
A test-comment clarification distinguishes genuine analytic tangents from
last-sample averages. Its complete pinned source build again passes all 367
Python checks and required native gates. Of the 52 manifest-listed files, all
51 runtime/license files, including native library
`6833c71327003df85006c2b3ce46b67cbddaace1bb2096510676550985844204`,
are byte-identical to the normal-runtime physical test above. Only
`build-provenance.json` differs, carrying the updated test-source checksum;
the bundle manifest/identity refresh accordingly. No additional physical stress
run is needed for this metadata-only change. The installed package's source
lock matches the final source tree.
A fresh controlled-stop backup and independently verified host copy precede
this final installation. All saved-data hashes (except live status), exact
preference/entry/manifest bytes and ownership/mode, brightness and installed
runtime hashes verify after reopening, ready/stopped with no contacts and
zero new-process output underruns.

## Cue recall seams during peer scratching — 2026-12-14

Status: cue seam correction implemented, validated within the declared DIGITAL
fixture and installed. Combined workflow/scratch acceptance remains partial
and fails the unchanged rate gate. No analog listening or physical touch
latency result is claimed.

The preceding normal runtime was tested on the physical GR-2 with two
channel-isolated 0.05-amplitude 1 kHz stereo FILE sources, DIGITAL, flat EQ,
full levels, centered BLEND and repeat ALL. Deck 1 received a paced generated
scratch gesture while Deck 2 received 32 ordinary PRESET recalls. These are
protocol-driven application actions on the instrument, bypassing touch/panel
sensors. Every output frame was retained through overlapping immutable
snapshots with exact output-frame ranges.

Before correction, both streams cover 435,360 frames (9.070 seconds). Deck 1
passes the continuous waveform/rate check, maximum 3.234848×. Deck 2 matches
its declared positions/gains (peak PCM error 0.0000323661), but 17 of 32 source
jumps exceed the fixture-specific 0.008 adjacent-sample seam bound; peak step
is 0.0469360352. Resetting incoming gain alone abruptly discards the outgoing
waveform. Output underruns and sampled cache boundaries remain zero, so those
counters alone miss the defect.

The correction precomputes 64 actual outgoing reconstruction samples before
changing a source/cache/bookmark and blends with incoming weight n/63. Repeated
unrendered jumps retain the original tail; a nested jump continues the current
blend. Storage is allocated at construction; emission adds no allocation or
output buffer. Materialization adds bounded per-jump reconstruction work. The
existing four-frame phase alignment plus 60-frame guard and immediate cue
position/transport remain. Crossfading precedes EQ and recording taps. No source
rate clamp, reduced filter support, noise or optional wear masks the seam.

The pinned Debian 12 ARM64 build passes all 369 Python checks and required
native/controller/decoder/file gates, including the 40 controller-quality cases,
72 whole-gesture delivery cases and 76 releases. The new required native test
covers all 2,304 old/new 1 kHz phase pairs at half scale: peak step 0.0712891
against 0.08, every-frame PCM error below 0.000015456. It also checks unchanged
cue/guard timing, unrendered coalescing, a recall during a fade, FILE adoption
with freed old cache, immutable nested source references and overwritten-history
rejection. Python checks reject missing/cyclic/malformed references and excess
outgoing rate; damaged PCM fails even inside a fade.

Diagnostic frames retain their 32-byte ABI. Their reserved word references
immutable outgoing source coordinates/velocities/gains, exported separately in
transitions.json. The reference predicts both branches from the known source,
never measured output PCM. Missing metadata fails instead of excluding samples.
This oracle applies to the declared same-profile DIGITAL fixture; arbitrary
material, different profiles and PHONO require separate references.

Normal candidate installation:

- Runtime `78421ab56d23f53efff66bba74f099ea1172bf03799859eba6d32bf1a84e38bc`.
- Package SHA-256 `6eb39cb89c0afc7479c381617c3f7cadc5999e6a81836f2455b89f3409cdb43a`.
- Native library SHA-256 `98111d3865d0cd2a66094d10170f7e8a1d8b857acba7a05ca0c1aec3bdfbd523`.
- All 52 package files verify and provenance matches the committed source lock.

The same 32-recall workload retains 438,536 frames per deck (9.136167 seconds),
output range 836,680..1,275,216. Nine windows per deck have 729,904 / 729,752
byte-identical overlapping frames, no gaps. Stream SHA-256 values are
`0b0dd3a1d5eb6d766dfefb73a8c547dff8d812df8f8c94d01dda468f524e03c1`
and `56887defe1693a54b599a141d26981e07b15e7f707108a53afeb99396341d18a`.
Every Deck 2 frame passes the source/gain reference, peak error 0.0000299218,
including 2,048 crossfade samples and all 32 head jumps. Peak adjacent step is
0.00662231445; none exceeds 0.008. No fades or gain-ramp frames are omitted.

Deck 1 does **not** pass the original 3.5× rate gate: maximum 3.88316298×,
156 excess-rate frames. Its every-frame waveform separately matches actual
source motion under the diagnostic 8× range, without phase/gain fitting. This
is not a relaxed acceptance pass. The paced producer's maximum interval is
13.154 ms; application arrival age reaches 40.573 ms. There are zero added
output underruns or sampled cache boundaries. Mean output CPU is 469.484 µs,
sampled maxima CPU/wall 1.257/1.277 ms, write gap 2.684 ms; minimum sampled UI
rate 33.11 fps. Counters do not close the remaining motion failure.

A subsequent instrumented application run retains a bounded native command
trace, keeping instrumentation outside project deliverables. Its 1,086 motion
commands reproduce all recorded positions, velocities, remaining durations and
deadlines with zero mismatches on both the preceding and current native source.
Both replays produce the identical 3.96412325× maximum and 409 excess-rate
frames. Source inspection shows timely refinements replacing an initial plateau
onset with the ordinary cubic path. Preserve that onset shape through refinement,
add a regression and repeat normal application-output validation next. This
comparison isolates an existing motion defect; it does not excuse either failed
workflow run or establish physical gesture fidelity.

Before each run, the stopped application, full saved data including recordings,
launcher entry/manifest and brightness were backed up, with an independently
transferred and checksum-verified host copy before driving input. After each
run, all original saved-data/capture hashes except live status, exact preference
and launcher bytes plus ownership/mode, brightness and installed runtime hashes
verify. The normal application reopens ready/stopped with no contacts and zero
new-process output underruns. Personal recordings and operational helpers are
excluded from source. Item 1 and P0 items 7/10 remain partially complete; complete
physical touch-to-output measurement, analog/reference listening, broader
ordinary musical workflows and extreme paired-rate deadlines remain open.

## Preserving refined onsets and known stops — 2026-12-14

The preceding cue-workload failure has two distinct motion causes. Timely
endpoint refinement replaced the first span's plateau onset with a whole-span
cubic. A queued stationary successor also left the preceding moving span on a
whole-span cubic stop, creating a second compensating hump even though the
zero endpoint derivative was already known. The correction retains compatible
piecewise C1 profiles through timely refinement and selects the existing
fixed-time finish when the queued raw/estimated positions are identical and
the fitted endpoint derivative is zero. Opposing tangents and rational monotone
curves retain their prior policy. Source travel, endpoint times, scheduling
reserve, filter support and output buffering remain unchanged; played velocity
is not capped.

The pinned native Debian 12 ARM64 build passes all 369 Python checks and the
complete required native/decoder/file/controller gates. New real-queue tests
cover both signs of a timely onset refinement (maximum 3.196447×) and known
stationary-successor gestures (maximum 3.455483×, including their onset prefix),
with exact endpoints/deadlines, current-state continuity and no added recovery
time. The existing 20,000 recovery curves, 64 fixed-time finishes, 64 projected
finishes, 64 onsets, 16 boundary-derivative checks, coalescing/analytic joins,
72 whole-gesture cases, 40 controller-quality cases and 76 releases still pass.
No bound or waveform gate was relaxed.

The retained 1,086-command trace replays on native ARM64 with maximum 3.38499451×
and zero frames above 3.5×, rather than 3.96412325× and 409 excess-rate frames.
All recorded remaining-time/deadline values are unchanged. Two intermediate
position/velocity states differ as intended from the changed onset profile
(maximum differences 89.663073 source frames / 0.638862×); subsequent states
converge, with zero final queued points or remaining duration. This is a
software replay of captured application commands, not physical sensor evidence.

Installed normal runtime:

- Identity `2fb91896d0d5a8044a098774b6ae0692e4260a2470a300021fb19f0edb46ac60`.
- Package SHA-256 `28b34bb22a7ac2e8636121bbdc41a1eb2c132e980e0d4b0820b5d2f145c0c84b`.
- Native library SHA-256 `49a4315ccd807ef0cfc16da2cd90059331f40c08cbf892a0412f45daa7459498`.
- All 52 package files verify; pinned provenance matches the source lock.

The normal physical GR-2 repeats the same 32-recall / peer-scratch workload.
Both complete streams now pass the original continuous PCM and 3.5× rate gates:
436,152 frames per deck (9.0865 seconds), output range 834,120..1,270,272.
Nine windows per deck have 725,832 / 720,808 byte-identical overlapping frames,
no gaps. Stream hashes are
`4a04ba75ece55ec4d27c89d109ee8afd99b77d823f664f1cd381811ee1619241`
and `a02a259b560e7ea376da6c453231ccc797034620bf5cb4566386b7daba04f6fe`.
Maximum rates are 3.40086770× / 1×; peak independent source/gain PCM errors
0.0000341072 / 0.0000299123. All 32 recalls and 2,048 fade samples are checked;
peak cue-deck step remains 0.00662231445, with zero 0.008 seam-bound failures.
Reduced-gain frames are included, without phase or amplitude fitting.

There are zero added output underruns and sampled cache boundaries. Mean output
CPU is 455.453 µs, sampled maximum CPU/wall 1.059/1.077 ms and write gap 2.137 ms;
minimum sampled UI rate is 32.42 fps. Producer maximum interval is 12.550 ms;
application arrival age reaches 30.443 ms. These are finite component/workload
measurements, not complete physical touch-to-output latency. Full saved data,
capture hashes, exact preferences and launcher entry/manifest metadata,
brightness, installed runtime hashes and normal ready/stopped state are
restored and verified after the test. The reopened process has zero underruns.

The follow-up normal-runtime workload uses two channel-isolated four-tone
profiles, 0.0125 per component, DIGITAL/flat EQ/centered BLEND, REAL MM tracking
and stacked monitors. Each deck's 8/12-second files share that deck's profile
and repeat ALL, permitting continuous source-reference checks across repeat
and replacement joins. The workflow includes forward playback, 180 seconds of
dual scratching, held Deck 2 replacement during continued Deck 1 scratching,
stopped adoption, then playback of the new file. The six selected four-second
windows all pass their original waveform/rate gates. Held adoption is observed;
Deck 1 stays held/playing, Deck 2 adopts one 576,000-frame file stopped.
Output underruns and sampled cache boundaries remain zero in all phases.

Complete dual-scratch phase coverage independently passes every frame:

| Deck | Output range | Frames / seconds | Exact overlapping frames | Peak rate | Peak PCM error |
| --- | --- | --- | --- | --- | --- |
| 1 | 1,555,672..10,632,520 | 9,076,848 / 189.101 | 15,073,728 | 3.388997× | 0.0000394838 |
| 2 | 1,555,672..10,632,576 | 9,076,904 / 189.102167 | 15,063,576 | 3.383113× | 0.0000375111 |

Each stream combines 129 immutable snapshots with no gaps. SHA-256 values are
`57fefa01327d6621602c1181c0493c42df0bff5a94c6391771d3ebe3a1b9ebb0`
and `dc68f17ea20f18b72d73b3068bab445d8f6c68c8f966702bae777bee66b13a39`.
Their common output-frame intersection has identical actual stereo PCM in both
deck diagnostics; an unedited accepted-output WAV is retained outside source.
All gain states and onset/held-stop frames are included; no phase/gain fitting
or rate-limit relaxation is used. Producer maximum intervals are 15.766 ms /
16.674 ms, within the 20-ms cadence gate. The source scheduler's missing/late
continuation policy remains unchanged.

Mean output CPU is 362.403 / 530.588 / 420.486 µs in forward/dual/replacement
phases; cumulative maximum CPU/wall is 1.630/1.649 ms and write gap 4.796 ms.
Minimum sampled dual-phase UI rate is 8.43 fps with continuous diagnostic
writing; sampled application arrival age reaches 97.327 ms under that load.
These are stress/component observations, not a matched normal-runtime latency
comparison or physical touch-to-output measurement.

The initial attempt to merge the replacement interval correctly refuses a
missing tail: its sampler had stopped after the dual phase. The intact dual
phase is analyzed separately above; the six selected windows do not establish
continuous replacement coverage. A targeted replacement repeat with the
sampler continuing through that interval supplies the separate transition
acceptance check below. Original saved data/capture hashes, exact preference
and launcher metadata, brightness, installed runtime hashes and normal
ready/stopped state are restored and verified after the first workload.

The targeted repeat keeps sampling through the end of held replacement. Both
complete streams cover 1,687,680 frames (35.16 seconds), range
1,616,384..3,304,064, including dual scratching, the held load, release/adoption
and stopped Deck 2 while Deck 1 continues. Each combines 26 snapshots, with
2,777,232 / 2,776,248 byte-identical overlapping frames and no gaps. All frames
pass the original continuous waveform and 3.5× rate gates:

| Deck | Peak rate | Peak PCM error | Source-transition frames |
| --- | --- | --- | --- |
| 1 | 3.425791× | 0.0000378861 | 0 |
| 2 | 3.384835× | 0.0000380791 | 64 |

Stream hashes are
`1d1712b1d11525d0bc5bcfefc8eb65c8cc354a2bc7fc77157fac64e506d86fad`
and `3ac8c0f102899c98b45284c9cef777f54970213a202d6cf109e4fc4815eb67b2`.
The immutable outgoing reference independently checks all 64 adoption-fade
samples. All 716,522 reduced-gain Deck 2 frames remain included; stopped silence
cannot replace the required positive/negative moving evidence. Both deck
snapshots agree on actual shared stereo PCM throughout their common range.
The six selected windows also pass. Held adoption is observed; the replacement
has one 576,000-frame file and Play off, while the peer remains held/playing.
All phases add zero output underruns or sampled cache boundaries and both
producers meet the 20-ms cadence gate. The original source/rate/error limits
are unchanged; the declared same-profile fixtures permit this transition oracle.

All original saved data/capture checksums except live status, exact preference
and launcher entry/manifest bytes and ownership/mode, brightness and the 52-file
runtime hashes verify after restoration. The normal application reopens
ready/stopped, without contacts and with zero new-process output underruns.
These are protocol-driven application/accepted-PCM checks on the physical
instrument, separate from manual panel/touch behavior and post-DAC output.
The earlier failed traces and missing-coverage attempt remain historical
evidence; neither is presented as an accepted complete workload.

The targeted repeat also exposes a separate timing problem: application
arrival age reaches 1,278.647 ms during the replacement phase, with 181 events
above 50 ms, despite producer gaps bounded to 14.341 / 15.380 ms. The recorded
input evidence retains that backlog. Waveform/rate agreement and zero underruns
do not make this responsive or establish timing acceptance. Loading versus
continuous-diagnostic/thread contention is not yet isolated. Next, trace Python
lock hold/wait times and thread work around adoption in a matched workload
with and without continuous diagnostic writes. No physical touch-sensor or
post-DAC latency is inferred from this application-age observation.

Items 1, 7 and 10 remain partially complete. Broader ordinary source/mixing
and material comparisons, independent analog/reference listening, complete
physical touch-to-output measurement and its load variation remain next. Extreme
paired-rate/output-worker limits remain documented behind core acceptance;
no measured physical latency or reference-turntable equivalence is inferred
from these finite waveform passes.

## Input-delay attribution and diagnostic-load comparison — 2026-12-14

Status: timing investigation progressed; the retained 1,278.647-ms replacement
spike remains unresolved. No application source or installed package changes
in this follow-up. All runs use the preceding 52-file runtime
`2fb91896d0d5a8044a098774b6ae0692e4260a2470a300021fb19f0edb46ac60`.
Temporary profiling hooks and generated traces remain outside source deliverables.

Two instrumented, protocol-driven physical GR-2 workloads repeat forward
playback, dual scratching and held file replacement. One includes continuous
and selected diagnostic captures; the other omits those writes, retaining the
same focus/navigation sequence and approximately corresponding waits. Both
include the same call/lock/GC timing hooks, so the second is an instrumented
no-capture comparison, not an uninstrumented normal-runtime latency result.
Neither reproduces the original long spike:

| Condition | Dual-phase arrival-age maximum | Replacement-phase maximum | Producer maximum gaps, Deck 1 / 2 |
| --- | --- | --- | --- |
| Profiling plus diagnostics | 82.760 ms | 53.689 ms | 16.334 / 13.034 ms |
| Profiling without captures | 54.192 ms | 25.833 ms | 16.505 / 16.545 ms |

Both add zero output underruns and sampled cache boundaries and observe stopped
held adoption with the peer still scratching. These finite component maxima
do not establish a causal diagnostic penalty or physical touch-to-output delay.
There are no recorded waits of 20 ms or more on the monitored Python audio,
source or input locks in these two runs. That does not rule out such a wait in
the earlier uninstrumented spike. Native adoption takes about 60–65 ms; one
metadata snapshot waits 51.739 ms. The background file-window/encoding calls
can take roughly a second while other threads continue; their duration alone
is not an input-freeze measurement.

A full generation-2 collection occurs on the rendering thread in each run:
41.907 ms wall / 34.511 ms thread CPU with diagnostics, and 37.409 / 35.293 ms
without. The diagnostic run retains a 42.615-ms gap between processed input
events around its collection and a following event age of 43.737 ms, with a
correctly paced producer. The observed collection starts while constructing a
line's ctypes points. This identifies a smaller allocation/collection latency
component, not the cause of the earlier 1.279-second gap. No GC suppression,
threshold change or rendering/source behavior change was introduced.

A lower-overhead follow-up retains GC, per-capture timing and input-gap evidence
without the broad call wrappers. Its maxima are 139.485 ms during dual
scratching and 24.538 ms during replacement, with producer maxima 16.894 /
14.475 ms. It adds zero output underruns or sampled cache boundaries. No recorded ordinary-input
handler exceeds 50 ms and no single active-phase processed-input gap
exceeds 100 ms; the larger arrival-age peak can include accumulated service
delay. It also does not reproduce or explain the retained long spike.

Diagnostic-harness attempts that failed before a completed workload are
excluded from timing conclusions. A native-watchdog attempt provides no
completed acceptance result; partial stacks do not resolve the original delay.
Saved application data, capture hashes, exact preference/launcher bytes and
metadata, brightness and all 52 installed hashes are restored and verified.
The supervised launcher and normal application reopen ready/stopped, with no
contacts and zero new-process output underruns. No runtime source build was
needed for this documentation-only record; the existing source lock and package
provenance still match.

Next: use an external, nonblocking sampler for the rare long gap, keeping
observation overhead and process lifetime explicit. Separately quantify
per-frame allocation and collection costs before choosing a remedy. Keep the
1,278.647-ms observation open until directly attributed and revalidated; do not
substitute the smaller profiled maxima or the earlier waveform passes for
complete timing acceptance. Physical sensor-to-analog-output measurement and
reference listening remain separate requirements.

## Scratch travel calibration audit — 2026-12-14

Status: item 6's autonomous numerical audit passes; physical ruler/finger
measurements and reference-turntable feel remain pending. Audio investigation
is paused at the owner's request. This audit introduces no application,
control-mapping or default changes and installs nothing on the instrument.

The reference is calibrated circle geometry and the controller's declared
source-coordinate units, not an observed turntable. The new
`tests/test_travel_calibration.py` generates screen strokes from millimetres
without calling the implementation's forward projection or `scratch_delta`
for its signed-stroke oracle. Its four tests cover 2,376 cases:

- 2,160 signed stroke/release cases: two independent X/Y calibration pairs,
  7/10/12-inch records, REAL MM/FIXED 100%/ANGLE, 5/25/100/200/400% zoom,
  35/60/90% radii, 33⅓/45 RPM, both directions and starts at 0/3.13 radians.
  Every generated controller stroke stays within the display. Summed drag
  travel agrees within 1e-7 source frames; signed release agrees within 1e-8
  source-rate units. ANGLE uses constant screen-polar speed as its oracle;
  the calibrated modes use constant world-angular speed.
- 108 equal-screen-arc cases require the declared zoom/radius scaling in
  REAL MM and FIXED 100%, within 1e-12 radians.
- 27 radial/cancellation cases require no source travel within 1e-8 frames
  and cancellation without a release throw.
- 81 routed contact cases exercise pan and zoom with a stationary held finger
  in Deck 1, Deck 2 and combined views. Captures remain held, total unintended
  travel stays within 1e-7 frames and final release speed within 1e-8.

The exact-coordinate checks supply no sensor rounding cell. They do not measure
physical contact distance, touch accuracy, estimator response, audio output,
latency, pressure, slip or reference-deck feel. No mapping defect was found
within this matrix; existing travel policies and preferences are preserved.
The full pinned native Debian 12 ARM64 build passes 373 Python tests and all
required native/controller/release/decoder/file/session gates. Build inputs
retain their pinned checksums. No physical workload or user-data edit was
performed for this audit.

[TRAVEL_CALIBRATION.md](../../TRAVEL_CALIBRATION.md) documents the mathematical
reference, repeatable command and pending physical procedure. A ruler and
actual finger movements can validate geometry without obtaining turntables;
reference-deck comparison remains a separate unverified requirement. README
links the reference. MODEL removes a stale description of a separate
physical-size page and the old DISPLAY travel-mode name; neither exists in the
current performance UI. The previously installed 52-file runtime remains
`2fb91896d0d5a8044a098774b6ae0692e4260a2470a300021fb19f0edb46ac60`.

## Physical travel markers and finger checks — 2026-12-14

Status: selected physical geometry checks pass; broader item 6 acceptance remains
partial. The owner operates the physical GR-2 with a millimetre ruler. Speakers
are disconnected; no listening, sound-quality or latency acceptance is claimed.
The installed runtime remains unchanged at the identity above. Temporary visual
guides draw over the existing record without intercepting touch; they are removed
when restoring the normal entry and saved setup.

The owner confirms the existing horizontal 50 mm and vertical 20 mm rulers.
Saved calibration is 154 × 86 mm; no adjustment is made. The owner additionally
measures and confirms the temporary crosshair centres: spindle to cyan 30 mm,
spindle to yellow 60 mm, and each vertical 10 mm up-stroke. These are owner ruler
observations; measurement uncertainty is not quantified.

With motors stopped and REAL MM at 100%, the owner performs up/back finger
strokes and reports both directions without a jump on 12-inch Deck 1, the valid
7-inch Deck 2 repeat, and 10-inch Deck 2. Two retained native-position traces
permit comparison with the declared mapping of the received touch coordinates:

| Record / deck | Reported-coordinate start radius / upward distance | Expected / native minimum displacement, source frames | Expected / native final displacement, source frames |
| --- | --- | --- | --- |
| 12-inch / 1 | 58.673 / 10.575 mm | −2464.771541 / −2463.035571 | −43.275911 / −43.830161 |
| 7-inch / 2, valid marked repeat | 32.484 / 9.679 mm | −4105.840940 / −4105.079961 | +363.652406 / +363.661952 |
| 10-inch / 2 | Visual confirmation only | No accepted numerical trace | No accepted numerical trace |

The 12-inch contact retains 47 events over 2.133292 seconds; the marked 7-inch
contact retains 77 events over 4.997646 seconds. Both settle at zero native
velocity and report zero output underruns. The reference uses the captured
touch endpoints, calibrated X/Y scales and the fixed spindle position; no
source-position or phase fit is used. It checks how received coordinates map
to native travel. Finger placement differs from nominal crosshair centres,
so these values do not independently establish touch-sensor accuracy or an
exact 2:1 physical stroke comparison. Finite reconstruction/profile endpoint
differences remain visible in the table rather than being fitted away.

During a separate actual stationary finger hold, protocol-driven utility zoom
changes 100% → 231.6367% → 100%. The owner confirms no spin or jump. The recorded
held interval spans 4.940497 seconds, with a sampled native source-position range
of exactly zero and zero output underruns. This combines physical contact and
programmed zoom; it is not manual encoder-direction/step acceptance.

Earlier 7-inch attempts are excluded: the LIVE head starts at the beginning of
available history. The owner notices only the downward return; the trace shows
an expected upward displacement of −6342.749 frames but a native minimum of zero.
Moving the head inside available history with Shift+Play, preserving the stopped
motor, allows the successful marked repeat. This is a test-setup precondition;
no mapping or boundary policy is changed. The calibration procedure now requires
available material on both sides before each stroke.

The final 10-inch recorder expires before an accepted hold/release capture.
Its result is the owner's explicit visual confirmation of both directions
without a jump; it supplies no quantitative native-travel result. No timeout or
boundary-limited attempt is counted as a numerical pass.

Before testing, all application data, existing capture files, normal launcher
entry/manifest and ownership/modes, plus brightness values, are backed up. An
independent host copy is verified by per-file hashes before gestures. Afterwards,
all saved-data hashes except live status, the exact file set, preferences,
entry/manifest bytes and ownership/modes, brightness and all 52 installed runtime
hashes verify. The temporary screenshot is removed where absent from the backup.
The normal app reopens ready/stopped with no contacts and zero new-process output
underruns. Operational guides and captured evidence remain outside source.

This documentation-only follow-up retains the preceding 373 Python and complete
pinned native-build passes; application/test source and source lock are unchanged.
The assessment section remains preserved once. Remaining work includes broader
physical mode/zoom/radius and both-deck coverage, DIRECT/STABILIZED estimation,
independent sensor accuracy and reference-deck feel. Audio investigation remains
paused; no end-to-end delay, post-DAC or listening conclusion follows from these
geometry observations.

## Unattended FILE freeze and USB driver identity — 2026-12-14

The owner reported unattended FILE playback freezing audio, drawing and controls,
possibly on the first track in MIX view. Operator track/source selection on
Deck 1 and occasional scratching occurred earlier; no causal connection is
established. Before reboot, ICMP and TCP connection establishment worked, but
SSH timed out before its authentication banner. After reboot, no previous-boot
journal or pstore record was available. The retained status reported 112,092,240
output frames (about 39 minutes), 32 output underruns and a 2.353-second maximum
frame interval. These values do not identify the cause of the final freeze.

All saved application files, captures and normal launcher metadata were backed
up and independently checksum-verified before testing. Installed runtime
`2fb91896d0d5a8044a098774b6ae0692e4260a2470a300021fb19f0edb46ac60`
matched its package. Two eight-round protocol-driven MIX-view track/source/
scratch sequences added zero output underruns. The second used a temporary
startup probe to materialize all 3,870,720,000 history bytes before audio began;
it did not fill histories with 42 minutes of measured input. A stale diagnostic
layout was rejected by an assertion before any buffer write; the successful
probe used offsets compiled from the matching current engine source.

With those histories resident, 64 alternating first/last-track seeks added zero
output underruns. Process RSS was 4,205,980 KiB initially and 4,206,420 KiB at the
last seek; anonymous RSS changed by the same 440 KiB. Cache refill subsequently
increased residency as expected. No sustained leak was observed in this finite
workload; other leaks and pressure from the pre-reboot RAM overlay remain
unexcluded. The overlay's former contents were lost on reboot. A separate
371.42-second continuous FILE window crossed from the first into the next
track without added output underruns. Across the entire second test process,
34,728,400 output frames were accepted with zero output underruns. Application
counters do not establish post-DAC fidelity or physical touch responsiveness.

A verified four-second USB-controller detach/rebind left FILE output and
status/drawing advancing, with zero output underruns. A host audio queue failed
to start immediately during reconnection; recreating it later resumed capture.
An earlier attempted detach wrote zero bytes to sysfs and did not detach; it is
excluded. During a later continuous explicitly selected host stream, USB capture
stalled at 4,684,368 cumulative application frames while host callbacks continued.
Three observations over six seconds showed ALSA RUNNING, zero available data,
and unchanged hardware/application pointers of 2,042,544. FILE output and drawing
continued. This reproduces a receive fault, not the owner's complete freeze.

Read-only boot-archive inspection found
`usr/lib/modules/6.6.78-v8-fastgoodix+/kernel/drivers/usb/dwc2/dwc2.ko`, SHA-256
`41cce51deb1873f9b1b4eaf6dbe85dd0b12dcf22fce7c1fb5c34fb653a005d05`.
The active module's source version is `567FA602C2C8FC44C206DD4`.
The root kernel-tree alternative decompresses to SHA-256
`070c46d5d1aa80971e350a5d0f572bfcb69f6b34f437e0d508c0289a4c1147ae`,
source version `C99DDD94C1847AF289D0EBD`. IDA MCP directly confirmed differing
endpoint-handler implementations; this is not proof of a sole causal mechanism
or vendor-stock provenance. Cutglass supplies no USB controller module.

Before the owner's new read-only restriction, a persistent selection attempt
removed the root-tree override after verification/backups and regenerated six
module-index files. Reboot still loaded the unchanged boot image's driver.
No kernel image, boot configuration or initramfs was edited. The root filesystem
was returned read-only after reboot. The owner then explicitly authorized a
one-time rollback of those earlier changes. The original module and all 13
saved module-index files matched the independent pre-task backup after rollback;
the created OS backup directory was removed. A second reboot and read-only
verification confirmed the same hashes, unchanged boot image, original active
boot-driver source version, and read-only root and boot mounts. This restoration
is complete; the prohibition on further writable OS remounts remains in force.
Application captures, exact saved preferences, entry/manifest, launcher config
and installed package were restored and checksum-verified. No production
application code, control mapping or audio default changed. Full-freeze cause,
unattended endurance and broader memory-leak exclusion remain unresolved.
The owner stopped root-cause investigation pending a reproduction report.
No per-app driver integration is requested or implemented.

## Shared color theme — 2026-12-14

PALETTE is now shared by both decks, regardless of View Link or focus. Older
independent saved themes normalize to the selected deck's valid palette, then
the other valid palette, otherwise SILVER. Distinct pressing artwork and vinyl
colors still derive from theme plus deck identity.

- Full native Debian 12 ARM64 source build passed with pinned decoder and
  source-lock verification, all 374 Python tests, native checks and the
  two-deck application/persistence pipeline.
- Physical GR-2, firmware 1.8.4: installed runtime
  `a8bb340dc63845d151b1a9cd676ee23caaa6a60300ed1ad0de5d0f2be9fcbc42`;
  all installed manifest hashes verified.
- Events sent through the launcher's input feed exercised 80 palette edits
  using Settings touch events and Operator turns across all ten themes, both
  focused decks and View Link off/on. Both deck labels always matched the
  shared palette with distinct deck suffixes. Nonvisual values, source,
  transport, geometry, cameras and black-vinyl state stayed unchanged during
  those edits. Zero output underruns were reported.
- A separate physical Settings frame capture, saving the shared theme and
  reopening passed. Initial diagnostic capture observation and launcher
  startup sequencing needed correction in external test helpers; the targeted
  capture/persistence checks were rerun successfully.
- Backed up application data, user storage and launcher entry/metadata before
  installation. Installer preserved their checksums. Restored test preferences
  and data afterward; original recording hashes also matched after reopening.
  The updated app is running through the launcher with output active and zero
  reported underruns. Stock filesystems were not remounted writable.

These are protocol-driven application checks on physical hardware. They do
not establish owner-operated physical touch/encoder acceptance, aesthetic
approval, audio fidelity or new latency claims. Appearance proposals remain
unimplemented pending owner selection.

## Refined theme family — 2026-12-14

Implemented startup-baked brushed SILVER, satin NOIR and matching dark-theme
finishes, shared lowercase sleeve typography and muted pressings. PAPER II is
a separate warm-ivory candidate; original PAPER remains unchanged.

- Full native Debian 12 ARM64 source build passed with the pinned decoder and
  source lock. All 375 Python tests and required native/application-pipeline
  checks passed. Candidate runtime identity:
  `5fc1672925d1727421d1401500ee8ba75cc57b9c5678971648c240b1ca498e06`.
- Native graphics checks preserve the legacy material path byte for byte,
  verify opaque new surfaces, retained lamp/screws, distinct cap treatment
  and shading. Existing spindle/atlas/fallback/geometry checks pass.
- Software-rendered complete before/after PAPER frames matched byte for byte
  (SHA-256 `6f6b8ba738c9185e6d11ff026df82b48232f60451e1355c87092789a7d1a2612`).
  Original PAPER label hashes and black/ruby materials have regression checks.
- Actual source renders were inspected for SILVER, NOIR and PAPER II and made
  available alongside before/after views of all eleven candidates. Existing
  Settings help, actual cached pressing previews, guide fit/contrast and
  shared-theme/persistence checks pass with the additional palette.

This is source/build/software-render validation. No physical installation or
validation of this refined family has occurred. PAPER II inclusion and final
appearance approval await the owner; existing physical audio/touch/latency
acceptance claims do not extend to this build.

## Retained originals and shared pitch faders — 2026-12-14

Restored the original themes except approved refined NOIR, removed PAPER II,
and applied a neutral metal thumb/recessed pitch track across all ten themes.

- Full native Debian 12 ARM64 build and required checks passed: 375 Python
  tests, native graphics/material bounds checks and application pipeline.
- Controlled software-render comparisons found no changed pixels outside
  x=416..435 / 928..947, y=320..379 in the combined 1024×600 frame for the nine
  original themes and approved NOIR. These are fader areas only.
- Installed physical runtime
  `482b53db83a4330cb6acde26a29a52a484b0d8f998b8a20afe4cfe29c1fe060f`;
  runtime manifest hashes verified. An initial update attempt detected held
  input and made no changes; installation used a subsequent idle interval.
- Launcher-feed checks on the physical GR-2 exercised all ten shared palettes,
  both faders' endpoints/centre at their saved ±10%/±8% ranges, unchanged
  focused deck and independent peer values. Physical frame capture passed;
  zero output underruns were reported.
- All application data, user storage and launcher entry/metadata were backed
  up. Installer preserved their checksums. Original data was restored after
  testing and recordings still matched their hashes after reopening.

No new art concepts are included in this installed runtime. Physical input
was protocol-driven; owner-operated touch and final aesthetics remain separate.

## Illustrated artwork and camera/monitor links — 2026-12-14

The six approved themes were added alongside the retained ten. RISOGRAPH now
uses independent 073/hand and 104/swallow/mountain chassis, with opaque controls
layered above uninterrupted print. ARCADE source cropping includes its complete
right border, with a coherent pixel perimeter/fasteners, pixel platter and
mint/coral decks. Smooth illustrated pressings and pixel materials are startup
caches shared across record sizes. Added GPU texture storage is 32,386,048 bytes;
there is no per-frame asset loading/generation or audio-engine modification.

FX was narrowed and renamed CAMERA LINK: zoom/pan only in the active camera
family. Presets, contact region, markers and BPM visibility stay independent.
MONITORS has three separate default-OFF links for layout/gain/window, independent
of FX. Scope style and opacity are global. Each waveform lane uses its own
gain/window and BPM visibility instead of the selected deck's settings.

- Full native Debian 12 ARM64 source build passed, including 385 Python tests,
  native graphics/material bounds, engine/decoder/controller cases and the
  actual two-deck application/persistence pipeline. A stale UI-label expectation
  in the application pipeline was updated before the final successful run.
- Software tests cover all combinations of the three monitor links with FX
  on/off and either source deck, touch and Operator editing, strict restored
  booleans, per-lane waveform parameters, global style/opacity, per-deck counters,
  camera-family boundaries and settings excluded from Camera Link. Existing
  Settings help/fit, contact ownership and source/audio tests also pass.
- All ten retained themes' complete controlled 1024×600 combined renders matched
  their previous frames byte for byte. New visual frames were inspected and
  compared against the approved concepts; final aesthetics await owner review.
- Physical runtime identity:
  `f85517b1074b7f8093a22809a3c6a9521d0bccd2caf376140f926e77d76c105a`.
  The installer preserved application data and launcher entry/metadata hashes.

Physical playback results and data-restoration checks follow after completion.

## Live A/B physical verification — 2026-12-14

Native Debian 12 ARM64 build passed all required checks: 389 Python tests,
native motion/PCM/release/mixer/graphics/decoder tests and the real two-deck
application pipeline. Installed runtime:
`1037a231fbbeccbade76fabf337904c67ea23c16f4b066b29469288fdb4765ca`.

Protocol-driven checks on the physical GR-2 verified the shared selector from
either deck, touch and explicit Operator directions, deferred adoption while
the other deck remained held, and the changed policy on its next grab. The
full settings roundtrip restored PREVIOUS on both native engines. Physical
fader position readback, saved mix preservation and pickup passed on reopening.

Matched two-deck SILVER playback with synthetic stereo FILE input measured:
CURRENT 59.9434 fps / 13.031 ms mean draw;
PREVIOUS 59.9442 fps / 13.052 ms mean draw.
There were zero output underruns in both modes. Initial single-deck checks
measured 50.36–52.22 fps across both policies, also with zero output underruns;
these use different scene geometry and are not compared to the combined-view
baseline. No motion scheduling constants, buffers or resampling were changed.
These finite playback/interaction checks do not measure end-to-end touch
latency or establish preferred sound, authentic articulation or manual feel.

All application data including recordings and launcher entry/metadata were
backed up before testing. Original session data was restored, with recording
hashes verified after reopening. The restored session defaults to CURRENT;
the new selector is available for the owner's live comparison. Pending artwork,
angular-only touch mapping and direct MAC guide changes were not installed.

## Reference-proportional graphics and control typography — 2026-12-14

Per-reference case meshes and independent deck bounds replace common rectangle
fitting. Chassis, labels, grooves and pitch-cap proportions follow checked
coordinates; display calibration is unchanged. Earlier native cap/active-overlay
revisions were rejected. Reference-style control assets restore the previous
RISOGRAPH paper design and correct FAD to FWD. Pressed faces reuse the same
font pixels and retain the same outer border/alpha. Both states occupy unused
chassis texels and use identical quad positions/filtering in the same batch.
No additional GPU texture or draw pass is introduced.

394 host Python tests passed. Native graphics checks passed, including prepared
control UVs, bounded vertex output, unchanged positions/colors/border geometry
for both states, and source-derived per-deck hit targets. Pixel checks verify
identical outer borders/alpha plus exact unchanged text-region RGB. Total
added texture bytes: 49,966,080. Native Debian validation and final physical
acceptance are tracked separately; no subjective fidelity or latency claim is
inferred from software rendering.

A fresh physical baseline on runtime 1037a231 measured approximately 59.94 fps
for SILVER and six illustrated themes, with zero output underruns. Intermediate
graphics were briefly installed for diagnostic checks, then rejected during
owner review. Their final playback/control matrix was not completed; they are
not an accepted result. The original runtime, session data and recordings were
restored, with recording hashes verified after reopening. The latest candidate
is a browser/source proposal awaiting appearance review and final physical tests.

The final native Debian 12 ARM64 source build passed 394 Python tests and all
required native graphics, motion, PCM, release, mixer, decoder and actual
application-pipeline checks. Candidate identity:
`bed9f4afc1eed3a177c97bd894337fa20b273e68ed1c6c542f7588b3fbda7994`.
This final shared-texture/font-consistent candidate is not installed. The owner
is reviewing its normal/pressed browser proposal; physical performance and
manual appearance acceptance remain pending. The scratch-engine source is
unchanged from the validated live-interpolation A/B build.

### Fixed text position in the pressed state

The final control refinement removes the face-text translation as well as
re-rasterization: letter pixels stay at the same position; only the inset
shadow changes. Outer border/alpha and shared-quad geometry stay fixed.
394 host and 394 native ARM64 Python checks passed after regenerating the
assets with the source-built helper. A controlled software-frame comparison
found byte-identical normal/pressed text-region RGB in twelve control closeups
(Deck 1 FWD and Deck 2 REV for all six themes). This is software pixel evidence,
not physical display or feel acceptance. Compiled native application/audio
code is unchanged from the preceding full validated source build.

Updated packaged candidate:
`f2b7f717b971a0d0252da9f094dab6c88cb3735cb2ebc6e72f6a3f851dfca95f`.
Prepared pixels/provenance and bundle verification passed. It remains
uninstalled for visual review; the unit retains the validated live A/B build.

## Experimental record-angle source checks — 2026-12-14

Additive opt-in RECORD ANGLE retains the three existing travel modes, defaults
and saved legacy flags. The opt-in is serialized outside the old geometry
dictionary, preserving compatibility with older geometry readers. New-mode
touch protection and visual feedback are gated by that flag; the audio engine,
release estimator, buffering, sources, mixer and interpolation policies are
unchanged. No physical deployment/testing was performed for this branch.

- 407 Python tests passed. New coverage checks ideal full-turn source requests
  and equal release estimates across single/combined views, 7/10/12-inch records,
  15/40/100% zoom and both directions, plus angular uncertainty, safe spindle
  crossings, hold exit hysteresis, coarse-cell support, source projection choice,
  lift from hold and independent passive-contact handoff.
- Tests verify all four choices via touch/Operator, unchanged factory and saved
  modes, preserved sound parameters while selecting the new mode, strict booleans,
  full session persistence and read-only, transient, opt-in visual feedback.
- 54 complete legacy gesture-command traces matched parent `efad4aa`
  byte for byte: three modes × three record sizes × three zooms × two
  directions, including stops, center crossings, wrap, cell metadata and release.
  This is source/controller command equivalence, not a physical audio recording.
- The full source suite includes existing settings help/layout, capture ownership,
  artwork/cache, persistence and packaging tests. New packing validation prevents
  omission of the record-angle integration module while leaving older controller
  bundles compatible.

Hardware feel, performance and latency remain unverified. The next acceptance
step requires the pinned native ARM64 build and instrument testing with backed-up
owner data. No claim of superiority or turntable equivalence follows from these
software results.

## Integrated record angle and reference graphics — 2026-12-14

Implemented the additive RECORD ANGLE change from 4334aa1 while discarding the
pending global angular override. REAL MM, ANGLE and FIXED 100% retain their
transfer laws, defaults and persistence. No audio-engine/interpolation policy
was changed. The new flag is per deck and serialized outside the legacy
geometry dictionary. Controls, contextual guide and explicit Settings help
cover all four choices.

The final runtime is `b6e088ae5343927c78f4a942126ad7bed06f1f88e2a5ce1efb68f31d803ea371`.
The complete pinned native Debian 12 ARM64 source build passed: 409 Python
tests, all required C checks, input ABI, controller/audio, queue delivery,
signed-rate/release probes, decoder capabilities and actual file/session
pipelines. New native tests check angle-dependent UVs, fixed illumination
colors and unchanged geometry for all three record sizes/four lighting slots,
spindle preservation, buffer bounds and static fallback channel multiplication.
An independent comparison reproduced 54 legacy complete gesture-command
traces byte for byte against the unchanged parent. These are software results.

The approved reference PNGs are unchanged. RISOGRAPH/ORBITAL surface detail
rotates under fixed cached vertex colors in one surface batch. All preparation
runs in the builder or before audio starts. The GPU texture total remains
49,966,080 bytes; the native lighting vertex cache is 2,211,840 bytes. The
static reference path remains for software renderers. BAUHAUS preserves its
original grid outside the pressing and reconstructs only concealed grid spans.

A physical investigation also found missing caps on BAUHAUS A/B and RISOGRAPH
A. Their computed chassis UVs reached about -6e-17. The instrument's SDL API
rejected these values with an out-of-bounds UV error; clamping accepted them.
The source now clamps only UVs to [0,1] and tests the three actual reference
bounds with strict limits. Final physical captures confirm the original cap
artwork is visible again without changing its geometry or adding a draw call.

Physical instrument checks used the launcher's input feed and synthetic file
fixtures. They exercised all four travel choices per deck via touch and
Operator, five injected contacts and independent release, CURRENT/PREVIOUS
held-stroke deferral/next-grab adoption, and saved RECORD ANGLE/PREVIOUS after
closing and reopening. The injected contact test validates application routing
on the instrument; it is not a new five-finger touchscreen acceptance test.
Prior same-task checks exercised both decks' FWD/REV and pitch endpoints,
focus retention and MAC/SETTINGS entry in all six illustrated themes. Final
rendering was rechecked after the UV fix.

For both RISOGRAPH and ORBITAL, final framebuffer captures covered both records
at four phases separated by measured quarter turns (0.25 revolution each).
Surface detail/labels rotated while the broad reflections remained fixed in
scene space. BAUHAUS framebuffer inspection confirmed continuous exterior grid
lines and visible FWD/REV caps. This is framebuffer/source comparison, not owner
visual acceptance or a physical camera measurement of panel color.

Matched performance checks used two playing synthetic FILE decks, combined
view, settled background workers, a five-second theme settling interval and
approximately eight seconds of status samples per theme. The same fixture and
reset sequence was used before and after the change. Every measured output
underrun counter remained zero. Draw costs include the fixed-light mesh:

| Theme | Baseline draw ms | Final draw ms | Final fps | Worst sampled p95 frame ms |
| --- | ---: | ---: | ---: | ---: |
| SILVER | 13.64 | 13.96 | 59.94 | 17.36 |
| BAUHAUS | 11.68 | 11.80 | 59.94 | 16.80 |
| RISOGRAPH | 11.65 | 13.33 | 59.94 | 16.99 |
| ORBITAL | 11.64 | 13.31 | 59.94 | 16.90 |
| SILVER (end) | 13.84 | 14.03 | 59.94 | 17.59 |

These short samples do not establish endurance, arbitrary-load headroom, audio
fidelity, scratch authenticity or end-to-end latency. The interpolation A/B
check separately confirmed native active/pending state and unchanged held
ownership; no listening preference is claimed.

Before testing, the stopped application's complete data and userdata trees,
normal entry/metadata and install marker were archived and independently
verified. After tests, all original files and modes were restored and checked
against the backup before reopening. Both existing WAVs decoded completely
with the bundled source-built decoder and retained their SHA-256 checksums
after reopening. All saved preferences match after allowing the added false
RECORD ANGLE flag. Diagnostic launch changes were removed, the normal launcher
entry was restored exactly, and the final tested runtime was reopened normally.
The stock OS remained read-only throughout.

Owner-operated visual/touch/scratch/listening acceptance remains pending.
Every travel mode and both interpolation choices are retained for that review.

## Dynamic marker, combined grip and artwork — 2026-12-14

The source adds a global, saved DISPLAY / DYNAMIC MARKER setting (default ON)
for every travel choice and deck view. SCRATCH TRAVEL replaces the old label;
it remains per deck. SETTINGS/MAC output independently follows Settings/guide
visibility. Multiple touches on one record fit one rigid angular trajectory
with radius-squared weights, independent anchors, unchanged source timestamps
and no travel on joining/leaving. This fits contact positions; no pressure or
real-finger friction measurement is implied. All four modes, existing defaults,
saved selections and the CURRENT/PREVIOUS next-logical-grab latch remain.

RISOGRAPH preserves visible reference chassis pixels around the hand and
adjacent print, eliminating exposed replacement-fill fragments. The pixel
regression samples over 1,000 positions independently from the reference.
Pressed FWD/REV caps gain inset relief on all 24 illustrated caps. Their alpha,
outer six-pixel borders and central print are byte-identical to normal caps;
normal cap assets and reference PNGs are unchanged. Only the two RISOGRAPH
chassis caches change for the hand fix. Moving reflections and BAUHAUS line
repairs from the earlier integration remain included.

427 Python tests pass on the host and in the pinned native Debian 12 ARM64
build. The full required native/controller/audio/decoder/file/session checks
pass. The added native probe compares 32 multi-contact and moving-handoff
cases against a single coherent trajectory, covering both signs, tracking
on/off and both interpolation policies: maximum position difference
2.32830644e-10 source frames and PCM difference 0 LSB. Separately, 54 complete
legacy single-finger command traces remain byte-identical to abedb10. Cases
cover 2–5 coherent fingers, opposing motion, stationary resistance, radial
motion, source-frame grouping, fragmented reports, membership ordering,
center holds, cancellation, input loss, camera changes and modal transitions.

Reports sharing a source timestamp publish one aggregate endpoint/interval;
complete reports publish immediately. Incomplete/fragmented reports have a
bounded 2 ms collection grace, separately from reconstruction. Individual
contact fits are skipped only while the combined grip owns the published
trajectory. Guide spokes share one opaque polyline; this changes neither
coordinates nor touch/audio calculations.

The verified runtime is
`e2c73298ff49167003f2a7863697648dee5a0830d709d6641d1f7a6096bbb03c`.
Its embedded source lock matches the committed application/test/tool inputs.
This supersedes earlier installation identities in this document.

On the physical GR-2, protocol-driven launcher-feed checks on this exact
runtime passed all four travel choices × three views (12 cases): five contacts
on either single deck and 2+3 across the combined view. Measured source
endpoints agreed with the chosen weighted travel law within 0.01 source frame.
Independent cancellation retained the remaining fingers. A one→five→one
moving handoff, releasing the original finger and continuing at another angle,
had source-displacement error 7.275957614183426e-12 frames. Hiding/re-enabling
the global marker while the other deck remained held left its source unchanged.
Framebuffer inspection covered guide points/spokes, the preserved hand print,
and FWD/REV pressed states on both decks. The application's actual last
emitted panel LED commands showed SETTINGS true/MAC false in Settings and
MAC true/SETTINGS false for the guide; this is not optical diode verification.

The shared interpolation switch stayed pending through the original finger's
lift while another finger remained held, then adopted PREVIOUS on the next
logical grab. CURRENT was restored for the fixture afterward. Output underruns
remained zero throughout these protocol checks. They exercise application
routing on real hardware; they do not replace owner-operated five-finger
sensor, force, feel, listening or end-to-end latency acceptance.

Finite performance measurements used the physical instrument, RISOGRAPH,
combined view, two synthetic FILE decks and a generator pinned away from the
application's reserved processing core. Normal settled playback on the final
runtime measured 59.9437 fps, 13.4145 ms mean draw, 16.9678 ms worst sampled
p95 frame and 20.1088 ms maximum frame over ten status samples. Output
underruns were 0 at both ends.

The dense stress case held 2+3 moving contacts, RECORD ANGLE, marker ON,
125 complete source reports/second, and sampled the last eight seconds of a
12-second run. Matched initial implementation: 42.5017 fps / 20.1966 ms draw;
skipping unused individual fits: 44.7767 fps / 19.0689 ms; final drawing batch:
44.6519 fps / 19.1901 ms, worst sampled p95 25.3980 ms and maximum frame
58.2401 ms over eight status samples. Every run had zero output underruns.
The final batching did not materially improve this stress workload; the dense
five-contact frame-rate limit remains open. These are short application-feed
stress measurements, not sensor-rate characterization, manual responsiveness,
audio fidelity, latency or endurance acceptance.

Global DYNAMIC MARKER OFF persisted across orderly shutdown and ordinary
launcher reopening on the final runtime, with both decks restored OFF.

Before these tests, the quiescent complete data/userdata trees, normal launcher
entry/metadata and install marker were freshly archived and all five original
data files independently verified. After testing, the original archive was
restored and every recorded file byte/mode checked before launch. Both original
capture WAVs decoded completely with the bundled decoder and retained their
SHA-256 checksums after ordinary reopening. Settled preferences match the
backup, allowing only the newly added default-ON scratch_guide setting; the
original per-deck travel flags and CURRENT/PREVIOUS choices were preserved.
The normal launcher entry/metadata match the backup. The tested final runtime
is reopened with the owner's BAUHAUS palette and original data. The stock OS
remained read-only. Diagnostic helpers/captures and synthetic fixture data are
excluded from the source commit/export.

Owner-operated visual, sensor/touch, scratch/listening and comparative mode
acceptance remain pending. No mode or interpolation option is removed.

## Explicit settings areas and vinyl setup copying — 2026-12-14

Settings now has pure GLOBAL and explicit DECK 1/DECK 2 category groups.
Headers, category hit regions, Operator navigation, help and cards use the
same page/scope definitions. Globals never appear among the six per-deck
VINYL setup parameters. VINYL TRIM/CUT move to each deck's MIXER, with help
explaining that CUT multiplies TRIM, 0% mutes the vinyl signal and 100% adds
no attenuation while motor/capture continue.

COPY VINYL SETUP freezes pickup, tracking, mass, slipmat, all three travel
flags and pitch range plus the recipient when opening its review. It defaults
to Cancel. Apply requires recipient record/rim/pad/pitch captures released;
otherwise it keeps the review open, without scheduling a deferred transfer.
Range changes rescale only that deck's pitch to preserve its fader fraction.
No capture, source, seek, transport, mixer, camera or interpolation command
belongs to the copy. Selecting another deck, changing view, cancelling or
losing input discards the review. Native audio/mechanics code is unchanged.

One registry supplies global routing, labels and persistence; one canonical
snapshot projects to the controller/native interfaces. Schema 3 stores globals
once, including physical calibration, while six VINYL choices and performance
state remain per deck. Hydration ignores stale duplicate global fields in deck
records and uses existing validated readers. A legacy conflicting interface
profile cannot save until its explicit review is resolved. Before conversion,
the original complete preferences are written through a flushed temporary
file to a content-identified backup in app data. A backup failure retains the
review and original settings. Factory defaults and all four modes are retained.

437 Python tests pass on the host and in the pinned native Debian 12 ARM64
build. The full required native/controller/audio/decoder/file/session checks
pass. New checks cover pure-scope category placement, header targeting,
independent deck setup persistence, malformed/global duplicate input,
bidirectional copies in all four modes, frozen review, default Cancel,
recipient hold blocking, cancellation/input loss/deck switch, original-file
preservation before migration, backup failure, and legacy interpolation/native
projection consistency. Existing navigation, help, persistence and source/deck
integration tests were updated for the deliberate category/scope changes.

The native multi-contact regression retains 32 comparisons over both signs,
trackers and interpolation policies: maximum position difference
2.32830644e-10 frames, PCM difference 0 LSB. No new interpolation, resampler,
mechanics or capture behavior is introduced by this settings work.

The tested package identity is
`4306b1ec33a55c90290ea2f199ae6a34e0b946dc02bd36a5ca69d7865a3fcd5b`.
All 158 runtime files verify, and its embedded source lock matches the tested
application/test/tool inputs exactly.

Physical GR-2 checks used synthetic file fixtures with deliberately different
pickup, tracking, mass, slipmat, travel flags, pitch range and mixer values.
The first-upgrade review listed only the conflicting encoder-overlay setting;
the preferences file stayed byte-identical while awaiting a choice. Explicit
selection created the original-preferences backup, converted globals once and
preserved every independent VINYL value. Touch/header navigation exercised
both deck areas and the global DISPLAY/WORKFLOW areas. Each deck independently
cycled all four travel choices and tracking without changing its peer.

The native application copied in both directions. The review defaulted to
Cancel, refused to apply while the recipient record was held, preserved its
source position during that refusal, then applied the frozen setup after an
explicit retry following release. Source routing, mixer gain/cut/EQ and shared
interpolation stayed unchanged. SETTINGS cancelled a later review. Operator
navigation stayed within the selected area's category list without changing
setup values. All sampled output-underrun counters remained zero.

An orderly close and ordinary launcher reopen retained deliberately distinct
ANGLE/RECORD ANGLE and DIRECT/STABILIZED configurations, all other compared
setup fields, and the shared overlay-OFF preference. Schema 3 stored globals
once and showed no repeated upgrade review. These integration/restart checks
used 2e7c85f; final 4306b1e changes only the palette preview-label placement,
copy-card hint and Settings guide explanation. The final package repeated the
complete build checks and was reinstalled/reopened. Final instrument checks
covered both deck/global navigation, copy-review cancellation, unchanged
configurations, SETTINGS true/MAC false output commands, and framebuffer
inspection confirming the palette badge/preview labels no longer overlap.
These are protocol-driven application/command checks, not owner-operated touch,
optical LED verification, listening or manual feel acceptance.

Settled physical RISOGRAPH playback on the final package used combined view,
two synthetic FILE decks and encoder overlay OFF. Ten status samples measured
59.9431 fps, 12.8645 ms mean draw, 17.0645 ms worst sampled p95 frame and
20.3717 ms maximum frame, with output underruns 0 at both ends. The preceding
scope build with overlay ON measured 59.9427 fps / 13.5914 ms draw, also with
zero underruns; the visibility differs, so no performance-improvement claim is
made. This finite playback check does not replace endurance, latency or the
previously recorded dense five-contact stress limit.

Before physical tests, the stopped application's complete data/userdata,
normal launcher entry/metadata and install marker were freshly archived.
All five original data files were independently checksum-verified in both the
instrument backup and local backup. After tests, the complete original archive
was restored and file bytes/modes plus launcher entry/metadata verified before
launch. Both capture WAVs decoded completely with the bundled decoder and
retained their SHA-256 checksums after reopening. The owner's preferences
remain byte-identical after reopening: the single conflicting ENCODER OVERLAY
OFF/ON choice is intentionally awaiting the owner's first-upgrade review.
Per-deck pickup, tracking, mass, slipmat, pitch range and all saved travel flags
were independently checked against the original. No vinyl choice/default was
migrated or globalized. The final runtime is ready on that review screen.
The stock OS remained read-only; operational helpers, fixtures, logs and user
data are excluded from source commits and exports.

## Scratch response and zoom compensation — 2026-12-14

Implemented separate per-deck scratch response and zoom compensation settings.
Existing FIXED 100%, REAL MM, ANGLE and RECORD ANGLE behavior is preserved as
STANDARD/ON, STANDARD/OFF, LEGACY ANGLE/OFF and SPINDLE GUARD/OFF respectively.
The factory remains STANDARD/ON. New combinations retain independent tracking,
interpolation and audio buffering. Configuration copying reviews seven choices.

Software checks: prepared artwork using the documented source tool, then ran
`CUTGLASS_THEME_ART_PATH=/tmp/cutglass-scratch-art python3 -m unittest discover -s tests`:
446 passed. The nine new checks cover same-screen-arc compensation, full turns,
radius dependence, legacy restoration, guard/compensation round trips and copying,
uncertainty scaling, capture beyond the rim/other deck area, outside-down rejection,
read-only arc feedback, and hint visibility/lifetime. Existing help fit, control
guide, multi-contact, camera and independent-deck tests also passed.

The current native source compiled on the host for application rendering.
Synthetic-state screenshots exercise the real Settings/help/performance renderer.
These are layout checks only. The physical instrument and installed runtime were
not accessed or changed; no owner scratch/listening, touch, hardware performance,
latency or fidelity acceptance is established by this task. A pinned Debian ARM64
build and authorized physical checks remain required before deployment.

## Physical installation, fast FILE scratches and boundary fix — 2026-12-14

The complete pinned native Debian 12 ARM64 source build passed, including 446
Python tests, native audio/controller/resampler/decoder/session checks, coherent
multi-contact PCM checks and the new `file_scratch_boundary` regression. The
verified installer installed final runtime
`098248534495651dca82e3881add3e43dedabe72e54c31ef2dcc4ce7b9e1e87b`
on the physical GR-2. The preceding scratch-settings runtime `7bcff84d…` was
used to reproduce the boundary failure and is superseded.

### Input, persistence and preservation

Tests sent timestamped events through the physical launcher's application input
feed. These are protocol-driven application tests, not owner-operated sensor,
feel or listening acceptance. All six response/compensation combinations were
selected independently on each deck without altering its peer. Twelve main
STANDARD/SPINDLE GUARD × compensation OFF/ON × single/combined view cases
passed with five contacts, partial cancellation, original deck ownership,
full-turn laws, radius dependence, center crossing protection and continued
captures beyond the rim/divider. Equal calibrated screen arcs were checked
across two zooms. Maximum interior source-displacement error was
0.000000191413 frames. Reopening preserved distinct per-deck choices. Operator
clockwise/counterclockwise compensation editing, the seven-value copy review
with Cancel selected, and simultaneous five-contact signed two-deck movement
also passed (maximum displacement error 0.000000155311 frames). Output underruns
remained zero.

Application data, normal entry and metadata were backed up before each physical
test round. Every original data file/mode was verified before reopening;
both original recording WAVs decoded successfully and retained their checksums
after reopening. Saved settings were equal to the checkpoint after accounting
only for the optional null compensation field. Independent vinyl choices,
playlists, mixer and shared brightness were preserved. Temporary test settings,
including lower trim, were restored. The launcher remained running and no stock
OS filesystem was remounted or modified. No personal audio is part of the source
or distributed test fixtures.

### Frame and audio timing limits

Matched restarts of the preceding and scratch-settings builds with the same
two-deck synthetic FILE workload measured 44.774 versus 45.369 fps, mean drawing
20.136 versus 19.831 ms, and zero output underruns in both runs. These are finite
workload observations, not an overall 60-fps or latency claim. An earlier 59.915-fps
sample was not a matched-restart comparison and is excluded from that comparison.
The final boundary fix changes only held FILE curve projection; its eight
physical rapid-jump runs also added zero output underruns. End-to-end touch,
DAC, dense-stress and perceived scratch latency remain unaccepted.

### Fast FLAC reproduction and the boundary regression

The first test round retained 41 four-second PCM/motion diagnostic windows:

| Workload | Windows | Finding |
| --- | ---: | --- |
| 4/8/12 Hz back-and-forth, both compensation/interpolation choices; abrupt 12 Hz reversals; DIGITAL controls | 18 | No underruns or clipping. Normal interior source steps were consistent. |
| 15/75/150-second sections, immediate cue recalls and return-to-start scratches | 10 | Louder sections exposed PHONO limiting; start/transition windows include legitimate stationary or unavailable-content periods. |
| Louder-section PHONO 4/8 Hz, DIGITAL controls and temporary lower trim | 5 | Limiting depended on pickup/speed/headroom, independently of source continuity. |
| Immediate scratches after jumps among three FLACs, including rapid three-request bursts, compensation OFF/ON | 8 | Six motion windows failed continuity at the file edge; five exceeded 64× despite bounded input. |

Each generated stroke lasted about 5.8 seconds at nominal 125 reports/second,
with an 8 mm calibrated tangential excursion amplitude. Source report gaps
in the initial 18 runs were below 15 ms. These are generated gestures through
the device feed, not measured finger motion. The initial counter-only checks
showed zero underruns/clipping, but sample-level inspection found false speeds
up to 4,379.068× while the head remained at zero. Thus clean underrun counters
alone did not establish clean scratching.

The held interpolation curve could extend beyond FILE content. Its position
was clamped when integrated, but the next sample's speed was calculated from
the unclipped curve point against that clamped position. This accumulated
fictitious speed and could trigger the existing out-of-range muting path.
`engine.c` now projects a held curved FILE point into `[0, record_last]` before
calculating its speed. It changes neither the chosen interpolation policy nor
interior curves, durations, input mapping or buffering.

The new native regression covers 36 boundary curves across both interpolation
choices, three lengths and three speeds, plus inward response and a genuine
interior reversal. The unmodified engine's report-only run produced a 2,880×
false rate and 2,880-frame position/rate inconsistency. The fixed run has zero
for both, and retains the 384-frame interior reversal.

After installing the fix, all eight targeted physical jump/burst captures
passed sample-level position/rate consistency: maximum discrepancy
0.000000476837 frame, zero inconsistent steps, maximum observed rate 14.006534×,
zero output underruns and zero clipping. Explicit source-transition markers
remain the only allowed coordinate jumps. These onset windows include time
before the fresh grab and file-edge holds, so their silent/stationary periods
are not all classified as dropouts. The regression and the repeated failing
workload establish the specific boundary correction, not universal sound quality.

### Separate PHONO headroom result

For the same music and recorded source coordinates/rates, an offline evaluation
of the unchanged PHONO model predicts peaks 1.341740 and 1.315400 at the louder
75/150-second uncompensated 12 Hz sections with vinyl trim 0.8. The output guard
caps those peaks around 0.998993, with time-varying attenuation; at 75 seconds,
5 ms window gain estimates range approximately 0.762–0.950. This is measured
limiter modulation, a concrete distortion lead distinct from the fixed edge
failure. The 8 Hz louder-section PHONO run also limited; its 4 Hz control did not.

With compensation ON, predicted peaks were 0.692533/0.738556 and the recorded
output agreed with the PHONO model to approximately 0.00000882 RMS. A temporary
trim-0.1 diagnostic also avoided limiting and agreed to the same PCM tolerance.
DIGITAL controls at the opening and louder section agreed with independently
decoded source plus the existing resampler to about 0.00001529 peak error
(approximately half a signed-16-bit sample step); raw-source tags agreed within
0.000000015. Reusing the existing resampler/PHONO model tests pipeline consistency,
not independent validation of those models or their authenticity.

PHONO headroom/design remains a separate review; the subsequent owner listening
confirmation is recorded below. No automatic
normalization, pickup/filter change, gain-default migration or interpolation
substitution was made to hide the finding. Captured PCM is accepted-output
instrumentation, not a post-DAC recording, and personal captures stay outside
source and deliverables.

### Owner-operated confirmation after restoration

With the final build and the restored setup, the owner repeated fast FILE
scratching and reported **“sounds consistently good.”** One actual gesture
window was captured without injecting control/touch events. It contained 27
received touch events, peak source rate 6.420493×, zero inconsistent source steps,
maximum step discrepancy 0.000000238419 frame, no output underruns or clipping,
and observable limiter engagement (accepted mixed-output peak 0.998993).
The owner selected Deck 1, moved the physical crossfader to it and played FILE;
subsequent intentional user control/settings changes were retained.

This records the owner's audible acceptance of the repeated fast-scratch case.
It does not establish a reference-turntable match, universal extreme-rate
headroom, complete multitouch sensor acceptance or end-to-end latency. The
separate PHONO limiting measurements remain documented; they were not treated
as proof that all limiter engagement is an audible defect. No further DSP or
saved-default change was made after this confirmation.

## Global camera, FILE queues and control reorganisation — 2026-12-14

The installed runtime is
`be517391eb7ded5cfaf953340ec51a126e44caa40bd8a7e03aaa45029304ea57`.
The complete pinned Debian 12 ARM64 build passes, including 456 Python checks,
the native DSP/motion/session suites, decoded file-worker checks and packaging.
The source lock is verified. New regressions cover dynamic Camera ownership,
both view families, 100% caps/restoration, global FILE policy migration with
track-identity remapping, independent EQ persistence, MOD/ENV/guide shortcuts,
five-row track feedback, cancellation/timeout and expired/hidden confirmations.
Restarting during initial file preparation retains the remembered current track,
cursor and queue. Retired interpolation requests cannot revive PREVIOUS; CURRENT
is the sole path. Native compatibility status fields remain reserved at zero.

The native FILE queue regression checks the first eligible sample at a track
boundary, prepared-cache ownership exchange, epoch rejection, late-preparation
hold, and deferral while stopped, held or reverse-moving. Replaced/cancelled
stages are returned for off-thread disposal. The decoded worker regression
covers replacement, LOAD NOW cancellation, SINGLE timeline handoff and a browsing
cursor independent of the queued destination. The audio callback does no file
decoding, allocation or disposal for queue adoption.

Protocol-driven checks on the physical GR-2 passed on the final runtime:

- ENV pitch reset and Shift+ENV 33/45 with Shift released before ENV; MOD's
  active LED and pending compensation retained throughout a held grip.
- RIGHT5 shared opacity and Shift+RIGHT4 fine zoom; Shift+MIX opens/closes the
  inspection guide without changing view/focus; MAC opens/closes the browser.
- Global Camera: explicit Deck 2 SINGLE editing without altering Deck 1,
  separate TWO DECKS pan, linking both saved families, shared 100% zoom without
  changing single framing, then unlinked paired controls. Actual display
  captures fit the complete 1024×600 screen with readable cards and ownership.
- Global repeat/order adoption on both workers, independent two-deck queued
  handoffs, and queue confirmation preserving a held record.
- Preset/idle cancellation without loading, all eight EQ encoders' fine travel
  at half their normal travel, and shared ISOLATOR selection.
- Reopening restored the two playlists, current tracks [2,1], separate cursors
  [0,1], pending queues [1,none], per-deck EQ positions and global type, stopped.
  Playing the restored queue then changed Deck 1's current track to 1 while its
  browsing cursor remained 0. Output underruns and clipping stayed zero.

One 240-frame performance window during these workflows measured 59.695 fps,
17.185 ms p95 and 22.786 ms maximum frame interval. This is a sampled workload,
not a universal frame-rate or latency guarantee.

Seven sustained 12 Hz FILE bursts used three existing FLACs, PHONO/DIGITAL,
compensation on/off and rapid confirmed track replacements. Each captured
192,000 diagnostic frames: 1,344,000 total. Peak observed speed was 13.8543×;
all captures had zero inconsistent source steps, non-finite position/rate,
output underruns, clipping or limiting. Maximum position/rate residual was
0.000000477 source frame. These bursts used the preceding integration build;
its native library and the final library have identical SHA-256
`555fe24db2634f1395bf56d27b3bd15d4b6f52b4114b2cedceff2501544a785a`.
The final Python changes preserve startup/cursor state and refine guide text;
final device queue/restart/control checks were repeated afterward. These narrow
bursts do not supersede the earlier loud-section PHONO headroom observations.

Owner data already isolated for this session was restored. Original files and
launcher metadata were verified before reopening; both original WAV recordings
were decoded and verified afterward. Logical settings, independent VINYL/EQ
parameters, camera state, playlist paths and selection cursors match the
requested schema/policy/zoom migration. Cutglass is open with active output and
clear contacts. AGENTS.md now forbids further operational device-data backups
unless the owner requests one.

These are launcher-input workflow/audio measurements on real hardware, not a
new manual sensor, encoder-feel or listening acceptance. The owner's earlier
“consistently good” fast-scratch report remains the earlier boundary-fix
listening observation; reference feel and complete latency remain unverified.

## Compensation-off finger-lift spike guard — 2026-12-15

Implemented in source; software validated, not installed or physically accepted.
The initial Python run could not load generated artwork caches. After preparing
those caches in ignored build storage with `tools/prepare-theme-art.py`, all
462 Python tests passed with `CUTGLASS_THEME_ART_PATH` pointing at that storage.
Six new gesture checks cover isolated and two-report terminal spikes, both
signs, deliberate sustained 1/3/6/12x spins, acceleration, stops, sparse/stale
history, all scratch response modes, compensation ON/OFF, one to five contacts
and a pending compensation edit. Existing guide/layout/interaction checks pass.

The native release harness was compiled locally with C11, optimization and
`-Wall -Wextra -Werror`. The existing 76-case controller/native release suite
passed, including exact momentum handoff and a worst delivered PCM RMS error
of 0.000008609 full scale against its constructed native reference. Twelve
supplemental controller/native fixtures with compensation OFF covered one,
two and five contacts, both directions, a final 1 ms / 0.25 rad coordinate
spike and sustained 6x spins. Every spike retained the preceding signed 1x
momentum and every sustained spin retained signed 6x, with exact native
momentum handoff. These synthetic checks do not establish instrument feel,
physical touch accuracy, latency or listening quality.

No native engine, anti-aliasing or limiter change was made. No runtime bundle
was produced and no physical-device session was performed. The source-only
change needs the pinned Debian 12 ARM64 build before runtime packaging, then
physical lift/noise and deliberate-flick acceptance. A true abrupt one- or
two-report fast flick may be rejected by the heuristic; a coherent sustained
false trajectory may still pass. Already published held travel is not undone.

## Global HF energy limiter and compact compensation feedback — 2026-12-15

**Implemented and software validated; not installed or physically accepted.**
GLOBAL / AUDIO has a saved HF ENERGY LIMITER toggle, default OFF, optional help,
touch switching and Operator value editing. Shared native processing follows
EQ/crossfade and precedes existing output peak protection. Both channels use
one high-band gain; source recordings and cross-deck taps remain upstream.
See MODEL.md for crossover, detector, gain timing and bypass behavior.

All 469 Python checks passed with the generated artwork cache configured.
New checks cover strict boolean/default restoration, global scope and single
saved copy, either-deck changes, touch/Operator/fine editing, borrowed-deck
routing, compact feedback size/text/fade/expiry, pending cancellation, active
MOD LED state, independent touch ownership and hidden-marker/popup behavior.
The existing help, layout, guide, migration and interaction checks pass.

Twelve native suites passed locally under C11 / O2 / Wall / Wextra / Werror:
`hf_limiter`, `hf_limiter_session`, `engine`, `peak_guard`, `dj_eq`,
`dj_eq_session`, `session_core`, `session_recovery`, `release_trajectory`,
`sampled_trajectory`, `motion_delivery` and `file_queue`.
The separate `session_io` suite failed its SCHED_OTHER/priority/error assertion
on this host. Compiling/running the unchanged committed source in an isolated
temporary directory reproduced the identical assertion; this is an existing
host scheduling limitation, not a passing I/O result. No test was weakened.
The pinned native Debian 12 ARM64 build remains required before packaging.

New native spectral fixtures measured a 10 kHz sine dropping from 0.565685 to
0.133554 full-scale RMS, identically with either channel driving the detector.
In a mixed 100 Hz / 10 kHz fixture, the bass amplitude remained 0.200000 while
treble fell from 0.7 to 0.187409. A 20 ms treble burst retained 0.084617 of its
input energy. Quiet sine tests at 30/100/1000/4000/10000/20000 Hz retained unity
magnitude; bypass was exact after transition. Stereo linkage, toggle transient
residual, recovery, low-band overload through the final peak guard and native
session status/toggling passed. Shared-session fixtures covered both fader ends
and center, unchanged stems/captures, pre-fader recording and peak protection.
These are synthetic digital measurements, not calibrated acoustic protection.

Zoom compensation now uses a single 30-pixel-high, touch-through performance
message beneath the top bar, lasting 1.1 seconds with a final 0.25-second fade.
It shows deck and active state, adding the requested state and NEXT GRAB while
held. MOD's LED still follows active compensation. Repeated toggles replace the
message/timer. The former large choice popup and delayed 2.5-second hint are
removed. Feedback remains visible with Dynamic Marker or Button Popups OFF;
Settings uses the value card rather than a performance overlay.

No runtime bundle or device update was made. Native ARM64 build, physical CPU/
underrun checks, touch/display acceptance and listening with representative
music/fast spins remain pending. The crossover has phase/group delay when ON,
and finite attack and crossover overlap prevent an exact high-band ceiling.
The limiter cannot establish a safe listening volume. The last previously
recorded runtime installation remains separate from this source revision.

## Touch-delay feasibility and queue comparison — 2026-12-15

Investigation complete; the owner clarified that this is exploration. No
application/launcher timing, touch ownership, native DSP or device state changed.
The public Goodix GT911 table was reviewed: nominal report rate is 100 Hz, which
is a report interval rather than a measured physical latency. The shared hardware
reference records that distinction and the previously recorded controller
identity. No fresh physical inspection or sensor/end-to-end measurement occurred.

Ran the existing `tools/compare-scratch-queues.py` against the current source,
with its normal C11/O2/Wall/Wextra/Werror compilation, writing generated results
only to ignored build storage. The experiment completed successfully:

- Default 28 ms source timeline / 12 ms startup reserve: all 40 cases passed.
- Candidate 24 ms / 12 ms: cases 28 and 36 missed the relative
  `stabilized_position` improvement requirement.
- Candidate 20 ms / 8 ms: case 4 missed `position`; case 28 missed `modulation`
  and the relative `stabilized_position` / `stabilized_pcm` requirements;
  case 36 missed the two relative stabilization requirements.

The 120 finite synthetic cases compare production Controls/Geometry/Motion and
native queued rendering with known generated trajectories. The reference uses
each candidate's explicitly declared phase and the existing 64-frame fixed DSP
transport. No fitted alignment is used. This does not measure total latency or
establish physical feel, listening quality or a universal lower-delay limit.
The comparison's successful exit validates the default and completion, not the
shorter candidates. No thresholds were changed. Previously passing Python/native
feature checks were not rerun for these documentation-only findings.

MODEL.md records why a first-contact seek is distinct from delay reduction and
the requirements for a future signed, bounded predictor. No compensation value
is calibrated, and no experimental setting or predictor was installed/enabled.

## Experimental scratch prediction toggle — 2026-12-15

Implemented, source-built and software validated. Physical installation and
listening/touch acceptance are pending. GLOBAL / AUDIO / SCRATCH PREDICTION
is a saved OFF/ON choice defaulting OFF. A held grip retains its selected
policy; NEXT GRAB reports a pending edit. Each deck/grip owns its predictor.
The 6 ms maximum time lead is an engineering preset, not measured sensor delay.

The complete pinned native Debian 12 ARM64 build passed, including all 472
Python checks, every required native suite, controller/release/multitouch
checks, actual decoded file publication/replacement/queue/cache workflows and
the two-deck application integration checks. Its normal source lock, phase
coefficient verification, pinned decoder source/checksum/build, dependency
provenance and package verification were retained. No test threshold changed.
The Linux session-I/O/scheduling checks passed in this build; the earlier host
scheduling limitation remains historical evidence rather than a current
failure of the native target build.

The new native gate verifies no first-touch seek, a temporary signed 288-frame
(6 ms at 1x) steady-motion lead, identical measured heads/targets and release
compared with OFF, zero correction at settled rest/release, reversal and stale
input handling, native next-grab latching/status, and independent simultaneous
decks. FILE fixtures exercise first/middle/last tracks in unrepeated and
repeated timelines, forward/reverse real traversal, current-track bounds and
queued-selection non-consumption. Missing FILE metadata yields zero correction;
invalid metadata is rejected transactionally. Reanchor/cancel resets clear
prediction. Worker-stage tests cover the logical boundary payload and disposal
on validation failure, while complete decoded-worker suites cover adoption and
queue ownership with the new cache metadata.

Additional local synthetic checks, outside the source/runtime build outputs:
- Four signed 4x/12x fast-stroke cases retained bounded lead and exact final
  measured anchors. Peak reconstructed rates were 6.452830x and 19.358490x,
  respectively; no output clipping occurred in these fixtures.
- Four signed/tracker controller runs with prediction OFF were byte-identical
  to the prior committed source for delivered PCM, diagnostic trajectories and
  queue reports. These compare finite generated inputs, not physical feel.

Verified prepared runtime identity:
`844dde56bf10effaa07541f2620435299e1669fd9044cf3b8b8ecc071136ca54`.
Verified local test archive SHA-256:
`754774db7ae6d66e24da8dd24dc479ec2da458357aca981eeaee6e47073727d3`.
Both manifest verification and comparison of the builder/local source locks
passed. Reinstalling the actual bundle into a temporary local fixture preserved
synthetic user data and owner-added launcher metadata and selected the expected
runtime identity. The committed source export was checked to include prediction
source and exclude build directories, runtime archives and shared libraries.
No prebuilt runtime is added to source commits or source exports.

At the source-build checkpoint, no physical-device session or update had yet
been performed for this revision. The owner requested notification when ready;
the subsequent physical results below supersede that pending status. The
planned instrument session covered: validate saved/default toggle state, signed
motion/stops/reversals and release, independent contacts/decks, file boundaries
and queues, PHONO/DIGITAL behavior, existing peak/HF protection, and actual
render/output-underrun performance before requesting owner feel/listening A/B.
Measured end-to-end touch latency and an improvement in perceived response
remain unverified. Withdrawal/boundary clipping can alter a transient, so
software bounds must not be presented as turntable-fidelity acceptance.
