<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Build from source

See [RELEASE.md](RELEASE.md) for committed-source export, runtime packaging and
local installer/data-preservation audits, and [manual authoring](docs/manual/AUTHORING.md)
for the separate PDF toolchain. Source locks also cover root build/install
scripts, documentation, profiles, licenses and the reusable manual skill.

Cutglass is original application source and requires no proprietary input. Its automatic tempo worker uses the pinned MIT-licensed Beat This! small0 pretrained parameters and source-built ONNX Runtime CPU described below. This repository, its VERSION and checked `sources.sha256` are the default source revision. Compiler dependencies are selected from the signed Debian snapshot `20261201T000000Z`; the optional Docker base is pinned by digest in Dockerfile. Package versions and the source lock are recorded in each locally built bundle. Do not distribute prebuilt images or application/runtime binaries; distribute the source export and these scripts.

Use a dedicated native Debian 12 ARM64 builder. Dependency installation belongs only in that builder, never on the instrument:

```sh
sudo bash prepare-build.sh
bash build.sh
python3 install.py verify dist/cutglass-gr2.tar.gz
```

The build checks source hashes, compiles the original C audio engine, runs Python control/motion tests and the native motor/read-head and resampler checks, and creates a checksummed local bundle. Runtime uses the instrument's Python 3, ALSA and SDL2. No downloaded application binary is repackaged. Build outputs, caches and user data remain untracked.

### Release optimization

`bash build.sh` builds an optimized release. The native engine and its
directly compiled C checks use `-O2 -mtune=cortex-a72` for the GR-2. This
tunes instruction scheduling while retaining the compiler's standard ARM64
instruction set and floating-point checks. The GPU helper keeps `-O2` and the
C++ tempo worker keeps `-O3`. Runtime diagnostics stay off by default.

To compare the engine with the original generic ARM64 build, run
`bash build.sh --cpu-tune generic`. Use `bash build.sh --cpu-tune cortex-a72`
to select the instrument profile explicitly. Each build replaces the local
output bundle. The bundle records the engine flags in the
`engine_optimization` field of `build-provenance.json`. A selected source
archive or Git ref uses its own defaults unless you pass the option. Older
revisions may lack the option.

