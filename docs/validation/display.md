# Display, configuration and release preparation

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Configuration simplification — 2026-12-19

Implemented the owner's requested gain/playlist/scratch setup reduction and
removal of utility Shift+RIGHT1 and LEGACY ANGLE. No hardware was accessed or
updated; the installed release remains `33112454…`.

- All **782 host tests** and all **782 native-builder Python tests** pass.
  Initial failures were old expectations for removed modes/cards/shortcuts;
  retained tests now cover the supported UI paths, with dedicated migration
  assertions for retired behavior. There were no runtime test bypasses.
- Seven added regressions cover saved gain-product preservation and visible
  mutes, idempotent restoration, old pixel-angle flag migration with compensation
  preserved, all nine policy pairs, touch/Operator child-page navigation/back,
  inert utility Shift+RIGHT1 with retained DJ EQ fine behavior, stale quick-edit
  bindings and independent deck/global advanced-setting ownership. Existing
  gesture/input-loss, guide safety, settings help and persistence tests pass.
- The current numerical calibration audit exercises **1,440 signed generated
  cases** for the supported REAL MM/FIXED 100% reference modes, plus remaining
  guard/geometry/ownership tests. Historical counts including removed pixel-angle
  cases are not claimed as the current supported-mode count. These are geometric
  software checks, not physical touch accuracy, latency or feel measurements.
- The pinned native Debian 12 ARM64 source build using the retained
  `--curvature-review` visual variant passes all required native audio/gesture,
  ABI/GIL, source-publication/cache, startup-graphics and application workflow
  gates. The updated production two-deck workflow exercises all nine playback
  policies through the real file workers while preserving transport, plus saved
  migration, routing/feedback and drawing in each monitor layout. Timed source
  preview in that harness uses the Settings handler; it no longer sends the
  removed utility shortcut. Host tests separately cover actual panel events.
- Package verification passes for all **500 runtime members**, identity
  `8320ddc91501f502498ba02a1dbb573f815c03b278124b434b289a2e050af28a`.
  Against the preceding `80c722e2…` package, only build provenance and eight
  Python modules change. `libcutglass.so`, renderer libraries, model/runtime,
  decoder and all artwork are byte-identical. No DSP or artwork quality reduction
  is introduced. This is source/build evidence, not listening acceptance.
- The manual/control reference, illustrated guide, seven source-rendered Settings/
  panel screens and source/pixel provenance are updated. The PDF has **44 pages**,
  **40 outline entries**, linked contents and searchable text; text bounds pass.
  All page contact sheets and changed screenshot/table details were inspected.
  A caption/page split was corrected by keeping each screenshot and caption
  together; the shared manual skill's generator is updated consistently.
  Final matching-revision PDF identity is recorded after the application commit
  in the generated manual-build.json and the completion record below.

Licensing and whitespace checks pass. Generated PDFs, caches, packages and raw
build logs remain outside source commits. The actual generated runtime passes
local repack/reinstallation audits: two repacks are byte-identical with the same
identity, and synthetic settings/recording/userdata plus custom launcher metadata
remain unchanged. Exact committed-source export is the post-commit handoff gate,
recorded separately below. Owner listening/control feel, the changed physical mappings,
manual walkthrough and instrument reopening/data checks remain pending.

Configuration-simplification completion artifacts (2026-12-19): the 675-file
source export passes exact committed-HEAD comparison with licenses, corresponding
build/install/manual inputs and no generated runtime/data/cache members. The
current runtime audit retains `release_accepted: false` and the physical gates.
The final manual matches application revision `d4d6146`, with 44 pages and 40
outline entries; all text bounds pass. Changed figure/caption pagination was
reinspected after grouping, and a second independent PDF generation is
byte-identical. Reviewed PDF SHA-256:
`56f5025a367b3cf216f26125a2c17c2f04828932432f0bac8b5abe584a23943f`.
The generated manual-build.json and source-audit report record concrete source
revisions and input hashes. Export/audit is repeated after this documentation
record so the delivered source archive includes it. No physical deployment or
new instrument observation is claimed.

## Menu and persistence optimizations — 2026-12-19

Implemented the owner's selections 2 and 3. Routine preference/status JSON
encoding and filesystem publication run in one worker, with one active job and
at most one latest pending snapshot per file. Snapshots are detached; failure
leaves the previous file intact, surfaces an error and re-arms preference retry.
A blocked-storage fixture submits 1,000 status updates plus later preference
edits while the worker is held, verifies bounded coalescing and latest values,
and drains on close. Serialization and migration-hook failure, temporary-file
cleanup, retained permissions, nested mutation and dirty-flag races are covered.
Explicit synchronous saves still wait; the one-time migration-adoption backup
remains a synchronous safety check. Snapshot construction/copying still consumes
application-thread time, and Python encoding still shares the interpreter.

The menu cache allocates one 2,457,600-byte SDL target before audio startup.
Exact visible RGB comparisons cover all 14 Settings pages at category/item/edit
levels, browser scan/selection/scroll/held/modifier/policy/bookmark changes,
values/focus/scope/theme/camera changes, input-limit/USB/lighting feedback,
overlay expiry, detached state, unavailable targets and paint-error restoration.
SDL software rendering differed for cached diagonal crossfader graph pixels;
AUDIO therefore remains on the direct path. Help, marker chooser and the
animated TECHNO preview also bypass caching. Popups and confirmations draw
live; the cache does not alter performance artwork, resolution or audio.

A host SDL dummy/software draw-and-flush benchmark (10 warmup frames, median
of 200 frames per unchanged view, no readback/presentation) measured:

| View | Direct | Cache enabled |
| --- | ---: | ---: |
| VINYL Settings | 1.134 ms | 0.182 ms |
| MIXER Settings | 0.556 ms | 0.180 ms |
| CAMERA Settings | 1.201 ms | 0.197 ms |
| Browser, 1,200 files | 0.880 ms | 0.168 ms |

These host measurements establish reduced work for static views, not physical
frame latency, audio fidelity, scratching feel or resolution of the earlier
input-age spike. No hardware was accessed or updated; physical validation and
overall release acceptance remain pending. The existing manual's illustrated
control flows remain applicable; its recorded source provenance stays historical.

All **798 host tests** and **798 native Debian 12 ARM64 Python tests** pass.
The retained `--curvature-review` source build passes every required native
signal/gesture, ABI/GIL, source-publication/cache, startup-graphics and application
workflow gate. The final geometry-snapshot correction changes Python only;
all 798 native tests and the production two-deck workflow were repeated after
it, including exact Settings RGB comparisons with prepared artwork/native marker
geometry. Native source and artwork inputs were asserted unchanged before
updating the source-built package. These are software fixtures, not physical
controls, delivered-audio or touch-latency observations.

Package verification passes for **502 runtime members**, identity
`91b42f0379865609108f9835cc4e405abed614c3b875926301f01fd99e6b300a`.
Against `8320ddc9…`, it adds `menu_cache.py` and `state_writer.py`; only
`cutglass.py`, `file_browser.py`, `session_app.py`, licensing and build provenance
otherwise change. All native libraries, decoder/model/runtime and artwork are
byte-identical. Independent MIT display/encoder modules remain unchanged.
The installed instrument and its saved data remain untouched.

The local runtime audit passes: two repacks are byte-identical with the same
identity, current application modules match the package, and reinstallation
preserves synthetic settings/recording/userdata plus custom launcher metadata.
Licensing, source-lock and whitespace checks pass. The 679-file source-only
export and final audit are generated from committed HEAD, retaining the existing
physical acceptance gates and `release_accepted: false`. Generated packages,
reports, caches and raw logs stay outside source commits.

## Deck 2 double-time report and BPM scheduling — 2026-12-19

The owner reports approximately 118 BPM while the automatic field reads about
234. Read-only inspection pins the actual playing Deck 2 file, independently
of browser selection and subsequent playlist advancement. Nominal pitch is
zero and RPM is 33⅓; the installed automatic estimate is 234.074651 BPM.

The production version 4 hybrid analyzer, run on the physical GR-2 over that
same complete 353.219833-second source, returns **117.026889 BPM**, confidence
0.774681. Its 23 regions require 22 model requests, with zero failed requests;
wall time is 168.727544 seconds. Separate 0/60/120-second windows return
117.100092 / unknown / 117.039617, with combined estimate 117.054505. These
checks establish agreement with the owner's approximate tap for this source,
not universal beat-level correctness. Individual regions still include a
234-BPM interpretation; whole-track evidence resolves the reported example.

The old installed application is measured in its unchanged combined SILVER,
FULL-quality, vertical-left-monitor performance view, both decks playing,
with the screensaver kept inactive. Valid 25-second intervals give median
39.471824 FPS with beat counters off and 39.149878 FPS with counters on after
analysis; corresponding median rolling p95 frame times are 32.712519 and
33.101361 ms. A separate warm-on interval gives 39.232858 FPS. Every interval
advances output/analog capture and adds zero xruns/recoveries. A concurrent
headless complete-track analysis workload yields median 26.909012 FPS and
61.116481 ms p95, also without audio xruns/recoveries. This is a separate
additional workload, not an isolated measurement of the installed detector's
own scan. The 39-FPS off/on intervals follow playlist advancement: their
subsequent automatic value is 166.018554 BPM, whereas the concurrent-analysis
interval retains the original source's 234.074651 BPM. The 39-versus-27
comparison therefore cannot establish an analysis-induced FPS loss. The
settings-view interval from an initially unsuccessful toggle is excluded; it
is not comparable performance evidence.

Source changes place the two FILE tempo threads and LIVE counter on the first
originally allowed CPU when four-CPU separation is available. Decoder children
and the model-pool thread inherit the mask. Model startup respects inherited
and noncontiguous allowed masks and the separation opt-out, independently of
nice permission. Missing/denied scheduling support remains nonfatal. The
musical classifier, model, audio callbacks and reconstruction are unchanged
relative to the preceding version 4 candidate. The earlier installed version
uses the preceding detector; installation of the hybrid supplies the beat-level
correction for this report.

All **801 host Python/native tests pass** with the prepared source-derived
artwork path. An initial run without that path fails only missing generated
artwork prerequisites; the correctly configured complete run passes. Focused
source-tempo, placement and model tests pass; license and whitespace checks pass.
The complete pinned native Debian 12 ARM64 build also passes all 801 unit
checks and required native/workflow/graphics gates, producing intermediate
502-file bundle `28f75038…`.

The running intermediate app reaches the complete **117.02688917115925 BPM /
0.774681178961079 confidence**, identical to the separate whole-source check,
with 28 completed model jobs and zero failures (this total also includes the
preceding source before the target was cued). A 204.098204-second protocol-driven
window while scanning advances 9,748,088 output and 9,748,144 analog frames,
with zero xrun/recovery deltas. It includes a controlled 10.2-second model-only
pause/resume to investigate contention and is therefore exploratory timing,
not an uninterrupted scan benchmark. Its median FPS is 24.637129 and median
rolling p95 is 63.854629 ms; it contains transient double-time provisional
readings before whole-track consensus. After full completion, a separate
25-second interval gives **39.227130 FPS / 31.804740 ms p95**, zero new
xruns/recoveries. CPU placement alone does not remove first-scan contention.

The follow-up persists only completed results in a 32-entry, fingerprinted and
analyzer-versioned application cache. Cache tests cover restart reuse without
decoding, source/version invalidation, corrupt/nonfinite/oversized entries,
atomic all-or-nothing loading, write failure with usable RAM results, and
exclusion of provisional/transient results. All **805 unit checks pass in the
native builder**; repeated actual decoded-file/session/migration/rendering
workflows pass with prepared artwork. A first standalone workflow invocation
without that artwork path fails its generated-art prerequisite; the correctly
configured rerun passes. The incremental Python integration verifies every
source lock, permits only `source_tempo.py`, its tests and documentation to
differ from the passing full build, and retains every native/model/artwork
source and runtime member unchanged except build provenance. It produces
**`f7f5386aab075d913db7e4d93216c41ea314f07e294486567d62f020e9dc0479`**,
archive SHA256 `7288047ade3353d4e17c499c85cc1e7de1f122cb10c03d6f7f285593653bfbda`.
Its 502-file bundle verifies, matches present application sources, repacks byte
identically and preserves fixture data/custom launcher metadata on reinstall.

Physical installation of both candidates preserves all **14 protected user
files**, with saved preferences byte-identical across installation. The complete
production estimate is fingerprint-checked and migrated using the new cache
writer; it is not a manual BPM override. The final install and an additional
application reopen both recover AUTO **117.026889 BPM** with zero model jobs
and no model process. The latter advances 193,488 output / 193,528 analog frames
in its measured interval, adding zero xruns/recoveries. The cache is 648 bytes;
both decks play, Deck 2 stays selected and the combined view is restored.
Previously unseen/changed sources still require a first scan and may show
provisional metre changes and temporary FPS reduction. Broader listening,
physical feel and overall release acceptance remain open.

The final cached build's original-source, model-free 25-second interval gives
**27.469448 FPS / 50.961296 ms rolling p95**, with 1,176,376 output / 1,176,352
analog frames and zero xrun/recovery deltas. Thus removing repeated inference
does not by itself fix this performance view's approximately 27 FPS. The earlier
39.227130-FPS completed-source interval occurred in a later section; it must
not be used as a matched before/after improvement. A screensaver-consumed
Settings wake led to another excluded toggle attempt. The final matched
on/off comparison explicitly wakes the screen and checks Settings before
toggling; unverified toggle intervals are excluded.

Two final sequential 20-second intervals on the original source, with the
screensaver inactive, give **27.759035 FPS off / 28.375680 FPS on**; median
rolling p95 is 51.091407 / 49.874500 ms. Output advances 981,584 / 972,416 frames
and analog advances 981,588 / 972,356 frames respectively; all xrun/recovery
deltas are zero. AUTO restores 117.026889 BPM with no model requests/process.
This supports no material cached-BPM frame-rate penalty in this view. The
remaining roughly 28-FPS rendering limit is **unresolved**, independently of
the fixed beat-level reading and avoided repeat analysis. No first-scan FPS
improvement or general rendering fix is claimed.

After retrieving diagnostics, both completed physical task folders are removed.
The final app runs exclusively from its installed release; the persistent tempo
cache, installed releases, settings and deliberately saved recordings remain.
Final status retains AUTO 117.026889 BPM, both decks playing, Deck 2 selected,
combined view, no model process and zero output/analog/USB xrun counters.

## Shared rendering optimization — 2026-12-19

The owner requests source optimization across modes while the physical GR-2 is
temporarily unavailable. No instrument access, installation, live audio capture
or physical control/touch test occurs in this task. The installed `f7f5386a…`
release remains unchanged. This section separates numerical/source checks from
pending instrument FPS, latency, listening and interaction acceptance.

The shared GPU UI now batches ordered opaque rectangles and font triangles
through the existing font texture's unused opaque patch. A fixed 163,800-byte
buffer and bounded replay metadata preserve draw order without sorting; clip,
opacity, target, native-line and other geometry boundaries flush the stream.
Large solid runs retain packed integer SDL rectangles, including a 9,600-cell
case, and software rendering keeps its previous path. Long text has no truncation
or spacing change. A failed geometry call replays through existing rendering;
an aborted menu paint discards queued primitives before restoring its target.
The adapted renderer and its new support module retain MIT terms, with updated
component hashes/notices and bundle rejection of missing integration code.

The original and candidate pixel paths match exactly in the tested software SDL
and offscreen OpenGL ES 2 runs: mixed colors and overlaps, fractional text,
random positive/zero/negative rectangles, nested clips and opacity, buffer overflow,
long strings, fallback replay, menu paint states, control guide and idle updates.
The menu matrix covers SILVER/PAPER/8BIT/TECHNO, all 14 Settings pages and three
navigation levels, plus guide frames. Idle tests retain blank, deterministic Life
progress and the bouncing-record drawing path using generated test texture data.
These are offscreen software/backend checks, not physical display evidence.

An initial native test run exposed differences between SDL versions: zero and
negative rectangle dimensions and the existing geometry-versus-copy text fallback
do not rasterize identically across backends. Degenerate rectangles now keep
that backend's previous rectangle API, and fallback is compared against the
previous fallback itself. The corrected checks pass on both tested SDL versions
and offscreen OpenGL ES 2. Assertions are not relaxed to tolerate changed pixels.

Recording actual UI-function submissions (without GPU timing or audio/input
devices) gives:

| Repaint path | Prior draw calls | Batched draw calls |
| --- | ---: | ---: |
| Performance readouts, monitors OFF | 32 | 6 |
| DJ EQ overlay | 20 | 3 |
| Utility overlay | 12 | 3 |
| Mixer cards | 32 | 2 |
| Live audio Settings | 79 | 7 |
| Control guide | 411 | 304 |
| Tap Tempo popup | 23 | 14 |
| File browser | 43 | 1 |
| Life generation | 2 | 2 |
| Blank saver | 1 | 1 |

These count uncached repaint construction. Existing cached menus already copy
one retained target on a cache hit; those frames must not be assigned the repaint
speedup. Solid-run paths preserve their compact submission count. Animation and
waveform sampling are not reduced. `tools/count-ui-submissions.py` reproduces the
recording-backend count; it deliberately excludes native record meshes, waveform
reduction and instrument timing.

Native retained meshes now evaluate each referenced corner once before emitting
the unchanged triangle order. Atlas mapping retains its intermediate float
rounding. Curved PERFORMANCE shading omits only corners that its original coarse
mesh never uses; FULL still evaluates all corners. Fixed emitter/view terms are
precomputed separately from angle-dependent material slopes. The fixed native
cache grows by 390,004 bytes; original shape data, profile assignments, vertex
counts, pixels and signed-angle behavior are retained.

