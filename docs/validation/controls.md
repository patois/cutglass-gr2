# Scratch prediction, controls and artwork

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Physical scratch prediction session — 2026-12-15

Authorized testing used the physical GR-2, kernel 6.6.78-v8-fastgoodix+, with the
existing launcher owning input and shared Master/Phones volume. Installed and
manifest-verified runtime:
`844dde56bf10effaa07541f2620435299e1669fd9044cf3b8b8ecc071136ca54`.
Cutglass was closed cleanly, updated through its verified installer, and reopened
through the running launcher. The stock OS was not remounted or modified.

Controlled synthetic WAV tracks and timestamped protocol replay through the
existing launcher input feed were used. This exercises the actual application,
renderer, native audio and ALSA output on the instrument. It is not owner-operated
touchscreen/sensor validation, a physical contact-latency measurement or listening
acceptance. No personal audio was copied into source or deliverables.

Observed results:
- Global Audio showed all six cards within the native 1024x600 framebuffer.
  SCRATCH PREDICTION touch-card edits updated both decks and were autosaved.
  DIGITAL forward/reverse replay produced roughly +287.802/-288.814 source-frame
  offsets near 1x, converging to zero after release. OFF replay retained zero
  offset. These are digital trajectory observations, not measured physical lead.
- Five independent protocol contacts remained active together; releasing one
  left four held and able to continue, followed by a clean final release.
  Separate contacts on both decks remained independently held/released.
- Editing the global choice from Deck 2 while Deck 1 remained held retained
  Deck 1's active policy until its next grab; the new grab latched OFF.
- At the last track boundary, a queued first track remained pending throughout
  held outward movement and adopted only after normal release. A reverse stroke
  at the first track stayed at that boundary rather than wrapping. Repeat-instance
  bounds retain their native-suite coverage; no new physical repeat-mode claim
  is made from these particular application checks.
- Each OFF/ON back-and-forth replay contained 600 reports over six seconds:
  angular displacement 0.8 rad about a 3 rad center at 1.7 Hz (10.2 cycles),
  repeatedly crossing the atan2 wrap. ON offsets sampled from status ranged
  from -700.888 to +705.169 source frames, within the 960-frame cap; OFF offsets
  were zero. Both runs settled to zero lead without held contacts or extra
  output underruns/clipping.
- Mean native render CPU in those finite replay windows was 374.465 us/block
  OFF and 408.945 us/block ON; final display rates were approximately 59.94 Hz
  in both. These short counter-based windows are not a worst-case timing bound.
  Five-contact/combined-view observations also included lower display rates
  around 55.6/52.5 Hz; no matched regression claim is inferred from them.
- The physical fader selected Deck 2 for the output-specific checks. At the
  controlled test trim, the shared HF limiter reported 3.748 dB of high-band
  reduction during synthetic playback. PHONO forward/reverse replay at reduced
  vinyl trim produced about 230-frame peak offsets and returned to zero.
  No acoustic safety or cartridge-fidelity claim follows from those measurements.

All replay stages ended without active contacts. The monitored output reported
zero underruns and zero clipping throughout the session. Capture-wait status on
unfed input routes was kept separate from output health. Shared volume routing
remained launcher-owned; no new physical volume-control operation was claimed.

The original setup was restored before the final reopen. All original preference
values compared equal afterward, including playlist configuration and selected
view/deck. The launcher manifest matched its original bytes. Both saved recording
files matched their original hashes; the synthetic tracks were removed. No
operational device-data backup was created. Cutglass is open on the installed
runtime with prediction and HF limiting OFF, READY file states and no held
contacts. The final observed display rate was approximately 59.57 Hz, with zero
output underruns/clipping after reopening.

Remaining acceptance: the owner should compare normal finger-operated OFF/ON
scratching, particularly back-and-forth turns and release. Actual sensor-to-sound
latency, pressure/noise behavior and whether prediction feels tighter remain
unverified. The separate popup-opacity request was explicitly deferred and is
recorded in ROADMAP.md; opacity behavior was not changed in this session.

## Operator swap and motor-preserving loading — 2026-12-15

Runtime `db864a024a03a5e12a3f8e5c7201baf28a6f4652476aaf503d1b512b75d18f27`
passed the pinned native Debian 12 ARM64 build and all 474 Python checks. Actual
decoded native tests cover first adoption, running/stopped replacements, transport
changes during decoding and held deferral; adoption retains the latest state.

On the physical GR-2, application-feed replay checked plain track preview/push,
Shift source preview/confirmation with Shift released before push-up, plain-push
input guard, LIVE/FILE toggle, inert LIVE turning and empty Shift push, unchanged
Settings navigation and Shift+MIX guide open/close. Four track selections retained
running/stopped states across both decks. Four browser-confirmed loads covered one
and three synthetic files, each motor state, and each deck. Stopped motor velocity
was zero; running samples remained approximately 1.0. No new output xruns/clipping.
These checks validate the physical app path; they do not establish human-operated
control feel, actual sensor behavior or long-run audio fidelity.

Original preference values matched after restoration/reopening, launcher metadata
was byte-identical and both saved WAV hashes matched. Synthetic files were removed.

## Finger-position cues — 2026-12-15

Runtime `404c7beee80c3af82f4350fc5790f10917b3fdcfa63d6ac9bb45e58b1375eaca`
passed all 480 Python checks and the full pinned native Debian 12 ARM64 build.
Native session integration places a held cue, renders it, seeks away, recalls
it to the original angle and clears it. Synthetic checks cover signed source
travel/wrap, first-remaining-contact ownership, cache resets versus replacement,
expired/cleared cues, independent decks/modes and exact radius projection.
An additional 45 calibrated size/zoom/angle placements matched the touch point.

On the physical GR-2, application-feed replay placed a cue with two contacts
held; neither contact was released by Record. The screenshot ring centered on
the first supplied point (625.79, 425.64). After removing that contact, moving
the remaining finger and pressing Record, the screenshot ring centered on the
new point (458.04, 236.71). With contacts released, Shift+Play moved to the file
start and Preset returned to source position 1,076,661.0637807061; the recalled
screenshot ring retained the same position. LIVE/FILE cues and opposite-deck
cues remained independent; Shift+Record cleared only the active cue and left
the held contact active. Final sampled rendering was approximately 59.94 FPS,
with zero output xruns/clipping. These are protocol-driven instrument checks,
not human touch alignment/feel, sensor timing or listening acceptance.

The original preference values matched after restoration/reopening, launcher
metadata was byte-identical and both saved recording hashes matched. Synthetic
tracks were removed. The source-only export excludes runtime/build artifacts.

## Erratic-scratch prediction snap and Utility rows — 2026-12-15

The owner reported distortion and harsh buzzing on Deck 2 while scratching
erratically. Inspection of the physical GR-2 found prediction enabled, PHONO
playback, STABILIZED tracking, full vinyl trim, a stopped FILE head on Deck 2,
and Deck 1 playing from its peer. The crossfader selected Deck 2. Tests retained
that audio setup; no source recordings or operational helpers are included here.

Four protocol-driven four-second strokes on the running instrument covered
2/6/12 Hz smooth reversals and deterministic irregular jumps. Every run added
zero output underruns and clipped samples. This does not establish clean audio:
the 6 Hz diagnostic contained a 28.1555x read speed and a 0.504761-full-scale
adjacent PCM step; the 12 Hz diagnostic contained a 221.5076x speed and an abrupt
approximately 222-source-frame read-position jump while the surrounding base
motion was about -0.9x. The latter is a reconstruction discontinuity, not a
measured high-speed finger movement. The 12 Hz and irregular runs also activated
the existing peak limiter. Disabling prediction through Settings and repeating
the 6/12 Hz strokes removed those spikes: maxima 0.677103x / 2.403895x. The
owner's prediction preference was restored after the comparison.

The native predictor already slewed its requested correction but then projected
the resulting offset onto half the new target distance. A closer same-direction
anchor could instantly discard hundreds of frames of existing lead. That jump
also entered the PHONO pickup as fictitious record velocity. The fix constrains
the requested correction before slewing and retires the existing lead gradually;
actual track/cache/history bounds remain authoritative. Measured source targets,
base travel, scheduling, grip handling, pickup/EQ/limiter models and saved sound
preferences are unchanged. During convergence, the existing lead can temporarily
extend beyond the newly requested half-distance limit; MODEL.md states this
explicitly.

The new signed target-contraction regression fails on the previous predictor
and passes with the fix, alongside all existing prediction tests. An additional
native renderer comparison used identical 6/12 Hz sinusoidal source commands
with prediction off/on and checked identical base positions every sample. The
old 6 Hz renderer adds up to 51.4940x of fictitious speed; the fixed renderer's
added component is bounded at 0.509409x / 0.945665x, with total rates at
1.528225x / 2.820714x. These are synthetic software measurements, distinct from
the physical-instrument application-feed captures above.

Utility rows 3/4 are swapped with all modifiers: RIGHT5/RIGHT6 now control
monitor gain/window; RIGHT7/RIGHT8 control overlay opacity/slipmat. DJ EQ retains
its existing rows and deck columns. Control reference, guide live values and
Shift explanations, Settings help, and mapping checks follow the new order.

The complete pinned native Debian 12 ARM64 build passes: 482 Python tests,
the prediction regression and every required native audio, motion, resampler,
source/cue/queue, decoder, file and two-deck integration gate. Its verified
runtime source lock exactly matches the committed application/test inputs.
Installed runtime identity:
`0f8c7fa98b42eee69fb7a27603b9a46957207e2c67ba86851b0f14f324dfdd3b`.
Every installed file matches the verified bundle manifest.

Physical application-feed validation of that runtime, with prediction ON:

| Workload | Maximum diagnostic read rate | Output underruns / clipped samples added |
| --- | ---: | ---: |
| Initial passage, 2 Hz | 0.304381x | 0 / 0 |
| Initial passage, 6 Hz | 1.029715x | 0 / 0 |
| Initial passage, 12 Hz | 3.475342x | 0 / 0 |
| Initial passage, irregular steps | 8.346686x | 0 / 0 |
| Original louder passage, 6 Hz | 1.010244x | 0 / 0 |
| Original louder passage, 12 Hz | 3.391588x | 0 / 0 |
| Original louder passage, irregular steps | 8.698372x | 0 / 0 |
| Two-contact grip, first-finger release, add another, handoff | 3.438309x | 0 / 0 |

The original louder-passage starting point was revisited through ordinary
playback, within about 0.72 seconds of the original position; this is a nearby
musical section, not a phase-identical PCM A/B. The fixed 6 Hz capture's largest
adjacent PCM step is 0.0845337; its 12 Hz counterpart is 0.147888. No capture
contains the earlier tens/hundreds-times prediction-speed spikes. No gain
reduction, optional HF protection or source replacement was applied to obtain
these results. Some full-trim PHONO strokes still engage the existing peak
limiter; fixing the read-head discontinuity does not settle that separate
headroom/design issue or prove all audible harshness is resolved.

Sixteen physical application-feed mapping cases cover all four moved Utility
encoders on both focused decks, normal/fine modes and paired positive/negative
turns. Each edits only its intended parameter, and slipmat remains deck-owned.
The DJ EQ bottom-right encoder still edits Deck 2 trim. These checks exercise
the actual running application on the physical instrument, not hand-operated
encoder feel or fresh electrical panel identification. The existing physical
panel event/direction reference was not changed.

After testing, original preferences (including the original Settings page),
launcher metadata, selected Deck 2 view and transport state (Deck 1 running,
Deck 2 stopped) were restored and verified after reopening. Both saved WAV
recordings match their original SHA-256 values. Prediction remains ON as the
owner had configured it, with HF protection still OFF and original PHONO/EQ/
trim settings. Every installed runtime file remains manifest-correct and the
reopened output has zero underruns. No operational device backup was created.
Owner-operated listening/feel and analog-output delivery remain separate,
unverified acceptance gates; application PCM and counters do not settle them.

### Owner-requested session close — 2026-12-15

The owner reported being absent and requested shutdown and a follow-up tomorrow.
The real-contact observation process completed with zero captured gestures.
Cutglass received SIGTERM and its process exited; saved data was flushed with
sync. The physical system accepted `systemctl poweroff`. Three subsequent new
SSH connections timed out, and each corresponding TCP port check also timed
out. This is accepted-shutdown/offline evidence, not independent electrical
power-state measurement. No stock filesystem was remounted or modified. The
audio acceptance question remains open and work is paused at the owner's
request. A new reminder could not be created with the available session tools.

## Mixer fader cut cue — 2026-12-15

The new global DISPLAY / FADER CUT CUE preference defaults ON, saves once in
schema 4 global settings and restores ON for missing/invalid values. Both decks
share it independently of Camera Link. OFF restores the previous constant-color
readout/solid lanes. ON interpolates only the last 20% of each crossfader gain
toward grey, with an outlined lane and `0% CUT` only at exact zero. A rounded
percentage cannot falsely report silence: gains below 0.5% read `<1%`.

Validation completed:

- Host Python suite: 486 tests pass, using the prepared source artwork cache.
- Native Debian 12 ARM64 full source build: 486 Python tests plus all required
  native audio, motion, mixer, graphics, routing and decoded-file integration
  gates pass. No binary repackaging or engine change was used.
- Added regression checks cover monotonic fade/20% threshold, exact silence
  versus tiny nonzero gain, OFF restoration, zero-lane outline, all palettes
  and curves at both ends/center, independent physical/pickup rendering,
  readout spacing and Settings touch/Operator/global persistence.
- Existing Settings help and contextual-guide checks pass, including the new
  card's explanation, choices, factory default and help text fit.
- Software-rendered bar progression and the ten-card DISPLAY layout inspected.
- Physical GR-2 application-feed checks: DISPLAY card/help screenshots captured;
  touch toggles save OFF/ON and each survives a controlled return/reopening.
  These checks exercise the running instrument; they do not establish owner-
  operated touch alignment, physical fader feel or visual preference.
- Installer preserves existing preferences and launcher metadata. After checks,
  original sound/preferences are restored from memory with the new cue ON.
  Both saved WAV hashes and launcher metadata remain unchanged. No operational
  user-data backup was created. Reopened output reports zero underruns/clipped
  samples. Stock filesystem mounts were never remounted writable.

Runtime `29cdd9466e0888844348de9b8074d770b1270748f6e543ef122f5881fc7e83d3`
is verified against its installed manifest. The physical fader remains driven by
the launcher's live ADC feed; application-feed attempts to hold synthetic fader
positions do not override that feed and are not counted as a physical sweep.
Owner-operated gain-cue acceptance remains pending, alongside the resumed Deck 2
erratic-scratch listening check and independent PHONO headroom investigation.
No audible-fidelity, hand-operated encoder/touch or analog-output acceptance is
inferred from rendering or counters. The prior shutdown pause is superseded by
the owner's explicit request for physical testing in this session.

Final physical-screen inspection confirms the silent Deck 1 endpoint shows
`0% CUT`, with the physical handle at the opposite end. The installed manifest
is rechecked, the saved cue is ON, output is active with zero underruns, and
Deck 1 runs while Deck 2 is stopped/focused. A bounded two-minute observation
sees no fader movement or Deck 2 contacts; it supplies no new sweep/listening
acceptance or scratch-audio evidence. Await the owner's observation rather than
inferring an audible result from the idle counters.

## Bold cut cue and shared popup opacity — 2026-12-15

The revised cue replaces the earlier grey fade with thick outlined strips,
expanded final-20% shrinking travel, amber/red warning colors, contrast-backed
readouts and an exact-zero CUT badge. Existing bar/touch geometry, physical
handle/pickup target and toggle are retained. The complete cue still follows
global overlay opacity. OFF renders the original thin rails and percentages.

Popup opacity is now one complete-panel setting: fixed translucent popup
backings are removed, 100% is opaque, and 0% hides performance feedback without
changing actions. Button, encoder, source/route/curve/track, compensation and
loading messages follow it. The compensation timer multiplies global opacity
once; neighboring track rows keep their relative fade. Full-screen Settings,
browsers, help and confirmation dialogs retain their normal rendering.

Host and native Python suites pass all 488 tests. The full pinned native
Debian 12 ARM64 source build passes its native motor/read-head, resampler,
mixer, graphics, routing and decoded-file integration gates. New/updated checks
cover warning colors, exact silence, expanded/mirrored strip travel and OFF
restoration; all palette/curve/readout fit checks still pass. SDL compositing
checks cover popup text, backing, accents and choices at 0/50/100%, including
source, curve, track and compensation previews. Software line rasterization
may place graph edges one pixel differently on window versus texture targets;
the curve-edge check permits that spatial tolerance while checking opacity.
A separate bright-background 50% render verifies contrast of empty/half-filled
cue strips. The actual bar progression was also inspected at half opacity.