[Physical compiler comparison](VALIDATION.md#cortex-a72-release-tuning)
describes the synthetic workloads and remaining limits.

For identical runtime file contents and executable flags, packaging produces
byte-identical archives: gzip timestamps/filenames are omitted, and file modes
are normalized to 0644 (data/modules) or 0755 (executable inputs). This also
keeps packages built under a restrictive umask readable by the instrument's
application user. Reproducing compilation still requires the pinned compiler,
dependencies and source inputs recorded in the build provenance.


Optional Docker workflow runs the same native scripts:

```sh
docker build --platform linux/arm64 -t cutglass-gr2 .
docker run --rm --platform linux/arm64 -v "$PWD/dist:/src/dist" cutglass-gr2
```

Choose a different application Git revision or a checksummed user-supplied source export:

```sh
bash build.sh --ref YOUR_REF
bash build.sh --source /path/cutglass-gr2-source.tar.gz --sha256 YOUR_SHA256
```

Selecting a ref or source archive runs that revision's build script and required
checks. Compatible revisions share the caller's build/output directories and
caches. Older scripts that build inside their source tree are supported by
copying their completed bundle back. A failed build restores the preceding
runtime archive and its checksum; returning success without producing a bundle
is rejected. Successful builds write a fresh checksum for the canonical output.
A runtime archive embedded in an input source tree cannot substitute for fresh
build output.

For an update, review the new source, integration changes and licenses; update VERSION and `python3 tools/lock-source.py`, run the complete build and relevant checks, then commit the source. Use `--ref` to select the resulting commit/tag. To change dependency revisions explicitly, rebuild the builder with `DEBIAN_SNAPSHOT=YYYYMMDDTHHMMSSZ`; review the resulting package provenance and revalidate. Do not change dependencies on the instrument.

## Shared TECHNO surface and startup

Normal builds use `app/shared_vinyl.py` through the existing SDL renderer on both
accelerated and software paths. They share the TECHNO circular groove annulus
across all schemes, with original per-deck colors and labels.
`tools/prepare-saver-art.py` writes a separate `shared-vinyl` asset with the photo
paper removed; `records`, `reflection` and `techno-records` remain unchanged.
The screensaver still uses its original assets. A second `shared-vinyl-color`
atlas normalizes the source groove luminance for the original palette RGB tint;
black pressings retain the exact dark atlas. Both preserve circular alpha and
use an untinted light layer. The screensaver keeps its original reflection.
Both decks in every scheme share one 512 × 512 studio light texture built by
`tools/studio_light_build.py` and loaded before playback (1 MiB extra).
It uses the existing reflection pass and ±2.6° drift over a 30-second cycle.
The bundle verifier requires both shared atlases and the studio texture for
this renderer. Runtime decoders verify bounded sizes and SHA256 hashes.

`tools/prepare-startup-cache.py` extracts the exact original neutral 2048-pixel
mat/rim into `support-platter`, including isolated white lamp texels. Runtime
loads that 16 MiB texture once, rather than packing identical grooves in the
old 64 MiB atlas. Mesh UVs address the same support pixels and registered lamp
reflections. Normal startup does not prepare the 72 legacy lighting variants,
load the optional curvature normals/library, compile the legacy vinyl shader,
or prepare reference/print surface buffers. All schemes' chassis, controls and
labels still preload before audio; no disk work moves into scheme switching.

Both saved visual-quality choices use this shared structure. The black-vinyl
override retains its original function: ON uses the dark atlas; OFF uses each
scheme/side's original palette color, including naturally black pressings. No DSP, input
or camera geometry is changed. Old material/curvature instructions below describe
comparison and optional legacy inputs, not the current default renderer; the
`--curvature-review` flag is unnecessary for the shared surface.

The required build runs `tests/shared_vinyl_pixels.py` with software and GLES2 SDL
renderers, checking the exact TECHNO annulus, both quality choices, original scheme colors and black override, both
render targets, record sizes, sides and all schemes, plus complete assemblies.
`tests/startup_graphics.py` compares full cached/generated texture pixels and
native draw data. The older `tests/gpu_pixels.py` explicitly instantiates the
legacy renderer to keep its independent compatibility comparison meaningful.
Software rendering subdivides large clipped quads into bounded triangles; the
GLES path retains six vertices per quad. Shared Settings previews use a stable
light phase to preserve exact menu caching; performance reflections still drift.
For source-only test runs, `CUTGLASS_SAVER_ART_PATH` can select prepared saver
assets; otherwise an explicit `CUTGLASS_THEME_ART_PATH` selects its sibling
`saver-art` directory, matching the native builder layout.
All generated assets stay in build outputs and source exports retain their
corresponding artwork, preparation scripts, license and build files.

## Install a locally built artifact

Copy the locally built archive plus install.py and tools/bundle.py to a staging directory on the GR-2. From that directory, with Cutglass closed:

```sh
python3 install.py verify cutglass-gr2.tar.gz
sudo python3 install.py install cutglass-gr2.tar.gz /media/internal/apps/cutglass-gr2
```

The installer verifies every member, rejects unsafe archives and unmarked existing installations, installs an immutable versioned runtime, and switches `current` atomically. It preserves `data`, `userdata` and customized launcher settings. The canonical app ID is `cutglass-gr2`. No system package installation is needed on the GR-2. Keep the staging `tools/bundle.py` in a `tools` subdirectory next to install.py.

New installs mark compressed artwork, graphics caches and the tempo model
read-only. An update can hard-link these files from the active release when
the path, owner, permissions, size and SHA-256 match. Older writable files,
changed content and filesystems without hard links get independent copies.
The first update from a writable release therefore needs space for a full
installation. Allow room for the archive and a complete runtime when staging.
Keep installed releases intact. A privileged in-place edit to a shared file
would affect every release using it. Build a new bundle to change assets.
The installer leaves previous release directories in place.

Input names default to `hw:audioinjectorpi` for analog and `plughw:UAC2Gadget` for USB. Supported custom ALSA routes can be supplied with `GR2_ANALOG_CAPTURE_DEVICE` and `GR2_USB_CAPTURE_DEVICE`; output always uses `default` to retain the launcher volume path. Cutglass uses the compatible encoder API selected by `GR2_ENCODER_RESPONSE_PATH` and includes its complete MIT fallback.

## Launcher compatibility

Build Cutglass independently. To run it on the instrument, install
[GR-2 Launcher](https://github.com/patois/gr2-launcher) using its own instructions. Use
[revision `27d3822`](https://github.com/patois/gr2-launcher/tree/27d38225c87b04f1158852e3f1bfaf91985ead5a) or a compatible version.
The [launcher interface](https://github.com/patois/gr2-launcher/blob/27d38225c87b04f1158852e3f1bfaf91985ead5a/APP_FORMAT.txt) describes the
messages exchanged over the input socket. Cutglass neither builds nor
updates the launcher.

- Touch timestamps, fractional coordinates and grid widths preserve the
  timing and precision of scratch gestures. Older feeds can supply integer
  coordinates without grid metadata.
- The launcher handles partial panel LED updates. Older versions can ignore
  them while controls remain usable.
- The launcher owns the backlight and panel brightness controls. Unsupported
  brightness settings stay unavailable. Screen saver dimming requires the
  launcher's separate LED dimming support.

## Illustrated theme source assets

The six approved reference PNGs, twelve independent reconstruction backgrounds and one transparent control repair sheet in `app/theme_art/` are corresponding source
artwork under the project careware terms, with earlier grants preserved. The normal native build automatically
runs `tools/prepare-theme-art.py`: Python's standard-library PNG decoder checks
CRC/dimensions, and a source-built C helper resamples the chassis and circular
sleeves into fixed-size compressed pixel caches. No image library, network
service or model is required to rebuild them. Runtime provenance records both
source-PNG and prepared-pixel SHA-256 values. Generated caches stay in the
build output and are not source-export inputs.

For host-side source/UI checks, prepare a cache first:

```sh
python3 tools/prepare-theme-art.py --output /tmp/cutglass-theme-art
CUTGLASS_THEME_ART_PATH=/tmp/cutglass-theme-art python3 -m unittest discover -s tests -v
```

The packaged runtime finds its prepared `theme-art/` directory automatically.
Artwork loading/upload finishes before audio starts. The rotating PVC material
uses an analytical circular coverage mask and low-contrast concentric detail,
with no platter pixels or reconstructed angular wedges. Theme colors come from
the existing palette; labels, chassis and controls keep their source artwork.
The old approved pressing PNGs remain comparison inputs, rather than evidence
of owner approval for the replacement material. TECHNO retains its complete
photographic paper and uses the same slow studio reflection as every other
scheme in both quality modes. The [studio gallery](demos/studio-light/README.md)
shows both decks in all 19 schemes.

### Retained curved renderer for comparison

Both modes use the same 4096-pixel atlas (67,108,864 bytes) and fixed scene light.
PERFORMANCE uses a reduced curved mesh (3,486 surface vertices); FULL uses 9,246.
The existing lamp contribution adds 1,152 vertices per record in either mode.
Coverage stays circular in normalized record coordinates, with unchanged nominal
record radii and calibrated physical pixel aspect. Linear sampling applies to
the vinyl edge, including schemes whose labels/controls use pixel art.
No per-frame texture generation or additional surface draw pass is introduced.
The retained curvature variant keeps its existing bounded normal cache and
profiles; only material preparation and duplicate shading work change.

The fused curvature renderer evaluates each shared corner once. The performance
view submits shared corners with an immutable index stream while preserving the
existing triangle order and attributes. With the fixed lamp contribution this
uses 1,832 / 2,807 unique vertices instead of 4,638 / 10,398 expanded vertices
for PERFORMANCE / FULL. Index storage is bounded at 88,000 bytes, shared by both
decks. Existing expanded APIs remain available for previews, comparison and
compatible libraries. SDL may internally expand indices, so these counts do not
establish a GPU bandwidth reduction or a frame-rate gain.

The default GLES2 path now keeps vinyl mesh corners, two index streams and a
bounded six-entry mesh/normal-field cache on the GPU. Its vertex shader evaluates
the retained rotating-material lighting at the original corners; its fragment
shader samples the same atlas. Camera, rotation and material choices use uniforms.
The original CPU renderer remains available automatically for missing GLES2
capabilities, shader/allocation errors and other SDL backends, and explicitly
with `CUTGLASS_GPU_VINYL=0`. TECHNO retains its independent photographic path.
Saved pressings are prewarmed before audio starts; theme/size/material changes
can upload on a cache miss. Normal rotation uploads no mesh/normal texture.
The cache retains at most six 1,625-corner, 40-byte VBOs, 25,344 shared index bytes,
and six RGB32F normal fields (256² for curvature; 1² for flat). Driver allocation
may exceed the nominal RGB storage. Existing CPU caches remain for fallback.

`libcutglass-gpu.so` is built from original C source using builder-only SDL2/GLES2
headers. It resolves SDL from the application's loaded library and GLES functions
through that SDL context; it does not install drivers or libraries on the
instrument. `prepare-build.sh` installs development headers and Mesa offscreen
runtime dependencies inside the builder. The required `tests/gpu_pixels.py` gate
compares CPU/GPU RGB output for all retained pressings, both qualities, three
record sizes, clipping, following SDL commands and both window/texture targets.
Software Mesa checks verify functional pixels, never instrument performance.
Telemetry reports GPU uploads/draws and `gpu_upload_ms`; surface timings remain
CPU submission times, not GPU timer queries.

The native `pressing_light` and `curvature_exact` gates reconstruct every indexed
triangle and compare its complete attributes with the expanded references. The
`waveforms` gate compares native mono peaks and final monitor rectangles with the
stereo reference across LIVE/FILE history, missing data and fractional zoom. The
new mono path retains the four-pixel grouping, both-channel transients, asymmetric
int16 clipping, interpolation, gain and rectangle rounding; it reuses bounded
per-deck buffers. It still takes a coherent source snapshot under the existing
short lock and reduces peaks after releasing that lock.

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

During a [development test](#physical-diagnostic-storage), `status.json` retains rolling 240-frame FPS, draw/present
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


## Source-only export

After committing validated changes:

```sh
python3 tools/export-source.py
```

The canonical `dist/cutglass-gr2-source.tar.gz` includes tracked source, complete licenses, source checksums and corresponding build/install scripts. It excludes generated binaries, downloads, caches and saved audio. Recipients build their own artifacts. The source archive is a license-documented aggregate: marked original application material uses the careware source-available terms; independent GPL build/install programs and MIT/LGPL components retain their own licenses. Earlier grants remain valid. See LICENSING.md.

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
[TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md#playback-priority) for deferral and
pause counters.

Completed FILE tempo estimates persist in `data/tempo-cache.json` (32 entries),
validated against file fingerprints and the complete analyzer/model revision.
Only final analysis is saved, atomically from the worker. Cache corruption or
write failure is nonfatal. Reopening an unchanged analyzed file reuses its
result without decoding/inference; first-time scans still consume resources.
The cache is derived application data, never a source/build input or export.

On Linux, the shared session requests FIFO priority 10 for playback and 9 for its two capture workers. Once audio and input have started, the SDL thread requests nice −8 under normal scheduling when CPU separation is active. Check `processing_layout.display_nice` for the applied value. The application limits the Python thread switch interval to 1 ms during the display loop. Audio/session mutexes request priority inheritance to reduce inversion when a lower-priority thread owns a lock needed by an audio worker. Scheduling permission failure leaves playback available under the existing policy; `audio_io` in the status JSON reports each worker's actual policy, priority and scheduling error. The application does not change system scheduling limits or install capabilities. Set `GR2_AUDIO_REALTIME=0` when launching for a normal-policy comparison. Linux scheduling semantics and permissions are described in [sched(7)](https://man7.org/linux/man-pages/man7/sched.7.html).

During a [development test](#physical-diagnostic-storage), `audio_timing` in the status JSON contains cumulative block counts, render wall/CPU/lock-wait nanoseconds, their maxima, maximum successful-write gap, and the most recent output-underrun context. Lock time covers acquisition of the session and both deck locks during rendering; wall time also includes descheduling and rendering. The underrun context retains the preceding render's measurements and the elapsed time since the last successful output write. It does not prove which thread or kernel activity caused a delay. Reopening/recovering output resets the write-gap baseline, and no diagnostic audio dump is required to read these counters. Timings describe the application's output path, not physical sensor or analog-output latency.


Reproduce the optional phono equalizer design with `python3 tools/design-phono.py` (standard library only). Checked coefficients live in `app/phono.h`; the ordinary source build does not rerun an optimizer. `tests/phono.c` independently checks the analog magnitude target, stable inverse, signed-rate transfer through the actual render path, stop decay, crossfade bounds and unchanged raw export. The compute-only render benchmark accepts `--phono` to measure the settled pickup path on the target CPU; it opens no audio or input devices.

The build runs `tests/controller_audio.py` against the compiled `tests/controller_audio.c` replay harness. Its output reports head error (source frames), delivered PCM error (normalized full scale), signed-rate error and declared grid-noise scale. It uses the actual Python controller and native queue with a fixed documented timeline, independently of any input/audio devices. `tests/sampled_trajectory.c` checks nonuniform node derivatives, sharp turns, stationary spans, monotone noisy trajectories and history resets. These complement the earlier direct-drag and release checks; they do not replace physical listening/gesture acceptance.

The controller/audio suite additionally runs eight change-only quantized cases, omitting duplicate coordinates. The native sampled-trajectory suite checks a starved 30 ms continuation, late tangent replanning without an immediate position/velocity jump, unchanged endpoint deadlines, and 2000 fractional-cadence reports without cumulative schedule drift. Use these alongside fixed-report fixtures; repeated coordinates are not guaranteed movement events in the launcher feed.


Touch stabilization uses only the native C engine and Python standard library. The source build additionally runs `tests/touch_tracker.c`: polynomial scale, encoded-cell bounds, numerical stability, monotone signed motion, quiescent hold, zero movement and DIRECT-path PCM identity. The controller/audio suite compares sixteen stabilized quantized scenarios with their unchanged direct counterparts; it also retains all twenty-four previous scenarios. Grid metadata is optional. Older feeds without grid metadata retain direct behavior.


`tests/continuation.c` reproduces a constant signed stroke whose next report arrives after the interpolation span has begun. Normal builds require its measured velocity/PCM accuracy, exact final endpoint, zero-speed finish, and bounded continuation estimates. It also checks backward nonuniform cubic derivatives. For historical measurements, compile the same harness with `-DCONTINUATION_REPORT_ONLY` and `-DCUTGLASS_ENGINE_SOURCE='"/absolute/path/to/older/engine.c"'`, retaining `-Iapp`; this reports the old behavior without applying new-feature assertions. The ordinary source build always uses strict validation.


`tests/flat_spans.c` checks collapsed tracked intervals, fixed-position PCM, preserved opposing turns/release and variable-cadence monotone reports. Its normal build enforces every gate. For a numerical comparison with an older engine, compile it with `-DFLAT_REPORT_ONLY`, `-I app`, and `-DCUTGLASS_ENGINE_SOURCE='"/path/to/older-engine.c"'`; use headers corresponding to that selected source. Report-only output is diagnostic comparison, not a passing quality result. The ordinary source build never enables this switch.

The release integration suite can also be run separately in the build environment:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/release_controller.c -o build/release-controller-test -lm -ldl -pthread
python3 tests/release_controller.py build/release-controller-test
```

It runs synthetic gestures through the production Controls/Geometry/Motion classes and a native queued renderer, including signed mechanics handoff. It opens no audio or input devices. Its PCM reference uses native position/gain and is distinct from independently checking gesture trajectory or physical motor response.

For an optional reproducible queue-delay comparison, run inside the same builder:

```sh
python3 tools/compare-scratch-queues.py --out build/queue-comparison.json
```

This opens no audio/input devices. It compiles the actual default policy and two shorter test-only policies into a temporary directory, then evaluates 120 synthetic controller/audio cases. The default must pass its existing quality bounds. Candidate failures are reported in JSON; a successful process exit does not approve shorter latency or establish physical fidelity. `--cc` selects a C11 compiler executable. The regular build retains the production defaults and runs its normal complete-controller suite.

## File decoder source build

The build now also compiles an audio-only FFmpeg and ffprobe from the upstream
source release pinned in `tools/decoder-source.json` (FFmpeg 9.1, SHA-256
`1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433`).
The release signature was checked against the FFmpeg release key fingerprint
`FCF986EA15E6E293A5644F10B4322F04D67658D8`; ordinary builds verify the pinned
archive checksum. Source provenance records the URL, version, checksum, selected
features and compiler. No upstream integration patch is required for this build.

`prepare-build.sh` installs pkg-config and LAME in the builder. LAME generates
synthetic MP3 test fixtures only; it is not included in the application. The
packaged decoder executables are compiled from the checked source, with their
internal FFmpeg libraries linked statically, and use only the system C/math
runtime. No external codec library, networking, video decoder or device backend
is enabled. The ordinary build verifies required capabilities and runs decoding
checks against generated WAV, AIFF, FLAC and MP3 files. Generated files, source
downloads and compiler caches remain under ignored build paths or temporary
folders. No personal recordings are used.

FILE playback and tempo workers can read 48 kHz signed 16-bit mono and
stereo PCM WAV files directly on little-endian systems. For .wav and .wave
files, the standard PCM format must come first. Up to four JUNK or LIST INFO
chunks (64 KiB total including headers and padding) may precede the final
data chunk. Exact RIFF and sample lengths give the frame count without
launching ffprobe. The worker checks file identity during the probe and
verifies the layout again before converting samples in slices of at most
one second. Other layouts keep the FFmpeg path. Short reads, cancellation and source replacements
abort the window. The audio callback never reads the file.

To rebuild only the decoder in the documented native builder:

```sh
python3 tools/build-decoder.py --output build/decoder
python3 tests/playlist_decode.py build/decoder /usr/bin/lame
```

To use a reviewed alternative FFmpeg source archive in the complete build:

```sh
CUTGLASS_DECODER_SOURCE=/path/ffmpeg-source.tar.xz \
CUTGLASS_DECODER_SHA256=YOUR_ARCHIVE_SHA256 bash build.sh
```

The override requires its checksum, records it as user-supplied provenance and
still runs the capability and decode checks. For a new default upstream release,
review its release notes, licenses and signature; update the URL, release and
SHA-256 in `tools/decoder-source.json`; cleanly rebuild and validate. No prebuilt
FFmpeg download or system-package repackaging substitutes for compilation. The
source export contains these scripts, the dependency pin and LGPL text; each
recipient downloads and builds the pinned upstream source.

The source build also checks the actual decoder/worker/native-cache pipeline without opening audio or input devices. FILE mode, the background cache worker, ordered browser and Operator track selection are connected. Physical integration and listening/gesture acceptance must be recorded separately in VALIDATION.md.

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

The [repeatable audio benchmark](AUDIO_BENCHMARK.md) provides generated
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

The no-atlas fallback procedural pressing for the ten original themes bakes fine
concentric grooves, four track divisions, runout and dark outer lead-in into
the same atlas/legacy textures. Texture dimensions, upload count and steady-
state Performance rendering remain unchanged. Fine-groove contrast is reduced
for coarse startup samples and tinted material stays below saturation.
MARKER POSITION reuses the bounded native marker buffer, transforming each
style into an outer-groove, inner-groove or label annulus before projection.
LINE remains a one-pixel stroke. Markers draw above labels; source-anchored cue
phase and the independent finger cue ring keep their original meaning.

The shared renderer also retains bounded caches for immutable line-point arrays
(256 entries) and deck-colored text spans (1,024 entries), plus the current SDL
draw color. Alpha rectangles and transparent-layer clears update the same color
state. Opaque opacity contexts do not force a redundant batch flush. These
caches apply in both quality modes without changing textures, audio, input or
pixel output; they reduce repeated Python/SDL preparation rather than lowering
artwork resolution.

The accelerated heritage path now resamples RISOGRAPH's separated material
into the existing neutral 2048-pixel pressing tile at startup. The second
material tile supplies the static BLACK fallback; the platter/spindle remain
unchanged. No additional GPU texture is allocated. Native heritage vertices
reuse RISOGRAPH's cached lighting, neutralize its illumination hue and apply
the original palette RGB (neutral dark tint for BLACK). Texture coordinates
rotate with record angle. PERFORMANCE submits 3,486 vertices; FULL uses 9,246
and its existing additional gloss pass. A preallocated 184,920-byte vertex
buffer per deck and one shared 1,486,848-byte source material support this path.
Software/no-atlas fallback retains legacy rendering.

The shared Full gloss is now sampled from 128 startup-cached normal phases
with interpolation, rather than a first-order low-contrast perturbation.
The 3,072-vertex pass remains unchanged. One broad counter-rotating slope bends the stationary
specular fan; alpha is bounded at 48/255 and both outer bands receive no gloss.
Normalized points and phase samples total 80,145 bytes, replacing the earlier
11,700-byte coefficient table. Playback performs no asset work or trigonometric
lighting evaluation. RISOGRAPH/ORBITAL's colored reference materials retain
their normal-response path with its angle reversed to give the same counter-rotation.

## Build-time startup graphics

Every source build runs `tools/prepare-startup-cache.py` after compiling the
native libraries. It uses the original chassis/control composition and finished
label generators and stores losslessly compressed ARGB pixels under the runtime's
`startup-cache/` directory. The retained `--curvature-review` variant also exports
the exact native float height/normal arrays. Generate these inputs only in the
native little-endian Debian 12 ARM64 builder, with the same compiler/libm used
for the renderer. No audio devices or audio sessions are opened for generation.

The cache manifest records the byte order, exact byte counts and SHA256 of each
uncompressed asset. Runtime decoding is bounded and verifies those hashes before
upload/import. Native geometry/control/lighting registration still happens before
audio starts, without repeating expensive pixel composition or trigonometric
normal generation. Bundle verification rejects missing packaged caches; a present cache directory
with missing/corrupt entries fails explicitly at load. Source-only experiments
without a cache directory retain their original generation path.
No cache is generated, modified or rebuilt on the instrument or during playback.

`tests/startup_graphics.py` runs uncached and cached initialization in separate
processes, requiring identical complete texture pixels/sampling flags and native
record/control vertices across every theme, deck, record size, black/color
variant, quality, forward/reverse angle and held-control state. Normal unit/native
gates also run, including bounded decoding, corruption/missing-cache rejection
and native array export/import checks. Bundle verification requires all startup
cache members; the ordinary install manifest covers their hashes with the app.
Updating any source/artwork regenerates and revalidates the caches as part of the
clean build. Generated graphics/native arrays belong only in runtime artifacts,
not source commits or source-only exports; the corresponding generators, assets,
licenses and build/check scripts remain in the source export.

## Early loading screen and dedicated saver artwork

`cutglass.py` enters the lightweight `loading.py` bootstrap before importing
performance modules. It creates the normal SDL display once, presents original
pixel artwork immediately, then reuses that display for the performance session.
Weighted progress advances only at completed initialization milestones; it has
no elapsed-time fill, fixed delay or animation worker. Draws are throttled during
setup and progress reporting is detached when startup completes. Main/Phones and
the launcher retain their ownership paths. No stock OS or boot files are used.

The native builder also runs `tools/prepare-saver-art.py`. It decodes the original
image-generated board and crop registration under `app/saver_art/`, selecting
only the first three owner-chosen designs. It creates a 1536x512 ARGB record
atlas and separate 512x512 reflection field, with 4 MiB total texture storage.
Both are uploaded before audio starts. The runtime verifies exact byte counts,
bounded decompression and SHA256. The builder uses the existing stdlib PNG
reader; no new dependencies or downloads are needed. Source exports retain the
original board, registration, license notice and generator, excluding generated
runtime caches.

Vinyl material is neutral diffuse artwork; the separately rendered broad groove
reflection excludes the paper label. Record/label phase follows 33 RPM while
the light frame only drifts ±2.6 degrees over a slow cycle. This is an aesthetic
lighting approximation, not measured optical/wobble simulation. Each activation
randomly picks one of the three preloaded sprites. Playback allocates no new
textures and the faster bounce uses a bounded triangle path independent of
rotation. Source tests cover independent light motion, selection lifetime,
bounds/speed, help text fit and unchanged wake/lighting protocol behavior.

## Optional physical visual-review build

The eighteen-scheme candidate is unapproved. Normal builds retain the preceding
appearance. To build the exact candidate for an owner-requested physical review,
first prepare its source-derived pixels in a workstation/native builder (Python
3.11, SDL2, a C compiler, binutils/xz and python3-venv; install dependencies only
in that builder):

```sh
python3 demos/appearance-redesign/build.py
build/appearance-prototype/review-venv/bin/python tools/prepare-visual-review.py --output build/visual-review-art
bash build.sh --visual-review-assets build/visual-review-art
```

The first command creates a dedicated virtual environment and pins NumPy 2.2.6,
Pillow 11.3.0 and the checksummed Liberation font input. Native Debian 12 ARM64
builds remain the primary runtime workflow. Prepared pixel caches may be reused
from that preparation step on another builder: copy the `visual-review-art`
directory and pass its location explicitly. The native build verifies every
prepared file and the source-generator/artwork hashes against the selected source;
it compiles both the unchanged audio engine and the review renderer from source
and runs all normal gates plus the 432 native candidate cases. No compiled runtime
input is substituted. Caches, downloads, compiler outputs and runtime bundles
are excluded from source exports.

The optional package contains a `review-art/ENABLED` marker, a separately
source-built renderer library and complete precomputed control/material caches.
It does not add a saved preference or change saved scheme identities. Surface
and control preparation completes before audio starts; button hit rectangles
use the same registered candidate bounds as drawing. Settings previews use the
same candidate. Default builds without these inputs retain the original renderer
and hit regions. `CUTGLASS_VISUAL_REVIEW=0` explicitly disables the optional path.

Install using the usual verified installer and preserve the preceding immutable
release. For rollback, close the application, atomically restore `current` to
that preceding release and reopen through the launcher. Keep the existing app
ID, data directory and launcher entry. No OS filesystem needs to become writable.
Permission to preview/install this candidate is not visual or physical acceptance.


## Approved FWD/REV artwork in normal builds

Normal builds now include the owner-approved complete control assemblies while
using the approved retained-pressing lighting system. The 36 per-deck PNG boards
in `app/theme_art/approved-controls` are corresponding source artwork, with
stable FWD/REV lettering, exact released/held pixels and provenance. The native
standard-library PNG reader converts them to startup caches without resampling
or font/model dependencies. They occupy the existing unused chassis texture
hole and reuse its native control batch. Draw and hit rectangles share
`app/cap_art.py`; no additional runtime texture is allocated for cap states.
Original image-created boards and full preparation/freeze scripts remain in
source for deliberate future artwork revisions. `tools/freeze-approved-controls.py`
regenerates these source boards from the exact reviewed cache; native users do
not need to run that editorial step for a normal clean build.

## Approved retained-pressing lighting

`app/theme_art/approved-pressings` contains the exact second study's separated
PNG albedo/light pairs for all 36 deck identities and their own black variants.
The ordinary standard-library artwork builder checks dimensions and converts
those source pixels to bounded startup caches; Pillow/NumPy are needed only
for deliberate editorial regeneration using the preserved study/freeze scripts.
Source/pixel provenance records the approved capture/separation direction.

`app/pressing_light.h` prepares 1,092,072 bytes of fixed light/geometry arrays.
The Python startup packs 72 guarded 352px albedos, two illustrated platter tiles
and the original generated 2048px metal platter into one shared 4096px RGBA atlas
(67,108,864 bytes). The hidden old 12-inch record is replaced with the proper mat.
All three record sizes share it. Native geometry remaps UVs in the existing
surface batch; PERFORMANCE/FULL submit 3,486/9,246 vertices per deck. Filtering
switches only when changing between pixel and nonpixel schemes. No texture
creation, map loading, decomposition or image-generation work occurs in playback.
The original procedural renderer/optional rejected review remain historical
compatibility paths, not the normal approved pressing path.

Run `tests/pressing_light.c` for 432 native combinations and the full standard
suite with `CUTGLASS_THEME_ART_PATH` pointing at prepared caches. Exact source
pixel digests, achromatic black pairs, atlas gutters and platter separation
are checked by `tests/test_pressing_light.py`. The production atlas can be viewed
without audio using `demos/vinyl-lighting-v2/viewer.py --production --gallery`.

Measured tracked startup texture payloads with the same chassis/labels/caps and
all three size caches: preceding surface path 196,379,648 bytes; integrated path
139,035,648 bytes (54.69 MiB less). This excludes fonts/driver/framebuffer overhead
and does not establish physical-device peak memory. See VALIDATION.md for the
finite physical rendering-cost comparison and remaining owner acceptance.

## Option 3 physical curvature review package

`bash build.sh --curvature-review` explicitly includes the exact owner-requested
all-theme option 3 native pipeline. It compiles the corresponding demo source,
checks 2,160 native combinations, packages its immutable profile JSON and a
`curvature-review/ENABLED` marker, and runs all normal source-build gates.
`app/curvature_review.py` prepares its maps before audio starts and substitutes
only the existing single-batch record surface function. No preference or saved
scheme identity enables this review. Normal builds retain the preceding path.
The audio/core library is compiled unchanged; the optional renderer is separate.
Source studies, generated-art provenance and rejected/reference designs remain
separate from instrument appearance acceptance. See ROADMAP.md and VALIDATION.md.


## ACCURATE pickup

The normal build includes the original PHONO and optional ACCURATE paths.
`python3 tools/design-accurate.py --check` reproduces the checked circuit and
minimum-phase eight-times converter coefficients using only Python's standard
library. `tests/accurate.c` checks the multirate response, analog-magnitude
approximation, signed full-engine playback, stereo isolation, stopping and mode
ramps. Required Python checks cover per-deck restoration, editing and setup copy.
The extra circuit runs only while ACCURATE is selected or fading out.
No new runtime or builder dependency is required.


## Physical diagnostic storage

Keep diagnostics off in normal use. For an authorized test only, create an
empty regular file at `data/work/runtime/diagnostics/status.request` under the
application root immediately before starting Cutglass. A normal launch checks
once and never polls for new requests. A test launch enables local status and
frame reports, input history, render and audio timing, a rolling audio history
and the screenshot and diagnostic signals. Treat these files as private.
Only a test session polls ALSA for main, input and cue queue delays. Ordinary
playback still tracks delivered frames, stream failures and recoveries for
transport and input health.

Remove the request as soon as the test finishes, including on failure. The
worker checks for removal about once a second during the test. Allow queued
writes to finish and verify that `data/status.json` and any `slow-frames.json`
stop changing while the app runs. Removing the request ends collection for
that run. The request also expires after 15 minutes. A missing, future-dated,
expired or symlinked request leaves diagnostics off. Existing reports remain
on disk and can be stale. Use a fresh launch for the next test.

Use the application's writable `data/work/<task>/` directory for all physical
staging, captures and diagnostics, with separate subfolders. Clean up completed
tasks. Runtime screenshot and diagnostic signals use `data/work/runtime/captures`
and `data/work/runtime/diagnostics`. These are temporary artifacts; saved capture
WAVs, preferences and installed releases remain outside cleanup scope.


## Automatic tempo model build

The normal build compiles `app/tempo_model.cpp` and ONNX Runtime 1.23.2 from
source, then converts the official Beat This! small0 checkpoint to a fixed
16-second ONNX graph. `tools/tempo-model-source.json` pins upstream revisions,
archive/checkpoint checksums and download URLs; `tools/tempo-model-requirements.txt`
pins the builder-only conversion environment. PyTorch is used only in that
builder. The instrument runs one CPU inference process with one compute thread.
Allow several GB of builder disk space for sources, compiler outputs and the
conversion environment. No dependencies are installed on the instrument.

This reproduces conversion and runtime compilation from the checked pretrained
parameters; it does not reproduce model training. The checkpoint is a required
upstream binary data input, downloaded by the builder rather than included in
the source export. MIT notices for the model, runtime and runtime third-party
components accompany each locally built bundle. Source exports contain the
integration, licenses and scripts, without weights or compiled runtime files.

For upstream updates, review licenses and architecture compatibility, update
`tools/tempo-model-source.json` and the converter requirements, increment
`MODEL_REVISION` in `app/tempo_model.py`, regenerate the source lock, then run
the complete source build and music/physical acceptance checks. A compatible
alternative checkpoint must retain the small model architecture checked by the
converter. Explicit input overrides require checksums:

```sh
CUTGLASS_BEAT_REF=COMMIT CUTGLASS_BEAT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_BEAT_SOURCE=/path/beat-source.tar.gz CUTGLASS_BEAT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_BEAT_CHECKPOINT=/path/small.ckpt CUTGLASS_BEAT_CHECKPOINT_SHA256=CHECKPOINT_SHA256 bash build.sh
CUTGLASS_TEMPO_ORT_REF=COMMIT CUTGLASS_TEMPO_ORT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_TEMPO_ORT_SOURCE=/path/ort-source.tar.gz CUTGLASS_TEMPO_ORT_SHA256=ARCHIVE_SHA256 bash build.sh
```

The builder records actual selected inputs, converter packages, compiler,
runtime flags and resulting artifact hashes in `tempo-model-provenance.json`.
Changing a model input also requires changing `MODEL_REVISION` before building,
so FILE cache identities describe the selected model. Original application
sources remain selected through `--ref` or `--source` as described above.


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
