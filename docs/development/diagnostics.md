# Build checks and performance diagnostics

Run commands from the repository root. Start with the [native build](../../BUILDING.md).
Read [device storage and opt-in rules](../../BUILDING.md#physical-diagnostic-storage)
before instrument work. The native build runs the required checks. Standalone
benchmarks below are for focused comparisons.

## Scheduling and frame counters

On Linux with at least four allowed CPUs, the application prepares a
FIFO priority 10 worker on the first allowed CPU before opening audio.
It can process Deck 2 and its EQ while the output thread processes Deck 1
when both records are held or either deck enters a block at 12× speed
or faster in either direction. A route recording the other deck keeps
both decks in dependency order on the output thread. Mixing, limiting,
cue generation and playback stay on the original output thread.
Setting `GR2_AUDIO_REALTIME=0` or `GR2_CPU_SEPARATION=0` disables the helper.
If thread creation, affinity or real-time scheduling fails, playback
continues with serial rendering.

With temporary diagnostics active, `audio_timing.helper_enabled` reports
worker availability. `helper_blocks` and `helper_cpu_ns` count completed
helper blocks and the CPU time spent on them. Add this time to `cpu_ns`
for both render threads. Use `wall_ns` for elapsed time including the join.
These measurements remain disabled during normal use.

During a [development test](../../BUILDING.md#physical-diagnostic-storage), `status.json` retains rolling 240-frame FPS, draw/present
means and p95/max intervals, and adds p99, frame counts above 20 / 33⅓ ms and
per-stage mean/p95/p99/max milliseconds. The state writer computes these
distributions from a detached window. Subtract the cumulative
`total_frames`, `total_over_20ms` and `total_over_33ms` between snapshots
of one process to count intervals without double-counting rolling windows. `poll_ms` covers event/state polling;
`report_ms` includes status construction and detached writer submission. The current report
is absent from its own snapshot; its reporting cost appears in subsequent
frame-window summaries. Surface preparation/submission now measure the active
pressing renderer. Surface timings
are contained in artwork time, so overlapping stages must not be added together.
Each display frame shares one PCM-status/routes read between the two deck
snapshots. Panel LEDs read fresh native transport/cue state without repeating
shared PCM decoration on every feed poll. Contact refresh still checks held
nudge/rim/pitch controls, and omits record projection when no record contacts
exist. The source binding and gesture gates cover these independent paths.

These are CPU-side wall-clock measurements; present includes driver/vsync waiting
and does not independently measure GPU execution. Screenshots, startup work and
changed workloads must be identified separately in physical comparisons.

The production curvature compiler uses `-fno-math-errno`
without fast-math. The required `curvature_exact` native gate compares every
output byte with the retained scalar reference under the production math flag.
The circular coverage gate checks complete interiors, empty exteriors and
reflection/quarter-turn symmetry. These are functional software checks;
physical frame pacing, appearance and audio continuity need instrument tests.

## Monitors and file cache

The production monitor now uses `monitor_grid.h`: peak groups have fixed rational
source-sample boundaries, with nominal four-pixel spacing at the chosen zoom.
At close zoom a group is one actual sample. Viewport/head motion changes only
the groups' screen offsets. Each UI-owned workspace caches up to 512 source bins;
only new/changed retained source intervals are copied under the existing deck
lock, with reduction after unlock. FILE epochs/mode/source identity, capture
rewind, zoom/width and partial retained-bin changes invalidate the relevant data.
For a complete rebuild at up to 8,192 frames the UI copies the union of
visible bins in one ring read, split only at the seam. Wider windows use
individual bin reads to bound copy cost on the GR-2. Scrolling still
reuses cached bins at every zoom. Gain and orientation affect drawing
without changing cached source amplitudes.

Native colored triangles provide exact time-axis pixel coverage at fractional
boundaries. Their common height is opaque; the taller extension uses its covered
fraction, avoiding dark overlap seams or temporal peak smoothing. Both channels'
transients and negative/positive int16 clipping remain represented. Per-deck
workspace/output storage totals about 1.2 MB (about 2.4 MB for two decks), prepared
before audio starts. No new texture upload or audio-callback work is added.
`waveform_ms` measures extraction/cache work and `scope_draw_ms` includes geometry
preparation/submission and the existing feedback. Legacy mono/stereo APIs remain
available for older native libraries and independent reference checks.

Required `monitor_grid` native checks cover exact peaks, cache reuse, source
translation, full pixel coverage, gain/zoom/orientation, live growth/rewind and
long FILE timelines/epochs. `monitor_pixels.py` uses a generated synthetic source
and the existing SDL context to compare stationary and signed one-pixel
translations in horizontal/vertical views at five zooms. The same check can run
on hardware; software pixels alone never establish instrument frame pacing,
audio fidelity, latency or manual gesture acceptance.

File-cache windows retain their raw/encoded backing buffers through owned views
instead of copying both payloads. Runtime publication crosses Python/native in
bounded 8,192-frame batches, with the established 512-frame native lock and epoch
validation inside each batch. Reverse prepends start with the adjoining partial
cell; cancelled requests stop between batches. Older libraries retain 512-frame
publication. `file.work` reports per-worker phase/job counts and last decode,
encode and publication milliseconds; `publish_batches` counts language crossings.

The two decks share one speculative prefetch slot. A deck retries after 40 ms
with fresh playhead information if the slot is busy, a contact occurred in the
last 250 ms, or a frame exceeded 25 ms in the last 50 ms. After publication it
gives the other deck 120 ms to take a turn. Requests to load, queue or seek and
refills with less than eight seconds remaining in the refill direction bypass
the slot. A window already in progress may finish. Early backfill protects
reverse scratches once playback has eight seconds ahead, where the source and
cache size allow. The full cache target stays unchanged. Decoder output goes
straight into the PCM array and the encoder populates anonymous pages natively.

During a development test, slow frames over 25 ms retain a 32-event ring with work stages, writer state,
file-worker phases and numeric cache headroom. There are no names or paths in
this trace. The existing background state writer publishes changed rings at
most every five seconds to `data/work/runtime/diagnostics/slow-frames.json`.
JSON serialization yields after short CPU budgets to reduce contention for
Python execution; status construction also reuses the two deck snapshots.
Events are sampling context, not proof that the simultaneously active worker
caused a stall. This trace is temporary diagnostics and may be removed safely.

The display thread reports wall time before drawing as `poll_ms`. Three
parts are timed separately. `poll_sources_ms` covers source and cue updates,
`poll_files_ms` covers both playlist snapshots and related changes, and
`poll_states_ms` covers the shared audio and deck state read. Each includes
time spent waiting. The total also includes events and UI housekeeping.

Input timing covers batches completed between presents. `input_dispatch_ms`
measures the input poll including socket reads, decoding, dispatch and any
grip flushing and lighting. During diagnostic tests, `input_read_ms`
includes nonblocking socket reads through Python resumption, even the final
empty read. `input_decode_ms` covers splitting and validating complete
messages. `input_handlers_ms` covers routing those messages after locking.
`input_lock_ms` and `input_lights_ms` measure lock acquisition and lighting.
Slow frames include completed poll and message counts in `input_polls`
and `input_messages`. An idle poll may handle zero messages. Incomplete
lines count only when completed, including malformed ones. `input_cpu_ms` counts
CPU time on the input thread over the same batches. These intervals overlap
one another and can run alongside drawing. Do not sum them into frame cost
or interpret them as touch latency.

An empty file-cache window always fills through the requested playhead before
backfilling history. This also applies when forward demand is smaller than one
preparation chunk; the required prefetch regression covers an out-of-cache seek
with a five-second cache and verifies a single window reset.

## Compute-only rendering benchmarks

A compute-only rendering benchmark is available for the target CPU:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/render_benchmark.c -o build/render-benchmark -lm -ldl -pthread
./build/render-benchmark
./build/render-benchmark --mixed --phono
./build/render-benchmark --mixed --transition
```

It opens no ALSA or input devices and reports signed integer/fractional-rate block costs. `--mixed` keeps a unity live branch active against a synthetic retained history; `--transition` repeatedly measures the halfway DIGITAL/PHONO crossfade, where both reconstruction paths run. These distinguish settled costs from the more expensive model transition. Run it on the target instrument to assess that CPU; it excludes capture/output/sensor latency and is not an audio-fidelity or end-to-end timing test. Do not distribute the generated executable.

Measure the current shared two-deck renderer separately. Compile in the native
builder, then copy the executable to the physical target. Select the CPU
reported by `processing_layout.worker_cpus.output` in the running application's
status JSON; the standard four-CPU layout reports 3. Replace 3 below when the
reported layout differs.

```sh
cc -std=c11 -O2 -mtune=cortex-a72 -Wall -Wextra -Werror tests/session_benchmark.c -o build/session-benchmark -lm -ldl -pthread
# On the physical target, after copying the executable:
./session-benchmark --cpu 3
./session-benchmark --cpu 3 --phono
./session-benchmark --cpu 3 --transition
./session-benchmark --cpu 3 --phono-iii
./session-benchmark --cpu 3 --phono-iii --helper 0
./session-benchmark --cpu 3 --phono-iii --helper 0 --switch 1
./session-benchmark --cpu 3 --phono-iii --helper 0 --switch 2
```

This compute-only probe uses the production session renderer, two synthetic
histories, center-unity mixing and the shared output guard. It reports elapsed
and thread-CPU means, sampled maxima and separate elapsed/CPU over-budget block counts for simultaneous signed rates,
including one fast deck with a nominal-speed partner and two fast decks.
The probe and current output worker both render 128 frames per call, a nominal
2.667 ms of audio at 48 kHz. The worker retains the remaining frames across
partial ALSA writes; its render size does not become the ALSA period size.
For example, the observed 72-frame ALSA period is 1.5 ms, while render calls
remain 128 frames. Buffer occupancy, write progress and scheduling still matter
to underruns; neither nominal block duration nor period alone proves a deadline.
Each case warms eight blocks before timing 160 blocks. `--transition` resets
both decks to the pickup crossfade midpoint before each block to measure its
sustained cost; an ordinary mode change does not stay there indefinitely.

Use `--switch 1` for a normal change on Deck 1 while Deck 2 stays on the
chosen pickup. Use `--switch 2` to change both together. The probe alternates
between DIGITAL and the chosen pickup (default PHONO) every 32 blocks and
checks the 50 ms fade has finished by block 19 in each direction. It runs
three round trips per speed by default. Choose a multiple of 64 for
`--blocks` in this mode. Omit `--transition` when using `--switch`.

Peak render deficit estimates how much queued audio would be needed to cover
consecutive slow renders. Each block consumes elapsed seconds × 48,000 frames
and supplies 128. A faster block pays back any deficit down to zero. This
estimate excludes device writes, queue occupancy and time between calls.

Preparation, commit accounting, fixture checks and PCM checksumming are outside
the timed interval. Each case verifies that its trajectories reach their targets
with full gain and no reported boundary. The probe opens no devices and has no
capture, file or display workers of its own. Other processes on the target can
still preempt it or contend for resources. Its timings cannot establish
delivered audio quality, physical gesture response or a deadline guarantee. Use application
`audio_timing` and frame counters together for the corresponding live workload.

`--cpu N` selects one CPU from the process's allowed set on Linux and fails if
that selection cannot be applied. Every run prints its actual affinity and
current scheduling policy/priority. Without this option, Linux runs can migrate
within the printed CPU set. `--blocks N` changes the measured block count
(1–100,000, default 160 or 192 for switching), retaining eight warmup blocks per case. The printed
PCM checksums allow identical synthetic work to be compared across placements.
The probe retains the invoking thread's scheduling policy; a normal-policy run
sharing the output CPU with the running FIFO application is not the application's
own render-thread timing. Earlier CPU-0 results describe that system-work CPU,
not the configured CPU-3 output worker.

Add `--helper N` to compare independent deck rendering on Linux. Choose
a different allowed CPU from the one selected with `--cpu`. Without this
option the benchmark stays serial. Both simulated records are held for
these tests. Compare PCM checksums and **elapsed** deadline misses.
The CPU column covers only the output thread. The helper line gives the
number of blocks it completed and its CPU time averaged over all measured
blocks. An unclaimed block falls back to the output thread.

The required native suite includes `tests/resampler_pair.c`. It compares the
ARM64 shared-traversal reconstruction against the original separate-bank path
with exact float equality across signed rates, independent stereo DC/noise/
impulse inputs, retained boundaries and ring seams. Small custom kernels cover
partial vector overlap and scalar tails. Kernel coefficients, tap counts and
phase grids are unchanged. The ARM64 loop handles partial overlaps at
each end separately so the shared interior can use full vectors without
per-vector edge checks. Ring seams and unavailable support use the existing
separate-bank path. This optimization allocates no additional filter tables.

Pickup transitions on ARM64 can share a combined phase kernel between the
raw and groove rings when both retained windows are contiguous. Settled
DIGITAL/PHONO, unity and below, cache edges and ring seams retain the original
paths. The coefficients, tap support, phase grids and speed blend are retained;
combining before convolution changes float rounding during the transition.
The original exact-equality gate remains unchanged. New required checks are
`tests/resampler_dual.c` (independent/scaled inputs, blend endpoints, small
kernels and untouched fallback outputs, normalized error below 2e-6) and
`tests/pickup_transition.c` (complete shared-renderer comparison with the
original reconstruction, exact transport/gain/model state, PCM difference at
most two 16-bit steps and RMS below 0.25 steps). The build also reruns the
unchanged spectral bounds with `-DTEST_DUAL_FILTER`, requiring actual optimized
path coverage on ARM64. These are numerical gates, not listening acceptance.

## Audio scheduling and timing diagnostics

With four-CPU separation enabled, source analysis coordinators and their
decoder children use the first allowed CPU (`processing_layout.analysis_cpu`).
Decoder children request nice 10 for playback and 15 for BPM. The model
requests Linux idle scheduling before moving to the display CPU. If idle
placement fails it stays on background affinity and requests nice 19.
`GR2_CPU_SEPARATION=0` disables explicit placement. See
[TEMPO_ANALYSIS.md](../../TEMPO_ANALYSIS.md#playback-priority) for deferral and
pause counters.

Completed FILE tempo estimates persist in `data/tempo-cache.json` (32 entries),
validated against file fingerprints and the complete analyzer/model revision.
Only final analysis is saved, atomically from the worker. Cache corruption or
write failure is nonfatal. Reopening an unchanged analyzed file reuses its
result without decoding/inference; first-time scans still consume resources.
The cache is derived application data, never a source/build input or export.

On Linux, the shared session requests FIFO priority 10 for playback and 9 for its two capture workers. Once audio and input have started, the SDL thread requests nice −8 under normal scheduling when CPU separation is active. Check `processing_layout.display_nice` for the applied value. The application limits the Python thread switch interval to 1 ms during the display loop. Audio/session mutexes request priority inheritance to reduce inversion when a lower-priority thread owns a lock needed by an audio worker. Scheduling permission failure leaves playback available under the existing policy; `audio_io` in the status JSON reports each worker's actual policy, priority and scheduling error. The application does not change system scheduling limits or install capabilities. Set `GR2_AUDIO_REALTIME=0` when launching for a normal-policy comparison. Linux scheduling semantics and permissions are described in [sched(7)](https://man7.org/linux/man-pages/man7/sched.7.html).

During a [development test](../../BUILDING.md#physical-diagnostic-storage), `audio_timing` in the status JSON contains cumulative block counts, render wall/CPU/lock-wait nanoseconds, their maxima, maximum successful-write gap, and the most recent output-underrun context. Lock time covers acquisition of the session and both deck locks during rendering; wall time also includes descheduling and rendering. The underrun context retains the preceding render's measurements and the elapsed time since the last successful output write. It does not prove which thread or kernel activity caused a delay. Reopening/recovering output resets the write-gap baseline, and no diagnostic audio dump is required to read these counters. Timings describe the application's output path, not physical sensor or analog-output latency.

Reproduce the optional phono equalizer design with `python3 tools/design-phono.py` (standard library only). Checked coefficients live in `app/phono.h`; the ordinary source build does not rerun an optimizer. `tests/phono.c` independently checks the analog magnitude target, stable inverse, signed-rate transfer through the actual render path, stop decay, crossfade bounds and unchanged raw export. The compute-only render benchmark accepts `--phono` to measure the settled pickup path on the target CPU; it opens no audio or input devices.

The build runs `tests/controller_audio.py` against the compiled `tests/controller_audio.c` replay harness. Its output reports head error (source frames), delivered PCM error (normalized full scale), signed-rate error and declared grid-noise scale. It uses the actual Python controller and native queue with a fixed documented timeline, independently of any input/audio devices. `tests/sampled_trajectory.c` checks nonuniform node derivatives, sharp turns, stationary spans, monotone noisy trajectories and history resets. These complement the earlier direct-drag and release checks; they do not replace physical listening/gesture acceptance.

The controller/audio suite additionally runs eight change-only quantized cases,
omitting duplicate coordinates. The native sampled-trajectory suite checks a
starved 30 ms continuation, late tangent replanning without an immediate
position/velocity jump, unchanged endpoint deadlines, and 2000 fractional-cadence
reports without cumulative schedule drift. Use these alongside fixed-report
fixtures; repeated coordinates are not guaranteed movement events in the launcher
feed.

Touch stabilization uses only the native C engine and Python standard library. The source build additionally runs `tests/touch_tracker.c`: polynomial scale, encoded-cell bounds, numerical stability, monotone signed motion, quiescent hold, zero movement and DIRECT-path PCM identity. The controller/audio suite compares sixteen stabilized quantized scenarios with their unchanged direct counterparts; it also retains all twenty-four previous scenarios. Grid metadata is optional. Older feeds without grid metadata retain direct behavior.

`tests/continuation.c` reproduces a constant signed stroke whose next report arrives after the interpolation span has begun. Normal builds require its measured velocity/PCM accuracy, exact final endpoint, zero-speed finish, and bounded continuation estimates. It also checks backward nonuniform cubic derivatives. For historical measurements, compile the same harness with `-DCONTINUATION_REPORT_ONLY` and `-DCUTGLASS_ENGINE_SOURCE='"/absolute/path/to/older/engine.c"'`, retaining `-Iapp`; this reports the old behavior without applying new-feature assertions. The ordinary source build always uses strict validation.

`tests/flat_spans.c` checks collapsed tracked intervals, fixed-position PCM, preserved opposing turns/release and variable-cadence monotone reports. Its normal build enforces every gate. For a numerical comparison with an older engine, compile it with `-DFLAT_REPORT_ONLY`, `-I app`, and `-DCUTGLASS_ENGINE_SOURCE='"/path/to/older-engine.c"'`; use headers corresponding to that selected source. Report-only output is diagnostic comparison, not a passing quality result. The ordinary source build never enables this switch.

The release integration suite can also be run separately in the build environment:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/release_controller.c -o build/release-controller-test -lm -ldl -pthread
python3 tests/release_controller.py build/release-controller-test
```

It runs synthetic gestures through the production Controls/Geometry/Motion classes
and a native queued renderer, including signed mechanics handoff. It opens no
audio or input devices. Its PCM reference uses native position/gain and is
distinct from independently checking gesture trajectory or physical motor
response.

For an optional reproducible queue-delay comparison, run inside the same builder:

```sh
python3 tools/compare-scratch-queues.py --out build/queue-comparison.json
```

This opens no audio/input devices. It compiles the actual default policy and two shorter test-only policies into a temporary directory, then evaluates 120 synthetic controller/audio cases. The default must pass its existing quality bounds. Candidate failures are reported in JSON; a successful process exit does not approve shorter latency or establish physical fidelity. `--cc` selects a C11 compiler executable. The regular build retains the production defaults and runs its normal complete-controller suite.

## Optional startup artwork benchmark

The required graphics suite compares atlas pixels against the separate world
and tint generators, including the production 2048-pixel textures for all three
record sizes. To profile just procedural artwork CPU work without opening any
instrument devices, run this in the builder:

```sh
cc -O2 tests/artwork_benchmark.c -lm -o /tmp/cutglass-artwork-benchmark
/tmp/cutglass-artwork-benchmark --runs 3 --size 2048
```

Compare revisions using the same compiler/platform and options. The probe checks
repeatable pixel hashes and reports mean/min/max process CPU time. It excludes
Python label preparation, GPU upload, app readiness and audio initialization;
its timing is not a measurement of complete startup or physical GR-2 behavior.

## Audio, input and file regression checks

The required native session-recovery suite uses stateful fake PCM callbacks.
It checks interrupted calls, suspend resume/prepare paths, failure reporting
and joined shutdown when all streams stay suspended. On Linux it also checks the
real ALSA library using its device-free null plugin; libasound2 is an explicit
pinned-builder dependency. These tests open no instrument audio or input
devices; physical interruption/recovery acceptance remains separate.

The controller build checks also run tests/rate_probe.py against the native
controller executable. Its short signed-rate fixtures reject angular wrapping
before replay and require full-gain, phase-aligned retained audio through 63.83×.
This prevents muted or incorrectly mapped inputs from passing a future stress
measurement; it is a software correctness gate, not a physical timing benchmark.

For retained playback diagnostics from a channel-isolated sine fixture, check
the committed PCM against its source-position tags without phase searching:

```sh
python3 tests/output_probe.py /path/to/playback.frames --frequency 100 --rate 11.73 --channel 0 --minimum-per-direction 3000
```

This example expects a 100-Hz, 0.05-full-scale sine quantized with a 32767
multiplier in Deck 1's left channel, silence in Deck 2's left channel, DIGITAL
pickup, flat EQ, full deck/mixer gain and no peak reduction. The right-channel
equivalent can use a separate 137-Hz Deck 2 signal and `--channel 1`. Use
48-kHz stereo sources. Both signs of the requested rate must be present; the
other deck can scratch simultaneously with the opposite sign. The checked
rate must retain reconstruction headroom for the tone. The 48-ms strokes and
four-ms source intervals in `tests/rate_probe.py` provide a preflight-valid
short workload; actual event delivery may be later than its source timestamps.

The checker reports off-rate and reduced-gain frames separately, requires
enough full-gain steady-rate samples and consecutive source-travel evidence in
each direction and rejects silence, wrong phase and excessive PCM error. Its result applies only to those samples,
not the entire diagnostic window or every commanded stroke. Application
diagnostics contain samples accepted by the output API; they do not capture
post-DAC sound or missing time across an underrun. Record the output xrun
counter delta and render timing before requesting a diagnostic dump, and keep
that result even when the retained PCM passes. Mode changes require a separate
pickup-model reference; the DIGITAL sine oracle does not validate PHONO.

For a continuous variable-speed DIGITAL window, check every frame, including
reversals and reduced-gain portions, against its source-position/gain tags:

```sh
python3 tests/output_probe.py /path/to/playback.frames --frequency 100 --maximum-rate 8 --channel 0
```

This mode requires full-gain moving samples in both directions by default.
For ordinary forward playback, use `--maximum-rate 1.1 --directions positive`;
`--directions negative` explicitly selects reverse-only evidence. The declared
maximum must retain tone reconstruction headroom. Every adjacent source-position
step must agree with the preceding velocity: split windows at cue, adoption or
playlist discontinuities. No phase fitting or sample exclusion is performed.
Use the same isolated-channel, flat-EQ fixture described above. Gain tags are
included in the expected PCM; this does not remove the need for independently
checked output counters or delivered-output/listening acceptance.

The [repeatable audio benchmark](../../AUDIO_BENCHMARK.md) provides generated
multitone sources, frozen settings, continuous-motion/load workloads and
separate analog/listening/latency evidence requirements. Generate sources
with `tools/make-audio-fixture.py`; its JSON output records the exact WAV hash
and component declaration. Continuous `output_probe.py` checks accept repeated
`--tone HZ:AMPLITUDE` instead of `--frequency`, checking their sum without
phase or amplitude fitting. Tone amplitudes must sum below 0.5 and every
component must retain headroom at the declared maximum rate. The default
single-sine workflow remains unchanged.

The required native `tests/diagnostics.c` gate checks full four-second snapshots
at startup, across storage wrap and after output advances between range
selection and copying. Diagnostic retention includes half a second of read
headroom (1,536,000 additional bytes across two decks); the exported maximum
remains 192,000 frames. Copies hold the engine lock for at most 128 frames at
a time and reject a genuinely overwritten range. This storage does not change
the PCM buffer or source scheduling reserve. An overwrite error means the
snapshot must be retried; it is not an empty-output result.

Input evidence retains the same 4,096-event JSON history and metadata schema.
Events are encoded individually on arrival and kept as immutable bytes, so
saving a snapshot does not re-encode the whole history in one long call.
Scalar text vertices are packed directly into owned C storage; a 120-case
baseline byte digest and an ownership bound protect their appearance and
prevent a per-vertex Python reference graph from accumulating in the cache.
Motion fitting accumulates the existing centered normal equations in one
pass; independent derivative/residual checks retain the curvature regularizer,
and the complete controller-quality suite remains required. These software
gates do not establish physical touch latency or listening acceptance.

The required native input-motion binding gate compiles
`tests/input_motion_binding.c` and runs `tests/input_motion_binding.py` against
it. It checks the production record/platter pointer-and-double signatures,
signed/default arguments, exact submission counts and retention of the Python
GIL during these short enqueue calls. A normal releasing foreign call is the
negative control. The probe resolves the interpreter's GIL-check symbol at
runtime; Python development headers are not required. This gate establishes
binding behavior, not physical touch-to-output latency.

The required file-publication checks run `tests/file_publish.py` and
`tests/file_prefetch.py` against the real native cache harness. They verify every
retained raw/groove sample through chunked prepends/appends, partial chunks,
ring eviction, cancellation and stale epochs. A stationary repeated record must
finish both-side prefetch in three encoding jobs, then idle; moving toward either
edge must require only one additional job and settle. The native cache remains
bounded, and no audio or input devices are opened.

The required native suite includes `tests/hf_limiter.c` for spectral reduction,
low-band amplitude, stereo linkage, quiet-signal unity response, exact bypass,
toggle transients and recovery, plus `tests/hf_limiter_session.c` for shared
post-crossfade processing, unchanged stems/captures, native toggling/status and
continued output peak protection. Python checks cover Global Audio ownership,
strict saved-value restoration, touch/Operator editing, help and persistence.
No extra runtime dependency is needed.

`tests/scratch_prediction.c` is a required native gate for experimental read-head
prediction: no first-touch seek, signed lead, unchanged measured anchors and
release, reversal/stop/stale handling, first/middle/last and repeated track
instances, queue non-consumption, native status and independent decks. Python
checks cover global/default persistence, touch/Operator editing, next-grab
feedback and worker-stage track metadata. The complete file worker/cache suites
also exercise metadata ownership through actual stage/adoption paths.

## PHONO II pickup

PHONO II uses the original ACCURATE circuit. Saved ACCURATE values migrate to PHONO II.
`python3 tools/design-accurate.py --check` reproduces the checked circuit and
minimum-phase eight-times converter coefficients using only Python's standard
library. `tests/accurate.c` checks the multirate response, analog-magnitude
approximation, signed full-engine playback, stereo isolation, stopping and mode
ramps. Required Python checks cover per-deck restoration, editing and setup copy.
The extra circuit runs during PHONO II playback and its fade-out.
No new runtime or builder dependency is required.

## Rendering optimization checks

The shared GPU UI path combines ordered text and opaque rectangles in a bounded
163,800-byte vertex buffer. Large solid-rectangle runs retain the compact integer
SDL path; software renderers keep their existing drawing path. Clip changes,
render targets, opacity layers and other draw types flush in order. Unsupported
or failed geometry replays queued commands through the retained fallback.
Degenerate rectangles use the backend's original path because SDL versions differ.
Known encoder-bank opacity composites copy only their 198×115-pixel padded
panel area instead of the full 1024×600 canvas (22,770 versus 614,400 copied
pixels). Other opacity layers keep their existing full-canvas behavior; target
resolution and all panel pixels remain unchanged.
No font detail, interface dimensions, waveform detail or animation sampling is
reduced. Settings/browser caching still uses its existing invalidation policy.

Retained record meshes calculate each used shared corner once, preserving the
original triangle stream and intermediate float rounding. Curved lighting skips
only corners absent from the existing PERFORMANCE mesh, and precomputes fixed
emitter/view terms. FULL keeps every sample. The fixed scene table adds 390,004
native bytes; normal-map source/cache pixels and the 36 profile assignments stay
unchanged. No audio callback or physical-control code changes.

Reproduce the UI submission counts (a recording backend, not a GPU/FPS test):

```sh
python3 tools/count-ui-submissions.py --output build/ui-submissions.json
python3 -m unittest discover -s tests -p test_ui_batch.py
# Optional offscreen OpenGL ES 2 pixel comparison, when available in the builder:
CUTGLASS_TEST_VIDEO_DRIVER=offscreen CUTGLASS_TEST_RENDERER=opengles2 \
EGL_PLATFORM=surfaceless python3 -m unittest discover -s tests -p test_ui_batch.py
```

Compare native graphics with a complete prior source checkout/archive extracted
at `BASELINE_SOURCE`, using the same compiler/flags for both libraries:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror -fPIC -shared \
  "$BASELINE_SOURCE/demos/vinyl-lighting-v4/lighting.c" -o build/baseline-graphics.so -lm
cc -std=c11 -O2 -Wall -Wextra -Werror -fPIC -shared \
  demos/vinyl-lighting-v4/lighting.c -o build/candidate-graphics.so -lm
python3 tools/benchmark-graphics.py build/baseline-graphics.so \
  build/candidate-graphics.so --output build/graphics-comparison.json
```

This uses generated illumination maps, compares all output vertex bytes in
12,960 cases and alternates timing order over five samples. It opens no display,
audio or input devices. CPU timings and submission counts do not establish GR-2
FPS, input latency, audio fidelity or hardware compatibility. Validate actual
frame timing and interactive behavior on the instrument separately.

The encoder legend has one additional startup-allocated 1024×600 RGBA target
(2,457,600 bytes). Its key includes panel position, bank/type, palette and all
displayed row values. Stable frames copy only its 198×115 padded region with
the current opacity; full opacity, outer clips and unavailable targets retain
direct drawing. `tests/test_encoder_cache.py` compares whole-frame pixels on
cache misses/hits and after edits across all nineteen palettes. Use the same
offscreen GLES2 environment shown above to check that backend too.

The monitor/bar opacity layer copies disjoint visible lanes and enabled lower
bars rather than its transparent full-screen gaps. Layout flags are latched
for that frame so input changes cannot select different paint/copy regions.
`tests/test_readout_regions.py` compares complete frames against full-canvas
compositing in 288 cases (576 frames) across layout/style/bar/palette/opacity, including end/WAIT,
cue and gain feedback. Waveform updates and visual sampling keep their cadence.

Waveform reduction reads each stereo frame once and uses ARM64 NEON for paired
frames, preserving both channels and every sample in each original column
interval. Interpolation, source snapshots/locking and the audio path retain
their existing behavior. Other architectures use the scalar reduction.
`tests/waveforms.c` compares finite random/edge-value ranges against scalar
min/max, including odd starts/tails, alongside its source-window, wrap and
missing-history checks:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/waveforms.c \
  -o build/waveforms-test -lm -ldl -pthread
build/waveforms-test
```