Installed runtime:
`daf8ed5b310457a64e2da0a81c965a131a3459623910f9238b7d99c8b2dae03a`.
Every installed runtime file matches the bundle manifest. The installer leaves
preferences and launcher metadata unchanged, and both saved recording hashes
match their pre-update values. Reopened output reports zero underruns.
Physical application-feed checks completed on the running GR-2:

| Overlay opacity | Deck 1 gain (LINEAR saved mix target) | Result |
| --- | --- | --- |
| 100% | 0% | Exact frame/empty-trough pixels verified; CUT badge inspected |
| 50% | 0% | CUT badge and empty strip inspected over actual artwork |
| 50% | 5% | Short red strip and contrast-backed readout inspected |
| 50% | 10% | Half-width amber strip and readout inspected |
| 0% | 10% | Performance feedback hidden; Settings remains readable |

Each case also captures source/track previews and button/encoder feedback.
Source preview cancellation leaves both active input routes unchanged; track
preview cancellation leaves playback selections safe. Source popup crops were
visually checked at 100/50/0%: solid panel, whole-panel fade and complete hiding.
Settings remains usable at zero opacity. These are protocol-driven UI checks
on the physical instrument, not hand-operated fader sweeps. Saved audio mix
targets exercise the actual native gains while the launcher retains live ADC
ownership and the handle continues to show its actual position.

The helper initially accepted stale pre-reopen status and assumed diagnostic
geometry was directly constructible; corrected freshness/geometry handling
completed the remaining cases. No application fix or audio change was needed.
Both recordings and launcher metadata remain byte/hash unchanged, and the
modified global/deck sound/camera settings are restored from memory. No
operational user-data backup was created. Original transport is restored:
Deck 1 running, Deck 2 stopped/focused. All five cases report zero output underruns; final reopening also reports
zero clipped samples.

A settled matched-setting cue OFF/ON comparison takes four successive reports
after ten seconds of settling in each state. Both average about 59.94 fps.
Mean draw time is 13.972–13.984 ms OFF and 14.097–14.124 ms ON; frame p95 is
16.989–16.997 ms OFF and 16.806–16.997 ms ON. Each report has zero output
underruns. Earlier post-reopen readings were lower and are not used as the
settled comparison. This bounded sample is not a general timing guarantee.
Texture cache storage remains 49,966,080 bytes.

Owner-operated visual acceptance and the separate scratch listening/PHONO
headroom review remain open. No audio-engine or gain-policy change is part
of this revision.

## PHONO headroom and irregular FILE stress — 2026-12-15

Testing uses the physical GR-2 and its existing installed runtime
`daf8ed5b310457a64e2da0a81c965a131a3459623910f9238b7d99c8b2dae03a`.
No production source, installed audio binary, interpolation, buffering, peak/HF
protection or persistent gain policy is changed. Raw audio/input traces are
retained only on the instrument; this record contains numerical results, with
no source-recording names, music, paths or private operational infrastructure.

### Live application-feed stress

48 timed FILE strokes compare PHONO/DIGITAL with two deterministic seeds:
slow stop, whip reversal, irregular steps, sparse bursts, small reversals,
two-contact grip, center handoff, rapid regrab, triangle, large sinusoid,
stop-then-jump and staggered grip membership. The tested deck has full vinyl
trim/cut, existing near-flat EQ and HF protection OFF. The other deck is muted
through its EQ trim during the diagnostic to isolate the tested branch. Both
motors are stopped for the stroke tests. Existing scratch travel, zoom
compensation, tracking and prediction settings are retained. The modes use nearby
musical positions, not phase-identical input; the separate replay below removes
that ambiguity. PHONO has nonzero protection-count deltas in 13/24 cases;
DIGITAL has none in 24. Every case adds zero output underruns/clipped samples.

16 additional cases exercise source-grid-quantized center crossings, spirals,
opposed grips, regrabs during reversal, FILE track starts, replacement requested
while held, transport changes while held and focus changes while held, in both
pickup modes. These add zero underruns/clipped samples, and no unexplained
source step above the stated threshold. Three PHONO cases engage protection;
the DIGITAL cases do not. These workflow cases use differing musical passages,
some quiet; they are not a level-matched sound comparison. Button/menu helper
operations deliberately introduce 70–122 ms producer gaps in some cases; those
are stress inputs, not measured hardware latency or natural touch timing.

Two further PHONO strokes continuously traverse forward/reverse for 45 seconds
each. They advance 121.2203 and rewind 119.8890 source seconds. The forward run
observes 33 distinct reported cache-bound pairs; the reverse run retains one
valid window. One-second status samples report boundary 0 throughout. Six fresh
four-second diagnostic captures cover the traversal; their analyzed portions
show no moving-signal attenuation, unexplained source step or added underrun/
clipping. This is sampled evidence, not proof that no short miss could occur
outside a captured window.

The frame analysis uses the last 2.3 seconds of each four-second capture to
exclude the preceding test. A source step is flagged if its absolute displacement
exceeds both adjacent reported speed magnitudes by more than one source frame,
excluding declared source transitions. All 64 short cases have zero such flags;
the largest excess is about 0.151 frame. The first 48 cases reach 12.6951x.
The workflow stress reaches about 22x under deliberately bursty input. No
suspicious zero-output run exceeds one sample under the probe's nonzero-source,
nonzero-speed, active-gain criterion. Neither that criterion nor the sparse
status sampling establishes general cache/kernel/disconnection correctness.

### Exact-trajectory compute replay on the instrument

A standalone native probe built from the same engine source opens no ALSA or
input devices. It decodes a bounded source window using the installed decoder
and holds that PCM only in device memory. It renders FILE cache data at the
captured per-sample source positions and speeds, with the original level/cut,
EQ and mixer contribution. Prediction is not applied twice. This bypasses the
input planner to isolate reconstruction/pickup/mixer behavior; it is compute
replay, distinct from the live application-feed tests.

Decoded source samples match the diagnostic raw samples with RMS error 0.
Seven PHONO trajectories are replayed in both pickup modes. Full-trim PHONO
replay differs from delivered PCM by 4.15e-6 to 8.80e-6 full-scale RMS, consistent
with 16-bit quantization. Known transition windows are excluded from the PCM
residual measurement. This supports the implemented pickup/guard chain as the
source of these waveforms; it does not establish perceptual cartridge fidelity.

| Captured motion | DIGITAL pre-guard peak | PHONO pre-guard peak | PHONO maximum protection |
| --- | ---: | ---: | ---: |
| Slow stop | 0.6931 | 0.3271 | 0 dB |
| Whip reversal | 0.6957 | 1.00034 | 0.01165 dB |
| Irregular steps, seed 0 | 0.6898 | 1.7004 | 4.6198 dB |
| Sparse bursts | 0.6862 | 1.7747 | 4.9914 dB |
| Small reversals | 0.2475 | 0.1756 | effectively 0 dB |
| Large sinusoid | 0.6882 | 1.0786 | 0.6656 dB |
| Stop then jump | 0.7010 | 1.8413 | 5.3110 dB |
| Irregular steps, seed 1 | 0.3416 | 0.8991 | effectively 0 dB |

The last row is important: PHONO's peak is 8.407 dB above DIGITAL on identical
source/motion with no active peak reduction. Its largest pre-guard adjacent
sample change is 0.65010 versus DIGITAL 0.33193. Sparse bursts reach a pre-guard
adjacent sample change of 1.40860; delivered PCM reaches 0.91727. The measured
PHONO response and its transients precede the limiter, so limiter engagement
alone does not describe the change in sound. The replay faithfully reproduces
the existing linear velocity/RIAA pickup model; a nominal 1x cancellation test
does not guarantee unity gain during irregular motion.

For three exact replays only, halving vinyl trim gives these PHONO peaks:
sparse bursts 0.88737, stop/jump 0.92063, non-limited irregular steps 0.44957.
No peak reduction remains in those replays. Half trim is -6.0206 dB, not a
universal headroom guarantee, an authenticity result or a selected fix. It
reduces level while retaining the model's intrinsic transient response.

### Preservation and remaining acceptance

Each physical sweep restores original preferences from memory, verifies global
and per-deck sound/camera/source/playlist settings, restores initial transport
and selection, and verifies both saved WAV hashes plus launcher metadata.
No operational user-data backup is created. Output remains active with zero
underruns/clipped samples after reopening. Stock mounts are never remounted
writable and no packages are installed on the instrument.

The reproduced issue is insufficient PHONO headroom for these full-trim dynamic
strokes, with substantial gain/tone changes also present before limiting. The
broader tests do not reproduce a separate FILE cache/read-head discontinuity.
The exact owner-reported harsh buzz still needs correlation with an owner-
operated gesture; no analog-output listening result or complete touchscreen
kernel-overflow/disconnection test is claimed. No new audio fix is deployed.

A final two-minute observation of the restored application sees no owner Deck 2
contacts and produces no new owner-operated captures. It provides no additional
listening evidence. The owner was asked to identify a recurrence so that a real
failure gesture can be correlated with these measurements; that response is
still pending. Scripted and compute-only results must not be substituted for
that missing correlation.

## Visual Quality modes — 2026-12-15

The owner replaced the proposed individual reflection toggle with global
DISPLAY / VISUAL QUALITY: PERFORMANCE (default) and FULL, requesting Performance
as close to 60 fps as practical without substantial visual loss. The choice is
saved once for both decks. Context help explains the tradeoff and avoids a fixed
FPS guarantee. Touch switches modes; Operator selection/push enters value edit,
clockwise chooses FULL, counterclockwise PERFORMANCE, and Shift remains discrete.
No physical panel mapping changed.

PERFORMANCE retains the full-resolution textures, 64-sector record silhouette,
camera/UV mapping, text, cue/track marks, controls, source timing and fresh stereo
waveforms. The reference-lit mesh uses nine radial bands instead of 24,
retaining all four original outer rings (3,486 vs 9,246 vertices). Two-pixel native stereo envelopes retain every grouped source
extreme; SIMPLE's original four-pixel mono shapes are generated natively. The
saved SCOPE STYLE remains effective and is not overwritten. Settings thumbnails
also use the smaller mesh. Per-deck rectangle buffers are prepared before audio.
FULL uses the fine mesh and detailed traces. Only colored RISOGRAPH additionally
uses the simplified single smooth rise/fall reflection following record angle;
reverse retraces it and stopping freezes it. The initial multi-ripple treatment
was rejected as too random. Other themes and BLACK receive no new moving relief.

No new GPU texture or draw pass is added. Relief caches total 252,432 CPU bytes;
each deck adds an 8 KiB rectangle buffer. FULL relief uses a bounded 19,500-byte
stack response. Audio, data sources and control/contact ownership are unchanged.

Software validation: all 491 host Python checks pass. Native graphics checks
cover uniform/fixed-light invariance; Full RISOGRAPH phase, closure and bounded
RGB response; exact original RGB values through the original API; Performance
angular silhouette, sampled positions/UVs and mesh count for 7/10/12-inch records;
independent stereo aggregation, transient retention, odd tails, clipping and
horizontal/vertical transposition; and Simple shape preservation. Python checks
cover global persistence, invalid/default choices, touch/Operator/Shift handling,
unchanged audio calls and mode-specific draw routing. Actual SDL software
renders exercise both native graphics paths and their ctypes bindings with
synthetic source data, including readable stereo scope traces. These renders are
layout/integration checks, not physical instrument performance evidence.
The full pinned Debian 12 ARM64 source build passes all 491 Python checks and
all required native, controller, decoded-file and session gates. Host graphics
AddressSanitizer/UndefinedBehaviorSanitizer checks also pass.
Before the rim correction, a six-band prototype compute-only comparison used
the same native library, preparing
the actual RISOGRAPH illumination once and alternates 12 rounds of 1,000 draws
per path while sweeping record angle. Median process CPU cost is 0.6579 ms for
Full relief and 0.1745 ms for Performance, saving 0.4834 ms per 12-inch Deck 1
surface (about 3.8× faster). Counts are 9,246 versus 2,334 vertices, including
the unchanged platter prefix. These prototype figures exclude SDL submission/GPU work and is not
an end-to-end frame-rate measurement. Full/Performance Simple monitor renders
also produce identical SDL software pixels with synthetic audio; this verifies
the native batching's appearance and ABI, not instrument performance.

The owner identified a pale outside gradient in that six-band prototype. Its
coarse last band spread white outside-map illumination into the vinyl. The final
mesh keeps all four outer rings byte-for-byte identical to the original fixed
lighting mesh, using coarse bands only farther inside: nine bands / 3,486
vertices. Native tests compare every vertex of the outer annulus against the
original for all three record sizes and all four light slots. This is a visual
regression correction, not an accepted quality reduction. A rendered comparison
confirms the excessive pale ring is removed. Final physical measurements follow.

Verified runtime installed on the physical GR-2:
`5a346e4362416417598049aabf07b12236826cd8a00e9d00cb720b90fd50c7ad`.
Every runtime member matches its manifest; the installer preserves preference
bytes, both saved recordings (hash checked) and launcher metadata. Physical
application-feed checks verify shared touch selection, clockwise/counterclockwise
Operator choices and discrete Shift editing. Both FULL and PERFORMANCE survive
controlled reopening. Saved sound values, source choices, cameras and playlists
are unchanged; the app is returned to the original view/transport with
PERFORMANCE selected.

One runtime is sampled PERFORMANCE → FULL → PERFORMANCE with both decks playing,
using five-second view warmups and six one-second status samples per view. The
following are medians of the reported rolling windows, not independent samples:

| Mode / phase | Single FPS | Combined FPS | Mean draw, single / combined |
| --- | ---: | ---: | ---: |
| Performance, first post-reopen | 47.39 | 50.06 | 19.14 / 17.65 ms |
| Full | 50.00 | 52.67 | 18.40 / 17.12 ms |
| Performance, settled repeat | 57.55 | 59.46 | 15.83 / 14.84 ms |

The settled repeat's median 95th-percentile frame interval is 21.90 ms single /
20.24 ms combined, so occasional stalls remain even near the 60 Hz target.
Source loading/warmup can materially reduce FPS. Each sampled window adds zero
output underruns; the final fresh session reports zero. The test does not prove
all-load 60 fps, touch/audio latency, analog fidelity or listening acceptance.
Native surface preparation in the settled repeat is about 0.59 ms single /
0.51 ms combined across the visible surfaces, versus Full 1.41 / 1.33 ms. Scope
drawing is about 2.31 / 2.08 ms versus Full 3.30 / 2.76 ms; these stage samples
are indicative rather than a complete isolated cost breakdown.

The physical DISPLAY card and its context-help screenshot are captured for
layout inspection. The corrected rim retains the exact original outer-annulus
mesh and lighting values; owner acceptance of the overall look remains pending.

The earlier original/runtime comparisons identified frame-rate variation already
present without relief. An initial run reached roughly 60 fps; later warm
simplified-reflection samples measured 49.95 / 52.19 fps (single / combined),
versus 50.50 / 53.04 fps after reinstalling the original with current preferences.
Each reported zero added output underruns. The isolated final Full relief
calculation measured 0.5542 ms original vs 0.6443 ms enabled per 12-inch Deck 1
mesh (medians of 12 rounds of 1,000 calls, alternating libraries and sweeping
angle, with the same actual light cache and ctypes overhead). Its 0.0901 ms
increase alone does not explain the larger FPS variation. The quality mode
therefore targets the larger mesh and waveform drawing costs as well.

Physical checks below use the application feed and captured display, not manual
finger/panel operation or analog listening acceptance. Sampled FPS is not an
all-load guarantee. Owner visual acceptance remains pending; no other theme is
authorized for new moving reflections.

## Settings capture gain, direct trim and ORBITAL Full reflections — 2026-12-15

Capture INPUT GAIN remains per deck, 0–4×, preserving existing stored values and
native gain semantics. It is editable through Settings / DECK 1 or DECK 2 /
INPUT using touch/value editing and Operator (Shift fine). The performance turn
handler rejects input-gain edits outside Settings, including focused overrides.
Utility RIGHT1 now changes selected-deck vinyl playback trim, 0–100%, for FILE
and LIVE history. TOP5 retains that same parameter and Shift-fine adjustment;
its header and illustrated guide explicitly say VINYL TRIM. Shift+RIGHT1 still
previews the input source. The utility overlay now follows the implemented rows:
trim/curve, pan/zoom, scope gain/time, opacity/slip. DJ EQ routing is unchanged.

FULL uses the same smooth relief function for both RISOGRAPH and ORBITAL decks.
All four lighting slots are prepared before audio starts. The ORBITAL addition
adds 234,000 CPU cache bytes (468,000 coefficient bytes total, plus 18,432 bytes
of shared indices). No GPU texture/pass, touch geometry or audio-processing
change is introduced. PERFORMANCE retains the nine-band mesh with all original
outer rings; BLACK retains its existing path.

