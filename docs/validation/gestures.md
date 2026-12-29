# Scratch gestures, rendering and audio deadlines

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Skip unpublished groove output during FILE preroll

2026-12-25, ARM64 macOS host. All 1031 host tests and manual layout checks passed.
Debian 12 ARM64 passed file_engine, file_cache, file_scratch_boundary,
file_deck_routing, file_publish, file_pipeline, file_prefetch and file_queue.
The engine test also passed AddressSanitizer and UndefinedBehaviorSanitizer.
All 902 preroll offsets matched the scalar reference with a sentinel
after each output. Nonfinite raw input and excessive velocity in discarded
blocks still failed. Checked that every impulse tap has magnitude below
one, the bound used to retain overflow validation. Compared four complete
refills, including a wrap, with the corresponding slice of full encoding.

Twenty alternating pairs after two warmup pairs on the ARM64 builder
used deterministic stereo floats, five seconds plus 123 lookahead
frames. Median thread CPU was 10.248 ms for full encoding and 8.772 ms
with the first second discarded. Every retained byte matched. The
temporary groove buffer fell from 1,920,000 to 1,536,000 bytes. Decoding,
filter state, lookahead and the playback cache capacity are unchanged.
Instrument timing remains open.

## Reuse the settled Guide image across slides

2026-12-25, ARM64 macOS host. All 1031 host tests and manual layout checks passed.
Debian 12 ARM64 passed 85 focused tests. The first isolated GLES
run passed the Guide checks but lacked the record shader library in
its staging directory. With the verified library and shaders present,
GLES passed all Guide checks and 218 record cases, zero large pixel
differences. On both SUGAR decks the prepared Guide and repeat
opening matched direct window pixels without redrawing the knobs.
Covered selection and fader changes, Shift release during entry and
a Files takeover with an asymmetric RGB pattern checked at every
pixel. The transition targets still occupy 7,372,800 bytes excluding
driver overhead. GLES prepares an extra window image before the
first deck present and audio start. No measured instrument timing yet.

A separate host experiment reusing the last projected contact for
spindle guarding did not reduce dispatch cost (14.79 vs 14.82 µs
per synthetic move). No contact path change retained.

## Playback and About on 8174b6a

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1031 tests and native build
validation. Source archive SHA-256
`aa81f63a93b30c4c53d2059f0376ec08ae74af0eb630b64b2eb257809470077e`.
Runtime archive SHA-256
`09292bffe85e0b0316a77a539eddd0572fbc4fd83d71081ce492b133107ad0d5`
repacked byte identically. Verified all 513 installed files on the
physical GR-2, runtime acfd04d97d15, with 16 protected files and
launcher metadata unchanged across installation. Reopened in 6.08 s
with original motor states. Same combined SUGAR FULL setup as be06c91.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 61.074 | 3651 | 59.78 | 37 / 0 | 645 |
| Settled | 90.085 | 5400 | 59.94 | 6 / 0 | 623 |
| Both motors | 45.042 | 2700 | 59.94 | 3 / 0 | 974 |
| Focus changes | 16.015 | 960 | 59.94 | 7 / 0 | — |

The first status already included a 36.74 ms startup frame at
235 total frames. Another 33.57 ms interval without contacts was
outside these windows. Guide first settle took 29.80 ms. Three
40–48 ms screenshot frames had 38–46 ms capture costs. Steady
Guide presented 1200 frames in 20.019 seconds. WIN pixels matched
the prior reference before and after inspecting PLAY.

Four scripted dual scratch runs over about 24 s each gave
1431/1438/1433/1427 frames, 59.36–59.86 FPS, 36/20/25/37 above
20 ms and none above 33⅓ ms. Grip order, delayed travel, independent
release, reused contact ID, modal navigation, RPM badge and radial
cue tests passed. About pixels 1.3 seconds apart both read 59.9 FPS
and 0 of 240 over 20 ms, 6.0 ms and 0 XRUNs since open. Output
telemetry confirmed 288 frames and 0 XRUNs. Restored Tools, Deck 2
and RPM focus. No new output xruns, recoveries or clips.

Repeated the be06c91 silent WAV comparison on the instrument.
Median FFmpeg/direct read took 63.767/8.479 ms and four-second cache
preparation took 114.999/73.301 ms with matching buffers. This is
consistent with quicker encoding. Overall callback CPU and scratch
frame tails showed no clear improvement. No listening, hand-feel,
analog supply or latency conclusions. Staging cleared.

## Reuse stereo samples in the ARM64 phase filter

2026-12-25, ARM64 macOS host. All 1031 host tests passed and the 41-page manual rebuilt.
Debian 12 ARM64 passed file_engine, phono, phono_phase, phase_alignment,
live_edge, file_scratch_boundary, session_core and source_transition,
plus file_publish, file_pipeline, file_prefetch and file_queue.
The scalar reference now checks LIVE capture for each block length
1–128 and mixed lengths, including the publication frontier after
each append. FILE checks every input length 124–1025.

Separate low-priority processes on physical GR-2 CPU 0 ran without
opening audio devices while be06c91 played. A 32-array filter study
compared six variants with identical double outputs. Full encoder
comparisons used 96,123 deterministic pseudorandom stereo frames
and checked all 96,000 resulting stereo samples byte for byte against
scalar phono advance. Median thread CPU time across ten repetitions
in the final sequential comparison fell from 42.61 to 29.73 ms for
FILE and 52.71 to 40.08 ms for 72-frame capture calls. Widening alone
had taken about 34 and 44 ms. Output counters remained at zero for
xruns, recoveries and clips when staging was cleared.

The input still rounds to float after phono_step. Only the short
phase history changes representation, adding 2,040 bytes per deck
and the same on the FILE encoding stack. Tap order, PCM storage,
lookahead and delay are unchanged. These isolated timings exclude
device I/O and do not predict end-to-end playback deadlines.

## Physical playback and cue placement on be06c91

2026-12-25, ARM64 macOS host. The following tests ran on the physical
GR-2 after the verified be06c91 install. Saved SUGAR FULL combined
view, vertical left monitors, 72/288 main audio. Intervals counted
above 20 and 33⅓ ms respectively.

| Workload | Seconds | Frames | FPS | Counts | Sampled peak ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.123 | 3593 | 59.76 | 34 / 0 | 29.56 |
| Settled | 90.085 | 5400 | 59.94 | 7 / 0 | 22.58 |
| Both motors | 45.042 | 2700 | 59.94 | 5 / 0 | 22.84 |
| Focus changes | 16.015 | 960 | 59.94 | 8 / 0 | 22.82 |

Reported audio CPU averaged 631, 626 and 965 µs/block for the
first three windows. Four 24 s scripted dual scratch runs at 100 Hz
with 2, 4 and 7 Hz arcs yielded 1431/1433/1436/1432 frames,
31/28/25/31 above 20 ms, none above 33⅓ ms. Releasing one
contact retained the other. The wider diagnostic history also
contained three 63–67 ms intervals without held records outside
those windows. No attribution or universal frame guarantee.

Guide, Settings, browser, contact reuse, grip order and late
motion checks passed. Both travel orders matched 407.224 frames
and returned to zero displacement. Two RPM cycles showed 93.0 and
125.5 BPM as expected. On stopped Deck 2 a radial move from 110 to
75 mm followed by REC left the grip radius at 110 and head unchanged.
Cue pixel counts at 75/110 mm went from 0/0 to 32/0 and back to 0/0
after clearing. The previous c199d92 run showed 0/30 at placement.
Original motor states restored. No new output xruns, recoveries
or clips. Listening, finger placement and capture supply remain open.

An isolated low-priority worker on CPU 0 read a nine-second silent
48 kHz stereo s16 WAV during playback. After two warmup pairs,
eight alternating pairs gave median elapsed times of 62.427 ms via
FFmpeg and 7.996 ms directly for eight seconds. Four-second cache
preparation including preroll, lookahead and encoding took 148.695
and 107.250 ms. Raw and groove hashes matched. This measures one
fixture and excludes BPM detection. Temporary files removed.

## Deck timing and main audio in About

2026-12-25, ARM64 macOS host. 1,031 host tests and 87 focused tests on Debian 12
ARM64 passed. The previous screen boundary is excluded. Checked short
runs, the last 240 intervals, exactly 20 ms versus longer frames,
inactive or unknown buffers, normal timing, large counters, actual SDL
menu pixels and cache invalidation. The readout uses existing presenter
timings and the normal once-per-second audio snapshot. It adds no
audio or input polling. Reviewed contact sheets and revised pages
2, 16, 26 and 27 of the 41-page manual. The 28 illustrations include a
synthetic timing example. All 52 outline entries, text bounds, links
and image checks passed.

Separately, be06c91 passed 1,028 tests, native and packaging checks in
the ARM64 build. Bundle SHA-256
61d06fc9daa048fda8aad4ca2de44b9f2711ecbbfff77ef33887b296a3cab9b2.
Verified all 513 files on the physical GR-2 (runtime 0246a0d986ae).
The 16 protected files and launcher entry matched across installation.
Reopened in 6.23 seconds with both original motor states. On the prior
c199d92, a scripted inward movement from 110 to 75 mm with Radius Lock
placed all 30 ring pixels at 110 mm. Removed the test cue, restoring
the same position.

## Finger placement with Radius Lock

2026-12-25, ARM64 macOS host. 1,028 tests passed, including Guide layout and
cue regression coverage. Moved a 110 mm locked contact to 75 mm,
switched to the remaining finger at 90 mm, then zoomed in MIX.
The ring followed the projected contact at every step. The grip
radius stayed at 110 mm. No DSP or touch routing change.

Rendered the 41-page manual with 27 source-rendered illustrations
and 50 bookmarks. Verified bounds, links, illustration pixels and
captions. Reviewed contact sheets and the revised contents, cue,
display, audio and troubleshooting pages. Removed outdated advice
about changing the quality setting to reduce shading work. The
current shared record renderer uses the same layers in both modes.
Manual instrument walkthrough and physical cue placement are open.

## Earlier BPM readings for repeated clips

2026-12-25, ARM64 macOS host. 1,027 tests passed. Debian 12 ARM64 passed 97
source, model and native tempo tests. Verified cancellation during
repeated slices, both small and two-read clips, partial publication
before full admission, and blocking on rival or model-dependent evidence.

Compared the existing native test fixtures against fa43267 scheduling
on both hosts. Used 42 repeated clips of four or twelve beats across
seven clocks (60–200 BPM) and three fixture modes. A simulated budget
recorded what was available before the first full admission and then
granted it immediately. With in-memory reads, native analysis and a
pass-through model stub, all final values matched. Previously no preview
was available. Now 22 matched the final value exactly and came within
0.6 BPM of the clock. The other 20 withheld a preview. Median elapsed
to that admission among the 22 was 82 ms on macOS and 98 ms on Debian.
This excludes decoding, real scheduling gaps, display refresh and model
inference. It does not measure detection time on a physical recording.

## Pitch fader layout and physical playback on c199d92

2026-12-25, ARM64 macOS host. 1,025 tests passed. Compared 27,360 pitch command
sequences with the previous code, including pan, zoom, signed zero,
range endpoints, both caps and fallback rectangles. On Debian 12
ARM64 all 228 full frames each on software SDL and GLES2 matched the
previous renderer on first draw and reuse, all 19 schemes, both sides,
three sizes, window and texture target. For two stationary decks,
median layout and mock submission time across seven 1,500-iteration
runs fell from 11.26 to 2.73 µs for SUGAR, 14.83 to 4.67 for SILVER
and 15.66 to 3.83 for ARCADE. During pan the same pairs were
12.01 to 12.45, 15.71 to 15.69 and 16.69 to 16.70 µs.

Separate GR-2 measurements on c199d92, before this and the WAV change.
Launcher protocol, SUGAR FULL, MIX, VERTICAL LEFT, two FILE decks,
PHONO III and 72/288 output. No new underruns, recoveries or clips.

| Window | Frames | Seconds | FPS | >20 / >33⅓ ms |
| --- | ---: | ---: | ---: | ---: |
| Early | 3,653 | 61.091 | 59.80 | 31 / 0 |
| Settled | 5,400 | 90.085 | 59.94 | 5 / 0 |
| Both motors | 2,761 | 46.060 | 59.94 | 7 / 0 |
| Dual scratch 1 | 1,433 | 24.039 | 59.61 | 27 / 0 |
| Dual scratch 2 | 1,432 | 24.039 | 59.57 | 27 / 0 |
| Dual scratch 3 | 1,433 | 24.039 | 59.61 | 32 / 0 |
| Dual scratch 4 | 1,436 | 24.039 | 59.74 | 25 / 0 |

Mean audio CPU per block was 639, 624 and 976 µs for early, settled and
both motors. Worst held trace 32.25 ms included 8.72 ms polling.
Independent releases at 2, 4 and 7 Hz passed. Four 100-chord focus
runs saw 15, 10, 8 and 10 frames over 20 ms and none over 33⅓.
First averaged 59.82 FPS, subsequent runs 59.94. Earlier 491a33f
had five over 20 ms in one run. No demonstrated physical focus gain.

Guide preparation 66.90 ms. No slide frame in the 25 ms trace, first
settle 29.14 ms. Separate diagnostic captures took 42–49 ms. WIN and
PLAY checksums matched. 1,200 settled hits in 20.019 seconds, no
misses or frames over 20 ms. Alternating selections 100 times also
had none over 20 ms in 1,260 frames. Settings, Files, Guide and
contact replacement passed. Both grip orders moved 407.224155 frames
and returned exactly, as did signed delayed holds. Four RPM switches
matched 93.0 and 125.5 BPM badges. Restored RPM, focus and motors.
These tests leave uncached detection speed, hand feel, listening and
touch latency open.

## Direct reading of Cutglass WAV exports

2026-12-25, ARM64 macOS host. 1,024 tests passed, including rejection of each
single-byte header change, trailing bytes, incompatible probe results
and a replacement during the read. Debian 12 ARM64 passed file engine,
publication, pipeline, prefetch, queue and multi-format decoder tests.
Compared the direct path to the packaged decoder on synthetic PCM16
covering every signed value. Seeks, the last frame, reusable windows,
tempo blocks and raw and encoded grooves agreed byte for byte. Tested
short reads and cancellation before and between slices. The fast path
runs only on little-endian hosts with a matching WAV probe and header.

Median elapsed ms for 18 paired, alternating trials after two warmups
on the ARM64 builder with a synthetic stereo 48 kHz WAV. No physical
output or model inference was involved.

| Worker operation | FFmpeg | Direct PCM16 |
| --- | ---: | ---: |
| Decode eight seconds | 7.36 | 0.66 |
| Prepare four seconds including preroll and groove encoding | 21.67 | 15.22 |
| Prepare and publish a staged window in a five-second cache | 17.71 | 11.34 |

Separately, c199d92 passed 1,022 tests in the Debian 12 ARM64 build,
native checks and byte-reproducible packaging. Bundle SHA-256
a9ade768a2282423312a2a190a070645ab47335d110d5b1d4157a79b4c76f910.
Physical install verified all files, runtime d7ffb7036c5a, with protected
file and launcher metadata hashes unchanged. The launcher reopened
Cutglass in 6.22 s with original motor states.