Before/after libraries built with the same compiler/flags compare **12,960
byte-identical vertex cases** on each of the workstation and native ARM64 build
platforms. The matrix covers direct style, production atlas and curved surfaces,
all 18 retained themes, both decks, three record sizes, black/material variants,
both qualities, two cameras and five phases including reverse, wrap and large
angles. Synthetic illumination maps are used; no owner recordings are involved.
The native build-platform process-CPU medians over five alternating-order samples
and 200 calls per sample are:

| Compute path | Prior µs/call | Candidate µs/call | Speedup |
| --- | ---: | ---: | ---: |
| Retained PERFORMANCE | 19.301670 | 9.827295 | 1.96× |
| Retained FULL | 47.667085 | 20.967290 | 2.27× |
| Curved PERFORMANCE | 135.340420 | 54.593960 | 2.48× |
| Curved FULL | 169.583335 | 128.935625 | 1.32× |

These are compute-only comparisons, excluding GPU submission, display timing,
audio and input. They cannot establish GR-2 FPS or end-to-end responsiveness.
`tools/benchmark-graphics.py` and BUILDING.md document reproduction against a
complete prior source revision. Original application profiles and mesh detail
are preserved; no performance gain is obtained by changing quality mode.

All **815 native unit checks** pass, including the added renderer and packaging
regressions; nine pixel/batching checks additionally pass under offscreen OpenGL
ES 2. The host suite preceding the final compatibility correction passes 812
checks, and the final nine renderer checks pass on the host. Native compilation,
2,160 curvature cases and generated/cached graphics checks pass. An unchanged USB
cue wall-clock FIFO assertion failed on initial gate attempts; pre-change and
candidate diagnostic builds and an unmodified candidate recheck subsequently
pass all six finite-FIFO cases. No production cue/audio code or assertion is
changed. The required native/workflow gates are repeated unchanged; final build
and packaging results follow below after completion. This intermittent observation
must not be presented as physical cue reliability evidence or a proven timing fix.

A final Python-only integration restricts the encoder-bank opacity copy to its
known padded 198×115 panel bounds: 22,770 copied pixels rather than 614,400,
a **96.3% reduction in that composite's copied area**. It retains the full-size
render target, clearing and every visible panel pixel; other opacity groups
retain their prior full-canvas compositing. Fractional-alpha, opaque and hidden
states across the tested palettes, banks and EQ types compare exactly against
the prior full-canvas path. Offscreen/empty bounds preserve exception propagation
and restore the canvas. This is a bandwidth/work reduction, not a measured FPS
claim. Final native unit/backend/workflow results are recorded below.

Final native source checks pass **817 tests in 39.909 seconds**, followed by all
**11 offscreen OpenGL ES 2 renderer tests in 6.900 seconds**. The decoded shared
session, cached/direct Settings pixels and all-layout migration/rendering workflow
pass again with the final Python panel integration. The unchanged native/audio/
file/gesture gates pass in the repeated full gate run, including the USB cue FIFO
assertion. The final candidate integrates only the checked Python rendering and
panel changes plus test/license/documentation metadata after that native build;
native/model/artwork source hashes remain fixed. Hardware FPS, physical control
feel, touch and listening remain pending; no installation is performed.

Final queue-failure coverage also verifies that failure during a pending UI flush
preserves the next textured-quad, native-mesh or additive-mesh fallback instead
of calling a disabled geometry function. After these guards, **818 native unit
checks** and all **12 offscreen OpenGL ES 2 checks** pass. This supersedes the
preceding 817/11 checkpoint; the native C build and required gates remain unchanged.

The verified final 503-file source-built candidate is
`6b452af177d69dd85875b557d55f057b09685f26ff123b75f2e3d602fdc7d655`,
archive SHA256 `ad74d4e0b522ba2de01817b93ad7d93ce7a5a883bc93df5deede72d4f39d46b0`.
Its installer/packaging audit confirms present application-source matching,
byte-identical repacks and fixture data/custom-launcher-entry preservation on
reinstall. Against the hardware-verified `f7f5386a…` baseline, all **411**
artwork, saver, startup-cache, decoder and model-related members are byte-identical,
including the retained native normal arrays. Only the rendering modules, renderer
helpers inside `libcutglass.so`, separate curvature library and license/build
metadata change, with `ui_batch.py` added. Audio/input source paths are unchanged.
The final source export includes the later validation notes; runtime provenance
records the actual checked build snapshot. Physical FPS and interaction remain
pending, and no claim is made that every mode will run at a specified FPS.

## Physical rendering deployment — 2026-12-19

**Installed and finitely tested on the physical GR-2.** Source commit
`d185b4305a8e05e5842afd1bdadfef10c4bc6eba` is deployed as verified 503-file
release `6b452af177d69dd85875b557d55f057b09685f26ff123b75f2e3d602fdc7d655`,
replacing `f7f5386aab075d913db7e4d93216c41ea314f07e294486567d62f020e9dc0479`.
The preceding immutable release remains available. The archive SHA256 is
`ad74d4e0b522ba2de01817b93ad7d93ce7a5a883bc93df5deede72d4f39d46b0`.

Before deployment, source locks/licenses and committed-source export matching
pass. The supplied native source-built runtime matches the present application
sources, verifies, repacks byte-identically and passes fixture reinstallation/
custom-launcher-entry preservation. This session uses that already validated
native build; it does not claim another fresh compilation or repeat of all
818 unit checks. On-device verification and installation pass, preserving
preferences byte-for-byte at the installation boundary. All 16 protected files
(saved application/user files and launcher integration) retain their hashes.
Temporary preference changes exist only for the finite check; original
preferences are restored from process memory without creating an operational
user-data backup. Reopening waits for fresh status from the requested runtime,
then restores the original view, selected deck and transport intent.

The following before/after observations use SILVER, DETAILED scopes, original
camera/mix/playlist settings, Deck 1 playing and Deck 2 stopped, with the saver
disabled. Combined view covers all six monitor layouts in both quality modes;
single-deck checks use FULL with VERTICAL LEFT. Each row is the median of four
fresh status FPS reports after a settling interval. These are sequential finite
workloads with ongoing file playback, not identical-phase frame captures,
randomized repeated trials, comparisons between quality modes, or a guarantee
for every scheme/source/camera. The application reports no active model request
at the sampled endpoints. Layout/menu transitions and package verification are
outside these reported measurement windows.

| View | Quality | Monitor layout | Previous FPS | Installed FPS | Change |
| --- | --- | --- | ---: | ---: | ---: |
| Combined | PERFORMANCE | HORIZONTAL | 29.69 | 32.89 | 10.8% |
| Combined | PERFORMANCE | HORIZONTAL STACKED | 35.13 | 38.87 | 10.6% |
| Combined | PERFORMANCE | VERTICAL LEFT | 34.57 | 38.20 | 10.5% |
| Combined | PERFORMANCE | VERTICAL RIGHT | 34.65 | 37.76 | 9.0% |
| Combined | PERFORMANCE | VERTICAL L/R | 35.06 | 37.86 | 8.0% |
| Combined | PERFORMANCE | OFF | 43.19 | 48.38 | 12.0% |
| Combined | FULL | HORIZONTAL | 31.98 | 34.28 | 7.2% |
| Combined | FULL | HORIZONTAL STACKED | 32.61 | 34.48 | 5.7% |
| Combined | FULL | VERTICAL LEFT | 40.70 | 43.35 | 6.5% |
| Combined | FULL | VERTICAL RIGHT | 40.64 | 43.46 | 6.9% |
| Combined | FULL | VERTICAL L/R | 40.72 | 43.23 | 6.2% |
| Combined | FULL | OFF | 50.60 | 55.58 | 9.9% |
| Deck 1 | FULL | VERTICAL LEFT | 53.58 | 57.08 | 6.5% |
| Deck 2 | FULL | VERTICAL LEFT | 42.22 | 45.64 | 8.1% |

All 28 measurement intervals advance output and analog capture with **zero new
reported xruns or recoveries**. USB capture supplies zero frames throughout;
this session does not validate live USB reception or the disconnected USB
headphone device. A further 60-second simultaneous FILE-playback interval
advances output by 2,918,928 frames and analog capture by 2,918,960 frames, again
with zero new reported xruns/recoveries. These counters do not establish
listening quality, analog signal fidelity or touch-to-output latency.

Protocol-driven checks on the physical application pass Settings hierarchy/value
navigation, file browser navigation/return, guide opening with LIVE CONTROLS OFF,
and guide closing. Native screenshots of combined performance, browser and guide
are inspected for obvious rendering corruption; no defect is observed. No
recordings or personal screenshots are included in source deliverables.

A separate protocol-fed five-contact check holds three contacts on Deck 1 and
two on Deck 2, moves them, releases one contact while both decks remain held,
cancels the remaining Deck 1 contacts without releasing Deck 2, then releases
Deck 2. Contact/held state clears correctly and output continues with no new
reported xruns/recoveries. This exercises the real running application/backend
through its input protocol, **not the physical touchscreen**, panel wiring,
physical kernel overflow/disconnection or owner-operated control feel.

Owner listening, actual touch/knob/fader feel, broader scheme/camera coverage,
long-duration/full-memory operation and overall release acceptance remain open.
The preceding source-phase evidence remains historical; this session closes its
finite installation/rendering comparison gate, not all instrument acceptance.

Final on-device hashing verifies all **503 installed runtime members** against
their manifest. The application closes cleanly and the completed task directory
is removed, retaining installed releases and saved user data. At the owner's
request, an orderly system poweroff is issued after the checks pass; SSH closes
from the remote host and a subsequent connection times out.

## Frame-pacing source changes — 2026-12-20

**Implemented and source-validated; physical appearance/feel and smooth-frame
acceptance remain separate.** Baseline is source `d185b43` and installed runtime
`6b452af177d69dd85875b557d55f057b09685f26ff123b75f2e3d602fdc7d655`.

The encoder legend retains one startup-allocated 2,457,600-byte transparent
target. Its cache key follows displayed rows, palette, bank/type and location;
opacity remains live. Whole-window coordinates retain SDL's rasterization,
while copies sample only the 198×115 padded panel. Full opacity, outer clips
and unavailable targets retain direct drawing. Cache misses/edits, hidden
panels, errors and clip restoration are covered.

Readout compositing now copies disjoint monitor lanes plus enabled full-width
lower bars, retaining every original sample/label/pixel. VERTICAL LEFT with both
bars samples 131,200 instead of 614,400 pixels. Layout flags are latched for a
frame so concurrent input cannot select different paint/copy regions. The
combined-view opacity fixture now paints actual lane/bar bounds, instead of an
artificial full-canvas overlay; its six original fixture failures exposed that
outdated assumption. Assertions still require the expected blended pixels in
overlays and unchanged scene pixels outside them. A separate direct-versus-
bounded test compares every pixel of 576 frames in **288 cases** across all six
layouts, both styles, four bar combinations, two palettes and three opacities,
with WAIT/end/cue/gain feedback. No mismatch tolerance was introduced.

The UI-only source-waveform reducer visits stereo samples together and uses
ARM64 NEON for pairs of frames, including odd-start/tail handling. Original
column intervals, interpolation, quantization and locked source snapshots
remain intact. The scalar path remains available on other architectures.
The native waveform gate passes 1,687 random/finite-edge range cases against
scalar min/max plus its existing source-window, signed-scroll, cue, wrap,
missing-history, fractional-zoom and omitted-live-stream checks. A separate
before/after whole-waveform matrix covers 120 window/column/head/live-stream
cases with equal output hashes (`1050195569508245942`). Compute-only native
ARM64 timings at 400 columns are 63.286→27.473 µs for 65,536 frames and
31.617→14.846 µs for 32,768 frames. These are isolated process-CPU observations,
not instrument FPS, audio latency or sustained frame guarantees.

Validation performed:

- All **822 unit checks** pass on the workstation and native Debian 12 ARM64
  builder. After the final layout latch, the nine opacity checks and the native
  decoded two-deck application workflow pass again.
- All **16 offscreen GLES2 unit checks** pass: twelve existing UI checks, three
  legend-cache checks and the readout comparison. The legend matrix covers all
  nineteen schemes, both banks, multiple opacities and modifier/edit cases.
- Native waveform, graphics, retained pressing (432 cases), lamp/strobe (912
  cases), engine, session-core and session-I/O gates pass.
- Startup-cache comparison passes 86 complete uploads and 1,448 native draw
  cases. Decoded two-deck routing, adoption, Settings-cache RGB, persistent
  playlists/selection, migration and all monitor-layout workflows pass.

No scheduling/interpreter-call experiment is included: those trials did not
establish a repeatable improvement. No asset, mesh-quality, DSP, mapping or
touch-path change is made. Physical within-session comparisons and the final
verified installation are recorded separately; this source record does not
close the owner's frame-drop complaint or claim a locked 60 Hz renderer.

## Frame-pacing physical comparison and deployment — 2026-12-20

**Installed and finitely checked on the physical GR-2. Frame spikes and owner
acceptance remain open.** Runtime source `9846e00` is installed as verified
503-member release
`f6e8e35fe0ffb40937acf977605793d6525daf3789165cbe51c2f5bbe6a96cfd`;
bundle SHA256 is
`5ea073b695e38c55b96bb9fda84cce2eb40bfa2d5aa0ffffa568cc33267b06d0`.

This is an incremental native Debian 12 ARM64 source build of the application
library and changed Python modules, retaining matching previously source-built
decoder/model/curvature and artwork inputs. It does not claim another clean
compilation of those unchanged dependencies. All other application native
sources and headers match the preceding provenance lock. The
new bundle changes eight members (five Python modules, application library,
license-boundary inventory and provenance); the other **495 members are byte-
identical**, including every artwork/startup/model/decoder member. Source export
matches committed HEAD, and runtime verification, byte-identical repackaging,
fixture reinstallation and custom-launcher-metadata preservation pass.

All required native/workflow gates from `tools/build.py` are exercised. The
first complete attempt fails the timing-sensitive `finite_fifo_start` cue
assertion. Both before/after diagnostic builds then pass all six FIFO cases,
and the unchanged candidate cue gate passes again, without relaxed assertions.
The remaining native, reconstruction, controller, decoder, publication,
prefetch, replacement, queue and two-deck application gates pass. Retain the
initial failure as a finite wall-clock validation limit; these fixtures do not
validate a connected physical USB cue device.

The following comparisons toggle the three changes together within one running
application, using source-built old/new waveform functions with unchanged
engine layout. They retain FULL, DETAILED, VERTICAL LEFT, 44.49% opacity, saved
camera/size, scheme artwork and source files. Each row summarizes six fresh
one-second reports after a twelve-second settling interval; the application's
240-frame reporting windows overlap. Order is sequential except that 8BIT runs
the optimized path first. Both decks are loaded in FILE mode, but per-row motor
states are not retained, so this is not a controlled simultaneous-playing
matrix. Source passages/rotation phases and other background work are not
identical. No sampled model request is active in these final ten windows.

| Scheme / pass | Baseline FPS | Optimized FPS | Baseline median p95 ms | Optimized median p95 ms | Baseline max ms | Optimized max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ORBITAL, early | 32.27 | 40.50 | 42.98 | 32.43 | 67.87 | 43.91 |
| SUGAR | 37.35 | 40.84 | 35.27 | 31.80 | 49.99 | 41.09 |
| 8BIT, reverse order | 38.42 | 42.18 | 34.24 | 30.13 | 45.35 | 46.76 |
| TECHNO | 40.78 | 44.12 | 31.84 | 29.23 | 41.28 | 43.66 |
| ORBITAL, repeat | 46.30 | 50.27 | 24.69 | 23.03 | 32.70 | 31.04 |

Most pairs improve FPS 8–10%. The larger early ORBITAL gain must be interpreted
alongside the substantial baseline variation during this session. Median p95
improves in each pair; worst-frame maxima do not. All comparison endpoints
retain zero reported output/analog/USB xruns. These observations neither prove
all-scheme sustained performance nor close the visible frame-drop complaint.

The owner's separate-core question is checked against source and the running
instrument: graphics/UI is already pinned to CPU 2, native output to CPU 3,
capture to CPU 1 and optional analysis to CPU 0. Five two-second samples show
82.96–85.06% main-thread CPU use, 4.71–6.64% run-queue wait and about 49–55 FPS.
Other app threads may still run on CPU 2. A separate physical A/B/A/B test
excludes eleven such threads from that core, preserving native audio-worker
and analysis masks. Baseline/isolated FPS is 49.09/49.45 and 49.24/49.38;
run-queue wait falls from 5.97/6.23% to 4.45/4.76%, but tail timing is
inconsistent (the second max rises 32.94→38.84 ms). Original masks are restored;
no affinity, priority or Python-switch-interval change is shipped. Parallel
frame preparation or a renderer process remains an architectural experiment,
with image fidelity, snapshot ownership and input/display latency still to
validate; a spare-core switch is not an established fix.

Installation preserves the hashes of all **16 protected data files**,
byte-preserves preferences at the update boundary, and preserves
launcher JSON metadata. Both old and new release member manifests verify.
Normal launcher reopening uses the new immutable release and restores the
latest owner state: ORBITAL/FULL, Deck 2 view/focus, Deck 1 playing and Deck 2
stopped. The earlier runtime remains available for comparison.

A subsequent **61.87-second** normal installed-runtime check retains both FILE
modes and that transport state. Output advances **2,960,128 frames**, analog
capture **2,960,124 frames**, with zero new reported xruns/recoveries on all
three streams. USB capture supplies zero frames, so LIVE USB reception and
disconnected USB cue remain unverified. Median reported FPS is **48.41**, its
sampled range is **40.39–50.60**, median reported p95 is **25.93 ms**, and the
largest reported frame is **46.83 ms**. No sampled model request is active.
This is finite scheduling/counter evidence, not listening, analog quality,
complete touch-to-output latency or smooth-60-Hz acceptance.