Software: all 492 host Python checks and the complete pinned native Debian 12
ARM64 source-build gates pass, including native graphics, input ABI, controller
and decoded-file/session checks. Host graphics ASan/UBSan checks pass. Tests
verify direct trim in LIVE and FILE, unchanged capture gain on RIGHT1, Settings
editing, retained Shift source preview, guide labels/fit, and phase-dependent
Full lighting in all four slots for 7/10/12-inch records with fixed positions,
full-turn closure, half-turn symmetry and bounded RGB response. Performance
outer-ring identity and black-path routing checks remain in place.

Verified installed runtime:
`7c14ae44581a4255f04ca486ce95e45f0bf448678d0b47aecc06b6ea04b8d121`.
Every runtime member matches its manifest; the installer preserves saved
preference bytes, both recordings (hash checked) and launcher metadata.

Physical application-feed checks independently focus each deck and change
Utility RIGHT1 in the requested direction: selected trim changes, peer trim and
capture gain do not. Shift+TOP5 changes the same trim by a smaller amount.
Settings / INPUT touch focus plus Operator changes capture gain without changing
trim. Guide inspection identifies RIGHT1 / VINYL TRIM and leaves trim unchanged
with LIVE CONTROLS off. Its screenshot shows the updated labels, current values
and Settings-only capture-gain explanation within the display.

ORBITAL is selected through the actual Settings workflow. With both records
playing in combined view, six one-second rolling-window samples after a five-
second view warmup give median Full 59.944 fps / 14.887 ms mean drawing time,
and Performance 59.943 fps / 12.992 ms mean drawing time. Median reported p95
frame intervals are 17.193 / 16.935 ms. Neither sampled window adds an output
underrun. Two real GPU captures per mode show both records at distinct phases;
the Full rendering and source tests establish the new ORBITAL integration,
while owner aesthetic acceptance remains pending.

A retained Shift+RIGHT1 preview test incorrectly assumed entering Settings would
cancel its timed action. The existing timer can apply the pending source once
the popup closes; the immediate status assertion was stale. Consequently, the
first cleanup source-equality assertion failed after the parameter, palette,
quality, bank, transport, saved-recording and metadata restoration steps. The
checked transition order establishes Deck 1's original LIVE/USB route and Deck
2's original FILE mode; both are restored through supported application actions.
Deck 2's prior background capture value was not retained by that failed cleanup.
The owner stated no preference for it, so it remains Analog. No capture/FILE
selection logic is changed by this task, and no preference backup is created.

Final state retains the original palette/quality and saved gain/trim values,
with Deck 1 LIVE/USB and Deck 2 FILE/Analog capture. Both saved recordings and
launcher metadata match their pre-test hashes/bytes. The retained preview's
auto-application behavior is documented, not presented as a successful cancel
check.

Application-feed actions on the physical instrument are distinct from manual
finger/panel operation and listening acceptance. No all-load FPS or analog
fidelity claim is made. Owner visual acceptance of ORBITAL remains pending.

## Heritage vinyl, all-theme reflections and marker placement — 2026-12-15

Source/native build checks: all 494 Python checks and the complete pinned native
Debian 12 ARM64 build gates pass, including native graphics, ABI, controller,
file/session, DSP and synthetic audio checks. Host graphics ASan/UBSan checks
also pass. Native cases cover the three supported record sizes, finite/dark-rim
material values and visible track divisions, unsaturated tint material,
reflection phase closure, fixed geometry, bounded alpha and zero outer-edge
light. Earlier Performance reference-light outer-ring identity checks remain
passing. Marker cases exercise all five styles in three positions, eight
markers and multiple phases at every size, including label containment and
invalid arguments. Compact DOT/TAPE markers retain their size when the chosen
annulus permits; long styles shorten to fit.

The ten original themes share the reworked groove/track-band/runout/lead-in
material in the existing textures, with no added texture storage or Performance
surface pass. All 16 themes and neutral BLACK receive Full reflections;
RISOGRAPH/ORBITAL colored materials retain their original response batch.
Other materials add one restrained specular pass before the rotating labels
and markers. Its alpha is limited to 12/255, with no added light at the rim.
Source and tests retain actual-angle rather than elapsed-time animation.

Shared line-point/text-span/color caches preserve pixel output. Twelve SDL
fixture scenes (SILVER, CLASSIC, RISOGRAPH and ARCADE, each with OUTER/INNER/LABEL
markers and 43% overlay opacity) are byte-identical before/after the renderer
cache changes. These are software render comparisons, not evidence of physical
audio, timing, controls or touch fidelity. The smaller-texture diagnostic was
not retained: it did not consistently resolve the physical fitted-view cost.
Full-resolution artwork and existing texture budgets remain unchanged.

Physical instrument measurements use the launcher application feed and actual
SDL/OpenGL ES output. They are protocol-driven UI/render checks, not owner-
operated acceptance. Final installed identity:
`c49d43cf154b846f0b1658a19e8d6f6e6bdaa47562dfed6b66cb74c552e4bab9`.
The installer verifies all 160 runtime file hashes, leaves preference bytes and
launcher metadata intact, preserves both capture recordings by SHA-256, and
reopens with audio output active. Runtime provenance matches the final checked
source lock.

Both motors run in the fitted two-deck view with the retained detailed monitor
settings. Each final measurement waits six seconds after navigation, then takes
the median of three fresh one-second telemetry samples (the frame telemetry
window holds 240 frames). These are finite application frame-rate samples;
they do not establish end-to-end latency or audio fidelity.

| Theme | PERFORMANCE fps | Mean draw ms | FULL fps | Mean draw ms |
| --- | ---: | ---: | ---: | ---: |
| SILVER | 52.44 | 16.27 | 48.52 | 17.96 |
| CLASSIC | 50.16 | 16.69 | Not sampled in final pass | — |
| RISOGRAPH | 59.69 | 14.46 | Not sampled in final pass | — |
| ORBITAL | 59.90 | 14.36 | 53.27 | 16.85 |

No added output underruns occur during the sampled runs. PERFORMANCE's 60 fps
target is not yet met in the fitted original-theme view. An earlier all-theme
sweep in the saved zoomed view measured 59.70–59.94 fps in PERFORMANCE; view,
monitor and source workload matter. Do not treat either sample set as a
universal frame-rate guarantee or as an isolated causal comparison of the cache
changes. Further renderer work is needed to close the original-theme fitted-
view gap while retaining the current visuals.

Final device UI checks pass for shared OUTER/INNER/LABEL touch cycling, Operator
clockwise/counterclockwise selection and Shift's unchanged discrete choices.
The context-help capture shows current/default/allowed values and readable text;
its toggle retains edit mode. All 16 themes have Full-mode captures, with
additional neutral BLACK captures for RISOGRAPH/ORBITAL. The DOT label capture
shows the marker above the artwork on both decks at its retained readable size.
LABEL/DOT persist for both decks through controlled shutdown/reopening. Test
cleanup restores the saved palette/quality/style/position, both camera families,
parameter values, source routes, playlists, selection and initial motor states.
Both original recordings and launcher metadata remain byte/hash verified;
final output underrun telemetry is zero. No stock OS writes or remounts are
used. Owner visual acceptance, hands-on feel and new manual physical-panel or
multitouch acceptance are not established by these protocol checks.

## RISOGRAPH grain in theme colors and stronger Full lighting — 2026-12-15

The owner could not distinguish the previous rework and authorized reusing
RISOGRAPH's actual vinyl texture in each theme's own colors. The accelerated
original-theme path now resamples that separated material into its existing
atlas. Neutral material/illumination are multiplied by the unchanged palette
RGB, with neutral dark BLACK. Chassis, labels, platter and spindle stay their
own; no GPU texture or additional surface pass is introduced. Grain turns with
the record in both modes. PERFORMANCE uses the lean 3,486-vertex light mesh;
FULL uses 9,246 vertices, normal variation and the existing 3,072-vertex gloss
pass with stronger curved highlights. Its 128 cached phases interpolate by
record angle; alpha is bounded at 48/255 and both outer bands remain unlit.

All 495 Python checks, the complete pinned native Debian 12 ARM64 build gates
and host graphics ASan/UBSan checks pass. Added native cases exercise neutral
RISOGRAPH material extraction, unchanged platter/spindle and alpha coverage,
palette RGB multiplication, both light slots/modes at all three record sizes,
UV containment, phase closure, visible specular change and unlit outer bands.
A tiny negative angle at a phase boundary is explicitly checked; floating-point
roundoff to phase 128 wraps safely to phase zero. Atlas preparation, material
loading, light tables and vertex buffers are prepared before audio starts.

The physical matrix/capture pass used runtime
`044de7cb16d77216d8571b838daaf10cfef43339a000ff6c0b19ac61e702ba83`.
It captured all ten original themes and moving Full phases for SILVER, CLUB and
CLASSIC, using the launcher application feed and actual instrument output.
Stopped Full/Performance captures retain both exact record angles (tolerance
1e-8 turns), giving a matched-phase comparison. The new grain, theme colors,
curved Full highlights and dark rims were inspected in representative black,
ivory, amber and ruby captures. In fitted black-record annuli (70–125 screen
pixels from centers 223/735,247), the matched quality captures differ by 7.49
mean luminance levels, with peak 44.72; 26.4% of sampled pixels differ by more
than 10 levels. This quantifies output contrast, not owner visual acceptance.

With both motors running in the retained fitted two-deck workload, median
application telemetry after six settling seconds and three one-second samples:

| Theme | PERFORMANCE fps | Mean draw ms | FULL fps | Mean draw ms |
| --- | ---: | ---: | ---: | ---: |
| SILVER | 59.95 | 14.75 | 47.36 | 17.80 |
| CLUB | 59.69 | 14.81 | 47.07 | 17.85 |
| CLASSIC | 59.94 | 14.77 | 46.86 | 17.96 |

No added output underruns occur during these samples. The retained source
context differs from the earlier USB/FILE comparison, so these results do not
isolate the renderer change or establish a universal 60 fps guarantee. They do
not establish audio fidelity, end-to-end latency or owner-operated touch/feel.

Final installed runtime:
`a49b2db6e50e98202023441508cc86e3631218aa390d63a3c24e2da02f137216`.
This adds the negative near-zero phase guard to the measured rendering code.
Its complete native build gates pass, all 160 installed file hashes are checked,
and runtime provenance matches the checked source lock. A final physical
SILVER Full/Performance visual smoke check passes on that build. Both passes
restore the saved palette/quality, cameras, parameters, source routes,
playlists, selection, marker position/style and initial motor states. Both
capture recordings remain SHA-256 verified and launcher metadata unchanged;
final output underrun telemetry is zero. No stock OS writes/remounts are used.
Owner visual acceptance remains pending.

## Full reflection direction trial — 2026-12-15

Implemented and installed trial runtime
`d4a1efc39d42b52e013b4e668887546eca29fed5c61f01c99f62457d0ce486f2`.
FULL's gloss phase uses the negative record angle; the RISOGRAPH/ORBITAL
colored normal response reverses its sine phase. Pressing UVs, labels, fixed
illumination, Performance mode, geometry and brightness bounds are unchanged.
This deliberately compares the opposite shimmer direction; it is not a
physically established correction.

All 495 Python checks and the complete native Debian 12 ARM64 build gates
passed. Host graphics checks passed with strict compiler warnings and separately
under AddressSanitizer/UndefinedBehaviorSanitizer, including periodic phase
closure, tiny negative angles, bounded reflections and dark outer bands.

Physical instrument checks were protocol-driven. The verified atomic installer
preserved preferences byte-for-byte, both recording checksums and launcher
metadata; every installed runtime file matched its manifest. The app reopened
in the existing NOIR/FULL setup with both previous running motor states restored.
Two fresh display captures succeeded, output remained active and reported zero
underruns across the short smoke check. One rendering sample reported 45.28 fps;
this is not a performance benchmark or audio-fidelity acceptance. No manual
physical-control or reflection-realism acceptance is claimed. Owner comparison
is pending; the preceding direction remains recoverable from Git history.

## Full reflection trial rollback — 2026-12-15

The owner rejected the opposite-direction trial, reporting missing visible
vinyl structure. Restored the exact pre-trial renderer and source lock. The physical instrument
now runs the previously validated runtime
`a49b2db6e50e98202023441508cc86e3631218aa390d63a3c24e2da02f137216`.
The installer verified all runtime checksums, unchanged preferences, both
recordings and launcher metadata. Reopening restored the prior motor states;
output was active with zero reported underruns. Source hash verification and
exact comparison to the pre-trial renderer/lock passed. No full rebuild or
manual visual acceptance is claimed for this rollback.
The report is an owner observation; the cause has not been independently
established. Lighting realism across all tables awaits the owner's reference.

## Full reflection direction accepted — 2026-12-15

After the rollback, the owner requested displaying the new version again.
The verified installer restored runtime
`d4a1efc39d42b52e013b4e668887546eca29fed5c61f01c99f62457d0ce486f2`
on the physical instrument. It verified all runtime files, preserved
preferences, both recording checksums and launcher metadata, restored prior
motor states and reported zero output underruns. FULL was selected.
The owner then confirmed preferring this current version and requested
retaining and committing it. This supersedes the earlier rejection and
pending visual acceptance; it does not independently establish optical realism.

The accepted renderer and source lock are restored exactly from `71e7cb6`,
whose full build and graphics checks are recorded above. Source checksums and
exact renderer comparison were verified again at acceptance; no new rendering
implementation, rebuild or physical test is claimed in this acceptance step.

## Scratch Guide and Radius Lock — 2026-12-15

Installed runtime:
`a54581052ce64066b488d163ac2f2707262c4d51eefdc8dce8fd6ca62378457b`.
The shared DISPLAY preference is now labeled SCRATCH GUIDE. Its existing saved
`scratch_guide` flag, global/default scope and contact tracking are preserved.
The circular arc is drawn with either zoom-compensation state.

Per-deck VINYL / RADIUS LOCK defaults OFF and is latched at the first contact.
The first world radius, bounded by the contact's center hold radius, sets
sensitivity and guide arcs until the grip ends. Calibrated angular increments
are scaled by the mean actual endpoint radius divided by that reference;
noise scales with the instantaneous radius/reference ratio. Grip participants
use the same reference weight. Pure radial motion remains silent. Settings
edits show NEXT GRAB while held, and COPY VINYL SETUP reviews/copies this eighth
preference without copying held state. The compact copy review keeps all eight
rows above its explanation/buttons.

All 502 Python tests and the complete pinned native Debian 12 ARM64 build gates
passed. Existing guide checks now require the same primitives in all travel
modes and single/combined views; a beyond-rim path compares ON/OFF geometry.
New checks cover equal tangential travel at different radii, first-contact
handoff, center safety, independent deck restoration/copy, strict boolean
validation, Settings touch/Operator control, deferred changes, input loss and
matching circular guide paths. The persistence check saves different per-deck
Radius Lock preferences and restores them independently. An initial host run
lacked prepared artwork and retained an old seven-row expectation; after
preparing the documented cache and updating that expectation, all 502 passed.

The verified installer on the physical instrument preserved preferences during
installation, both recording checksums and launcher metadata; every installed
runtime file matched its manifest. Protocol-driven application-feed checks
then exercised five independent contacts on each deck. Moving/lifting the
first finger left the original 40 mm reference on the other four; ending the
grip cleared it and a fresh grab selected 75 mm. Matched screen captures with
compensation OFF/ON had the identical 162-pixel guide-color mask in the arc
region. This is not a claim that the entire dynamic screen was identical.
Output reported zero underruns. Test camera/compensation/guide/radius settings
and both initial motor states were restored, preserving ongoing playlist
progress; both saved recordings and launcher metadata were verified again.
These injected events bypass panel switches and the touch sensor. Manual feel,
fast-scratch listening, kernel overflow/disconnection and full physical sensor
acceptance remain unverified. No stock OS or launcher integration was modified
by this application update.

## Input popup retains Operator selection — 2026-12-15

The visible manual input-source popup now retains Operator turns after Shift
is released, in LIVE and FILE. The condition requires a pending manual input,
a current source popup and an unexpired display deadline. Hidden/replaced,
expired and timed previews retain normal Operator behavior. Shift+push still
confirms the press-owned candidate; plain push remains inert. The popup hint
and contextual Operator label/value reflect input selection. README corrects
older references that called FILE-track selection Shift+Operator.

All 504 host Python checks passed with the documented prepared artwork cache.
Regression cases cover Shift release in LIVE/FILE, safe browsing through a
blocked route, no automatic application, plain-push safety, restoration of
track selection after closing the popup and exclusions for timed/hidden/
replaced/expired popups. Existing press ownership, cancellation and guide-fit
checks pass. The complete pinned native Debian 12 ARM64 build also passed.