## GR-2 comparison of 6e318cd and 491a33f

2026-12-25, ARM64 macOS host. Grouped physical GR-2 comparison using launcher events with
SUGAR FULL, MIX, vertical left monitors and both FILE decks. Both
installations verified all 513 files. Hashes of the 16 protected files
and launcher metadata matched across each install. Launcher reopen took
6.23 and 6.24 seconds respectively and motor states were restored.
The Debian 12 ARM64 build of 6e318cd passed 1,019 tests and native
and package checks. Runtime prefixes were 7047293fded2 and 64377d1854ae.

| Workload | 6e318cd FPS | >20 / >33⅓ ms | 491a33f FPS | >20 / >33⅓ ms |
| --- | ---: | ---: | ---: | ---: |
| First 60 s sample | 59.69 | 43 / 1 | 59.78 | 34 / 0 |
| Following 90 s | 59.93 | 12 / 0 | 59.94 | 1 / 0 |
| Both motors 45 s | 59.88 | 13 / 0 | 59.94 | 7 / 0 |
| Dual scratch 24 s, first | 58.99 | 59 / 2 | 59.74 | 25 / 0 |
| Second | 59.53 | 36 / 0 | 59.57 | 28 / 0 |
| Third | 59.24 | 47 / 1 | 59.78 | 19 / 0 |
| Fourth | 59.74 | 22 / 0 | 59.74 | 24 / 0 |

No new output underruns, recoveries or clips. The 100 Hz injected arcs
at 2, 4 and 7 Hz released independently. The longest two held frames
in the first run on 6e318cd took 56.47 and 36.11 ms with both cache
workers idle. During playback 12 of 14 traced long frames overlapped
Deck 2 cache work. The 35.42 ms early frame included 7.57 ms polling
(4.22 FILE, 3.09 shared state, 0.04 sources). Multiple changes and
variable load prevent attribution. Retired the unproven FILE fast path,
keeping the stage timings.

On 6e318cd Guide preparation took 60.06 ms versus 73.67 previously.
The first slide stayed below the 25 ms trace threshold and the settle
frame took 30.86 ms. WIN, PLAY and WIN matched prior pixels. Separate
diagnostic captures cost 41–48 ms. Settled Guide had 1,200 hits, no
misses at 59.94 FPS, maximum 19.73 ms. Five repeat openings had two
frames over 20 ms, none over 33⅓. Alternating selections 100 times had
none over 20 ms in 1,260 frames. Settings, Guide, Files, contact reuse
and both grip orders passed. Four Shift+ENV checks matched 93.0 and
125.5 BPM and restored RPM. A delayed stationary report sequence on
both builds returned the stopped deck exactly after 407.224155 frames
of travel. These checks do not measure sensor or output latency, hand
feel, capture reliability or delivered sound.

On restored 491a33f, 100 alternating MIX focus chords in 16.015 s
produced 960 frames (59.94 FPS), five over 20 ms, none over 33⅓,
maximum sampled 22.36 ms. Both focus states were observed and deck
and motor selection restored. Local rollback passed 1,022 host tests
and ARM64 Debian file engine, publication, pipeline, prefetch and
queue tests.

## Reusing the platter when focus changes

2026-12-25, ARM64 macOS host. 1,022 tests passed. Debian 12 ARM64 passed 912 moving strobe
checks, 114 exact 1,182-vertex comparisons across both sides of all
19 schemes at three sizes, capacity checks and 456 assembly cases
per renderer on software SDL and GLES2. The fallback still provides
the independent reference. Swapping deck handles preserves geometry
while pan invalidates it.

Median preparation time for two TECHNO decks over 500 warm calls
per condition on the builder, excluding SDL submission, changed from
577.04 to 5.00 µs with alternating focus, 580.13 to 16.79 µs during
pan and 4.67 to 5.00 µs when stationary. Physical frame times remain
unmeasured for this change.

## Finding gaps for file tempo previews

2026-12-25, ARM64 macOS host. 1021 tests passed. Simulated one quiet frame per three for
50 starting offsets each at 58, 59.94, 60 and 61 Hz. All found a permitted
preview within a second while inference remained paused. At 60 Hz median
admission time from schedule start fell from 1029 ms to 132 ms with a
one-second prefetch burst. For continuous loading the average number of
wakeups rose from 20.18 to 23.4. Subsequent gesture and audio holds
blocked admission as expected. No inference speed or accuracy claim.
Checked calibration, retired preferences, Shift controls and curve laws
against the code and tests. The 40-page manual passed text bounds.

## Fresh FILE snapshots and separate poll timings

2026-12-25, ARM64 macOS host. Regenerated the manual screen provenance after splitting the poll timings.
All 1019 tests passed, including 17 targeted tests for session persistence,
frame profiles and shared frame states. On Debian 12 ARM64 passed
file engine, publish, pipeline, prefetch and queue checks, including
a busy mutex with untouched destination and a forced fallback after
cache publication. In four synthetic runs of 6000 paired status reads
with a competing Python worker, reads over 100 µs fell from 54/24000
pairs to 10/24000. Uncontended median went from 1.08 to 1.04 µs/pair.
Worst competing times still exceeded 260 µs. No hardware frame claim.
The added wall timers are subsets of the total pre-draw poll.

## Physical playback and Guide opening on 491a33f

2026-12-25, ARM64 macOS host. Debian 12 ARM64 build passed 1018 tests, native and packaging checks.
Verified all 513 installed files and unchanged hashes for 16 protected
files and launcher metadata. Physical GR-2 reopened in 6.08 s. Same
SUGAR FULL MIX, vertical left, FILE pair and 72/288 output as e3f5ecf.

- First sampled 60.073 s, 3592 frames, 27 over 20 ms, none over
  33.33 ms. Next 90.085 s, 5399 frames, four over 20 ms, worst 25.11 ms.
  Mean audio CPU 647 and 643 µs/block. Six of eight traced long frames
  overlapped Deck 2 cache work. Longest poll 12.49 ms.
- Guide preparation 73.67 ms vs 97.76 ms. First slide 33.54 ms and
  settle 32.15 ms. Three separate screenshot frames 41–47 ms.
  Matched WIN / PLAY / WIN hashes. 1200 settled hits over 20.019 s
  and 100 changes over 1260 frames both stayed under 20 ms. Five
  repeat entries had two frames over 20 ms in their sampled windows
  and none over 33.33 ms.
- Launcher protocol on hardware. Both motors 2702 frames in 45.076 s,
  seven over 20 ms, worst 22.42. Dual 100 Hz paths at 2, 4 and 7 Hz
  gave 1435 and 1437 frames in 24.023 and 24.072 s, each with 25 over
  20 ms, none over 33.33. Independent releases, reused ID, opposing grip
  orders and Guide, Settings and Files passed. Four speed changes on
  stopped Deck 2 alternated expected 125.5 and 93.0 readings in captures
  requested around 95 ms later. Original speed and motors restored.
  Final output counters zero. No test of missing-BPM states with these
  cached tracks, listening, beat accuracy, input supply or physical touch.

## Preparing the Shift layer and packing Guide labels

2026-12-25, ARM64 macOS host. 1019 tests passed. Debian ARM64 software
checks passed 84 Guide, menu and batch tests plus GLES comparisons on both
decks across all palettes and 218 vinyl cases. Verified vertex bytes for
all font glyphs, unsupported input and wrapped color channels, including
fractional scale. Forced small batches and submission failure retain
direct-render pixels. Replayed 207 text runs from the SUGAR Deck 2
Guide in both Shift states (134 distinct runs, 1590 characters). Across
150 passes on the ARM64 builder the median cost of generating vertices
with empty caches fell from 2500 to 737 µs, while warm lookups remained
around 20 µs. This excludes SDL and the rest of the frame.

## Recover scratch timing during queued holds