Protocol-driven Settings/browser opening and return pass with original view
and focus. A native 1024×600 performance capture is inspected without observed
new rendering corruption; its camera cropping is the retained saved framing.
Actual panel/touch operation and owner visual/feel acceptance are not newly
established by these protocol and image checks. No recordings or personal
screenshots are included in source deliverables.

Final hashing verifies all **503 members of each of the old and new releases**.
Completed task staging/captures/diagnostics and its generated bytecode are
removed. Installed releases and saved user data are retained; the normal
updated application and launcher remain running, without trial wrappers or
libraries mapped from the task work folder.

## Stable-FPS follow-up — 2026-12-20

Owner priorities now permit simplifying vinyl artwork after retiring detailed
monitors. Rendering changes are Python-only; native audio/DSP and retained
curvature sources match the source lock of the preceding source-built release.
The normal clean native build remains the documented primary workflow. This
incremental validation reuses the matching source-built engine, decoder, model
and prepared assets while replacing the changed Python integration.

- Removed detailed stereo traces/grids, alpha accents and the style selector.
  Native solid mono envelopes retain either channel's peaks in four-pixel groups;
  both vinyl-quality modes read fresh per-deck windows. Layout, gain, timing,
  marks, source/wait/end/BPM feedback and shared opacity remain available.
- PERFORMANCE replaces curved vinyl lighting with flat rotating source albedo,
  retaining a fixed lamp reflection and sharp separate labels. FULL retains its
  curved renderer; TECHNO's complete photographic record is unchanged.
- Exact per-deck surface and strobe caches retain only the last geometry. Packed
  floating-point inputs distinguish signed zero, and keys include native function,
  camera, angle, theme/deck, black override and quality. TECHNO scratch storage is
  independent. The fixed lamp/base is reused across flat-record rotation; returning
  from FULL invalidates it. Cached outlines retain the original arithmetic/points.
- The stable top parameter header gains a separate bounded 2,457,600-byte target.
  Its key includes palette, selected deck/scene, focused parameter, displayed
  values and live-edge feedback. Geometry cache additions total 651,200 bytes.

Initial physical trials used ORBITAL, the saved camera, VERTICAL LEFT, 65,536-frame
windows and opacity 0.4449072297567816, both FILE decks loaded, Deck 1 playing and
Deck 2 stopped. Native-cache byte comparisons reported zero mismatches. Repeated
FULL windows measured 48.07 / 48.26 FPS (median reported p95 26.99 / 27.53 ms);
flat PERFORMANCE measured 54.58 / 54.50 FPS (p95 25.10 / 24.39 ms). All four
windows advanced main/analog frame counters with zero added reported xruns or
recoveries. These are sequential finite trials, not matched playback phase or
proof of continuous audible program material. Header caching was added later.

A temporary startup attempt failed because the staging folder lacked the native
runtime resource. A subsequent attempt found no launcher UI. Resource links and
a controlled launcher restart corrected the setup. Neither failed attempt is
playback stability evidence. Temporary SDL GIL-retention trials showed small,
variable gains and are not part of the production changes.

The unchanged native source gates pass, including native waveform/graphics,
engine/session, scratch/motion/audio checks and decoded two-deck application
workflow. Startup cached/uncached preparation matches across 86 texture uploads
and 1,448 native draw cases. The native ARM64 unit suite passes 827 tests before
the header cache addition; the workstation's 826-test pass precedes the final
strobe-cache test, which also passes separately. Offscreen native GLES2 readout
comparison passes; the workstation SDL backend does not support that renderer.
The first ARM64 unit attempt omitted the starting profile from its temporary
source fixture and raised three missing-file errors; including it yields the
827-test pass. Header and final deployment checks remain pending.

Final header checks pass all 830 unit tests on the workstation and native ARM64
builder. The native offscreen GLES2 cache checks pass all six tests, including
exact header pixels across schemes, deck/scene changes and parameter edits.
The final flat mesh restores the original spindle above the albedo; its cache
checks pass separately. Startup cached/uncached preparation is repeated with
that mesh and retains all 86 / 1,448 exact comparisons. A direct rerun of the
decoded workflow initially omitted the artwork environment variable; its missing
prepared-asset error is a test invocation failure, not a playback result.

The final decoded workflow passes when invoked with its required prepared-art
path. The manual is regenerated as 44 searchable pages with 40 outline entries,
automated text bounds pass, all five contact sheets reviewed and the affected
settings table inspected at readable size. The reviewed PDF SHA-256 is
`222d9f97f7ef17c2b5d28346e56e70c2b1657bb965c75b722d19f38295a1d036`;
this is source-rendered documentation, not a physical walkthrough.

Opaque-overlay trials retain the normal opacity preference in source and show
57.98 / 57.64 FPS versus 49.15 / 54.21 with the saved semi-transparent overlays;
all report zero added xruns/recoveries. Short comparisons have substantial
startup/workload variation. A later source-profile snapshot identifies both
file-cache workers as idle after filling, following earlier substantial CPU use;
settled playback must be distinguished from this startup work. The five-theme
sweep uses opaque overlays temporarily; FULL remains optional and opacity is
still adjustable.

The subsequent CPU-placement trial alternates normal masks with low-priority
background tasks constrained to the analysis CPU. Early normal windows measure
47.06 / 50.16 FPS against constrained 53.98 / 57.66 FPS. Later windows converge
at 58.47 / 58.44 as background work decreases. The first pair's background CPU
work is 386 versus 284 ticks; later normal/constrained windows both use about
201 ticks. This is a changing startup workload, not an identical-workload causal
measurement. All six windows retain zero added reported xruns/recoveries.
Production applies best-effort analysis-core placement specifically to file
loader/cache workers and their decoder children, preserving small CPU masks,
explicit opt-out and denied-placement fallback. Initial audio/DSP is unchanged;
cache throughput and startup playback still need the final installed check.

The five-theme prototype sweep (ORBITAL, SUGAR, 8BIT, TECHNO, PAPER, with repeated
ORBITAL) retains zero added reported xruns/recoveries in all twelve windows.
Both FILE decks run in the final six windows. Those range 51.86–59.96 FPS;
settled ORBITAL reaches 59.96 FPS, median reported p95 17.50 ms and maximum
25.81 ms. Earlier windows remain slower and individual maxima reach 59.60 ms.
No automatic tempo-model request is active in these windows. This identifies
real improvements and remaining cold-workload/tail limits, not universal 60 Hz.

A final PERFORMANCE refinement omits TECHNO's extra slow reflection, retaining
its complete photographic record, calibrated size and marker radius. FULL keeps
that reflection. Its exact fixed platter/lamp geometry gains a bounded 47,280-byte
cache; earlier statements retaining both reflection passes describe the initial
prototype. Controls/manual descriptions are updated accordingly. The revised
manual has 44 pages, passes geometry/searchability checks, and its changed pages
13 and 25 are inspected; SHA-256
`af5bff48d14a28404db5dff6960f7a6a5d0f6d243b6b8aa950ffc753b37cf4f1`.
Final unit suites pass all 833 tests on both hosts, including file CPU fallback,
mono peak retention, exact caches and the TECHNO quality tradeoff. The final
native decoded workflow passes. Recompiling the unchanged engine in the native
Debian 12 ARM64 builder produces a byte-identical shared library to the preceding
source-built release. Final deployment remains pending.

### Moving-playhead prefetch correction

Source inspection isolates an avoidable background load: while the native cache
is partially filled, `wanted_end` follows every small playhead advance. Tiny
forward gaps always took priority over the still-missing past half. Each new job
still decoded/encoded its preroll. The worker could prepare hundreds of redundant
small windows before reaching full capacity and the normal margin/idle policy.

The correction defers a tiny forward job while missing history can fill the
cache. Full-sized forward work, last-space/clip-boundary work, native capacity,
published samples and the existing full-cache margin are retained. The native
regression moves the source head 10 ms during every cache encode: the corrected
worker fills both sides in four jobs in the counted run (bound: five) and idles;
the preceding implementation
requires 402 jobs in the negative-control run and fails the bounded-job assertion.
The original stationary three-job fill and one-job movement checks still pass.
Sixteen file-control/timeline unit checks and the native decoded two-deck workflow
also pass after the correction. Final quality and installed checks follow below.

## Installed performance follow-up — 2026-12-20

Source `7256868` is installed as release
`d003c298d9e056f0deb9e24779190dd96ca101306e164f2e7b9ae9aa55838296`,
503 verified members. Bundle SHA-256:
`288e59bc901a8ffdd8ec44fb1cf90c5b076657126f79c035df952abbbec8927b`.
The installer preserves all 16 protected files and preferences byte-for-byte at
its boundary, plus custom launcher metadata. Reopening uses the normal installed
entry, saved camera, ORBITAL, Deck 2's view/focus and Deck 1 playing / Deck 2
stopped. Rendering choices are then deliberately changed through the real UI
protocol and saved: PERFORMANCE, SIMPLE and overlay opacity 1. The MONITORS page
and SCHEME shortcut are restored without changing the scheme. No DSP parameters,
audio buffer or shared volume path are changed for FPS.

After the prefetch correction, sequential ORBITAL comparisons with both decks
playing show PERFORMANCE at saved opacity 0.4449 reaching 59.44 FPS / median
reported p95 17.46 ms. Opaque PERFORMANCE reaches 59.94 / 17.36 ms, maximum
25.04 ms. The later FULL comparison reaches 55.84 / 21.74 ms; early FULL windows
are slower during initialization. All preserve zero added reported xruns and
recoveries. These changing startup windows justify retaining the lower-cost
configuration for the installed stability check; they are not matched-phase
controlled experiments.

The installed check runs 214.17 seconds with both FILE decks playing, saved
VERTICAL LEFT layout, 65,536-frame scope windows and the above rendering choices.
Each phase is sampled for about one minute after an eight-second settling period;
rows summarize the app's overlapping 240-frame rolling reports, not a raw trace.

| Phase | Median FPS | Sampled FPS range | Median reported p95 | Largest reported frame |
| --- | ---: | ---: | ---: | ---: |
| ORBITAL | 59.94 | 59.68–60.00 | 17.30 ms | 26.93 ms |
| TECHNO | 59.70 | 58.97–59.94 | 17.63 ms | 37.46 ms |
| ORBITAL | 59.45 | 58.55–59.94 | 19.32 ms | 36.48 ms |

Overall median reported FPS is 59.70 (58.55–60.00 sampled), median reported p95
17.64 ms, maximum 37.46 ms. Main output advances 10,294,456 frames; analog capture
advances 10,294,468, with zero added reported xruns/recoveries on every stream.
USB receives no frames in this FILE workload; that is not USB input validation.
Minimum observed lookahead is 15.68 / 15.91 seconds, and all sampled playback
heads stay inside their caches. No automatic tempo-model request is active.
Ordinary cache refills occur within the run; the later phase has higher tail
cost despite remaining near 60 FPS. Isolated long frames are not declared fixed.

Protocol-driven Settings/browser return preserves view/focus. The native frame
is inspected: both mono monitor lanes, labels, controls, markers, top values and
lower bars remain visible/readable at the saved camera. This is a physical
capture plus protocol check, not manual panel/touch or listening acceptance.
Transport is restored to Deck 1 playing / Deck 2 stopped, selected Deck 2,
ORBITAL. The final manual is rebuilt for source `7256868`: 44 searchable pages,
40 outline entries and bounds pass; only revision/provenance changed from the
reviewed layout. PDF SHA-256:
`37e8d85eb6439f171e1b0ec081988e95c7b6a2c84cd19f9ca1df20dfc6fd7554`.

Source and runtime release audits pass: current Python sources match the runtime,
source lock and licenses verify, source-only export matches committed HEAD,
repacking is byte-reproducible, and a synthetic reinstall preserves data/custom
metadata. The native engine was rebuilt and byte-compared; unchanged decoder,
model, artwork and curvature inputs retain their preceding source-build hashes.
A local incremental helper initially expected an unpacked manifest already
removed by packaging; reading it from the verified preceding archive corrects
that helper. This is not a failure of the distributed installer/build scripts.
Final hashing verifies all 503 members of each of the new and both retained
releases (1,509 files), with no extra release files. The active process uses the
normal installed release, graphics/UI affinity is CPU 2, output CPU 3 and both
capture workers CPU 1. No temporary bootstrap is running. The saved renderer
choices verify, the task work folder is removed and the normal application stays
running with restored transport intent. The final committed source additionally
passes all 833 workstation unit checks after the prefetch correction.

## Circular vinyl and frame pacing — 2026-12-20

The owner reports incomplete ORBITAL, INDUSTRIAL, SUGAR, 8BIT and RISOGRAPH
records, unrealistic grooves, and imperfect circularity in FULL too. Inspection
of the retained source albedo/light images shows radial reconstruction seams
and platter contamination. The replacement native startup material uses an
analytical circular coverage mask, low-contrast concentric detail, the existing
vinyl color palette and a separate fixed scene-light field. It is a visual
approximation, not a measured PVC BRDF or simulated audio groove. The old source
PNGs and their approval provenance are retained unchanged. Approval does not
transfer to this new material.

PERFORMANCE restores the complete lit reduced mesh (4,638 vertices including
its lamp contribution); FULL retains 10,398. Labels/controls and calibration
are unchanged; linear sampling keeps the vinyl mask smooth even in pixel-art
schemes. TECHNO restores its separate slow reflection in PERFORMANCE too.
The fused shader evaluates a shared corner once and expands the original
triangle stream without a second color rewrite. Production uses
`-fno-math-errno`, without fast-math. 4,752 native synthetic comparisons with
the retained scalar reference preserve every output byte for all themes,
decks, record sizes, black modes, qualities and eleven signed/stopped angles.
An independent 360-case comparison against the installed old binary also
passes on the physical instrument. Its summed thread CPU time is 314.00 ms
before and 237.39 ms after; this microbenchmark is not a whole-frame speedup.
Retaining Python execution during native shading calls did not show a reliable
frame-rate benefit and is not shipped.

The circular-material native gate checks solid interiors, empty exteriors,
reflection/quarter-turn symmetry and valid/invalid light preparation. The
opaque encoder legend now uses its existing bounded cache at full opacity.
Eight legend/header tests pass software and offscreen GLES pixel comparisons
across palettes, banks, modifiers, opacity, edits and failure paths. These are
software pixel checks, not physical display/touch evidence.

The physical render comparison uses both FILE decks playing, the saved camera,
opaque mono monitors, and the five requested themes in FULL then PERFORMANCE.
Only render snapshots override theme/quality; saved choices are preserved.
Each phase waits eight seconds then samples eight reports about 1.05 seconds
apart. Native renderer markers confirm the requested material/theme/quality.
Screenshots are taken after measurement. The measured phase medians are:

| Scheme | FULL FPS | FULL p95 ms | PERFORMANCE FPS | PERFORMANCE p95 ms |
| --- | ---: | ---: | ---: | ---: |
| ORBITAL | 59.43 | 18.47 | 59.69 | 17.63 |
| INDUSTRIAL | 59.45 | 18.87 | 59.82 | 17.61 |
| SUGAR | 59.45 | 18.85 | 59.70 | 17.85 |
| 8BIT | 59.44 | 18.06 | 59.94 | 17.46 |
| RISOGRAPH | 59.47 | 18.28 | 58.74 | 20.96 |

All ten phases have zero added output/analog/USB reported xruns or recoveries;
output and analog frame counters advance. The largest observed frames are
40.55 ms in FULL and 53.36 ms in PERFORMANCE. Ten physical captures show complete
records with clean circular boundaries in calibrated coordinates. These are
finite rendering/counter checks, not a claim of locked 60 Hz, audible fidelity,
touch alignment, scratch feel or owner acceptance. Active model inference and
all possible workloads are not established by this comparison.

Earlier diagnostic-only runs are excluded: mutable input-history iteration and
non-atomic configuration reads crashed test hooks, and stale launcher command
selection invalidated some trials. An assumed scheme shortcut targeted the
last-used quality editor instead; FULL was restored and subsequent scheme
comparisons use render-only snapshots. These issues are outside the packaged
application. Only runs with verified candidate markers are tabulated above.

The required decoded file pipeline repeatedly exposed an inherited out-of-cache
seek failure with a five-second cache. When forward demand is smaller than one
CHUNK, prioritizing backward history on an empty window leaves the head outside
it. The next pass resets/discards that work; one diagnostic records 865 epochs
while still loading. Empty windows now fill forward through the head first.
The new regression reaches the complete cache with exactly one reset and then
idles; the preceding implementation fails its negative control. The original
decoded file pipeline passes after the fix. Existing moving-head prefetch still
finishes in four jobs and idles; no native cache capacity or sample changes.

Native Debian 12 ARM64 validation passes 835 Python tests, required native
input/audio/motion/graphics gates, circular/curvature checks, decoder quality,
publication/prefetch/decoded pipeline, replacement, queue and session pipeline
checks. Application C libraries and prepared artwork/startup caches are rebuilt.
Unchanged source-built decoder/model/ONNX Runtime inputs are reused only after
bundle checksum verification and matching dependency build-source hashes.
This is an incremental source build, not a clean dependency rebuild. A physical 5 / 1 / 5 / 1 ms Python thread-switch comparison gives FULL FPS
medians 59.45 / 59.45 / 59.55 / 59.69 and reported p95 medians
18.35 / 18.32 / 18.44 / 18.35 ms, with zero added reported audio xruns/recoveries.
This does not show a repeatable scheduling improvement, so the existing Python
interval is retained. Physical normal-release installation is recorded below.