Installed runtime: `f32d4b586ca639590aaff6b879797edb263b6844113b2c3ead8bc3996680caf9`. The verified installer preserved
preferences, both saved recordings and launcher metadata, and checked every
runtime file against its manifest. Physical application-feed checks exercised
Deck 1 LIVE and Deck 2 FILE: Shift+Operator opened input selection, Shift was
released, and another Operator turn advanced the input candidate while leaving
file selection, active input and LIVE/FILE mode unchanged. Plain push remained
inert; closing the popup cancelled the draft. The original view was restored
and output reported zero underruns. These were protocol-driven checks, not
manual panel operation or a listening/endurance acceptance run.

## Centered half-width stacked monitors — 2026-12-15

HORIZONTAL STACKED rectangles are now (260,y,504,39) and (260,y+39,504,38).
Both are centered at x=512 and retain their existing height and lower-bar
reservation. Other layouts, inverse touch geometry and overlay interaction
remain unchanged. Updated existing layout/content-bound checks passed: 50
control tests and four monitor rendering tests. The rendering fixture's former
1008-pixel lane detector was updated to recognize the new 504-pixel lanes.

A live software browser preview was opened and its rendered layout inspected:
two narrow lanes are centered below the decks, with labels and waveform
contents contained inside each lane. This is exploratory layout validation
only. The owner explicitly deferred physical-device testing; no device access,
installation, instrument measurements or physical acceptance was performed.

## SUGAR and image-created controls — 2026-12-16

The owner approved the detailed SUGAR concept as the artwork target and as a
quality/material/finish reference, not a template for other themes' subject
matter. Its original PNG, measured per-deck crops and image-creation prompt are
included. Runtime `812b38cabe70939e62f8649b69fb83fe61abd861270978261dade2306ccfbc78`
adds the complete illustrated pair, original cue stickers and the SETTINGS +
Operator shortcut. Pressed-cap relief comes from an image-created source board,
with original print/alpha protected and the retained housings using the same
shared-batch path. No dynamic texture generation or new audio work is added.

All 517 Python checks pass; the full native Debian 12 ARM64 source build,
its numerical/audio/graphics/workflow gates, packaging and installer verification
pass. Added checks cover marker radial bounds at all record sizes/positions,
rotation closure, count 0/1/4/8 and single-batch/storage reuse, corrupt atlas
rejection, protected cap print/alpha and texture-hole packing, six native light
slots, original PITCH source pixels and chord direction/context/ownership/input
loss/modifier safety. Older four-map native APIs remain covered.

On the physical GR-2, protocol-driven checks verified opening the theme popup
on its current selection, subsequent turns applying SUGAR to both decks and
release retaining the current view; all five marker choices applied through
the actual picker with count preserved and the owner's choice restored. Source
screenshots confirmed both complete fitted cases and the new glyph/material
artwork. Simultaneous left FWD/right REV, pressure settling after release and
cleared independent contacts passed on SUGAR, SILVER, RISOGRAPH, ORBITAL and
ARCADE. These were injected launcher-feed events on the instrument, not claims
of owner-operated switch/touch/feel acceptance.

In matched combined-view playback, the four finite samples were:

| Theme / quality | Median reported FPS | Largest sampled p95 frame | Added underruns |
| --- | ---: | ---: | ---: |
| ORBITAL / PERFORMANCE | 59.84 | 20.94 ms | 0 |
| SUGAR / PERFORMANCE | 59.97 | 20.17 ms | 0 |
| ORBITAL / FULL | 52.72 | 21.81 ms | 0 |
| SUGAR / FULL | 52.83 | 22.65 ms | 0 |

Each followed a four-second settling interval and eight-second collection
window. FULL is not a 60-FPS claim. There were no reported application errors.
The final pressed-art pass also added zero reported underruns. Recording and
launcher metadata checksums matched; installation preserved preference bytes.
Review selected centered stacked monitors and reset only combined framing,
retaining saved single framing, marker choice and visual-quality setting.
Independent sensor behavior, listening/fidelity and broad workload endurance
remain unverified by these cosmetic checks.

## 8BIT console theme — 2026-12-16

Completed after the approved SUGAR implementation and its image-created marker/
pressed-control work. The owner authorized finishing all queued work unattended;
8BIT is an implemented candidate for later owner visual acceptance, not a claim
that its specific design has already been manually approved. The original source
board and high-effort imagegen prompt/refinement are included. Measured independent
crops retain native source proportions and calibrated record geometry. Nearest
sampling preserves pixel edges; its pressed caps retain their own letters/color
while using the image-created pixel-control lighting field. Retained prepared
texture payloads compare byte-for-byte unchanged against the preceding build.

Runtime `2a6e1d880530dda25c80b1eba4aa29eb1038b20830bf0c0c39ca8e1757388407`
passed all 517 Python checks, the complete native Debian 12 ARM64 source-build
suite, package verification and installation. Runtime source modules and the
embedded source lock match the final source tree. Normal Settings taps clear
the held-theme feedback instead of carrying it into the menu; a completed
cycling chord keeps its applied-value feedback and does not change the view.

On the physical GR-2, launcher-feed protocol checks exercised simultaneous
Deck 1 FWD / Deck 2 REV and independent release, both pitch-slider endpoints on
both decks with original pitch restored, Always Black Vinyl with colored labels
retained, INNER/LABEL/original marker placement and both visual-quality modes.
Captures show complete fitted cases and readable controls in the combined
12-inch view. Other record sizes and their control geometry pass software checks;
manual sensor/button/feel confirmation is separate.

| Theme / quality | Median reported FPS | Largest sampled p95 frame | Added underruns |
| --- | ---: | ---: | ---: |
| ARCADE / PERFORMANCE | 59.75 | 19.95 ms | 0 |
| 8BIT / PERFORMANCE | 59.94 | 19.17 ms | 0 |
| ARCADE / FULL | 48.19 | 26.72 ms | 0 |
| 8BIT / FULL | 49.14 | 26.15 ms | 0 |

Each finite sample used four seconds settling plus eight seconds collection in
the same combined playback context. FULL is not a 60-FPS claim. There were no
reported application errors or new underruns across the checks. The final state
has SUGAR selected, FULL quality and the owner's DOT / OUTER marker and black
preference restored, no contacts held and original pitch values restored. Saved
recording and launcher-entry hashes match their initial task values; installer
checks also verified unchanged preference bytes. The earlier requested stacked
monitors and fitted combined review remain selected; saved single framing is
retained. Broad workload endurance and independent listening/fidelity remain
outside this cosmetic validation.

## Last-used Settings shortcut — 2026-12-16

Final installed runtime:
`8c1f044494e3ed9fdf61e8a3807cd8648674331f825474e4f9ea5cdf9ba285df`.
The theme-only held-SETTINGS shortcut is superseded by last-used adjustable
Settings editing. CONTROLS.md, README.md, the illustrated guide and AGENTS.md
now describe the persistent target and name/value/scope/type feedback.

Validation completed:

- All 529 Python tests passed on the host and in the native Debian 12 ARM64
  source build. Coverage includes corrupt preference fallback and global-schema
  round trips, performance-focus isolation, current-value popup entry, discrete
  direction/wrap/toggles, continuous per-deck values, saved camera family,
  linked monitor/camera editing, frozen press ownership, preserved Settings
  cursor/marker draft, normal Settings/press-time export semantics, disabled
  modal/guide contexts, input-loss cancellation and inert held Operator push.
- Source-route checks retain active/current entry, clear stale drafts, display
  the owning deck, wait for the full preview interval while that deck is
  unfocused, and preserve the existing route validation/application paths.
  These route and linked-camera assertions are software checks.
- The full required native engine, DSP, input ABI, graphics, motion, file,
  shared-session and integration gates passed before packaging. The verified
  bundle's provenance source lock and changed Python modules match the source
  tree. No artwork, native audio algorithms or native budgets changed.
- An intermediate physical run exposed a release/redraw race: the popup could
  be cleared between the visibility check and reading its binding. Drawing now
  consumes the checked popup snapshot. A regression test clears the popup at
  that exact boundary; the corrected run passed.
- Launcher-input protocol checks on the physical GR-2 passed PALETTE current
  entry/change/release, global black-vinyl toggle/restore, remembered Deck 2
  tracking edits while Deck 1 was focused, held Operator push without a mode
  change, numeric warning-lead feedback/restore, and persistence across a
  controlled close/reopen. Actual device screenshots were inspected for choice
  and numeric name/value/scope/type feedback. These checks used injected input
  events, rather than manual switch/encoder/sensor operation.
- The installer preserved preference bytes during installation. Capture WAVs
  and launcher entry checksums remained unchanged through update/testing.
  Tested settings, playback intent, SUGAR, the combined view and Deck 1 focus
  were restored; PALETTE is left as the remembered shortcut target. Final
  reported output underruns were zero. The stock OS remained read-only.

Manual appearance/control feel, broad endurance and independent audio fidelity
remain outside this protocol validation. Owner acceptance remains pending.

## Delayed SETTINGS hint — 2026-12-16

Software-only change, deliberately not deployed or physically tested at the
owner's request. The installed runtime remains the prior recorded build.

- All 532 Python tests passed with the existing prepared artwork fixtures.
- Deterministic clock checks verify no hint before 400 ms and visibility at
  400 ms, for both normal and input-source shortcut popups. Quick release
  cancels the hint without changing normal Settings navigation. Turning before
  the delay shows the changed value immediately.
- Holding SETTINGS inside Settings creates no hold hint. Shortcut change
  feedback and source-route popup cards also remain hidden there; turning and
  release preserve the open menu. Existing ownership, persistence, source
  preview and redraw-race regression checks still pass.
- The complete software suite was repeated after updating the illustrated
  guide. Source locks and the committed source-only export were refreshed.

No new native build, runtime bundle, installation or physical-device checks
were performed for this change. Instrument testing remains deferred.

## 8BIT clearance and separated lighting — 2026-12-16

Installed runtime `4c70d5e7de8cf1176bbef5bae38b50f3fa8fd08e3dd8a7b458b959199447b3d3`. All 534 Python tests passed on the host and in
the complete required native Debian 12 ARM64 source build. Installer verification,
source-lock provenance and changed runtime modules matched the source tree.
Native lighting checks cover eight map slots and preserve older four/six-map
interfaces. Geometry checks cover both decks, all three record sizes, button/
rail bounds and component clearance. A new cache check rejects directional
painted glare in 8BIT's rotating body; its colored light maps remain separate.
One base surface batch is retained in both modes, with FULL using its relief
path. PERFORMANCE uses cached fixed illumination with rotating texture detail.

On the physical GR-2, launcher-input protocol checks verified SCHEME in Settings,
the 400 ms hint's early/late captures, suppression while holding inside Settings,
corrected 8BIT button hits and releases, and restored preferences/playback intent.
The harness uses saved display calibration; FWD/REV use push-pressure telemetry.
Actual screenshots were inspected for clearance, complete records, both quality
modes and feedback. These are injected-input/visual checks, not manual sensor
or control-feel acceptance.

Combined-view short timing samples, six reports after three warm-up reports:

| Quality | Before mean FPS / p95 ms | After mean FPS / p95 ms | Reported underruns |
| --- | --- | --- | --- |
| PERFORMANCE | 59.94 / 16.93 | 59.94 / 16.90 | 0 / 0 |
| FULL | 59.21 / 19.27 | 55.61 / 21.52 | 0 / 0 |

FULL's denser relief path costs additional frame time. Measurements are short
observations, not an endurance/fidelity claim. The 114 non-8BIT prepared pixel
payloads and the original six illumination slots remained byte-identical.
Saved capture WAVs and launcher entry checksums were unchanged through install/
testing. Installer preference bytes were preserved. SUGAR, FULL, combined view,
Deck 1 focus and the owner's tested settings were restored. Stock OS stayed
read-only. The held-button redesign was removed before this build; its browser
studies are retained solely for a future owner-requested implementation.

## SUGAR housing and spindle coherence — 2026-12-16

The owner identified excess left-case-to-vinyl distance on Deck 1. An initial
button-only correction aligned control coordinates but retained the mismatched
housing/spindle anchors; that was incomplete and superseded before this commit.
The final source-built runtime is
`618e20122e73418d8f47ec4bae17a3d27be5f022e212e585b978b0e4a9b36b15`.
It uses the original right housing/spindle layout for both decks. Left case to
platter-rim distance is 21.475524 mm on both; cap rim clearance is 14 mm on both.
Case bounds, cap/slider dimensions and label diameter are shared. Source
material/label coordinates remain independent of display anchors. An image-created
case-only plate removes old baked discs/rims and cap positions; the right
reference pitch/control print is shared in world coordinates. Distinct case
illustrations and original record/label materials remain.

Software: all 538 Python tests pass locally and in the native Debian 12 ARM64
build, with all required native DSP, mechanics, graphics, routing, file-worker,
decoder and application checks passing. New checks cover paired housing/spindle
projection, common hardware geometry, shared original cap sprites/lettering and
sampled whole-disc material alpha. Both SUGAR label/material payloads and all
lighting pixels are byte-identical to the previous source-built runtime; all
non-SUGAR prepared pixel payloads are also unchanged. Bundle verification and
exact source-lock/module comparison passed.

Physical instrument: the installed screenshot was inspected with complete
discs, no residual baked rim crescents, equal left-edge clearances and spindle
centers exactly one screen half apart. Protocol-injected touch events through
the launcher feed verified all four FWD/REV hits and release, simultaneous
opposing cap holds with one released independently, and both pitch-slider
endpoints with restoration of the original values. This establishes runtime
geometry and contact routing, not fresh manual finger-alignment acceptance.
SUGAR/FULL combined view, Deck 1 focus, pitch and transport intent were restored.
Capture WAV and launcher entry checksums stayed unchanged; installer preference
bytes were preserved. No stock OS writes were performed. The held-button
redesign is deferred and its renderer/builder is unchanged.

Timing: the first six-sample corrected-build observation was PERFORMANCE
59.95 FPS / 19.23 ms p95 and FULL 45.09 FPS / 26.55 ms p95, with zero reported
underruns. The older 59.94 / 53.12 FPS checkpoint was not sufficient to attribute
a regression. A controlled restart comparison used the same saved playback,
combined view, focus, contacts and quality choices, with three warmup reports
and twelve sampled reports per mode on each build:

| Mode | Previous runtime FPS / p95 ms | Corrected runtime FPS / p95 ms |
| --- | --- | --- |
| PERFORMANCE | 52.71 / 25.85 | 53.48 / 25.46 |
| FULL | 45.76 / 26.53 | 45.85 / 26.05 |

Both runs reported zero underruns. A separate corrected-build repeat measured
59.95 / 44.75 FPS, showing workload/window variation; do not treat these short
samples as a fixed frame-rate guarantee or audio-fidelity/endurance test.
The final verified installation is the corrected runtime above, restored to
SUGAR/FULL combined view with Deck 1 focus and no active contacts.

## Eighteen-scheme renderer review candidate — 2026-12-16

**Isolated implementation/software review; production integration and owner
acceptance pending.** New source is in `demos/appearance-redesign/`; no production
application source, input router, installed bundle or saved preferences changed.
The three exact held-control study files are unchanged and verified by SHA-256.
Built-in imagegen created complete material/recess artwork with high-effort
prompts retained in `ARTWORK.md`; rejected gain maps/atlases are not appearance
sources. Prepared faces, maps, review frames and compiler outputs remain under
ignored builder storage; original image-created artwork is source.

Software validation:

- Native candidate compiled with C11/O2 and all warnings as errors. Its 432
  scheme/deck/size/black/quality combinations pass stopped bit-repeatability,
  angle periodicity, signed texture motion, stationary broad illumination,
  FULL-vs-PERFORMANCE common-corner differences (at most two color units),
  paired-deck source-direction differences, finite bounds and invalid inputs.
- Three offline asset/geometry gates pass: exact study hashes; all 36 complete
  control assemblies with registered released/held bounds, opaque face centers,
  transparent exterior, minimum 10 mm platter-rim / 4 mm case / over 8 mm
  inter-button / over 15 mm pitch-slot clearance; and neutral black/no broad
  angular albedo glare. Measurements include complete candidate recess/shadow
  rectangles and preserve calibrated record radii/spindle coordinates.
- Native baseline `tests/graphics.c` regression checks pass. No application
  behavior was modified; full application/ARM64 integration gates are pending.
- Browser checks exercise all 18 schemes and all four held selections per
  scheme, representative 7/10/12-inch, both identities, single/combined views,
  all six monitor guide layouts, black override and forward/reverse/scratch/
  stationary comparison operation. Both quality frames have native 1024×600
  pixel dimensions and undistorted displayed aspect. Widths 390 and 1500 fit;
  zero script errors. This is coverage across these cases, not the full Cartesian
  product of all view/settings combinations. Browser cadence is not performance
  evidence. Monitor guides are illustrative, not production monitor integration.