2026-12-25, ARM64 macOS host. 1018 tests passed. Separate Debian 12 ARM64 native tests passed for
motion delivery, flat spans, scratch streaming, release trajectories,
continuations, sampled trajectories and coordination. Across 60 signed
holds after stalls, maximum queued delay before reversal changed from
66 to 28 ms. Eleven isolated cases cover deadline slack, minimum interval,
nonzero travel and velocity, raw and fitted positions, late reports and
observer exclusion. The 240 continuous and lift cases in
[the delivery probe](../../SCRATCH_REFERENCE_BENCHMARK.md#late-reports-and-release)
gave byte-identical result rows with and without this change. The
instrument may omit stationary reports. No physical latency or listening
conclusion.

## Clearer tempo feedback and lighter Guide updates

2026-12-25, ARM64 macOS host. 1018 tests passed. A separate ARM64 software
run passed 65 Guide and menu tests, GLES comparisons across both decks
and all themes and 218 vinyl cases. Partial fader updates while inspecting
WIN now emit just the three fader labels. Changing Shift updates the
explanation. Retired the two checks specific to window capture during
motion. The previous direct window capture after settling remains.
Checked automatic hint bounds, manual precedence, FILE and LIVE state
changes. Rebuilt 40 pages with 25 illustrations and 48 outline entries.
PDF text bounds passed. Inspected the procedure, panel and tempo pages.
No hardware claims for these edits.

## GR-2 decoder and Guide comparison

2026-12-25, ARM64 macOS host. The Debian 12 ARM64 build passed 1016 tests, native and bundle checks.
Physical GR-2 installation verified 513 files and unchanged hashes for
16 protected files and launcher metadata. Reopened in 6.24 s. Same saved
SUGAR FULL MIX, vertical left, both FILE and 72/288 output as 3e0a1bc.

- Early 3594 frames / 60.056 s, 27 over 20 ms and none over 33.33 ms
  (previously 38 and one). A separate 39.09 ms frame coincided with
  publication before sampling. Settled 5401 / 90.102 s, one over 20 ms
  (20.21), mean audio CPU 658 µs/block. Deck 1 reused 147/151 windows.
  Deck 2 sampled 34 decode jobs, median 180.01 ms vs 191.06 previously,
  maximum 276.49 vs 243.86. Workload varies across jobs.
- Guide preparation 97.76 ms vs 72.39. First slide 54.76 ms including
  45.02 ms display CPU vs previous 34.91 and 30.85 on settling.
  No separate settle spike. Three diagnostic captures took 42–48 ms.
  WIN / PLAY / WIN pixel hashes matched prior results. 1200 settled
  hits in 20.019 s and 100 selection changes in 1260 frames each saw
  two frames over 20 ms. No collection identified in traced long frames.
- Protocol on instrument. Both motors 2700 / 45.042 s, four over 20 ms.
  Two independent 100 Hz scratch paths at 2, 4 and 7 Hz, 1431 frames
  each / 24.023 s, 29 and 32 over 20 ms, none over 33.33. Independent
  releases, reused contact ID, Guide, Settings and Files passed. Both
  grip orders returned to origin. Four stopped-deck speed changes gave
  expected alternating 125.5 and 93.0 screen readings in captures
  requested around 95 ms later. Original speed and motors restored.
  Zero output underruns, recoveries or clips. No inference of exact
  latency, beat accuracy, touch feel, input supply or audible fidelity.

## Reusing the opening Guide frame

2026-12-25, ARM64 macOS host. All 1,016 tests passed and the manual passed layout checks. Debian 12 ARM64 passed 65 focused tests. On both deck sides, changed selection and tempo after preparing the window. Compared all 600 rows at offsets of 768, 512 and 73 pixels with a full independent GLES draw, including the uncovered black backdrop. The settled frame matched with one changed draw across the entire sequence. The prior 152 Guide states, ten target updates and 218 record cases also passed. Software SDL tests forced a failed window capture during entry and confirmed that the translated panel and shaded performance background remained visible. No additional target, audio or control mapping change. First-entry time on hardware still needs measurement.

## Releasing discarded menu frames

2026-12-25, ARM64 macOS host. All 1,015 host tests passed with manual layout checks. Debian 12 ARM64 passed 64 focused tests and GLES checks for 152 Guide states, 10 slide updates and 218 record cases. New checks discard both decks in three panel modes with cyclic collection temporarily paused and verify peer EQ edits leave the captured Guide unchanged.

In 1,200 synthetic Guide snapshots without automatic cyclic collection on either host, the previous deck list retained all 1,200 discarded snapshots. After detaching the selected deck it retained zero. On Debian 12 ARM64, two 12,000-iteration passes with collection active measured about 9 µs median before and 11.5 µs after. P99 dropped from about 120 to 11.9 µs. The extra deck copy costs a little at the median. Production collection stays enabled. This removes one source of collection pressure without establishing which objects caused the 26 ms instrument pause.

## Reading decoder output without repeated interpreter handoffs

2026-12-25, ARM64 macOS host. All 1,014 tests and manual layout checks passed. Debian 12 ARM64 passed 74 tempo checks and 20 file checks, format decoding, native publication, prefetch, pipeline, replacement and queue tests. A real blocked writer was cancelled during a partial read. Short, oversized and non-finite results were rejected. Paired 8 s blocks plus the last second matched the original reader byte for byte. The existing fallback continues to use buffered Python reads. No audio callback or output buffering change.

Using the pinned decoder in Debian 12 ARM64, 24 alternating pairs of contiguous 240,123-frame reads of a synthetic 44.1 kHz stereo WAV matched in each condition. Without competing work, median wall time went from 13.61 to 13.64 ms. With a second Python thread working 8 ms then sleeping 8 ms and a 1 ms interpreter switch interval, the median fell from 19.20 to 13.66 ms, p95 from 19.87 to 14.78 and maximum from 22.38 to 17.37 ms. This isolates decoder reads. Instrument frame pacing and BPM detection speed remain unmeasured for this change.

## GR-2 repeat playback and Guide updates

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1,013 tests and native validation including 40 signed stop and restart cases. Verified package, byte-identical repack and reinstall, then all 513 installed files on the physical GR-2. Hashes of the 16 protected files and launcher metadata matched at installation. Same SUGAR FULL, MIX focused on Deck 2, VERTICAL LEFT, PHONO III, FILE repeat ALL and 72/288-frame output as 9b9ba86.

| Physical run | Seconds | Frames | FPS | Above 20 / 33⅓ ms | Largest reported ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early playback and prefetch | 60.09 | 3,592 | 59.78 | 38 / 1 | 34.88 |
| Settled playback | 90.08 | 5,400 | 59.94 | 7 / 0 | 22.32 |
| Both motors | 45.04 | 2,700 | 59.94 | 5 / 0 | 21.08 |
| Scripted dual scratch 1 | 24.06 | 1,438 | 59.78 | 24 / 0 | 28.47 |
| Scripted dual scratch 2 | 24.04 | 1,435 | 59.69 | 24 / 0 | 28.51 |
| Settled Guide | 20.02 | 1,200 | 59.94 | 1 / 0 | 29.00 |

Mean audio CPU per block was 646, 629 and 987 µs for the first three runs. No new output underruns, recoveries or clips through final checks. Deck 1 used repeat reads on 83 of 87 preparations. Deck 2 used contiguous buffers on 84 of 88 with no repeat reads. Against 9b9ba86 the initial 20 ms count fell from 79 to 38, but the worst reported frame rose from 30.66 to 34.88 ms. Nine of the ten slowest playback frames overlapped Deck 2 decoding. These are individual runs and coincidence alone cannot identify a cause.

With LIVE CONTROLS OFF, alternated WIN and PLAY 100 times at five selections per second via the launcher protocol. Both builds reported 100 changed frames over 21.02 s. On 9b9ba86, 95 of 1,259 frames exceeded 20 ms. On 3e0a1bc none of 1,260 did. Separate WIN / PLAY / WIN screen checksums matched the earlier build. Guide preparation took 72.39 ms before audio. First transition reached 34.91 ms, down from 40.51. The first settled redraw reached 30.85 ms. During the 1,200-hit window drawing averaged 1.81 ms and the slowest frame included 26.27 ms of garbage collection. Diagnostic screenshot reads were separate.

Protocol checks passed for independent releases at 2, 4 and 7 Hz, contact ID reuse, Settings, Files, Guide and both grip orders with 407.224155 frames of travel and zero return error. The four RPM changes displayed the expected 125.5 and 93.0 BPM in captures requested about 95 ms after release. Restored RPM, last setting and motors, removed temporary staging. These checks do not isolate the delayed stationary branch or establish physical hand feel, tempo accuracy or listening quality.

## Updating individual Guide controls

2026-12-25, ARM64 macOS host. All 1,013 tests and manual layout checks passed. In SDL software, selection changes across the complete panel matched fresh frames. Switching WIN to PLAY redrew no knobs. In 150 alternating WIN/PLAY iterations, median draw plus flush fell from 2.65 to 0.98 ms. Repeated unchanged frames following the alternating pass remained about 0.17 ms.

Debian 12 ARM64 passed 63 focused checks. Across 19 palettes and both sides, 152 GLES window states including Shift, endpoint fader values and changing selections matched independent full redraws on both the update and the following reuse. Ten texture-target updates matched full target paints. All 218 record comparisons passed. Initial tests exposed a Shift legend crossing the REC key and a stale row below right-bank values on GLES. Both were fixed before this run. Physical performance and readability still need checking.

## Reusing buffered audio across repeating track joins

2026-12-25, ARM64 macOS host. All 1,011 host tests and manual layout checks passed. Debian 12 ARM64 passed 20 focused tests, format decoding, native publication, prefetch, pipeline, replacement and queue checks. The threaded reversed two-track test reused 4 of 8 refills. Native reads revalidate epoch, unit and retention under locks of at most 512 frames and check cancellation between groups of at most 8,192. Tested ring wrap, stale epochs, wrong units, eviction, cancellation and changes to files inside and outside the requested window. Repeats up to two seconds retain the existing decoder memo.

On Debian 12 ARM64, 18 alternating pairs per format compared four-second windows on both sides of a 32 s cache. Two synthetic stereo files at 44.1 and 48 kHz were played in reverse track order. All 72 raw and groove pairs matched byte for byte. Median preparation time in ms went from 31.38 to 13.82 for WAV, 27.08 to 13.85 for FLAC, 26.28 to 13.85 for AIFF and 26.38 to 13.80 for VBR MP3. These exclude publication and do not establish instrument timing or exact equivalence for every possible recording.

## Recovering scratch timing at a confirmed stop

2026-12-25, ARM64 macOS host. All 1,010 host tests and manual layout checks passed. Host and Debian 12 ARM64 passed motion delivery, streaming, monotone scratch, release trajectory, sampled trajectory, continuation, flat spans and trajectory limits. The host motion delivery test also passed AddressSanitizer and UndefinedBehaviorSanitizer. These are synthetic inputs.

Forty signed checks used tracking on/off, 10 ms reports, five stalls from 0 to 48 ms and either a stationary or moving report after a 120 ms gap. In the direct comparison, a 24, 36 or 48 ms stall left 39, 51 or 63 ms respectively to the next stationary deadline. The change restored 28 ms without head movement and kept the next signed restart on schedule. Moving reports retained the original deadlines. Cumulative extension counts remain available.

Both platforms produced identical JSON for 768 coordination cases and 240 late delivery and lift cases, matching the prior host engine. The delayed continuous turns and short-cut misses remain open. No manual feel, physical latency or listening conclusion.

## GR-2 playback, refills and Guide startup

2026-12-25, ARM64 macOS host. Verified 9b9ba86 from a clean source export. The Debian 12 ARM64 build passed 1,010 tests and the native suite. Package verification, byte-identical repacking and reinstall checks passed. Verified all 513 installed files on the physical GR-2 plus unchanged hashes of 16 protected files and unchanged launcher metadata at the installation boundary. Reopened through the launcher with the original motor states, SUGAR FULL in MIX, Deck 2 focused, VERTICAL LEFT, PHONO III, both decks in FILE with repeat ALL. Output period/buffer was 72/288 frames.

| Physical run | Seconds | Frames | FPS | Above 20 / 33⅓ ms | Largest reported ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early playback and prefetch | 60.12 | 3,582 | 59.58 | 79 / 0 | 30.66 |
| Settled playback | 91.10 | 5,460 | 59.93 | 6 / 0 | 28.08 |
| Both motors | 45.04 | 2,699 | 59.92 | 9 / 0 | 25.69 |
| Two scripted scratches, first run | 24.04 | 1,433 | 59.61 | 26 / 0 | 26.54 |
| Two scripted scratches, second run | 24.07 | 1,439 | 59.78 | 20 / 0 | 25.20 |
| Settled Guide | 20.04 | 1,200 | 59.89 | 1 / 0 | 31.68 |

Audio CPU averaged 638, 624 and 992 µs per block in the first three runs. No new output underruns, recoveries or clips through final checks. Four longest playback frames overlapped decoding. Deck 2 used worker buffers on 84 of 88 preparations. Deck 1 used them on zero of 87 as its repeating short tracks split the reads. The early count above 20 ms was also 79 on a11dfb7. These runs do not establish an overall FPS improvement.

Guide preparation took 74.59 ms before audio. First transition reached 40.51 ms against 87.16 ms previously. Settled drawing averaged 1.79 ms with 1,200 hits and no misses. The 31.68 ms frame included 29.27 ms of garbage collection. Excluded three separate diagnostic screen reads from that window. The physical WIN screen showed the complete explanation, mode, focus, bank and BPM. PLAY changed the pixels and WIN restored the exact checksum.

Launcher protocol checks covered dual arcs at 2, 4 and 7 Hz with separate releases, Guide inspection, Settings, Files and contact ID reuse. Both report orders moved the stopped deck 407.224155 frames and returned exactly. All four RPM changes displayed the expected 125.5 or 93.0 BPM in captures requested about 95 ms after release. Restored RPM, settings selection and motors and removed staging. This verifies display scaling only. The new nonrepeating preview condition was inactive. Sensor feel, latency, listening and absolute tempo accuracy remain unverified.

## BPM previews at buffered file endings

2026-12-25, ARM64 macOS host. All 1,010 tests and manual layout checks passed. The 73 source tempo and model checks passed here and on Debian 12 ARM64. Coverage includes both decks, the exact 8 s and 12 s reserve boundaries, incomplete, repeated, empty and loading records, contact pressure and separation from full analysis.

In a synthetic 60 Hz frame trace with 10 ms render work, file activity on the first 12 of every 18 frames for three seconds and 50 ms worker polls, a 48 s track with 16 s ready qualified for preview at 0.25 s beside a fully resident 3 s peer. With one frame missing on the peer it qualified at 3.25 s. Full analysis qualified at 3.25 s in both cases. These are admission times only. No BPM accuracy, instrument speed or audio claim follows from this trace.

## Reusing file cache buffers

2026-12-25, ARM64 macOS host. All 1,009 tests passed and the 40-page manual passed layout checks. Debian 12 ARM64 passed 19 focused checks and playlist decode, publish, prefetch, pipeline, replacement and queue checks. The threaded pipeline compared three buffered refills and the final one-second tail against a nonrepeating reference. The worker retains at most 3,840,984 bytes of reusable sample storage after first use, released on clear or shutdown.

On the physical GR-2 a separate process compared 24 pairs of window preparations from a synthetic 44.1 kHz stereo WAV, alternating order across six offsets. Raw and groove bytes matched throughout. Median time went from 213.18 to 207.32 ms, p95 from 253.32 to 250.03 ms and maximum from 253.85 to 254.80 ms. No new output underruns or recoveries were observed. This isolated comparison preceded the diagnostic counter. The installed player remains a11dfb7 and frame pacing with the new buffers awaits the grouped run.

## Readable Control Guide and first opening

2026-12-25, ARM64 macOS host. Found previously truncated entries including
Menu, Files, Operator and pitch, and a view label covered by the BPM
background. Tests now compare each drawn explanation and Shift preview
to all wrapped lines in three views, two encoder banks and LIVE, FILE
and chooser contexts. Tested LIVE LIMIT readouts and the occupied width
of the focus/tempo strip. Passed 1,007 unit tests. Regenerated the
40-page, 24-figure manual, checked text bounds and inspected page one.

On Debian 12 ARM64, 33 focused tests, 38 offscreen GLES Guide pairs and
218 vinyl comparisons passed. A separate nine-run per condition study
before the final label placement compared initial slide drawing with
a blank backdrop, excluding presentation. Median cold LIVE/FILE draws
were 21.40/21.48 ms. Preparing the target shifted about 20.4 ms into
startup. Matching LIVE reuse took 0.38 ms and changed FILE content
3.35 ms. This isolates software work. Measure the actual first opening,
startup and frame tails on the instrument separately.

## GR-2 Guide caching and repeated returns

2026-12-25, ARM64 macOS host. Separate Debian 12 ARM64 build passed
1,005 unit tests, native, offscreen GLES and packaging checks. On the
physical GR-2 all 513 installed files verified. The installer preserved
all 16 protected files and launcher entry. Removed staging. Same SUGAR
FULL MIX focus 2, VERTICAL LEFT, two FILE sources, PHONO III and 72/288
output as before.

| Window | Frames | FPS | >20 ms | >33⅓ ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early playback 60.15 s | 3581 | 59.53 | 79 | 1 | 33.58 |
| Settled playback 90.08 s | 5400 | 59.94 | 2 | 0 | 22.81 |
| Both motors 45.04 s | 2700 | 59.94 | 9 | 0 | 22.64 |
| Dual scratch 24.06 s | 1435 | 59.65 | 21 | 0 | 29.76 |
| Repeat 24.06 s | 1435 | 59.65 | 28 | 0 | 27.42 |

Mean output CPU time per block was 651, 629 and 979 µs in the first
three windows. No measured output underruns, recoveries or clips. Nine
of the ten longest early intervals overlapped reported cache decoding.
This correlation does not identify a cause.

Over matched 20.02 s settled Guide checks on 1bb5a1f and a11dfb7, mean
of sampled rolling draw times fell from 8.84 to 1.81 ms. FPS went
from 59.84 to 59.94 and intervals above 20 ms from 11 to one. The
maximum rose from 26.96 to 28.21 ms. The new build reported 1,200
hits and zero misses in the interval. Full-screen checksums matched
at WIN, PLAY and WIN again across builds. The first entry took 87.16 ms
including 80.59 ms display CPU. Three deliberate screenshots separately
accounted for 39.24–47.50 ms each, outside performance windows.

Ten launcher-driven two-contact re-grabs on stopped Deck 2 alternated
report order. Every outward step measured 407.22415462 frames against
407.22415462 nominal. Every return and cumulative displacement measured
zero. Dual 100 Hz arcs at 2/4/7 Hz retained independent releases.
Settings, Files, Guide, contact reuse and four RPM badge changes passed.
Restored RPM, focus and motor state. Scripted inputs and counters leave
physical finger motion, listening and absolute latency unverified.

## Reusing the settled Control Guide

2026-12-25, ARM64 macOS host. Host SDL software draw plus flush median fell from
2.46–2.78 ms to 0.17 ms for unchanged Guide content over two 150-frame
batches. Alternating selections took 2.79 ms versus 2.77 ms before.
Excludes presentation and physical timing. Passed 1,005 host tests,
manual generation, partial-paint invalidation and failed capture fallback.

A separate Debian 12 ARM64 offscreen GLES2 check found 1,371 changed
blue-channel pixels for one direct-versus-target Guide comparison.
Switched to copying finished window pixels into the same allocation
on the GPU. All 38 theme/deck combinations now matched direct window
bytes on both initial and reused frames. Visible translated portions
matched at x = −1, −23, −512, −999 and 0 for SILVER, SUGAR and PAPER.
Passed ten focused software SDL cases on both hosts and the ARM64
218-case GPU record comparison after drawing the Guide, with no large
pixel errors. Hardware performance, driver behavior, real Guide switching
and the added diagnostic fields still need instrument checks.

## Held returns and braking continuations

2026-12-25, ARM64 macOS host. Compared 1bb5a1f runtime sources with the new
held stop using the scripted 407.224155-frame step, 20 ms out and
12.8 ms back. After 64 releases and re-grabs the old error accumulated
to 306.370 frames in either direction. A continuous grip stayed within
4.790 frames. Both now return within 0.000001 frames. The peak speed
ratio to commanded travel dropped from 1.04951 to 1.02743.

Swept 3,840 synthetic continuations with 8/12/16/20 ms reports, zero
or four prior steps, 0.7× initial rate, then 0.7/0.3/1.1/−0.7/0× with
1–96 samples remaining. These use the change-only path without a
delivery-age excess. A previously observed 20.621× peak on an established
stroke now stays below 1.354× across that sweep. The change can preserve
a short stop before the successor. This is a finite comparison, with no
general speed bound implied. The committed tracker fixture tests both
signs through all 32 final sample offsets, including isolated and moving
starts, 512 boundary cases. Verified all deadlines and the separate
delay-aware recovery fixture.

Optimized and ASan/UBSan tracker checks passed, plus 11 further native
fixtures, release_controller.py, 1,003 Python tests and manual generation.
All 40 controller reports matched the prior runtime. Of 98 slow reports,
96 matched exactly and two slightly reduced rate error. No physical
touch or listening test of this change yet.

## Grouped GR-2 scratch and playback measurements

2026-12-25, ARM64 macOS host. The separate Debian 12 ARM64 build passed
1,003 Python tests, native and packaging validation. Verified all
513 installed files against the bundle on the physical GR-2. The 16
protected files and launcher entry matched across installation. Normal
reopen restored the motor states. Removed staging after the run.

SUGAR FULL, MIX, focus 2, VERTICAL LEFT, two FILE sources, PHONO III,
72/288 output. Frame counts and interval tails from application counters.

| Window | Frames | FPS | >20 ms | >33⅓ ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early playback 61.12 s | 3643 | 59.60 | 75 | 1 | 49.75 |
| Settled playback 90.08 s | 5400 | 59.94 | 5 | 0 | 22.14 |
| Both motors 45.04 s | 2699 | 59.92 | 6 | 0 | 25.58 |
| Dual scratch 24.04 s | 1435 | 59.69 | 24 | 0 | 29.13 |
| Repeat 24.04 s | 1436 | 59.74 | 25 | 0 | 28.43 |

Mean output CPU time per block was 648, 627 and 981 µs in the first
three windows. The early outlier coincided with file work, 38.71 ms
elapsed artwork time, 13.46 ms total display CPU, zero measured GC and
0.96 ms presentation. Cause remains open. Output underruns, recoveries
and clipping stayed at zero. These finite windows do not establish
constant 60 Hz, capture health or listening quality.

Launcher protocol on the instrument supplied 100 Hz arcs at 2, 4 and
7 Hz with independent release. Guide, Settings, Files and reused contact
ID checks passed. On stopped Deck 2 a 0.18 rad gesture with a second
finger entering the spindle guard traveled 404.149 and 404.105 frames
in opposite reporting orders (nominal 407.224). The return offsets
were +4.768 and +4.790 versus +4.77 and −13.22 previously. The two
trials left +9.558 frames total. Four RPM switches showed the expected
BPM digits on screen with capture requested around 95 ms after release.
Restored RPM, focus and motors. No physical finger or button operation,
absolute latency, BPM accuracy or subjective fidelity inferred.

## Coordinated cuts on both decks

2026-12-25, ARM64 macOS host. Compiled tests/scratch_coordination.c with C11,
strict warnings and optimization. All four default reports matched the
prior diagnostic byte for byte. The optional --sweep mode exercised
768 synthetic cuts with the same 1 kHz fixture encoded through the
groove path. Matched all fields except deck number for the 384 mirrored
pairs. The delivered velocity tag changed sign once per case after
29.333 to 29.354 ms, with gain 1 for 576 shorter cases and 0 for 192
cuts lasting 60 ms. No clipping. ASan/UBSan on the staged source yielded
identical reports. This standalone diagnostic measures shared mixer timing
without physical input or output.

## Tracking fast scratch reversals

2026-12-25, ARM64 macOS host. Compared with e2bd1f1 using controller_audio.gesture,
quantized stabilized change-only input, 600/1150/1650 frame amplitudes,
10 ms and repeating 12/8/10 ms reports, frequencies 1, 2.7, 3.8, 5.25,
6, 6.6, 7.5, 8, 9 and 10 Hz. All 36 cases at 6 Hz and above reduced
head position and PCM RMS errors, with median position improvements
of 14.5% at 8 Hz and 26.9% at 9 Hz. One fast case increased rate RMS
by 0.8%. Across 60 cases no position or PCM regression exceeded 0.05%.
The initial speed-independent trial increased rate error by 7.1% on
one slow stroke. After restricting adaptation to fast movement, all
98 slow_audio reports matched byte for byte.

compare-scratch-queues.py passed all 40 cases at 28 and 24 ms with
the new tracker. Five checks still failed at 20 ms. Kept 28 ms as
sparse 7 Hz rate RMS rose from 0.010962 to 0.021603 at 24 ms. All
24 untracked reports at 28 ms matched the baseline. Passed the tracker
optimized and under ASan/UBSan, including 18,000 numerical updates,
five paired quantized turns, reset, decay and slow oscillation. Passed
11 further motion and release fixtures, release_controller.py, 1,003
unit tests and manual generation. Synthetic results leave physical
gesture response and listening unverified.

## Consistent timing after a multi-finger hold

2026-12-25, ARM64 macOS host. 1,003 tests passed. The previous grip
updated interval history when the first contact arrived, even when that
finger contributed zero travel. A reconstructed 75 mm, 0.18 radian
stroke with a second finger entering the spindle, one-second pause and
equal return produced intervals of 12.8 ms and 1 s depending on order.
Now both send −407.224155 frames over 12.8 ms with matching velocity,
noise and source time. Tests cover 0.1, 0.8 and 1.2 s pauses, opposing
motions, a fragmented report with a new finger joining before timeout
and the existing deadline. All 912 permutation replays still agree to
within 1e-12 in travel and release.

A separate native engine replay using the touch tracker fixture, silence
and these rounded parameters gave +404.07 frames outward. The 1 s return
entered sparse tracking and landed −13.22 frames from the start. At
12.8 ms the return landed +4.79 frames away, inside the 13.22-frame
cell half-width. With tracking off the shorter return was exact. This
reproduces the order effect in software. The actual physical reports
were not captured. The numerical tracking result is not a listening test.

Two pairs of nine 500-step local trials with a fake sink went from
24.30–24.56 to 23.17–23.19 µs per two-finger report and 56.32–57.28 to
52.33–52.44 µs for five fingers. The independent fader test still gives
a 29.354 ms delivered turn and a 10 ms source cut reopening 23.083 ms
before the turn. Relative control timing is still open.

## Spindle guard input cost and grouped GR-2 checks

2026-12-25, ARM64 macOS host. 1,000 tests passed including 103 focused
controller and grip tests. Checked 864 unequal-radius segments against
independent perpendicular distance and endpoint calculations. Guard and
lock share one previous position in the current camera across the angle
seam. Compared with 0b4fc81 across 104,544 scripted contacts involving
one, two or five fingers, three record sizes, three zooms, camera edits,
compensation, lock and touch resolution changes. Travel, suspension and
39,830 fake audio commands matched exactly.

Four pairs of 4,100 two-deck reports through a local socket with SPINDLE
GUARD and RADIUS LOCK. Median of dispatch medians 58.15 → 51.04 µs,
including 45.23 → 38.50 µs in the event lock. This does not measure
physical input or audio latency.

Separate GR-2 measurements on 0b4fc81, identity 671fece2824b. Debian
12 ARM64 passed 998 tests and the native suite. Byte-identical repack
35ac9c18cc13ed4b132f66786766ca16fb4362d47fe2de5c6b2fed022d3eb1ed,
513 installed files verified, 16 protected files and launcher entry
unchanged across installation. Launcher reopened in 6.08 s. SUGAR FULL,
MIX, VERTICAL LEFT, Deck 2 focused, both FILE PHONO III, 72/288 output.

| Window | Seconds | FPS | >20 ms | >33⅓ ms | Peak ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early left motor | 60.07 | 59.68 | 69 | 0 | 32.29 |
| Later left motor | 90.09 | 59.92 | 8 | 0 | 26.39 |
| Both motors | 45.04 | 59.94 | 5 | 0 | 22.92 |
| Dual scratch 1 | 24.04 | 59.65 | 23 | 0 | 28.46 |
| Dual scratch 2 | 24.04 | 59.57 | 30 | 0 | 29.31 |

Zero new output underruns, recoveries or clips. Later left and dual motor
means 637 and 986 µs audio CPU per block. The slowest scratch interval
used 12.21 ms display and 4.85 ms input CPU. Starting tracks differed
from c9b28c3. No isolated attribution or universal 60 Hz conclusion.
These measurements did not specifically exercise a short repeat loop
or BPM scan handoff.

Launcher protocol sent 100 Hz arcs at 2, 4 and 7 Hz with separate releases.
Guide, Settings and Files round trips and replacement contact during Guide
entry passed. Four Shift+ENV checks alternated between 125.5 and 93.0 BPM,
capture requests 95.25–95.32 ms after release, completion 79–90 ms later.
This checks scaling only. Stopped Deck 2 used RADIUS LOCK and SPINDLE GUARD
with zoom compensation. A 75 mm contact moved 0.18 rad while another moved
from 70 to 1 mm in the same report. Nominal travel 407.22 frames. Observed
404.19 and 404.13 in opposite event orders. Reverse strokes left +4.77
and −13.22 frames relative to their respective starts (net −8.45 frames).
No manual finger test, listening assessment or physical latency measurement.
Motors, RPM, focus and last setting restored.

## Multi-finger scratch leverage and center feedback

2026-12-25, ARM64 macOS host. 998 tests passed, including 101
targeted routing, grip, radius lock and control checks. Reproduced three
regressions on 828adbd. The STANDARD hold square stayed at the prior
position. With fingers moving from 30 and 60 mm to 36 and 54 mm in
opposite 0.1 radian arcs, reversing report order produced −647 and −726
frames. Moving to 35 and 2 mm yielded 349 or 1,375 frames. The new
calculation gives −529 and 1,375 respectively in either order. The
returning finger starts contributing after its first outside point.
Kept independent release and the two-millisecond pending limit.

Compared 912 synthetic eight-step strokes with all permutations of two
through five contacts, three travel laws and both radius lock states.
The largest difference among travel commands or release speed was below
1e-12. For nine runs of 500 coherent steps, two alternating pairs of
median thread CPU measurements ranged from 26.72–26.91 to 25.13–25.39 µs
per two-finger report and 62.12–62.61 to 58.55–59.28 µs for five.
These tests use a fake audio sink. No physical listening or touch claims.
Manual page 6 visually checked. 40 pages, 24 figures, text bounds passed.

## Lower CPU cost for playback diagnostics

2026-12-25, ARM64 macOS host. 994 tests passed including exact JSON
formatting, Unicode, sparse frame histories, cooperative sleeps, failure
cleanup and preserving the previous trace. The manual rebuilt with 40
pages, 24 figures and passing text bounds.

Debian 12 ARM64 builder, synthetic data compared with 3524807. Median
writer thread CPU over 52 alternating pairs dropped from 836 to 358 µs
for a 16,511-byte status file and from 2,821 to 832 µs for a 56,205-byte
32-event trace. Every output matched standard JSON byte for byte.
Preferences and tempo cache retain the existing streaming path. Over
500 alternating pairs with 240 frames and 22 stages, full summaries
took 759 → 537 µs and sparse summaries 1,062 → 831 µs with identical
results. These timings do not establish frame or audio gains on the GR-2.

## Loop reads, BPM handoffs and physical Corners checks

2026-12-24, ARM64 macOS host. 992 tests passed including full periods
above the two-second memo threshold, partial wraps, multi-track reverse
order, the eight-second limit, changed sources, cancellation and ownership
of returned PCM. Two worker tests cover a scan handed to the other deck
during output startup and replacing a waiting job before its cleanup.

Debian 12 ARM64, decoder from 17aa678. Compared the timeline with c9b28c3
using generated 3.6 s stereo noise as WAV, FLAC and MP3. All 180 PCM
comparisons matched byte for byte across six phases and five lengths per
fixture. Synthetic stage reads started three seconds before the origin
and included five seconds plus 123 frames. Median wall ms over ten
alternating pairs with finite-sample validation stubbed in both versions.

| Source | WAV | FLAC | MP3 |
| --- | ---: | ---: | ---: |
| 44.1 kHz | 19.32 → 10.92 | 11.69 → 7.03 | 13.32 → 8.09 |
| 48 kHz | 12.35 → 6.45 | 7.71 → 4.42 | 10.61 → 6.53 |

These measurements isolate file reads. End-to-end load time and analysis
speed on the instrument remain unmeasured for these changes.

Separate physical session on c9b28c3, identity cd42f44a5557, including
the stereo filter update. Debian 12 ARM64 passed 987 tests and native
validation. Repack matched SHA-256
8046b8136f1519e23d719d6ab08ef64748cb7a7b147b9a3b4cb56830ae08189d.
All 513 installed files verified. Hashes of 16 protected files and the
launcher entry stayed unchanged across installation. Launcher reopened in
6.08 seconds. SUGAR FULL, MIX, VERTICAL LEFT, two FILE PHONO III decks,
output period 72 and buffer 288.

| Playback | Seconds | FPS | >20 ms | >33⅓ ms | Peak ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early left motor | 60.12 | 59.39 | 97 | 1 | 39.92 |
| Later left motor | 90.10 | 59.89 | 21 | 1 | 40.85 |
| Both motors | 45.04 | 59.90 | 13 | 0 | 28.23 |
| Dual scratch 1 | 24.06 | 59.32 | 39 | 0 | 27.49 |
| Dual scratch 2 | 24.06 | 59.15 | 40 | 1 | 36.15 |

A 40.95 ms frame preceded the first counter baseline at frame 294.
Both early spikes coincided with a cache decode. Both cache workers
were idle at the 40.85 ms frame. The later left and dual motor windows
averaged 638 and 997 µs audio CPU per block. The slowest scratch frame
used 12.29 ms display and 3.39 ms input CPU. No improvement in overall
audio CPU established. Output underruns, recoveries and clipping stayed
at zero. No listening or manual scratch assessment.

Launcher protocol sent independent 100 Hz arcs at 2, 4 and 7 Hz with
separate releases, opened and closed Guide, Settings and Files, and
reused a left touch ID during Guide entry. Only the right contact stayed
held and both then cleared. Guide live controls stayed off. Four Shift+ENV
changes on the stopped deck alternated 125.5 and 93.0 BPM as expected.
Capture requests at 95.27–95.43 ms completed another 70–80 ms later.
This checks RPM scaling. Actual display latency and beat accuracy remain open.

Separate physical screen reads after switching focus 2 → 1 → 2 found
all 1530 or 1170 top accent pixels, zero on the opposite rail, 117/117
on every corner leg and matching DECK 2 and DECK 1 glyphs at x=714 and
322 respectively (badge origins). Restored motors, RPM and focus.

## Corners for MIX focus

2026-12-24, ARM64 macOS host. 987 tests passed. Checked both sides in
19 schemes × six monitor layouts × four lower-bar states. All focus
rectangles stay inside the visible half. Selected and unselected badges,
including D1/D2 LIMIT, and corners match direct SDL pixels with batching,
a small buffer and forced geometry failure. Existing hit tests cover
both badges, the tempo panel, EQ legend and record ownership.

The full 1024 × 600 software frames matched the selected Corners preview
pixel for pixel on SUGAR, SILVER, PAPER and TECHNO, each focused left
and right. Also rendered those eight views at 43% with VERTICAL LEFT
and inspected the right-focused SUGAR closeup. Regenerated the 19-scheme
gallery and three MIX screenshots for the tour with synthetic UI state.
The 40-page PDF passed text bounds with 24 illustrations. Inspected
the revised focus example on page 4. Device cost and visual acceptance
on the instrument remain unverified.

## Parallel groove encoding and SUGAR playback

2026-12-24, ARM64 macOS host. 985 unit tests and the phase design check
passed. Native phono_phase (ASan and UBSan), file_engine, phono,
phase_alignment, cross_deck_boundary, session_core and source_transition
passed. Added reference comparison across chunk lengths 0–128 and 391,
clipped gains, nonfinite float input, integer input, changing sources and
a 389-frame ring. Every published groove cell matched the one-frame
reference bit for bit. The FILE reference covers all sizes 124–1025.
The phase inverse measured −136.40 dBr after settling.

Debian 12 ARM64 builder also passed phono_phase and file_engine. Compared
with 17aa678 at cc -O2 in five alternating trials using synthetic stereo
input. Median thread CPU ns per frame for 1, 7, 32, 72, 127 and 128-frame
appends went from 170.67, 183.56, 174.00, 184.44, 185.98 and 174.94 to
219.61, 92.63, 81.32, 80.89, 81.11 and 80.69 respectively. A single
frame pays for a history move. Five 480,000-frame FILE encodes per trial
went from median 82.28 to 66.62 ns per frame. Output checksums agreed.
The new history adds about 1 KiB per engine. No extra block of latency
or allocation in the processing loop. Hardware impact awaits measurement.

Separate GR-2 session on the preceding build 17aa678. Debian ARM64
passed 985 tests and the native suite. Verified byte-identical repack
05657077d52553139a693e80807d48c5700ea3c2b966b4395268f84f1a84fea0,
513 installed files and unchanged hashes of 16 protected files and launcher
entry during installation. Launcher reopened in 6.23 s. SUGAR FULL, MIX,
Deck 2 focus, both FILE PHONO III, VERTICAL LEFT, 72/288 output.

| Window | Seconds | FPS | >20 ms | >33⅓ ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| a656ce3 settled baseline | 90.08 | 59.91 | 13 | 0 | 28.53 |
| Early playback | 60.14 | 59.31 | 111 | 0 | 32.07 |
| Settled left motor | 90.08 | 59.94 | 3 | 0 | 22.02 |
| Both motors | 45.04 | 59.86 | 14 | 0 | 31.76 |
| Dual scratch 1 | 24.02 | 59.32 | 43 | 0 | 32.17 |
| Dual scratch 2 | 24.02 | 59.40 | 35 | 1 | 34.08 |

The launcher protocol sent independent 100 Hz arcs at 2, 4 and 7 Hz.
Each left release left the right held. The longest scratch interval used
11.37 ms display CPU and 8.60 ms input CPU. Opening and closing Guide,
Settings and Files preserved motor states. With both records held, a
repeated left ID 40 ms after Shift+MIX down left only the right held,
then both cleared. Guide live controls stayed off. Four Shift+ENV changes
on the stopped deck displayed 125.5 and 93.0 BPM alternately, capture
requests at 95.22–95.43 ms with files ready 69–82 ms later. This checks
scaling only. RPM, last setting, mix, motors and focus restored. Zero new
output xruns, recoveries or clips across these tests. No listening, hand
gesture or physical latency claims.

## Scratch contact handoff during menu slides

2026-12-24, ARM64 macOS host. 985 unit tests passed. Reproduced a
stale Deck 1 capture before the fix by holding both records, opening the
Guide and reusing the first ID during entry. Only Deck 2 now remains held
until its own release. The diagnostic trace excludes synthetic cancels.
Compared full synchronization on all captured phases with the reduced path
across five contacts, camera edits, focus changes and fader motion. Compared
200,000 contact samples against 210e3b7 over both projections, three sizes,
variable camera and calibration, both zoom compensation states, random
cell dimensions and a fixed grid. Contact tuples and uncertainty matched
exactly. Rebuilt 40 manual pages with 24 illustrations and checked bounds.

Seven alternating socket-pair runs per revision with a test audio sink.
Each report carried one contact per deck, 10 ms apart in source time.
For 4,101 paired reports cycling down, move, move, up, the median of
per-run medians fell from 140.79 to 75.79 µs and the median p95 from
245.67 to 170.17 µs. For 4,100 reports of continuous scratching the
respective comparisons were 43.00 to 41.63 µs and 45.38 to 44.29 µs.
These timings exclude device rendering and physical touch acquisition.

## Folder scanning and physical playback checks

2026-12-24, ARM64 macOS host. 983 tests passed, including a delayed
folder read while focused on CLOSE, cancellation during path resolution,
links to the same file, selection order and expanded uppercase text.
Seven alternating scans per version in one temporary folder of 1,600 empty
WAV and 1,600 PNG files took median 132.90 ms before and 47.77 ms after,
including 1 ms polling. Drive speed on the instrument remains unmeasured.
Rebuilt the 40-page PDF with 24 illustrations and checked pages 3 and 31.

Separate physical session on the preceding a656ce3 build, after 976 unit
tests and native validation on Debian 12 ARM64. Repack matched SHA-256
91eaad34ce7e051388a36188c6ca011176dba7fa05dbe868846cb35640bcd6c3.
Verified all 513 installed files and unchanged hashes of 16 protected
files and the launcher entry across installation. Reopened in 6.07 s.
SILVER FULL, combined FILE decks, vertical left monitors, 72/288 audio.

| Window | Seconds | FPS | >20 ms | >33⅓ ms | Max ms | Mean audio CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early playback | 61.09 | 59.42 | 98 | 1 | 41.86 | 630 |
| Settled left motor | 90.08 | 59.94 | 2 | 0 | 22.48 | 620 |
| Both motors | 45.04 | 59.90 | 14 | 0 | 24.96 | 991 |
| Dual scratch 1 | 24.06 | 59.36 | 33 | 0 | 28.97 | — |
| Dual scratch 2 | 24.02 | 59.28 | 38 | 0 | 32.92 | — |

Launcher protocol drove 100 Hz arcs per deck at 2, 4 and 7 Hz with
independent release. Of 32 retained slow frames, 19 had two contacts.
Their median display and input CPU times were 11.29 and 5.99 ms.
Guide opened with live controls off. Guide, Settings and Files closed
back to performance. Four stopped Deck 2 Shift+ENV changes alternated
45 and 33⅓ RPM. The screen read 125.5, 93.0, 125.5 and 93.0 BPM as
expected. Capture requests followed release by 95.24–95.42 ms, with
files ready 79–86 ms later. This checks displayed scaling only. Restored
motor states, RPM and last setting. Output xruns, recoveries and clips
remained zero. No test of listening quality, touch latency or real
scratch feel.

## Paired BPM reads and cue snapshots

2026-12-24, ARM64 macOS host. All 979 host unit tests passed. Manual
rebuilt with 40 pages and 24 illustrations. The new cue tests previously
failed when a replacement arrived inside the display read and when a
waveform copy was forbidden. Both pass for the new path. Host and Debian 12
ARM64 native checks passed cue recall, 704 monitor grid cases and stereo
and mono waveforms with untouched sample-buffer sentinels. An initial
standalone builder session fixture used the wrong import and lacked
generated artwork. With local test imports and prepared art the actual
two-deck binding, application and Settings cache checks passed. No sound
device was opened.

The ARM64 builder passed 52 playlist and source-tempo unit checks plus
the pinned decoder suite. Two 33-second synthetic fixtures at 44.1 kHz
(WAV and VBR MP3) each returned five exact PCM blocks with three process
starts. Closing, cancelling and changing the file between reads left no
child in the decoder. A blocked analysis budget skips the second block
and closes the stream without caching a partial estimate.

In a separate five-round alternating trial with the sample validator
stubbed on both sides, all 35 blocks matched independent seeks. Median
wall times in ms for decoding 33 seconds plus 107 source frames follow.

| Source rate | WAV before / after | VBR MP3 before / after | FLAC before / after |
| --- | ---: | ---: | ---: |
| 44.1 kHz | 77.87 / 63.44 | 69.04 / 62.91 | 60.76 / 55.90 |
| 48 kHz | 33.73 / 23.04 | 43.23 / 37.58 | 60.86 / 54.48 |
| 96 kHz | 154.91 / 130.79 | — | — |

The playback reader keeps its independent eight-second limit. A paused
analysis can hold one child blocked on a bounded pipe until resumed or
cancelled. No hardware tempo speed, accuracy or listening claim.

## Batch monitor labels and tempo badge

2026-12-24, ARM64 macOS host. All 976 host unit tests passed and the
manual rebuilt with unchanged illustration pixels. The Debian 12 ARM64
builder passed 85 focused UI, readout, tap and source-tempo tests using
offscreen GLES2 for display tests. Added direct-versus-grouped comparisons
for painted backgrounds, deck colors, line endpoints, clipping, render
targets, small batches and failed geometry fallback. The cache holds 32
groups in CPU memory. No extra texture, audio work or input mapping.

On that builder the same synthetic FILE monitor overlays over an empty
waveform matched the previous pixels at 0.32765 opacity in 24 combinations
of six layouts and four lower-bar states. Median thread CPU per pair of
monitor overlays, five rounds of 400 submissions excluding presentation,
fell from 182.77 to 142.31 µs for VERTICAL LEFT and from 225.90 to
149.30 µs for HORIZONTAL STACKED. An initial badge-only prototype over
seven rounds of 1,700 submissions took 17.98 versus 48.65 µs in AUTO,
17.22 versus 54.94 µs after ten taps and 23.66 versus 56.26 µs with a
changing value. The final implementation shares the rectangle and text
grouping with monitor labels. These isolated timings do not establish an
instrument FPS improvement.

## Physical playback and shared BPM scans

2026-12-24, ARM64 macOS host. All 974 host unit tests passed. The manual
rebuilt with 40 pages, 24 illustrations and passing text bounds. In a
controlled blocked decoder test, switching the original deck previously
cancelled the shared read. Now the new track starts before the first read
returns. The two tracks each decode once and reach the correct decks at
130 and 120 BPM. Both directions retain a queued replacement through
another track change and retire the obsolete worker. These are scheduling
fixtures. They do not measure tempo accuracy or device scan time.

### Physical GR-2 running a8c5bf3

The preceding Debian 12 ARM64 build passed 969 unit tests and the native,
application and package checks. The verified archive repacked identically.
All 513 runtime files verified. Hashes of the 16 protected files and launcher
metadata matched at installation. The app reopened through the launcher
in 6.23 seconds to a fresh two-deck FILE report. This build excludes the
later lift, malformed packet and shared scan changes.

SILVER FULL, combined, VERTICAL LEFT, PHONO III on both FILE decks.
Deck 2 selected, fader fully right, left motor running, right stopped
except in the both-motors row. Output period 72 frames, buffer 288.

| Workload | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Longest ms | Mean audio CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early playback | 60.12 | 3555 | 59.13 | 146 | 0 | 32.21 | 641 |
| Settled playback | 90.10 | 5400 | 59.93 | 14 | 0 | 23.86 | 626 |
| Both motors | 45.04 | 2698 | 59.90 | 18 | 0 | 27.55 | 978 |
| Scripted scratches 1 | 24.02 | 1420 | 59.11 | 49 | 0 | 30.83 | — |
| Scripted scratches 2 | 24.04 | 1418 | 58.99 | 48 | 0 | 32.36 | — |

The first status already included one 46.98 ms frame in 289 frames
before the counter differences above. Relative to d1658a7 the two scratch
windows improved from 58.86 and 58.91 FPS. Frames above 20 ms remain
frequent. The slow trace retained 32 dual-contact events with median
27.65 ms interval, 11.96 ms display CPU and 6.01 ms input CPU. The worst
32.36 ms frame included 30.64 ms drawing, 12.76 ms display CPU and no
recorded collection. These windows cannot isolate a single change or
prove sustained 60 Hz. Output counters recorded zero xruns, recoveries
and clips. The scripted 100 Hz contacts exercised both decks at 2, 4
and 7 Hz with separate releases. Guide opened with live controls off.
Guide, Settings and Files each returned to performance.

On stopped Deck 2 at zero pitch, alternate 45 and 33⅓ RPM four times
via Shift+ENV. Screen requests followed ENV release by 95.23–95.35 ms.
The BPM badge showed 125.5, 93.0, 125.5 and 93.0 as expected from the
existing 92.99 estimate. In the previous d1658a7 trial the same sequence
read 93.0, 93.0, 93.0 and 125.5. Capture files completed another 69–128 ms
after these requests. These samples establish visible updates in the
captured frames only. They do not measure exact display latency or true
track tempo. Restored RPM, last setting, focus and motor state. Cleared
test files. Protocol checks leave physical contact behavior, listening,
capture supply and end-to-end timing unverified.

## Scratch stops and input recovery

2026-12-24, ARM64 macOS host. All 972 unit tests passed. Rebuilt the 40-page
manual with 24 illustrations and checked text bounds. On the Debian 12
ARM64 builder 45 focused motion, grip and socket tests passed.

Before the fix a stationary report 1 ms after a nominal forward or reverse
stroke followed by one rejected 0.3 radian spike gave 0.972× release
magnitude. The fixed guard returns zero for stops 1, 4, 8 and 12 ms after
motion with one or two such spikes in either direction. A reordered lift
also returns zero. Controller checks cover both responses, both directions
and one to five contacts. Existing steady spins through 12× still pass.
No change to the held trajectory, audio queue or compensated release law.

Six malformed socket cases each released the held record, then accepted
the next valid contact in the same batch. Three alternating 4,100-batch
runs on the builder with two moving contacts per batch and a test audio
sink had median poll times of 44.38–45.42 µs before and 45.21–45.71 µs
after, including UTF-8 decoding. No speed improvement claimed.
No finger, listening or physical input-loss test in this pass.

## Reuse transport glyphs and batch small panels

2026-12-24, ARM64 macOS host. All 969 unit tests passed. The transport fixture
compares 1,133 signed speeds against the original text vertices. Additional
tests cover exact pixels, fallback on failed geometry, clipped mixed-color
panels, oversized runs and capacity limits. Debian 12 ARM64 passed 16
offscreen OpenGL ES 2 UI batch and readout tests. The default SDL software
path continues to bypass UI batching.

Builder thread CPU microseconds per submission, excluding presentation.
Seven rounds of 500 calls for panel cases. Five rounds of 3,000 calls for
transport cases. Transport comparison uses the same updated batcher with
the old whole-string text path versus per-glyph reuse. The initial prototype
failed the independent-module checksum. The final implementation extends
the unchanged MIT batcher inside Cutglass. All timings below use that version.

| Offscreen GLES2 | Before | After |
| --- | ---: | ---: |
| Two-color monitor background | 7.233 | 4.302 |
| One rectangle | 3.168 | 3.318 |
| Eight colors | 26.062 | 11.110 |
| Changing speed | 38.132 | 10.114 |
| Fixed speed | 9.127 | 8.013 |
| Changing FILE clock | 39.191 | 9.912 |

Forcing UI batching in the SDL software fixture made the two-color
background slower (14.64 to 55.93 microseconds). Keep its production path
direct. No instrument or whole-frame timing claims from these probes.

## Shorter input lock and deferred trace formatting

2026-12-24, ARM64 macOS host. All 966 unit tests passed. Host and Debian 12
ARM64 builder passed 35 focused geometry, trace and socket tests, covering
270 exact inverse contact positions, input loss, split and malformed messages,
timeouts, independent grips, lock ownership, unchanged metadata and a detached
history during concurrent input. JSON remains the sole external trace format.
Only internally constructed records enter the in-memory binary decoder.

On the builder, median time per simulated move including JSON decode and
routing fell from 21.10 to 16.64 microseconds (seven rounds of 11,900 events).
Appending a trace event fell from 4.157 to 0.630 microseconds. A separate
socket pair probe sent two contacts per batch through the launcher reader
and a test audio sink. Over 4,100 batches the median poll fell from 51.42
to 44.54 microseconds and cumulative lock hold per batch from 50.88 to
32.50 microseconds. The lock timing stage now sums dispatch and final refresh
acquisition waits. Diagnostic export of 4,096 records rose from 0.67 to
83.14 ms wall time including cooperative sleeps (22.36 ms thread CPU).
This work is confined to the requested export worker. No hardware timing
or scratch feel conclusion follows from this software fixture.

## Physical frame comparison and faster BPM feedback

2026-12-24, ARM64 macOS host. Debian 12 ARM64 build of d1658a7 passed all
958 units and native, application and packaging checks, including 456 SDL
software vinyl cases and the native 704-case monitor grid test. Reused the
verified unchanged source-built model and decoder dependencies. Archive
2e0e0a761733edc4df69e23aa6f7ea3c265518d7e22184912b9bc04c1899335c
verified and repacked byte for byte. On the physical GR-2, verified all 512
installed files and unchanged hashes of 16 protected files and launcher entry
at the installer boundary. The normal launcher reopened the app with its saved
motor states. Bundle identity
36d2e6a1614e842b1b6413f54c895d6dfa0191b013827d3b6e2c58609a473b03.

SILVER FULL combined view with VERTICAL LEFT, Deck 2 focused, both PHONO III
FILE, 72-frame period and 288-frame output buffer. FPS and late counts are
cumulative differences. Peaks are from rolling status windows and can include
neighboring frames. The first interval includes a track boundary.

| Workload | Seconds | FPS | Over 20 ms | Over 33⅓ ms | Peak ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early, one motor | 61.11 | 59.09 | 142 | 2 | 34.64 |
| Settled, one motor | 90.10 | 59.92 | 16 | 0 | 30.37 |
| Both motors | 45.04 | 59.88 | 15 | 0 | 26.52 |
| Paired scratch 1 | 24.11 | 58.86 | 48 | 2 | 39.55 |
| Paired scratch 2 | 24.06 | 58.91 | 50 | 1 | 35.05 |

Mean output CPU microseconds per block were 665 early, 646 settled and 997
with both motors (previously 692, 675 and 1,070). Settled frames over 20 ms
rose from 7 to 16. Workload positions vary. No individual optimization can
be isolated. No output xruns, recoveries or clips through the last check.

Launcher protocol sent simultaneous 100 Hz arcs per deck at 2, 4 and 7 Hz.
Each separate release left only deck 2 held. In the final slow-frame buffer,
31 of 32 entries had both contacts. Among those, median interval was 28.53 ms
and display CPU 12.15 ms. The 35.05 ms event included display CPU 12.72 ms,
draw 33.96 ms, presentation 0.92 ms, GC 0 ms and overlapping input dispatch
14.84 ms (7.89 ms CPU). These deltas cannot identify individual waits.
Protocol checks opened and closed Guide with live controls off, Settings and
Files. Restored motor and focus states, removed staging files. Manual touch,
acoustic fidelity and absolute latency were outside these checks.

The follow-up BPM changes are separate from the installed build. All 963
host tests passed. Reviewed page 10 in the rebuilt 40-page manual, with
24 illustrations and passing bounds. Both the host and Debian 12 ARM64
builder passed 67 source-tempo and model tests, including cancellation
during a blocked pipe, stalled output and a playback pause. A weak-reference
test checks the worker no longer keeps the previous snapshot alive while idle.
The readout uses raw tempo, route and current nominal speed. All 1,024 pitch
positions matched a 120 BPM fixture on the builder, with an eight-entry
cache. No extra sample or decoder pass on speed edits.

The builder ran the source-built model on silent input with an always-open
budget. A second request followed cancellation 25 ms after the startup
handshake. Previous, updated, updated and previous times to that response
were 1.520, 0.858, 0.850 and 1.507 seconds. The following uncancelled request
took 0.814–0.822 seconds including the normal pause. Every result was unknown
as expected for silence. Only the interrupted worker restarts. Restarting near
the end of an inference may cost more than finishing it. These measurements
do not establish detection quality, time to lock on music or instrument speed.

## Reuse paper and stationary monitor geometry and time collector pauses

2026-12-24, ARM64 macOS host. All 958 unit tests passed, including
432 label transforms compared with the SDL adapter by submitted vertex
bytes, axis copy dispatch, cache invalidation and profile deltas. The manual
rebuilt with 40 pages, 24 illustrations and passing text bounds.

Debian 12 ARM64 builder ran the native monitor test (704 cases) with revision
checks for fractional movement, partial live bins, invalid requests and fresh
cue data. In a separate synthetic test 1,000 half-sample steps matched the
previous Python drawing path byte for byte with the same native grid.
Seven rounds of 5,000 calls each gave these median microseconds per call.
The comparison used both Python method paths, a no-op SDL submit and a
408-column vertical grid. Moving includes fixture repositioning.

| Work | Previous | Updated |
| --- | ---: | ---: |
| In-bounds label | 7.602 | 2.885 |
| One sticker | 6.200 | 4.402 |
| Eight stickers | 38.880 | 24.502 |
| Stationary grid and triangles | 5.079 | 1.163 |
| Moving grid and triangles | 5.790 | 6.127 |

The revision check adds a small moving cost. These timings exclude GPU
work. Display CPU deltas span successive post-present samples. GC wall
durations count process-wide collections completed between samples, can
overlap other stages and do not change collection policy. No hardware FPS
or audio conclusion follows from the builder timings.

## Physical input timing and leaner pickup and touch processing

2026-12-24, ARM64 macOS host. The grouped physical update used source 347d304
and the pinned Debian 12 ARM64 environment with verified cached tempo
and decoder dependencies. All 954 tests and native suites passed before
packaging. Source and bundle verification, reinstall and byte-identical
repack audits passed. Runtime
`6ec8591c1ea3d179a9793c123cc8c5de66c54cac94a5e6a4ecc344d7a6c2b52b`.
Controlled shutdown and launcher reopen on the physical GR-2. All 512
installed files checked. Hashes of 16 protected files and launcher entry
matched at the installer boundary.

Physical GR-2, SILVER FULL combined VERTICAL LEFT, two PHONO III FILE
decks, 72-frame period and 288-frame output buffer. Same protocol as
8f3894a with differing playhead positions. Cumulative frame differences
over status time. Maxima from sampled rolling windows.

| Workload | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Worst ms | Audio CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial file work | 60.10 | 3560 | 59.23 | 118 | 1 | 33.47 | 692 |
| One motor settled | 90.08 | 5400 | 59.94 | 7 | 0 | 22.39 | 675 |
| Both motors | 45.05 | 2699 | 59.92 | 13 | 0 | 27.44 | 1070 |
| Dual scratch 1 | 24.06 | 1417 | 58.90 | 52 | 0 | 33.04 | — |
| Dual scratch 2 | 24.12 | 1415 | 58.66 | 59 | 4 | 46.57 | — |

Each 100 Hz scripted pair released independently at 2, 4 and 7 Hz.
In the worst frame both file workers reported idle. Artwork took 20.91
ms, scope drawing 9.35 ms and polling 4.52 ms. Input batches completing
in this interval spanned 25.49 ms including 10.16 ms lighting and 0.04 ms
event lock acquisition, consuming 7.80 ms of thread CPU. These timings
overlap. They do not establish which work caused the stall. The Guide
opened with live controls off. Guide, Settings and Files closed back to
the saved focus, motor states and mix. Zero output xruns, recoveries or
clips at cleanup. No manual feel, listening or capture supply verdict.

Subsequent uninstalled changes passed 955 host tests. The new camera
cache retains at most 32 transforms. The four-corner reference matched
across the camera sweep and 4,704 additional axis and seam cases. The
72 synthetic gesture scenarios produced identical 29,088 drag calls
and 144 releases with single and paired contacts. Interleaved ARM64
builder readings fell from 4.34–4.37 to 3.05–3.08 µs per cell and
21.32–21.40 to 19.68–20.12 µs per routed move with synthetic audio sinks.

The ARM64 pickup interpolator passed every phase and cursor against
scalar sums. Host and Debian ARM64 accurate tests passed. Isolated
builder stereo outputs matched the prior implementation on 32,768
random frames for each wet value 0, 0.5 and 1. Four interleaved runs
of 131,072 frames measured about 654 to 440 ns per PHONO II frame and
824 to 616 ns per PHONO III frame. Explicit fused multiply-add differed
by up to 7e-15 in the input-only trial and was discarded. Debian ARM64
cue, I/O, recovery and session pipeline tests passed. The panel path
handles a busy deck, cue expiry and independent reads. Uncontended
builder CPU cost was 506–513 vs 633–643 ns across four pairs of 120,000
reads. No hardware gain inferred from builder times.

## Illustrated beatmatching practice

2026-12-24, ARM64 macOS host. Rebuilt the searchable manual for 347d304.
SHA-256 `c7d5924660c1d5130e2141fee0ba455f686bfd7c9754c21d8d1936b90c79990f`.
Inspected all 40 pages on contact sheets and the new exercise and
troubleshooting layouts at readable scale. All 24 figures match the
recorded pixels and dimensions, with captions on the same page. Text
bounds, 46 outline entries and 68 contents links passed. Confirmed the
controls and direction against the current handlers and [control guide](../../CONTROLS.md).
The new examples are software-rendered with synthetic data. Deck 2 starts
3,840 source frames behind, then the heads coincide. No physical gesture,
listening or walkthrough claim.

## Retire stale tempo decodes and limit loop copies

2026-12-24, ARM64 macOS host. All 954 tests passed. Manual regenerated
with 39 pages and 20 illustrations. All 62 tempo model and source tests
also passed on Debian 12 ARM64. A simulated blocked read yielded to the
replacement job before its timeout. A seek with a matching key retained
the analysis decoder. Returning to LIVE retired a queued and active scan.
The 500 ms pause after a 26 ms frame held even while filling the cache.

With the native spectral analyzer on the ARM64 builder, old and new loop
handling returned equal BPM and confidence on each of seven synthetic
lengths (7, 53280, 383999, 384000, 384001, 576001, 767993 frames) for both
a repeating sample pattern and a pulse fixture. The 384000-frame pulse
case gave 120.00014 BPM. For 576001 frames, peak Python allocations
during the pulse scan measured with tracemalloc fell from 7,978,297 to
4,613,516 bytes. This excludes native allocations. No inference weights,
model scoring or playback signal changes. No physical verdict.

## Dispatch touches before lighting and group frame reads

2026-12-24, ARM64 macOS host. All 950 host tests passed, including fragmented
grips, bounded input bursts, the timing deltas, fresh LED state after a
mixed touch/button batch, and independent frame status. Manual rebuilt
with 39 pages and 20 illustrations. Debian 12 ARM64 session I/O, recovery
and pipeline checks passed using synthetic fixtures, including a field
comparison against independent status reads and cached Settings pixels.
The isolated pipeline needed the prepared artwork paths for display tests.
Four alternating 12,000-call runs on the builder with inactive PCM averaged
9.88–9.91 µs CPU per pair for the four-call path and 8.35–8.43 µs for one
native call, both using the same decoration code. Core status and routing
now share one lock acquisition. The deck reads remain separate, so these
are sequential samples. No hardware frame or touch latency claim.

## Physical pickup measurements and faster FILE preparation

2026-12-24, ARM64 macOS host. The installed build used 8f3894a from the
verified source archive in the pinned Debian 12 ARM64 builder with checked
cached tempo and decoder dependencies. All 946 tests and native suites
passed, including the direct vs cached Settings pixels. Bundle audit,
reinstall and byte-identical repack passed. Runtime
`9879c1e92512d4952ce0b7714e089ed5e712da62b8b46530904b3505256766b6`.
After controlled shutdown all 512 installed files verified and hashes of
16 protected files and launcher metadata matched at installation. The
launcher reopened Cutglass on the physical GR-2.

Physical GR-2, SILVER FULL combined VERTICAL LEFT, Deck 2 focused, two
PHONO III FILE decks, 72-frame period and 288-frame output buffer.
Cumulative differences over status time, worst sampled rolling windows.

| Workload | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Worst ms | Audio CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial file work | 60.22 | 3559 | 59.10 | 157 | 2 | 35.28 | 682 |
| One motor settled | 90.08 | 5400 | 59.94 | 12 | 0 | 22.83 | 661 |
| Both motors | 45.04 | 2696 | 59.85 | 16 | 0 | 30.31 | 1062 |
| Dual scratch 1 | 24.11 | 1420 | 58.91 | 60 | 1 | 35.08 | — |
| Dual scratch 2 | 24.11 | 1419 | 58.86 | 57 | 2 | 35.51 | — |

Prior playback CPU means were 1064, 1047 and 1121 µs respectively.
Both-motor worst frame rose from 23.90 ms. Positions and background work
vary between runs. Both scripted 100 Hz contact pairs retained Deck 2
after Deck 1 release at 2, 4 and 7 Hz. Guide opened with live controls
off. Guide, Settings and Files closed back to the original view, motor
states and mix. Zero output xruns, recoveries and clips through cleanup.
Protocol checks cannot establish feel, listening quality or input supply.

Uninstalled FILE preparation changes passed 948 host tests. The manual
rebuilt with 39 pages and 20 illustrations. Independent macOS and Debian
12 ARM64 file-engine checks compared every valid output byte against the
streaming encoder for 124 through 1,025 stereo input frames, checked an
output canary, NaN and overflow. The ARM64 builder also passed scratch
boundary, queue and routing checks. The bundled decoder passed six input
rates, WAV, AIFF, FLAC, CBR, VBR and untagged MP3, seek, cancellation
and mutation checks. Added packet duration and repeated trim cases, plus
short repeat reads across every phase including mutation of returned arrays.

Isolated CPU comparisons, synthetic inputs only, no instrument timing.
Four interleaved ARM64 builder runs for a five-second window plus 123
frames measured 38.57–38.82 ms before and 22.36–22.40 ms after, byte
identical. On the host, parsing 12,001 compact packet lines from memory
took 8.76–9.06 vs 1.67–1.79 ms across four pairs. An isolated ARM64
builder loop of 4,800 frames at offset 1,600 repeated into 240,123 frames
took 702 vs 62 µs median over 60 iterations. Allocation behavior varies
with length. No end-to-end load time or BPM speedup inferred. Kept the
ordinary decoder input array after anonymous mapping increased allocation
and read CPU cost.

## Preserve PHONO tails while reducing silent work

2026-12-24, ARM64 macOS host. 946 Python tests, manual regeneration and the
accurate, phono, phono_phase, pickup_transition, source_transition and
scratch_quality C suites passed. The added test compares 145,000 frames
per wet value (0, 0.5, 1) with forced full processing. It checks both
channels, both cursors, brief interruptions, decay, silence, tiny input
and restart. The pickup switch fixture separately compares paired and
independent interpolation, still within one PCM LSB.

A standalone comparison with the preceding accurate_process implementation
on ARM64 macOS and the Debian 12 ARM64 builder found zero peak sample
difference over 200,000 stereo frames each for II and III, including
147,999 consecutive zero inputs and a restart. In the builder, four
alternating 131,072-frame runs measured about 669 to 655 ns per active
stereo frame for II, 871 to 826 for III. With zero input from rest the
same circuit fell from 669 and 758 ns respectively to about 7 ns per frame.
These isolated filter costs exclude the engine, audio I/O and instrument
scheduling. Physical playback and listening remain separate checks.

## Reduce per-frame tempo and touch work

2026-12-24, ARM64 macOS host. 946 tests passed. Compared contact centers with
the separate contact API and noise bounds with independent inverse mapping
on randomized geometries. Manual tempo checks cover opening at a changed
pitch, replacing a file at the same path and per-deck invalidation. The
synthetic two-deck matrix retained the prior command digest over 29,088
drag calls. In 17 batches of 1,000 encoded moves, median thread time per
move fell from 24.51 to 21.57 µs. Over 70,000 automatic display updates,
dummy file reads fell from 140,000 to zero. Regenerated the manual
provenance and verified 39 pages with unchanged illustration pixels.
No hardware result inferred.

## Physical vinyl sweep and faster file feedback

2026-12-24, ARM64 macOS host. The installed build used the verified source archive
3748cd5 and the pinned Debian 12 ARM64 environment with checked cached tempo
artifacts and decoder dependencies as described above. All 939 tests and
the native build checks passed, including 456 software SDL vinyl cases.
Bundle verification, byte-identical repack and reinstall audit passed.
Runtime `c7cc309089a6a933622d0229831302d2385c98f35b499bb8f87fcdd2b3535a45`
retained identical audio binaries. Installed through controlled shutdown and
launcher reopen on the physical GR-2. All 512 files verified. Hashes of
16 protected files and launcher metadata matched at the update boundary.

Physical GR-2, FULL combined view, VERTICAL LEFT, two FILE decks, PHONO III,
72-frame period, 288-frame output buffer. Same protocol and saved settings
as the preceding runs with different track positions. Cumulative frame
counts divided by status time. Maxima use sampled rolling windows.

| SILVER workload | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Worst sampled ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial file work | 60.18 | 3534 | 58.72 | 200 | 3 | 36.22 |
| One motor settled | 90.08 | 5399 | 59.93 | 18 | 0 | 26.34 |
| Both motors | 45.06 | 2701 | 59.94 | 16 | 0 | 23.90 |
| Dual scratch 1 | 24.19 | 1420 | 58.70 | 70 | 4 | 40.87 |
| Dual scratch 2 | 24.11 | 1412 | 58.57 | 67 | 2 | 38.28 |

The two scratch runs retained separate releases at 2, 4 and 7 Hz with
100 scripted movement reports per second per deck. The prior pair had
235 frames over 20 ms compared with 137 here. The comparison cannot
isolate the effects of individual changes. A second sequence turned both
motors on and used the existing palette quick edit. Sampled after the
switch and outside screenshot work. The intervals total 7,565 frames in
127.22 s, 59.46 FPS, 182 over 20 ms and one over 33⅓ ms. These are short
samples, insufficient to rank themes or certify sustained frame pacing.

| Scheme | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| SILVER | 6.022 | 356 | 59.114 | 11 | 0 |
| CLUB | 7.007 | 419 | 59.799 | 3 | 0 |
| CLASSIC | 7.006 | 417 | 59.519 | 6 | 0 |
| EMBER | 6.022 | 355 | 58.947 | 11 | 0 |
| ARCTIC | 6.022 | 360 | 59.777 | 6 | 0 |
| PLUM | 6.022 | 358 | 59.445 | 7 | 0 |
| SIGNAL | 7.007 | 419 | 59.8 | 5 | 0 |
| DESERT | 7.007 | 417 | 59.515 | 8 | 0 |
| PAPER | 6.022 | 358 | 59.445 | 11 | 0 |
| NOIR | 7.007 | 419 | 59.8 | 7 | 0 |
| DUB | 7.006 | 417 | 59.519 | 7 | 0 |
| BAUHAUS | 7.007 | 416 | 59.373 | 10 | 0 |
| RISOGRAPH | 7.007 | 420 | 59.942 | 3 | 0 |
| ORBITAL | 7.007 | 413 | 58.944 | 20 | 0 |
| INDUSTRIAL | 7.006 | 416 | 59.378 | 14 | 0 |
| ARCADE | 6.022 | 357 | 59.283 | 14 | 1 |
| SUGAR | 7.009 | 417 | 59.494 | 11 | 0 |
| 8BIT | 7.007 | 417 | 59.516 | 10 | 0 |
| TECHNO | 7.007 | 414 | 59.086 | 18 | 0 |

Output counters stayed at zero xruns, recoveries and clipped samples.
Checked actual ORBITAL blue/purple and TECHNO black vinyl in GR-2 captures.
Restored SILVER, Deck 2 focus, original mix and Deck 1 running alone.
Guide opened with live controls off. Settings and Files cycled correctly.
Removed test staging and captures. No manual touch, LIVE capture or audible
quality conclusions.

Subsequent host-only work passed 944 tests. A software SDL comparison
with prepared art matched direct and cached Settings pixels across 19
schemes, with and without black vinyl. A synthetic browser benchmark
using 32,768 selected paths measured 139 to 11 µs per snapshot (median
of seven 80-call batches). In a two-track cached BPM fixture each switch
was deliberately 25 ms after publication, near the worst polling phase.
Across ten switches the median wait for worker publication fell from
475 ms to 0.14 ms. This excludes decoder, display and device latency.
Tests check that browser selection alone never wakes analysis, stale
results are rejected, cache misses clear the former reading and FILE
events add no LIVE votes. The added native pipeline cache assertions are
pending the next grouped ARM64 build.

## Studio vinyl across all decks and leaner scratch feedback

2026-12-24, ARM64 macOS host. 939 tests passed for the combined revision.
Regenerated manual screens, unchanged figure pixels, validated the PDF
and checked 19 distinct 1024 × 600 gallery renders. SILVER matched the chosen
study byte for byte. Inspected TECHNO and ORBITAL. Chromium motion and
comparison checks passed. Fixed light phase in cached TECHNO previews.
A synthetic comparison over all three sizes, two decks, three zooms, lock,
guard, compensation and one or two fingers per deck produced identical
controller command digests across 29,088 drag calls.

Isolated Python checks on the physical GR-2 used synthetic events and stub
audio or drawing. Across 9,000 move reports the earlier and updated paths
took 398 and 331 µs of thread CPU per move. Tracked objects grew by 32,829
and 21 respectively. Collections during these runs numbered 48 and zero.
Both paths delivered 4,500 drag calls per deck and retained the latest
4,096 session events. In an alternating ten-run test with 500 moving
positions per run, guide preparation including point conversion took
238 and 133 µs median per guide. No SDL submission was timed. These are
isolated observations, not end-to-end frame or touch latency results.

The following results cover intermediate source 769ebb5 only. Pinned Debian
12 ARM64 build from verified source, same checked tempo and decoder cache
procedure as e4414d5, 937 tests and native validation including 456 SDL
vinyl checks. Repack and reinstall audit passed. Bundle
`6b6c3c981bde8c8807c852a00c1393f77163d6d67be0052b0b92766633a4976e`
changed only three display modules, studio pixels, asset manifest and build
provenance. Audio binaries matched. Controlled launcher update verified
all 512 files, unchanged hashes for 16 protected files and launcher metadata.
The physical capture showed studio lighting on both SILVER records.
Temporary captures and staging files were removed from the device.

Same physical SILVER FULL combined FILE setup as e4414d5, differing track
positions. Frame and audio counters were sampled outside screenshot work.
Both scratch sequences used the same protocol arcs as the earlier trial.

| Activity | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Worst sampled ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| e4414d5 scratch repeat 1 | 24.14 | 1367 | 56.63 | 143 | 10 | 94.17 |
| e4414d5 scratch repeat 2 | 24.17 | 1381 | 57.13 | 124 | 8 | 41.57 |
| 769ebb5 early file work | 60.14 | 3535 | 58.78 | 196 | 2 | 37.50 |
| 769ebb5 settled | 91.14 | 5463 | 59.94 | 28 | 0 | 23.50 |
| 769ebb5 both playing | 45.04 | 2699 | 59.92 | 16 | 0 | 24.67 |
| 769ebb5 scratch 1 | 24.12 | 1386 | 57.46 | 118 | 5 | 68.98 |
| 769ebb5 scratch 2 | 24.12 | 1389 | 57.58 | 117 | 3 | 35.04 |

The first four rolling maxima included a 72.62 ms frame before the early
interval. The cumulative long-frame count was unchanged during those
samples. Zero output xruns and recoveries in the listed runs. Each separate
contact released independently. A temporary input affinity experiment on
the previous build gave 56.51 FPS versus 56.63 with unrestricted affinity.
Restored the original CPU mask and left scheduling unchanged. No listening
or manual touch evaluation.

## Studio reflection in performance view

2026-12-24, ARM64 macOS host. 937 tests passed. All five pre-existing compressed
atlases compared byte for byte with the previous build. Both SILVER mix
frames matched the original A/B study PNGs exactly. Chromium exercised
independent rotation, light pause, angle extremes, accelerated preview,
finish switch and return. The previous 511-file runtime still verified.
Regenerated manual screens and checked the 39-page PDF with 20 illustrations.
No new physical results in this step.

## Physical playback and studio light study

2026-12-24, ARM64 macOS host. The pinned Debian 12 ARM64 builder compiled
source e4414d5 from its verified archive. The incremental build reused
the verified source-built tempo worker, library and model from a5742ce04cd3
after checking the corresponding source inputs, compiler and snapshot.
It reused the decoder build cache, regenerated display assets and ran the
required checks, including 936 Python tests and the native suite. Bundle
verification, repeatable packaging and the local reinstall audit passed.

Physical GR-2 installation replaced 4605cdde2371 with
`4869b88da7e1cfe7c3f6ef8e11b124209871a6acfb0da25151ab60977a69b5b1`.
All 511 installed members verified. Hashes of 16 protected files and the
launcher metadata matched across installation after controlled shutdown.
The launcher reopened both FILE decks with Deck 2 focused and the original
motor states. A device capture verified badge clearance beside BPM.
Temporary staging files and captures were removed.

Physical measurements used SILVER, FULL, combined view, VERTICAL LEFT,
about 33% opacity, two PHONO III decks, 288-frame output buffer and
72-frame period. FPS uses cumulative frame deltas divided by elapsed
status time. The same saved setup played different portions of the files.
Deck 1 was running and Deck 2 stopped outside the dual playback runs.

| Build and activity | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms | Worst sampled ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior, one motor | 90.12 | 5390 | 59.81 | 32 | 1 | 37.57 |
| Updated, early file work | 60.14 | 3543 | 58.91 | 176 | 2 | 35.52 |
| Updated, one motor settled | 90.08 | 5399 | 59.93 | 17 | 0 | 25.07 |
| Prior, two motors | 46.04 | 2744 | 59.60 | 55 | 0 | 30.53 |
| Updated, two motors | 45.04 | 2698 | 59.90 | 18 | 0 | 25.46 |
| Prior, scripted scratching | 24.16 | 1343 | 55.60 | 194 | 7 | 41.62 |
| Updated, scripted scratching | 24.21 | 1402 | 57.92 | 88 | 6 | 59.82 |

Every listed interval had zero output xruns and recoveries. Mean audio CPU
time per block for one motor fell from 1111 to 1046 µs, and for two from
1234 to 1133 µs. Excluded an earlier dual run with a screenshot stall and
a repeat interrupted by a contact or state change. The early interval began
after startup and includes background work. Maxima come from rolling windows.
These short comparisons establish neither constant 60 Hz nor sound quality.

Protocol-driven contacts on the physical application traced simultaneous
2, 4 and 7 Hz arcs at 100 reports/s per deck. Each stage released Deck 1
while Deck 2 stayed held. No output clips or stuck contacts were observed.
The updated worst frame recorded 43.46 ms in scope drawing, 0.94 ms in
waveform extraction and 5.64 ms in artwork. The trace measures elapsed
time and cannot distinguish scheduling from a graphics stall. Shift+MIX
opened the guide with live controls off. Settings and Files opened and
closed, preserving transport and mix. No hand-operated or listening results
are implied. Capture streams supplied no input during these FILE checks.

Separately reviewed paired software renders, including the larger SILVER
record. Headless Chromium exercised the close-up, motion, independent
record and light pause, finish switch and return to the comparison. The
study uses a single 512 × 512 reflection texture. It was absent from all
physical measurements above.

## Shared long-track BPM analysis

2026-12-24, ARM64 macOS host. Against 6668e8c. In the two-deck mock decoder fixture with
opposite repeat settings, a 180-second track took 23 eight-second-or-shorter
reads instead of 46. At 16 seconds reads fell from four to two. At one
frame under 16 seconds both distinct inputs still took four reads.
Mock readings stayed 120 and 126 BPM at zero and +5% pitch. Tests include
repeat changes during reads and reuse of previous long-loop cache rows.
All 936 Python tests passed and the PDF passed 20-figure checks. No change
to DSP, voting thresholds or short-loop padding. Physical timing and
representative music accuracy remain unmeasured.

## Scratch timing boundaries

2026-12-24, ARM64 macOS host. Against 4fe67ef. Replayed a 7 Hz synthetic gesture at
5 ms intervals with seven source clock offsets from 10 to 10 million
seconds. Maximum spread in fitted speed fell from 0.180014× to 0.00000118×.
All offsets retained a signed 6 ms reverse release and a guarded 2× reverse
stroke. The 5.999 ms and just-over-limit controls still stop or reject the
unsupported terminal interval. No changes to the measured displacement,
nominal thresholds or audio queue.

All 933 Python tests passed. The native release harness passed 76 cases
with exact momentum handoff and worst PCM RMS error 0.000008607 against
the engine position/gain reference. All three motion quality comparisons
passed. Manual capture and PDF checks passed. These synthetic checks do
not measure touch precision, latency or perceived realism.

## Playlist buffer retirement

2026-12-24, ARM64 macOS host. Against 86cb8ff. Pausing disposal after replacement left
both playlist locks available and a matching new path, mode and native epoch
visible. A rejected exchange retained the old and prepared buffers. After
success the retired window survived another render and could be freed safely.
Routing passed ASan/UBSan. Native FILE routing, clear, queue, engine and
source-transition fixtures passed. File pipeline, replacement, queue,
prefetch, publication and dual session checks passed using local FFmpeg,
the host sleep adapter and direct session allocation without ALSA.
Manual recapture and 20-figure PDF checks passed.

In 20 alternating pairs at cc -O2 with touched 256 MiB windows, the median
native adoption call took 1.58 µs including disposal and 1.33 µs returning
the old window. Including later disposal the latter took 1.65 µs. This
isolates allocator delays from metadata readers. Total work and instrument
performance improvements are unproven.

## First playback walkthrough

2026-12-24, ARM64 macOS host. Reviewed the first playback page and playlist layout.
The rebuilt 39-page PDF contains 20 captured figures, with captions,
pixel identity, bounds and navigation checked. The file replacement
fixture passed with local FFmpeg, a host sleep adapter and synthetic WAVs.
It checks both motor states, including changes while waiting for release.
Physical controls and listening remain untested.

## Settled crossfader gains

2026-12-24, ARM64 macOS host. Against 89f5447, cc -O2, five paired
4,000-block runs of the two-deck USB cue benchmark with cue disabled,
100 warm-up blocks and 128 frames per block. Median of mean CPU times
in microseconds at 35% travel, plus a sweep changing curve, lag and
position every five blocks.

| Curve | Before | After | Before p95 | After p95 |
| --- | ---: | ---: | ---: | ---: |
| Blend | 52.60 | 51.82 | 53.00 | 52.21 |
| Sharp | 53.28 | 51.93 | 53.63 | 52.33 |
| Equal power | 54.52 | 51.82 | 54.92 | 52.21 |
| Linear | 52.71 | 51.80 | 53.08 | 52.17 |
| Sweep | 53.49 | 52.02 | 55.25 | 52.58 |

Separate cue-enabled comparisons matched every main and cue sample and
block-end gain over 5 × 2,100 blocks. Crossfader, mixer, session core,
EQ session, HF session and engine fixtures passed. Crossfader also passed
ASan/UBSan and one-frame versus variable block comparisons. The session
pipeline passed with local FFmpeg, software SDL, a direct allocation shim
in place of ALSA loading, host sleep adapter and canonical temporary path.
The manual recapture changed no figure pixels. No device I/O, physical
timing, FPS or subjective cut response tested.

## Operator prompts

2026-12-24, ARM64 macOS host. All 931 Python tests passed, including
the prompt length and actions for deferred mode changes, track choices,
input selection, Menu hold and tempo, plus all three popup durations.
Inspected the recaptured MIX example with FILE active and requested on both
decks. The 39-page manual passed figure and navigation checks. No physical
control or display validation.

## Combined overlay layout

2026-12-24, ARM64 macOS host against 921e952. Across 19 palettes, six
monitor layouts, four lower-bar combinations, two focus choices and two
decks, the initial fitted MIX layout showed 880 BPM/badge, 296 bank/badge
and 144 bank/FWD intersections. The revised 1,824 cases showed none.
These tests cover the automatic fit, not arbitrary pan or zoom. Touch
tests verified focus on badge release without opening Tap Tempo.
Screenshot inspection covered SILVER with both decks and both legends.
The regenerated 39-page manual has 19 verified illustrations.

The first suite run compared the utility legend's 50% opacity text
against its 100% text. Updated the blending test to hold the displayed
value constant when computing the reference and separately assert that
the value changes. All 928 tests passed, including cache hits, failures
and fading. Median host time for constructing static legend rows in
five 20,000-call runs fell from 7.09 to 1.49 µs for EQ and stayed near
1.79 µs for utility. No measured instrument timing or touch results.

## Background capture export

2026-12-24, ARM64 macOS host against d4e62e0. Twenty synthetic 30-second
stereo exports to local temporary storage took a median 0.074 ms to
dispatch from the session action and 3.32 ms to finish including dispatch.
Maxima were 0.23 and 8.92 ms. The resulting 1,440,000 frames matched the
original raw snapshot byte for byte. The isolated native copy took median
2.13 ms before and 1.32 ms after across 20 iterations. These figures
exclude panel transport and do not predict instrument storage latency.

The engine test passed with strict warnings and under address and undefined
behavior sanitizers, including a split ring copy, stale and future endpoints,
and capture after the export request. The PHONO test passed. All 925
Python tests passed, including stalled writes, independent deck ownership,
duplicate suppression, retry, shutdown ordering and preservation of an
existing WAV on replacement failure. The 22 guide checks passed again
after the last wording edit. The manual retained 39 pages and 18 verified
examples. Closing waits for pending writers, so stalled storage can delay
exit. No physical input or playback test.

## Illustrated workflows

2026-12-24. Application bf7bc06, 39-page PDF SHA-256
`e697fb4acc7263e4f747c97e8e3738e27fa0235b32dda0549c355e66c4c872b9`.
Rendered example screens with SDL software drawing and synthetic state.
Exercised artwork preparation from project sources. An initial capture
comparison exposed moving reflections. Fixing the example time produced
identical screen manifests and PDFs on two successive builds with prepared
artwork. All 18 illustrations matched the source pixels and had their
captions on the same page. Text bounds, 45 bookmarks and 66 contents
links passed. Reviewed task pages on contact sheets and checked individual
figures and dense pages at larger scale. All 24 appendix page bodies
matched the previously reviewed rendering. Navigation and visual checks
do not establish physical display, touch or playback behavior.

## Peak guard deadlines

2026-12-24, ARM64 macOS host against ce36e24. At cc -O2, five paired
runs of 1,048,576 stereo frames each gave these median CPU costs in
nanoseconds per frame for the 64-frame lookahead guard alone.

| Input | Full scan when active | Pending deadlines |
| --- | --- | --- |
| Below threshold | 9.25 | 9.24 |
| Isolated peak every 137 frames | 41.43 | 9.91 |
| Uniform 0 to 1.05 | 74.82 | 12.82 |
| Uniform 0 to 1.8 | 76.97 | 39.02 |
| Constant 1.4 | 77.11 | 70.07 |
| Uniform 1 to 2 | 77.00 | 70.06 |

Output sums matched across all runs. The independent full-window test
compared each gain and both outputs exactly across delays 1 through 64,
including dense overload, wrap, silence and adjacent floating-point
values around the threshold. It also passed address and undefined behavior
sanitizers. Native peak guard, HF limiter, session HF, stem, session core,
USB cue and mixer tests passed with strict warnings. All 922 Python tests
passed with the prepared release artwork. These measurements do not
establish physical headroom, sound quality or underrun rates.

## Cue queue isolation

2026-12-24, ARM64 macOS host against 232ddba. The USB cue fixture passed
with strict warnings and again with address and undefined behavior
sanitizers. Tests include rejection of previous queue generations on
both sides of the ring, bus/gain edits, ring wrap, main PCM equality,
finite FIFO startup, short writes, stalls and simulated disconnects.
Eight clock-drift summaries matched the previous output. The host used
a test-only absolute-sleep adapter. Compiled the explicit PCM diagnostic
without running it. Session core, I/O and recovery tests passed. The
first I/O test expected Linux's zero priority on macOS, where the parent
uses 31. The macOS test now checks inherited priority. Linux expectations
are unchanged. Linux suspend and real ALSA cases were unavailable.

Three paired 4,000-block synthetic runs gave median mean CPU times per
128-frame block of 52.92 to 53.58 µs with cue off, 54.84 to 55.25 µs
with cue mixing, and 58.45 to 58.51 µs including resampling. One new run
reached 68.59 µs with resampling. No CPU improvement established. The
change targets lock contention and stale queue state. A write already
submitted to a device cannot be recalled. No physical listening or
underrun measurements.

## Scrolling waveform locks

2026-12-24, ARM64 macOS host against 1906569. At cc -O2, three paired
runs timed the region immediately after locking to immediately before
unlocking using the raw uptime clock. Median of the per-run means over
80,000 calls, repeating 35 positions starting at frame 195000, with a
131072-frame ring and 262144 frames written, in nanoseconds

| Window frames | Columns | Step | Before | After |
| --- | --- | --- | --- | --- |
| 512 | 496 | +0.25 | 375 | 232 |
| 8192 | 1024 | +800.25 | 1015 | 775 |
| 48000 | 481 | −800.125 | 367 | 224 |
| 65536 | 496 | +1200 | 378 | 233 |

These are warm synthetic workloads with no concurrent writer. An independent
50,000-window sweep matched integer window bounds and all peaks byte for
byte. Native grid checks passed with strict warnings and with address and
undefined behavior sanitizers, including clipped bins revisited after
capture advances and cache slot reuse. The native waveform test and 60 SDL
software translation cases passed (maximum channel difference one).
Accelerated pixels, physical frame times and output underruns remain untested.

## Tempo worker comparison

2026-12-24, ARM64 macOS host against d8f46d5. All 922 Python tests
passed with the prepared release artwork. Coverage includes native
analysis, wrapped model snapshots, two decks sharing one track during
blocked cache I/O, cancellation, pitch-adjusted cross-deck routing and
exact stereo order for a seven-frame loop expanded to 16 seconds in
at most 66 pushes.

With cc -O2, three paired runs measured CPU time per 16-second stereo
window across deterministic noise, opposite polarity, very quiet input
and silence, with whitening on and off. Median feature extraction fell
from 143.43 to 75.54 ms. Search stayed near 2.97 ms. Feature buffers,
summary values and candidate rows matched byte for byte. The FFT plan
uses 36,848 extra bytes per analyzer. This benchmark excludes decoding
and model inference.

Ten runs per version with both decks on the same mock 480-frame file
measured the interval from immediately after counter creation until both
values appeared, polling at 0.5 ms. Median publication time fell from
505.2 to 6.3 ms. This isolates worker scheduling with a trivial estimator.
It does not measure rendered latency, accuracy on music or physical audio
performance.

## Task-oriented manual

2026-12-24. Reviewed the PDF for application 5608cf9, SHA-256
`3037f0d58d2ed82f691dfbb497f4a84e49b63536629865312d62ffe0c16cfbec`.
Reviewed all 39 rendered pages on contact sheets, with separate checks
of the source-rendered settings screens and dense global categories table.
The builder verified source and screen hashes, text bounds, searchable text,
45 bookmark headings and 66 contents destinations. Rebuilding reproduced
the PDF hash. Software-rendered examples use synthetic data. No physical
walkthrough, sound or latency validation.

## Pickup, monitor and scratch follow-up

2026-12-24, ARM64 macOS host. Baseline 99d3704. All 917 Python tests
passed with the prepared release artwork. Fifteen native checks passed
for the monitor grid, waveforms, pickups, phase alignment, transitions,
session, recovery, scratch trajectories and file boundaries. No instrument
was available.

The session benchmark now accepts --phono-ii and --phono-iii. With cc -O2,
three 360-block runs per revision and pickup matched all seven rate-pair
PCM checksums. Median block CPU means at +1×/+1× went from 237.3 to
193.2 µs for II and 274.6 to 218.2 µs for III. At +63.83×/−63.83×
III went from 761.5 to 706.7 µs. A standalone III run matched 240,000
stereo double outputs byte for byte with cc -O3. These are compute checks.

The grid passed 704 native cases. A software SDL scrolling check failed
on both the previous renderer and the initial merged geometry. Snapping
shared quad endpoints only for software SDL passed the 60-case comparison
with maximum stable-channel error 1 and zero stable pixels exceeding 1.
The accelerated path retains fractional vertices and needs device checks.
Software renders of the FILE headers revealed overlap with tempo and gain
text. Corrected and visually rechecked horizontal, stacked and vertical
examples with synthetic data.

Controller, slow, observer, short-stroke and multi-contact fixtures passed.
At 0.25 zoom with tracking, ±0.005× steady speed RMS error fell from
25.24% / 25.03% to 19.69% / 19.45% with no idle samples. At +0.01×
it fell from 22.69% to 16.97%. In 80 varying-speed cases the largest
relative RMS increase was 1.08% at 0.025× and 0.25 Hz. The longer
correction scale can trade responsiveness for steadiness. Physical scratch
feel, end-to-end delay, frame tails and audio stability remain open.

## Dual-deck pacing and slow scratching

2026-12-24, ARM64 macOS host, baseline ed331b5. No instrument or audio
device was used. The full Python suite passed 915 tests with prepared
release theme artwork. Fifteen native checks passed, covering peak guard,
sparse scratch, hand observer, mixer, session core, stem rendering, scratch
stream, monotonicity, release trajectory, delivery, session recovery,
HF limiter session, cue recall, scratch prediction and file scratch boundaries.
The suspend API was unavailable on this host.

* The new guard matched an independent full scan exactly for both channels
  and gain over 4,096 frames at each lookahead from 1 through 64. Three
  runs per revision of session_benchmark (cc -O3, DIGITAL, 1,000 blocks
  per case) matched PCM checksums across all seven speed pairs. Median
  mean CPU time per 128-frame block at +1×/+1× went from 26.2 to 21.7 µs.
  At +63.83×/−63.83× it went from 315.5 to 309.7 µs.
* The five-point Motion.fit microbenchmark went from 3.53 to 0.88 µs
  per call (best of five 50,000-call runs, 8 ms spacing, linear travel,
  minimum three samples, curvature prior 0.001). This isolates the solver.
* Controller, slow, observer, short-stroke and multitouch audio fixtures
  passed. The 32 multitouch comparisons had zero PCM LSB difference.
  In slow_audio at 0.25 zoom with tracking, relative speed RMS error
  dropped from 47.20% to 25.24% forward and 44.06% to 25.03% reverse
  at 0.005×, with zero idle fraction. Six of 80 varying-speed cases
  increased in speed RMS error by more than 0.000001×, all at 0.025×,
  by under 1% relative. Longer correction can lag acceleration. The
  separate record/fader coordination gap remains open.
* Frame diagnostics now include deck1_ms and deck2_ms within artwork
  work. input_dispatch_ms sums elapsed times of input batches completed
  between samples, including lock wait. It overlaps rendering and must
  not be added to drawing time. Tests cover synthetic oversleep, cache
  invalidation and a 99-message fragmented stream. No measured display
  rate, physical latency, scratch fidelity or xrun claims follow.

## Full-width performance update

The native source-interval queue is exercised with 12 ms source samples and alternating ±4 ms delivery jitter. It retains the final measured anchor, lands stationary without a hard terminal tangent cut, and preserves signed release. The tested maximum single-sample speed step is 0.007253 nominal-speed units. Separate checks cover live-limit reserve waiting without a play-head jump, output-scope chronology under partial writes, one-sample peak retention at maximum zoom, and independent onset-feature clocks.

The 36 Python checks include scope pinch/handoff, time/amplitude zoom, fader cut pickup and continued operation during record touch, Settings toggle/control wiring, radial/tangential geometry, both vertical contact sides, silence/noise rejection and synthetic BPM pulses. Native resampler/mechanics/continuous-history checks also pass. Isolated Hermite error comparisons above concern the segment renderer, not a complete measurement of the newer queued path.

A native synthetic PCM test drives the actual capture and delivered-output feature paths: a 90 BPM source is estimated at approximately 89.94 BPM, and playback at 45 RPM is estimated independently at approximately 121.64 BPM (expected 121.5). These are deterministic software checks, not physical music-detection acceptance.

The update was installed and opened on the physical GR-2. Both capture and output continued, status reported no errors or xruns during sampled operation, and the physical screenshot showed the full-width record and separate signal scopes. The owner then reported that crackle was improved. The sampled diagnostic no longer showed the earlier multi-unit within-stroke terminal speed cuts; touch-down stops remain intentional. This does not establish post-DAC fidelity, end-to-end latency, all gestures, reference Technics equivalence, or final listening acceptance. New Settings, clock-position choices and scope gestures still require complete physical acceptance.

## Centered scrolling waveform update

The owner clarified that the vinyl panel should scroll the recorded source under a centred playhead instead of drawing the outgoing scratch waveform. The live panel centres the capture head; each panel has a fixed marker, horizontal time ruler and a translucent trail. Future and overwritten material are not fabricated. Source snapshots are copied under a short audio-state lock and peak reduction runs outside it.

Native regression checks cover exact source translation under signed head movement, stationary hold, independent capture position, ring wrap, unavailable history/future, fractional zoom and invalid window rejection. The native waveform test also passes AddressSanitizer and UndefinedBehaviorSanitizer on the development host; this is a software memory check, not physical gesture or fidelity acceptance. All 36 Python tests and the native build checks remain required.

The centred-waveform update was then installed on the physical GR-2. Its captured screen showed both centre markers, time rulers, translucent trails, a shaded unrecorded half of the live view and a recorded waveform around the vinyl head with a numeric live offset. Sampled runtime status continued to report capture/playback with no errors or xruns. This verifies installation, rendering and sampled runtime state; it does not independently establish complete physical gesture acceptance or measured audio fidelity.