### Normal installed runtime and cleanup

Committed application source `05f6367` produces the locally source-built release
`4475f9a1cf5f08cdbc3bf45cfa8dd0196889cefcc40085e77dc8b3d7847e9ee0`
with 503 verified files. Bundle SHA-256:
`0d46e9550feef4062b14674631ab0e958767f2ba4e74a981605d859ae85b14f5`.
The local runtime audit verifies every member, matching application modules,
reinstallation/data preservation and byte-identical repackaging. The source
export matches committed HEAD, with 689 source/art/build/documentation files.
These packaging checks do not substitute for the native checks above.

Physical installation preserves all 16 protected data files byte-for-byte at
the installation boundary, including preferences, and preserves customized
launcher metadata. The normal entry opens the new release without diagnostic
bootstrap/hooks; the circular-PVC marker and actual scheme/quality are checked.
Readiness is 9.87 seconds in this launch. Startup/cold-cache frame reports are
excluded from the settled comparison. Both real FILE decks then run through
these normal saved-setting choices, using explicit Settings UI selection:

| Scheme | Quality | Phase median FPS | Median reported p95 ms | Largest reported frame ms |
| --- | --- | ---: | ---: | ---: |
| ORBITAL | FULL | 59.69 | 17.73 | 26.58 |
| INDUSTRIAL | FULL | 59.45 | 18.17 | 50.84 |
| SUGAR | FULL | 59.20 | 19.85 | 37.67 |
| 8BIT | FULL | 59.45 | 19.67 | 26.58 |
| RISOGRAPH | FULL | 59.33 | 19.77 | 28.50 |
| TECHNO | FULL | 59.45 | 18.55 | 26.33 |
| ORBITAL | PERFORMANCE | 58.75 | 19.71 | 43.96 |

Each phase waits eight seconds then samples eight reports about 1.12 seconds
apart; both decks play throughout. FULL phase medians span 59.20–59.69 FPS,
with median 59.45 FPS and median reported p95 19.11 ms. Refills differ across
phases; the later PERFORMANCE sample is not a controlled quality-only speed
comparison. Isolated long frames remain, so stable locked 60 Hz is not claimed.
The sample intervals contain 3,030,800 advancing output frames and 3,030,756
analog frames; all reported stream xrun/recovery counters remain zero, including
at final cleanup. USB capture is not streaming in this check. Minimum observed
file lookahead is 16.17 / 15.82 seconds. No listening, scratch feel, touch timing
or active-inference acceptance is inferred from these counters.

A normal combined-view physical capture shows both complete ORBITAL surfaces
under the existing read-only overlays; nominal record radii, calibration and
camera are retained. The final state is ORBITAL, FULL, black override OFF,
selected Deck 2/single view, SIMPLE monitors at opacity 1, Deck 1 playing and
Deck 2 stopped. Last-used Settings target is restored to VISUAL QUALITY.
The final process uses the normal installed entry. Its main thread is on CPU 2,
output on CPU 3, and analog/USB capture workers on CPU 1. All four retained/current
release manifests verify (2,012 files), with no extra files. Task staging,
captures and diagnostics are removed; installed releases and saved data remain.

The 44-page searchable manual is regenerated for application revision
`05f6367`; updated pages 13 and 25 are visually inspected, with margin/outline
checks passing. PDF SHA-256:
`e4666fbe36a8551ba16b90f7bd8efacf178c7dcb09e4937d4329fd3560589655`.
Its UI illustrations remain explicitly source-rendered synthetic examples;
this update does not close the separate physical manual-walkthrough gate.

## Uniform NOIR-sized record labels — 2026-12-20

The owner requests the same small paper-label size for every scheme, comparing
NOIR with larger DUB labels. One shared radius now follows the existing NOIR
rule: `min(50 mm, record radius / 2)`. The label texture's transparent gutter is
accounted for, so its visible paper radius matches the intended physical size.
The original per-deck label pixels and source-extraction measurements remain
unchanged. Main rendering, palette previews, marker previews and label-relative
marker placement share the rule. Record radii, calibration, touch geometry,
chassis, controls and audio DSP are unchanged.

TECHNO keeps the complete original record photograph. Its 12-inch embedded
label already matches; smaller discs reuse the existing cached paper texture
above the smaller baked label. This introduces no extra texture or upload,
and no extra pass at 12 inches. Its thumbnail is projected within the same
360 mm frame as the other schemes; marker previews use the actual photo.

Native Debian 12 ARM64 validation passes 838 Python tests. The projection
regression exercises all 19 themes, both decks and the 7/10/12-inch geometries,
checking visible paper dimensions, matching marker radius and unchanged camera
state. Separate checks cover Settings/marker preview sizes and the photographic
preview frame. All native C/header source inputs match the preceding verified
source-built release; the native libraries are unchanged. Generated/cached
startup graphics are compared separately; no asset regeneration is needed for
this presentation-only change.

The physical before check uses the owner's actual DUB/FULL combined view,
selected Deck 1, both FILE decks playing. Camera/scheme/quality stay unchanged
through 12 reports about 1.05 seconds apart: median reported FPS 53.30,
reported p95 25.00 ms, maximum 67.02 ms. Output and analog counters advance by
631,168 / 631,096 frames, with zero added reported xruns/recoveries. This records
the current workload; it does not replace the preceding task's differently
configured measurements or establish locked 60 FPS. Normal updated-runtime
validation follows after installation.

### Normal installed label-size update

Application source `1549568` is installed as 503-file release
`b20ce7d2188a95c67f1820be954246940af888cf2688ec52a63abdb698e01b46`.
Bundle SHA-256:
`276fc774c169f466232e4ff948efa9f02dc3a6e070aadb3f1e070aadff63506f`.
The local audit verifies every member, matching application sources, preserving
synthetic sentinels on reinstall and byte-identical repackaging. The source
export matches committed HEAD. This is a Python presentation update with
verified reuse of unchanged source-built native libraries and prepared assets;
no native/audio/session implementation is changed or freshly recompiled.
Native startup comparison passes 86 texture uploads and 1,448 draw cases,
byte-for-byte across generated/cached processes. The complete native-host
Python suite passes 838 tests.

Physical installation verifies 503 files and preserves the 16 protected files
byte-for-byte at the install boundary, plus launcher customization. The normal
entry opens the new release. Deck 2 is initially stopped after reopening;
playback is explicitly re-armed to reproduce the captured two-playing-deck
workload, preserving the selected Deck 1 and combined view. This is transport
setup for the comparison, not a label-size or audio-restore fix.

After settling, twelve reports about 1.05 seconds apart in the owner's DUB/FULL
combined view give median reported FPS 58.25, reported p95 20.52 ms and maximum
29.65 ms. Scheme/camera/quality/view remain stable within each before/after
sample. The new interval advances output/analog by 578,992 / 578,964 frames,
with zero added reported xruns/recoveries. Earlier baseline: 53.30 FPS,
p95 25.00 ms, maximum 67.02 ms. These finite samples do not isolate background
file preparation or prove a causal performance gain from smaller labels;
no locked-60-Hz or listening claim is made.

The matched physical captures show the smaller DUB A/B paper labels with their
original artwork, centered on the same spindles and surrounded by the same
vinyl/cases. All other themes and the smaller TECHNO-disc overlay are covered
by software projection/preview tests; they are not separately claimed as
physically accepted. Both physical decks use 12-inch geometry in this check.
Final context is DUB/FULL, combined view, selected Deck 1, both FILE decks
playing. Audio counters remain clear at cleanup. All files of the current and
four recent retained releases verify (2,515 files), with no extra files in those
five releases. Older installed releases and their existing caches are left
untouched. Task artifacts are removed; settings, recordings and installed
releases are retained.

The 44-page searchable manual is regenerated for application revision
`1549568`; updated pages 13 and 25 are visually inspected, with margin/outline
checks passing. PDF SHA-256:
`9a5c46a4cc2abf3af5e6c3d6a19562a7234edf22d18d4cf16db056d43e63e10a`.
The separate physical manual-walkthrough gate remains open.

## Indexed surfaces, mono peaks and polling — 2026-12-20

The implementation retains the source material, complete circular record,
labels, camera calibration, touch geometry, control meanings, capture and audio
DSP. The normal expanded vertex APIs remain supported for previews, comparison
and compatible native libraries. The performance renderer submits immutable
index streams shared between decks. Including the existing lamp, PERFORMANCE
uses 1,832 unique vertices / 4,638 indices; FULL uses 2,807 / 10,398. Index
storage is bounded at 88,000 bytes. SDL can expand indices internally; no GPU
bandwidth or FPS gain follows from vertex counts alone.

The mono path merges the existing four-column source ranges, retains every
sample/channel transient, preserves negative/positive int16 clipping and
fractional zoom, and reuses bounded per-deck output buffers. Source snapshots
retain the existing short native lock; reduction happens after unlock. The
old stereo API remains available. Native tests compare peaks and final
rectangles over nine windows, nine widths, five positions, both orientations
and five gains in LIVE and FILE, including missing history and partial cells.

The active pressing draw path now measures surface preparation/submission.
The 240-frame ring adds p99, frame counts above 20 / 33⅓ ms and stage
mean/p95/p99/max. Polling includes SDL events and native state work; reporting
includes snapshot construction and detached writer submission. Surface timings
are nested in artwork time, so overlapping stages must not be summed. Present
includes driver/vsync waiting; it is not an isolated GPU timer. Startup,
screenshots and diagnostics must be distinguished from settled rendering.

A separate nonblocking source sampling profile suggested redundant shared PCM
status/routes queries and scene projection for an empty record-contact set.
Display frames now share those two native reads between independent deck
snapshots. LEDs read fresh native transport/cue state without shared PCM
metadata decoration. Empty record-contact refresh returns after the existing
nudge/rim/pitch checks; held captures keep the original refresh/reanchor path.
New binding tests check query counts, independent heads, capture-route/xrun
metadata and the standalone status path. Existing gesture tests remain active.

### Source/native validation

- Workstation and native Debian 12 ARM64 Python suites: **844 passed** each.
- Complete required native/decoder/reconstruction/file/session workflow gates
  from `tools/build.py`: pass. The final borrowed-session workflow separately
  exercises frame-shared status and raw LED transport against native bindings.
- Indexed reconstruction matches every expanded vertex byte in **432** plain
  material cases and **4,752** fused/scalar curvature cases, including all
  themes/decks, sizes, black overrides, qualities, signed angles and wraps.
- Startup cached/generated checks retain **86** complete texture uploads and
  **1,448** native draw cases exactly.
- Application engine and retained curvature libraries are compiled from source
  with native GCC 12.2.0-14+deb12u1. Decoder, model/ONNX Runtime and prepared
  assets are reused only after checking their complete baseline manifest and
  unchanged corresponding source inputs. This is an incremental application
  source build, not a clean dependency rebuild or binary-only port workflow.
- Host AddressSanitizer/UndefinedBehaviorSanitizer waveform and curvature
  checks: pass with no sanitizer findings.

### Physical indexed pixels and initial matrix

Physical GR-2 firmware 1.8.4 / kernel 6.6.78-v8-fastgoodix+, SDL `opengles2`.
Fourteen native 1024×600 render-target readbacks match byte-for-byte between
expanded/indexed submissions: SILVER, DUB, ORBITAL, INDUSTRIAL, SUGAR, 8BIT and
RISOGRAPH, both qualities, one fixed fractional camera/angle and Deck 1. Both
paths include the fixed lamp. These establish renderer interoperability on the
instrument; they are not a new panel/touch or appearance-acceptance pass.
The readback work finishes before normal frame sampling.

Temporary diagnostic setup initially fails because a helper shadows Python's
`inspect` module. It is renamed and the launcher is restored. A subsequent
script selects the menu before boot READY and is corrected to await the ready
menu. These setup attempts do not count as playback/performance validation.
No stock filesystem is remounted and no application data backup is created.

Initial matrix: both FILE motors running, saved camera/monitor settings,
read-only scheme/quality overrides. Each phase settles seven seconds and
summarizes eight fresh status reports approximately 1.05 seconds apart.
Reported 240-frame windows overlap; rows are medians of reported FPS/p95 and
largest reported maxima. Source passages, rotation phases and background file
work differ. Phase scene identifiers were not retained, so this matrix must
not be used as controlled proof of two visible rotating records.

| Phase | Indexed | Mono | FPS | Reported p95 ms | Largest ms | Mean draw ms |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| saved-0 | False | False | 59.70 | 17.40 | 27.23 | 10.50 |
| saved-1 | True | False | 59.05 | 20.06 | 38.80 | 10.99 |
| saved-2 | False | True | 59.83 | 17.42 | 24.59 | 10.36 |
| saved-3 | True | True | 59.70 | 17.48 | 30.69 | 10.35 |
| saved-4 | False | False | 59.70 | 17.55 | 27.48 | 10.49 |
| saved-5 | True | True | 59.57 | 17.24 | 38.78 | 10.46 |
| ORBITAL-full | False | False | 59.45 | 17.59 | 30.43 | 11.42 |
| ORBITAL-full | True | True | 59.17 | 19.89 | 26.40 | 11.74 |
| SUGAR-full | True | True | 59.09 | 19.23 | 48.12 | 11.63 |
| SUGAR-full | False | False | 59.43 | 19.19 | 35.17 | 11.93 |
| 8BIT-full | False | False | 59.02 | 19.43 | 38.48 | 11.80 |
| 8BIT-full | True | True | 59.44 | 18.92 | 40.89 | 11.58 |
| TECHNO-full | True | True | 59.36 | 19.87 | 54.23 | 10.61 |
| TECHNO-full | False | False | 59.54 | 18.82 | 29.53 | 10.72 |

Indexing/mono extraction alone do not show a consistent FPS increase. Saved
PERFORMANCE surface preparation falls roughly 0.26 → 0.21–0.23 ms in the
paired observations, but submission cost/noise and other work limit the effect.
All 14 phases report zero added output/analog/USB xruns or recoveries, no active
model request, and **5,822,928** advancing main frames. Minimum sampled FILE
lookahead is **16.10 / 15.65 seconds**. USB capture supplies zero frames, so LIVE
USB reception is not established. The largest initial optimized frame is
54.23 ms. No audible-fidelity or full manual gesture acceptance is claimed.

### Combined FULL polling follow-up

The follow-up explicitly selects combined view, both FILE motors playing,
ORBITAL/FULL and the current camera/monitor settings. Only the frame-shared
status, raw LED transport and empty-contact projection changes alternate;
indexed/mono paths stay enabled. Same seven-second settle/eight-report summary
method as above; no model request is active in sampled reports.

| Phase | Optimized polling | FPS | Reported p95 ms | Reported p99 ms | Largest ms | Mean draw ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | False | 42.04 | 36.89 | 43.24 | 51.18 | 21.64 |
| 2 | True | 58.88 | 19.21 | 26.41 | 43.60 | 15.39 |
| 3 | False | 57.36 | 21.23 | 28.58 | 33.65 | 15.99 |
| 4 | True | 58.73 | 19.78 | 25.87 | 28.89 | 15.51 |

The first pair has substantial startup/workload variation and does not establish
its full difference as causal. The later pair improves reported FPS 2.4%, p95
6.8%, p99 9.5% and mean draw about 3%. Its poll stage falls 1.51 → 1.29 ms and
sampled run-queue wait 6.43 → 5.37%; these are finite sequential observations,
not a universal gain. All four phases advance **1,690,680** main frames with
zero added reported xruns/recoveries. Minimum sampled lookahead is **123.15 /
121.67 seconds**. The optimized phases still include a 43.60 ms frame. Saved
scheme/quality and pre-test transport/view/focus are restored by the script.
Normal installed startup/reopening and retained-build checks are recorded
below. No new listening or manually operated control/touch acceptance
is inferred from these protocol-driven tests.

### Normal deployment and startup sample

Committed runtime source **cc03eb6**, installed release
`2487dc5840e774ab19da5b772227889dd11b042c324df69263fd54e09a3e15b4`.
Both native application libraries recompiled from the committed source are
byte-identical to the libraries exercised by the complete native gate set.
The verified package has **504 members**. Local package verification,
synthetic-data reinstallation, customized-launcher preservation and byte-exact
repacking pass. The source-only export matches committed HEAD, required
licenses/build files and the source lock.

Controlled installation preserves all **16 protected data files** and saved
preferences byte-for-byte at the closed-app installation boundary, and retains
the launcher metadata exactly. Normal launcher entry starts the new release
without diagnostic hooks. PLAY press/release toggles the selected native motor
and the raw transport LED follows it; the original motor state is restored.
Settings and FILE browser open/close via their normal handlers, returning to
the original performance scene/focus. Controlled close and normal reopening
retain source modes, playing intent, scene and focus. Every current/preceding
release member verifies: **1,007 files** total. These are protocol-driven
application checks, not new manual panel/touch or listening acceptance.

The first 40 status reports, approximately 42 seconds after initial readiness,
retain PAPER/PERFORMANCE, combined view, selected Deck 2 and Deck 1 playing /
Deck 2 stopped. Median reported FPS is **45.07**, p95 **33.15 ms**, p99
**40.90 ms**, maximum **173.40 ms**, mean draw **19.80 ms**. Main advances
**2,084,096** frames and analog capture **2,084,064**, with zero added reported
xruns/recoveries. This early post-startup sample is materially slower than
settled rendering. There is no matched normal-startup baseline here; do not
claim a causal startup improvement or regression from this sample. Startup
cache work and frame tails remain explicit performance limits.