- All eighteen paired images and per-deck enlarged released/held gallery pairs
  are available for direct study comparison. Scheme-wide paired material frames
  and all 36 per-deck control pairs were visually inspected in the isolated viewer. Owner direction/final fidelity
  acceptance remains open; source geometry checks cannot establish touch feel.

Cost review: 11,523,600 bytes of native candidate corner tables (a projected
6,163,920-byte increase over the old eight-slot light/relief arrays if replaced),
5,214 / 13,854 surface vertices per PERFORMANCE/FULL deck versus 3,486 / 9,246
in the existing separated-light path, one surface batch per deck with no additive
reflection pass. The isolated renderer's active scheme uses 8,327,680 bytes of
textures plus a 277,080-byte vertex buffer, dropping textures on scheme changes;
its HTTP cache is bounded to 24 compressed frames. This is not a production
memory saving or a measured installed rendering cost. Legacy generic-sheen
paths have separate baselines. All image/map preparation stays outside playback.

A read-only observation of the unchanged physical build sampled 12 status reports
about 1.1 seconds apart: RISOGRAPH/FULL combined view, both decks playing,
no held records. Median reported FPS 53.6763, p95 frame interval 22.4787 ms,
maximum frame interval 28.3609 ms, draw time 17.0590 ms, present time 1.3592 ms;
reported output underruns remained 0 → 0. Reports contain overlapping rolling
windows. This uncontrolled observation is **not** a matched candidate before/
after comparison and does not establish output fidelity, latency or endurance.
No candidate was installed and no input actions/preferences/data were changed.

Pending after direction approval: faithful production integration; clean native
Debian 12 ARM64 build/full gates; source/cache/fallback/Settings-preview agreement;
all-scheme/deck/size/camera/monitor/state coverage; instrument hit alignment,
independent holds/releases and input-loss cancellation, simultaneous gestures,
shared volume and return/reopening; matched before/after timings and reported
underruns. Neither this prototype nor concept approval closes those gates.

## Physical visual-review installation — 2026-12-16

The owner explicitly requested seeing the existing candidate on the physical
GR-2 before deciding. Appearance is **not approved**: recorded feedback says
CD-like highlights, a preference for the preceding RISOGRAPH vinyl and loss of
retro/pixel aesthetic fit. AGENTS.md records preserving distinct per-scheme and
per-deck pressing character. No material revision was substituted before this
first device review.

Optional review integration connects the same candidate C renderer/artwork to
the actual application's record angle, quality/black controls, Settings preview,
per-deck chassis and registered FWD/REV hit bounds. The normal renderer and hits
remain the default in builds without explicit review assets. Review assets are
source-derived pixel caches with verified source/file hashes; both audio engine
and optional renderer were compiled from source in the native Debian 12 ARM64
builder. The audio-engine source and physical mappings are unchanged.

All 540 Python tests, required native build gates, the 432 native candidate
combinations and bundle verification passed. Two new software gates verify one
candidate surface submission with no old additive sheen for every scheme/deck/
quality/black state and candidate draw/hit bounds without changing default hits.
Runtime identity: `571e72e055385cd3354f0b2189753e07a2b2a34ab954387933c99f9bf9588f3b`.
The preceding `618e20122e73418d8f47ec4bae17a3d27be5f022e212e585b978b0e4a9b36b15`
release remains present for atomic rollback. The verified installer preserved
preference bytes; recordings and launcher metadata hashes were unchanged. No
owner-data backups were created. Only writable application/staging storage was
used; stock OS filesystems were not made writable.

The application reopened with its selection/transport restored. CLUB/FULL,
combined view, Deck 1 selected, both decks playing, zero contacts was confirmed.
Physical screenshots show the candidate in the actual live app. Launcher-feed
protocol checks on the physical instrument verified all four FWD/REV center
hits/releases, simultaneous Deck 1 FWD plus Deck 2 REV, and cancellation of one
contact while its peer remained held. All injected contacts were cancelled and
both push pressures returned to zero. Output underruns stayed zero. These are
protocol-driven application checks, not owner-operated sensor/touch validation,
manual visual acceptance or kernel-disconnection tests.

Finite pre-install summaries (12 reports per quality) were PERFORMANCE 59.9429
FPS / 16.9716 ms mean reported p95 and FULL 54.8923 FPS / 22.0992 ms. Candidate
summaries were PERFORMANCE 59.5835 FPS / 20.8555 ms and FULL 41.4269 FPS /
29.0224 ms, zero reported output underruns throughout. Both summaries report
both decks playing with capture routes other-deck/analog, combined view and
Deck 1 selected. The pre-install summary did not retain the complete scheme,
actual FILE/LIVE head, camera and waveform context, so this is not a controlled
same-scene acceptance comparison. Report intervals contain overlapping rolling
windows. FULL is visibly more expensive and remains unoptimized; no audio
fidelity, latency, endurance or performance acceptance is implied.

The running review reports 150,029,312 bytes of tracked texture payloads
(excluding driver/framebuffer overhead and the separate font atlas), 11,523,600
bytes of native corner tables and 5,214/13,854 surface vertices per PERFORMANCE/
FULL deck. It drops replaced chassis/material/legacy-atlas textures. The old
atlas-count-derived status field says layered; the explicit visual-review flag
and vertex counts describe the actual single-batch candidate. Startup prepares
all assets before audio starts. The review remains optional and rollback-ready.

Focused RISOGRAPH on that historical optional package reported PERFORMANCE
59.94 FPS / mean reported p95 16.93 ms and FULL 50.18 FPS / 21.93 ms, with zero
reported output underruns. Launcher-feed checks covered both decks' four cap
centers and independent cancellation; these were not owner finger/feel checks.
All-scheme physical validation, exact matched performance comparisons, manual
appearance/gesture/feel and final acceptance remain open. The immediate task is
to let the owner inspect the existing candidate in motion, then revise or revert
according to that review.

## Approved controls, stock pressings and popup time — 2026-12-16

Owner approved the new rendered buttons/order and rejected uniform/CD-like
vinyl. The current default build freezes the exact reviewed released/held
assemblies as 36 per-deck PNG boards with pixel/source SHA-256 provenance.
The standard-library builder decodes them without resampling/model/font runtime
dependencies. States share the existing chassis texture hole and native batch;
draw/hit rectangles come from one bounded function. At the smallest formerly
usable camera a short visible cap can receive fractional-pixel expansion to the
24-pixel touch minimum, while retaining clipping and component clearance.

Current physical runtime:
`6ec4a5230c293c61f0a6ef1f09940fd2946976d1407f2e91bd4b2bac5a1b6a2d`.
Optional rejected-vinyl flags/assets are absent. On the instrument, the core
shared-library SHA-256 and all 17 preceding material/light cache SHA-256 values
match the pre-review `618e20122e73418d8f47ec4bae17a3d27be5f022e212e585b978b0e4a9b36b15`
release exactly. This establishes restoration of those inputs, not listening
fidelity. Recordings, installer preference bytes and launcher-entry hashes were
unchanged. No OS filesystem was made writable or owner-data backup created.

All 547 Python tests and required native Debian 12 ARM64 gates passed. New gates
verify every frozen cap board's exact pixel digest, both identities' shared
bounds/clearance, Settings hold-release without Operator across hint/expiry and
fresh clicks, all three global saved popup profiles, discrete/shared editing
and compact Settings bounds. Existing mixed-five-contact/rim/hold tests pass.

Physical launcher-feed protocol checks on 8BIT verified all four cap centers,
press/release signs and independent peer hold after cancelling the other contact.
All injected contacts were released, with zero push pressure and reported output
underruns. The earlier review also checked CLUB/RISOGRAPH; those were the older
optional review package, not complete current all-scheme validation.

A Settings hold with no Operator movement showed its hint; release kept view 0.
A fresh short click opened Settings. Global DISPLAY / POPUP TIME cycled LONG,
SHORT, MEDIUM, synchronised both controllers and saved MEDIUM once under
`global_settings`, with no per-deck duplicates. Mode, current 8BIT scheme,
combined view, Deck 2 focus and both playing states were restored. A second
fresh hold targeting POPUP TIME also stayed in performance on release. The
physical screenshot shows all 13 DISPLAY cards fitting the 1024×600 screen with
retained label/value font sizes. Reported output underruns remained zero.

Default MEDIUM timings preserve brief zoom feedback 1.1 s, value/button feedback
1.4 s, detailed/queued feedback 2 s, file errors 3 s and track browsing 5 s.
SHORT/LONG values are in CONTROLS.md and Settings help. Route-error explanation
uses the same 2/3/5 s error profile. Source-route auto-apply timing, manual
confirmation and the 400 ms hold threshold are unchanged. Unit gates establish
exact durations; physical checks establish selection/global save and gesture
routing. Owner-operated physical reading/touch comfort remains qualitative.

A second isolated lighting study captures all 36 preceding pressings, separates
broad illumination from their actual high-frequency material per color channel,
and aligns each finish's response to one scene emitter. It generates no uniform
replacement groove recipe. Its 432 native cases pass frozen illumination under
signed texture travel, stop repeatability and wrap. Browser checks pass every
scheme/held selection, motion modes, representative sizes/monitor guides and
390/1500-pixel aspect/overflow with no script errors. Native arrays use 1,092,072
bytes; surface counts are 3,486/9,246. Source-pose reconstruction mean error is
under 3.2/255 in the inspected annulus, before deliberate light reorientation.
This is an isolated study, not installed or physically accepted. Final source
atlas/high-resolution platter integration and matched physical costs remain open.

## Approved retained-pressing integration — 2026-12-16

Owner explicitly approved BOTH the second browser lighting study and the current
GR-2 build with new buttons and popup settings. This authorizes faithful second
study integration and supersedes its pending-scope notes above. The rejected
uniform/CD-like first study is historical, not the current material foundation.
The restored-pressing `6ec4a523...` checkpoint above was approved on-device;
appearance acceptance of the newly integrated lighting remains separate.

Source-built native Debian 12 ARM64 runtime installed:
`ba1d9a2b545466c1df54bae4ee6a06b33b640f223dace71b7f1eb41c0daaa075`
(383 manifest-verified package files). Installer preference bytes, recording
hashes and launcher metadata remained unchanged. Both playing states, RISOGRAPH,
combined view and Deck 2 focus were restored. The preceding immutable runtime
remains available. No stock OS mount changed and no owner-data backup was made.

The default path uses exact approved source albedo/light pairs for all 36
identities plus their own black variants. Frozen PNG provenance stores exact
pixel digests; the standard-library builder converts them without resampling.
One scene emitter registers each retained material's broad response, with
different left/right incident angles. The native production wrapper shares the
study's vertex/lighting implementation and preserves the original 2048px metal
platter sampling, spindle and lamp/strobe geometry. An empty mat replaces the
hidden old 12-inch painted record so smaller sizes cannot reveal it underneath.
FULL receives finer fixed-field sampling; extra generic/additive sheen is gated
off for this path. Only material coordinates follow the signed record angle.
This is an art-directed response field, not a measured physical BRDF.

All 549 Python tests passed on host (5.831 s) and the native builder (6.170 s),
with all required native/audio/file gates. 432 C cases cover every scheme, deck,
size, black and quality combination: stopped determinism, reverse texture travel
under unchanged light colors, wrap, bounds and production atlas coordinates.
The exact cached source pixels, neutral black, guarded atlas cells and separation
from the full-resolution platter are checked. Actual `PhysicalArtwork.draw`
passes 864 scheme/deck/size/black/quality/released-held combinations in the
software renderer, with extra additive sheen explicitly rejected. Frames are
exploratory visual evidence; they establish no instrument timing/touch/audio claim.
All-scheme production-atlas galleries and the previous browser/geometry checks
retain motion, layout and aspect coverage. The exact original studies remain
unchanged; buttons use the same approved boards in that renderer and production.

Bounded resources: one 4096² RGBA shared atlas = 67,108,864 bytes, prepared native
light/geometry arrays = 1,092,072 bytes, surface vertices = 3,486 PERFORMANCE /
9,246 FULL per deck. Startup packs all materials before audio starts; no texture,
map or decomposition work occurs during playback. The actual software path
tracks 139,035,648 texture bytes across its full surface/chassis/label set,
excluding font/driver/framebuffer overhead. The shared atlas replaces per-size
legacy atlases and per-deck surface textures rather than retaining both sets.
A matched startup-only software allocation count using the preceding renderer's
three per-size atlases and original surface caches is 196,379,648 bytes, versus
139,035,648 for the integrated source (57,344,000 bytes / 54.69 MiB less). Both
counts use the same chassis/label/cap preparation with no audio opened. This is
tracked texture payload, not measured driver residency or hardware peak RSS.

A fresh before/after check on the physical GR-2 matched RISOGRAPH, both 12-inch
records, combined view, Deck 2 focus, both playing, HORIZONTAL STACKED monitors,
calibration, saved single/combined cameras and framing. Eight status reports per
quality were averaged after three settling reports. Status windows overlap;
source samples, instantaneous phase and waveform content were not replayed.
The first after attempt was discarded after owner navigation interrupted it;
the completed pass followed the owner's agreement to leave controls untouched.

| Physical RISOGRAPH | Before 6ec4a523 | Integrated ba1d9a2b |
| --- | ---: | ---: |
| PERFORMANCE mean reported FPS | 59.916 | 59.794 |
| PERFORMANCE mean reported p95 frame ms | 17.104 | 20.154 |
| FULL mean reported FPS | 52.190 | 45.216 |
| FULL mean reported p95 frame ms | 22.482 | 26.463 |
| Reported output underruns | 0 | 0 |

FULL's rendering cost is higher; the approved appearance has not been reduced
to conceal it. These finite observations are not latency, audio fidelity,
endurance or owner performance acceptance. Manual physical touch/encoder feel,
listening and acceptance of the integrated appearance remain owner checks.

Owner feedback during this run: the PERFORMANCE/FULL difference is not visibly
sufficient to justify FULL. The owner requested the preceding build on-device
for comparison after the checks. Treat the integrated lighting as a retained
candidate, not final FULL/appearance acceptance; AGENTS.md records the reusable
requirement that quality modes must deliver visible value for their cost.

The owner clarified that the missing cue is uneven vinyl surface response:
local highlights should shift as actual rotating roughness/relief passes through
the fixed reflection. The integrated second study retains rotating albedo but
has no angle-dependent normal/roughness response; FULL only changes sampling.
That omission explains the reported lost movement. Restore a subtle response
specific to each pressing in a new prototype, tied to signed record angle and
stationary when stopped. Do not silently change the comparison candidate.

Completed physical launcher-feed protocol pass on integrated `ba1d9a2b...`:
all 18 schemes rendered both PERFORMANCE and FULL in the instrument's actual
combined view. All four cap centers per scheme produced the correct FWD/REV
signs and released; simultaneous opposite-deck holds survived cancellation of
one contact independently, then all contacts/push pressure returned to zero.
Both identities therefore participate in every scheme. Screenshots were captured
in each quality. All 18 passes reported zero output underruns. This is real
instrument rendering/protocol evidence, not owner finger/feel acceptance.
Record-size/black combinations are covered by the native/software matrices;
this physical pass used 12-inch themed records, not an all-size/all-black panel
or finger sweep. RISOGRAPH/FULL, combined view, Deck 2 focus and both playing
states were restored after the pass. Manual listening, physical contact behavior
and acceptance of the missing surface-response refinement remain open.

The production browser path separately passed all 18 schemes, four held-state
selections, representative 7/10/12 sizes, every monitor guide, single/combined
views, stationary/forward/reverse/scratch motion and 390/1500px responsive aspect
checks, with zero script errors. These remain software visual checks.

Comparison state after checks: at the owner's explicit request, atomically
selected the preceding immutable `6ec4a5230c293c61f0a6ef1f09940fd2946976d1407f2e91bd4b2bac5a1b6a2d`
release, preserving the approved buttons, Settings hold fix and popup profiles.
Every old-release manifest member was verified. Installer preference bytes,
recordings and launcher metadata remained unchanged. A first automation attempt
mistook retained status for readiness; it was discarded and corrected to wait
for a fresh report from the requested runtime before panel events. Final
read-only verification confirms original pressing path (no approved-pressings
candidate flag), RISOGRAPH/FULL, view 0, combined scene, Deck 2 focus, both decks
playing, no contacts and zero reported output underruns. The integrated
`ba1d9a2b...` release remains available. No further automated device gestures
are pending; the owner can compare the preceding response in motion.

## RISOGRAPH option 3 curvature preview — 2026-12-16

The owner assigns stable comparison names: option 1 is the running original
vinyl-response build `6ec4a523...`; option 2 is the newer separated-pressing /
shared-light candidate `ba1d9a2b...`. Full identities are recorded in
[demos/vinyl-lighting-v3/options.json](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v3/options.json) and AGENTS.md. Option 3 is an isolated
RISOGRAPH proposal; no installation or physical test was performed for this
preview request. The instrument was left on option 1.

The first interpretation used localized shallow patches. The owner clarified
that the intended material is slightly curved/bent vinyl, with different
curvature per deck AND per theme. The revised option 3 uses gentle compound
quadratic/cubic height profiles: blue's principal bow/asymmetric curl differs
from red's bow/curl/twist. Only normal response changes; calibrated dimensions,
spindle, material UVs, label rotation, strobe geometry and contacts stay intact.
No corresponding source artwork, approved buttons, options 1/2 or production
rendering code changed. Future schemes need individually designed profiles;
this native preview explicitly accepts RISOGRAPH only.

Startup differentiates each height profile into a 256² normal map and prepares
spatial derivatives of option 2's same per-deck light response. These maps retain
its single scene emitter and spatially different paired incident direction.
For each actual signed record angle, native code samples the material normal,
rotates it into deck coordinates and bends the existing reflection through those
derivatives. It has no elapsed-time input, second glare pass or geometry wobble.
Local illumination response is capped at ±18/255 per channel before multiplication
with the vinyl. Both quality modes receive the same curvature, with their
preceding mesh densities. This alone does not establish FULL's visible value.
Additional prepared normal/gradient arrays occupy 1,516,592 bytes. Option 3
hardware cost, audio, timing and physical behavior remain unmeasured.

Strict C11 shared-library compilation passes with -Wall -Wextra -Werror.
120 actual-map cases cover both RISOGRAPH identities, three sizes, black/themed
vinyl, both qualities and five signed angles. Native checks verify exact option
2/3 geometry/UV/alpha agreement, response bounds, stopped determinism, angular
wrap and returning to an angle after reverse travel. All pass on the revised
curvature implementation; no independent animation can continue after stop.

The visual viewer uses actual PhysicalArtwork.draw paths for all three options
with matched camera/exposure/angles. Eighteen 60-frame/s H.264 visual clips cover
three options × two qualities × forward/reverse/scratch. Forward has 108 frames
per revolution (33⅓ RPM); reverse reorders that sequence; scratch supplies the
same signed oscillating angle sequence to each renderer. Encoded rate is for
smooth exploration and is not instrument FPS/timing evidence. Stationary/angle
inspection renders live native frames. Deck crops are labelled enlarged;
paired scene/native-width views are available. Generated video/images/libraries
stay in ignored build storage and outside the source export.

The revised browser checks pass options 1/2/3, both qualities, blue/red/both views,
forward/reverse/scratch/stop, a negative manually selected angle, stopped-frame
stability, and 390/1500px responsive layouts with zero script errors. This is
software-only visual/wiring validation. Owner decision on the curvature remains
pending; no acceptance or GR-2 performance conclusion is inferred.

## Playable-curvature requirement recorded — 2026-12-16

Documentation-only owner clarification: vinyl curvature must be physically
plausible and realistically playable, from entirely flat through restrained
noticeable bends, without extremes. Shape-derived normals and reflection must
agree at meaningful physical scale under one stationary scene light; do not
amplify shading independently to imply an impossible bend. Theme/deck distinction
does not require every pressing to be warped. Existing option 3 remains an
exploratory visual proposal whose effective height/reflection gain has not been
physically validated. AGENTS.md and ROADMAP.md record that remaining work.
Checked the documentation diff for whitespace and consistency. No renderer,
assets, settings or installed build changed; no software/runtime/physical tests
were needed or performed for this documentation-only change.

## Physically scaled RISOGRAPH curvature preview — 2026-12-16

Applied the owner's physical/playable-curvature constraint to option 3 without
changing the installed GR-2 build or production renderer. The two profiles now
have millimetre units, a flat seated inner 50 mm, a smooth quintic radial blend
and nonnegative lift. Blue/red have different angular profiles. Twelve-inch
height bounds are 0.30 / 0.22 mm and scale down with record radius.

Actual sampled geometric maxima across 7/10/12 sizes: blue height 0.293115 mm,
slope 0.488374°, vertical acceleration at 45 RPM 4.437561 mm/s²; red height
0.192352 mm, slope 0.320492°, acceleration 4.339192 mm/s². Heights and gradients
come from the same smooth surface. These are geometric plausibility checks;
cartridge compliance, stylus tracking and manufactured-record playability have
not been physically tested or certified. No such claim is inferred.

Removed the arbitrary slope/reflection gain. A normalized GGX/Smith response
uses the actual shape normal and the one fixed point emitter, with overhead
orthographic view and original paired spindle positions. The retained pressing
artwork/flat illumination remain an artistic material calibration, not measured
PVC reflectance. No extra light, glare layer, geometry wobble or independent
animation is introduced. Flat mode is exactly option 2. Prepared shape arrays
use 4,718,608 bytes. The earlier ±18 clamp/gradient-field model is superseded.

Strict C11 compilation passes. All 120 signed-angle/deck/size/black/quality cases
pass unchanged geometry/UV/alpha, stopped repeatability, wrap and return-to-angle
checks; flat output matches option 2 byte for byte. Height is nonnegative, the
seated centre has zero lift, and sampled slopes stay below 0.01 mm/mm. Largest
observed illumination-channel difference from option 2 is 9/255; response is
small because the surface is genuinely shallow, with no visibility amplifier.
Regenerated all eighteen visual motion clips from the revised native path.

The revised browser checks pass both gentle/entirely-flat selections, options
1/2/3, both qualities, blue/red/both views, forward/reverse/scratch/stop, negative
angle input and stopped-frame stability. Responsive checks pass at 390/1500px
with zero script errors. These are software-only checks; option 1 on the GR-2
was neither changed nor tested by this preview task.

## Researched all-theme option 3 lift preview — 2026-12-16

Owner requested web research and multiple lift levels across all decks/themes.
Research context and primary-source links are in demos/vinyl-lighting-v4/RESEARCH.md.
No reliable measured population distribution of common lift was found.
WhiteBridge's repair classification lists mild 0.1–1 mm; Pirates Press's 2 mm
manufacturing allowance and Kuroneko's 0.5 mm ordinary-format flatness condition
are different limits. The selected preview ceiling is the mild category's 1 mm,
not the largest manufacturing/specialty exception. This does not certify
playability for every cartridge or measurement method.

The explicit 36-pressing assignment uses 0, 0.15, 0.25, 0.30, 0.50, 0.75 and
1.00 mm nominal peak lift above a seated flat reference at 12-inch size. Smaller
sizes scale down. Nonflat pressings have different harmonic balance, curvature
axis, secondary/third components and radial progression; three pressings are
intentionally entirely flat. Each black variant keeps the corresponding
pressing's physical shape. Materials, light colors/incident differences, labels,
controls and pixel contours retain their actual scheme/deck sources. A single
stationary emitter drives normalized GGX/Smith response to shape-derived normals.
No animation time, unrelated glare pass or artificial slope amplification is used.
Production renderer and physical installed option 1 were not changed or tested.

Strict C11 shared-library compilation passes. 2,160 actual-map cases cover all
18 schemes × both identities × black/themed × 3 sizes × both qualities × 5 signed
angles. They pass exact option 2/3 geometry/UV/alpha and flat comparisons, stopped
repeatability, wrap and return-to-angle reversibility. Sampled heights are
nonnegative and never exceed 1.00001 mm, with a flat seated centre. Across all
36 shapes and sizes, largest sampled height is 0.999984 mm, slope 1.756275°,
and vertical acceleration at 45 RPM 14.839865 mm/s². Largest observed illumination
channel difference is 33/255 before material multiplication. Numerical geometry
is not physical stylus tracking, listening, timing or cartridge certification.

All 324 clips (18 schemes × 3 comparison options × 2 qualities × 3 motions)
and 18 paired galleries are generated through actual PhysicalArtwork.draw paths.
Forward uses the same 54 angles per 1.8 s revolution at 30 encoded frames/s;
reverse reorders the sequence and scratch uses matching signed angle inputs.
This encoded rate is for visual exploration, not GR-2 FPS evidence. Browser
checks pass stopped native frames in every scheme, representative moving metal /
RISOGRAPH / pixel schemes in both qualities, flat override, negative angle,
blue/red/both framing and 390/1500px responsive layout, with zero script errors.

Prepared normal/height arrays and ready flags occupy 84,934,944 bytes (81.0003
MiB), versus the earlier RISOGRAPH-only 4,718,608 bytes. The fixed parameter
source table adds 2,880 bytes; existing option 2 light/geometry arrays are shared.
This bounded startup allocation is a documented preview increase. Whole-process
peak memory/driver residency and instrument frame cost remain unmeasured; the
cost is not implicitly approved for production. Generated libraries, clips,
images and checks stay under ignored build storage. No device action was taken;
owner review of this all-theme option 3 proposal is pending.

## Option 3 physical package, lossless review and assembly fixes — 2026-12-16

The owner explicitly requested option 3 on the physical GR-2, then authorized
the instrument for investigation of BAUHAUS's right control-column rule and
ARCADE/8BIT's misplaced lamp reflections, including checking other schemes.
Initial optional review runtime was
`295fe652c5491fac79a01789d679400a05ee268eaaf5ef0327276643c37f9744`; its
core was byte-identical to option 2. Current assembly-fix review runtime is
`58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53`.
Its native graphics core changes for registered lamp rendering; audio source
and control mappings do not change. Options 1 and 2 remain immutable comparison
releases. The installed curvature is still the previously reviewed all-theme
GGX response, not the later reflection-contour study. Appearance is not accepted.

Build with the explicit `--curvature-review` flag. Normal builds retain option 2
without angle-dependent relief. The optional module validates all 36 assigned
profiles, prepares maps before audio starts, and replaces only the record surface
function. Native shape arrays occupy 84,934,944 bytes, plus 1,092,072 bytes of
separately prepared illumination/geometry tables. Peak 12-inch lift is at most
1 mm, with lower assigned values and flat pressings; this does not certify stylus
tracking. The owner continues to find this installed response too subtle.

BAUHAUS's right control-column horizontal rule moves from source y315/316 to
y263/264, along with the blue field's lower boundary. It aligns within 0.5 mm
of Deck 1's corresponding control-column rule. The complete original calibrated
record, spindle, cap geometry and hit regions remain. The right cap sheet was
recomposed over the repaired chassis; every opaque face/letter pixel is checked
against the approved face. The source PNG and exact provenance are retained.

The shared legacy lamp anchor did not match multiple illustrated apertures.
Offline source-skin registration now supplies all 36 actual assembly positions.
Moving strobe samples use those fixed world positions; the static rim response
uses the same source. Neutral startup platter generation removes baked legacy
LED lighting first. Red response suppresses neutral white rather than clipping
its centre pale and leaving displaced saturated shoulders. One cached rim mesh
uses the existing atlas/batch; no new GPU texture or draw batch is introduced.
Per native library, lamp table/mesh/ready arrays reserve 2,156,580 bytes, plus a
4-byte preparation flag; the main library prepares them. The optional curvature
library also contains that reservation but does not prepare its unused lamp
tables. Python's surface buffer grows by 35,080 bytes and its new strobe buffer
is 105,600 bytes. The 64 MiB GPU atlas size is unchanged. The temporary neutral
platter allocation is 2 MiB and freed during startup. These are source-derived
array/allocation sizes, not a whole-process resident-memory measurement.

Clean native Debian 12 ARM64 build passes 551 Python tests (6.070 s) and the
required native/audio/file gates. Its added checks pass 864 per-assembly moving
strobe cases (metal/pixel, signed angles, fixed light direction, rim-only mesh
and neutral source) and 2,160 optional curvature cases. Final host run also
passes all 551 Python tests (6.634 s), strict C11 lamp checks and source checksums.

Physical update verified every runtime manifest member and preserved preference
bytes during installation, owner recording hashes and launcher metadata. No stock
mount was made writable, no operational user-data backup was created, and no
recording was exported. Existing shared Master/Phones and launcher input ownership
remain. The package starts with active output and zero reported output underruns.

Protocol-driven checks on the real GR-2 cycle all 18 schemes in PERFORMANCE and
FULL, capturing both actual decks in the combined view: SILVER, CLUB, CLASSIC,
EMBER, ARCTIC, PLUM, SIGNAL, DESERT, PAPER, NOIR, DUB, BAUHAUS, RISOGRAPH,
ORBITAL, INDUSTRIAL, ARCADE, SUGAR and 8BIT. All 36 scheme/quality captures have
zero reported output underruns and no held contacts. Inspected full-size BAUHAUS,
ARCADE and 8BIT captures and the complete 18-scheme contact sheet. This is actual
instrument rendering/protocol evidence, not owner visual approval or physical
finger testing. Software/native fixtures cover the unchanged geometry paths;
this pass does not claim a new exhaustive physical size/monitor/touch matrix.

Matched runtime comparison uses the same combined camera, HORIZONTAL STACKED
monitors, two playing decks and unchanged sources. Each sample has three fresh
settling reports followed by six rolling telemetry reports. The initial corrected
run gave RISOGRAPH PERFORMANCE 59.69 FPS / p95 17.33 ms and FULL 47.75 / 23.09;
8BIT PERFORMANCE 59.82 / 17.22 and FULL 49.17 / 23.14. The preceding runtime
then gave RISOGRAPH PERFORMANCE 56.45 / 22.33 and FULL 41.78 / 28.27; 8BIT
PERFORMANCE 58.93 / 20.66 and FULL 42.94 / 27.49. All report zero output xruns.

The apparent FULL speed improvement did not reproduce after restarting the
corrected runtime. A second six-report FULL sample gave:

| Scheme | Preceding FULL FPS / p95 ms | Corrected post-restart FULL FPS / p95 ms | Output xruns |
| --- | --- | --- | --- |
| RISOGRAPH | 41.78 / 28.27 | 40.99 / 29.21 | 0 / 0 |
| 8BIT | 42.94 / 27.49 | 43.09 / 27.88 | 0 / 0 |

These finite, ordered runs do not isolate thermal/frequency/rolling-statistic
variation or guarantee a frame rate. Record the observed roughly 0.4–0.9 ms p95
increase after restart, rather than claiming the initial speed gain. No audio
fidelity or manual scratching conclusion follows from an xrun counter.

The browser presentation regression used lower-rate chroma-subsampled video.
Lossless native label interiors for SILVER, CLUB, CLASSIC, PAPER and NOIR are
byte-identical between matched options 1/3; the source labels were not reduced.
Default motion now predecodes 108 native PNG pairs on one angle timeline, with
explicit old-bitmap release and native-width inspection. Maximum decoded frame
payload is 530,841,600 bytes per comparison pair, plus browser overhead; this is
not an instrument allocation. Exact full-canvas PNG agreement, all 18 stopped
schemes, representative moving metal/RISOGRAPH/pixel examples in both qualities,
reverse/scratch/stop, negative angles and 390/1500px layout pass without script
errors. Historical encoded clips are no longer the default animation source.

Final targeted protocol checks on the installed corrected runtime pass FWD and
REV hit/release on both decks, simultaneous opposite holds, cancellation of one
contact while its peer stays held, and complete final release for BAUHAUS, ARCADE
and 8BIT. All report zero output underruns. These were launcher-input protocol
checks on the physical instrument, not human finger confirmation or kernel
input-loss/disconnection testing. The earlier approved control implementation's
all-theme checks remain historical evidence; no new all-theme finger pass is
claimed. Final state is 8BIT / FULL, combined view, Deck 2 selected, both playing,
zero contacts, corrected runtime restored.

## Revised reflection-contour option 3 study — 2026-12-16

The owner still cannot see raised vinyl areas moving through the reflection.
The next isolated study replaces a brightness-only response with normal-driven
redirection of the retained empirical reflection field. The surface has localized
gentle edge lift plus a smaller secondary component, distinct axes/balance per
pressing, a seated inner 50 mm and the unchanged 0–1 mm assigned peak limits.
The light/view half vector is rotated into the actual curved tangent plane.
No slope amplification, unrelated glare overlay or independent animation is used.
The empirical material-field approximation is not a measured PVC BRDF or an
elastic record/cartridge simulation. The installed renderer is unchanged by it.

The new high-effort image-created material board and exact prompt/provenance are
in [demos/vinyl-lighting-v4/art/ARTWORK.md](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v4/art/ARTWORK.md). It uses actual pressing-plant and
RISOGRAPH references as visual guidance. External reference photographs are not
redistributed; the generated board is clearly illustrative and is not a deployed
texture, height map or proof that the renderer matches its appearance.