After the separate normal reopening, an additional **90-second settle** precedes
30 fresh approximately 1.05-second reports in that same saved setup. Median
reported FPS is **58.96**, p95 **19.25 ms**, p99 **24.16 ms**, maximum
**36.89 ms**, mean draw **13.78 ms**. Main advances **1,588,696** frames and
analog capture **1,588,740**, with zero added reported xruns/recoveries. Minimum
sampled FILE lookahead is **57.84 / 174.76 seconds**. This confirms finite
settled near-60 playback in the normal installed runtime; it does not erase the
slower startup sample, establish continuous 60 Hz or validate all schemes,
concurrent analysis, two simultaneously playing decks in this installed sample,
or delivered audio fidelity. USB supplies zero frames throughout these samples.

The normal installed application and launcher remain running, without task
modules or task libraries mapped. Completed staging/capture/diagnostic task
files are removed; installed releases, saved settings and recordings remain.
The runtime source stays **cc03eb6**; the subsequent documentation-only source
revision records installed evidence without changing application code.

Remaining performance work: investigate startup cache-publication/Python
contention and the remaining report/poll/present tails under matched workloads;
validate longer all-scheme/two-playing-deck/analysis cases before a broader
60-Hz claim. A GPU-resident surface path remains a larger architectural option,
not an implemented feature. Manual controls/touch, owner appearance/listening
and endurance acceptance remain separately open.

## Cache batching, slow-frame tracing and resident GPU vinyl — 2026-12-20

The owner requested review points 1, 2 and 5. Raw/encoded file windows now keep
owned backing-buffer views; runtime publication groups up to 8,192 frames per
Python/native crossing while retaining 512-frame native locks and epoch checks.
Prepends retain reverse adjacency; cancellation remains bounded between batches.
Worker telemetry distinguishes load/cache decode, encoding and publication.
Status construction shares its two deck snapshots instead of constructing a
third selected-deck snapshot. A 32-event, >25-ms trace records numeric stage,
worker, cache-headroom and writer context without source names or file paths.
Changed traces publish at most every five seconds through the existing writer.
The streaming JSON writer explicitly yields after short CPU budgets rather
than relying on iterencode alone to release Python execution.

The GLES2 helper uses the application's SDL-owned context and existing atlas.
It holds resident VBOs, two EBOs and at most six normal fields; camera/rotation
use uniforms. The shader retains the existing corner topology, material/light
response and texture coordinates. Saved pressings prewarm before audio starts;
cache misses on discrete material/size/theme changes may upload. CPU expanded
and indexed renderers remain for independent comparisons and automatic fallback.
TECHNO keeps its photographic path. Audio DSP, mappings, camera and touch
geometry are unchanged. Existing CPU normal caches remain, so this is not a
claim of lower total RAM use.

### Functional checks

The complete native Debian 12 ARM64 native/decoded/file/session gates pass,
including exact 432 material, 4,752 curvature and 912 lamp cases and the new
batched file publication checks. An ASan/UBSan native harness exercises staged,
forward and reverse batches of 1, 511, 512, 513, 8,191 and 8,192 frames, partial
cells, exact retained samples and stale epochs without findings. Owned-view
checks verify offset, aliasing and lifetime after backing references are dropped.

The offscreen GLES functional comparison passes **218 cases**: all eighteen
retained themes, both decks, both qualities, 7/10/12 inches, stopped/signed
angles, coloured/black materials, clip rectangles and following SDL geometry/text,
plus two window cases. Maximum mean RGB channel error is **0.000315** on a
0..255 scale, with no pixels differing by more than two levels. This is a
software functional check, not an instrument FPS benchmark.

On the physical GR-2, **34 same-input CPU/GPU cases** pass across ORBITAL,
PAPER, SUGAR and 8BIT, both decks/qualities, 7/12-inch coloured/black records,
clipping and following SDL draws, including two actual-window cases. Maximum
channel error is **one level** and no pixel differs by more than two levels.
These are native comparisons, not visual acceptance of the retained curvature.

An intermediate development candidate failed import due to an indentation
mistake. It was corrected before final validation and was never installed as
a release. Testing resumed after restoring the launcher; stock files remained
read-only. Earlier shader target-colour swizzling was also corrected before
these passing pixel comparisons.

### Initial physical CPU/GPU comparison

Both FILE motors run in explicit combined view. Each phase warms for seven
seconds and samples eight one-second reports; each report summarizes an
overlapping 240-frame window. FPS/p95/p99/draw and CPU are phase medians; maximum
is the largest reported window maximum. CPU is main-thread scheduled CPU time
as a percentage of one core. Order alternates by theme. This initial comparison
uses the first trace writer, before cooperative JSON yielding/five-second trace
publication. It exposed recurring approximately one-second stalls while cache
workers were idle; it does not isolate a universal GPU FPS gain.

| Theme / quality | CPU/GPU | FPS | p95 ms | p99 ms | max ms | main CPU % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| PAPER / FULL | CPU | 55.75 | 23.44 | 52.13 | 60.46 | 83.52 |
| PAPER / FULL | GPU | 54.28 | 25.92 | 50.09 | 77.51 | 79.29 |
| ORBITAL / FULL | GPU | 57.32 | 19.63 | 50.14 | 69.08 | 76.12 |
| ORBITAL / FULL | CPU | 55.82 | 22.68 | 51.08 | 62.14 | 83.74 |
| 8BIT / FULL | CPU | 57.32 | 21.35 | 49.88 | 56.36 | 80.76 |
| 8BIT / FULL | GPU | 57.20 | 20.75 | 48.98 | 60.96 | 72.44 |
| SUGAR / FULL | GPU | 57.43 | 20.58 | 49.67 | 52.21 | 76.21 |
| SUGAR / FULL | CPU | 55.71 | 22.37 | 51.92 | 56.60 | 83.20 |
| PAPER / PERFORMANCE | CPU | 53.58 | 25.64 | 53.44 | 66.87 | 78.67 |
| PAPER / PERFORMANCE | GPU | 55.20 | 23.87 | 54.89 | 78.41 | 80.01 |

All ten phases add **zero reported xruns/recoveries**. GPU phases perform
hundreds of resident draws with **zero mesh/normal uploads** during measurement.
FULL ORBITAL/8BIT/SUGAR reduce mean surface preparation from roughly 2.14–2.15 ms
to 0.12 ms; submission costs rise from roughly 0.58–0.63 ms to 1.37–1.47 ms.
Main CPU falls by about 7–8 percentage points in those pairs, but frame rates
and tails vary, particularly PAPER and PERFORMANCE. Long frames remain and
cannot be attributed solely to cache work or vinyl shading. No listening,
manual physical controls/touch acceptance or continuously locked 60 Hz is implied.

### Startup/cache comparison

Two fresh launches retain PAPER/FULL, the saved single Deck 2 camera, FILE on
both decks, Deck 1 playing and Deck 2 stopped. Each collects 45 reports after
readiness while workers fill the retained cache; file positions advance and
OS/file caches are warm, so this sequential pair is not a controlled cold-cache
or seek-identical benchmark. Both use the resident shader and final cooperative
writer. The 512/8,192-frame comparison changes only publication granularity;
both already use the new owned views. It does not isolate a speedup from removing
copies. Native locks remain 512 frames in both modes.

| Batch frames | Display ready s | First ready report s | Median FPS | Median p95 ms | Largest reported frame ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 9.22 | 11.10 | 47.37 | 32.24 | 102.75 |
| 8,192 | 9.30 | 11.31 | 47.86 | 32.19 | 80.18 |

Initial load publication takes **24.65 / 40.16 ms** for the two decks with
512-frame crossings and **15.04 / 14.61 ms** with 8,192-frame batches. At the
last report, the most recent cache publication takes **102.61 / 134.09 ms**
and **16.06 / 11.26 ms**, respectively. These last-job measurements overlap
different decode/encode work and are not matched-operation distributions.
A complete four-second window needs 375 versus 24 language crossings; native
lock granularity is unchanged. The batched launch reaches an idle filled cache
by the last sample, while the 512-frame launch is still preparing/publishing.
Both add zero reported xruns/recoveries. Decode/encode CPU and long frames
remain; **no total startup-time improvement or 60-Hz startup claim follows**.

Final complete Python validation: **849 passed** on the workstation and native
Debian 12 ARM64. This includes runtime GPU-failure fallback, complete shader
bundle dependencies, asynchronous bounded trace ownership and buffer-view life.
The three native application libraries will be rebuilt from the committed
source and required to match the fully gated source-built libraries byte for
byte. Model/decoder source inputs and prepared assets are reused only after
provenance/hash checks; this is an incremental application build, not a clean
dependency rebuild.

### Final writer and settled CPU/GPU comparison

After cooperative serialization and five-second trace publication, repeat
PAPER CPU/GPU then ORBITAL GPU/CPU in combined view with both FILE motors running.
The saved workload is otherwise retained. Use the same seven-second warmup,
eight reports and overlapping 240-frame summary method as above. These samples
have no active tempo-model request; the cache has ample headroom. There is no
per-frame mesh or normal upload in either GPU measurement.

| Theme / FULL | Path | FPS | p95 ms | p99 ms | max ms | main CPU % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| PAPER | CPU | 56.88 | 23.98 | 27.27 | 31.17 | 85.28 |
| PAPER | GPU | 58.44 | 20.87 | 26.60 | 30.42 | 82.60 |
| ORBITAL | GPU | 58.72 | 19.75 | 25.48 | 50.52 | 77.18 |
| ORBITAL | CPU | 58.26 | 21.22 | 26.55 | 32.35 | 86.20 |

All four phases add zero reported xruns/recoveries. ORBITAL main CPU decreases
from 86.20% to 77.18% of one core. Mean surface preparation falls 2.08 → 0.12 ms,
while submission rises 0.55 → 1.33 ms. The GPU path reduces preparation work;
its submission overhead and the remainder of the UI still consume substantial
time. Typical tails improve relative to the first trace implementation, but
one ORBITAL GPU window reaches 50.52 ms, so spikes are not eliminated. Sequential
samples include scheduling/cache variation; do not attribute every FPS or tail
change solely to shaders or infer a universal writer speedup from this pair.

The default flat (non-curvature) build also passes the same **218** offscreen
GLES cases: maximum mean channel error 0.000092, with no pixels differing by
more than two levels. This separately covers the default source-build path.
The shared hardware reference records tested SDL/GLES interoperability with
firmware/kernel context and limits; its 75-test suite passes with two expected
source-dependent skips.

### Installed release and normal entry

Runtime source **1e5be8b** is installed as the verified **508-member** release
`438a9cc67855563be425251893d9319327bab7647576ccd27e8950a258bf8304`.
The three application native libraries are rebuilt from committed source and
byte-identical to those exercised by the complete native gates. Seven unchanged
model/decoder source inputs are checked against the prior source-built runtime;
prepared assets verify against their manifest and exact startup regeneration
(86 complete uploads / 1,448 native draw cases). Bundle verification, byte-identical
repacking and reinstalling over synthetic saved-data sentinels pass. The source
export matches committed HEAD with corresponding instructions and licenses.
Generated binaries/caches and personal recordings remain outside source commits.

The physical installer preserves **all 16 protected data files byte-for-byte** at
the closed-app installation boundary and retains launcher customization. The
normal entry opens the update, without operational hooks. Saved PAPER/FULL,
single Deck 2 view/focus, Deck 1 playing and Deck 2 stopped are retained. The
PLAY action/LED, Settings and browser round trips, normal controlled exit and
reopening pass. Current and preceding release manifests verify **1,012 files**.
A native screenshot records the retained saved camera framing and visible UI;
the owner's zoom/pan can place part of the assembly outside the viewport. This
is a layout smoke check, not owner appearance/touch/feel acceptance.

The first 40-report normal-entry sample includes cache filling: median **49.13
FPS**, p95 **31.80 ms**, p99 **42.40 ms**, maximum **121.25 ms**, mean draw
**18.18 ms**, with zero added reported xruns/recoveries. After normal reopening,
wait for stable idle cache workers, then sample twelve one-second reports.
The settled saved scene measures **59.31 FPS**, p95 **18.22 ms**, p99 **23.93 ms**,
maximum **32.05 ms** and mean draw **13.04 ms**. There are **zero mesh/normal
uploads** during this sample and zero added reported xruns/recoveries across
the wait/sample interval. These are rolling overlapping windows and different
work phases; no cold-start speedup, listening, manual touch/control acceptance
or continuously locked 60 Hz is implied. Startup decode/encode and remaining
isolated long frames are still explicit performance work.

Dedicated task staging/captures/diagnostics are removed after confirming the
application runs only from the installed release. Saved context, recordings,
preferences, installed releases and normal launcher operation are preserved.
The new bounded runtime trace remains an application diagnostic feature.

## Stable source-aligned monitor waveforms — 2026-12-20

The owner reports that the monitor waveform changes shape while scrolling.
The retained native reducer groups samples into four screen columns relative
to the moving viewport, so a fixed source peak can repeatedly change height
and width as those groups move through it. The new production path anchors
rational peak groups to absolute source-sample coordinates. Their nominal
spacing is four pixels at the chosen zoom; close zoom uses individual samples.
Source motion changes screen offsets rather than the data assigned to each bin.

Each deck owns a bounded native workspace and output buffer, allocated before
audio starts (about 1.2 MB per deck). Peak bins retain both channels and the
original asymmetric int16 clipping. Complete immutable source intervals reuse
their peaks; live partial bins, cache retention, mode/source/FILE epoch, capture
rewind and zoom/width changes invalidate affected data. Only dirty source
intervals copy under the deck lock; reduction/geometry happen after unlock.
Gain and orientation change geometry immediately. No temporal peak smoothing,
new texture upload, audio DSP or callback work is introduced. Existing mono/
stereo APIs remain available for independent comparisons and older libraries.

Fractional movement uses native colored triangles with time-axis pixel coverage.
The common height of adjoining bars is opaque; only a taller extension receives
fractional coverage. Adjacent edges do not overlap alpha and darken the common
area. Existing source/cue/playhead markers, clipping, opacity, layout and
read-only touch behavior remain. The source group contract intentionally replaces
the old production screen-aligned rectangle contract; legacy APIs/tests retain it.

### Functional validation

- **850 Python tests pass** on the workstation and native Debian 12 ARM64,
  including source-grid selection, independent deck ownership and routing in
  all five visible monitor layouts. The pre-existing layout/interaction checks
  remain active. One new test fixture needed its second deck's beat setting
  initialized; the passing final suites include that correction.
- The complete required native/decoder/file/session/application gates pass.
  An initial builder test invocation omitted source artwork from its staging
  archive; it was rerun successfully with the complete corresponding sources.
- **704 native exact-peak cases** cover eight zooms, eight time-axis widths and
  eleven positions. Further checks cover stationary cache reuse, forward/reverse
  fractional translation, gain/orientation, complete opaque-core pixel coverage,
  analytical 25%/75% boundary alpha, live growth/rewind, retention/ring seams,
  and ten-billion-frame FILE coordinates and epoch changes. The final gate
  passes natively and under workstation ASan/UBSan with no findings.
- **60 synthetic SDL image comparisons pass on both software GLES and the
  physical GR-2**: two orientations, five zooms, old/new renderers and stopped/
  signed one-pixel source movement. The new renderer has **zero RGB pixel
  differences** after the expected translation. The old renderer changes
  **12,400 pixels by more than one level** over the same comparisons. These
  figures aggregate comparisons, not unique source pixels or a listening test.
  No audio, panel or touch device is opened by the synthetic fixture; the
  physical check uses the application's existing SDL-owned context.
- Exact startup graphics generation passes **86 uploads / 1,448 draw cases**.
  No vinyl/chassis/label source artwork, camera calibration or control mapping
  changes in this task.

### Physical playback comparison

ARCADE/FULL, VERTICAL LEFT, single Deck 1 view, Deck 1 playing and Deck 2
stopped in FILE. Alternate old/new twice in the same running application after
initial cache filling. Each phase warms for seven seconds, then records eight
one-second reports with overlapping 240-frame windows. Configuration remains
unchanged throughout all four measured phases; earlier owner interaction is
not used as evidence of steady-state timing. Each table entry is a median of
reported distributions, except maximum is the largest reported window maximum.
Extraction and scope drawing are separate CPU wall-clock stages.

| Path | FPS | p95 ms | p99 ms | max ms | extraction ms | scope draw ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Screen grid | 59.696 | 17.555 | 21.818 | 30.679 | 1.847 | 1.325 |
| Source grid | 59.941 | 17.169 | 18.230 | 24.216 | 0.379 | 1.291 |
| Screen grid | 59.943 | 17.225 | 19.422 | 26.026 | 1.795 | 1.331 |
| Source grid | 59.943 | 17.327 | 18.686 | 24.151 | 0.362 | 1.298 |

All four phases add **zero reported xruns/recoveries**. The principal result is
stable source shape and lower extraction cost, not a universal FPS increase:
both paths are already close to the 60-Hz refresh limit. These finite samples
do not establish listening/gesture acceptance or elimination of every frame
tail. At very short windows the source can naturally advance by a large part
of the viewport per display frame; this renderer does not phase-lock or freeze
an oscilloscope waveform. Newly arriving live samples can change a partial bin.
Owner visual acceptance of the revised scrolling remains separate.

### Normal installed release

Source **b9a74d1** is installed as the verified **508-member** release
`c0a42c86d9704563da0b343d0d8f16c308bbf37713490cfd43f6ca7ff128f636`.
The three native application libraries rebuild byte-identically from committed
source to their tested counterparts. Seven unchanged model/decoder source
inputs and prepared assets are verified incremental reuse; this is not a clean
dependency rebuild. Final graphics gates pass 86 exact startup uploads / 1,448
draw cases, 60 source-grid pixel checks and 218 retained vinyl GLES comparisons.
An interrupted artifact transfer is rejected by the source-matching audit before
installation. A replacement built from the committed source reproduces the
exact previously verified release identity. Bundle verification, byte-identical
repacking, synthetic saved-data reinstall checks, licensing and source-only
export audit all pass.