Strict C11 compilation passes. All 2,160 actual-map cases pass unchanged
geometry/UV/alpha, exact flat reference, signed-angle wrap/return and stopped
determinism for every theme/deck/size/black/quality combination. Largest sampled
height is 0.9999994 mm and slope 1.756296°. RISOGRAPH's sampled 45-RPM vertical
accelerations are 18.96373 / 10.86230 mm/s². Maximum illumination-channel
difference is 47/255; a numeric difference does not establish visible success.
The same 84,934,944-byte map allocation is reused, plus 288 bytes of profile
normalizers. All expensive height/normal generation is at startup.

The separate browser viewer compares the preceding option 3 against the revised
actual native renderer at identical angle/camera/exposure. Its checks pass exact
whole-canvas PNG agreement, forward/reverse/scratch/stop, new PERFORMANCE versus
new FULL, sizes 7/10/12, black vinyl and representative original/illustrated/pixel
schemes with no script errors. It has been opened for owner review. This is
software visual exploration only: no new instrument timing, stylus playability
or physical interaction claim is made for this revised study. Acceptance and
integration remain pending; approved controls remain in the physical build.

## Offline ray-tracing study rejected; redesign paused — 2026-12-16

Owner asked for stronger curvature and prerendered ray tracing, then rejected
the resulting appearance and requested keeping the current physical GR-2 build.
The bake and viewer were stopped. No device write, release switch or runtime
installation occurred during this experiment. A read-only check confirms
retained runtime 58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53.
The owner decision is a pause, not final acceptance of the retained vinyl.

The archived experiment uses actual Mitsuba 3.9.1 scalar CPU path tracing with
a displaced polar mesh, geometry-derived normals, anisotropic dielectric
material, the original separated albedo, one shared world-position area light,
and calibrated per-deck camera registration. Native labels, controls, rim and
chassis remain exact pixels; only the vinyl annulus is ray traced. Comparisons
use flat, 1 mm / 0.5 mm and stronger 2 mm / 1 mm peaks. The stronger setting was
a requested isolated exaggeration, not a certified playable record.

24 geometric/camera cases passed: radius preservation, bounded lift, supported
centre, unit normals, signed-angle geometry and identical world emitter transform.
Sampled mesh maximum lift was 1.99999595 mm, maximum vertex-normal slope 3.302983°.
Identical repeated stopped Mitsuba renders and preserved native label/assembly
pixels also passed. These checks do not establish desirable appearance or real
cartridge tracking. No instrument performance/audio claims follow.

At cancellation the stronger pair had 108 completed hybrid frames, the gentle
pair 24 and the flat pair one, with 108 native reference frames. Frames use
96 samples/pixel, 384px ray-traced discs within preserved 1024×600 assemblies,
and a lossless 108-angle target sequence. The viewer had been opened with actual
completed stills and render progress; subsequent motion availability must not
be confused with a completed browser test. The complete flat/gentle motion and
full animation/browser validation were not performed before the owner stopped
the work. Source is archived as rejected/incomplete, not integrated. No further
rendering or redesign is authorized until a new owner request.

## Current GR-2 baseline committed and tagged — 2026-12-16

At the owner's request, the currently installed physical release was inspected
read-only and anchored to source commit
5f46b64093febbd92158b31b0fd2e9ea8db0448a with annotated tag
gr2-retained-2026-12-16. The current symlink still selects runtime
58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53.
Every one of its 389 runtime manifest files matches the installed checksum.
The installed build provenance source lock matches all 468 relevant application,
build-tool, test and optional curvature source files in that commit, with zero
missing files or hash differences. The installed variant uses --curvature-review.

This operation changes Git references/documentation only: no deployment, process
restart, parameter change, user-data modification or stock filesystem write.
The earlier native 551-test/build gates and physical validation remain the
implementation evidence; no new performance or manual gesture test is claimed.
The tag anchors the installed implementation and build rules. Unused browser
preview files also appear in whole-source provenance and were subsequently
edited, so a byte-identical complete provenance/bundle identity is not promised
by rebuilding the tag. Later rejected experiments remain archived outside the
installed implementation. Retention is not final vinyl appearance acceptance.

## ACCURATE pickup research and comparison mode — 2026-12-16

Implemented the optional per-deck ACCURATE pickup alongside DIGITAL and the
original PHONO. [PHONO_RESEARCH.md](../../PHONO_RESEARCH.md) records the primary
references, circuit equations, component choices and limits. It uses the classic
Concorde Scratch's published electrical values, a chosen 400 pF total load and
20 Hz IEC replay coupling. This does not model a complete branded cartridge,
needle contact, suspension, pressure or surface damage. It does not establish a
percentage of vinyl fidelity or fix sensor quantization/control-queue delay.

Software checks: all 552 Python checks pass with the prepared source artwork,
including restoration, per-deck setup copy and editing of the new choice. Native
ACCURATE checks pass with C11/O2/Wall/Wextra/Werror on the ARM64 builder. Eleven
frequencies from 5 Hz to 20 kHz give a worst relative spectral residual of
3.23e-11 against the explicit multirate circuit reference and a worst magnitude
error of 0.1934 dB against the selected continuous-time circuit. These are finite
tone cases, not continuous-band bounds. The native suite also checks six signed
full-engine rates, stopping/decay, channel isolation, invalid requests, ramps,
variable-speed reversal equivalence to processing the reference PHONO signal,
cut mute, unchanged read heads/capture and independent live monitoring.

The coefficient reproduction check allows 1e-11 absolute floating-point
variation across platform math libraries; the observed workstation/ARM64 design
difference was about 5.11e-13. Runtime uses the committed coefficients.

### Physical CPU measurement

The physical GR-2 ran the isolated source-built engine benchmark with the
application cleanly closed and the launcher retained. Generated low-level sine
material only; no audio/input devices opened. One engine, 128 frames per block,
100 measured blocks after 20 warmups, thread CPU time, pinned to CPU 3:

| Signed-rate magnitude | PHONO mean / max ms | ACCURATE mean / max ms |
| --- | --- | --- |
| 1 | 0.143366 / 0.178037 | 0.435909 / 0.474482 |
| 4 | 0.237299 / 0.266408 | 0.564610 / 0.617594 |
| 12 | 0.451098 / 0.484222 | 0.817856 / 0.891796 |
| 32 | 1.043327 / 1.091073 | 1.395316 / 1.512648 |
| 63.83 | 1.759317 / 2.021723 | 2.069519 / 2.218240 |

The block duration is 2.667 ms. These are single-engine compute measurements,
not two-deck/ALSA/render deadlines, physical gesture latency or scratch fidelity.
Two simultaneous extreme-rate engines can exceed the shared deadline; the
original extreme transition limits also remain. The complete native Debian 12 ARM64 `build.sh --curvature-review` run passes,
including all Python/native/controller/decoder/cache/session gates and runtime
packaging. The new native suite also passes workstation AddressSanitizer and
UndefinedBehaviorSanitizer. Owner listening and real-finger/reference-deck acceptance remain open.

### Installed runtime and physical application checks

Installed and verified release
`384724c6f3237e32c7fbbd56c10af6ef07b832f79506c5180b6f89f275d51cb4`
(389 manifest files), preserving rollback release
`58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53`.
The installer preserved the full data/userdata file size/mtime inventory,
preference hash and launcher metadata bytes. No owner-data backup was created.
All renderer and artwork manifest hashes match the baseline exactly; changed
files are the audio library, controls.py, control_guide.py, settings_ui.py,
vinyl_config.py and build provenance. The existing retained curvature variant
was built explicitly; no paused visual study was resumed.

The physical GR-2 application passed selection of all three pickup modes on
each deck with peer isolation; Operator value editing and endpoint clamping;
15 seconds of simultaneous two-deck ACCURATE playback; five injected contacts
across both decks with continued independent holds after one release; signed
reversing motion; and ACCURATE persistence through clean shutdown/reopening.
Output/capture xrun deltas and audio error codes were all zero in the finite
workload. The final sampled display window was about 42.99 fps with the retained
FULL renderer; this is not a matched before/after rendering-cost comparison.
A first workflow attempt stopped because its fixture incorrectly assumed both
motors were already playing. The corrected run explicitly enabled test playback
and restored pre-test transport states afterwards.

Application events used the launcher integration feed and bypassed physical
switches and the touch sensor. They do not prove physical touch scan rate,
real-finger feel, post-DAC sound or reference-vinyl fidelity. Reopening readiness
required fresh status from the newly running release, active output and ready
file caches. Tests restored the original PHONO choices and performance values.
Cutglass was left reopened and available to the owner. The completed changes
and evidence are committed, with a source-only archive from that revision.

## Scratch crackle: prediction velocity and state alignment — 2026-12-16

The owner reports audible crackles while scratching in PHONO, ACCURATE and
DIGITAL. The previous workflow/underrun checks did not establish clean sound.
Physical inspection found both decks' experimental scratch prediction enabled;
the reported defect is common to the motion/render path. Personal audio and
input traces remain outside source/deliverables.

Seven recent physical-input gesture sequences were replayed through production
Controls/Geometry/Motion and queued native rendering using generated 1 kHz
material. The prior predictor gave maximum adjacent-sample speed changes of
0.7510, 1.2267, 0.7538, 2.0761, 0.9894, 1.2478 and 1.6785x. The corrected replay
gives approximately 0.0370, 0.0174, 0.0202, 0.0346, 0.0117, 0.0443 and 0.0188x.
These are software replays of finite real-input sequences, not physical acoustic
measurements or universal acceleration bounds. Prediction OFF retains its base
trajectory.

The position-only correction slew changed its derivative abruptly at onset,
retirement and report/target changes. The correction now retains/smooths its
velocity with bounded acceleration. A separate state mismatch used an advanced
correction position with the preceding correction step as signed pickup speed.
Rendering now uses the current correction position and its forward step; bounds
are applied to the next base position. Cache/track support and numeric-speed
limits remain authoritative. Measured anchors, queue deadlines, source timing,
motor, pickup models, noise, gain and fixed transport buffering are unchanged.

The extended native prediction suite checks signed correction-velocity continuity
at onset/contraction/retirement/reversal, bounded coast, stale/stop/release, file
edges, independent decks and latch behavior. A full-stream generated-tone check
measures maximum source-step/velocity disagreement about 5.96e-8 frames and PCM
error about 1.55e-5 full scale. The previous algorithm fails the new continuity
regression. Current native tests also pass AddressSanitizer/UndefinedBehaviorSanitizer.
The complete pinned native Debian 12 ARM64 build passes all required gates.

### Physical baseline before the correction

On the real GR-2, generated 4 Hz angular strokes were submitted through the
launcher application feed for three seconds in each pickup mode, with prediction
ON and existing audio/files/settings retained. Events bypass physical switches
and the sensor. Each retained output snapshot has 192,000 frames. Adjacent pairs
with explicit source-transition tags are excluded from this continuity check;
these baseline windows had 191,999 unflagged pairs each. Inconsistent means
source-step/previous-velocity disagreement above 1e-4 source frames.

| Mode | Maximum disagreement, frames | Inconsistent pairs | Maximum speed change per sample | Output/capture underrun delta |
| --- | --- | --- | --- | --- |
| DIGITAL | 0.624521 | 18,985 | 0.624267x | 0 |
| PHONO | 0.376179 | 18,796 | 0.375904x | 0 |
| ACCURATE | 0.782554 | 34,268 | 0.782858x | 0 |

This reproduces a numerical motion defect on the actual instrument despite zero
underruns. It is not a recorded post-DAC click count. Original pickup, transport
and view state were restored after the baseline. Corrected deployment and the
same physical workload are being completed; listening acceptance remains open.

### First corrected retest and remaining stationary-span case

The first correction was installed as release
`83486fbca702119a2429eea52107d71adcdf4bfdc055294838b2987ad46199dd`.
Installation preserved data/userdata inventory, preference hash and launcher
metadata; only the audio library, guide/help modules and build provenance
changed. The same three physical application-feed windows then had zero
inconsistent pairs in all modes, with worst disagreement about 5.96e-8 frames
and zero output/capture underruns. PHONO/ACCURATE maximum speed changes were
about 0.00397x / 0.00331x. DIGITAL still contained a 0.76119x change followed by
a short stationary period. That observation remains recorded rather than
being discarded from the test result.

A further source regression reproduced a sharp stop when two distinct raw
reports refine to equal endpoints. The planner previously carried a nonzero
tangent into the stationary span and then zeroed it. The fixture uses signed
768/384/0 refined increments over 480-frame spans, with distinct final raw
reports and agreeing or opposing end tangents. The previous planner fails; the
correction finishes the moving span at zero velocity when the following flat
span would otherwise hold, while preserving genuine opposing tangents. Both
initial planning and timely refinement use the same eligibility rule. This
reproduces a separate software defect; it does not prove that the observed
DIGITAL stop had that exact internal cause.

The new flat-span regression and the existing 8,000 monotone-report,
20,000 recovery-curve, onset/refinement, prediction and continuity checks pass.
The final full native build passes, including all 552 Python checks and all
required native/controller/cache/session gates. The extended flat-span suite
also passes AddressSanitizer/UndefinedBehaviorSanitizer.

### Final installed correction and repeated physical motion checks

Final release:
`08bfe4fa9ff5b4dc325cbda8da1657ab8a3550daef14d631a5db38988a315557`.
Installation preserved data/userdata inventory, preference hash and launcher
metadata. Relative to the first prediction correction, only the native library
and build provenance changed; renderer/artwork hashes remain identical.

Three application-feed runs per pickup mode retained nine 192,000-frame output
windows, each with 191,999 unflagged adjacent pairs. All nine have zero
inconsistent pairs and worst source-step/velocity disagreement about 5.96e-8
frames. All output/analog/USB underrun deltas are zero. Maximum sample-speed
changes in the individual windows are:

| Mode | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- |
| DIGITAL | 0.784003x | 0.003581x | 0.004269x |
| PHONO | 0.005619x | 0.003619x | 0.004216x |
| ACCURATE | 0.013133x | 0.020157x | 0.003371x |

The first DIGITAL window still contains a sharp stop. Its captured PCM has
zero adjacent-sample differences at the inspected stop, so that point is silent
in this retained output. Its exact internal cause is not established by this
check. Neither that stop nor the prior failed/partial cases are omitted to
claim universal motion continuity or clean audible output.

### Physical known-signal output check

Used separately generated test data on the real GR-2, with a temporary application
data root and the same installed runtime/launcher input/audio path. Owner
preferences were left in place, not copied into a backup or replaced by the
fixture. The application entry was restored byte-for-byte; the owner preference
hash was unchanged before reopening the original session. Personal audio was
not used as the known signal.

The stereo WAV is a 0.05-full-scale 1 kHz sine, quantized with a 32767 multiplier
at 48 kHz. Deck 2 has full mixer gain; Deck 1 is muted; EQ is neutral, prediction
is ON and the HF limiter is OFF. Four-Hz angular strokes traverse the known
material. The initial eight-second nonlooping fixture was too short: the PHONO
window reached the file end with boundary 2, making that first PHONO comparison
invalid (RMS error 0.1353). The fixture was corrected to sixty seconds with ALL
repeat and explicit source-boundary checks, then all three modes were rerun.

For DIGITAL, each PCM sample is compared with the declared tone evaluated at its
diagnostic position and gain. PHONO/ACCURATE use the declared tone's inverse
record response, signed velocity and causal replay/circuit states. Their known
four-frame phase alignment is explicit; there is no fitted phase/amplitude or
correlation search. The reference starts from zero and warms for 4,800 samples;
the final four samples supply the declared phase advance. Explicit transition
tags are excluded. Each final window checks 374,392 stereo samples.

| Pickup | PCM RMS error, full scale | Maximum absolute error | Output peak |
| --- | --- | --- | --- |
| DIGITAL | 0.0000123483 | 0.0000341120 | 0.0499878 |
| PHONO | 0.0000117916 | 0.0000340156 | 0.0502014 |
| ACCURATE | 0.0000125977 | 0.0000386881 | 0.0502014 |

All three have worst source-step disagreement about 5.96e-8 frames and zero
new output/capture underruns. A nonzero output peak is required, so a muted
fixture cannot pass. These are actual accepted-output PCM checks on the physical
instrument, not post-DAC recordings or an independent finger-trajectory oracle.
They verify signal/model transfer and do not close reference-vinyl fidelity,
end-to-end latency or owner listening acceptance. The original owner application
is reopened and ready; source and evidence are committed with a source-only
export.

## Slow-scratch historical comparison — 2026-12-16

The owner reports poor slow scratching in all pickup modes and asks whether an
algorithm revision made it worse. Completed 96 device-free C history/ablation
replays plus 36 prediction-ON replays using known constant-speed trajectories,
idealized 799/479-axis quantization and change-only reports at a nominal 10 ms
source cadence. The fixed sampled camera/contact geometry is held constant.
These are software fixtures, not measured physical finger trajectories, sensor
noise distributions, output recordings or listening acceptance. No owner audio
or operational input capture is included in source/deliverables.