The physical installation preserves **all 16 protected data files byte-for-byte**
at the closed-app installation boundary and retains launcher customization.
Normal launcher entry, PLAY/LED response, Settings/browser round trips, controlled
exit and normal reopening pass. ARCADE/FULL, VERTICAL LEFT, single Deck 1
view/focus, Deck 1 playing and Deck 2 stopped are retained. Both decks' saved
monitor gain/window values survive the update. Current and preceding release
manifests verify **1,016 files**. The normal entry reports the source-aligned
renderer and has no diagnostic override hooks.

The first twenty normal-entry reports include cache filling: median **58.01 FPS**,
p95 **23.58 ms**, p99 **31.90 ms**, maximum **89.99 ms** and mean draw **12.13 ms**,
with zero added reported xruns/recoveries. This is separate from the settled
same-input comparison above; it does not establish a universal 59.9 FPS startup
or remove prior decode/encode and long-frame limitations. Owner visual/listening
and manual gesture acceptance remain separate from these protocol/pixel checks.
After verifying the normal application runs solely from the installed release,
task staging/captures/diagnostics are removed. Saved settings, recordings,
installed releases and the normal launcher entry remain intact.

## Published scratch references and coordinated-cut baseline — 2026-12-20

The [reference benchmark](../../SCRATCH_REFERENCE_BENCHMARK.md) records checked primary
research, exact constructed gestures, physical status observations, results and
limits. The new standalone `tests/scratch_coordination.c` diagnostic executes
the production shared mixer without audio/input devices. All four JSON rows
match exactly across strict workstation execution, ASan/UBSan and execution of
the source-built ARM64 probe on the physical GR-2. The transferred executable's
SHA-256 matches; all 33 application C/header inputs match installed provenance.
No sanitizer findings occur. Existing controller checks pass 40 cases and slow
checks pass 196 OFF/ON replays at unchanged bounds. Licensing and whitespace
checks pass.

For the declared 1× peak-speed sinusoid, the negative-to-positive delivered turn
lags its source turn by 29.354 ms. With a simultaneous 10 ms centered SHARP cut,
the 9 ms fully muted output interval ends 23.083 ms before that turn; delivered
fader gain at the turn is 1.0. Prediction OFF/ON give the same result. Moving
only the diagnostic's fader commands 28 ms later mutes the turn. This identifies
a relative record/fader timing issue; no latency policy is changed or accepted.
The worst steady slow replay still has 47.20% relative speed RMS error at
0.005×. Passing the existing bounds does not establish smooth physical motion.

Normal physical status observation spans 10.042 seconds, with 11 unique
snapshots among 20 observations: output queue 5.667–6.000 ms, median 5.833 ms,
at a saved 6 ms request. Both FILE decks use PHONO II, tracking, prediction and
HF limiting. The final baseline snapshot has no contacts; counter deltas show
no new reported xruns/recoveries/clips. The separate compute-probe interval adds zero reported
xruns/recoveries. Neither interval measures gesture-to-output latency or analog
delivery. No reference deck/recorder is available and no web audio is auditioned.

Session close confirms normal installed release
`c0a42c86d9704563da0b343d0d8f16c308bbf37713490cfd43f6ca7ff128f636`, fresh status,
both FILE decks still playing, retained pickup/prediction/tracking/HF/level
values and zero cumulative output xruns/recoveries. Task staging and diagnostics
are removed from the device. Application DSP/settings and stock files are not
changed. Musical/reference listening and physical touch timing remain open.

## Smooth support surfaces and circular TECHNO grooves — 2026-12-20

Source implementation and normal physical deployment are complete. Eight
illustrated schemes select the already present 2048px common support mat/metal
rim. Their first 30 base vertices retain the previous geometry and coverage
margin; only support UVs change. Original themes and TECHNO retain their existing
base. Source chassis/label art, strobe styles, vinyl/touch geometry and audio DSP
are unchanged. CPU, indexed and resident-GPU paths select the same support.

TECHNO's separately prepared record atlas uses a source-derived radial colour
profile plus quiet concentric microgrooves. A preserved core reaches normalized
radius 0.36, with a blend to the circular field by 0.39. Each of three prepared
designs retains 26,252 core pixels exactly and all alpha bytes. All 12,278
annular squared-radius groups per design have zero within-radius RGB difference,
including geometrically distinct same-radius points. Original screensaver record
and reflection hashes remain unchanged. The added atlas is 3,145,728 bytes,
loaded before playback; both qualities and Settings use it. No texture generation
or additional platter pass occurs per frame.

**Functional checks:** 852 Python tests pass on workstation and native Debian
12 ARM64. Complete required native/decoder/file/session/application checks pass.
The 432 native platter cases verify common-base UVs, conservative geometry and
exact expanded/indexed reconstruction; the workstation ASan/UBSan build has no
findings. All 4,752 curvature comparisons retain exact scalar/fused/indexed
vertex bytes, with the independent reference changed only for the intentional
support UV selection. The initial reference mismatch was caught before release.
The documented pinned builder dependencies resolved an initial missing SDL
development header; no dependency was installed on the instrument.

Exact startup verification passes 86 complete uploads / 1,448 draw cases;
60 retained monitor-pixel cases pass. All 218 retained CPU/GPU render-target and
window comparisons pass: maximum mean RGB channel error 0.000315 on 0..255,
with no pixel differing by more than two levels. These software comparisons
do not establish physical FPS or owner appearance acceptance. A normal native
TECHNO screen capture preceded the update; its camera/framing remain owner-set.

### Committed source and installed result

Runtime source **4c101c0** produces verified **509-member** release
`03a8ca0a3579fe794d3a72aadcd5278bf56a12f1c98cd577d44208669cccbbd3`.
Engine, curvature and GPU libraries rebuild byte-identically from committed
source to their fully gated counterparts. Regenerated saver/TECHNO files match
the tested output exactly. Seven unchanged model/decoder source inputs pass
provenance checks; theme/startup assets are retained verified outputs. This is
an incremental source build, not a clean dependency rebuild. Runtime audit passes
verification, deterministic repacking and reinstall over synthetic saved-data
sentinels. Source-only export matches committed HEAD with corresponding licenses
and build files.

The physical installer verifies the complete package before closing the app.
At the closed-app boundary, all **16 protected data files** remain byte-identical
and launcher customization survives. The first early transport assertion runs
before deferred FILE restoration has finished; it is an incomplete checkpoint,
not accepted evidence of restored transport. A second verified reinstall records
fresh context and waits for loaded files and matching transport before accepting
normal entry. It retains TECHNO/FULL, Deck 1 view/focus, Deck 1 playing and Deck 2
stopped. The normal application reports the new circular atlas and supplies a
native 1024x600 screenshot. The owner-set camera remains free to zoom/pan and
crop the scene; no geometry change or recenter is used to hide a shape problem.

After an idle-cache observation and five-second wait, twelve one-second reports
with overlapping 240-frame windows give median **59.9436 FPS**, median p95
**17.0719 ms**, median p99 **17.4228 ms**, largest reported frame **18.6600 ms**
and median mean draw **6.5679 ms**. The full wait/sample interval advances
2,213,792 output frames and 2,213,812 analog-capture frames with **zero added
reported xruns/recoveries**. USB capture does not advance. This is an observed
normal workload, not a fixed-input before/after comparison. The capture has
Deck 1 playing, Deck 2 stopped and the crossfader at Deck 2: it does not establish
audible playback quality. No new listening or manual touch/control acceptance
is claimed. A proposed short 8BIT capture is skipped by the active-context guard;
no parameter is changed for it. Other schemes' numerical/render comparisons
remain distinct from the physical TECHNO capture.

Session close verifies all **1,017 files** across current/preceding release
manifests, the normal installed entry, fresh status and zero cumulative output
xruns/recoveries. Dedicated task staging/captures/diagnostics are removed.
Preferences, saved recordings, existing
releases, normal launcher operation and stock read-only files are preserved.

## Single/two-deck zoom transitions — 2026-12-20

Runtime source **bfffb86** extends the existing 240 ms view slide to single/
combined transitions. Each independent combined camera uses eased screen-centre
movement, geometric zoom and an interpolated integer clipping rectangle.
Rendering and input use the same ephemeral pose; saved cameras remain unchanged.
Rapid retargets preserve the visible pose and clipping, repeat selection/focus
changes retain the transition, and Settings/Help cancel it.

**Source checks:** all **857 Python tests** pass on native Debian 12 ARM64,
including 109 focused view/router/menu/guide checks. Coverage includes both
single-deck destinations, independent combined zoom/pan, exact endpoints,
intermediate inverse touch, clipping, rapid retargets, repeated navigation,
focus changes, modal cancellation and two held contacts with independent release.
Existing all-layout fit tests now wait for the transition to settle. Early
workstation discovery used incomplete/stale prepared artwork and failed unrelated
asset checks; the complete verified runtime artwork resolves those failures.

All required native audio/decoder/file/session/application gates pass, alongside
86 exact startup uploads / 1,448 draw cases, 60 monitor pixel cases and 218
CPU/GPU texture-target/window comparisons. Maximum mean RGB channel error is
0.0003153 on 0..255, with maximum individual channel difference 1. Engine,
curvature and GPU libraries rebuild byte-identically from committed source.
Unchanged source-built model/decoder dependencies, prepared artwork and startup
caches are retained after manifest and corresponding-source checks. This is an
incremental native source build, not a clean dependency rebuild.

**Packaging and installation:** verified release
`fdaf7abfe685e0953f453cebcf0943a32e1cce7df5c3cf55b0428edbaf851c84`
contains **509 manifest-covered files**. The runtime audit checks present app
sources, deterministic byte-identical repacking and reinstall preservation over
synthetic saved-data and customized launcher sentinels. Source-only export
matches committed source with corresponding licenses/build files. Physical
installation preserves all **16 protected data files** byte-for-byte at the
closed-app boundary and preserves launcher customization. Application entry
uses the normal installed launcher command.

The initial readiness assertion incorrectly expected pre-close play states to
return automatically and timed out. Source inspection confirms the existing
session constructor starts Deck 1 playing and Deck 2 stopped; play state is not
serialized by the existing preference writer. No preference file was replaced
to work around this. Normal panel actions explicitly restore the original
Deck 1 stopped/Deck 2 playing states. The later close/reopen check independently
confirms the same default startup behavior, verifies restored files/cameras/view,
and again restores the original play states through panel controls. Automatic
transport persistence is not claimed or added by this change.

**Physical protocol checks:** normal WIN, MIX and FIL actions reach Deck 1,
both decks and Deck 2 with matching focus. Six native 1024x600 captures show
intermediate and settled poses for these transitions. Saved single cameras
intentionally retain the owner's existing close framing; the settled combined
view retains complete paired tables and its centre split. This capture pass is
separate from timing because readback and screenshot writes can stall frames.

A separate **32-switch** pass produces **14 distinct one-second reports** using
overlapping 240-frame windows: median **56.8323 FPS**, median p95 **24.8714 ms**,
median p99 **29.1710 ms**, largest reported frame **53.5990 ms**. Output advances
629,448 frames and analog capture 629,404 frames with **zero added reported
xruns/recoveries**; USB capture does not advance. Before installation, ten static
combined-view reports gave median **55.0941 FPS**, median p95 **25.5783 ms**,
median p99 **38.8300 ms** and largest reported frame **81.9519 ms**, also without
added reported xruns/recoveries. These workloads differ, so the numbers do not
establish a performance improvement, a universal frame-time bound or locked
60 Hz. No delivered-output listening or manual finger/held-gesture acceptance
is inferred from counters, captures or injected panel actions.

Original RISOGRAPH/FULL, combined view, Deck 2 focus, both cameras and original
play states are left in use. Normal reopening is verified. Current/preceding
release verification covers **1,018 files**; both immutable releases remain.
Dedicated physical task staging/captures/diagnostics are removed. Saved settings,
recordings and launcher customization are preserved; stock OS mounts are not
changed. Owner visual acceptance, physical held-touch/gesture feel and broader
pacing remain open.

## Settings and file-browser motion — 2026-12-20

Runtime source **78b820d** adds Settings entry from the right/exit to the right
and file-browser entry from the top/exit upward. Entry uses a restrained back
ease over 320 ms (small overshoot followed by settling); exit uses a smooth
200 ms slide. Independent panel positions preserve rapid reversal and direct
Settings/browser transitions. Ordinary page/folder/focus changes retain their
current panel pose. Menus keep their complete 1024x600 geometry at rest.

Two startup-allocated ARGB targets add **4,915,200 bytes**, excluding driver
allocation overhead. Live decks draw behind moving panels. Settled menus and
performance keep their existing drawing paths: no extra composition pass is
added at rest. This preserves uncached Settings window rasterization, which
can differ slightly from texture-target rasterization. Outgoing snapshots copy
controller values and browser navigation/selection under the existing state
lock, with SDL painting outside the lock. Failed/unsupported targets disable
both motion and its new-touch guard, retaining the direct compatibility path.
New contacts during motion remain blocked independently until release/cancel;
existing captured releases still route normally. Input loss clears guards.

**Source/native checks:** all **870 Python tests** pass on the workstation with
complete prepared artwork and on native Debian 12 ARM64. The 104 focused checks
cover trajectories/endpoints, both axes, overshoot, monotone exit, reversal,
menu-to-menu order, same-menu focus, five independent guarded contacts, existing
releases, reset/fallback, actual tab routing, translated SDL pixels, render-target
restoration/failure and bounded storage/live-background work. Sixteen actual
Settings/browser software RGB comparisons retain exact settled pixels across
three themes and cached/uncached pages. New module/license inventory and bundle
missing-module checks are included.

Required native audio/decoder/file/session/application gates pass, alongside
86 exact startup uploads / 1,448 draw cases, 60 monitor pixel cases and 218
retained CPU/GPU comparisons. Engine, curvature and GPU libraries rebuild
byte-identically from committed source. Unchanged model/decoder source-built
inputs, prepared artwork and startup caches are retained after manifest and
corresponding-source checks. This is an incremental native source build rather
than a clean dependency rebuild.

**Release:** verified **510-member** bundle
`34afe9abe0a7822bf7363ab568f03750ee15ff8217a5489fe962e539f7934c70`
passes present-source verification, byte-identical repacking and installer/
reinstaller preservation over synthetic saved-data and customized launcher
sentinels. Source-only export matches committed source and retains required
licenses/build files. Physical installation preserves all **16 protected data
files** byte-for-byte at the closed-app boundary and preserves the normal
launcher entry. The existing app still starts Deck 1 playing/Deck 2 stopped;
original Deck 1 stopped/Deck 2 playing states are explicitly restored through
normal panel actions after installation and the separate reopening check.
Automatic transport persistence is not claimed or added.

**Physical protocol checks:** eight native 1024x600 captures show Settings
entry from the right, leftward overshoot, settled fit and rightward exit, plus
browser entry from above, downward overshoot, settled fit and upward exit.
They are inspection frames, not a continuous-motion owner acceptance result.
Rapid open/close/reopen, both menus, Settings-to-browser-to-Settings return,
and normal reopening pass on the normal installed application command.
Five injected contacts starting during Settings motion cannot select a different
editing deck when lifted after settling; all five release and leave zero held
contacts. This checks the instrument application's input-feed behavior, not
manual five-finger touch, kernel overflow or physical disconnection handling.

A separate **32-state-change** open/close pass, without screenshot readback,
produces **12 distinct one-second reports** with overlapping 240-frame windows:
median **52.7441 FPS**, median p95 **29.5345 ms**, median p99 **36.4809 ms**,
largest reported frame **55.5743 ms**. Output advances 577,792 frames and analog
capture 577,772 frames with **zero added reported xruns/recoveries**; USB capture
does not advance. This mixed FULL-quality workload does not establish a matched
performance improvement, universal frame-time bound, locked 60 Hz, audible
fidelity or manual gesture feel. Screenshot writes occur in a separate pass.

Original RISOGRAPH/FULL, both cameras, combined view, Deck 2 focus and original
play states are left in use. Current/preceding immutable release manifests verify
**1,019 files** and both releases remain. Dedicated physical task staging,
captures and diagnostics are removed; settings, recordings and launcher
customization are preserved and stock OS mounts are unchanged. Owner bounce/
visual acceptance, physical touch/gesture feel and broader pacing remain open.

## Guide motion and DJ background fades — 2026-12-20

Runtime source **0d83898** includes the guide's 320 ms bounce from the left and
200 ms exit back left, alongside a shared fade for guide, Settings and browser.
The underlying DJ view fades to black during entry and returns during final
exit. Panels keep their normal brightness. The independent smooth fade does
not inherit the positional bounce's overshoot. Reversals preserve current
brightness/position; menu-to-menu navigation remains dark. Fully black gaps skip
deck drawing. No audio DSP, camera values, sources or control mappings change.
The guide remains Controls.view=0 with its existing Help flag and inspection/
LIVE CONTROLS rules; its separate presentation key is not a new saved view.

Three startup ARGB targets use **7,372,800 bytes**, excluding driver allocation
overhead. The existing guide target reuses unchanged content during movement;
its signature covers actual rendered controls/context, theme/deck, selection,
Shift/live mode and exact crossfader position. Changes repaint it; settled guide
painting keeps the original direct window path. There is no additional fade
texture. Independent touch guards remain active through motion/fade, existing
releases still route safely, input loss clears guards, and unsupported/failing
targets retain immediate menus and normal touch handling.

**Source/native checks:** all **877 Python tests** pass with complete prepared
artwork on the workstation and native Debian 12 ARM64. The 74 focused checks
cover all three positional directions, overshoot, exits/reversals, fade endpoints
and monotonicity, dark handoffs, independent contacts, actual guide close/tab
routing, backdrop skipping, guide cache reuse/invalidation, target failures and
actual settled Settings/browser/guide RGB pixels across three themes. The
verification-only revision **054dc42** strengthens the moving-panel brightness
assertion; its 17-case native panel suite also passes against the same runtime
code. It changes no application code from the packaged source revision.

Required native audio/decoder/file/session/application gates pass, alongside
86 exact startup uploads / 1,448 draw cases, 60 monitor pixel cases and 218
retained CPU/GPU comparisons. Engine, curvature and GPU libraries rebuild
byte-identically from committed source. Unchanged source-built model/decoder
inputs, prepared artwork and startup caches are retained after manifest and
corresponding-source checks. This is an incremental native source build rather
than a clean dependency rebuild.

**Release:** verified **510-member** bundle
`5d5965c3d95e51858a66888a88a1636424e787e9e5d1ef9b24c764a7032e54db`
passes present-source verification, byte-identical repacking and installer/
reinstaller preservation over synthetic saved-data and customized launcher
sentinels. Source-only export matches committed source with required licenses
and build files. Physical installation preserves all **16 protected data files**
byte-for-byte at the closed-app boundary and preserves the normal launcher entry.
The existing app defaults to Deck 1 playing/Deck 2 stopped on startup; original
Deck 1 stopped/Deck 2 playing states are explicitly restored through panel actions
following installation and the separate reopening check. No automatic transport
persistence is claimed or added.

**Physical protocol/pixel checks:** seventeen lossless native 1024x600 frames
cover each panel's pre-open DJ view, moving entry, settled panel, exit and bounce,
plus Settings/browser and Settings/guide handoffs. They show guide left, Settings
right and browser top motion, dimmed exposed DJ pixels and full-brightness panel
contents. Selected static uncovered readout RGB components have median ratios
to their pre-open reference of Settings **0.851 entry / 0.341 exit**, guide
**0.826 / 0.428**, browser **0.658 / 0.526**. These are inspection frames at
different phases, not a measured continuous fade curve or touch/visual latency
result. A 256x4 exposed lower-left gap during Settings/browser handoff contains
only zero RGB values. Software pixel checks separately assert unchanged panel
brightness and exact settled pixels.

All panel entry/exit and rapid reversals, Settings/browser and Settings/guide
handoffs, and normal reopening pass on the installed launcher command. Five
injected guide CLOSE contacts starting during entry cannot close it after
landing, and all release to zero held contacts. With guide LIVE CONTROLS OFF,
inspecting PLAY preserves both native transport states. These are input-feed
checks on the physical application, not manual five-finger, kernel overflow or
physical disconnection acceptance.

A separate **32-guide-state-change** pass, without screenshot readback, yields
**13 distinct one-second reports** using overlapping 240-frame windows: median
**52.7170 FPS**, median p95 **33.1496 ms**, median p99 **41.6655 ms**, largest
reported frame **58.2484 ms**. Transient guide reuse records **245 hits / 33
paints**. Output advances 628,352 frames and analog capture 628,384 frames with
**zero added reported xruns/recoveries**; USB capture does not advance. Before the
fade/cache extension, guide-only release
`26843364310e4060d7a09243f8a6a69979b0bce63e068bbdf3973e750107016b`
from **8f66dba** passes the guide checks and reports 45.0233 FPS, median p95
35.6945 ms, median p99 48.7361 ms and largest reported frame 63.1997 ms in its
own 32-switch pass. These are separate workloads/time intervals, not a matched
causal comparison. Neither pass establishes locked 60 Hz, universal frame-time
bounds, delivered-output listening or manual gesture feel.

Original RISOGRAPH/FULL, both cameras, combined view, Deck 2 focus and original
play states are left in use. Current/preceding immutable release manifests verify
**1,020 files** and both releases remain. Dedicated guide-only and final-fade
physical task staging/captures/diagnostics are removed; settings, recordings and
launcher customization are preserved, and stock OS mounts are unchanged.
Owner fade/bounce acceptance, manual touch/gesture feel and broader pacing remain
open.

## Dialog/fader frame consistency — 2026-12-20

The direct DJ path previously retained the live controller while input could
open a dialog. A frame could begin in DJ coordinates and then paint the fader
using a dialog's full-width origin. Source **686553f** snapshots that controller
under the shared event lock, with SDL painting outside the lock. Existing panel
snapshots, animation trajectories, fade composition and native/audio code stay
unchanged; no added textures. The deterministic regression changes Settings,
Files or Guide after screen selection but before actual readout painting: all
three subcases fail before the fix. Settings/Files change actual readout pixels;
Guide changes the frame's Help flag. Afterward the pixels and frame state stay
fixed and the live controller retains the input for the next frame.

All **18 menu transition tests** pass on the host SDL software renderer and in
the native Debian 12 ARM64 run (the new readout regression uses GLES there).
The first full host invocation lacks prepared artwork, reporting **49 errors /
878 tests**; that is not a release pass. The complete native suite with verified
prepared inputs passes **878 tests**, all required native/file/session/application
gates, **86 startup uploads / 1,448 draw cases**, **60 monitor pixel cases** and
**218 CPU/GPU comparisons**. This is an incremental source build: all three app
libraries rebuild byte-identically; unchanged source-built dependencies and
prepared assets are verified reuse, not a clean dependency rebuild.

The verified **510-member** runtime identity is
`0cd87663a926a62a4a198e70794b0761f932c93893199962ac510f9c0be7eca4`.
Runtime auditing passes byte-reproducible repacking, data-preserving reinstallation
and matching app sources. Installation on the physical GR-2 preserves all **16
protected data files** and launcher metadata. Normal startup/reopening restores
files, cameras, monitor layout, combined scene and Deck 1 focus. Normal startup
playing is `[true,false]`; supported panel actions explicitly restore the original
`[false,true]`. No claim of automatic persisted transport restoration.

Physical protocol checks capture **24 opening/closing frames**, four timings per
direction for Settings, Files and Guide. Inspection retains panel brightness,
entry bounce, exit motion and background fade with stable exposed fader geometry.
Six exposed static fader regions match baseline pixels after a fitted uniform
black fade (brightness **0.5551–1.0**), with maximum **one 8-bit channel level**
of residual. Covered pixels and the guide's live held-Shift hint are excluded;
this is sampled-frame evidence, not proof about every display refresh. Rapid
reversals, panel handoffs and **30** additional uncaptured transitions pass,
followed by normal return/reopening and restored context. In that counter pass,
output advances **485,304 frames**, analog capture **485,272** with **zero added
xruns/recoveries**. USB advances zero; USB streaming was not exercised. Reported
median FPS **54.4902**, median p95 **27.6735 ms**, median p99 **37.2791 ms**, and
largest reported frame **54.6270 ms** do not establish universal 60 Hz, audible
fidelity, manual gesture feel or owner visual acceptance. Transition target
storage remains **7,372,800 bytes**, excluding driver overhead. Task artifacts
are removed after verifying the installed and preceding release manifests.

## Softer dialog bounce — 2026-12-20

Source **b4dc2ca** replaces the abrupt back-ease launch with quintic smoothstep
plus one bounded lobe. Entry is **400 ms**, peak overshoot **2.832%** at 75% of
entry; exit is a monotone **240 ms** glide. Both have zero endpoint velocity and
acceleration. The black fade uses monotone quintic easing at matching durations.
Directions, handoffs, bounded targets, input handling and the fader frame fix
remain. Computed at an ideal 60 Hz over 1024 px, the first step changes from
**199.734 px** to **1.999 px** and the largest step from **199.734 px** to
**105.825 px**. These are trajectory samples, not measured display refreshes.

All **879 Python tests** and required native/file/session/application gates pass
in the native Debian 12 ARM64 build, including **86 startup uploads / 1,448 draw
cases**, **60 monitor pixel cases** and **218 CPU/GPU comparisons**. All **19**
focused menu tests pass on the host and in the native run; the latter also
exercises the readout regression with GLES. Dense trajectory checks enforce
small endpoint velocity/acceleration, one bounded overshoot, exact landing,
monotone exit/fades, reversal position, contact guards and exact SDL composition.
The three native app libraries rebuild byte-identically. This is an incremental
source build with verified unchanged source-built dependencies/prepared artwork,
not a fresh rebuild of all dependencies.

Verified **510-member** release
`e67a40c493e2b716469c4c6b007b846c65114ef2bdc8e6cd3959f7eca6e59688`
is installed on the physical GR-2. Runtime auditing passes byte-reproducible
repacking, data-preserving reinstallation and matching app sources. Installation
preserves **16 protected data files** and launcher metadata. Saved files,
cameras, combined scene, monitor layout and Deck 1 focus restore normally;
startup playing `[true,false]` is explicitly returned to the original
`[false,true]` with panel actions. Normal return/reopening passes.

Physical protocol capture pass: **24 entry/exit captures**, four per direction
for Settings, Files and Guide, inspected for trajectory, brightness and fade.
Six exposed static fader regions match their stationary baseline after fitting
the uniform black fade, with maximum **one 8-bit channel level** residual;
covered pixels and the guide's held-Shift hint are excluded. This retains sampled
fader geometry and fade composition, not every-refresh or perceptual proof.
Rapid reversals and panel handoffs pass. The first late-contact fixture failed
without verifying event ages; its per-event setup could consume the intended
guard window. The precise rerun sends five contacts on one connection at
**330.120–330.484 ms** after the opening event: all remain blocked through release,
while a fresh touch after settling closes the guide. No application changes were
made for that rerun. This validates injected contact timing/ownership, not five
physical fingers or kernel disconnection behavior.

Separate uncaptured **30-switch** passes use the same saved RISOGRAPH/FULL setup
and 460/290 ms open/close holds. Previous/candidate median reported FPS is
**55.0906 / 54.9068**, median p95 **27.0885 / 27.3275 ms**, median p99
**34.3126 / 34.3662 ms**, largest reported frame **51.9634 / 61.5078 ms**.
The candidate advances **628,133 output frames** and **628,148 analog frames**
with **zero added xruns/recoveries**; USB advances zero and was inactive.
The reports are overlapping windows, not a frame-rate improvement, universally
locked 60 Hz or an audible-fidelity claim. Owner visual satisfaction/gesture
feel remain open. Transition storage remains **7,372,800 bytes**, excluding
driver overhead. Current/previous manifests verify **1,020 files** and task
staging/captures/diagnostics are removed from the instrument.

## Quick dialog slides — 2026-12-20

The owner rejects the slower bounce. Source **2390948** removes its lobe and
bounce flag/state and uses monotone **200 ms entry / 180 ms exit** with matching
black fades, zero endpoint velocity/acceleration and no overshoot. Directions,
contact guards and the fader frame fix remain. README, control reference and
in-app descriptions now say slide. The dense trajectory test enforces bounded
monotone positions, gentle endpoints and completion by the shorter deadline.

All **879 native Python tests** and required native/file/session/application
gates pass, including **86 startup uploads / 1,448 draw cases**, **60 monitor
pixel cases** and **218 CPU/GPU comparisons**. All **19** focused menu tests pass
on the host and in the native run; the latter also exercises the actual readout
regression with GLES. All three native app libraries rebuild byte-identically.
This is an incremental native Debian 12 ARM64 source build with verified reuse
of unchanged source-built dependencies and prepared assets, not a clean rebuild
of all dependencies.

Verified **510-member** runtime
`91b7877b159d2ad6e25eb076edb45ba6d3f6dece9c2dd74aa3552e06cdd056f5`
is installed on the physical GR-2. Runtime auditing passes byte-reproducible
repacking, data-preserving reinstallation and matching app sources. Installation
preserves **16 protected data files** and launcher metadata. Saved files,
cameras, combined scene, monitor layout and Deck 1 focus restore normally;
startup playing `[true,false]` is explicitly returned to the original
`[false,true]` with panel actions. Normal return/reopening passes.

Physical protocol capture pass: **24 entry/exit frames**, four per direction for
Settings, Files and Guide, inspected for straight travel, brightness and fade.
Six exposed static fader regions match their stationary baseline after fitting
the uniform black fade, with maximum **one 8-bit channel level** residual;
covered pixels and the guide's held-Shift hint are excluded. This retains sampled
fader geometry and fade composition, not proof about every refresh or owner feel.
Reversals and panel handoffs pass. Five injected contacts sent on one connection
at **130.079–130.785 ms** after the guide's opening event remain blocked through
release; a fresh contact after settling closes it normally. These are injected
contact ownership checks, not a new five-finger physical alignment test.

In a separate uncaptured **30-switch** pass on the saved RISOGRAPH/FULL setup,
output advances **482,104 frames** and analog capture **482,088** with **zero
added xruns/recoveries**. USB advances zero and was inactive. Median reported FPS
is **55.5361**, median p95 **26.5506 ms**, median p99 **36.6794 ms**, largest
reported frame **48.2216 ms**. These overlapping windows are not a controlled
comparison to the earlier slower schedule, universal 60 Hz, audible-fidelity or
owner visual acceptance evidence. Transition storage remains **7,372,800 bytes**,
excluding driver overhead. Current/previous manifests verify **1,020 files** and
task staging/captures/diagnostics are removed from the instrument.

## Shared TECHNO vinyl and startup work — 2026-12-21

Implementation replaces normal per-theme PVC/curvature setup with TECHNO's
circular grooves and its separate reflection. Other schemes retain their
original paper labels above a separate label-free version of that annulus.
The source builder preserves exact original `records`, `reflection` and
`techno-records` payloads, and all prior chassis/label startup caches. The new
`shared-vinyl` payload and 2048-pixel neutral support cache are generated from
corresponding source. No artwork preparation is moved into playback.

The former support/material atlas was 67,108,864 bytes; the new support texture
is 16,777,216 bytes, plus 3,145,728 bytes for shared grooves. Net tracked texture
payload reduction is **47,185,920 bytes (45 MiB)**, excluding driver/framebuffer
storage. Normal startup also skips the optional 85,324,948-byte curvature cache,
72 native lighting preparations in each old rendering library, and unused
reference/print preparation. This is allocation/work accounting, not measured
physical peak memory or startup-time evidence. Legacy comparison code remains.

The native Debian 12 ARM64 validation passes **886 Python tests**, the complete
required native and decoded file/session/application gates, **88 complete exact
texture uploads / 1,448 draw cases** across cached/generated initialization,
**60 monitor pixel cases**, and **218 independent legacy CPU/GPU comparisons**
(maximum per-channel difference one, no large-error pixels). The new default
surface passes **456 pixel/full-assembly cases per renderer**, on software and
GLES2, across all 19 schemes, both sides, three sizes, both targets and saved
quality/black choices. The sampled groove annulus matches TECHNO exactly;
full assemblies render with the separate retained labels and registered lamps.

Initial tests exposed missing source-test saver-asset lookup and moving shared
Settings previews conflicting with exact menu caching. Source tests now locate
prepared saver assets alongside explicitly selected theme assets, or via
`CUTGLASS_SAVER_ART_PATH`; shared Settings previews use a stable light phase.
Large software-renderer quads failed deterministic high-zoom comparisons;
bounded subdivided triangles pass those cases while GLES retains six vertices.
The complete suite passes after these fixes. This does not establish hardware
latency, manually operated control/touch acceptance or owner appearance approval.

The physical baseline uses installed release `91b7877b159d2ad6e25eb076edb45ba6d3f6dece9c2dd74aa3552e06cdd056f5`
and three ordinary warm launcher reopenings with the saved setup. App-reported
ready times are **9.760706 / 9.776349 / 9.689290 s**, median **9.760706 s**;
launcher selection to first fresh ready status is **11.401941 / 11.295041 /
11.186121 s**, median **11.295041 s**. This excludes cold power-on testing.
Transport, scheme and scene/focus are restored through supported panel actions.
A separate settled saved FULL/TECHNO single-view sample reports median
**59.695 FPS**, median p95 **17.594 ms**, median p99 **22.684 ms**, maximum
**28.625 ms** and zero added output/analog xruns/recoveries. USB streaming is
inactive. These overlapping report windows are finite scoped measurements.

### Physical deployment and comparison

Committed runtime source **e2a6eb5**, installed verified **509-member** release
`e790e8e92a7a8a81724fa9e43f452cf7d808348032a19eafc87c0b2718b21e48`.
Native application/GPU libraries rebuilt from the committed source are
byte-identical to the exercised libraries. The clean native source workflow
regenerates graphics; unchanged decoder/model inputs and their previously
source-built outputs are verified before reuse. Local runtime verification,
synthetic-data install/reinstall, launcher customization preservation, byte-exact
repacking, license checks and committed source-only export audit pass.

Installation preserves all **16 protected data files** byte-for-byte at the
closed-app installation boundary and retains launcher metadata. First normal
entry reports ready at **4.595148 s**. Three further ordinary warm launches give
ready times **4.495235 / 4.528311 / 4.573003 s**, median **4.528311 s**; launcher
selection to fresh ready status gives **5.496118 / 5.589749 / 5.592219 s**,
median **5.589749 s**. Against the three preceding baseline trials, ready time
is **5.232395 s / 53.6% lower**; selection-to-status time is **5.705292 s / 50.5%
lower**. Both use the saved files/cameras/view/focus. These warm reopenings do
not measure cold power-on. Ready means the first usable scene/status and started
audio session; background file-window preparation and analysis may continue.