The same current Controls/Geometry/Motion commands were submitted to source-built
engines `0b33c3f`, `cbe7117`, `4bd2d3c`, `e52326b`, `5f46b64`, `0379eba` and
`a292514`. This isolates native planning changes; it does not recreate each
revision's complete frontend or its original physical settings. DIRECT and
STABILIZED are both measured. The evaluated window is 0.5--2.15 seconds of a
2.4-second steady gesture; startup and its intentional final stop are excluded.
Stationary means absolute rate below 1% of the declared rate.

### Current STABILIZED, prediction OFF

| Declared source rate | Longest coordinate-change gap | Stationary fraction | Maximum rendered rate | Rate RMS error |
| --- | --- | --- | --- | --- |
| 0.005x | 190 ms | 87.32% | 0.063316x | 0.013975x |
| 0.01x | 110 ms | 76.48% | 0.097796x | 0.020498x |
| 0.025x | 50 ms | 20.01% | 0.092514x | 0.018948x |
| 0.05x | 30 ms | 0.125% | 0.079579x | 0.011760x |
| 0.1x | 20 ms | 0% | 0.138575x | 0.014180x |
| 0.25x | 10 ms | 0% | 0.279102x | 0.013241x |

The retained `5f46b64`, ACCURATE addition `0379eba` and latest `a292514` are
essentially identical in these prediction-OFF cases. Earlier native revisions
already have the long stationary portions; some older peak rates are worse.
This does not support blaming the recent pickup additions for the common base
slow-motion defect. It does establish poor quality in the declared cases.

### Historical long-gap policy

Source blame places Motion.move's >50 ms gap reset in `82bd6d5` on December 12.
It replaces the gap with a short estimated cadence and clears prior samples.
The native source-interval cap is also 50 ms. A controlled ablation removes only
the frontend gap-reset rule while retaining all other current code. In its
0.005x STABILIZED case, stationary time falls from 87.32% to 62.91% and rate RMS
error from 0.013975x to 0.007772x. But the 0.01x ablation's maximum rate rises to
0.658948x and RMS error to 0.025225x. Simply reverting that rule is therefore not
a validated repair; pause/resume and native deadline joining need joint treatment.
The ablation is not a full pre-December-12 runtime comparison.

### Prediction ON

Prediction was introduced in `f2743e1` on December 15 and remains experimental,
default OFF. In the fixed STABILIZED 0.1x forward fixture:

| Engine | Rate RMS error | Minimum / maximum rendered rate |
| --- | --- | --- |
| Retained / ACCURATE addition, prediction ON | 0.057045x | -0.17824x / 0.37156x |
| Latest, prediction ON | 0.044401x | -0.11619x / 0.34810x |
| Latest, prediction OFF | 0.014180x | 0.06355x / 0.13858x |

Thus the recent correction reduces the older predictor's error in this case,
but current prediction remains about 3.13 times worse in RMS rate error than
OFF and invents reversals in forward-only movement. It is not uniformly better
than the preceding predictor: in one 0.25x fixture, ON rate RMS error rises from
0.020897x to 0.022127x, about 5.9%. No blanket regression-free or sound-quality
claim is justified by the earlier finite crackle checks.

### Instrument mitigation and remaining work

Read-only inspection confirmed prediction ON on both physical decks. Through
the supported Settings/input feed, switched the saved global choice OFF and
restored the performance view/focus. Pickups, sources, transport and other sound
parameters compare unchanged; physical crossfader noise is excluded from that
parameter comparison. The sampled xrun counter remains zero. No new runtime,
source/mapping change or owner-data backup was made. The instrument is available.
This preference change is a mitigation, not a physical slow-scratch acceptance
or proof that slow sound is repaired. Next work is a dedicated slow/sparse
trajectory-quality gate and a jointly tested sparse-motion/pause model.

## Sparse slow-stroke repair — 2026-12-16

Final source passes the pinned native Debian 12 ARM64 `--curvature-review`
build: 553 Python tests, native input ABI, all C suites, signed resampling and
pickup checks, controller audio, 196 slow replays, multitouch, queue delivery,
high-rate probes, release, decoding, cache stress and shared session pipeline.
The source lock matches every build input. No renderer/art assets change.

`slow_audio.py` declares the true source motion before quantization and sends
change-only, in-bounds grid coordinates through Controls/Geometry/Motion/native
rendering. Its 36 steady replays cover signed 0.005x–0.25x, both trackers and
prediction OFF/ON. Another 160 replays cover 0.25/0.5/1/2/4 Hz reversing sweeps,
including starts from rest. No correlation fit selects a favourable phase.
Cycle position RMS stays within 1.17 times the reported cell half-width; velocity
bounds account for differentiating uncertain cell positions over the 28 ms
regular timeline. Tiny sweeps spanning few cells cannot provide exact velocity.
Prediction leaves the slow fixtures unchanged in the matched OFF/ON replays.

Comparison with `a292514` uses its matching motion function/native headers and
the same committed centred-camera fixture, STABILIZED, prediction OFF. Window:
0.5–2.15 seconds of a 2.4-second stroke. RMS compares against declared finger
speed, independently of head tags or delivered PCM.

| Declared speed | Previous RMS error | Repaired RMS error | Previous stationary time | Repaired stationary time |
| --- | --- | --- | --- | --- |
| 0.005x | 0.01468x | 0.00236x | 87.95% | 0% |
| 0.01x | 0.01804x | 0.00259x | 73.42% | 0% |
| 0.025x | 0.01680x | 0.00391x | 15.82% | 0% |
| 0.05x | 0.01262x | 0.00728x | 0% | 0% |
| 0.1x | 0.01481x | 0.01137x | 0% | 0% |
| 0.25x | 0.01383x | 0.01367x | 0% | 0% |

The speed-scaled model noise reduces mean cyclic rate error about 12% over the
same repaired scheduler with fixed noise; it is not uniformly better in every
metric. The largest position-RMS increase in that comparison is about 3.7%,
within the unchanged cell bounds. The existing fast-controller gates pass.
The queue comparison's 40 default cases pass; 24 ms misses stabilization gates
and 20 ms misses position/modulation/stabilization gates. Those shorter profiles
remain test-only; the current probe no longer presents a separate retired
startup reserve as an active parameter.

New native constructions retain 20/40/80/190 ms source intervals while landing
the first measured anchor at 28 ms, with a bounded zero-speed finish. Signed
sparse strokes cover held stops, real turns, release, reanchor, cancellation and
fast handoff. Tight 0.25x/24-frame cells brake without the former 0.132x–0.179x
last-sample speed clip; peak step is 0.00130x. The numerical tracker stress now
includes intervals up to one second in 18000 bounded covariance cases.
The 8000 monotone stream reports retain zero reverse excursion/rate and zero
tracker failures. With the new model they no longer happen to create a flat
span; that incidental coverage-count requirement was removed. Explicit flat-span
constructions still require their exact hold counts, fixed positions and PCM.

Earlier candidates passed steady cases but exposed tight-bound clipping and
lag in reversing/start-from-rest comparisons. Both are now regression gated.
The final source removes the native 50 ms source-time cap and restores the
28 ms handoff deadline rather than inheriting a long report interval as delay.
A help-fit failure was corrected without enlarging the card. An exploratory
camera probe producing off-screen coordinates was rejected; current fixtures
centre the actual Overview projection and assert every coordinate is on-screen.

Release `2a0559a1216b712a3a29b808354e3221da25602baef4a8648ac29f0b8eaa4180`
changes only `libcutglass.so`, `motion.py`, setting/guide text and build provenance
relative to the preceding deployed scratch-fix runtime. Installer verification
preserves data/preferences and launcher metadata. Physical signal checks use
the real GR-2, scripted launcher-feed contacts, generated source audio and the
application's accepted ALSA output buffers. They do not measure capacitive
sensing, analogue DAC output or human listening/feel. No owner audio is the test
oracle; test data is isolated and owner entry/preferences are restored.

The final combined physical run passes all 23 cases. The fixture is a generated
120-second stereo 1 kHz tone at 0.05 FS, with the other deck muted and verified
unity gain on the tested deck. Mode changes and prediction OFF/ON use supported
Settings paths. Each slow case submits quantized change-only reports, marks its
output counter after camera preparation, checks that the scratch contact is
held, and checks a fixed 0.8–2.2-second interior window. An earlier window marked
before camera reconstruction included pre-contact playback and was rejected;
that run is not presented as a passing trajectory check.

| Physical fast 4 Hz stroke | PCM RMS error | Maximum PCM error |
| --- | --- | --- |
| DIGITAL | 0.00001245 FS | 0.00003415 FS |
| PHONO | 0.00001180 FS | 0.00003439 FS |
| ACCURATE | 0.00001257 FS | 0.00003863 FS |

Each fast mode checks 374392 delivered channel samples. The 18 slow cases cover
0.005x/0.01x/0.05x/0.1x, including both prediction states at 0.01x and 0.1x.
Each checks 134400 delivered channel samples. Their maximum PCM error is
0.00003412 FS; maximum source-step/velocity disagreement is 0.000000015 frames.
All 0.01x cases have zero stationary fraction and rate RMS at most 0.002412x.
The largest stationary fraction anywhere in the slow matrix is 0.204%, in one
0.05x case; no false reversal occurs in the checked windows. These finite
results do not imply perfect sub-cell finger reconstruction.

A held stroke accelerates from 0.01x to 0.25x before camera reanchor/stop.
Maximum per-sample speed change is 0.001294x, with source-step error below
0.000000015 frames. Five independently tracked scripted contacts remain held
as five, then four after one release, and all release cleanly. Output, analogue
capture and USB capture report zero underruns in every case. Owner preferences
and entry bytes are verified restored; the owner application reopens ready.

The final source rebuild corrects report-only compatibility in the historical
flat-span test and repeats the full native suite. Compared with the physically
tested package, every runtime code/asset hash is identical; only build
provenance changes. That verified final package is installed, with data and
launcher metadata preservation checks repeated. Physical listening, analogue
loopback and capacitive-touch latency remain unmeasured by this procedure.

## Hand-follow A/B and PHONO II — 2026-12-16

OBSERVER is experimental; CURRENT remains the default. The estimator consumes
source-time angular coordinate cells, fits straight/curved motion and refines
unplayed endpoints. The existing bounded trajectory, fixed timeline, independent
contacts and release estimator remain. It does not reconstruct joint 2D finger
motion or increase sensor cadence. PICKUP is independent. ACCURATE selections
restore as PHONO II, using the same native pickup index and DSP.

Fixed-timeline software steady-stroke comparison (rate RMS in normal-speed units,
STABILIZED, prediction OFF; baseline slow suite verifies OFF/ON identity):

| Target speed | CURRENT | OBSERVER |
| --- | --- | --- |
| 0.005× | 0.002360 | 0.001999 |
| 0.01× | 0.002586 | 0.002328 |
| 0.025× | 0.003905 | 0.003117 |
| 0.05× | 0.007284 | 0.005233 |
| 0.1× | 0.011370 | 0.006034 |
| 0.25× | 0.013669 | 0.014796 |

These are declared synthetic trajectories with encoded coordinate quantization,
not measured sensing accuracy. The unchanged CURRENT relative-improvement gates
pass. OBSERVER passes the same absolute fast quality limits for 16 regular/sparse
cases, but does not uniformly improve the fast result. Its dedicated replay
suite also covers nine signed steady and 40 reversing/start-from-rest cases;
the expanded 196 slow replays pass for OBSERVER as well. Native tests cover
source-time fitting, coordinate bounds, high source epochs, invalid metadata,
next-grab latching, release, reanchor and cancellation. Python checks cover per-
deck scope, autosave/copy, touch/Operator choice and legacy pickup migration.

Original generated audition material uses dry 90/110/130 BPM breaks and isolated
kick/snare/hat tracks, 48 kHz stereo PCM with a 0.35 FS peak. The generator is
source-only; generated audio is not included in the repository/export. Transient
material complements the known-sine numerical checks; neither establishes human
listening acceptance or analogue DAC-output fidelity.

The screen-limited comparison additionally measures 216 declared short-arc cases:
25/100% selectable zoom plus a 200% geometry stress fixture (the UI caps at
100%), compensation OFF/ON, STANDARD/SPINDLE GUARD/LEGACY ANGLE,
40/100 mm contact radii and 2/4/8 Hz motion, paired CURRENT/OBSERVER with alternating
DIRECT/STABILIZED and prediction states. Every generated coordinate stays inside
a reachable central screen patch; actual screen travel is reported. Source-time
alignment is fixed, without a phase search. All remain finite and source-position
continuous. A separate declared position-error comparison budget is exceeded in
13 cases (six CURRENT, seven OBSERVER), all at 8 Hz / 31.25 ms quarter-strokes.
Those scores are reported as limitations, not converted into passing perceptual
acceptance or removed from the comparison. The fastest small-stroke behavior
needs further work. This is a representative option matrix, not every possible
combination of every setting, and not a physical sensor calibration.

On the physical GR-2, both modes pass the same 23 protocol-driven cases (46
combined): each pickup's fast known-sine transfer, 18 slow pickup/prediction
cases, reanchor/stop after slow-to-fast acceleration and independent five-to-four
contact tracking. No output/capture underruns occur. Maximum known-signal PCM
error is 0.0000390 FS; maximum source-step consistency error is 8.95e-8 frames.
Slow idle fraction remains below 0.57% for CURRENT and 0.29% for OBSERVER in these
runs. At 0.1× with prediction OFF, CURRENT's rate RMS is 0.01184–0.01197× and
OBSERVER's is 0.00617–0.00694× across pickups. These use generated contacts through
the launcher feed on the real instrument, not human-finger ground truth.

An earlier run was discarded because a once-per-second status cursor and a
snapshot requested after motion stopped allowed ordinary playback/stop frames
into a supposed steady window. Corrected snapshots are requested while motion
continues, use the final declared one-second window and require capture metadata
to finish before the scripted motion stops. No phase/velocity search selects a
favorable window. Each isolated test restores the owner entry/preferences and
reopens the owner application. PCM means frames accepted by the audio output;
it does not mean an analogue DAC recording or listening/feel acceptance.

Twelve additional short-arc device configurations (six per hand-follow mode)
cover compensation OFF/ON × all three scratch responses, with alternating
STABILIZED/prediction OFF and DIRECT/prediction ON, all three pickups, 4/8 Hz,
65 mm radius and a ±0.12 radian arc at the actual 32.25% camera zoom. They all
match the known-sine PCM transfer within 0.0000382 FS, retain source-position
continuity within 5.97e-8 frames and incur no underruns. This is a representative
configuration sweep, not an exhaustive physical zoom/setting cross-product.

Sample-to-sample speed-change comparisons remain mixed (normal-speed units):

| Configuration | CURRENT maximum change | OBSERVER maximum change |
| --- | --- | --- |
| STANDARD, compensation OFF, STABILIZED, prediction OFF, 8 Hz | 0.01166 | 0.04487 |
| SPINDLE GUARD, compensation OFF, DIRECT, prediction ON, 4 Hz | 0.10180 | 0.03329 |
| LEGACY ANGLE, compensation OFF, STABILIZED, prediction OFF, 8 Hz | 0.00426 | 0.04663 |
| STANDARD, compensation ON, DIRECT, prediction ON, 4 Hz | 0.03395 | 0.01133 |
| SPINDLE GUARD, compensation ON, STABILIZED, prediction OFF, 8 Hz | 0.00512 | 0.01459 |
| LEGACY ANGLE, compensation ON, DIRECT, prediction ON, 4 Hz | 0.03453 | 0.03752 |

A diagnostic 0.02 comparison budget is exceeded in three CURRENT and four
OBSERVER cases; this is reported, not called a perceptual acceptance threshold.
Sharper braking remains in some configurations, including ones where OBSERVER
is worse. No original CURRENT regression gate was relaxed. Keep CURRENT as the
default and OBSERVER experimental; further fast-stroke work and listening/feel
acceptance remain open. Pickup, tracking and prediction are deliberately varied
here; use the same pickup/track/settings for a hand-follow A/B on one deck.

Final installed release is
`ce649443f67a6d359bacc2a600a6cccb9996e38cd374ef791f5eac42055d3380`;
runtime/artwork are byte-identical to the instrument-tested build, with only
final source/test provenance changed. The verified installer preserves owner
data/preferences before the authorized playlist edit. Six generated drum files
are loaded on both decks. One-deck-at-a-time playback and low-rate scratch
smoke checks complete with no underruns; both decks are explicitly stopped and
cued to the 90/110 BPM breaks. Existing pickups and other settings are retained.
Playlist adoption preserves motor state, so the final stop is explicit.