A separate settled saved FULL/TECHNO single-view pass observes cache idle before
sampling. Its median reported FPS is **59.446**, median p95 **17.743 ms**, median
p99 **24.514 ms**, largest reported frame **31.402 ms** and mean draw median
**11.462 ms**. There are zero added reported output or analog-capture xruns and
recoveries; USB streaming is inactive. The baseline sample above is **59.695
FPS / 17.594 ms p95 / 22.684 ms p99 / 28.625 ms maximum**. These finite,
non-interleaved report windows do not establish an FPS improvement, universal
60 Hz, physical audio fidelity or new owner listening acceptance.

The physical paired-view pass switches through **all 19 schemes**, captures each,
and samples four status windows per scheme. Inspected native captures for TECHNO,
SILVER, NOIR, SUGAR and 8BIT, plus SILVER's Settings preview. Both records retain
their original labels and complete shared groove surface, cases, buttons, lamps,
metal mat/rim and scheme-specific strobes. The captures use the existing saved
camera framing; intentional viewport clipping remains. Source/native tests
separately cover every record size and both quality/black choices.

Settings opens/returns on SILVER and 8BIT; Files and Guide open/return using
normal handlers. Five precise protocol-injected contacts on the selected record
produce five held contacts; releasing one leaves four held; cancelling those
contacts clears only those captures. These are actions on the physical app,
not a new manual finger/alignment, physical encoder/fader or disconnection test.
No mappings or touch transforms changed.

The mixed switching/capture pass adds **5,202,384 output frames** and **5,202,356
analog frames**, with zero added reported xruns/recoveries. USB frames remain
zero. Across its per-theme median reports, FPS ranges **53.21–58.51**, median
**57.54**; median p95 is **21.448 ms**, median p99 **30.559 ms**, largest reported
frame **76.643 ms**. These windows include scene switches, screenshot readback
and dialog transitions and are not an uncaptured settled frame-pacing benchmark.

The original preference bytes are retained solely in diagnostic-process memory,
restored after controlled close, then loaded through a normal launcher reopening;
no user-data backup is created. Original TECHNO, single Deck 2 view/focus, saved
cameras/layout, FILE modes and motor intent `[true,false]` restore. Fresh status
has zero contacts. Current and preceding manifests verify **1,019 files** total.
Completed task staging/captures/diagnostics are removed from the instrument,
keeping installed releases, saved recordings/preferences and the launcher.
Owner visual acceptance and previously open sound/feel gates remain separate.

## Restore original vinyl colors with shared grooves — 2026-12-21

The owner clarifies that TECHNO reuse means groove structure/texture, not black
color. The preceding all-black interpretation was incorrect. Restore each
scheme/side's original `PRESSINGS`/`VINYL_COLORS` RGB assignment and ALWAYS BLACK
VINYL behavior while retaining the shared source-derived grooves and independent
untinted reflection. Labels, controls, lamps, geometry and DSP stay unchanged.

One additional 1536x512 neutral diffuse atlas (3,145,728 bytes) is generated in
the native builder from the exact label-free TECHNO groove field. Each side's
luminance is normalized by its nontransparent maximum, preserving its relative
radial groove profile and circular alpha. Runtime applies the existing palette
RGB as vertex color to this atlas; black uses the exact original dark atlas.
No per-scheme texture, lighting/curvature preparation or extra draw pass returns.
Settings/marker previews use the same tint/black policy with stable preview light.
This restores original color assignments; it does not claim pixel identity with
the older, different PVC lighting/material shader.

The native Debian 12 ARM64 presentation checks pass **888 Python tests**,
**89 complete texture uploads / 1,448 native draw cases** byte-identical across
cached/generated initialization, the native two-deck session/application and
Settings cache gates, and **456 color/black/assembly cases on each software and
GLES2 renderer**. Black override matches TECHNO's annulus exactly; naturally
black sides stay exact; colored sides have the expected dominant palette hue;
quality choices match at the same color. Unit checks verify every original
scheme/side RGB, white untinted reflection vertices, circular alpha and relative
normalized groove intensity. TECHNO's full records, original screensaver and
dark shared groove payloads remain byte-identical to the preceding build.

All application/retained-renderer C/C++/header source hashes match the preceding
fully validated source build. Both application libraries recompile byte-identically.
The correction changes Python rendering and build-generated diffuse artwork;
unchanged native DSP/controller/decoder gate results and pinned source-built
dependencies are retained, not represented as a new full audio-gate rerun.
Net tracked texture savings versus the old material atlas are now **42 MiB**
rather than 45 MiB, excluding driver/framebuffer overhead.

### Physical color correction deployment

Committed runtime source **d109a3e**, installed verified **510-member** release
`d0e7eaf6b5422ca4c694ca7257b6181d3b44a4471036860164b2c0c7b6cb4629`.
Committed-source library rebuilds are byte-identical to the tested native inputs.
Local install/reinstall preserves synthetic saved data and customized launcher
metadata; exact repacking, runtime/source matching, license and source-only
export audits pass. Application/art preparation remains a source workflow;
unchanged pinned source-built decoder/model inputs and native gate evidence are
verified reuse, not claimed as new DSP tests.

Physical installation preserves **16 protected data files** and actual launcher
metadata byte-for-byte at the closed-app installation boundary. Normal entry
reports ready at **4.538733 s**. Three further warm reopenings in the saved
SILVER paired view give app-ready times **4.642186 / 4.702896 / 4.616276 s**,
median **4.642186 s**. Selection-to-fresh-status times are **5.703556 / 5.703124 /
5.697668 s**, median **5.703124 s**. These finite samples retain the startup
improvement; their saved view/mixer/workload differs from the preceding TECHNO
single-view samples, so they are not a matched measurement of color overhead.
They do not measure cold power-on or completion of all background file analysis.

Physical protocol/capture checks exercise both decks in EMBER (AMBER/RUBY),
ARCTIC (IVORY/COBALT), RISOGRAPH (PRINT BLUE/RED), ORBITAL (MIDNIGHT/NEBULA),
SUGAR (ROSE/SUGAR INK), SILVER, TECHNO and 8BIT (8BIT RED/BLUE). Inspected native
EMBER and 8BIT images: the colored groove surfaces retain separate unchanged
paper labels and untinted broad reflections. Inspected the 8BIT override-on
performance frame and Settings preview: the records turn black while labels
stay colored. Turning the override off restores red/blue in performance and
both Settings/marker previews. Source/GLES/software cases separately cover
all 19 schemes, all sizes and both quality choices.

Files and Guide open/return through their normal panel handlers. The mixed
color/override/preview/modal pass adds **1,547,136 output frames** and **1,547,200
analog frames**, with zero added reported xruns or recoveries; USB frames remain
zero. These are protocol/capture checks on the physical app, not new manual
control/touch or listening acceptance, and no FPS improvement is claimed.

Preference bytes are held solely in process memory, restored after controlled
close, then loaded through the launcher. Original SILVER paired view, selected
Deck 2, cameras/layout, black override OFF, last-setting target and motor intent
`[true,false]` restore. Fresh status has zero contacts. Current and preceding
manifests verify **1,019 files**. Completed task staging, captures and diagnostics
are removed from the instrument; installed releases, saved recordings/preferences
and stock OS stay intact. Owner visual acceptance remains separate.

## PHONO III on the GR-2

2026-12-21, runtime source fd61081. The Debian 12 ARM64 build reused the
checksummed tempo worker, model and runtime from the preceding build after
verifying unchanged source and input locks. Application libraries rebuilt.
All 889 Python tests and native, graphics and pipeline gates passed. The
instrument verified 510 installed files, unchanged launcher metadata and
16 protected files across installation. Both decks saved PHONO III and
reopened with it selected. Deck 1 was playing and Deck 2 stopped in MIX.

The native synthetic test on the instrument reproduced the [pre-mixer
peaks](../../PHONO_RESEARCH.md#experimental-phono-iii). Separately, launcher input
events exercised two concurrent FILE contacts. The crossfader selected Deck 2.
Two-second excerpts from the digital output history on an audible passage gave
the following results. Speeds are Deck 2 source rates.

| Gesture cycles/s | Reverse / forward | Reversals | Absolute PCM peak |
| --- | --- | --- | --- |
| 2.1 | −0.119 / +0.122 | 8 | 1716 |
| 7.7 | −1.75 / +1.52 | 33 | 13103 |
| 8.2 wide | −7.89 / +7.11 | 32 | 24019 |

Over 1,166,024 output frames, output and analog capture reported no additional
xruns or recoveries. Clip and limiting counts did not increase. USB was idle.
An earlier near-boundary run included silent output. A repeat captured zero
raw source and zero output in the same interval. The table excludes those
quiet passages. PHONO II and III live passes used different source positions,
so only the synthetic test supports matched peak comparisons. No manual
finger, analog output, perceived fidelity or long-duration acceptance claim.

## Frame pacing and playback priority on the GR-2

2026-12-21. Physical instrument, both decks in FILE with PHONO III. Protocol
events used the application input feed. These tests cover event routing and
timing under load. Manual touch feel and listening acceptance remain open.

Before the change a 30-second single-deck SILVER observation during analysis
showed rolling rates of about 49–56 FPS and occasional intervals up to 86 ms.
In 30 of 32 slow frames the draw exceeded 16.67 ms. No present call in that
sample exceeded 16.67 ms. A separate scripted run measured mean rolling
rates of 59.76 FPS for SILVER single and 57.08 for SILVER MIX without model
activity or cache refills. TECHNO MIX averaged 44.58 with inference active
in 83% of reports. The workload and source positions vary across runs.

A first scheduling pass allowed an active model request to finish during
gestures. Simultaneous scratches averaged 39.14 rolling FPS with 130 of 781
intervals over 33⅓ ms. With mid-request suspension the kernel reported a
stopped model child during the same type of gesture, with scheduling policy
SCHED_IDLE on CPU 2. That run averaged 46.66 rolling FPS with 59 of 918
intervals over 33⅓ ms. Both runs had zero audio xruns. The model resumed
after gestures. With BPM work still gated, simultaneous initial cache fills
produced rolling rates of roughly 47–58 FPS. These observations motivated
the shared prefetch slot and the input-path changes.

Final release
`4afbab6be5388f4ded59ff780a344f9e9829de7e47973f91fc973774f4391eeb`.
The installer verified 510 members, 16 protected files and unchanged launcher
metadata. Startup reported the first frame at 0.41 s and ready at 4.61 s.
Both decks were playing after transport restoration with 29.1 and 35.5
seconds ahead in the first measurement. This does not time the first audible
sample. Both 16,777,216-frame caches filled 57.3 seconds after that sample.
No one-second sample in this window showed both cache workers active together.

| Physical test | Mean rolling FPS | Intervals | Above 20 ms | Above 33⅓ ms |
| --- | ---: | ---: | ---: | ---: |
| Cache fill, SILVER deck 2 | 58.15 | 3340 | 240 | 19 |
| SILVER deck 1 playback | 59.68 | 1134 | 16 | 2 |
| SILVER MIX playback | 59.01 | 1124 | 49 | 2 |
| TECHNO MIX playback | 58.91 | 823 | 36 | 3 |
| Both records scratched in SILVER MIX | 49.96 | 1014 | 477 | 31 |
| One record scratched in SILVER deck 1 | 59.60 | 1317 | 33 | 0 |

FPS averages sample overlapping 240-frame windows, including preceding frames
near transitions. The interval counts are differences of cumulative counters
over the specific test window. For example, the two-contact sequence including
release gaps delivered 1,014 frames over 21.24 s, or 47.7 FPS by elapsed time.
Gesture sequences used 100 Hz protocol input at 2.1, 7.7 and 8.2 cycles/s.
The single and dual views use different projection, radii and excursion.
Both grips reversed and released. Neither scratch test added clips, xruns
or stream recoveries. Output and analog capture advanced. USB was inactive.
The entire run reported zero xruns. The model was observed stopped during
two-contact input and resumed afterward, completing seven requests without
a reported failure by the end of the single-deck test. Completion counts are
independent of whether evidence is sufficient to display a BPM.

The build passed 899 Python tests on Debian 12 ARM64. Native checks included
the session, file replacement, queue and prefetch paths, real decoder seeks,
software and GLES readouts, and 456 shared-vinyl pixel cases per renderer.
The prefetch regression holds the slot while a 28-second cache builds both
short reserves, then checks that the full capacity is recovered. Build and
hardware checks do not establish jitter-free presentation, zero resource
contention or guaranteed time to an estimate.

## Deck selection and BEND installation — 2026-12-21

Built revision `34c47db` on Debian 12 ARM64. Recompiled both application
libraries and verified unchanged source-built decoder, tempo model, runtime
and art cache inputs against the preceding bundle. Both renderers passed 456
shared-vinyl cases each. All 902 Python tests and the native audio, motion
and session checks passed. Initial packaging detected missing cached model
notices. Restored all three license files and reverified the complete bundle.

Installed `ca872693b4d6fdb44034b26b106934a7467572a22a20ba3d10abc35bd858b764`
on the physical GR-2. Verified 510 installed files and unchanged hashes of
16 data files across installation. Launcher metadata was unchanged. Reopened
Cutglass through the launcher and tested the running app with scripted input.

- MIX+WIN/FIL selected the requested deck in combined view. MIX alone and
  Shift+WIN/FIL preserved focus. Shift+MIX opened and closed the guide.
- SETTINGS and MAC with WIN/FIL preserved menu context and browser navigation
  respectively. Closing each returned to performance.
- During FILE playback at neutral pitch, Deck 1 motor rates sampled during
  repeated TOP2 turns were 1.02088 and 0.97908, or 1.01012 and 0.98987 with
  Shift. After each sequence the motor returned within 0.0003 of unity.
  Deck 2 stayed at unity. Scripted BEND swipes produced 1.01926 and 0.98091.
- Shift+ENV changed the muted deck from 33⅓ to 45 RPM and back. The other
  deck stayed at 33⅓. No xruns were reported. Restored the test-start view
  and focus and removed temporary device files.

Manual button and encoder feel, physical touch alignment and audible beat
matching remain unverified.

## BPM v5 physical installation — 2026-12-21

Incremental Debian 12 ARM64 build from runtime source 9cd0b69 with refreshed
source checksums, verified unchanged source-built model/runtime, decoder and
prepared artwork. All 904 unit tests and required native graphics, audio and
workflow gates passed. Only tempo_analysis.py, tempo_model.py and build
provenance differed from ca872693. The installer verified 510 members of
3228c91d00f50f7f364c38c7ad02d98edf3a18baadff5671fac396c0d2d4d4ef,
preserved 16 protected files and launcher metadata, and reopened both FILE
decks playing. Task staging was removed. The persisted analyzer ID advanced
to v5.

On the GR-2, frame counter deltas gave 59.0 FPS over 45.1 seconds of v4
playback, 58.4 FPS over 60.2 seconds during v5 startup cache filling and
59.5 FPS over 60.1 seconds of v5 model work (3578 frames). Peak sampled
rolling p99 frame intervals were 48.5 ms during startup and 30.0 ms in the
model window. Output advanced with zero reported xruns. Windows differed in
cache state and playlist position. This is a finite observation, insufficient
to rule out rare stalls or audible defects.

The first observed provisional Deck 2 value appeared about 90 seconds after
output began, following roughly one minute of playback-cache priority.
The same track showed 142.03 BPM before restart and 142.02–142.04 across
three completed model requests after restart, with no request failures.
Separate bass-envelope autocorrelation on three 24-second excerpts peaked
at 71.01 BPM with secondary peaks near 142. No annotated reference was
available. Deck 1 alternated two roughly 4.5-second clips and stayed unknown.
No manual touch, LIVE or listening acceptance is implied.

## FILE opening and half-time report — 2026-12-21

On the physical GR-2 the owner saw 86 BPM and then a blank Deck 1.
With pitch zero and nominal RPM, status showed unknown and later 171.95.
A separate read of the same source with the native detector showed a near
tie in the first 16 seconds (86.01 scored 0.96, 172.00 scored 0.88).
The next nine non-overlapping regions all favored approximately 172.
This supports the intended pulse without supplying an independent annotation.
Two earlier 4.5-second clips had only about one second of substantial energy
each and no supported tempo. The short-clip policy was retained.

All 122 focused tempo tests, 907 Debian 12 ARM64 tests and required native,
graphics and playback gates passed. The incremental source build reused
verified unchanged source-built dependencies and prepared assets. Only the
three tempo Python modules and build provenance differed. The installer
verified 510 members and preserved 16 protected files and launcher metadata.
The task directory was removed.

On the GR-2 in isolation, the spectral opening path produced 171.95 and
142.04 BPM on two source files, without model permission. Cancellation left
no completed cache entries. With the new release installed, both decks
resumed FILE playback. Deck 2 showed 150.06 after 16 seconds of monitoring
during prefetch. The preceding Deck 1 track still needed approximately
two minutes from startup for a reading. The 90-second startup sample averaged
59.70 FPS (worst sampled rolling p99 43.4 ms).

During a further 265 seconds on the physical instrument, the playlist
naturally returned to the reported track. The first sampled numeric reading
was 171.95 BPM at approximately 4.8 seconds into that track, remaining
171.95 to two decimal places over the next 114 seconds. No 86 or dropout
was observed after acquisition through six shared model completions.
Deck 2 also acquired 144.04 about three seconds after its next transition.
This interval averaged 59.81 FPS (worst sampled rolling p99 32.7 ms).
No output xruns, recoveries or model failures were reported. Status sampling
cannot exclude transient UI events, audible defects or errors on other music.

## 2026-12-21 — 0.3.0-beta.1 source preparation

The 910 host tests passed with regenerated theme artwork and the beta VERSION,
including About text bounds. Two additional tag tests passed for stable and
pre-release classification, malformed tags and version mismatch. The source
license check passed. These checks cover no new native build, installation,
physical measurements or hosted workflow run.
