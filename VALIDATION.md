# Validation status

This is a chronological evidence log, not the current task-status document.
For reconciled completion/acceptance status and the last verified installation,
read [ROADMAP.md](ROADMAP.md). Earlier statements such as pending installation,
then-current controls, active testing and unverified alignment describe their
checkpoint only; later entries may supersede them. In particular, use the
CPU-placement correction when interpreting older compute tables. No new runtime
or physical tests were performed for the 2026-12-13 documentation consolidation.

Development checkpoint, not a physical acceptance or fidelity claim.

Source checks cover independent five-contact ownership, cancellation/input-loss reset, reserved transport chords, encoder direction/fine arithmetic, and fader pickup with slow movement. Motion tests exercise forward/backward releases, acceleration, angular wrap, stale-motion rejection and bounded jitter. Native engine checks verify the implemented motor ramp, nominal pitch/RPM arithmetic, stationary hold, exact reverse scratch displacement, release-direction continuity, brake convergence and ring overwrite boundaries. These prove software invariants only; they do not prove equivalence to a Technics deck or instrument behavior.

Physical acceptance is in progress on the owner-authorized physical session: display fit/touch alignment, five simultaneous gestures and handoff, audio input/output and long-run stability, measured latency, release momentum and motor feel, both encoder directions/fine mode, fader pickup/endpoints, shared volume, dialogs, saved capture persistence, return and reopening. The observations below are the current physical evidence; they do not establish full acceptance.

Continuous-history checks cover total-memory tier selection without querying free pages, capture advancing during stationary hold, signed scratch release without resetting the capture head, chronological snapshot export across ring wrap, explicit oldest/live limits, and cue placement without clearing recorded audio. These are deterministic software checks, not audio timing or physical acceptance measurements.

Resampler checks retain the synthetic passband tone and reject the specific synthetic out-of-band tones by more than 50 dB at signed rates 2, 4, 8, 16, 32 and 64. They also check stereo independence, the cyclic storage seam, and retained-history bounds using invalid cells outside the readable range. These checks do not establish whole-band frequency response, runtime deadlines or physical audio quality. Source-time ramp checks preserve the same read-head displacement at 10 and 20 ms intervals; spindle-crossing checks prevent artificial jumps and release flings. Artwork caching and label rotation require visual review and physical touch alignment remains unverified.

Physical session started 2026-12-12 with source commit 4bc5860 and locally built runtime identity dc3d7d093ddde05209b800f36af85ea2a06b95625534b98e0fc76b732a66c826. Installation verified the bundle and preserved the app ID and existing data paths. Cutglass opened through the launcher after its readiness announcement. The physical display reports 1024×600, and an on-device screenshot shows the complete panel and scope. This establishes rendered fit, not finger alignment.

The physical unit reported 8,189,259,776 bytes of total memory; the app selected 5,040 seconds of history and a 1,935,360,000-byte ring. Analog capture and playback PCM streams were RUNNING. At a sampled 45.4 seconds of captured input, the app reported no audio errors or xruns, and one real touch contact with negative scratch velocity while the capture counter continued advancing. This is a limited observation of ongoing capture and a single scratch gesture, not a long-run stability, audio quality or latency measurement. Owner assessment of scratch feel, touch alignment and the remaining physical controls is pending.

The owner described the first physical scratch prototype as feeling “alright”, while later reporting that scratch audio lacked fidelity. This is qualitative feedback, not a match to a reference turntable. A physical concurrent-input probe subsequently showed both analog and USB capture hardware pointers advancing while USB was streaming; the analog stream remained running after the USB probe closed. This establishes simultaneous capture feasibility only, not two-deck DSP/mixing acceptance.

The new source-time cubic path is compared with the former constant-speed segments on a synthetic 1 kHz source and 4 Hz scratch, including the production motion estimator and an 800×480 coordinate-quantization test lattice mapped into physical-size geometry. The modeled quantized case reduced RMS error from 0.4541 to 0.2775; the continuous-coordinate case reduced it from 0.4055 to 0.07185. These are narrow synthetic comparisons, not measured physical sound quality or a claim of reference-deck equivalence. Geometry checks verify physical arc/radius scaling, unequal pixel spacing, RIAA diameters, full-width top-card hit regions and contact cancellation across view changes. Physical ruler calibration and listening acceptance of this update are pending.

The owner confirmed that the physical calibration bars measure the displayed 50 mm horizontally and 20 mm vertically. The same feedback rejected the scratch audio as poor, requested a vertical vinyl layout, and subsequently reported crackle without a reliable volume correlation. Physical sound quality therefore remains an open failure, not an accepted or completed requirement.

The next source checkpoint adds vertical/horizontal camera orientation and an averaged torque-limited platter/record model. Mechanical unit checks give a 0.7111-second buildup to 99% of 33⅓ RPM and verify torque bounds, signed release, braking, unpowered back-drive, energy dissipation and angular-momentum accounting. They do not prove reference-deck equivalence. A bounded output/motion diagnostic tap is included to investigate the physical crackle with actual data rather than extrapolate from synthetic tests.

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
[the delivery probe](SCRATCH_REFERENCE_BENCHMARK.md#late-reports-and-release)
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
controls and direction against the current handlers and [control guide](CONTROLS.md).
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

## Responsiveness and control checkpoint

The owner confirmed that a physical two-finger hold stays engaged after the first finger is released, until the remaining finger lifts. This confirms that specific handoff; it does not establish all five-contact and cancellation cases. The owner subsequently reported scratch sound as still unacceptable, so sound-quality acceptance remains open despite earlier crackle improvement.

Frame instrumentation on the physical instrument reported a 60 Hz display with the OpenGL ES 2 renderer. Before optimization, sampled Overview playback measured approximately 18.4–18.6 fps, 46–47 ms average draw time, around 27–29 ms for Python waveform drawing, and roughly 166 ms 95th-percentile frame intervals. After native waveform geometry/artwork/tempo analysis, batched glyph geometry and removal of the extra presentation delay, sampled Overview, Vinyl and Settings runs measured approximately 59.94 fps. Typical 95th-percentile intervals were about 16.7–16.75 ms; the largest sampled transition interval was about 19.8 ms. Beat counters were enabled and sampled audio xruns remained zero. Views were selected through the application's input protocol on the physical instrument; this is rendering evidence, not proof of manual button identity, end-to-end touch latency or long-run frame stability.

The live input panel now returns to a full recent oscilloscope window without a playhead or ruler, in a distinct blue palette. The vinyl panel retains source-follow scrolling, a fixed centre marker, ruler and offset. A physical screenshot after native rendering confirmed visible text, artwork and both panels.

Additional native checks cover bounded delayed-event recovery, actual read-head/graphic phase agreement at a retained-history edge, and early high-speed fading based on reconstruction support. The native beat estimator agrees with the Python reference on the synthetic capture/output pipeline. The Python suite now has 40 checks, including batched glyph geometry and Shift + Play live-jump routing with press-time Shift retention and recovery-chord suppression. The new combo still requires manual physical acceptance.

## Mixer and trajectory correction checkpoint

The fader is reassigned to live-input/vinyl crossfade, with source recording kept unmixed. Native tests verify both endpoints, the midpoint, gain slew, independent continuous live read position under burst capture, live playback while vinyl is held, and live-jump alignment. In the half-second burst test, live read travel stayed approximately 0.99991146–0.99999752 source frames per rendered frame, without block repetition or head jumps. These checks are software signal-path evidence, pending physical endpoint/routing acceptance.

Monotone trajectory regressions reproduce and correct fit-induced reverse motion in strictly ordered source positions. For a known steady signed stroke, the 1 kHz PCM test has approximately 0.00001074 RMS signal error after startup. A separate short-first-interval regression corrects repeated artificial slowing during steady subsequent movement. A held-gap test checks that old stationary time cannot dilute a new stroke or contaminate release history. These do not establish overall sound quality or end-to-end latency.

The Python suite now has 43 checks, including old CUT-fader preference migration, retained modern mixer values, pickup/endpoints, focused Operator behavior, Shift + Play and source timing. The Operator nudge experiment was withdrawn before deployment; POD retains focused editing.

The owner described the corrected scratch build as improved but still needing work. A physical mixed-playback sample with the fader near 46% and the vinyl under touch reported approximately 59.94 fps, no xruns, and a live read reserve near 20.7 ms. The latter is internal source buffering, not measured input-to-output latency.

The follow-up fader curve now retains both branches at unity at the centre, with native audio checks at 0/25/50/75/100% and separate centre tests for each branch. The on-screen indicator includes A/B assignment, branch percentages, a physical-pickup ghost and a touch edit path. Actual output overload has a CLIP indication. Theme selection adds three palettes; monitors retain their original positions. The Python suite has 45 checks. Status-structure size is checked against the native library before the engine opens. This checkpoint still needs physical rendering, control and listening validation.

The centre-unity/CLUB build was installed on the physical instrument. Its screen showed the full fader rail, A/LIVE and B/VINYL assignment, source-gain percentages, position percentage and the two monitors in their original positions. A sampled full-live run measured approximately 59.98 fps with no xruns. The output clip counter continued increasing at full-live gain, so output overshoot protection is a separate open issue; centre gain must not be silently reduced as a workaround.

## Linked stereo peak protection

The full Debian 12 ARM64 build passes 45 Python checks and the native suite, including a new three-second deterministic linked-stereo stress test, isolated overload, exact 64-frame delay, unity below the ceiling and release recovery. The peak guard also passes host AddressSanitizer/UndefinedBehaviorSanitizer. Existing PCM trajectory checks compensate for the known output delay rather than comparing different times. Both the motion diagnostic and premixer vinyl beat stream are delayed with their matching output frames.

The update was installed on the physical GR-2. An initial full-live sample reported zero post-protection clips, zero xruns and approximately 60 fps; gain reduction was active on source/reconstruction peaks. This contrasts with the preceding physical run’s increasing clip counter. It establishes sampled pre-Master output protection and runtime operation, not post-DAC capture quality, reference-turntable fidelity or listening acceptance.

## Overview physical-distance mapping

The full native ARM64 build passes 49 Python checks and the native suite. New deterministic checks compare integrated angular travel with an independent millimetre polyline-length reference across three record sizes, three contact radii, both directions, multiple clock positions and angle wrap. They check report subdivision consistency, radial holds, scaled release velocity, Settings/Operator selection and safe capture cancellation. The life-size mapping remains unchanged. This establishes implementation consistency with the documented kinematic model; physical equal-distance gesture and listening acceptance remain open.

The distance-mapping build was installed on the physical instrument. Its captured Settings screen shows the saved REAL MM option, both scopes in the requested order and the full fader rail. Sampled steady views measured approximately 59.94 fps with zero xruns. The first uncached life-size artwork transition produced a roughly 130 ms frame; a requested diagnostic screenshot separately caused a roughly 797 ms stall. These are identified rendering/diagnostic costs, not evidence of touch or audio latency. Physical equal-distance gesture comparison remains open.

## First-open and diagnostic rendering costs

Both current camera textures are now prepared before performance input starts, and Settings skips artwork hidden by its opaque panel. Screenshot encoding uses bulk byte-plane copies and atomic replacement instead of per-pixel Python iteration. The full ARM64 build passes 50 Python checks and the native suite; the new screenshot check verifies RGB ordering, complete dimensions and replacement of an existing capture.

On the physical GR-2, the first sampled Overview → Vinyl → Settings → Overview sequence after reopening remained approximately 59.94 fps; the largest sampled transition interval was below 19 ms. The requested diagnostic screenshot separately produced a roughly 75 ms maximum frame interval, compared with about 797 ms before the encoding change. Sampled output clips and audio xruns remained zero. Geometry changes that generate new camera artwork may still incur a preparation cost; this optimization covers the two initial cameras, not every possible calibration/record-size combination. These are rendering measurements, not end-to-end gesture/audio latency.

## Source coordinate fractions

A read-only physical capability query reports touch axes 0–799/0–479 and five kernel slots, separately from prior owner gesture checks. The new optional launcher message field retains unrounded coordinates and source timestamps through queued frames, independent contact releases, cancellation, rotation and clamping. Legacy integer event coordinates remain available. Launcher validation passes 147 checks on the host (13 platform skips) and Debian 12 ARM64 (2 platform skips). Cutglass passes 52 Python checks and the native suite, including malformed-field fallback and actual angle/displacement use. Both integration patches apply in order to the pinned launcher base and reproduce the tested integration sources. The quantified synthetic benefit and its limitations are recorded in SCRATCH_ENGINEERING.md. Physical installation and real-contact receipt still require separate evidence.

The updated app and launcher integration were installed on the physical GR-2; installed integration checksums match the tested source bundle. Saved settings/source were retained and Cutglass reopened on USB. A subsequent sampled run reported approximately 59.94 fps, zero xruns and zero post-protection clips. No real touch contact had yet arrived in that sample, so physical receipt of the new coordinate field and listening/feel acceptance remain open. The patch-chain check also exposed and repaired a malformed new-test-file path in the earlier timestamp patch; reconstructing the pinned source with both patches now reproduces and passes the 147-check launcher suite on the host.

## Wider-band reconstruction and ARM64 cost

The full native build passes 52 Python checks and the native suite. New checks cover 228 signed-rate passband cases through 20 kHz (worst absolute gain error 0.1325 dB, worst fitted-tone residual −89.11 dBr) and 74 out-of-band tone cases (worst output power −89.71 dB relative to the source tone). Scalar-reference comparisons cover interior windows, physical ring wrap and clamped history boundaries on a non-power-of-two ring capacity. The bandwidth/reference checks also pass AddressSanitizer and UndefinedBehaviorSanitizer on the ARM64 development host. These are finite digital signal tests, not post-DAC or listening measurements.

A compute-only benchmark was built natively and run on the physical GR-2 while the existing app continued playback. The final implementation combines a 64-tap base kernel, wider cutoff, contiguous ring spans and ARM64 stereo SIMD. The coefficient allocation is 32,635,968 bytes, compared with 16,339,656 previously. The output block has a 2.667 ms duration.

| Signed speed magnitude | Previous mean ms/block | Updated mean ms/block |
| --- | --- | --- |
| 1.00× | 0.1850–0.1960 | 0.1520–0.1612 |
| 3.83× | 0.4320–0.4339 | 0.3247–0.3279 |
| 11.73× | 1.1872–1.1922 | 0.8346–0.8347 |
| 31.71× | 2.6848–2.6857 | 1.8400–1.8551 |
| 63.83× | 4.8923–4.9457 | 3.3238–3.3611 |

The updated integer 12× case measured about 0.573–0.576 ms/block. The fractional 31.71× sampled maximum was about 2.50 ms; fractional 63.83× still exceeded the block budget, with sampled maxima around 4.00 ms. This identifies an extreme sustained-rate limitation rather than establishing a universal real-time guarantee. This probe opens no ALSA or input devices; it excludes capture/output/sensor latency and actual control-gesture acceptance. Its source and reproduction command are provided in tests/render_benchmark.c and BUILDING.md.

The final build was installed on the physical instrument and reopened with its saved source/settings. A sampled USB/full-live run reported approximately 59.94 fps, zero xruns and zero post-protection clips. No new physical scratch/listening acceptance was obtained; the production quantized-gesture error remains a broader unresolved issue.

## PCM queue measurements and saved buffer control

Physical kernel inspection established a 576-frame / 144-frame-period output buffer under the former 12 ms request. In 40 samples taken 20 ms apart, queued output ranged from 424 to 576 frames, with a median of 488 frames (10.17 ms). USB capture used a 1920-frame buffer and 240-frame periods; one snapshot had only 48 unread frames. This rules out equating the 40 ms capture capacity with a fixed 40 ms capture delay.

The 6 ms output request was accepted by the physical instrument as 288 frames / 72-frame periods. A matched 40-sample kernel-status run observed 192–280 queued output frames, median 244 frames (5.08 ms). The median queue reduction is about 5.08 ms; this is not a measured finger-to-sound improvement. The engine now reports actual PCM geometry, synchronized delay/availability and separate validity flags, sampled by each stream's owner. Its new native regression checks independent capture/output state, failed/optional queries, clearing on shutdown and bounded buffer requests. The query/regression also passes host AddressSanitizer/UndefinedBehaviorSanitizer.

A physical run with the 6 ms request continued USB playback while views were selected through the input protocol and an independent compute-only render stress process ran. Sampled audio xruns and output clips remained zero. Under that added CPU load the rendered rate temporarily ranged about 56–60 fps; steady playback returned to approximately 59.94 fps. This is measured buffering/rendering stability, not manual panel/touch or listening acceptance.

The source exposes saved 6/12/20 ms output choices in Settings, marked REOPEN TO APPLY when pending. Software checks verify deferred application, discrete Operator adjustment including non-preset values, preference validation and retained running-buffer state. The full ARM64 build passes 53 Python checks and the native suite. Physical persistence/reopening and final rendered control inspection are checked separately below.

The final buffer-settings build was installed on the physical instrument. Through its input protocol, selecting 12 ms saved the pending choice while the running PCM retained the 6 ms request. After controlled closing/reopening, actual ALSA geometry changed to 576/144 frames and the requested value to 12000 microseconds. The test then restored 6 ms and reopened, recovering 288/72 frames with the saved USB source and original view. Both reopen checks reported zero xruns. A physical screenshot shows AUDIO BUFFER / 6 MS in Settings without overlapping the existing controls or monitors. This confirms application wiring, persistence, PCM configuration and rendering on the instrument; it is not manual touch/encoder or listening acceptance.

A separate reopening check applied the 20 ms choice on the physical instrument, producing 960-frame buffers with 240-frame periods and zero sampled xruns. The test restored and reopened the 6 ms choice afterward, preserving USB input and the original view. All three exposed choices have therefore been exercised through the application and actual PCM configuration; manual encoder/touch feel and complete end-to-end latency remain unverified.

## Stop-before-lift release inference

A production-estimator regression reproduced retained ±1× release after 40 ms with no new movement. Another produced approximately −0.317× after three explicitly stationary reports following forward travel. The estimator now distinguishes those stops from a fresh release: the last stationary angular report gives zero momentum, and missing movement reports smoothly reduce the old velocity/acceleration prediction between one and two recent report intervals. Fresh signed movement, resumed movement after a stop, spindle suspension and reordered timestamps are checked separately.

The full native build passes 57 Python checks and the native suite. New control wiring checks confirm that a radial stop followed by lift sends zero release momentum. Diagnostic status retains the last release decision and its source-time age/cadence. These tests establish the documented inference policy, not exact fingertip velocity within a sensor scan. Fresh contradictory endpoint derivatives and broader quantization errors remain open parts of the trajectory audit.

The release update was installed on the physical instrument. Protocol-driven gestures used a persistent feed connection and source timestamps with approximately 12.1–12.2 ms report cadence. In both directions, a 40 ms stopped interval produced zero release speed; fresh lifts about 1.2–1.3 ms after the final movement retained approximately −0.313× and +0.307×; a final radial move followed by lift produced zero. The test restored the live position and original view. Subsequent status reported approximately 59.94 fps, zero xruns and zero output clips. The script exercised the actual application/controller/audio path on the instrument while monitoring live input; it bypassed the physical touch sensor and does not establish manual gesture feel, source-coordinate precision receipt, listening acceptance or end-to-end latency.

## Same-direction fresh-release path

A native repro exposed a different release artifact: a forward 48-source-frame endpoint over 12 ms with a forward 1× terminal tangent moved about 51.8398 frames backward and reached about −0.225× before reaching the endpoint. A bounded rational fallback is now selected only for a final pending-release segment whose same-direction polynomial would reverse. The repro now has zero backward excursion, the same exact endpoint and the same 1× release momentum.

The full ARM64 build passes 57 Python checks and the native suite. New coverage sweeps 288 signed shape cases, checks endpoint derivatives and monotonicity, and runs 12 actual engine scenarios with ±1/4/12× releases requested before movement or during a segment. They verify the 48-frame endpoint, preserved release momentum, genuine opposing tangent support, and 1 kHz PCM phase against the corresponding delayed diagnostic head. The release suite also passes AddressSanitizer and UndefinedBehaviorSanitizer on the ARM64 development host.

An initially broader application of the new curve failed the existing quantized-motion continuity gate. The final implementation retains the established interpolation for ongoing strokes and applies the fallback to final release segments. All established continuous/quantized motion checks pass with their prior results. This fixes a reproduced control-path artifact, without establishing exact hand-velocity estimates, all reversal cases, physical listening quality or reference-deck equivalence.

The release-only build was installed on the physical instrument and reopened with its saved USB source, 6 ms buffer choice and monitor/fader layout. A subsequent sampled run reported approximately 59.94 fps, zero xruns and zero output clips. This checks installation and ongoing capture/playback operation; the specific bounded-release trajectories are native software regressions and have not received new manual listening or finger-feel acceptance.

## Optional velocity pickup / phono comparison

The full ARM64 source build passes 59 Python checks and the native suite. The new phono regression independently compares the equalizer with the analog 3180/318/75 us magnitude target over 2001 frequencies (worst error 0.325850 dB), checks that both encode/decode roots are stable, and measures a nominal forward inverse residual of −139.43 dBr after float groove storage. Thirty-four actual engine cases cover signed speeds from ±0.25× through ±8×, source frequencies 100/1000/4000 Hz and output frequencies up to 16 kHz. Their worst relative RMS residual against the specified digital complex transfer is 0.001134, including 16-bit source quantization and reconstruction. These are digital transfer checks, not cartridge measurements. The continuous-time phase mismatch remains explicit in MODEL.md.

The suite also checks rest-state decay to silence, independent opposite-polarity stereo, bounded reversible mode crossfade, unchanged raw WAV export, bit-identical live-only output while switching the vinyl model, and matching raw/groove epochs across a non-power-of-two cyclic seam. Host AddressSanitizer and UndefinedBehaviorSanitizer pass. Memory-policy tests verify total-page tier selection and the complete two-history allocation: 967,680,000 / 1,935,360,000 / 3,870,720,000 bytes for the 2/4/8 GiB tiers. Only the 8 GiB instrument has been exercised physically; the lower-tier figures are arithmetic and software policy validation, not device tests.

A compute-only benchmark on the physical CPU measured settled PHONO render means of 0.168–0.184 ms/block at ±1×, 0.368–0.371 ms at ±3.83× and 0.875–0.876 ms at ±11.73×. The 128-frame deadline is 2.667 ms. The extreme ±63.83× cases still took 3.445–3.487 ms on average, above that deadline. This benchmark uses prepared synthetic histories, opens no audio/input devices and excludes capture/output/sensor timing. Mode transitions briefly run both reconstruction paths and are not represented by these settled-mode figures.

The final build was installed on the physical GR-2. Protocol-driven Settings actions selected SOUND, enabled PHONO and confirmed native wet state 1.0; controlled reopening retained the mode. Six sampled seconds showed advancing capture/playback, approximately 59.20–59.94 fps, zero xruns, zero output clips and no engine error. The initial sampling includes a requested screenshot; this is not a continuous worst-case timing guarantee. A physical screenshot confirms the Sound page fits, shows the model and Operator focus, and retains LIVE left / VINYL right. The test restored DIGITAL, General settings page, original view, saved USB source, 6 ms buffer and all sound values. Fader remained at its original live-only position throughout, so this is integration/persistence/rendering evidence, not new phono listening or manual touch/panel acceptance. Reference-deck sound and feel remain open.

## Queued reversal timing, sparse reports and source-clock conservation

The full native Debian 12 ARM64 build passes 59 Python checks, the established native suite, 1134 nonuniform node-derivative cases, and 24 complete controller/audio scenarios. The new replay harness runs Controls, Geometry, Motion and the native queued renderer together while synthetic capture continues. Eight cases use continuous coordinates, eight quantized coordinates at every nominal report, and eight quantized change-only reports. Coverage includes both directions, 2/3/4/7 Hz gestures, 250/1000/4000 Hz source tones, irregular intervals, four orientations, three record sizes and ±4 ms delivery variation. Head/PCM comparisons use the existing declared timeline and protection delay, without optimizing alignment against the reference.

Matched source comparisons with c05e043 identify the correction and its limits. For the continuous 4 Hz outer-radius case, head RMS error changes from approximately 3.465 to 0.0446 source frames; delivered PCM RMS error from 0.1473 to 0.0210 full scale. Quantized fixed-report PCM changes from about 0.2430 to 0.2124. With change-only reports, the negative-direction head error changes from about 15.02 to 5.51 frames and the 7 Hz case from 21.83 to 6.51. The small inner-radius change-only case exposes repeated startup delay: its head error changes from about 534.76 to 32.22 frames after preserving endpoint deadlines and accepting late continuations. Its PCM error remains about 0.5323; spatial uncertainty and broader audio fidelity remain unresolved. Some fixed-report quantized cases are slightly worse, as detailed in SCRATCH_ENGINEERING.md. These finite fixtures do not establish perceptual acceptance or sensor accuracy.

Additional native checks verify arbitrary monotone measured paths with contradictory derivative hints, real sharp turns, stationary spans, fresh/reset history, a 30 ms starved continuation, a late tangent update with no immediate head/velocity jump, and retained endpoint times. A 2000-report 12.2 ms source-cadence run checks cumulative fractional-sample timing; maximum head error is approximately 0.009484 source frames. Independent per-report rounding would accumulate 800 clock frames in that run. Sampled-trajectory and selected complete-path cases, including sparse inner-radius input, pass host AddressSanitizer and UndefinedBehaviorSanitizer.

The final build was installed on the physical GR-2. A protocol-driven, quantized coordinate sequence delivered 196 down/move reports through the application's normal controller path and observed 12 native late-tangent updates. A separate refreshed-status run with deliberately spaced 40 ms movement reports observed 11 additional starved resumes, with the cumulative counter changing from 11 to 22. In both tests sampled rendering stayed approximately 59.94 fps, with zero reported xruns, zero output clips and no engine error. The tests restored the original overview, USB source, DIGITAL pickup mode, geometry and every sound value. Fader stayed live-only. Injected fractional coordinates bypass the physical touch sensor; their receipt and resulting precision flag do not establish manual touch precision. These checks confirm installed control/audio integration and ongoing capture/playback, not scratch listening acceptance, physical input timing or reference-turntable equivalence.

The repository now includes AGENTS.md to retain the distinction between physical-device validation and non-authoritative software checks, while keeping private operational details and personal audio outside project deliverables.

## Encoded-cell touch stabilization

The full native Debian 12 ARM64 build passes 62 Python checks and the expanded native suite. Geometry tests propagate encoded grid width through calibrated radius/distance conversion and check mapped bounds against dense cell samples. Controller checks require valid source fractions and grid metadata, preserve legacy fallback, exercise the saved DIRECT/STABILIZED setting and Operator behavior, cancel a gesture safely on setting changes, and reset tracking on contact handoff.

The native tracker suite checks noiseless polynomial scale, 18,000 numerical/bound cases across variable intervals and noise scales, independent bounds on past emitted nodes, signed monotone trajectories with irregular steps, held silence and explicit zero movement. DIRECT with grid metadata is bit-identical to the legacy API in its native comparison. Sampled model corrections cannot pull an active monotone endpoint backward through already played audio; measured turns retain their separate interpolation policy. Host AddressSanitizer/UndefinedBehaviorSanitizer pass the tracker suite and selected full-controller scenarios, including sparse inner-radius input.

All 24 previous controller/audio scenarios remain. Sixteen additional stabilized quantized scenarios are paired with their actual direct counterparts; each passes the declared head-error and PCM-error improvement gates. In the ARM64 build, the positive 4 Hz outer-radius case changes from about 4.8192 to 3.3912 source frames RMS, and PCM error from 0.2124 to 0.1520 full scale. The sparse inner-radius case changes from about 32.2195 to 26.0949 frames, but PCM error remains about 0.4881. The 2 Hz/4 kHz case remains around 0.4970. These finite modeled comparisons do not establish authentic sound, physical touch precision or reference-deck equivalence.

The launcher source suite passes 149 checks on the host (13 platform skips) and native Debian ARM64 (two skips). All three integration patches apply in order to the pinned base, reproduce the selected touch/supervisor/format/test sources and pass the combined suite. Grid metadata is derived from ranges rather than hardcoded into Cutglass. The producer's legacy contact APIs are unchanged; actual physical-contact receipt of the new field has not yet been observed in this session.

The verified launcher integration and sampler build were installed on the physical instrument. Protocol-driven Settings actions selected DIRECT, verified persistence through controlled reopening, restored STABILIZED, and confirmed the Sound page fits without covering either monitor or the top parameter cards. A subsequent quantized movement sequence supplied explicit grid metadata and delivered 196 down/move reports: native tracking processed 195 movements and performed 159 tracking replans, with zero reported numerical failures. Sampled rendering stayed approximately 59.94 fps, with zero xruns, zero output clips and no engine error. The test restored overview, USB input, DIGITAL pickup mode, geometry and every sound value. Fader stayed live-only, so this is integration/performance evidence rather than new scratch listening acceptance. The injected metadata also does not establish physical sensor receipt or accuracy. Private operational helpers and captures remain outside source deliverables.

## Late-continuation flutter and terminal stopping

The full native Debian 12 ARM64 build passes 62 Python checks, the established native suite and all 40 full-controller scenarios with their existing quality bounds. A new continuation regression checks 54 backward nonuniform cubic derivatives and steady signed strokes with 12 ms source intervals and alternating 0/8 ms delivery delay. It compares delivered 1 kHz PCM at the fixed declared source timeline and protection delay, without optimizing alignment.

Against source revision 0b33c3f, the steady-stroke PCM RMS error changes from approximately 0.246279 to 0.000008952 full scale. The old evaluated signed speed range was about 0.611112–1.111109; the corrected run stays at 0.833333 in both directions. Startup and the intentional final stop are excluded from that steady-motion error metric. Independent checks require exact final held position, zero final speed, bounded direction-consistent provisional estimates, and exercise the deferred terminal stop. Explicit release and existing signed-momentum checks continue to pass. Host AddressSanitizer and UndefinedBehaviorSanitizer pass the new regression.

The same compute-only regression executable passes on the physical GR-2 CPU with the same reported RMS and speed ranges. It opens no audio or physical input devices; this verifies target numeric behavior, not physical output fidelity or sensor timing.

The verified runtime was installed on the physical instrument. A protocol-driven quantized coordinate sequence delivered 196 down/move reports, with 195 native tracked movements and zero reported tracking numerical failures. Holding after the last movement exercised three deferred terminal stops and confirmed the instrument application's held state with zero read-head velocity. Subsequent release and restoration returned to the original overview and live position. Saved USB input, DIGITAL pickup mode, geometry, sound values, STABILIZED preference and the live-only fader position were preserved. Sampled rendering was approximately 59.69 fps, with zero audio xruns, zero output clips and no engine error. This integration run bypassed the physical touch sensor and kept the fader live-only; it is not new scratch listening/gesture acceptance.

The source scheduling policy remains 28 ms minimum with at least 12 ms initial reserve. Shorter-delay candidates produced substantially larger jitter-dependent errors in the evaluated fixtures and were not enabled. The final change corrects premature braking under late continuation without claiming lower end-to-end gesture latency, measured hand-force behavior or complete scratching authenticity.

## Speed-scaled reconstruction tables and ARM64 convolution

The full native Debian 12 ARM64 build passes 62 Python checks, all native suites and all 40 complete controller/audio scenarios without changing their quality gates. The expanded spectral regression measures 732 signed passband cases, including fractional rates on both sides of every adjacent speed-band pair, and 312 alias-tone cases. Worst absolute gain error remains approximately 0.1325 dB through 20 kHz; worst fitted-tone residual is −89.11 dBr and worst alias-tone power −89.71 dB. Contiguous, cyclic-seam and clamped-history convolution still match the scalar reference within the existing tolerance. The expanded regression also passes host AddressSanitizer/UndefinedBehaviorSanitizer and the same executable passes on the physical GR-2 CPU. These are digital numerical checks, not analog or cartridge response measurements.

The high-speed coefficient grid now scales with its source bandwidth, while the tap lengths, Blackman window and normalized cutoff stay unchanged. Coefficient storage falls from 32,635,968 to 4,389,888 bytes. ARM64 separately accumulates the adjacent phase kernels and interpolates their outputs, with double-precision lane reduction. This uses the linearity of convolution to avoid forming and duplicating every interpolated stereo weight. The revised phase grids are not bit-identical to the former high-speed grids; the unchanged spectral limits and expanded fractional-rate coverage establish the measured quality bounds.

Compute-only probes ran on the physical instrument while the app continued playback. With the previous code, settled DIGITAL ±63.83× averaged about 3.34–3.40 ms per 128-frame block. The updated path measures about 1.96–1.99 ms; sampled maxima are approximately 2.19 ms against the 2.667 ms block duration. Settled PHONO with a simultaneous unity live branch takes about 2.10–2.14 ms at those rates, with sampled maxima up to 2.37 ms. The benchmark now explicitly exercises the live reconstruction branch against retained synthetic input throughout the run rather than allowing its finite history to expire.

The DIGITAL/PHONO midpoint transition runs both reconstruction paths. With live mixing, its ±63.83× means remain about 3.97–4.06 ms and sampled maxima reach 4.30 ms, beyond the block duration. At ±31.71× the transition probe means are about 2.26–2.32 ms with sampled maxima up to 2.49 ms. Extreme-rate mode transitions remain a real-time limitation. The probes open no ALSA or physical input devices; they exclude actual capture/output scheduling, sensor latency and physical audio fidelity, and their finite maxima are not universal timing guarantees.

The verified runtime was installed on the physical GR-2. Five subsequent one-second status samples showed capture and playback advancing, approximately 59.94 fps, zero xruns, zero output clips, no held contacts and no engine error. All saved preferences compare equal before/after installation, including USB source, DIGITAL pickup mode, STABILIZED tracking, 6 ms buffer, geometry, original overview, custom startup/brake values and live-only fader. This run establishes installation, preference preservation and ordinary ongoing playback/rendering; it does not establish physical extreme-rate output behavior, manual scratch feel or new listening acceptance. LIVE remains left and VINYL right.

## Optional sharp crossfader contour and cut lag

The full native Debian 12 ARM64 build passes 64 Python checks, all native suites and all 40 complete controller/audio scenarios with unchanged quality gates. The new native crossfader regression checks independent nominal millimetre anchors, actual rendered PCM and exposed branch gains, monotonic/range behavior over both contours and eleven dead-space settings, exact center unity, unchanged source history, both endpoints and mode/lag/position transitions. It bounds sharp/mode-transition gain travel to 1/48 per output frame and checks bounded PCM steps on the synthetic constant-signal fixture. Existing BLEND mixer endpoint, center-level, peak-guard, held-vinyl and capture-clock checks remain passing. The new suite also passes host AddressSanitizer/UndefinedBehaviorSanitizer. These are digital transfer and transition checks, not measured physical mixer response or proof of inaudibility on arbitrary material.

Python checks cover Settings hit regions, contour toggling, Operator direction and push, normal 0.1 mm and Shift-fine 0.05 mm cut-lag steps, center unity, saved values, invalid preference fallback and legacy defaults. Default BLEND, live-left/vinyl-right assignment, the existing mixer schema and Operator's focused-parameter role remain. The native status/ctypes ABI is checked before audio opens and exposes curve, configured dead space and current branch gains.

The verified runtime was installed on the physical GR-2. Protocol-driven application checks selected SHARP on the Sound page, edited cut lag to 1.10 mm with Operator and 1.15 mm with Shift-fine adjustment, and confirmed the matching native status and saved preferences. Controlled app reopening retained SHARP/1.15 mm. A screenshot from the physical display confirms both new cards, the 1.15 mm value, selected contour on the strip, complete screen fit and unchanged LIVE-left/VINYL-right scopes. These injected events bypass the physical panel and touch sensor; their successful handling is not manual encoder/fader/touch acceptance.

The check restored BLEND, 1.00 mm nominal cut lag, the original overview and General settings page. Every pre-test sound value, geometry, USB source, DIGITAL pickup and live-only mix position compares equal. Final sampled status reports approximately 59.94 fps, zero xruns, zero output clips and no engine error, with no held contacts. The fader remained live-only throughout these integration checks; rapid physical cuts, cut-in calibration, scratching/fader coordination and listening remain open. No new professional scratch-fidelity claim follows from the added contour.

## Collapsed tracked spans and false return motion

The full native Debian 12 ARM64 build passes 64 Python checks, all native suites and all 40 complete controller/audio scenarios with unchanged quality gates. The new flat-span suite constructs 30 zero-distance streamed intervals across both signs, 2–50 ms periods and 0.03/0.5/2× incoming rates. It checks fixed source position and PCM, preserved genuine opposing turns between equal endpoints, and signed release handoff after a stationary final interval. A separate 8,000-report numerical stress test varies monotone increments, signs, source periods and encoded-cell scales through the real tracker and streamed planner. Gain is zero in that larger stress run; the smaller cases independently render a 1 kHz source through the delivered PCM path.

A report-only comparison against c56124d measures up to 711.111111 source frames of artificial excursion in the extreme constructed flat interval and worst fixed-position PCM RMS error 0.280560 full scale. The corrected run has zero excursion and worst PCM RMS error approximately 0.000004577, compared against the fixed source position with matching delivered gain. In the 8,000-report monotone case the prior source shows up to 47.495665 frames of reverse excursion and 0.051607× reverse rate; the corrected run measures zero for both. These fixtures isolate the collapsed-span defect rather than establish general gesture fidelity or perceptual acceptance. Opposing turns and explicit signed release remain independently checked. The suite passes host AddressSanitizer/UndefinedBehaviorSanitizer; its compute-only executable also passes on the physical GR-2 CPU with the same reported values, opening no audio or input devices.

The verified runtime was installed on the physical instrument, including the matching checked native/Python status ABI and new `trajectory.flat_holds` counter. A protocol-driven, quantized coordinate sequence delivered 196 down/move reports, with 195 tracked movements, 162 tracking replans and zero reported numerical failures. Holding after the last movement confirmed zero read-head velocity while capture continued. The specific gesture encountered no collapsed spans (`flat_holds` remained zero); it verifies installed control/audio integration, while the dedicated regression verifies the corrected numerical case. Injected coordinates/metadata bypass the physical touch sensor and must not be presented as manual sensor or performance acceptance.

After release the check restored overview/live alignment. Saved preferences compare equal before/after, including USB input, DIGITAL pickup, STABILIZED tracking, BLEND contour, 1 mm cut lag, 6 ms buffer, custom startup/brake, geometry and every sound value. Sampled rendering stayed approximately 59.94 fps, with zero xruns, zero output clips and no engine error. Fader stayed live-only, so this is not new scratch listening acceptance. The 28 ms minimum source-timeline policy and initial reserve remain unchanged. Candidate interval-observation, multiple-model and higher-order trackers were not enabled because their checked improvements were inconsistent; the final change addresses a demonstrated defect in the existing planner.

## Release momentum after a fresh reversal

The full native Debian 12 ARM64 build passes 68 Python checks, all existing native suites, all 40 held-gesture controller/audio scenarios and 76 new full-controller release scenarios. No established quality bounds were relaxed. New unit checks cover one/two/three-report fresh reversals in both directions, encoded-cell wobble that must not establish a new direction, sub-cell motion with no established direction, acceleration extrapolation without an observed reverse, and bound/history alignment through resets, long gaps, reordered timestamps and spindle suspension. Existing acceleration, signed momentum, stationary/radial stop, freshness and input-loss safeguards remain passing.

The constructed six-forward-report / one-reverse-report case formerly released at approximately +0.166902× despite the final −1× stroke; it now releases at −1×. Two/three reverse-report variants, previously about −0.809052×/−1.485149×, also return −1×, with signed mirror cases checked. The updated estimator selects the latest directional run only after movement exceeds both endpoint-cell bounds, then applies the existing fit and freshness limits. The bound is an encoded-coordinate model, not calibrated touch-centroid accuracy. The unchanged six-millisecond fit minimum and short-run linear fallback remain explicit limitations on fine release inference.

The new release suite runs real Controls, Geometry and Motion into queued native rendering, continued synthetic capture and the mechanical handoff. Coverage includes both signs, 0.5/1/2× nominal strokes, 8/10/16 ms report periods, all four orientations, 7/12-inch geometries, quantized cells, final motion supplied only on lift, and stopped-before-lift cases. The native handoff receives the estimated signed speed exactly and reaches the queued endpoint without a position jump. Rate tolerances against the constructed stroke derive from two endpoint-cell bounds with an explicit finite margin. Worst delivered 1 kHz PCM RMS error is approximately 0.000008501 full scale against the native source position and gain; that reference verifies signal transfer, not independent finger trajectory, motor timing or reference-deck fidelity. Selected continuous, quantized final-on-lift and stopped cases pass host AddressSanitizer/UndefinedBehaviorSanitizer.

All 76 cases also pass on the physical GR-2 CPU using the installed production Python classes and the compute-only native harness, with the same reported worst PCM RMS. These checks open no audio or physical input devices; they verify target numeric behavior and transfer, not instrument audio output or sensor timing.

The verified runtime was installed on the physical instrument. Protocol-driven quantized gestures produced reported release decisions of about −1.04157× after a +1× / −1× reversal and +1.04182× for its signed mirror. A third gesture, with its reverse movement supplied only in the lift event, reported about −1.04157×. These are control-path decisions under injected coordinates/metadata; they bypass the physical touch sensor and do not establish measured fingertip speed or manual release feel. The live-only fader position was retained, so this is not new scratch listening acceptance.

After the checks the app returned to its original overview and live alignment. Saved preferences compare equal before/after, including USB input, DIGITAL pickup, STABILIZED tracking, BLEND contour, 1 mm cut lag, 6 ms buffer, geometry, custom startup/brake and every sound value. Sampled rendering stayed approximately 59.94 fps, with zero xruns, zero output clips and no engine error. Held drag positions, scheduling reserve, motor/slip response, monitor sides and Operator mappings are unchanged. Physical lift timing, pressure and scratch sound/feel remain open.

## Navigation press response and touch feedback

The full native Debian 12 ARM64 build passes 71 Python checks, all native suites, all 40 held-gesture controller/audio scenarios and all 76 release/handoff scenarios. New controller checks require WIN to change view before release, suppress repeated held presses and release retriggers, recover after input reset, and close calibration before switching. Touch checks cover immediate inside/outside feedback state, drag-away cancellation, re-entry and release activation, and cancelling one of two independent UI contacts without clearing the other. Existing recovery/modifier, multitouch, parameter, fader and sound tests remain passing. The rendering path snapshots contacts rather than iterating a mutable live dictionary across native drawing calls.

The first response build is running on the physical instrument. Passive observation during instrument use reported approximately 59.94 fps, zero xruns, zero output clips and no engine error, with one active held contact. The real input path supplied source fractions and grid metadata; native status reported tracking nodes/replans without numerical failures and exercised the existing collapsed-span correction. This establishes receipt and ongoing target integration during actual activity; it is not manual acceptance of every mapping, all five contacts, sensor precision, physical timing or scratch sound.

The final build additionally places feedback above calibration controls. It is staged for the next normal launch, with the existing running process verified unchanged during staging. Automated WIN/touch-outline checks were not run on the instrument during this iteration. Exact press-to-display timing, the new outline's physical appearance and independent manual navigation/cancellation acceptance remain open. No audio filter, source timing, memory policy or sound parameter was changed by this update.


## Compact controls, grouped Settings and monitor layouts

The pinned native Debian 12 ARM64 build passes 73 Python checks, all native DSP/graphics suites, 40 held-gesture controller/audio scenarios, 76 release/handoff scenarios and the independent capture/vinyl beat-pipeline checks. Added controller checks cover saved monitor layouts, visible scope input routing, exposed overview scratch area, safe invalid preferences, and cancellation of a numeric drag when its Settings page changes. Settings contains no crossfade-position control. The header is 32 pixels tall and retains the five encoder centers; artwork extends without changing the calibrated coordinate geometry.

This build also includes the separately committed pickup phase correction. Numerical gates retain the magnitude and signed-speed checks, add a 0.65-degree phase bound over 20 Hz–20 kHz against the declared analog model, and verify 64-frame mixed PCM/tag/beat alignment. The finite inverse test reports about −136.40 dBr after its declared settling prefix. These are digital-model properties, not physical cartridge or scratch listening acceptance.


The runtime was installed and reopened on the physical GR-2. Display captures show the compact strip, four full-screen Settings categories and each monitor placement. Protocol-driven application checks exercised category/layout navigation, visible scope capture/cancel and the expanded overview scratch area, then restored overview, horizontal monitors and the previous Settings category. Sound values, source, geometry, pickup and fader contour compare equal before/after. One initial check used a point outside the physical-size record; it correctly produced no record hold, and the corrected overview fixture passed. These injected checks bypass physical switches and the touch sensor; manual alignment, feel and independent contact acceptance remain open. Sampled rendering was about 59.4–59.94 fps. Two underruns accumulated during the validation interval, with no output clips or persistent engine error; their cause is unestablished. This is not new scratch listening acceptance.


## Direct view buttons, vertical waveform axes and independent bars

The final pinned native Debian 12 ARM64 build passes 76 Python checks, all native DSP/graphics suites and the existing 40 held-gesture/76 release-handoff scenarios. Native graphics checks require vertical waveform points to transpose the horizontal time/amplitude coordinates exactly, including stereo selection and amplitude clipping. Controller checks cover vertical time/horizontal amplitude dragging, both independent status-bar preferences, reclaimed geometry, continued physical-fader event handling with its strip hidden, invalid preference defaults, and MAC/WIN press/release/repeat behavior. The screen navigation row is removed; WIN selects the two performance views and MAC opens/closes Settings, with Shift+MAC retaining Help. Settings closure restores its previous performance view. Record geometry is unchanged.


The runtime was installed and reopened on the physical GR-2. Protocol-driven application checks exercised all four monitor layouts, all four independent bar combinations, WIN's immediate two-view toggle with duplicate press suppression, and MAC Settings navigation. Physical display captures show side-by-side vertical time axes with a horizontal center marker only on vinyl, and the recovered area with both status bars hidden. Pre-check sound values, source, record geometry, pickup and contour compare equal after restoring the original layout, bars, category and view. Final sampled status reports about 59.94 fps, zero xruns, zero output clips, no engine error and no held contacts; individual layout samples range about 59.45–59.94 fps. This finite integration run does not explain the two earlier underruns or establish continuous underrun-free operation. Injected panel/touch events bypass physical switches and the touch sensor; manual control and scratch sound/feel acceptance remain open.


## Slim full-height edge monitors

The pinned native Debian 12 ARM64 build passes 77 Python checks and all native/control-audio suites. Vertical lanes now occupy 60 pixels each, 120 together, at x=0/60 or x=904/964 and y=0..600. Their background reaches the side border and both screen ends; readable header/footer text reserves space within the lanes. Top parameter text retains its encoder centers above the lane background. Physical-size geometry and source DSP are unchanged. Shared draw/hit helpers shift the adjacent record controls and visual fader track clear of the dock; Settings retains its complete screen width. Controller regressions check that a bottom-edge scope touch cannot operate the moved fader, that the moved fader still sets center mix, that a shifted record-size button works, and that Settings restores the unshifted readout geometry.

The runtime was installed and reopened on the physical GR-2. Physical display captures were inspected for both edge layouts with both status bars visible and both hidden. Four protocol-driven layout samples report approximately 59.94 fps, zero xruns and no engine error. Captured/cancelled UI contacts did not hold the record. The original monitor choice and bar preferences were restored before the owner resumed a physical touch during final view restoration. The guard stopped further scripted control actions; the script's final equality assertions were not reached. The owned synthetic WIN press was released without triggering an action. This run therefore establishes the sampled layout/display/integration checks, not a complete final state-equality audit, manual touch alignment, physical fader acceptance or scratch fidelity.

## Reproducible queue-policy rejection

The production default and explicit 24 ms / 20 ms candidates were compiled and measured across 40 controller/audio cases each, with each candidate's declared reference phase and the existing 64-frame transport. The default has no failed existing gates. The 24 ms candidate fails two stabilized-position improvement checks. The 20 ms candidate additionally fails one smooth-gesture position check, a quantized modulation check, and both stabilized-position/PCM improvement checks in the 7 Hz cases. Quality thresholds are now shared by the normal controller suite and comparison tool, rather than duplicated or relaxed. A subsequent full pinned native Debian 12 ARM64 build passes 77 Python checks, all native DSP/graphics suites and the existing complete-controller/release/beat checks. Production timing constants and the running instrument are unchanged; no shorter-delay candidate was installed. See SCRATCH_ENGINEERING.md for the finite physical timing observation and numeric comparisons, and BUILDING.md for reproduction.


## Fine-mode neutral detents

The 79 Python checks pass after adding fine-mode landing on crossed neutral values. New controller cases start pitch at positive and negative touch offsets, require exact zero, verify the next step leaves zero, and compare grouped versus separate relative events. Further cases require exact input unity, center mix, scope unity, a standard scope window and a zero endpoint; zero-valued turn events remain inert. The canonical acceleration gain and fine travel are retained. Physical feel/step acceptance for this change remains pending installation and separate owner operation.

## Read-only overlays, opacity and readable parameter feedback

The full pinned native Debian 12 ARM64 build passes 84 Python checks plus all native DSP/graphics and controller/release/beat suites. Monitor and fader gesture capture has been removed. Regressions require touches in those areas to reach retained record geometry, leave mix/scope values unchanged, preserve independent multi-contact holding, and keep Settings touches modal. RIGHT5 now controls common monitor opacity; TOP5 retains vinyl trim. Software SDL tests verify whole-layer alpha compositing without doubled opacity at overlapping primitives, unchanged pixels outside the layer, and canvas restoration after an interrupted draw. The SDL software test dependency is installed only in the builder.

Settings uses large grouped label/value cards across the complete canvas, with no performance top/status/fader strips. The owner rejected the virtual-encoder prototype; it is not the final interface. Right-bank turns create a brief, semi-transparent popup showing only the parameter label and current value. The popup adds no input region. Physical display captures confirm the restored cards and label-only opacity popup; a visual-only right-encoder roundtrip retained the original opacity. Sampled target rendering was approximately 59.45–59.94 fps, with zero xruns, zero output clips and no engine error. A broader touch-integration probe was deliberately skipped when its idle/live-only precondition did not hold, so these captures are not a complete manual touch/encoder acceptance test. The incremental caption-only build reran all 84 Python checks in the native builder; the native DSP sources were unchanged.

## Shared vinyl camera and lower overlay opacity

Software checks cover both inverse camera projections across 7/10/12-inch records, four orientation presets and 0.25×/1×/4× zoom, including radius-dependent travel, encoded-cell scaling and held-contact reanchoring. All 88 Python checks pass on the development host; native artwork checks confirm transparent world-texture corners and opaque deck metal. Software SDL rendering checks exercise camera framing and grouped opacity; they do not establish instrument feel or performance. Right-bank mapping is now pan X/pan Y, opacity/zoom; mass and slipmat friction remain Settings-only. TOP5 remains vinyl trim.

The full pinned native Debian 12 ARM64 build passes all 88 Python checks and the native DSP/graphics, complete controller, release and beat suites. The update was installed on the physical GR-2. Protocol-driven camera roundtrips changed zoom and both pan axes, restored the starting geometry within floating-point tolerance and left sound parameter values equal. Physical captures show zoom feedback and the record framing in both performance views. Sampled rendering was approximately 58.96 fps in Overview and 59.20 fps in Vinyl, with zero reported xruns, zero output clips and no engine error. The original page was restored. These are integration/display observations, not manual encoder-direction, multi-finger camera acceptance or scratch-fidelity acceptance.

## Continuous-file decoding and bounded cache foundations

The source-built audio-only FFmpeg 9.1 decoder passes the standalone native Debian 12 ARM64 synthetic-file checks. The upstream release signature was verified against fingerprint FCF986EA15E6E293A5644F10B4322F04D67658D8, and the archive SHA-256 is pinned. Decoder executables depend only on the system C/math runtime; their FFmpeg libraries are compiled from the pinned source, not copied from an installed codec package. Build-time capability checks reject missing demuxers, encoders, raw output or required filters before packaging.

Checks cover PCM WAV at 8/44.1/48/96/192/384 kHz, AIFF, FLAC, CBR/VBR/untagged MP3, gapless MP3 sample counts, unity mono duplication, short-file resampler draining, changed-file rejection and cancellation. Windows crossing every generated track boundary reproduce adjacent continuous-decoding samples without an inserted gap or fade. Whole-file versus split/seek read PCM RMS error is zero in these synthetic cases; a 30 kHz tone sampled at 96 kHz and converted to 48 kHz has residual RMS approximately 8.33e-6 after excluding edge transients. These characterize generated decoder fixtures, not a physical turntable or the complete playback pipeline.

Native cache checks cover forward/backward retention and eviction, a ten-billion-frame virtual timeline without proportional allocation, epoch rejection of stale work, rejection of non-finite data without altering retained cells, and the actual signed-rate interpolator reading across a cache wrap. Cache and independent contiguous-reference output compare equal on the development host; memory/undefined-behavior sanitizer checks run separately. The file-cache budget is derived from total-memory tiers and preserves the existing live-history allocation. Engine source selection, cache-worker integration, file browsing, Operator track selection and physical listening/performance verification are still required. The installed performance application continues to use its existing live source.

The complete pinned native build passes 93 Python checks, all native DSP/graphics/mechanics/cache suites, complete controller/release/beat checks and the generated-file decoder suite. The file-cache test also passes on the physical GR-2 at low process priority, with zero wrapped-convolution difference from its independent reference. That compute-only test opens no audio, touchscreen or panel devices and is not file-playback, latency or scratch-feel acceptance. Host cache AddressSanitizer/UndefinedBehaviorSanitizer checks pass. No performance-app restart was needed for these unused backend foundations.

## Native file-source engine path

The native engine now has separate file-cache and live-capture source contexts, with remembered positions/cues, bounded publication chunks and epoch invalidation. File scratch targets use the virtual record's timeline rather than the live write head. Cache misses produce a loading boundary while preserving the record clock; the independent live monitor keeps its capture clock and ring bounds. Source waveforms use the selected record cache while the live waveform remains capture-based. Background groove encoding retains the live model's phase-advance source alignment.

The new native file-engine test compares signed DIGITAL and PHONO playback against the established retained-source render path, including a generated track join; PCM agrees within one output LSB. It also checks held-position capture, source waveform agreement, cache-miss clock preservation, stale work rejection, source bookmarks and jump-live behavior. Both the ordinary host test and AddressSanitizer/UndefinedBehaviorSanitizer pass. The worker, bindings/browser, Operator mapping and complete file-playback physical verification remain unfinished; these APIs are not exposed in the installed app yet.

## Rotation-rate observation

With no touches, the physical GR-2 app was set to 33⅓ RPM and zero pitch offset. Eleven status samples covered 484224 output frames (10.088 seconds at the configured 48 kHz rate) and 5.604444649 record revolutions, yielding 33.33333455 RPM. Read-time wall-clock sampling gave about 33.343 RPM with 25 ms polling resolution. Source inspection confirms the display angle is this record rotation multiplied by 2π, rather than a separate animation speed. This is application telemetry and source evidence, not an external optical measurement of displayed motion. The sepia-label request is recorded in ROADMAP.md.

The full pinned native build passes with the file-source engine path: 93 Python checks, all existing native render/control/mechanical suites, the new file-cache/file-engine suites and generated-file decoding. The file-engine test also passes on the physical GR-2 as a low-priority compute-only process, without opening audio, panel or touch devices. It verifies target-CPU numerical behavior of these synthetic cases; real file playback and listening remain pending.

## Single Overview, actual-size zoom and integrated file workflow

Overview is now the sole vinyl performance view. WIN resets its framing; the retired physical-size page and toolbar are no longer reachable. Zoom is displayed as an actual-size percentage, with 100% mapping to calibrated record dimensions. The camera provides reset and 100% actions in Settings, alongside zoom, pan and record size. An independent ruler/arc reference checks X/Y physical scale, radius dependence, inverse zoom, radial motion and signed source travel. The old extra miniature-distance multiplier has been removed from REAL MM; the optional pixel-angle response remains separately selectable. Existing source-interval controller and release fixtures now exercise Overview at life size on comparable world regions.

The full native source build passes the integrated decoder/worker/cache workflow and 99 Python checks before the additional inner/outer regression. The latter brings the Python count to 100 and verifies the actual Overview Controls path: equal arcs at 50 mm and 100 mm radius produce exactly a 2:1 source-displacement ratio and a 2:1 release-speed ratio in REAL MM. Synthetic tests also cover multi-file selection order, browser modal touch, Operator direction and discrete track selection, modifier release order and suppression of accidental load after a consumed transport chord.

The physical GR-2 is running the single-view/file-workflow update. Its low-priority, device-free pipeline check passes on the target CPU with actual decoding and native cache/render calls; it opens no ALSA, panel or touch devices. The live application continued running separately. One cumulative audio underrun was observed during an interval containing background testing and owner scratching; the cause was not isolated. A repeated pipeline check with explicitly bounded decoder filter threading added no underruns (counter 1 before and after), with no output clips or engine error. Sampled display rate during these observations varied from approximately 50 to 60 fps. This does not establish clean physical file playback or scratch-feel acceptance. The many individual platter-marker draws at smaller camera scales were identified as a rendering bottleneck; native batching and world-size marker scaling are being validated separately.

Native platter-marker batching is installed on the physical GR-2. A sampled four-second rendering window reports approximately 59.94 fps, with artwork preparation around 0.48 ms and mean draw time around 6.55 ms. This is a sampled observation, not an all-zoom/all-workload benchmark. Marker vertices use the same world-sized camera scale and platter phase; software graphics checks cover rotation, bounds and ABI, and sanitizer checks pass. The cumulative audio-underrun counter was 1 at this observation; that does not establish an underrun-free session or isolate its cause.

The next source build adds Shift+Operator press for LIVE/FILE switching using the press-time Shift state. The independent FX analog/USB action is retained. The two-deck native routing foundation checks all capture/FILE-mode combinations, rejects reciprocal dependencies without changing valid state, supplies a topological render order and identifies hardware-reader fanout. Total-memory two-deck budget checks preserve the previous aggregate history/cache budgets. The shared two-deck audio session, pre-crossfader tap integration, deck selection/mixer UI and corresponding physical verification remain implementation work; the helper tests alone do not prove these features complete. Track-transition cues, their toggle/lead setting, and repeat/order options are queued on that architecture as requested.

The complete reviewed native build now passes 102 Python checks, all native DSP/graphics/mechanics/controller/release/decoder/worker suites and the native two-deck routing foundation checks. Shift+Operator source-switch logic is covered for press-time modifiers without triggering quartz reset or cue recall. Native two-deck audio integration and its physical acceptance remain pending; track cues, looping/order controls and deck selection will be implemented on that shared session.

## Shared two-deck engine and control-routing foundation

The full pinned native Debian 12 ARM64 build passes 108 Python checks and all native DSP/graphics/mechanics/controller/release/decoder/file-worker suites, including the new render-stem, session-core, session-I/O and two-deck file-pipeline checks. This revision retains the existing single-deck performance entry point; the shared session is not yet exposed by the installed application.

The float-stem fixture compares DIGITAL/PHONO output through one shared guard with the legacy integer renderer, including held motion and signed release; differences stay within one output LSB and source position/rotation agree. The shared-core fixture checks independent held decks, actual endpoint/center PCM mixing, the 64-frame fixed DSP transport budget, independent capture gains, hardware-reader fanout, both one-way pre-fader recording directions, reciprocal rejection and atomic restore failure without state changes.

A fake nonblocking PCM implementation exercises the real adapter worker loops: one output owner, at most one reader per subscribed hardware input, repeated start, partial writes, EAGAIN, recoverable underruns, failed recovery/reopen, route-driven capture shutdown/restart, exact accepted-frame accounting and joined shutdown. Per-stream counters distinguish xruns from other recovery attempts. This protocol fixture establishes no hardware timing, latency or compatibility claim. ThreadSanitizer reports no races for the checked concurrent adapter scenario.

The two-deck pipeline uses the actual Python bindings, source-built decoder, independent file workers and native cache/render calls without opening PCM devices. It checks split cache allocation, shared crossfade state, independent held file adoption, decoded source cells, latent feedback rejection while both decks play files and an atomic one-way route swap. Selected-deck input-router checks preserve source timestamps, press-time deck/modifier ownership, independent contacts across deck changes, global fader pickup and suppression of a transport recovery chord across decks, including a fresh gesture after consumed release events. Display integration and physical shared-session verification remain open.

## Integrated two-deck performance application

The full pinned native Debian 12 ARM64 source build passes 112 Python checks plus all native DSP/graphics/mechanics/controller/release/decoder/file-worker and shared-session suites. The entry point now starts one shared audio session, prepares all three record-size textures before opening PCM streams, routes controls through selected-deck ownership and draws both deck source windows around their playheads. Updated Python cases retain five contacts across deck changes. The device-free native/Python application pipeline additionally checks legacy migration, independent deck parameters, calibrated camera state, recording-source encoder selection, a rejected-feedback popup, saved selection/playlists and software drawing in all monitor layouts and Settings. These tests establish software behavior, not physical gesture feel.

The initial two-deck build was installed on the physical GR-2. Both analog and USB capture streams were active with advancing frame counters, alongside the single playback stream. This is concurrent-capture operation, not a known-signal source-independence measurement. Physical display captures show the selected deck number at the left of the slim parameter row, distinct playhead-centered vertical Deck 1/Deck 2 lanes and the selected-deck Settings header. A protocol-driven WIN/MAC roundtrip selected the other deck, opened/closed its Settings and restored selection while preserving sources, parameter values and motor states. The audio xrun counter stayed at zero across that check. This does not substitute for operating the physical encoders or a new manual multitouch acceptance pass.

Sampled physical rendering was approximately 59.20–59.94 fps. One sampled window containing the Settings roundtrip had a maximum frame interval of about 63.85 ms; near-60-fps averages do not imply every transition frame meets a 16.7 ms deadline. A later source-validated incremental update adds feedback-route rejection feedback independent of hidden status bars and compatible actual-zoom/status metadata. Its installed state reports approximately 59.94 fps, zero xruns and no engine error in the sampled window. The optional temporary dual-motor test was skipped because its fader precondition did not hold after owner changes; it made no transport change. Sustained simultaneous playback, known-signal analog/USB independence, cross-deck physical recording/listening, all mapping directions/fine steps, touch/camera feel and scratch-fidelity acceptance remain open. No result here claims reference-turntable equivalence.

## Source following, visual scope and spatial two-deck overview

The complete pinned native Debian 12 ARM64 build passes 120 Python checks and the native render/control/mechanical, decoder/cache/file-worker and shared-session suites. The new source-jump fixture checks the default retained head, opt-in waiting for fresh-source reconstruction support, deferred movement while held, cancellation, rejected-route invariance, FILE-position preservation, LIVE bookmark updates and an explicit current-input request. AddressSanitizer/UndefinedBehaviorSanitizer pass for this fixture.

Visual-scope cases check independent cameras/appearance, copying and linking selected visuals, preserving record size/scratch mapping/sound/source-follow settings, and reanchoring another deck's held contact without source travel. Spatial-projection cases compare calibrated render/input coordinates across 7/10/12-inch records, five zooms, both neighbor offsets and unequal X/Y panel densities. They exercise simultaneous visible-record contacts without changing encoder focus, camera reanchoring, a separate non-vinyl focus badge, cancellation and source captions. These numerical/input tests do not establish physical finger accuracy or scratch realism.

The native/Python application pipeline and actual decoder additionally exercise RIGHT2 selecting FILE, retained background capture, leaving FILE while held and completing the mode change after release, and grouped source detents. Mode publication now serializes the latest requested state with file adoption, preventing an older cache-worker mode request from undoing a newer source choice. Software drawing checks cover the spatial overview, persistent source caption and both new Settings cards.

The source-validated build is installed on the physical GR-2. Its first installation attempt correctly declined during recent owner control activity; the next quiet attempt installed it. Physical display captures confirm INPUT → SOURCE TO LIVE and DISPLAY → VISUAL SCOPE. A protocol-driven Settings roundtrip restored the previous page/view while preserving source routes, parameter values and both option values. The output-underrun counter was 6 before and after that check. The sampled rendering window was about 59.20 fps with a 58.42 ms maximum interval during the UI roundtrip; a later steady window sampled about 59.94 fps. A startup window had sampled roughly 44.82 fps with long frame intervals, so this is not an all-transition 60-fps guarantee.

Audio reliability remains unresolved: the preceding two-deck runtime accumulated 20 output underruns during owner use, and the new runtime had 6 recorded after startup. Capture underrun counters were zero in the inspected state. At a later observation the configured USB capture stream had received no frames, which cannot establish audio fidelity or sustained simultaneous playback. No result here claims those underruns are fixed. Physical listening, fresh-source jump timing, linked-camera gesture acceptance and scratching both visible records still need their complete instrument checks; exploratory UI workflows do not establish them.

## Physical source-switch and shared-capture checks

The physical GR-2 running revision 4769d28 completed 19 protocol-driven audio checks using a quiet generated USB signal, an external analog instrument and existing file playlists. On each deck, with the other motor stopped, the sequence USB → FILE → USB → analog → USB produced measurable rendered output and no engine error. FILE was selected through RIGHT2 and cued through Operator push. These checks exercise the application input protocol, not the physical encoder switches or their manual feel. SOURCE TO LIVE was temporarily enabled for the switching sequence; the default retained-head behavior has separate native coverage above.

With both motors running, both decks recorded the same USB source and then the same analog source. Their capture counts advanced equally: 289104 frames each during the USB interval and 288264 each during analog. Both independent file playlists also played concurrently. Deck 1 → Deck 2 and Deck 2 → Deck 1 each produced nonzero receiving-deck raw samples and mixed output. An attempted reciprocal route was rejected while the preceding valid routes and playback remained active. Cross-deck output was measured with both mixer branches open; this is not an isolated receiving-deck output or external analog-output measurement.

Each level check inspected one second of accepted rendered PCM before the shared hardware volume controls. Single-deck USB output RMS was approximately 0.0240 / 0.0198 for Deck 1 / Deck 2; analog RMS was 0.2931 / 0.2422. Different deck gains were retained. All 19 cases had nonzero output, no reported deck error, and the output-underrun counter remained 7 throughout. The counter already included earlier underruns; this finite run does not resolve startup or sustained-performance reliability, nor establish scratch fidelity or absence of brief switching artifacts.

Before this run, USB capture had been open without receiving frames. After restoring the USB connection and recreating the host signal stream, frames and signal levels were verified on the instrument. A separate close/reopen check then advanced USB capture from 29513472 to 29800176 frames without a USB xrun or engine error. Connection recovery and an invalid host signal stream must not be confused with cyclic-buffer exhaustion.

The native engine ring test also passes on the physical ARM64 processor: continuous capture beyond capacity, wraparound, oldest/newest playhead limits, independent heads, scratch/release, motor, cue and chronological export. This compute-only test opens no instrument I/O and is not a full-duration history endurance run. The performance source routes, motors, source-follow preferences and selected deck were restored after the routing checks; the physical fader was untouched. Test signals were stopped when measurement ended. No personal recordings are included here.

## Audio deadlines, scheduling and unused waveform work

An instrumented physical baseline retained ordinary worker scheduling. Across startup and a subsequent 60-second observation, the output counter reached 5 underruns. At the latest recorded underrun, the preceding render took 0.305 ms wall / 0.201 ms CPU, with 0.000536 ms measured lock acquisition, while 6.964 ms had elapsed since the last successful output write. Maximum render wall time across that baseline was 2.507 ms. This supports investigating scheduling outside rendering; the preceding-block context does not identify a particular competing thread or prove the cause of every underrun.

The next complete pinned native Debian 12 ARM64 build passes 120 Python checks and all native DSP/graphics/mechanics/controller/release/decoder/cache/file/session suites. The native I/O test additionally checks timing accounting, a retained underrun context, scheduling opt-out and existing partial-write/recovery behavior. Waveform cases compare complete vinyl output with and without the live snapshot across fractional positions, missing history, source wrapping, multiple windows and column counts; samples agree exactly, and the unused live snapshot remains untouched. DSP timing constants, reconstruction and output buffer requests are unchanged.

The update is installed on the physical GR-2. Status confirms FIFO priority 10 for output and 9 for each capture worker, with no scheduling errors. A protocol-driven run covered startup, both file decks playing, twelve Settings/deck-switch roundtrips and analog capture while USB remained subscribed. At the final restoration sample, 4259160 output frames had been accepted (about 88.7 seconds at 48 kHz), with zero output or capture underruns. Analog capture advanced 1155156 frames; USB received no frames during this run, so this is not simultaneous distinct-signal analog/USB isolation. No additional test tone was used.

Maximum measured render wall time was 1.659 ms, CPU time 1.639 ms, render lock acquisition 1.284 ms and successful-write gap 2.159 ms. The final cumulative mean render cost was about 0.281 ms per 128-frame stereo block. Source modes, motor states and selected deck were restored, with the physical fader untouched. These finite observations are encouraging but do not establish unconditional underrun-free operation, scratch fidelity, physical control feel or external analog-output quality.

Steady sampled display windows after the UI roundtrips and during analog capture were about 59.94 fps, with maximum intervals around 18.16 ms and 17.13 ms respectively. Earlier startup/cache-loading windows sampled roughly 38–52.5 fps with maximum intervals exceeding 100 ms. Skipping the unused live-waveform calculation removes unnecessary work but does not resolve those startup display stalls. Startup responsiveness and sustained audio/listening acceptance remain open.

## Native file validation and startup responsiveness

File decoding previously scanned every output float in a Python generator before the native encoder performed its own finite-sample check. The production file-deck decoder now supplies a native validation callback through CDLL, which releases Python execution during the full-buffer scan. Standalone decoder callers retain the Python fallback. The same NaN/infinity rejection remains in decoding and encoding; sample data and decoding/resampling settings are unchanged.

The complete pinned native Debian 12 ARM64 build passes 120 Python checks and all native/control/file/session suites. Native cases reject NaN and both infinity signs in every position of the sample fixture, reject invalid lengths/null input and accept finite values, signed zero and empty input. Decoder integration verifies that callback rejection raises the expected error and leaves no decoder process registered. The file worker/real-decoder pipeline uses the native callback and retains its existing raw/groove agreement, held adoption, joins, seeks and replacement checks.

The update is installed on the physical GR-2. Ninety half-second status observations cover a fresh session through roughly 45 seconds of background playlist-cache loading. Sampled display rates were 57.23 fps at two seconds, 57.60 at four, 59.19 at eight, 59.47 at twelve, 59.70 at twenty and 59.94 by thirty. The early regular-frame window's maximum interval was approximately 24.71 ms, versus the previous run's startup windows exceeding 100 ms. These are separate finite startup observations, not a controlled worst-case guarantee. The first artwork draw still took about 78.65 ms before the regular present-interval history began; that preparation cost is not included in the quoted regular-frame maximum.

No output or capture underruns were recorded during this observation. Maximum render wall time was about 0.698 ms, render lock acquisition 0.282 ms and successful-write gap 2.345 ms. Both saved playlists loaded while the decks retained their USB/LIVE modes. USB received no frames in this run; no test signal or panel/touch injection was added. This checks startup responsiveness and counters, not live scratch fidelity, source isolation or manual physical-control feel. Initial artwork preparation and broader sustained/listening acceptance remain open.

## Five cached labels and spindle alignment

DISPLAY → RECORD LABEL offers SEPIA, DUB, ACID, WHITE and NIGHT, with SEPIA as the default. Each deck persists its choice; the existing visual-scope policy copies/links labels when enabled. All five textures and the initial displayed scene are prepared before session audio starts. Changing labels reuses textures and does not change record geometry, sound parameters or rotation clocks.

The owner reported that the labels looked off-center. The rotating label previously used floating-point vertices while the record texture used a rounded destination rectangle; a fixed pale paper disc also remained underneath. Both record and label now use the same projected quad origin, native circular masks sample pixel centers, and label padding is accounted for in the printed radius. The fixed paper backing is removed, with a centered spindle underneath the transparent hole. Lettering is centered using occupied glyph bounds rather than character advances.

The complete pinned native Debian 12 ARM64 build passes 123 Python checks and all native/control/file/session suites. Added checks cover five distinct style masks, transparent holes/corners, mask symmetry, absence of the old paper backing, visible lettering bounds, common spindle coordinates across zoom/rotation and unequal display densities, discrete grouped Operator selection, safe preference defaults, and independent/linked deck choices. The numerical geometry checks do not substitute for inspecting the physical display.

The final update is installed on the physical GR-2. Protocol-driven Settings checks selected all five designs on each deck, verified the per-deck values written to saved preferences and required the other deck's label to stay unchanged. Physical captures were inspected for the Settings card and the corrected Sepia record/spindle placement. All ten selection cases reported zero underruns. This exercises the application event path, not manual encoder feel or physical touch alignment, and does not establish scratch fidelity. The test restores the original labels, source/motor/parameter values, Settings categories and selected deck; the physical fader is untouched.

## Per-deck track-end countdown and lane warning

FILES Settings adds a per-deck warning toggle and 1–120-source-second lead in half-second steps (default ON / 15 seconds). Monitor lanes show NEXT or END and remaining track time, with a one-Hz pulse inside the warning window during forward playback. Holds, reverse movement, stopped transport and cache loading suppress the pulse. The final reachable native position produces END 0:00. This is source-track time, not a wall-clock arrival estimate; the feature never seeks or changes audio.

Boundary metadata and native file status are now read in the same adoption epoch. Native file status exposes its reachable last position rather than requiring the UI to guess the interpolation endpoint. Selected-track browsing remains independent of the playing track. The FILES card also focuses Operator selection/confirmation. Numeric Settings Operator push is inert instead of falling through to the performance pitch-reset action. Seven navigation categories fit above calibration, and long Settings values wrap within their cards.

The final complete pinned native Debian 12 ARM64 build passes 128 Python checks and all native/control/file/session suites. Cases cover lead thresholds, pulse phases, holds/reverse/stop/cache loading, disabled/LIVE cases, a changed track boundary, final zero, long-duration readouts, bounded/fine lead editing, pitch preservation, navigation fit and long-title card bounds. Existing actual-decoder/native-file checks additionally verify current-track boundaries and the native end limit. Session serialization/reopening preserves the independent warning preference and lead. These checks do not establish physical touch accuracy or scratch sound.

An initial installation attempt declined during recent owner encoder activity; a later quiet attempt installed the update. A protocol-driven physical run showed NEXT for the first track while Operator selected the last, then END after cueing the final track. A lane-edge pixel changed from RGB (8,15,18) in the off phase to (12,31,35) in the on phase. Warning disable, horizontal/vertical presentation, per-deck preference independence and Settings access were checked. The file bookmark reached 2663998, equal to the exposed native limit for that record. This is not a new physical gesture/listening or natural-join acceptance pass.

The run restored source modes, motor states, parameter values, warning settings, monitor layouts, Settings categories, selected tracks and selected deck; file positions intentionally advanced during cue/playback checks. No external test signal was added and the physical fader was untouched. The output/capture underrun count stayed at zero. Its final sampled display window was about 59.94 fps with a 17.41 ms maximum interval.

Physical inspection found a long selected-track title overflowing its card; the final build wraps it onto two lines. A subsequent physical Settings/capture roundtrip confirmed the fit and preserved sound/selection values, with zero underruns. That sampled window, containing startup, capture and menu changes, averaged about 58.45 fps with a 75.06 ms maximum interval. This does not isolate the cause of that long frame or establish an all-transition frame-time guarantee. Broad sustained reliability and scratch-fidelity acceptance remain open.

## Continuous repeat and playlist ordering

FILES now offers OFF/SINGLE/ALL repeat and FORWARD/REVERSE/RANDOM order, independently per deck. File timelines retain canonical import order and track identities separately from the active order. Random permutations use a saved deterministic seed. Repeat joins are tiled into the native cache timeline, rather than driven by UI end detection and transport seeks. Logical readouts and track-instance boundaries follow those continuous positions; SINGLE uses the LOOP countdown label. The existing aggregate RAM/cache budgets are unchanged.

The final pinned native Debian 12 ARM64 build passes 134 Python checks and all native/control/file/session suites. Timeline fixtures verify exact raw sample order across repeated joins on both sides of the origin, reverse ordering, stable seeded permutations, source mutation/cancellation checks, bounded reads, and memoized tiny cycles. The actual decoder/native file pipeline traverses a repeated join forward and backward. At five points around that join, cached raw samples agree with an independently tiled decode within 1e-7 and groove samples agree with an independently encoded, longer-preroll reference within 1e-6. These are finite cache/source checks, not a physical scratch-fidelity comparison.

Worker cases verify silent SINGLE selection, deferred replacement while held, confirmation changing the repeated track, track-identity preservation when changing order, transition back to a finite record, and a new reversed SINGLE playlist starting with its first ordered track. Application save/reopen checks retain canonical paths, seed, active repeated identity and a different silent selection. A held pending policy change leaves the adopted policy in saved state until release/adoption. Settings enums remain discrete, and Operator in LIVE performance does not accidentally edit their Settings-only values. File cues are cleared on timeline replacement.

An integrated run on the physical GR-2 exercised every repeat/order choice on both decks while requiring the other deck's policy to stay unchanged. Deck 1 then crossed a SINGLE boundary naturally: native position advanced from 172892996 through boundary 173710674 to 173713732, with logical position 3058 and the same active track. It next crossed an ALL boundary from 175180644 through 175824000 to 175854052, with logical position 30052 and the first track active. No per-cycle panel action or seek was sent during either observation.

One-second accepted rendered PCM windows after the joins had output RMS approximately 0.03536 (SINGLE) and 0.02655 (ALL), before shared Master/Phones volume. Output/capture underruns remained zero. Existing playlist material supplied the signal; no external test tone was added. Policies, source modes, motors, parameter values, selected tracks, Settings categories and selected deck were restored; playback positions advanced during the test, and the inactive shuffle seed could change during order cycling. The final sampled window was about 59.68 fps with a 24.27 ms maximum interval. This is not external analog capture, manual panel/touch acceptance, simultaneous dual-loop endurance or an artifact-free listening guarantee.

The final source-validated build, including new-record starting-order and pending-save refinements, is installed on the physical GR-2. Its FILES cards were inspected in a Settings/capture roundtrip, which preserved sound/selection values and added no underruns. That sampled window averaged about 59.45 fps with a 58.16 ms maximum interval; occasional long transition/capture frames remain unresolved. Longer two-deck workloads, rapid policy/cue interaction under physical scratching, source-switch failure coverage and reference listening remain open.

## LIVE replacement isolation and failure rollback

A gated actual-decoder/native-engine fixture reproduced premature activation of an older cached record: while a new request was held unready, the cache worker reconciled its FILE intent against the old cache. That baseline failed its mode-preservation assertion. The worker now defers automatic mode retries during preparation. Each request captures prior intent and a separate explicit-mode revision; failure restores the prior choice only if no newer explicit choice intervened. Superseding preparations inherit the correct fallback, and rollback obeys the existing held-record deferral.

The final pinned native Debian 12 ARM64 build passes 134 Python checks and all native/control/file/session suites, including the new required gated replacement fixture. Cases cover successful LIVE replacement without premature activation, failed replacement retaining LIVE and the old record, a newer LIVE choice surviving successful adoption, a newer FILE choice surviving failure, superseding gated requests, inherited fallback on a superseding failure, and a deferred LIVE choice completing after release. Application integration additionally checks error popup/card feedback and clearing it after successful preparation. The popup adds no input region or physical-control mapping.

The gated fixture also passes on the physical GR-2's ARM64 processor using the installed worker code and an isolated native core. It opens no PCM, panel or touch devices; generated WAV inputs are decoded only for compute/protocol validation. This is not a measurement of instrument audio, touch timing or physical encoder behavior.

A separate protocol-driven physical application test selected a temporary invalid WAV through the real file browser while Deck 1 was LIVE. The app retained LIVE mode, the existing two-track record and its saved paths, and displayed the inspected FILE NOT READY popup. Reloading the original ordered selection and immediately choosing LIVE through Shift+Operator preserved that newer choice when preparation completed. The old selection, sources, motors, parameter values, Settings category and selected deck were restored; the invalid fixture was removed. File bookmarks may reset during the explicit reload. No generated audio signal was played and no fader/volume event was injected.

The output/capture underrun count stayed at zero. The final sampled application window was about 59.94 fps with a 19.10 ms maximum frame interval. This verifies the actual browser/mode/failure workflow, not audible known-signal LIVE continuity or scratch fidelity. Installed Python/native application payload hashes match the final tested build; the final build's test-only description cleanup required no additional application restart. Long source/dropout workloads, physical gesture/listening acceptance and occasional transition-frame stalls remain open.

## Progressive corner braking

The pinned native Debian 12 ARM64 build passes 139 Python checks and all required native/control/decoder/file/session suites. Mechanical regressions retain the prior startup, torque, momentum and unpowered energy checks, and add progressive load, bounded prolonged slowdown, smooth release and dissipative reverse/coasting behavior. A separate native engine check exercises independent per-deck braking, continuous capture/source travel, simultaneous record hold and reverse release, recovery and finite output. That same compute-only executable also passes on the physical GR-2 without opening audio devices.

The runtime was installed on the physical instrument. Protocol-driven application checks exercised a corner on each deck, independent motor recovery, five mixed pad/record contacts, cancellation on slide-away and cancellation when Settings opens. Sampled long-hold platter speeds were 0.6441 and 0.6694 of nominal; sampled recovery speeds were 1.0024 and 1.0006. These samples use the owner's different per-deck motor settings and report the implemented model, not measurements of a reference Technics. Physical display captures were inspected for visible pads and active pressure feedback. The finite run recorded zero underruns before/after and about 59.94 fps, with a final sampled maximum frame interval of 17.45 ms. Sources, geometry, parameter values, selected deck and motor states were restored. USB supplied no frames during this run; it establishes no known-signal continuity or audible fidelity result. Injected events bypass physical switches and the touch sensor; manual touch feel and listening acceptance remain open.

## Bidirectional platter hand control and direct rim trajectories

The complete pinned native Debian 12 ARM64 build passes 159 Python checks and all required native mechanical, trajectory, controller, release, decoder, file and two-deck session suites. New native fixtures exercise signed queued rim travel, exact angle conservation for their finite inputs, stationary hold, bounded overflow cancellation, delayed signed release, unchanged pitch under push torque, forward/reverse hand force, separate record/platter holds, slip transfer and motor recovery. The native platter-control executable also passes on the physical ARM64 processor without opening audio devices; that is compute validation, not a sensor/audio measurement. Python cases cover five mixed contacts, ownership/handoff, camera reanchoring, modal cancellation and geometry/quantization scaling.

Protocol-driven physical application force cases sampled Deck 1 at approximately +1.7011/-1.6923 nominal speed for prolonged FWD/REV holds, and Deck 2 at +1.5745/-1.5390 with its different saved mechanics. Recovery returned close to +1. These report the implemented model, not an original Technics measurement. That force script subsequently failed when attempting to read an unserialized platter phase; it is not an overall passing test. A separate application run exercised both signs of rim motion on both decks, independent record/rim holds and five mixed contacts, then restored motors, camera, selected deck and sound parameters. Under the final installed runtime this separate run passed with zero output/capture underruns, about 58.57 fps and a 23.12-ms maximum interval in its final sampled window. Injected events bypass the physical touch sensor; manual feel, exact physical angular readback and scratch listening remain open.

## Recurring USB receive stall: application mitigation and failed reliability gate

The physical instrument's USB receive counter and ALSA hardware pointer stopped together while playback continued. The PCM reported RUNNING with no available data and no reported input xrun; the RAM history had not reached capacity. Closing/reopening capture did not restore it. A controlled device reconnect resumed reception without restarting the application or clearing existing RAM. Native finite wrap checks still pass, but an actual full-length two-deck history soak has not been completed.

Kernel trace observations captured an empty ENODATA OUT completion, followed by no further audio OUT completions while feedback continued. The disabled receive endpoint had queued requests and no active request. Direct IDA MCP comparison of the installed and original modules identified differences in isochronous synchronization interrupt masking and request restart paths; static inspection alone does not establish a complete cause. The installed controller uses buffer DMA, so descriptor-DMA-specific remedies must not be assumed applicable. Driver binaries, recovered code and personal audio are excluded from project deliverables.

Keeping USB capture open across source selection was insufficient by itself: an earlier warm-handle run failed during its second cycle. Temporary CPU separation subsequently passed two switch cycles in 217.29 seconds, adding 10,473,792 USB frames with the same PCM owner/start time and nonzero fresh record samples. A following 600.09-second observation added 28,794,528 hardware frames without a stall or reported underrun. Those finite passes motivated the production placement policy but did not prove reliability.

The final application runtime automatically applied display CPU 2, capture CPU 1 and output CPU 3 on this four-core instrument; actual OS masks matched its processing_layout status. It began receiving without another device reconnect and preserved the PCM through two full cycles of shared USB, shared analog, two independent FILE playlists, mixed USB/FILE, and each safe cross-deck direction. Fresh recorded USB RMS after the cycles was approximately 0.13663 and 0.13458. All twenty phase progress assertions passed with zero reported underruns. The run's final all-values equality assertion failed separately because the owner moved the physical fader during the test; the owner confirmed that action. The new physical fader value was retained. This run must not be described as passing every restoration assertion.

The independent production reliability observation then FAILED at 251.25 seconds during rim/control workload. Its USB hardware pointer stopped at 16,024,416, again after an empty ENODATA completion. No output/capture underruns were reported. Processing placement and warm capture therefore do not resolve the USB freeze. A ten-minute earlier pass does not override this failure. The runtime's received-frame warning correctly distinguishes missing audio from a filled cyclic history; no automatic reconnect watchdog, persistent kernel change or driver replacement is included in the application payload. The following original-driver comparison supplies the subsequent instrument-specific remedy; broader USB reliability acceptance remains open.


## Original USB driver comparison and retained remedy

Correction, 2026-12-14: the historical selection below was not verified through
an overlay reset and boot-image load. It did not persist as claimed for future
boots. The boot image contains the other driver binary. "Original" below means
the alternative module already present in the kernel tree; its vendor-stock
provenance is not established. See the [new identity and freeze investigation](#unattended-file-freeze-and-usb-driver-identity--2026-12-14).

A reversible physical comparison loaded the original module already supplied with this exact kernel, while leaving installed files unchanged during the experiment. Its USB OUT synchronization interrupt remained enabled, unlike the failing override. A first ten-phase source cycle preserved frame delivery and restored application state, but failed the fresh nonzero-record assertion because host playback stopped during the reconnect. The owner confirmed and resumed playback. That first run is not an audio-continuity pass.

A subsequent two-cycle run completed in 219.61 seconds, adding 10,576,320 USB frames with the same PCM owner/start time throughout shared USB, shared analog, two independent FILE playlists, mixed USB/FILE and both safe cross-deck directions. Fresh recorded USB RMS after the cycles was approximately 0.08914 and 0.04989. Motors, sources, selected deck, playlist paths and non-fader sound values were restored. The independently operated physical fader was preserved; playback positions advanced during explicit LIVE/cue checks. No external test tone was added.

The original driver completed a concurrent 600.10-second hardware-pointer observation, adding 28,794,816 hardware frames with no receive stall and zero output/capture underruns. Both signed rim gestures on both decks, five mixed contacts and five Settings/deck-switch cycles passed twice during this comparison. Those application events bypass physical switches and the touch sensor. A separate 240-second trace reader counted 253,634 successful OUT completions and no ENODATA event; it therefore establishes no measured recovery from an induced missed transfer. The final steady display sample returned to about 59.94 fps with a 17.43-ms maximum interval. Zoomed-out gesture workloads also included roughly 42-fps windows; this does not establish all-view near-60-fps performance or scratch fidelity.

After that finite pass the original module was retained for future loads. The previous override was backed up and checksum-verified, removed from the module override directory, and the module dependency index regenerated. The already-loaded original module remained active, so retaining it caused no additional USB reconnect, application restart or RAM-history clear. Actual module selection and loaded source version were checked. The comparison rollback service is terminal, and the isolated tracing instance was removed. The application payload and installer do not install or distribute a kernel driver. No kernel image, USB gadget descriptors, boot parameters or sync/interval configuration changed.

For this tested kernel, the retained module is kernel/drivers/usb/dwc2/dwc2.ko.xz below /lib/modules/6.6.78-v8-fastgoodix+. Its decompressed SHA-256 is 070c46d5d1aa80971e350a5d0f572bfcb69f6b34f437e0d508c0289a4c1147ae. The previous override is preserved at /var/lib/cutglass-usb-driver-backup/dwc2.ko, SHA-256 41cce51deb1873f9b1b4eaf6dbe85dd0b12dcf22fce7c1fb5c34fb653a005d05, alongside a manifest. Maintenance rollback restores that verified backup to the manifest’s override path and regenerates the module dependency index; loading the restored override requires a controlled USB reconnect or later reboot. Do not copy these version-specific files onto another kernel or silently apply this system change from the app installer.

This comparison supports retaining the original driver on the tested instrument. It does not prove the synchronization-mask difference is the sole cause, unlimited USB endurance, recovery from every host/device interruption, actual full-history wrap at 42 minutes per deck, or artifact-free listening. Warm capture, received-frame warnings and processing placement remain application improvements; their earlier failed run remains recorded above.

## Three overview views, record markers and panel LEDs (2026-12-12)

The native Debian 12 ARM64 source build passes 159 Python checks, the native
DSP/graphics/control suites, all 76 release/handoff cases and the decoded-file
and two-deck session integration checks. Coverage includes WIN/FIL/MIX direct
selection, focused-deck retention in the combined view, fitting both chassis
across monitor layouts and record sizes, projected inverse touch geometry,
integer marker limits/persistence/linking, and vertical monitor bounds. The
launcher passes 150 checks (13 platform-dependent skips); its LED test proves
complemented big-endian encoding and exclusive-group updates preserving other
lamps. The checked LED integration patch applies to its recorded launcher base.

The source-built runtime and launcher were installed on the physical GR-2.
Protocol-driven checks exercised all three views, Settings, marker counts 0
and 8, all four monitor layouts, five independent record contacts and continued
four-contact ownership after releasing one. Capture sources and motor states
were preserved; the sampled audio underrun counter remained zero. These events
were injected into the application feed and bypassed the panel switches and
touch sensor. They do not establish physical button or finger operation.

Physical display captures were inspected: the combined view centers two full
chassis with Deck 1 on the left, full-opacity records, matching deck/monitor
colors and a selected outline/badge; the status indicator reads 1+2. Settings
contains the 0–8 marker card, and captured records show zero or eight evenly
spaced lines. Both vertical layouts stop after the top row and before the
lower enabled status area. PITCH, SPEED, STARTUP, BREAK and LEVEL fit on one
line. Corner SLOW buttons are absent. A settled sample reported about 53.5 fps,
with a 42.4 ms maximum interval in the rolling window; this is a finite UI run,
not a frame-rate or audio-fidelity guarantee.

Firmware LED output bits were recovered with IDA MCP and recorded in the
shared GR-2 hardware reference. Physical lamp identity, actual panel-driven
view/transport changes and five-finger alignment/independence still await
owner observation; they are not claimed from the protocol tests. The recovery
chord and shared Master/Phones paths retain launcher ownership.

### Owner confirmation and combined-view Shift selection

The owner subsequently confirmed the requested physical view buttons and LEDs,
Settings/Play indicators, touch alignment and five-finger independent release.
This closes those earlier acceptance gaps for the three-view implementation.
The shared hardware reference records the confirmed indicator subset without
extending that confirmation to every recovered LED output bit.

Shift+WIN and Shift+FIL now focus Deck 1 and Deck 2 in the combined view.
They retain the combined camera and MIX view indicator. Outside that view,
Shift+WIN retains its camera reset behavior. Added software coverage checks
held-record ownership, unchanged saved cameras, modifier-first release and
repeat suppression. All 160 Python checks and the complete native ARM64 source
build pass. The updated source-built runtime was installed and reopened on the
physical GR-2. Protocol-driven Shift+WIN/Shift+FIL checks preserve the combined
view, cameras, sources and motor states, with zero sampled underruns. Those
injected events bypass switches. The owner then confirmed on the physical
instrument that Shift+WIN and Shift+FIL focus the respective decks while
keeping both visible, closing the new chord acceptance check.


### Menu, camera and transport follow-up (2026-12-12)

All 193 Python checks and the complete native Debian 12 ARM64 source build
pass. New coverage checks Settings and browser Operator hierarchy, press-time
modifiers, frozen default-Yes load confirmation/cancellation, global deck text
colors, six additional palettes, independent combined cameras, matching clipped
hit geometry, progressive neighbor fading, source-preview expiry and feedback
rejection, explicit label targets, material tinting and pan inversion.

A native two-deck regression reproduces the receiving playhead's capture-frontier
latch with positive pitch, including both cross-deck routing directions and fast
upstream scratching. The previous nominal-speed release condition failed this
fixture. Recovery now depends on sufficient fresh captured audio; the independent
capture clock and Play state continue. These are synthetic engine measurements,
not confirmation of physical scratch feel or an owner replay of the gesture.

The actual decoder/worker/native-cache integration verifies successful new loads
stop and cue only their destination, failed loads preserve the active record and
transport, and seeks/repeat-policy edits preserve transport. Restored playlists
also load stopped. FILE Shift+Play resets to the record start while the saved cue
remains valid and can still be recalled.

The source-built application was installed and reopened on the physical GR-2.
Protocol-driven checks on the instrument exercised Settings deck changes with
navigation retained, Operator parent/enter behavior, browser bottom actions,
confirmation default Yes and No cancellation, independent focused combined
zoom/pan/reset, explicit label targets with real artwork previews, browsable
feedback choices, source-popup lights and delayed source activation. Device
captures were inspected for all six new palettes, neutral top parameter values,
colored deck labels/highlights, label previews and confirmation geometry.

Further instrument checks exercised independent Ruby/Cobalt vinyl colors and
previews and inverted pan direction, restoring the edited colors, pan framing
and inversion preference. Device captures show the colored records and one-pixel
combined divider without menu overlap. Sampled stream underrun counters remained
zero. These injected events bypass panel switches and touch sensors; earlier
owner confirmations remain limited to the controls and gestures recorded above.
No claim of unchanged transport is derived from the last visual run, during which
transport changed outside the scripted menu actions. Full new physical gesture
and listening acceptance remains separate from these finite workflow checks.


After the final stopped-restore update was installed, a two-second physical
status sample showed both restored playlists READY, Play off, and stationary
playheads at zero. Capture still advanced by about 96,800 frames per deck,
no stream error was reported, and sampled underruns remained zero. The display
reported about 54 fps during that finite sample. This checks application state
and capture continuity; it does not establish listening quality or timing limits.

## Resumed deadline and display investigation (2026-12-12)

The installed application's 27 Python files match the current source at
502e06c. No runtime update was installed for this investigation. An initial
view observation was followed by a failed gesture-point precondition and a
failed restoration equality check after values changed during the observation.
It is not a controlled passing run. The point selection was corrected to use
visible clipped record/rim geometry, and the owner explicitly left the controls
idle for a separate controlled run.

The controlled application-protocol run used the physical GR-2, two playing
independent FILE playlists (15 and 12 tracks), background analog capture and a
one-way cross-deck capture route. USB was inactive. Each phase had four seconds
of settling and twelve one-second status samples. Frame statistics retain the
application's rolling 240-frame window; they are not per-phase isolated frame
histograms. Audio means use differences in cumulative block/time counters.

| Workload | Sampled fps range | Largest reported frame interval (ms) | Mean shared audio render (ms/block) |
| --- | --- | --- | --- |
| Deck 1 view | 59.20–59.71 | 33.75 | 0.506 |
| Deck 2 view | 58.71–59.73 | 38.42 | 0.507 |
| Combined view | 57.98–59.17 | 42.07 | 0.516 |
| Combined, both records held | 59.91–59.99 | 21.34 | 0.356 |
| Combined, both rims moving | 24.30–49.48 | 84.50 | 0.515 |

Moving rims used simultaneous sinusoidal trajectories, 0.3-radian amplitude
and four radians/second phase progression, submitted approximately every
10 ms. These events bypass the touch sensor. Reported stream underruns stayed
zero throughout; the cumulative maximum render wall time remained 1.856 ms
and maximum successful-write gap remained 2.145 ms, below the 2.667 ms render
block duration. Those maxima predate the run and did not increase. Analog
received-frame counters advanced in every phase. This supplies no external
analog-output recording, known-source isolation, USB endurance or listening
result. The moving-rim slowdown reproduces a display performance problem; the
last sampled artwork/scope draw stages were approximately 27.07/12.01 ms.
Those stage samples do not establish which individual operation caused it.

The controlled run verified restoration of both decks' values, capture routes,
Play states, single/combined cameras, selected deck and scene view. All injected
contacts were cancelled, leaving zero held contacts. Playback positions advanced
and scratch trajectories deliberately changed source travel; positions were not
restored. No fader or shared-volume event was injected.

A separate compute-only `tests/session_benchmark.c` now measures the production
shared renderer, center-unity mixer and guard with two synthetic retained
histories. It opens no devices and changes no saved application state. All
three modes compile with the documented C11/O2 warning-as-error command and run
on the physical ARM64 processor. The app remained running; the probe used
normal scheduling on CPU 0. Each rate case warms eight blocks and times 160
128-frame blocks, excluding preparation and commit accounting. Thread CPU time
is reported separately from elapsed time. The transition mode resets both
pickup blends to their midpoint before each block; this is a sustained cost
probe, not an ordinary transition-duration measurement.

| Deck rates | DIGITAL elapsed mean (ms) | PHONO elapsed mean (ms) | Midpoint elapsed mean (ms) |
| --- | --- | --- | --- |
| +1 / +1 | 1.3841 | 1.5633 | 2.0860 |
| +1 / +3.83 | 2.6200 | 2.8176 | 3.9250 |
| +3.83 / −3.83 | 3.5182 | 3.9859 | 5.5290 |
| +11.73 / −11.73 | 7.0734 | 7.9330 | 13.3354 |
| +31.71 / −31.71 | 15.4563 | 16.3771 | 29.0029 |
| +63.83 / +1 | 14.6890 | 16.4548 | 28.5988 |
| +63.83 / −63.83 | 28.7499 | 30.0963 | 54.9685 |

Against the 2.667 ms block duration, the +1/+3.83 case exceeded budget in
57/160 DIGITAL blocks, 121/160 PHONO blocks and 160/160 midpoint blocks.
Every measured block of the faster paired cases exceeded budget. CPU means
were close to elapsed means: for example +3.83/−3.83 DIGITAL used 3.4623 ms
CPU versus 3.5182 ms elapsed; its sampled elapsed maximum was 5.0849 ms.
The paired extreme midpoint used 53.9718 ms CPU with a 65.8018 ms sampled
elapsed maximum. Scheduling delay alone does not explain these measurements.
These are new session-probe workloads and execution placement; they are not a
controlled regression comparison with the historical single-deck benchmarks.
No physical audio underrun or scratch-fidelity conclusion follows directly
from an isolated compute sweep. The shared-renderer deadline gate remains
open, including settled dual-deck rates, not only extreme pickup transitions.

All 193 Python checks and the native shared-session regression pass on the
development host. The new benchmark runs in DIGITAL, PHONO and midpoint modes
on both that host and the physical processor; host timing is not instrument
performance evidence. This change adds a diagnostic source and documentation,
without altering application rendering, sound, physical mappings or the
installer. No full release rebuild or new runtime installation is claimed.

## Unity/below reconstruction headroom (2026-12-12)

Source inspection found that the speed-bank blend is exactly zero for absolute
speeds at or below 1. The renderer nevertheless evaluated both neighboring
banks. It now evaluates the first bank alone in that range and uses the same
conservative second-bank support for capture-frontier/cache checks. The kernel,
phase grid, coefficients, amplitude, source travel, signed mechanics, latency,
maximum supported speed and above-unity path remain unchanged.

An instrument compute profile of the prior source counted 114,688 interior
bank evaluations and zero clamped-edge evaluations in its finite paired-rate
fixture. Thus those measured costs were not caused by an unexpected history
boundary. This instrumented run changes timing overhead and is used only for
path counts. Direct IDA MCP inspection of the source-built timing executable
confirmed the expected SIMD convolution loop. A coefficient-interpolation
prototype failed the existing 1e-7 equivalence check and was rejected; the
installed change retains the original phase-sum arithmetic.

Two alternating baseline/candidate compute comparisons ran on the physical
processor with normal scheduling on CPU 0 while the app remained running.
Each microprobe reconstructed 4,096 positions from a synthetic stereo history.
At +1x the baseline used 2,071.5/1,930.1 thread-CPU ns per sample; the candidate
used 929.1/963.4 ns. The printed output checksums matched for the finite
+1/+3.83/+63.83 fixtures. Above-unity costs varied without a systematic
improvement; those paths were not optimized by this change.

The production shared-session benchmark then ran all seven paired-rate cases
in each pickup mode on the physical processor, with the same normal scheduling
and CPU-0 placement as the earlier sweep. Selected elapsed means follow; these
are finite observations with concurrent application activity, not a fully
controlled regression score or an audio-delivery guarantee.

| Rates | DIGITAL mean (ms/block) | PHONO mean (ms/block) | Midpoint mean (ms/block) |
| --- | --- | --- | --- |
| +1 / +1 | 1.0186 | 1.2229 | 1.4391 |
| +1 / +3.83 | 2.3825 | 2.6496 | 3.6762 |

All 160 measured +1/+1 blocks stayed below 2.667 ms in each mode; sampled
maxima were 1.3669/1.4642/1.7597 ms. The +1/+3.83 cases still exceeded budget
in 10/70/160 blocks respectively. Faster paired cases remain over budget.
This increases low-speed headroom without closing the shared-renderer deadline
or clean-scratch acceptance gates.

The pinned native Debian 12 ARM64 source build passes all 193 Python checks,
the required native DSP/graphics/mechanics/session suites, 40 held-controller
and 76 release scenarios, and the actual decoder/file/replacement/two-deck
integration checks. The existing spectral suite also passes on the physical
processor: 732 signed passband cases, 312 alias cases and contiguous/wrapped/
clamped convolution equivalence, with unchanged acceptance bounds (worst gain
0.1325 dB, passband residual -89.11 dBr and alias result -89.71 dB). Those are
synthetic compute measurements, not new reference-turntable listening results.

The verified source-built bundle was installed on the physical instrument and
reopened through the launcher. File sizes/timestamps under data and userdata,
and the saved-preferences SHA-256, were unchanged across installation before
reopening. Both restored playlists reached READY with Play off, zero contacts
and zero reported stream underruns; subsequent status still showed those states
and advancing analog capture. The installed native library SHA-256 matches the
tested build: e57cc913fe0dbd9a4658ebc842c794cccd583ce0796bd4d142032e3b76e4d423.
The build provenance source lock matches the current source lock. Reopening
recreates temporary RAM histories and resets FILE starts under the existing
stopped-restore policy; this does not restore prior playback positions. No
panel mapping, shared-volume, USB driver or system audio setting was changed.
Physical touch feel, external audio, higher-speed deadline correction, moving-rim
display performance and the remaining endurance/capacity gates remain open.

## Shared source traversal for adjacent filter banks (2026-12-12)

The ARM64 retained-interior path now traverses the stereo source once for both
neighboring speed banks. Each bank retains its original phase accumulators,
four-lane grouping, double reduction and scalar tail. A lower bank starting
partway through a source vector rotates its accumulated lanes back before
reduction. The larger bank's outer taps still contribute. Kernel coefficients,
tap counts, phase grids, source support, source travel and parameter mappings
are unchanged; history boundaries and physical ring seams retain the separate
bank path. No new filter tables or render-time allocation are introduced.

The new required native `resampler_pair` suite matches the original path with
zero observed numerical difference in 3,780 signed DC/noise/impulse cases
across every adjacent bank, retained edges and ring seams. It also checks 21
small-kernel pairs with different phase grids, partial vectors and scalar-tail
overlap. The source-built suite passes on the physical processor; the same
suite passes host AddressSanitizer/UndefinedBehaviorSanitizer. These are compute
checks, not a sensor/audio measurement. Earlier prototypes that changed the
accumulation order are not part of this source change.

A finite physical microprobe, normal-scheduled on CPU 0 with the application
still running, measured +3.83x reconstruction at 6,848.6 thread-CPU ns/sample
versus 8,025.6 for the prior path. At +63.83x it measured 83,741.4 versus
95,221.3 ns/sample. The printed finite-fixture checksums match. The physical
shared-session probe then measured the following elapsed means in milliseconds
per 128-frame block (2.667 ms duration):

| Rates | DIGITAL | PHONO | Pickup midpoint |
| --- | --- | --- | --- |
| +1 / +1 | 1.0164 | 1.2537 | 1.4370 |
| +1 / +3.83 | 2.1525 | 2.4349 | 3.1839 |
| +3.83 / −3.83 | 3.0161 | 3.6324 | 4.7082 |
| +63.83 / −63.83 | 24.4391 | 24.6611 | 46.9759 |

The +1/+3.83 DIGITAL case's 160 measured blocks all fit, with a sampled
2.5070 ms maximum. The corresponding PHONO case still exceeded budget in
21/160 blocks; its sampled maximum was 2.9853 ms. Both fast decks and the
midpoint cases remain over budget. These retained-interior compute probes
exclude device I/O, touch, file-worker contention and the slower boundary
fallbacks. They do not prove clean delivered audio or resolve scratch fidelity.

The complete pinned native Debian 12 ARM64 build passes 193 Python checks,
the new exact-equivalence suite, the existing spectral/DSP/graphics/mechanics/
session suites, all 40 held-controller and 76 release scenarios, and the actual
decoder/file/replacement/two-deck integration checks. Existing spectral and
trajectory bounds remain unchanged. The verified build is staged rather than
installed while the current physical session's history/memory observation
continues. At the last observation both receive counters were still advancing
and reported underruns remained zero; full capacity had not yet been reached.
This is not a full-wrap, retained-audio, USB-endurance or 2-GiB acceptance pass.

## Physical capacity wrap, sampled retention and shared-bank installation (2026-12-12)

Before installing the shared-bank change, a read-only observation of the running
unity-optimized build continued through both actual history capacities. Each
deck's capacity was 120,960,000 frames (2,520 seconds at 48 kHz). At completion
the receive counts were 121,084,928 and 121,085,196. The observation itself ran
1,865.20 seconds from a session already containing about eleven minutes of
capture. It did not restart or resize the histories. Sampled routes stayed
Deck 1 from Deck 2 and Deck 2 from analog, with FILE selected on both decks.
Checks around the run showed both independent playlists READY and stopped;
transport and cache-preparation state were not continuously asserted. USB was
inactive. This tests background capture and full cyclic allocation, not two
playing FILE decks under worst-case scratching.

Across 1,635 samples, peak observed app RSS was 4,454,524 KiB (about 4.25 GiB)
and minimum system available memory was 2,508,468 KiB (about 2.39 GiB). Reported
output/capture underruns stayed zero. These results belong to the physical
8-GiB instrument and native-library SHA-256
e57cc913fe0dbd9a4658ebc842c794cccd583ce0796bd4d142032e3b76e4d423.
They do not establish the 2-GiB tier's allocation or pressure behavior.

After the wrap, a separate read-only process-memory observer compared sixteen
0.1-second retained windows: four epochs per deck, each in raw and groove
planes. Live session identity, native layout, capacities and receive counters
were cross-checked before sampling; each read checked availability before and
after the copy. Source-derived ABI offsets and direct IDA MCP symbol inspection
supported the binding. The app was not paused and no PCM/input device was opened
by the observer. No raw audio was saved.

All sixteen windows remained byte-identical across a 20-second wait while
receive counts advanced from 136,208,512/136,208,788 to
137,229,440/137,229,772. Deck 2's eight windows were nonzero, with RMS spanning
approximately 0.00005109–0.00041837; Deck 1's eight were silent. Two deliberately
expired references were rejected by the observer's epoch checks. Those checks
belong to the observer and do not test the application's history-recall or
input-loss cancellation paths. This supplies finite sampled retention evidence
after a real wrap, with a silent-deck limitation; it is not an exhaustive audit
of every retained frame or a known-source audio-quality result. Simultaneous
decoder/cache replacement pressure and known-source retention on both decks
remain open.

The already-validated shared-bank build from e5f2d2d was then installed and
reopened through the launcher. Saved data file sizes/timestamps and the saved
preferences hash stayed unchanged across installation before reopening. Both
playlists reached READY and remained stopped, with zero contacts and zero
reported stream underruns. A subsequent status sample showed continuing capture
on both decks. The installed native library matches the tested bundle:
d3d65be9534fb0d7d016fd65824256e5ad5c6e12aa915ce0989a1c74b55a1951.
Reopening recreates RAM histories, so the prior full-capacity result must not be
presented as a full-capacity pass of this newer build. No further long audio
observation is running from this batch. Higher-speed deadlines, USB endurance,
cache-replacement pressure, external audio and reference listening remain open.

## Explicit benchmark placement and output-CPU comparison (2026-12-12)

The runtime status confirmed display CPU 2, capture CPU 1 and output CPU 3.
Earlier compute-only session probes were pinned to CPU 0. Their measurements
remain valid for that placement, but must not be used as measurements of the
configured output worker. The cause of the per-CPU timing difference was not
established; this is not evidence of a hardware defect or an interrupt-latency
root cause.

`tests/session_benchmark.c` now accepts `--cpu N` and `--blocks N`, verifies the
requested Linux affinity, and prints its actual mask and scheduling policy/
priority. It rejects malformed counts, unsupported placement and CPUs outside
the inherited allowed set. Each timed case checks completed source travel,
gain and boundary state, and prints a PCM checksum computed
outside the timed interval. The default 160 measured/eight warmup blocks and
production signal paths are retained.

A fresh build of that probe used the current production engine source, without
the temporary threading prototype. It ran on the physical processor while
Cutglass remained running, with both FILE decks stopped at the initial and
ending checks. All runs reported normal scheduling (policy 0, priority 0).
All seven DIGITAL per-case PCM checksums matched between CPU 0 and CPU 3.
Selected elapsed means in milliseconds per 128-frame block follow:

| Rates | CPU 0 DIGITAL | CPU 3 DIGITAL | CPU 3 PHONO | CPU 3 midpoint |
| --- | --- | --- | --- | --- |
| +1 / +1 | 0.9975 | 0.2288 | 0.2770 | 0.3251 |
| +3.83 / −3.83 | 2.9307 | 0.6077 | 0.7335 | 0.9802 |
| +11.73 / −11.73 | 5.8263 | 1.2702 | 1.4847 | 2.2646 |
| +31.71 / −31.71 | 12.7150 | 2.7671 | 2.9867 | 5.3126 |
| +63.83 / −63.83 | 22.8459 | 4.7307 | 4.8859 | 9.6884 |

Against 2.667 ms, paired ±3.83x on CPU 3 had zero over-budget blocks in all
three modes (160 per mode), with sampled maxima 1.0519/1.2335/1.5147 ms.
Paired ±11.73x had none in DIGITAL/PHONO and one in midpoint (2.7980 ms
sampled maximum). Paired ±31.71x exceeded budget in 113/149/160 blocks;
paired ±63.83x exceeded it in every block in every mode. At the latter rate,
CPU-3 thread-CPU means were 3.7413/3.8937/7.6721 ms: those extreme costs are
not explained solely by preemption. The DIGITAL high-rate synthetic tone is
outside the output passband and strongly rejected; trajectory/gain checks
ensure its reconstruction work is still active. The checksums compare the
fixture, not general signal fidelity.

The CPU-3 probe is a separate normal-policy process sharing that CPU with the
application's FIFO output worker. Its elapsed/CPU difference therefore must
not be interpreted as the application's own render-lock wait or PCM deadline
context. Read actual `audio_timing` and stream counters for delivered workload
acceptance. The ending application status reported zero underruns, zero
contacts and both playlists stopped. No audio device was opened by the probe.

A temporary helper-thread prototype also produced matching serial/parallel
PCM, stems, transport and capture clocks over 720 synthetic blocks across
pickup modes, both causal capture routes and worker restart. In a separate
32-block CPU-3/CPU-1 experiment it reduced some heavy independent-deck costs,
but common cases gained little or slowed, and extreme paired rates still
missed budget. That prototype was not added to the application. This revision
changes diagnostic source and documentation only; the installed native library
remains d3d65be9534fb0d7d016fd65824256e5ad5c6e12aa915ce0989a1c74b55a1951.
The revised probe compiles with C11/O2 and warnings as errors on the development
host and native Debian 12 ARM64 builder. Host runs exercise both pickup options;
physical runs cover all modes, affinity enforcement, invalid arguments and
active-fixture checks. No new runtime package or full release rebuild is
claimed for these diagnostic-only changes.

## Theme-integrated pressings (2026-12-12)

Theme selection now derives original label artwork and vinyl material from the
saved palette and deck index. Nine themes provide 18 distinct procedural label
compositions, with independent catalogue titles and A/B deck identity. Artwork
colors are coordinated with the whole theme, independently of UI deck colors.
The standalone label, label-target and vinyl-material pickers are removed.
Legacy selections cannot override a restored theme. Both actual pressings are
previewed from the performance texture cache in DISPLAY Settings; all label
textures are prepared before session_start. The existing world-sized quad,
spindle, printed radius and record-angle path are retained.

Validation:

- 195 Python tests passed, including every theme/deck restore, legacy appearance
  migration, unique artwork hashes, transparent spindle/border, unchanged
  projected centers, selected-deck identity, palette text/focus contrast,
  cached previews and preservation of nonvisual controller state.
- The complete pinned Debian 12 ARM64 source build passed, including native,
  decoder, file/session integration and packaging checks. The final package
  SHA-256 is fa6b5a6d7228cc2abf7517556b5648e3b45806ec0add7809b30c4bad393c6a97.
- Software rendering/workflow inspection covered both records in the combined
  performance view and actual-record Settings previews across all nine themes.
  Linked theme changes retained distinct deck labels. Parameter values,
  source choice and geometry were compared immediately before/after each
  theme edit and remained unchanged. Ornament placement was adjusted to keep
  label titles clear. Classic and Ember detail text contrast was increased.

These are source/build and software UI checks. They do not establish physical
display/touch/control behavior, audio fidelity, latency, timing or scratch
realism. No physical instrument update or acceptance was performed; previously
postponed audio work remains postponed.

## Dark themed chassis and black-vinyl override (2026-12-12)

The deck chassis now uses its own theme's `panel` color: the darker background
of an unselected Palette card. Focus does not change this surface color. The
existing theme-specific vinyl materials and label artwork are retained.
DISPLAY → ALWAYS BLACK VINYL is a saved, app-wide override, OFF by default.
It applies to both records independently of VISUAL SCOPE, retains themed
labels/chassis, and affects the Settings record previews as well as performance.
Turning it off restores each deck's existing theme material.

196 Python checks passed, including global override synchronization, independent
themes, restore/default handling and unchanged nonvisual parameters. Software
UI checks covered all nine themes with both records, override on/off and actual
Settings previews. Rendered pixels on both chassis surfaces matched the theme's
`panel` RGB exactly in the combined view. Label identity, source, parameters
and geometry were retained while toggling the override. These rendering and
workflow checks are non-authoritative for instrument behavior; no physical
instrument update/testing or audio-fidelity acceptance is claimed.

The complete pinned native Debian 12 ARM64 build, required integration tests and
packaging passed for this revision. Final package SHA-256:
999eac69062f81da0d5b539323d103dd3c9a5ad3a6c61c308dbd513122252eba.
The saved ON override reopened on both decks with their themed labels retained;
turning it OFF restored the original theme materials. No instrument update was
performed.

## Silver Reference chassis / Heritage vinyl (2026-12-13)

SILVER implements the owner's chosen original Silver Reference chassis with
the later Silver Heritage record finish. Brushed aluminium, cached sculpted
FWD/REV caps, an angled strobe aperture and read-only pitch feedback use the
existing world geometry. The records have fine grooves, quiet track bands,
broad fixed sheen, warm rust/sage paper sleeves and an original continuous-
stroke lowercase wordmark. All artwork remains original procedural source.

SILVER is the default for new/invalid preferences. Valid saved palettes are
preserved; select SILVER explicitly to change an existing deck. The other nine
palettes remain available. Existing linked/individual visual scope, distinct
deck sleeves, black-vinyl override, record sizes, spindle, input routing,
transport, scratch mapping and held-pad feedback are retained.

The red light field uses lamp distance, beam direction and bevel normals while
preparing the static rim texture. Rotating dots read a prepared angular color
table; the illumination remains fixed in world space. No light simulation or
texture generation is added to the audio path or per-frame material preparation.
The same three record/tint texture pairs and shared chassis texture are reused;
the two extra label textures plus lighting/mesh tables add less than 0.5 MiB
of persistent artwork/buffer storage.

The GPU chassis mesh omits metal hidden by the opaque platter. Software SDL
renderers instead use four cropped, overlapping copies; this avoids the higher
cost of software triangle rasterization and prevents fractional-copy seams.
World artwork uses fractional destination copies with source cropping before
large scaling. Rotated labels are clipped with interpolated UVs. These fixes
retain the original camera mapping and keep surfaces/labels visible when all
of their original corners leave the viewport, including the 400% zoom check.

Validation:

- 202 Python checks passed, including cached silver draws, unchanged projected
  spindle/camera state, sleeve transparency, cropped fractional coordinates,
  rotated-label UV conservation, software copy coverage, preferences, menus,
  independent touches and existing control behavior.
- Native graphics checks passed with warnings as errors: chassis bounds/UVs,
  rim geometry, red-facing versus neutral metal, fixed illumination at different
  platter angles and the existing scope/record-size assertions.
- Actual software-rendered application scenes were inspected in combined,
  single, zoomed-out and panned views, plus close-ups at 140% and 400%. The
  browser study also passed framing/angle interaction and narrow layout checks.
- The complete pinned native Debian 12 ARM64 build passed, including all 202
  Python checks, native tests, decoder/file/session integration, packaging and
  installer verification. The package's recorded source lock and renderer
  sources were compared with the current checkout and matched. Package identity:
  `0d89fd3401a64e0b52e8dcebe638726a9f818a0dfec15cee65e5a45c187988a4`.
  Archive SHA-256:
  `2dd3af16c0ee02fe4577bfd17b03571578017da78fc45d77c97ff3199be09f4a`.

Performance evidence is limited to desktop fixtures, not the instrument.
An interleaved 32,000-call native dot-drawing probe measured approximately
22.6 us before and 18.8 us after the lookup/dot-size changes. A later software
application sample with black vinyl measured median frame costs of 9.77 ms
(combined), 10.99 ms (single), 7.54 ms (zoomed out) and 8.38 ms (panned/zoomed).
Background load and renderer differences limit comparisons. These observations
do not establish negligible overhead, a frame-rate budget, audio deadlines or
other timing behavior on the physical GR-2. Instrument performance, display,
touch and appearance acceptance remain open. No physical update or testing
was performed; the previously postponed audio work remains postponed.


## Shared chassis, scratch markers and pitch touch — 2026-12-13

All ten palettes share the refined chassis geometry, metal FWD/REV caps,
screws, fixed red lamp and live pitch thumb. Nine additional 1024×600 RGBA
chassis caches cost about 21.1 MiB beyond the previous Silver cache. They are
prepared before audio starts; palette switching does not generate textures.
The chassis draw path is shared, with idle button overlays removed. Scratch
marker geometry uses a preallocated native batch; the original thin Line
retains its phase and extent. The other four styles are Stripe, Arrow, Dot
and Tape. Settings renders actual cached record previews.

The chassis pitch fader has independent per-deck contact ownership and
projection/clipping matching its artwork. Camera, modal or range changes block
existing pitch captures until a fresh gesture. The global mixer overlay is
still read-only. Saved per-deck ±8%/±10% limits apply to touch and encoders;
widening preserves pitch, narrowing clamps only out-of-range values. The native
engine accepts both limits. Visual linking does not copy pitch/range.

219 Python checks pass, including modal apply/cancel, press-time modifiers,
marker persistence/linking, pitch endpoints/centre, cancellation, deck ownership,
clipped targets, camera/range changes and range restoration. Native graphics
checks cover all five marker shapes and triangle winding, plus retained lamp
and cap pixels across palette recoloring. Native engine checks cover ±10%
and hard bounds. The session capture integration fixture now waits for fresh
source samples with a bounded deadline instead of assuming a fixed 10 ms sleep;
its route-isolation assertions remain intact. Actual software-rendered scenes
were inspected for all ten palettes in the combined layout.

These are software and source-build checks. No physical instrument update,
touch validation, audio fidelity or instrument performance claim is made.
Physical acceptance and the paused audio work remain open.


Settings help uses a two-second idle deadline on the focused setting or marker
chooser. Each card also has an immediate ? target. A visible popup has no
expiry: touching its body dismisses without editing underneath, while encoder
interaction dismisses and continues normal editing. Held contacts/buttons,
category navigation, calibration and confirmation suppress automatic help.
Coverage requires every Settings key to have function text and values/range;
checks verify delay, persistence, dismissal, unchanged settings on help touches,
context changes, marker drafts, input-loss cleanup and Settings-only visibility.
The rendered pitch-range popup was inspected at 1024×600.

A desktop software-renderer comparison for the dark CLUB palette measured median
frame costs before/after of 9.67/9.04 ms combined, 10.85/12.64 ms single,
6.66/6.99 ms zoomed out and 9.10/9.86 ms panned. These sequential samples are
sensitive to background load and show that software texture compositing can
cost more than flat fills. They do not prove a negligible instrument cost.
The production renderer reuses cached chassis textures and the existing mesh;
no per-frame material/lighting generation or new audio worker was added.


The complete pinned native Debian 12 ARM64 build passed with all 219 Python
checks, native/integration checks, decoder build, packaging and installer
verification. Packaged renderer/control sources and the recorded source lock
match this checkout. Bundle identity:
`fe73b6feb7e2c0e8a1342f372a2b6ad1236339b8a08de8da5465eec9ca03e72a`.
Archive SHA-256:
`a2b2a1cef314c2658161f6cd9de0e34adcf38192dcdfda76407b6e028f17042e`.


## Compact, explicit Settings help — 2026-12-13

The owner found the original help too large and repetitive, then chose explicit
? help only. All idle-triggered behavior has been removed. No focus, value edit,
context change, Settings reopening or deck change opens help automatically.
The marker chooser has an explicit ? button too. Visible help still has no
expiry and dismissal touches cannot edit controls underneath. Opening help for
an already edited parameter keeps its edit mode.

The card is 376×156 (about 25% of the previous area), uses scale-1 text, and
anchors above/below the selected Settings card without covering its value.
Chooser help sits below the record previews. Draw and dismiss targets share
the same rectangle. All descriptions use at most three wrapped lines and
explain the practical effect. Current values and choices/ranges remain, with
factory defaults for parameters. Actions such as file selection, calibration
and view reset have no invented default. Numeric defaults reuse the same
formatter as current values; recording-input defaults account for deck identity.
AGENTS.md now specifies explicit opening, compact layout and the writing rules.

Software checks cover no automatic opening at any idle duration, persistence
until interaction, safe dismissal, explicit reopening, edit-mode preservation,
marker-draft help, default values, action exclusions, help-text fit and focused
card visibility. The owner then authorized the focused physical update/checks below.


Pitch follow-up: the reported top-bar mismatch was withdrawn after the owner
identified that the other deck was focused in the combined view. Existing
selection and per-deck range behavior are retained. The additional requested
range behavior is implemented: changing 8% to 10% multiplies the affected
deck's pitch by 1.25, and changing back multiplies it by 0.8. The fader's
normalized position stays constant, zero stays zero, and the other deck stays
unchanged. Tests cover signed values, both limits, exact native parameter
publication, Settings touch activation and per-deck isolation. These verify
parameter/control behavior, not audio fidelity or physical response.


### Focused checks on the physical GR-2

The owner explicitly authorized physical testing. The verified runtime was
installed through the versioned installer after a controlled application stop;
its saved-data snapshot was unchanged by installation. The existing launcher
remained running and reopened the application. Playlists reopened ready and
stopped; sources, saved audio and other user data were retained.

Checks used protocol events through the existing launcher feed on the real
instrument, with GPU-rendered screenshots and native session telemetry. They
are not manual finger, encoder-feel or listening acceptance:

- After eight idle seconds, help remained closed. Explicit ? opening produced
  the compact popup; its screenshot was identical eight seconds later. After
  dismissal, the screenshot again matched the closed state after eight seconds.
- Deck 1 pitch changed +4% → +5% when changing its range 8% → 10%; Deck 2
  changed -4% → -5%. The other deck's pitch stayed unchanged each time. Range
  ticks and the selected-deck readout were captured before/after. Prior pitch
  and range values were restored afterward.
- With Play briefly enabled, reported native motor rates reached 1.050329 and
  0.950203 against expected 1.05 and 0.95 (33.33 RPM). These are native engine
  measurements on the instrument, not measurements of audible pitch accuracy,
  DAC fidelity, latency or real turntable mechanics. No output underruns or
  application errors were reported during these finite checks.
- Settings rendering stayed near 60 fps. Full combined-deck rendering exposed
  a remaining performance issue: samples were around 36–40 fps. A same-fit
  comparison averaged 48.8 fps for the previously installed runtime versus
  36.0 fps for the new runtime; however, inspection showed that the previous
  runtime used black records while the new PLUM palette used colored records.
  This is not a like-for-like material comparison and must not be presented as
  an isolated regression measurement. The current build with ALWAYS BLACK VINYL
  enabled averaged 56.33 fps / 15.58 ms draw time over eight status samples,
  versus roughly 36–40 fps with colored vinyl. The preference was restored.
  The additional colored material pass remains an optimization target.
  Background decode work and scheduling further limit sequential comparisons.
  Temporary isolated draw-path probes did not establish a clear graphics-call
  fix and were not incorporated into source.

Profiling revealed repeated Overview transform calculations. A small bounded
cache now retains the exact affine projection constants for each calibration,
record size, zoom and pan. It adds no Geometry instance fields and invalidates
naturally through its argument key. All 226 software checks pass, including
projection equivalence against the original expression and camera changes.
An interleaved physical probe measured 36.25 fps without this cache versus
36.78 fps with it: a modest improvement, not a resolution of the performance
issue. Do not claim negligible instrument overhead or completion of the frame
budget. The broader audio/fidelity and soak agenda remains paused.


The final pinned Debian 12 ARM64 source build passed all 226 Python checks,
native graphics/engine/session checks and decoder/file integration. Installer
verification passed; the package's recorded source lock and renderer/control
sources exactly match the checkout. Final bundle identity:
`0eda53aae78c1ac53149efcd3be92d6e879bfc945302de82b35ffe9cce3fc3c2`.
Archive SHA-256:
`fb09f6ae6f7e9d18a9b6a25f62167676868366a2698c1fecedad4136de7fabd1`.
The final package was installed and reopened on the physical instrument, again
with the saved-data snapshot unchanged by installation. Automatic help remains
removed. Manual reading comfort/finger acceptance is recorded separately from
the protocol-driven checks above.


### Physical readability revision

During manual review, the owner found the 376×156 / scale-1 popup too small
and insufficiently distinct from the Settings cards. The revised popup is
400×238, uses scale-1.5 text, a contrasting blue outline on all four sides and
a tinted HELP header. It moves to the adjacent column when there is not enough
room above/below, keeping the focused card visible. The same ? now toggles an
open popup closed; the press/release capture retains the toggle result so the
release cannot reopen it. The header's ? and body tap also close it safely.

Fractional font geometry already works in the accelerated renderer. Its
software fallback now rounds destination rectangles while retaining glyph
spacing. All 228 software checks pass, including fractional text geometry,
compact bounds/text fit and repeated ? toggling for cards and the marker chooser.
The medium popup was installed on the physical instrument from a verified
source build after all 228 software and native/integration checks passed.
The owner then accepted its size and styling on the physical display.


The owner accepted the medium popup's size and styling on the physical display
("good for now"). The remaining placement request centers it within the Settings
card area, leaving the category sidebar clear; covering other cards is allowed.
Tests verify that content-area center rather than full-screen centering.


Final centered package: all 228 Python checks, native tests, decoder/file/session
integration, packaging and installer verification passed. Package source-lock
and UI files match the checkout. Final bundle identity:
`1732b2c954f730c8822323b0fb39d6cf70f97be128d886311472624e022de2fd`.
Archive SHA-256:
`c95307bed9987af9d4a013cfc168b81f561f9ba7deb18819b0a0516284e788da`.
This package is installed on the physical GR-2 with saved data preserved.

Final protocol-driven checks on that installed package verified the blue
outline at the expected content-centered rectangle (center 610,307), ? open/
close toggling including release, the header close target and no reopening after
eight idle seconds. All deck parameter values remained unchanged by help
interaction and output underruns remained zero. The centered GPU screenshot
was inspected. The accepted medium size/style is retained. The colored-vinyl
rendering cost noted above remains open; no additional physical fidelity or
manual pitch/finger-feel acceptance is claimed.


### Larger physical help text

After the medium version, the owner requested another increase because reading
was still difficult on the physical display. The popup is now 520×286 with
scale-2 main text (14 pixels) and a scale-1.5 footer. Its outline, HELP header,
content-area centering, explicit-only opening and ? toggling are retained.
Copy and wrapping remain brief; the larger box provides space for current and
meaningful default values plus all choices without clipping. This supersedes
the earlier 400×238 sizing preference.


The larger layout passed the complete pinned Debian 12 ARM64 source build,
including 228 Python checks, native tests and decoder/file/session integration.
A final punctuation-only font correction added comma and semicolon glyphs so
help copy does not render them as question marks. That source update was
validated incrementally in the same pinned builder: all 229 Python checks and
the two-deck application drawing/integration check passed, and rebuilding the
unchanged native engine produced a byte-identical library to the full build.
The final package's source lock and UI files match the checkout exactly.

Final larger-help bundle identity:
`bd5eaf7c73da5c230824d01d2884b5d0e9d9f754da1682038d4241af6904a3f6`.
Archive SHA-256:
`6104fe1b726c90effdf6bee2221d41c9fa4b1108d23537972ae3535edbb138c9`.

This verified package was installed and reopened on the physical GR-2 with
saved data unchanged by installation. Device screenshots confirm the larger
14-pixel text, correct punctuation and 520×286 outlined content-centered box.
Protocol-driven checks again passed ? open/close toggling, header dismissal,
no reopening after eight idle seconds and unchanged deck parameter values.
Output underruns remained zero. The popup is left open for later owner review;
manual acceptance of this latest size remains separate from these checks.


## Single-batch colored record surfaces — 2026-12-13

Accelerated renderers now use one 4096×2048 atlas for each cached record size,
containing byte-identical copies of the original world and neutral pressing.
A preallocated native surface batch draws black records with six vertices and
colored records with 54. An inscribed hole skips the hidden opaque interior;
a small original-world patch retains the spindle. Two-texel margins retain
the original base beneath filtered record edges. A circumscribed octagon and
trimmed world bounds skip transparent corners without cutting visible pixels.

Requested GPU texture storage stays 32 MiB per size / 96 MiB across the three
cached sizes. The atlas and its temporary 16 MiB preparation square are built
before audio starts. Only 54-vertex buffers (1080 bytes per deck) are added to
the UI geometry cache. Palette changes use vertex colors; no textures are
regenerated during playback and no audio callback code changes. Software and
smaller-texture renderers keep the previous layered path. Texture-allocation
failure also falls back; failed uploads release their partial texture first.
The rendering status identifies atlas/layered/mixed operation.

Validation:
- 232 Python checks passed, including one surface draw for all vinyl colors,
  equal requested texture storage, no render-time texture allocation, camera
  preservation and software/allocation-failure fallback.
- Native graphics checks compare every atlas pixel against both original
  images for 7/10/12-inch records. They verify UVs, winding, tint/black paths,
  bounds/invalid inputs and preservation of the original base for filtered
  samples. All nontransparent pressing samples remain inside the new mesh.
- The complete pinned Debian 12 ARM64 build passed native, Python and
  decoder/file/session integration checks. A subsequent BRAKE label correction
  and its existing integration expectation were validated incrementally in
  the same builder: 232 Python checks and application drawing/integration
  passed; rebuilding the unchanged engine produced a byte-identical library.
- The verified package was installed on the physical GR-2 with saved data
  unchanged by installation. The reported active surface path is atlas.

The first exploratory samples were discarded because camera/motion state was
not sufficiently controlled. The retained physical A/B trial used two PLUM
colored records, stopped transport, identical combined-fit framing, interleaved
old/new drawing intervals, and checks that the controls/cameras stayed fixed.
The original layered path averaged 39.33 fps / 19.82 ms draw time; the new native
batch averaged 51.75 fps / 17.00 ms (about 32% higher frame rate). Both drawing
paths ran in the same process, with legacy and atlas textures retained solely
for comparison. Requested production texture storage does not include that
diagnostic duplication. Full-screen screenshot RMS difference was about 0.20
8-bit channel levels; sampled texture bytes and color choices are unchanged.
The small raster differences are consistent with GPU UV/sampling rounding;
visual inspection found no change to palette, sleeves, spindle, lamp or rim.

The installed production build was then exercised on the real instrument:
- Two colored records stopped: 59.06 fps average / 14.84 ms draw time.
- Both decks playing: 51.81 fps average / 16.51 ms draw time.
- Black override, stopped: 56.86 fps average / 15.50 ms draw time.
- Zero reported output underruns and no application errors during these finite
  samples. Background decoding and scheduling affect comparisons; this is not
  a universal or steady 60-fps guarantee or an audio-fidelity/latency result.
- Protocol-driven held-record pan reanchored without native source travel.
  400% zoom and panned groove crops rendered correctly with the existing
  half-screen clip boundaries. These checks do not substitute for manual
  finger/encoder-feel acceptance. Saved palettes, cameras and controls were
  restored afterward; the broader fidelity/soak agenda stays paused.

The stop-time header and documentation now say BRAKE rather than BREAK.
Final bundle identity:
`80273ec220437327ab394cce40f702a60d6d58e952b550e73cbe974e411d9978`.
Archive SHA-256:
`ea255f325a225642aa43e5afcc8e1da4204d79753275052d526a25045a9a1fcb`.
Packaged UI files and the recorded source lock match the checkout exactly.
The BRAKE label was inspected on the physical display after the final install.


## Combined-view overlay transparency — 2026-12-13

The owner reported fading toward black instead of seeing through the overlays.
The combined deck scene was clipped to camera-fit space, excluding monitor
lanes and lower readouts. SDL group opacity itself passed its existing numeric
blend regression; the missing underlying artwork caused the dark result.

The source now retains the original camera-fit slots but extends the matching
draw/contact viewports beneath overlays to the display edges, keeping the same
inter-deck boundary. Strobe drawing receives the full display bottom and pitch
hit bounds match the extended viewport. Existing materials, compositing pass
count, texture storage and audio code are unchanged. Extra visible draw area
has not been profiled on the physical instrument.

A software SDL pixel regression exercises the actual combined draw orchestration
with synthetic deck backdrops and overlay content. It failed eight subcases
before the fix (zero/half opacity in HORIZONTAL, VERTICAL LEFT, VERTICAL RIGHT
and OFF layouts), exposing background rather than deck color. Afterward all
12 layout/opacity combinations pass, including full opacity and both decks.
The established group blend/exception restoration regression also passes.
A separate contact regression pans actual record hit geometry under horizontal,
left/right vertical and bottom overlays, checking the owning deck, unchanged
encoder focus and release. Existing camera tests retain focus-only edits,
inverse transforms, reanchoring and split clipping.

The complete host Python suite passes 234 checks. This is software rendering and
routing evidence, not physical touch, audio or instrument performance acceptance.
No native ARM64 release build, package installation or physical test was run;
the last installed build remains the one recorded in the preceding atlas entry.
Source checksums and the committed source-only export are refreshed for this
correction. Remaining physical acceptance and broader audio work stay open.


## Contextual performance control guide — 2026-12-13

Implemented app/control_guide.py and connected it to Shift+MAC in the three
performance views. The guide models all 30 physical controls with printed and
functional labels, distinct physical shapes, current view/focus/LIVE-FILE context,
live values, Shift alternatives and a readable selected-control explanation.
SHOW SHIFT is a preview only. Inspection cannot operate transport or the record;
explicit navigation reuses the physical view/menu handlers. Physical controls
remain live. Guide contacts retain press-time action/modifier ownership, and
close/cancel/input loss prevents stale navigation. Existing held record contacts
can continue and release independently. Settings/browser panel Help is retained.

Nine guide checks pass. They exercise every view in both source modes, exact
physical-control coverage, top/right assignment consistency, both Shift layers,
all selected descriptions' text bounds, live physical control paths, fader,
shared navigation, cancellation, independent contacts and input-loss handling.
The complete host Python suite passes 243 checks. Software SDL normal/Shift
screenshots at 1024×600 were inspected for layout, distinct control shapes,
labels, readable explanation and the two-column/four-row bank arrangement.

The guide replaces scene/waveform rendering while visible and adds no artwork
texture or audio-callback work. These are source/design observations, not a
physical performance measurement. No native ARM64 package build or physical
instrument update/testing was performed for this source change. Device reading
comfort, touch feel and performance remain unverified. The installed bundle
remains the previously documented atlas build; the overlay and guide source
fixes are not installed. Source checksums and source export are refreshed.


## Themed guide, revised encoders and physical update — 2026-12-13

The owner requested palette-matched guide styling, then consolidated performance
controls. ENV now toggles 33⅓/45 RPM once on release. RIGHT1 is input gain and
Shift+RIGHT1 previews input source; RIGHT2 is unassigned. RIGHT3 is horizontal
PAN with Shift for vertical PAN, RIGHT4 zoom, RIGHT5 opacity and RIGHT6 SLIP
with fine adjustment on Shift. Record mass stays Settings-only. Source selection
retains delayed preview/application and native feedback rejection. The guide,
full control reference, Settings hints and ordinary panel-map Help were updated.

The guide uses the focused palette/accent in all ten themes. SILVER has a light
metal surround, warm dark display and coordinated controls; PAPER remains light.
Inspection never activates the drawn control. The explicit USE THIS BUTTON
navigation action was retained after owner clarification, with press-time
modifier/action ownership. Drawn Shift previews modifiers without emitting real
Shift input; physical Shift retains the selected explanation.

Source/build validation:
- 250 host Python checks and 250 native-builder Python checks pass, including
  ENV release/repeat behavior, PAN axis isolation, zoom, gain/source separation,
  live/fine SLIP, unassigned RIGHT2, mapping-label coverage, all guide contexts,
  navigation/cancellation and themed surface contrast in both deck contexts.
- The complete pinned native Debian 12 ARM64 source build passed native audio,
  graphics, controller/release, decoder/file and two-deck session integration.
- A final non-performance panel-map wording correction passed the Python suite
  and real decoder/native session integration again in the same builder.
  Packaged Python files and provenance source lock were checked against source.
- The checksummed bundle was installed on the physical GR-2. Saved-file
  sizes/timestamps and the preferences digest were unchanged by installation;
  both restored playlists reached READY with Play off.

Focused application-protocol checks on the physical GR-2 passed:
- All 30 drawn control targets selected their explanation/highlight without
  changing either deck's values, sources, cameras, mode or transport.
- Shift preview, persistent help, explicit view/Settings navigation and
  cancellation of a pending navigation touch after help closes.
- Deck 1, Deck 2 and combined views in both LIVE and FILE contexts.
- Both decks: ENV toggles in both directions; normal PAN changes only X and
  Shift+PAN only Y; zoom is on RIGHT4; SLIP normal/fine travel has the expected
  2:1 ratio; RIGHT2 changes nothing; Shift+RIGHT1 previews input without changing
  gain. The other deck's combined camera remains unchanged.
- Physical-control protocol input remains live while help is shown.
- Actual GPU screenshots at zero/half/full opacity show underlying deck artwork
  through lower overlays. A scoped comparison found 1,161 sufficiently changing
  sampled pixels consistent with half blending, median channel error 0.5 of
  255; changing waveform/text pixels were not treated as a whole-frame identity
  assertion. Rendered crops were visually inspected.

The finite main test added no reported output/capture underruns. Before the
first update, the old running process already had one underrun; restarting
reset the new process counter to zero. Later zero counters do not close that
historical audio issue. A transition-inclusive guide sample averaged 48.90 fps /
12.63 ms draw; it is not a settled or universal performance guarantee.
An early automation attempt ran before reopen readiness, and an initial
modifier screenshot raced touch processing. These harness attempts were
corrected and excluded from passing application assertions.

Saved settings were restored after the finite test. Protocol injection bypasses
panel switches and the touch sensor: this does not establish physical encoder
feel, touch readability, end-to-end delay, audio fidelity or reference mechanics.
Broader audio/soak/reference listening remains paused.

Installed bundle identity:
`ecc6b35a94bf0dab1ae5f6c4bd91701a1405779b51fe37e3470621a2aeb2d810`.
Archive SHA-256:
`cf5df39b3fe8cb5671c68fad0ae056d734d2d2c0e60d680a8e3467fb5d71bcfa`.
Native library SHA-256:
`aa3a2d99baa4965dccf36ad4767c4a0493a0f5c56f2a44b0e5a58ba733ffdf45`.


Additional guide checks on the physical GR-2 passed with two existing record
holds and three help contacts simultaneously. Releasing one record preserved
the other hold; releasing help contacts did not edit audio, and final release
left zero contacts. All ten palette variants were rendered and classified from
GPU-captured background colors. A later settled guide sample averaged 34.48 fps
and 25.18 ms draw, with zero added reported underruns. This is a finite UI cost
observation; it leaves guide optimization open and does not change the no-guide
render path. Settings were restored again and the current-palette guide was
left open for owner inspection. These events bypassed the physical touch sensor.


## Guide live gate and split monitor layout: final physical checks — 2026-12-13

VERTICAL L/R adds two separated 60-pixel monitor lanes: Deck 1 at x=0 and
Deck 2 at x=964, with central controls in 60..964. Existing layout names and
saved choices remain valid. Full Settings help lists the fifth layout and
explains the fixed deck order. The camera, opacity, touch and native-session
rendering regressions now cover it.

The guide's top-bar LIVE CONTROLS switch defaults OFF on every opening. OFF
turns app buttons/encoders/fader into explanation selectors, preserving current
parameters, transport, cues, sources and camera. ON restores normal active-deck
actions and global crossfade. Shared Master/Phones remain available; Shift+MAC
always closes help. Mode changes cancel stale button releases, re-arm pickup
and cancel pending source previews. Ignored gesture motion is not applied on
release. Explicit view/Settings navigation remains available separately; preview
blocks a camera reset until LIVE is enabled. Small ADC noise does not repeatedly
steal the selected explanation.

Validation:
- All 256 host and native-builder Python checks pass. The native engine and
  graphics from the preceding complete pinned Debian 12 ARM64 build are
  unchanged (the library digest remains
  `aa3a2d99baa4965dccf36ad4767c4a0493a0f5c56f2a44b0e5a58ba733ffdf45`).
  The final Python source and source lock were refreshed in that builder;
  real decoder/native two-deck session integration passed again across all five
  layouts, and packaged Python files match the tested source exactly.
- Physical application-protocol input exercised every app encoder/button and
  a fader sample with LIVE OFF. Deck values/source/mode/transport/camera and
  view/focus stayed unchanged. LIVE ON allowed pitch editing on the active deck
  while leaving the other deck unchanged. Switching OFF blocked further edits;
  closing/reopening defaulted OFF again.
- The new monitor layout was selected/saved on both decks using Settings.
  Actual GPU pixels confirmed Deck 1's lane on the left and Deck 2's on the
  right, with the three-pixel focus highlight following deck focus correctly.
  Updated layout help was captured. Controlled reopening retained both choices.
- The final contrast-only correction uses darker deck-reference inks on the
  light SILVER surround and original brighter inks on its dark inset. Native
  GPU samples checked both top button labels and the inset label against their
  intended colors. Display deck-color state is restored after guide drawing.
- Verified installers preserved saved data during each update. Test edits were
  restored, retaining the requested VERTICAL L/R selection on both decks and
  combined view for review. The current-palette guide was left open with LIVE
  CONTROLS OFF; no held contacts remain.
- No added reported output/capture underruns occurred in these finite runs.

These are protocol-driven checks on the real GR-2, bypassing physical switches
and touch sensing. Manual control feel/readability and broader audio fidelity,
latency and endurance remain open. The previously measured guide rendering cost
is still an optimization opportunity; this pass makes no new frame-rate claim.

Final installed bundle identity:
`0e20da1fc5e8e370386cad2fdc3a189325ceb142eb5a05de750ed202963e8afb`.
Archive SHA-256:
`ac28b0a56fd0a558ff031094dd845d2aec00b632363dace658280557c21ef787`.


## Symmetric single-deck reset labels and actions — 2026-12-13

Shift+WIN and Shift+FIL now select/reset Deck 1 and Deck 2 respectively in
single views. The guide labels both RESET D1 / RESET D2. Same-deck resets keep
the existing view and guide open; cross-deck resets select that deck's single
view. Combined-view and Settings shortcuts remain focus-only. Guide preview
blocks both parameter-reset actions until LIVE CONTROLS is enabled. Existing
VISUAL SCOPE linking of ordinary single-view cameras is preserved.

All 258 host and native-builder Python checks pass, including all single-view
source/target combinations, unchanged inactive cameras with individual scope,
matching guide labels and the Deck 2 preview guard. Native decoder/two-deck
session integration passed again in the pinned builder. The native engine
library remains byte-identical to the preceding build; packaged Python/source
lock match the tested checkout. The verified bundle was installed on the real
GR-2 with saved data preserved and both playlists reopened READY/stopped.

Physical protocol checks entered each single-deck view, moved its camera,
opened the guide and held Shift. Both label states were GPU-captured; preview
blocked the reset. Enabling LIVE and pressing the matching deck button reset
its camera while retaining the guide. The owner's linked visual scope was
respected. The finite run added no reported underruns, and preferences were
restored afterward. These inputs bypass physical switches/touch sensing and
do not establish manual feel or audio fidelity.

Installed bundle identity:
`ecd955373d56576c742c81444534c6a8e6adc3d2b3c6df07dad95304a34c631a`.
Archive SHA-256:
`e77fbb3555e6e5db210b0b1b8bd23a466e2f6a7bd9599015b8d63a4a0fdb5c13`.


## Stacked horizontal lanes and unclipped lower bars — 2026-12-13

The owner supplied the failing VERTICAL L/R performance state with transport
shown and fader hidden. A physical GPU capture confirmed that lower bars
stopped at the monitor dock's inner edges, leaving record artwork visible at
the right end instead of a complete footer. The lower readouts now use full
1024-pixel width below the lanes; world controls still honor dock bounds.

HORIZONTAL STACKED adds two full-width lanes, Deck 1 above Deck 2. The original
horizontal choice is displayed as HORIZONTAL L/R, retaining saved HORIZONTAL
values without migration. Both horizontal forms reserve space for enabled
transport/fader bars. The size/zoom readout moves above the stacked dock.
Settings values, choices/default help, full control reference and maintenance
instructions were updated for all six layouts.

All 260 host/native-builder Python checks pass. Expanded checks cover saved
legacy/stacked choices, lane/bar boundaries for all visibility combinations,
full-width lower backgrounds, text bounds, record information placement,
combined camera fitting, opacity and touch-through routing. Real decoder/native
two-deck integration renders all six layouts and passes. The previously built
native engine remains byte-identical; final Python payload and source lock
match the tested checkout. The verified installer preserved saved data.

Physical application-protocol/GPU checks passed:
- VERTICAL L/R, transport on/fader off: both outer footer corners are covered
  at full opacity, and half opacity agrees with the underlying/full blend
  within two channel levels. This exercises the owner's reported configuration.
- HORIZONTAL STACKED: top/bottom lane-color pixels confirm Deck 1 above Deck 2;
  full-width transport/fader backgrounds fit with fader shown or hidden.
- Both single-deck Shift reset labels were captured; preview mode blocks each
  reset, and LIVE enables the corresponding reset while retaining its guide.
  The existing linked single-view camera policy is respected.
- No added reported output/capture underruns. Test edits were restored, leaving
  the owner's VERTICAL L/R, bar visibility and other preferences intact, with
  zero held contacts and playlists reopened READY/stopped.

The reset harness needed to wait for the next published guide state between
iterations; an earlier stale-state attempt and an active-contact precondition
failure were excluded from the passing run. These are protocol/display checks
on the physical instrument, not manual sensor/encoder-feel or audio fidelity,
latency or endurance acceptance. Broader audio testing remains paused.

Final installed bundle identity:
`252c977c0111bc8a36758b7cd337ae35a3b35bd6141a75531fa771adcc95fe0c`.
Archive SHA-256:
`407d36c4f9bf4d64840abf1e83a4c8589ddf94842d590e8287bcdb550cb7b9ea`.


## Cached guide geometry — 2026-12-13

Source `4903cfe` caches fixed knob cap rectangles, grip ticks, pointers and
selection rings in bounded native buffers, using the existing SDL batch API.
It preserves command order, integer coordinate conversion, palette colors and
live guide state. No control mapping, input handler, texture or audio code changed.

All 261 host and native-builder Python checks passed, including original-command
comparison across every encoder position, ten palettes, both deck accents and
selected/unselected states, for cached native and fallback paths. The complete
pinned native Debian 12 ARM64 build passed native regressions, controller/release/
beat checks, generated decoder/file checks and two-deck session integration.
The initial build attempt could not resolve the source-download host; supplying
the existing pinned decoder source archive allowed its normal checksum-verified
source build to complete. Packaged Python and provenance source lock match the
committed checkout. The native engine remains byte-identical to the preceding
installation (SHA-256 `aa3a2d99baa4965dccf36ad4767c4a0493a0f5c56f2a44b0e5a58ba733ffdf45`).

A local SDL dummy-video/software-renderer comparison measured 200 full-guide
warm draw+flush calls per version, without presentation: median 6.880 ms before,
3.391 ms after. This is host rendering cost, not instrument performance.

The verified installer then preserved saved-file sizes/timestamps and the saved
preferences digest on the physical GR-2. Both restored playlists reached READY
with Play off. Same-state application-protocol/GPU checks measured:

| Physical guide sample | Before | Cached geometry |
| --- | --- | --- |
| Mean reported frame rate | 34.68 fps | 54.45 fps |
| Mean reported draw time | 24.98 ms | 12.65 ms |
| Reported output underruns, start → end | 0 → 0 | 0 → 0 |

Both samples used DESERT, Deck 1 focus, stopped decks and LIVE CONTROLS OFF.
Each allowed seven seconds for frame-history settling, then collected seven
published status samples over six seconds. The GPU captures were byte-identical
(SHA-256 `1ce69429a661c0ee6d3375c0505fc0b406cb66b54fba6a2aa16246ed3f40f3ec`).
Guide inspection left both decks' values, sources, mode, transport and cameras
unchanged. The final state retains the original saved preferences byte for byte,
with the guide closed, no held contacts and both decks stopped.

This finite comparison establishes reduced rendering cost in the tested state.
It does not establish sustained 60 fps, all-palette/all-selection performance,
manual touch/encoder feel, audio fidelity or latency. Broader audio testing
remains paused; no scratch, listening or endurance acceptance is claimed.

Installed bundle identity:
`2dfd4a3bb578a460dba41aa553a1425d7a6569bc7580bafb04c7c804b9293c3b`.
Archive SHA-256:
`e9106e0cc8f48a123c94b630f3e93422207012d14bccf769116515d9c7a57627`.


## Compact stacked monitors and bottom status — 2026-12-13

The owner clarified that the stacked lanes should retain their original full
width and use half their original height. Source `e6589d0` supersedes the
intervening half-width implementation: x=8..1016, Deck 1 above Deck 2, 39+38=77
pixels total instead of 154. Compact headers retain source, window/gain, waiting,
warning and BPM feedback; waveform/playhead and signed time labels fit inside
each lane. The separate decorative rail is omitted in compact lanes.

The motor/status strip now occupies y=569..600 in every performance layout when
enabled. The optional fader strip sits directly above it; horizontal monitors
sit above enabled bars. Shared geometry reserves the same space for camera and
vertical-dock bounds. Control mappings and read-only touch-through remain intact.

All 262 host/native-builder Python checks pass. The added compact monitor check
verifies every primitive/text fits its lane, positive waveform height, header
spacing with WAIT and warning feedback, BPM labels and all four bar combinations.
Existing checks cover all six layouts, footer dimensions, help fit, camera,
opacity and contact routing. The complete pinned native Debian 12 ARM64 build,
native regressions and decoder/file/two-deck integration pass. One build attempt
was interrupted by a read-only build filesystem; the successful rerun covered
the complete build. Packaged Python and provenance source lock match source.
The engine remains byte-identical to the preceding build (SHA-256
`aa3a2d99baa4965dccf36ad4767c4a0493a0f5c56f2a44b0e5a58ba733ffdf45`).

The verified installer preserved saved-file sizes/timestamps and preferences;
both playlists reopened READY/stopped. Focused physical application-protocol/GPU
checks passed compact full-width lane edges/order in all four bar-visibility
combinations, status at the bottom in all six layouts with fader off/on, and
full-width fader/footer corners. Captures were inspected for compact text and
waveform fit. Reported output underruns remained 0 → 0. Test settings were
restored and playlists reopened READY/stopped with no held contacts. A subsequent
comparison found only a small shared mix change (about 0.076 percentage points),
consistent with the still-active physical fader feed; final saved preferences
were therefore not byte-identical to the pre-install snapshot. No other saved
preference differences were observed. Do not overwrite fresh physical input to
force a byte-identical cleanup claim.

These are finite display/protocol checks, not manual touch/encoder, audio
fidelity, latency or endurance acceptance. Broader audio testing remains paused.
The owner was notified that testing finished and the installed build was ready
for manual verification.

Installed bundle identity:
`815d480cf6ecf388a5e71ea7b025ee46f0c6175eb26719c7215ff3efa62e31c8`.
Archive SHA-256:
`2e05bdaf848fde96baac88f3ea70290e235bc8148355a990b90ca551814e6af9`.


## Tools, brightness and SIMPLE scopes — 2026-12-13

Tools/calibration/brightness and the optional SIMPLE waveform style were
implemented in `2b1506e`; `2b35bc2` pins the final launcher integration patch.
All 268 host/native-builder Python checks pass. The complete pinned native
Debian 12 ARM64 build and native decoder/file/session integration passed.
After the launcher lifecycle-fixture correction, the patch/provenance/source
lock refresh reran all 268 native-builder checks and real decoder/session
integration before repackaging. Packaged Python and provenance lock match source.

The launcher source revisions `c33a1f2` / `40b6553` add owner-managed brightness
and Linux process-level coverage. All 154 host checks pass with 14 platform
skips; ARM64 passes 154 with one skip. Its host and ARM64 source-only runtime
bundles agree (SHA-256 `14637751881eb93455860479a20401d9a4766e2882268acfd61cbe5eadf490bf`).
The shared hardware reference records direct IDA analysis of matching unpacked
stock 1.8.4 plus read-only physical sysfs observations. Proprietary engine code
is not included in the port.

The owner explicitly authorized updating/testing after finishing the preceding
layout verification. Verified installation preserved saved app files, launcher
configuration and favourites. Both playlists reopened READY/stopped. Initial
brightness discovery reported actual levels without changing either output.
A first test attempt stopped at its playing-deck precondition before any test
edit. The subsequent pass used the app transport to stop that deck for stable
visual captures. Physical application-protocol/GPU checks passed:

- Tools calibration opened and closed through Operator, with both decks' saved
  physical display dimensions unchanged; no ruler value was edited.
- Screen brightness readback: 20% → raw 51, 80% → 204, minimum 16, maximum 255;
  restored the initial raw 71. Panel PWM: 20% → 200000, 80% → 800000,
  minimum 11765, maximum 1000000; restored initial duty 62745.
- PWM period/polarity/enable stayed byte-identical. No PWM export, GPIO/pinmux or
  lamp-pattern write was used to emulate brightness. Leaving Settings restored
  pitch focus, preventing LIVE Operator from editing brightness accidentally.
- SIMPLE/SILVER panel background pixels matched the opaque palette panel in all
  six monitor layouts (OFF has no lanes). The compact stack retained full width
  and half height. Zero/half/full common opacity matched the underlying/full
  blend within two channel levels, without changing its touch-through contract.
- Reported output underruns remained 0 → 0. Original brightness was restored,
  test preference edits were restored and both playlists reopened READY/stopped
  with zero held contacts. The final state returned to DETAILED, as saved.

These readback/display checks bypass physical switches and touch sensing.
Backlight illumination, LED visibility/flicker, manual encoder feel and final
scope appearance remain for manual acceptance. No audio fidelity, latency or
endurance acceptance is claimed; broader audio work remains paused.

Installed Cutglass bundle identity:
`c5a8768d6642569331e40cc353ae460a85a0645ddb9736c865c1fc23a06de3f1`.
Archive SHA-256:
`208c160c691b8ce07ae85a6e8aa954fece7783c2904714ae37e4f10ef3e0263b`.

## Crossfader laws, fixed scratch travel and LIVE input confirmation — 2026-12-13

All 278 host and native Debian 12 ARM64 Python checks pass. New fixtures cover
curve endpoints/center/symmetry/power, graph coordinates, shared RIGHT2 selection,
per-deck fixed travel and touch uncertainty across calibration/record sizes/zoom,
signed controller release, indefinite LIVE previews, press-time candidate safety
and cancellation. Existing Settings, guide, touch ownership and file routing
checks pass. Native PCM/status fixtures verify equal-power/linear transfers and
curve-transition slew; session fixtures preserve distinct IDs 2/3. The complete
native build and decoder/file/session integration pass.

Package identity: `c299911d8abd9af242f3173688102aa461fa179c6ddee2294f897455940e9527`.
Archive SHA-256: `de68270f3e422af3158f77e4682b20130b2b0bef75d06fdf662ac3bee78ebdd5`.
Physical installation/checks are pending at this source checkpoint. Software
fixtures do not establish physical encoder feel or scratch realism.

## Curve/operator physical update — 2026-12-13

Installed the `c299911d8abd9af242f3173688102aa461fa179c6ddee2294f897455940e9527`
bundle from implementation `cefdbda`, preserving saved data and stopped playlist
restore. Protocol-driven checks on the physical GR-2 passed RIGHT2 cycling in
both directions with/without Shift, shared curve selection and displayed graphs,
indefinite LIVE Operator preview followed by push confirmation, cancellation
on deck/menu changes, unchanged FILE selection/cue roles, and the FIXED 100%
setting. Output xruns stayed 0→0. Test preferences were restored and Cutglass
reopened. These checks do not establish tactile scratch/encoder feel.

## Stereo DJ EQ, bank controls and processing cost — 2026-12-13

All 284 host and native Debian 12 ARM64 Python checks pass. The complete pinned
native build, existing engine/session/decoder/file integrations and new EQ
transfer/session fixtures pass. Fixtures verify Classic shelf/bell transfers,
stereo independence, flat-magnitude Isolator neutral response, exact full kill,
+6 dB boost, trim mute, continuous retarget/type transitions, shared type and
preserved positions. Session fixtures verify processing before crossfade and
cross-deck recording, unchanged source history and independent deck parameters.
The application integration explicitly switches to utility before exercising
its legacy source selection; default EQ and two-column ownership are checked.

Tested package identity:
`dda02cdc4a9b2ba0a36f252650ce8fc8d5e894717f6cb824fd454f84a127df2c`.
Archive SHA-256:
`c38274c9dd3a818c6dd4fcde0e5829d8d252fc077d21a2b23e0bcf089ab48d32`.
Verified installation preserved saved data; the application reopened with EQ
active and playlists stopped. No launcher update was needed for this package.

Physical processing comparison used generated stereo material and two concurrent
protocol-driven scratch contacts, about 1100 movement samples per deck over
12 seconds per run. Both contacts remained held. The same source/camera setup
was used before/after, with no owner input during the repeated comparison:

| Physical run | Render blocks | Mean CPU/block | Mean wall/block | XRUNs |
| --- | ---: | ---: | ---: | ---: |
| Before DJ EQ | 4573 | 337.03 µs | 342.40 µs | 0→0 |
| DJ EQ enabled | 4695 | 400.12 µs | 405.46 µs | 0→0 |

Observed mean CPU increase was 63.09 µs, about 2.37% of the nominal 2666.67 µs
128-frame budget. Maximum sampled render CPU was 917.78/917.02 µs respectively.
This is a finite workload comparison, not a latency or long-run stability claim.
Combined-view rendering averaged 32.27/29.26 fps in these runs; this is a measured
UI limit, separate from audio underruns. A standalone physical EQ fixture measured
212.70 CPU µs for two stereo EQs per 128-frame block (7.98% of that budget); its
synthetic processing loop differs from the integrated application workload.

Protocol-driven physical checks passed all eight encoder deck/parameter targets,
both directions, Shift fine adjustment, focus preservation, bank switching,
restored utility behavior, FX return to LIVE and indefinite Operator source
preview/push confirmation. The EQ lamp follows bank state in the source/protocol
mapping; owner visual confirmation and tactile adjustment feel remain open.
The read-only legend/Settings screenshots fit the 1024×600 display.

With the physical application's ALSA output active, generated three-tone stereo
files exercised both deck EQs separately. Native output diagnostic PCM is the
measurement point; this is not an external analog recording or listening test.
Deck 1 neutral amplitudes were approximately 0.035 left / 0.025 right at all
three channel-specific frequencies. Classic full low cut reduced the 80 Hz left
component from 0.03500 to 0.001929, leaving 8 kHz at 0.03500. Isolator neutral
magnitudes matched Classic within 0.003%; all three Isolator kills and zero DJ
trim produced exact zero PCM in both channels after smoothing. The same knob
positions in Classic gave nonzero limited-cut output. Type changes preserved
positions. Detailed second-deck and active-adjustment results follow below.
Original preference bytes were restored before reopening; temporary synthetic
inputs/diagnostic captures were removed. Manual listening/feel acceptance remains
with the owner.

Second-deck isolation passed the same stereo checks: neutral three-tone amplitudes
approximately 0.035/0.025, 80 Hz Classic low cut to 0.001928, matched neutral
Isolator magnitudes, exact zero PCM for all kills/trim mute, nonzero Classic
limited cuts and unchanged positions on type changes. XRUNs stayed 0→0.

A final physical stress run kept both scratch contacts held for 12 seconds
while applying 400 EQ/trim encoder edits (1137 motion samples per deck).
Across 4753 blocks, XRUNs stayed 0→0; mean render CPU/wall was 498.68/502.16 µs,
with maxima 2006.96/2047.04 µs. Combined-view UI averaged 17.16 fps under this
heavier workload. Both contacts remained independently held; preferences were
restored and the app reopened stopped. This is finite injected-control evidence,
not manual touch feel or a soak result.

The added neutral-crossing regression covers all six band encoders, both
sides, coarse/fine modes and both EQ types. Crossings land on exact 0.0 (0 dB),
and the next detent leaves neutral at the ordinary or half-travel fine step.

On the physical GR-2, all 24 explicit crossing checks passed: RIGHT1–RIGHT6,
both directions, normal and Shift fine. Each started from a non-detent ±0.013
position, landed at exact 0.0, then left neutral at 0.04 normal / 0.02 fine
normalized travel on the next detent. XRUNs stayed unchanged. Test preferences
were restored and the application reopened.

The final 284-check native rebuild passed; its audio library is byte-identical
to the physically tested library. All 32 Python application modules also match.
Only bundle/test provenance changed in the refreshed package:
identity `baf84bfb6355c3e8002f0143f3f2a5835fe91b8957cd067ca0c554c430082319`,
SHA-256 `abbb665339011c08630e5c2950af41a0f82b6d9171d37cc1a90f73c3210f156f`.
The refreshed package was installed and reopened successfully on the physical
GR-2. Final readback: DJ EQ/CLASSIC, both playlists ready/stopped, zero contacts
and zero xruns. Saved sources, playlist paths, record cameras, session mix and
brightness preferences matched the restored owner state. Screen/LED raw levels
remained 71/62745. Owner listening/tactile acceptance remains the next step.

## Adjacent font batching — 2026-12-13

Source-only renderer change. Adjacent runs using the same font atlas retain vertex
order and colors in one bounded 8192-vertex (160 KiB) CPU buffer. Rectangles, other
geometry/textures, clipping, opacity render targets, readback and presentation
flush queued text before changing their draw state. Oversized runs use immediate
submission; failed batches replay all runs via the established glyph-copy fallback.
Artwork checks tolerate geometry becoming unavailable during a failed font flush.
No audio processing, parameter mapping or display geometry changed.

All 288 host and native Debian 12 ARM64 Python checks pass. Four added checks cover
painter order/colors, bounded overflow/oversized runs, complete error fallback, and
exact software-rendered pixel equality with the old immediate font path through
overlapping text/rectangles, nested clipping and opacity 0/0.4/1. Native borrowed-
audio/file/session and application integration passes, including all six monitor
layouts and Settings workflows, using the previously built unchanged audio library.
The complete runtime build/package gate has not been rerun for this source-only
checkpoint; no new runtime artifact or installation is claimed.

A native ARM64 software-renderer microbenchmark repeated the EQ legend plus lower
record readout 300 times per sample, after 20 warmups, alternating paths over three
samples. Immediate rendering used 26 font submissions/draw, batching used one.
Median CPU was 564.31 µs immediate versus 560.51 µs batched (about 0.7% difference).
This establishes call reduction and near-neutral software CPU cost for that fixture;
it does not establish a GR-2 GPU/frame-rate/audio benefit. The physical instrument
was left on the installed `7a32789` EQ implementation for owner verification.
Controlled physical GPU pixel/cost checks and subsequent packaging remain pending.

## Font batch full source-build/package checkpoint — 2026-12-13

The committed `eab894f` source export was checksum-verified and built through the
native Debian 12 ARM64 `--source` workflow. All 288 Python checks and the complete
native engine/DSP/controller/decoder/file/session/application integrations pass.
Bundle identity `9ce3f5b27c72550493dd5fcb4c680626720db4cf90513da20d57db85a691d0e7`,
SHA-256 `e3b42aa755577458817f50be6f14e64e29837165c6ccc05d23a5ea4d8e948388`.
Relative to the installed EQ runtime, only display.py and build provenance differ;
the audio library is byte-identical. An actual-package temporary update and repeat
installation preserved fixture data bytes, modes, mtimes and customized entry
fields. This was a filesystem test, not a physical installation; GPU validation
remains pending while the owner verifies the installed EQ build.

## Reproducible package metadata — 2026-12-13

A controlled unchanged-input fixture packed at two artificial times kept the
same content identity but changed archive byte offset 4 (gzip timestamp). The
packer now writes a timestamp-free, filename-free gzip stream and canonical
0644/0755 regular-file modes. The latter preserves executable intent while making
modules/data readable after installation even when the builder used umask 077.
The existing format-1 content manifest and installer remain compatible.

All 290 host/native Python checks pass. Added cases vary time/output name and
normal/private permission masks, compare full archive bytes, verify manifests
and install to check resulting modes. Repacking the actual 47-file font runtime
at two different times/names also produces identical bytes and preserves its
content identity. Full source-build/export validation for this packaging revision
is pending at this checkpoint. No instrument or installed application was changed.

## Full source-build reproducibility and installer checks — 2026-12-13

Committed `ce220cd` was exported and checksum-selected through the native Debian 12
ARM64 `--source` workflow twice, in the same pinned builder with verified dependency
caches. Both full builds passed all 290 Python checks plus native DSP/controller,
decoder/file/session/application integration. The second used umask 077; generated
libcutglass.so/build-provenance.json were 0700/0600 before packaging and correctly
0755/0644 inside the bundle. This is a builder permission check, not an installer
umask/ownership claim.

The complete compressed archives from both builds compare byte-for-byte equal:
SHA-256 `59f59a083e72b59c559d4a40b65dc36de2abe785e3252fb264760881afe04c87`.
Content identity:
`4095e61737e873c8593a1cd4f87018f7b50e24ecaf34acece59b128332b69f3c`.
Both use the exact audio library from the installed EQ implementation. Only display.py
and build provenance differ in runtime file contents. The locally staged candidate is
`dist/cutglass-gr2.tar.gz`; no physical installation or GPU gain is claimed.

The actual restrictive-build package passed verification, update and idempotent
installation into a temporary filesystem tree, preserving fixture data bytes,
modes, mtimes and customized entry title. The previous `7a32789` installer also
accepts the new package and preserves its fixture/custom entry during upgrade.
The source export repeated byte-identically for the same commit, contained all
184 required source/license/build files, excluded generated binaries/caches/user
data, and passed every locked-input checksum. The final documentation-only export
will retain this same implementation/source lock.

The next required rendering gate is a controlled pixel/frame-cost comparison on
the physical GR-2 after the owner has finished checking the installed EQ build.
Broader audio/fidelity/endurance work remains paused; no goal completion is claimed.

## Physical font-batching evaluation — 2026-12-13

The owner authorized controlled device use, then unattended continuation through
remaining roadmap work. A reversible operational entry loaded the actual packaged
renderer/session on the physical GR-2 (OpenGL ES 2, atlas surfaces, 60 Hz display).
A generated stereo FILE fixture avoided personal captures. Each pixel pair used
identical status and source-waveform snapshots, with immediate and batched font
paths on the same renderer. All 204 pairs matched byte-for-byte: three themes,
single/combined scenes, all six monitor layouts, both scope styles, opacity 0.5/1,
all Settings pages with/without help, and LIVE/FILE guide banks. XRUNs stayed zero.

Performance used the actual unmodified audio session with both motors playing,
no screenshot readback during measurement, 90 warmup plus 240 measured frames per
run, in immediate/batched/batched/immediate order. Per-path averages of two runs:

| Scenario | Immediate UI CPU | Batched UI CPU | Immediate FPS | Batched FPS |
| --- | ---: | ---: | ---: | ---: |
| Combined moving decks | 12.448 ms | 12.811 ms | 46.592 | 45.608 |
| Single moving view | 11.821 ms | 12.057 ms | 50.452 | 50.535 |
| Mixer Settings | 2.928 ms | 3.090 ms | 59.936 | 59.950 |
| Control guide | 9.922 ms | 10.424 ms | 54.702 | 54.239 |

Every run reported unchanged zero XRUNs. UI CPU rose 2.0–5.5%; call-count reduction
had not established a useful frame benefit. Font batching was withdrawn, restoring
app/display.py byte-for-byte from `7a32789` and removing its four dedicated checks.
All 286 remaining host checks pass. This supersedes earlier source/candidate
statements about font batching; package metadata fixes remain implemented.
The temporary test entry and preferences were restored and the prior validated
EQ release reopened, stopped and ready, with original brightness retained.
These are controlled rendering/transport results, not manual listening or feel
acceptance. The next rendering work must target observed production hot paths.


## Physical audio deadline follow-up — 2026-12-13

The owner authorized unattended roadmap progress. All measurements here used the
physical GR-2. No source optimization from this investigation was retained.
A fresh CPU-3, normal-policy compute-only probe ran 160 blocks/case, 128 frames
at 48 kHz, with generated histories and actual shared-session DSP including EQ.
It shared the instrument with the stopped application; it is not the FIFO worker.
Paired DIGITAL ±3.83× averaged 0.5545 ms CPU / 0.7233 ms wall; ±11.73× averaged
1.0898 / 1.4079 ms; ±31.71× averaged 2.2953 / 3.0010 ms with 157/160 wall
samples over 2.667 ms; ±63.83× averaged 3.8648 / 5.0552 ms with 160/160 over.
These reaffirm an existing extreme-rate limit, not a new speed guarantee.

Splitting the paired NEON kernel into edge/interior loops passed 3,780 exact
pair cases, scalar-tail checks and host sanitizers. All 21 native session PCM
checksums matched the original across DIGITAL/PHONO/transition cases. Physical
cost did not improve usefully, so the trial was reverted. Pinned GCC 12 plain
-O3 hit an internal vectorizer compiler error in deck_waveforms. -O2 with A72
tuning and -O3 with loop vectorization disabled (with/without A72 tuning) built,
but did not close the high-rate limit. DIGITAL checksums matched all seven
baseline cases for each variant. Production stays generic -O2; no compiler or
reconstruction-quality workaround was adopted.

A separate test exercised the installed application, generated quiet stereo FILE
sources, DIRECT tracking, both records held, combined compact scopes, neutral
Classic EQ and Deck 1 audible/Deck 2 faded out. Five 4.2-second injected dual
trajectories requested opposite rates, with a 0.3-second ramp. The launcher feed
retained timestamped precise positions. Diagnostic capture began after the
pre-debug timing snapshot. The actual output worker used CPU 3, FIFO priority 10,
48 kHz, period 72 frames (1.5 ms) and buffer 288 frames (6 ms). Source review
confirms the worker still renders 128 frames per call and retains any unwritten
remainder across partial ALSA writes. Its nominal render quantum is therefore
2.667 ms, as in the compute-only probe; the ALSA period is not a different
render-block size. Actual deadlines also depend on queued frames/write progress.

| Requested speed magnitude | Mean worker CPU | Mean worker wall | Wrapped driver intervals | Full-gain target-speed frames in final 48,000-frame diagnostic window |
| --- | ---: | ---: | ---: | ---: |
| 1× | 351.4 µs | 356.4 µs | 0 | 41,028 |
| 3.83× | 446.7 µs | 451.5 µs | 0 | 40,232 |
| 11.73× | 622.6 µs | 627.2 µs | 0 | 31,730 |
| 31.71× | 1,089.4 µs | 1,094.7 µs | 3 | 28,734 |
| 63.83× | 1,072.7 µs | 1,076.8 µs | 5 | 0 |

Timing uses cumulative-counter deltas between published status snapshots; it
includes ramp/transient work and is not an isolated constant-speed kernel cost.
Cumulative maximum wall render time reached 2,167.3 µs. Every run recorded zero
reported output XRUNs/recoveries before and after the diagnostic capture, with
both contacts held during movement. Every case sampled FILE cache-boundary code
3. Actual velocity excursions occurred, including values above the existing
64× reconstruction limit. The final 63.83× window had mean gain zero; the zero
PCM error of an empty accepted sample set supplies no quality evidence.
The two fastest cases also crossed half a rotation between some driver events,
invalidating an uninterrupted requested-rate claim. Lower-rate matching/full-gain
samples had left-channel sine-oracle RMS residuals about 9–12e-6 (normalized PCM),
but this excludes inactive/out-of-tolerance frames and cannot establish clean
complete output, right-channel quality, physical touch latency or analog fidelity.
Thus no finite zero-XRUN observation closes the existing extreme-rate/cache/
trajectory or delivered-audio acceptance gaps.

The final native source build of 62ae53c passed all 286 Python checks and required
native DSP/decoder/file/session integrations. Its 47-file archive verified and
installed on the physical instrument, retaining the established immediate renderer
and DJ EQ. Bundle identity 77225028990a54c34f2bae7690e65a25f293177221e7326cb27d5e48dc493af3;
archive SHA-256 1f463966233e6120fdef532d7da0f83bf242eb1232df68ddf7a2ec1aa77cb695.
The exact original preferences bytes/ownership/mode were restored before reopening;
the normal launcher entry remained in place, generated source was removed and the
application reopened stopped/ready without contacts, with fresh-session zero XRUNs.
Earlier finite stress limitations above remain recorded rather than reset away.


## Scaled physical history wrap — 2026-12-13

The owner requested scaling the long test. The full-size observation was stopped
before either 2,520-second history wrapped. Sixteen samples through 451.34 seconds
showed shared USB input, both FILE motors playing, receive counts advancing from
1,948,272 to 23,608,992 on each deck and zero reported underruns. Peak sampled
RSS was 1,421,300 KiB, minimum available memory 5,264,844 KiB. Known tones were
confirmed early; continuous signal quality was not asserted throughout. This
interrupted run is not a full-memory allocation/wrap or endurance pass.

A reversible test bootstrap then selected 30-second histories per deck, retaining
the actual installed native library, production FILE-cache policy, launcher input
and shared volume ownership. No production capacity or system setting changed.
A CoreAudio generator explicitly targeted the physical instrument's eight-channel
USB output, using 397 + 101*n Hz on host channels n=0..7 at amplitude 0.035.
Both decks subscribed to USB while playing generated FILE audio through separate
caches.
A first AudioQueue generator attempt had advanced frame counters but silent
sampled history; that attempt aborted/restored and is not a known-signal pass.
The direct CoreAudio generator produced measurable input without gadget, mixer
or driver changes; the earlier generator's silence was not diagnosed as a driver
fault.

The physical short run completed in 113.516 seconds. Each history held 1,440,000
frames and captured 4,367,280 new frames from the initial counter snapshot, more
than three new buffer lengths. An external read-only observer used source-derived
native field offsets and temporary startup pointer metadata; it never paused the
application or opened PCM/input devices. Epoch bounds were checked before/after
each 4,800-frame copy. No raw audio was saved in project deliverables.

Across 24 raw/groove windows on the two decks, the strongest tested tone was
397 Hz on left and 498 Hz on right. Raw stereo RMS ranged 0.0247072–0.0247906.
All 28 comparisons of still-valid retained windows were byte-identical, including
four post-wrap windows checked again after a 20-second wait. The observer rejected
56 expired references; this tests observer epoch validation, not application
expired-cue handling. Sampled output/capture counters stayed zero through the
three-wrap checkpoint. The final retention wait did not add an independent final
underrun-counter snapshot. Peak sampled RSS was 608,828 KiB and minimum available
memory 6,073,492 KiB. These scaled figures do not represent full-size memory use.

Original preference bytes/ownership/mode and normal launcher entry were restored;
the generated FILE source was removed and normal capacities reinstated on reopen.
The native library is SHA-256
12e9ea72dbd20dfd5567bda9e906783b6ddba3f804c3093dae3736c5816116ea,
byte-identical in the subsequent Help-only source build. This supplies finite
physical shared-USB/cyclic-history evidence under simultaneous FILE playback.
It does not establish full-size memory pressure, 2-GiB hardware behavior, independent
capture-source isolation, interruption recovery, physical touch feel or analog
output fidelity. Full-capacity endurance remains unverified for this build.


## Modal panel-map physical update — 2026-12-13

The pinned native Debian 12 ARM64 source build of 30b25cc passes all 287 Python
checks and required native DSP/graphics/decoder/file/session integrations.
The 47-file bundle verifies with identity
62fab0060f98548371ca3c1995c6f2e9ea1b725e5f7f7b5716e5d36527fa7993
and archive SHA-256
a849a686c7f14f68187c360c75ab4af1d93b6eedad7128a90f2a3a7e100a811e.
Compared with the preceding immediate-renderer package, only cutglass.py,
control_guide.py, build provenance and manifest differ; the native audio library
is byte-identical. Source export locks verify for all 183 tracked source/license/
build files. Generated runtime binaries and captures remain outside source commits.

The package was installed on the physical GR-2. Four actual display captures
cover Settings and the FILE browser with EQ ON and UTILITY / EQ OFF. Their text
was inspected for fit/readability; each names the current bank, paired EQ rows
or utility assignments, Shift behavior, EQ toggle and FX return-to-LIVE. Generated
FILE fixtures kept personal paths and audio out of the inspected captures.
An initial navigation probe mistakenly used Preset as browser Back; Preset is
Load, as documented. The corrected probe uses the on-screen Back control and
passes opening/closing both Help overlays, both banks and the return to performance
without changing audio values, source modes or transport. Reported underruns
remain zero. These events bypass physical switches and the touch sensor.

Original preference bytes/ownership/mode and normal launcher entry were restored;
generated audio was removed. The final protocol check confirms 2,520-second
production histories on both decks, default DJ EQ bank, no held contacts and
zero reported underruns. Shared brightness stayed at its original readback.
This completes the modal-text correction; it does not close manual tactile,
analog listening, full-memory or extreme-rate audio acceptance.


## Shared-session CPU budget reporting — source checks 2026-12-13

The shared-session compute-only probe retains its original 128-frame workload
and now appends sampled thread-CPU maximum and CPU over-budget counts. Original
elapsed maximum/counts and PCM checksums remain available. Comparing thread CPU
with elapsed time helps separate measured compute cost from time spent waiting
or descheduled; it does not identify a scheduler/lock cause or establish output
quality. Source review confirms session_output_worker always requests BLOCK=128
and retains unaccepted frames across partial ALSA writes. The observed 72-frame
ALSA period is not its render-block size; the earlier physical description has
been clarified. No application scheduling or audio code changed.

Both host and pinned native Debian 12 ARM64 builds pass -O2 -Wall -Wextra -Werror.
Before/after probes measured 16 blocks after eight warmups for each of seven
paired-rate cases in DIGITAL, PHONO and transition modes. All 21 PCM checksums
match the previous probe on each platform. Added CPU counts have the correct
sample denominator/range and sampled CPU maxima are at least the printed means.
All 287 host Python checks also pass. These are source/builder checks, not new
instrument timing evidence. The owner is using the GR-2; no device connection,
control event, audio probe or installation was made for this diagnostic update.
The existing physical package remains installed and ready for owner verification.


## FILE routing binding integration — 2026-12-13

The full native build passed 297 Python checks, the routing regression with 200
concurrent transitions and earlier DSP/controller gates, then caught a standalone
file binding compatibility failure: error reporting incorrectly required the
borrowed audio status interface. A mutex-protected native error accessor now
supplies the same feedback rejection without that assumption. The application
integration also retained an obsolete preview-rejection assertion; it now checks
that reciprocal capture is available with the actual FILE head ready. Native
standalone file loading, held adoption, replacement isolation and shared-session
application integrations pass, including safe reciprocal saved-route restoration.
The host C routing regression and all 297 Python checks pass again. Full package
rebuild and physical verification remain pending; no installation claim is made.


## Owner follow-up UI, FILE routing and grip baseline — physical update 2026-12-13

Implementation bfe0efb passes all 297 host and pinned native Debian 12 ARM64
Python checks and the complete required native graphics, DSP, controller,
routing, decoder, file-replacement and session integration suite. Its source
archive SHA-256 is a2b6bb8c0d2baca20e4e9e45978d81985939b07f79941084621feba39ea699ee.
The installed package identity is
30e4d72fd9330627a5174a31a0a5561ec6c029cbf63b64dcc28bbc7257066d0d;
archive SHA-256 is 72b6693cebc7ae55df9a8dcf84f3a8924902e047b9291ada8c880cf343c783ef.

The physical GR-2 was updated after the owner released it for testing. A fresh
backup preserved their latest preferences and normal entry, including ownership
and modes. Installation leaves those saved bytes intact before temporary known
stereo FILE fixtures are configured. All control/touch events below enter through
the launcher feed; they exercise the actual application and audio worker on the
instrument, but bypass switches, encoders and the touch sensor. They do not
establish manual feel, touch latency, acoustic fidelity or reference matching.

Physical protocol/display checks confirm result messages for all eight top
buttons, the EQ/utility bank toggle, opacity 0/50/100%, the separate encoder-panel
visibility control and shared button-message toggle. With messages disabled ENV
still acts and leaves no popup. Actual display captures of the compact nine-card
DISPLAY page and all three new/revised contextual help popups were inspected:
labels, allowed values, defaults and descriptions fit without clipping. A
semitransparent utility panel preserves the underlying record view.

The reported routing case now works: Deck 1 FILE captures Deck 2 in the background
while Deck 2 LIVE captures Deck 1. FX on the final FILE head is rejected with
LIVE BLOCKED / CHANGE INPUT ROUTE and preserves FILE playback. Operator turning
on the LIVE deck previews a replacement without applying it; push confirms,
after which FX can return Deck 1 to LIVE. A later reciprocal capture check
measures Deck 2's native raw-source stereo RMS 0.029291 / 0.022899 after jumping
to fresh history. These are source samples before the shared output mix, not
an isolated analog-output measurement. The saved reciprocal FILE/LIVE graph
restores after a controlled stop and normal reopening, with zero reported
underruns. An attempted synthetic fader probe was overridden by the ongoing
physical ADC feed; no fader acceptance is inferred from it.

Two five-second simultaneous dual-FILE scratch windows use opposite signed
2-Hz sinusoidal strokes, FIXED 100% and STABILIZED tracking. Both decks remain
held; each direction sends 568–571 updates per deck. Mean render CPU is
401.10 / 398.76 microseconds per 128-frame block (nominal budget 2666.67 us),
and mean elapsed render time is 405.84 / 403.42 us. Each captured output window
contains 192000 frames, finite source/velocity/gain data, nonzero stereo output
(RMS about 0.030 / 0.024) and peak 0.07447 or less. Reported underruns remain
zero. Maximum event intervals are 14.26 / 64.97 ms, so the second trajectory
contains a delivery gap. This is finite worker/output evidence, not proof of
ideal input timing, scratch fidelity, full-load deadlines or extreme-rate safety.
An initial driver targeted off-screen record coordinates left by the saved
camera; it failed the hold assertion and was corrected to visible in-deck
coordinates before these measured runs. No application fix was needed.

A stopped-hold/release baseline uses a running 33 1/3 RPM motor, 140-g 12-inch
record, startup 0.7 s, brake 0.3 s and the same known FILE material. Three actual
output-worker captures measure the time from the stationary interval ending
(velocity exceeds 0.001 nominal) to reaching 99% nominal speed:

| Slip setting | Catch-up to 99% | Motor velocity during hold | Reported underruns |
| --- | --- | --- | --- |
| 0.0406 | 981.42 ms | 0.9999994 | 0 |
| 0.1596 | 249.65 ms | 0.9999976 | 0 |
| 0.35 | 113.83 ms | 0.9999946 | 0 |

Higher grip produces faster catch-up while the powered platter continues near
nominal under the held record. An initial status read labeled the high-grip
case with a stale previous value; the complete three-case probe was repeated
with explicit parameter acknowledgment before each hold. The table uses that
corrected pass. Mechanics coefficients remain unchanged: these measurements
characterize the application model, not an SL-1200 or branded slipmat. Signed
moving releases, inner-radius reversals, hand feel and reference comparisons
remain priority work before adding optional slipmat modes.

Original saved preferences and normal entry metadata were restored, the new
release retained and the generated tone removed. Shared screen/LED brightness
readbacks match the fresh backup. Final normal reopening confirms 2520-second
production histories on both decks, active output, default DJ EQ bank, no held
contacts, stopped transport and zero reported underruns. The app is ready for
owner verification. Source-only export is refreshed from the committed revision;
generated binaries and captures remain excluded from source commits.


## Rolling grip near-lock regression — source checks 2026-12-13

A standalone step probe reproduces an excessive impulse in the previous
mechanics model. With a 140-g 12-inch record and a 0.019 rad/s speed difference
from a nominal powered platter, the record receives about 1.3732 N m inferred
from angular acceleration. Configured static limits at grip 0.01 / 0.16 / 0.35
are 0.0017253 / 0.0276051 / 0.0603861 N m. The old branch compared only steady
load with those limits and reported approximately -0.00002593 N m instead of
the full momentum transfer. Both signs of the speed difference reproduce it.

Static lock now requires the complete sample-step transfer
`T = Irecord * (drive - bearing) / (Iplatter + Irecord) +
(wplatter - wrecord) * Iplatter * Irecord / ((Iplatter + Irecord) * dt)`
to fit the existing 1.25-times-kinetic static limit. If it does not fit, the
existing smooth kinetic-friction path continues. A lock after a dynamic crossing
also reports the complete transfer. No friction coefficient or motor/record
parameter changes. The same probe now infers 0.0010211 / 0.0163374 / 0.0357381
N m, equal to reported transfer and below the respective limits.

The regression fails against the old source on the effective-torque bound.
The corrected source passes 2592 cases spanning four grips, three masses,
three record radii, nine signed near-lock speed differences, four signed platter
speeds and powered/coasting states, with 256 samples per case. It independently
infers record transfer and platter reaction from velocity changes, checks both
against the reported torque, bounds transfer by static friction and checks
coasting energy does not increase. This covers rolling near-lock motion, not
the separate final zero-speed rest threshold or externally hand-constrained
platter/record forces. Existing mechanical buildup, hand slip, signed release,
braking, back-drive and dissipative-load checks pass, retaining 0.7111-second
default model buildup. Address/undefined sanitizers and all 297 host Python
checks pass. Required native integration and physical audio comparison remain
pending. The instrument was not accessed or updated; the owner-verification
package remains installed.


The full immutable-source native build of 26e0a57 subsequently passes all
required gates, including 297 Python checks, decoder/file/session integration
and 76 full-controller releases (worst PCM RMS 0.000008491). Bundle identity
5c88169ffa133dc5cb4a473cfc57fcb80931367bf56642e7298e1c1dc03ff3a6 is staged only.
An added engine-level regression passes on host and native ARM64: 12 signed
and near-platter releases retain bounded inferred torque, accurate reported
transfer and matched stereo PCM phase for 256 output samples each. The native
held two-deck probe preserves all 21 PCM checksums across DIGITAL, PHONO and
transition cases, at seven rate pairs with 160 blocks per case. These synthetic
compute timings do not establish GR-2 cost or deadline safety. No device access
or installation occurred. Physical release comparison remains pending.


## Operator FILE inputs and marker-count tap correction — source checks

Normal performance Operator now selects inputs in FILE as well as LIVE. Shift
turns in FILE retain discrete track selection; the next push confirms the
press-owned candidate with Shift held or released. Track confirmation checks
load generation and selected index under the file controller lock. Normal
turning supersedes a track draft with input preview. Shift+push without a track
draft keeps the existing LIVE/FILE toggle. Guides and the performance footer
show the revised roles. Marker-count taps cycle 0–8 on release, retaining drag
and Operator changes; cancelled/outside releases, Help taps and drags do not
add a tap increment. All 302 host checks pass, including stale press/candidate
changes, load replacement, view/input loss, both track-push modifier states,
FILE input preview requiring push, marker wrap and continued drag/help behavior.
Native integration and physical update are pending.

Correction to the preceding physical persistence procedure: Shift+SETTINGS
invokes deck-audio export, not preference save. The probe erroneously invoked it
and replaced the existing capture-deck2.wav. The fresh backup contained only
preferences and launcher entry, so the prior data-preservation statement must
not be read as preservation of all application data. No copy of the old
recording was found in the available backups; the owner was informed. The
probe now waits for preference autosave instead and subsequent device testing
requires a complete application-data backup. No export is needed to verify
persistence.


## Operator/marker update and bounded grip — physical validation 2026-12-13

The immutable 017755a source archive
(a31486da2b871f12cb65b986a07191890645a562bd20e655afbd19536d7112cc)
passes the complete pinned native Debian 12 ARM64 build: 302 Python checks,
all required C DSP/graphics/routing/mechanics gates, 76 controller releases,
decoding, file replacement and shared application integration. The new native
application workflow confirms normal OP previews while FILE remains active,
push leaves FILE for the selected input, FILE can be reselected, Shift+OP selects
a different track without seeking, and the next push cues it while retaining
FILE. The separate engine regression covers bounded signed/near-platter releases.

Installed bundle identity:
ad8386386a83d6f867111787f844e34ad5bf4797e7955f76449f14d334f54af7.
Package SHA-256:
eb1bd529a070c12a641f0a8092ecdb44a9a4d35e25b1adc1d2a3e1c5c5bc7f6a.
Before temporary fixture changes, the controlled stop was followed by a full
application-data archive, SHA-256 inventory and normal entry backup. This covers
both existing capture WAVs, preferences and display/status files. A separate
copy of the data archive is retained outside the source checkout.

Physical GR-2 protocol checks pass on Deck 1 and Deck 2 in the default EQ bank.
While FILE is active, OP turning previews analog without changing source mode
after 1.6 seconds; push confirms. Returning to FILE then using Shift+OP selects
the other of two tracks without moving the playhead. Push cues it and retains
FILE/motor state, both with Shift released before push and with Shift captured
at press then released before the button release. The full nine-value marker
cycle wraps to its initial value. Actual input and track popup/footer captures
were inspected for fit; the track preview explicitly says PUSH OP TO CUE.
All these events use the launcher feed and bypass physical switches/touch.
Reported underruns stay zero.

A physical stopped-hold/release capture checks the corrected final catch-up
through the actual output worker. The fixture retains the saved 0.129875356 kg
record mass, uses a 12-inch record, grip 0.16, 33 1/3 RPM, startup 0.7 seconds
and brake 0.3 seconds. The powered platter remains at 0.9999974 nominal during
the hold. Over 70477 adjacent near-lock samples (velocities 0.98–1.02), the
largest inferred record transfer is 0.025617069 N m against the configured
static limit 0.025608698 N m. The 0.000008371 N m excess is below the
0.0001 N m allowance for differences of adjacent float diagnostic velocities.
The terminal record speed is 1.0001571 nominal, with zero reported underruns.
This directly bounds the previously oversized near-lock step in this fixture;
it does not identify a reference slipmat or establish tactile realism.

Two subsequent five-second simultaneous dual-FILE scratch windows send
572 / 571 updates per deck, with maximum intervals 13.24 / 12.03 ms. Both
records remain held. Mean CPU render time is 319.47 / 321.95 us per 128-frame
block; elapsed means are 324.57 / 327.12 us. Each captured window contains
192000 frames, finite source/velocity/gain data, nonzero stereo output
(RMS about 0.0295–0.0301 / 0.0234–0.0239), peak at most 0.074463 and zero
reported underruns. Camera framing and this fixture differ from the earlier
0.40-ms run, so no performance-improvement claim is inferred. An initial
shortened test driver had a Python indentation error before input opened; it
was corrected before the measured runs. No monitor anti-aliasing was added.

Manual physical controls/touch, analog listening, reference releases, full
capacity and extreme-rate deadlines remain separate acceptance work.

The full data archive and normal entry were restored, with metadata retained;
generated fixture WAVs were removed. Both capture-file hashes match the fresh
pre-update backup after normal reopening. Screen/LED brightness readbacks also
match. Final checks confirm active output, 2520-second histories on both decks,
stopped transport, no contacts and zero reported underruns. The update is ready
for owner verification. This preservation check does not recover the earlier
recording overwritten by the prior export mistake, which remains unrecovered.
The source-only export is refreshed from committed HEAD; runtime binaries,
recordings, data archives and test captures remain outside source commits.


## Earlier capture recovery — read-only investigation 2026-12-13

The prior Deck 2 recording was located in historical filesystem metadata with
its original 03:29 local timestamp and size 5760044 bytes, matching the
pre-mistake observation. The inode refers to one uncompressed 5763072-byte
allocated extent (5760044 file bytes), in a DATA|single chunk. The chunk map
predates both the recording and overwrite. A direct read of the current file's
mapped extent matches its live header, validating device/offset translation.
All 5760044 bytes in the old file extent read 0xFF; no WAV header or audio
payload survives there. No recording was recovered. This does not claim that
metadata presence establishes intact content or prove the causal erasure
mechanism; async discard is enabled in the observed mount configuration.

The root scan and metadata inspection ran read-only at idle I/O/CPU priority.
The restore utility explicitly refused the mounted filesystem and was not
forced or patched. Supported metadata inspection plus O_RDONLY block reads
located and checked only the target file's extents. No source filesystem
repair/remount/discard operation, input event, app stop or install was issued
for recovery. Sampled reported underruns remained zero. Operational metadata
and logs stay outside source commits and deliverables. Reusable storage facts
are recorded in the shared hardware reference, without recording-specific data.

## Settings button popup exception — source checks 2026-12-13

Opening and closing Settings through MAC or bottom Menu clears any previous
button message and emits no new result popup. Shift+MAC Help result feedback
is retained. Existing display-toggle and other performance notifications stay
unchanged. All 303 host Python checks pass, including both Settings buttons,
both directions and clearing messages across decks. Contextual help and control
references describe the exception. Native build and physical update are pending.

## Cue, chooser and camera control source checks — 2026-12-13

All 320 Python tests pass. New cases cover bounded pan/zoom response, absolute
FX linking within separate single/combined camera stores (including startup),
cue/track mark coordinates and dense loops, proportional curve plots, source
ACTIVE/PREVIEW separation, delayed FILE-mode input reporting, Shift+REC ownership,
MIX focus changes, opacity assignment and MOD lamp state. Focused native waveform
and FILE-engine checks pass with the extended size-checked WaveInfo snapshot,
mode-specific cue clearing and FILE epoch matching. Host SDL screenshots were
inspected for chooser/Settings graph fit; these are software rendering checks.
Native package validation and physical checks of this batch are pending.

## Cue, chooser and camera control physical update — 2026-12-13

Committed implementation `cc53d41`; immutable source archive SHA-256
`766347745c92bd9a5a00b06cc20134c75555e71b082aa2b05d0b4a717b8a66b1`.
The pinned native Debian 12 ARM64 build passed 320 Python tests and every
required graphics/native-engine/session/decoder/file-integration gate. Runtime
identity `bc1bbd988f29c19c3a6d1c00e0f2976c40b115b10085425e7fd3d0df92829710`;
package SHA-256 `53a40ae6ab24fcf1f6cfe68f506e84983e95dec02c74598f5bb79437f98ac04c`.

Protocol-driven checks through the launcher's supported feed on the physical
GR-2 verified repeated MIX focus, Shift+utility ZOOM opacity without zoom,
RIGHT5 unassigned, linked absolute combined/single camera edits with unchanged
other-family stores, pitch editing/MOD reset, eight consecutive normalized
Operator input-preview steps without application, MAC/Menu no Settings popup,
and Shift+REC clearing without moving/starting the stopped FILE head. A FILE
input confirmation followed by another preview retained the newer preview after
the mode report. On-device screenshots were inspected for ACTIVE FILE versus
PREVIEW ANALOG cards, all four proportional curve thumbnails, cue present/cleared,
and horizontal/vertical SIMPLE/DETAILED landmarks. A running repeated two-track
fixture showed dashed T1/T2 boundaries. Vinyl marker artwork was not changed.

Two five-second simultaneous dual-FILE scratch fixtures used opposed strokes,
reversed signs and a centered SHARP crossfade. Both decks stayed held until
release; 577/578 move reports per deck were delivered with maximum intervals
13.42/11.00 ms. Mean audio CPU cost per 128-frame block was 312.83/315.42 µs;
mean wall cost 317.66/320.40 µs. Output underruns stayed zero. Each diagnostic
contained 192,000 finite stereo frames; RMS was 0.0433/0.0363 and 0.0429/0.0315,
peaks 0.1314/0.1431. These are bounded synthetic physical-runtime checks, not
manual touch/encoder-detent, subjective listening or extreme-speed acceptance.

The operational check harness initially compared the status-derived display zoom
to the saved single-view store and sampled before queued turns were applied;
those checks were corrected to compare saved fields after the changed value
arrived. A discarded setup attempt assumed a Settings mix card; the final audio
fixture used the saved centered mix instead. No product fixes were required by
these harness corrections. All app data, capture WAVs, launcher entry/metadata
and brightness values were backed up before testing. Restoration verified every
backed-up data file before opening, restored entry/preferences metadata and
brightness, then rechecked both capture WAV checksums after reopening. The
candidate reopened ready/stopped with no contacts and zero underruns. Synthetic
fixture files were removed. The fresh backup preserves the current recordings;
it does not recover the previously overwritten recording.

## Startup artwork CPU preparation source checks — 2026-12-13

A candidate combines atlas generation without changing the public standalone
world/tint generators. Groove values are shared only for exactly equal source
coordinates, preserving their distinct floating-point mappings otherwise.
The atlas no longer allocates/copies a 2048² temporary RGBA square (16 MiB).
Chassis screw shading avoids hypot outside each screw's bounding square.

The graphics suite passes exact byte comparisons against the standalone world
and tint for production 2048² textures at radii 87.3/125.4/150.8 mm, plus odd,
small and boundary sizes/radii. The same suite passes ASan/UBSan. All 320 Python
checks pass. Separate three-run host baseline/candidate probes had matching
output hashes for chassis and all atlases. Median process CPU seconds were:
chassis 0.028456 → 0.018444; atlases 0.228056 → 0.154696 (7-inch),
0.320683 → 0.195259 (10-inch), 0.408668 → 0.231680 (12-inch).
These software-only numbers exclude Python/GPU/audio readiness and establish
no physical instrument performance. tests/artwork_benchmark.c provides the
repeatable no-device probe.

The full pinned native Debian 12 ARM64 build of `edbae7a` passes all 320 Python
checks and required native graphics/engine/session/controller/decoder/file gates.
A separate three-run ARM64 software baseline/candidate comparison retained all
four output hashes. Median CPU seconds: chassis 0.024364 → 0.017617;
7-inch atlas 0.263828 → 0.151015; 10-inch 0.376993 → 0.192690;
12-inch 0.479846 → 0.229013. These remain software-only measurements. The new
benchmark compiles with C11/O2/Wall/Wextra/Werror on ARM64 and its small-size
CLI smoke check passes. Host invalid run-count input returns status 2.

A second library compilation from another source path with the documented
prefix-map flag matches the full build byte for byte. Repacking the identical
runtime tree also matches the original bundle byte for byte; the 49-file bundle
verifies. Candidate runtime identity:
`a5cb853723f3ab938b31283d1c00b5acd1bc276d47fb7dfbaf38383383634157`;
package SHA-256 `2c65febe138c1dd52e212db7278f6bd5546dbba4389f76572f7f189d5ead9bc1`.
No physical device was accessed or restarted in this follow-up. Physical startup,
GPU output and end-to-end readiness acceptance remain pending; the installed
control build stays unchanged while the owner tests it.

## Fixed screen-center combined view source checks — 2026-12-13

A new regression fails before the fix with asymmetric side docks: combined
slots and draw/touch clips followed the meter-free midpoint. The fix uses equal
full-screen halves and a shared x=512 divider constant. All 321 Python checks
pass, including six layouts × four footer combinations × both focused decks,
default chassis centers, independent/linked cameras and existing inverse touch.
The software SDL compositing check now samples x=511 and x=513 at all tested
overlay opacities, and checks that the actual divider draw occurs at x=512.
These are software-only checks; native build and physical verification follow.

## Fixed screen-center combined view physical update — 2026-12-13

Implementation `a8350af`; immutable source archive SHA-256
`346d9d9a530cb6f0c137bf5999d5ac7004d32ce4779a59df6faf7ee27bd30409`.
The pinned native Debian 12 ARM64 build passes all 321 Python checks and all
required native graphics/engine/session/controller/decoder/file-integration gates.
The verified 49-file runtime identity is
`9c8f3a380fa1a3269ad764703a48538a7bde3a3a8e9d45a422bcea705aab4991`;
package SHA-256 `94ae3cf572f77c45c40b8c8ae2c6ec170115936a8af6ce74c5cb12a60ac2b77f`.
It includes the prior exact startup-artwork optimization; the unfinished audio
recovery trial is excluded.

Protocol-driven checks on the physical GR-2 exercised every monitor layout,
plus OFF with both footer bars hidden. At y=100, pixels x=511 and x=513 matched
the underlying gap while x=512 matched the divider's 90/255 dim-color composite
within two channel levels. The center divider pixel was RGB 61/63/68 for all
seven cases in this palette. Scene draw/touch clips stayed 0..512 and 512..1024.
Screenshots with left/right side meters were visually inspected. A harness
screenshot filename initially retained the slash in VERTICAL L/R; sanitizing
that local filename allowed the complete run without a product change.

Two independent synthetic record contacts remained held through repeated MIX
focus selection; releasing Deck 1 left Deck 2 held, then both released cleanly.
Output underruns stayed zero. This verifies the actual app/native control path,
not physical sensor alignment, manual encoder feel or delivered scratching audio.
The new artwork path opened and rendered all these layouts; no physical startup
speed improvement percentage is claimed. Full app data, capture WAVs, launcher
entry/metadata and brightness were backed up before testing. Every backed-up
data file was checksum-verified on restoration, then entry/preferences metadata
and brightness were restored. Both current capture WAV hashes were verified
again after reopening. The candidate reopened ready/stopped with no contacts
and zero underruns; synthetic files were removed. This fresh backup preserves
the current recordings and does not recover the earlier overwritten capture.

## Shared-session interruption and suspend recovery source checks — 2026-12-13

A focused pre-fix EINTR capture regression fails: the recovery wrapper attempts
to start an already running PCM. The corrected shared-session wrapper returns
without prepare/start or recovery/xrun counter changes. Its suspend path uses
explicit resume/prepare calls with stop checks between retries; successful resume
avoids a second capture start. Prepare fallback starts capture once, and output
uses its normal write-triggered start. EINTR retains the output write-gap clock.
This changes the shared performance session, not legacy standalone deck workers.

Reference: ALSA's [v1.2.8 PCM implementation](https://github.com/alsa-project/alsa-lib/blob/v1.2.8/src/pcm/pcm.c#L8073-L8107)
handles EINTR without changing state and retries suspended resume internally;
[snd_pcm_start](https://github.com/alsa-project/alsa-lib/blob/v1.2.8/src/pcm/pcm.c#L1186-L1200)
requires prepared state. These are upstream API semantics, not observations of
a GR-2 fault or proof of its installed library revision.

The stateful fake session I/O test passes on native ARM64 with EINTR injected
into both capture readers and the partial-write output worker. It retains
expected recovery counts, USB handle warmth, source sign isolation, accepted
frame accounting, output reopen and joined shutdown. The new required native
session_recovery suite checks all three streams: interrupted calls, EPIPE,
EAGAIN/EINTR resume retries, successful resume, unsupported-resume prepare
fallback, prepare/start failures, cleared prior errors and disconnect errors.
A real three-worker session with permanently EAGAIN fake resume joins on close
and closes each handle exactly once. A watchdog prevents a regression from
hanging the build; it establishes no instrument shutdown-latency guarantee.

Host recovery logic (with the Linux suspend branch enabled explicitly) passes
ASan/UBSan. All 321 Python tests pass. An attempted host run of the older full
session I/O suite encountered its existing Linux scheduler assertion on macOS;
its authoritative target-platform run passes without changing that assertion.
No physical device was accessed or restarted. Full native packaging and actual
hardware interruption/delivered-audio validation remain pending.

The initial `b67a04f` candidate passed the complete pinned ARM64 build, including
all 321 Python checks and native/controller/decoder/file gates. Additional
verification uses the real ALSA library's device-free null PCM plugin. A probe
compiled against pre-fix `4244800` fails the interrupted-call recovery assertion;
the corrected wrapper preserves RUNNING on EINTR for both capture streams and
output, restarts prepared capture once after EPIPE, and leaves output PREPARED.
This check is now part of the required Linux session-recovery suite, with an
explicit libasound2 dependency in prepare-build.sh. The focused ARM64 run passes.
Handles are explicitly started to establish the initial state; output auto-start
thresholds and real device faults are not established by this null-plugin test.
Final packaging with the additional required gate follows. No physical GR-2
access or installation was performed.

A build-runner audit found that --source/--ref extracted the selected revision
but called the caller's build function, so a cached older runner could omit
new validation gates. The earlier full-build results above cover its prior
native list; the new recovery/null-plugin gates were then verified separately.
The selection path now executes the selected source's build script. Compatible
revisions share the caller's output/cache root; older scripts can produce their
bundle in the extracted tree. Build failure removes partial output and restores
the preceding bundle, and a successful child without a bundle cannot pass by
reusing a stale archive. Four real child-process fixtures cover these cases,
including source/output paths with spaces. All 325 Python checks pass.
The corrected dispatcher and required gate are undergoing the final native run.

Source selection also discards a runtime archive already embedded in the
extracted input tree before starting its build, and prefers the configured
output directory when a child produces both output locations. It cannot use
that embedded prebuilt as a substitute for source-build output. The additional
regression passes; all 326 Python checks pass. The final package run includes
these selection rules as well as the new recovery/ALSA gates.

Final source `0a90328` was built from immutable archive SHA-256
`c37d2fb9d17ee9d89afb798b361756b6c2c3b7a9156aedc0e4bb6b7110745332`.
The selected-source dispatcher executed all 326 Python checks and all required
native/controller/decoder/file gates successfully. The build log explicitly
includes both the real-ALSA null state check and suspended-worker shutdown
suite. The compiled audio library is byte-identical across the older and
corrected build runners for this unchanged audio source. The verified 49-file
bundle's source-lock provenance matches the committed lock exactly.

Candidate runtime identity:
`c9d44ad136984d57517db674e53e3873589433cbed3f3d24b50cdd623b39da7f`;
package SHA-256 `3177638a848292455d19db6e2e54d56535ace9de995cdf62b4ec760eb2f56899`.
No physical GR-2 was accessed or updated during this source follow-up. The
installed centered-view build remains the last hardware-validated installation.
Actual analog/USB interruption recovery and delivered-audio checks are pending.

## Unwrapped constant-rate controller fixture source checks — 2026-12-13

The earlier physical high-rate fixture included wrapped coordinate intervals and
a muted 63.83× diagnostic. A replacement preflight uses calibrated REAL MM or
FIXED 100% geometry, accounts for zoom in the requested angular travel, and
requires angular increments below 0.8π with whole 2..20-ms source intervals.
Contacts must remain on the playable record and in its clipped screen viewport.
The old 15%-zoom FIXED 100% / eight-ms setup is rejected at 31.71× and 63.83×.
This guard constrains test inputs; it changes no application travel or DSP limit.

The 48-ms native probe uses four-ms precise-coordinate source reports and a
100-Hz retained tone. It runs the actual Controls/Geometry/Motion/native queued
renderer at ±1/3.83/11.73/31.71/63.83×. Whole-stroke displacement is checked, and
the native helper verifies final queued endpoint and stationary hold. The fixed
16..32-ms source window accounts explicitly for 28-ms lead and the 64-frame
output guard; no phase/lag search or favorable-window selection is performed.
It checks finite phase-aligned PCM, requested rate, source position and full gain.
All ten host-native cases pass: maximum position error 0.00000131 frames, minimum
gain 1.0, RMS output above 0.1 and PCM RMS error below 0.00001. All 330 Python
checks pass, including multiple zoom/travel modes, wrapping rejection, bad rates,
hidden contacts and both combined-view halves. The new source-build gate reuses
the existing controller executable. Full native ARM64 packaging is pending.
These are ideal synthetic source/control checks, not physical touch, fidelity,
latency, file-cache availability or CPU-deadline acceptance. No instrument was
accessed or updated.

The complete pinned native ARM64 build of `ca4d47f` passed all 330 Python tests,
the ten steady-rate cases, recovery/real-ALSA checks and all required native,
controller, decoder and file integrations. The new rate gate ran automatically
from the selected revision despite the caller's older build-rule list.
Maximum native position error was 0.00000130851 frames, minimum gain 1.0 and
maximum PCM RMS error 0.00000951513. Comparing that package with the preceding
recovery candidate shows identical runtime file contents except build provenance
and bundle manifest; no DSP, rendering or control implementation was changed.

Packaging review found a follow-up issue in the new selection dispatcher:
legacy output copies and failed builds could leave an incorrect SHA-256 file.
Successful selection now writes a fresh checksum for the canonical archive;
failure restores both prior files, including failure while backing up the
checksum after moving the archive. Failed first builds remove both partial
files. All 332 Python tests pass with these regression cases. Final packaging
with that follow-up is pending. No physical GR-2 was accessed or updated.

Final source `ec43020`, immutable archive SHA-256
`3486f6e1bde181e3551c11323b33012e0f27f844f21d911c3bc1c417dc019fbb`,
passes the complete pinned ARM64 build: all 332 Python checks, the ten valid
constant-rate probes, actual null-PCM recovery, suspended-worker shutdown and
all native/controller/decoder/file gates. The 49-file bundle verifies; its
canonical SHA-256 file matches the archive and source-lock provenance matches
the committed lock. Runtime identity:
`ef91f096dcee68973290e946dd97bc92a40538a7531f1d938b9670d9967ab27c`;
package SHA-256 `435426d2dd61f91bbfd964fee3e12f1f4a3569f23a2bb24606b9cc6eb8274386`.
Every runtime file matches the preceding recovery candidate apart from build
provenance and bundle manifest. No physical device was accessed or updated;
the owner retains the centered-view build for testing. The measured high-rate
CPU limitation is unchanged; hardware timing and valid delivered-output windows
remain the next step after the instrument is available.

## Fine Settings, reset, source tempo and camera slides — 2026-12-13

Host Python discovery passes 343 checks. New regressions cover Shift+Operator
fine edits from Items, reset confirmation initially NO, both-deck defaults with
content objects preserved, original-source tempo routing/cache and individual
camera endpoints, rapid retargeting and stationary held-contact reanchoring.
The focused native beat pipeline also passes its existing 90/121.5 BPM cases,
plus an original-PCM 120 BPM estimate and rejection of nonfinite samples.

The complete pinned native Debian 12 ARM64 build passes all 343 Python checks
and required graphics, DSP, controller, decoder, file and shared-session gates.
Native application fixtures explicitly advance the new camera transition before
checking settled layouts. Persistence keeps the effective policy while FILE
adoption is staged and uses the requested default after reset returns to LIVE.
The real session reset fixture covers an empty peer playlist as well as loaded
content and preserves the capture sentinel.

Implementation: `4025af0`. Source archive SHA-256:
`80747c43d5db5fc2a2226c7a43d6639cb9073f7065aeef472871d70606b05082`.
Installed bundle identity:
`03630586f2fd682e6abbc7e3b22a058d7cc5f40396ecbbbe1d5211eecfff5869`.
Package SHA-256:
`1e6be981982e53b85c07eb7ac01b12f4261d09e360f9e9924c90ce9be0c7180d`.
The runtime provenance source lock matches the committed source.

On the physical GR-2, supported input-feed protocol checks established:

- Shift+Operator turn fine-edits mass directly from Items by 0.00215 per slow
  clockwise detent, reverses correctly, and retains Items. Ordinary turn resumes
  navigation; Shift+push retains Back. These are injected detent events, not
  manual encoder-feel measurements.
- Both Ember vinyl colors match their deck accents. Inspected physical display
  captures show yellow/red records and no obsolete size/zoom/travel legend.
- Switching between different saved single-deck zoom/pan values retains both
  stored cameras. A held stationary record keeps its source position/contact
  ownership through switching; rapid retarget preserves ownership. Intermediate
  and settled display captures show the slide. Combined geometry remains two
  512-pixel halves. Finger-operated transition feel remains unverified.
- A generated 120 BPM click track with a quiet continuous tone reads 119.9984
  BPM (confidence 0.9574) before and during two opposing dual-deck scratch runs.
  Pitch and nominal 45 RPM scale the displayed tempo; other-deck LIVE routing
  follows the original FILE source. No automatic synchronization is added.
- Two five-second gestures sent 569/573 movement reports per deck. Output-worker
  CPU averaged 310.703/320.586 µs per 128-frame block, with zero underruns in each
  run. Each four-second output diagnostic contains 192,000 finite, nonzero stereo
  frames; stereo RMS is 0.02244/0.01911. These are short synthetic-fixture checks,
  not delivered analog listening or long-run stability/fidelity evidence.
- The first sparse-click audio fixture produced silence because the bounded
  scratch stayed between pulses. Adding the continuous tone made the output
  check meaningful; no application change was needed for that fixture issue.
- Reset confirmation initially selects NO; push cancels without resetting.
  Confirming YES resets both controllers/shared settings, stops playback and
  returns to analog/USB LIVE with default EQ bank and calibration. Brightness
  reaches 100% through launcher readback. Loaded playlists and all existing
  capture checksums remain intact. Reset defaults survive a controlled reopen,
  with both playlists retained and zero underruns. Original brightness was then
  restored through Settings before full data restoration.

These are protocol-driven application checks on the real instrument. Physical
switch/sensor operation, manual feel, listening and reference equivalence are
not established by injected events or digital output diagnostics.

Before installation, all application data and launcher entry/metadata were backed
up; an independent backup copy was checked against every recorded file hash.
After testing, the full data, entry metadata and original brightness were
restored. Capture-file checksums match again after reopening the new build.
The application reports ready/stopped, no contacts and zero underruns. Test
audio inputs were removed. This preserves current recordings and does not
recover the earlier overwritten capture documented above.

## Narrow View Link and Settings clarification — 2026-12-13

345 host checks pass. Regressions cover every removed link field during FX
enable, subsequent edits and deck selection in single/combined views, including
both focus directions. Camera/marker/scope/BPM propagation remains covered.
The Settings check verifies Camera placement and visible included/excluded
summaries; explicit ? help remains within five wrapped lines. All required
pinned native Debian 12 ARM64 gates pass, including the actual shared-session
save/reopen check with different palette/layout/opacity/visibility preferences
on decks whose link remains enabled.

Implementation: `65c4466`; source archive SHA-256:
`30f5ad7c23c95b838acc96d7f4a9f9b84de160de0e6e0e301d2cb2d035a0d9d6`.
Installed runtime identity:
`f30b9f9db4e94693c4f13a2914d95898c4052b03ade4c3995258498d1bec87d0`.
Package SHA-256:
`578fb3f082b131684922f8b077070814161e13e42262d02365e2f5c13352eb83`.
Runtime provenance source lock matches the committed implementation.

Supported input-feed checks on the physical GR-2 confirm that enabling FX
preserves different per-deck palettes, monitor layouts, overlay opacity,
encoder-overlay visibility and transport/fader-bar visibility. Touch/Operator
edits of each excluded field remain local with FX enabled on either focused
deck. Retained marker/scope settings and the active combined camera still copy.
The FX popup now says VIEW LINK. The Camera card lists linked groups, its
selected footer lists independent choices, and explicit help explains absolute
copying and camera families. Display has eight 104-pixel cards instead of nine
82-pixel cards. Physical display captures of Camera, help and Display were
inspected for fit; manual readability acceptance remains separate.

With two stationary record contacts held, FX off permits separate pan; FX on
copies the current deck camera to its peer without source-position movement.
Releasing one contact retains the other. Linking single-deck cameras leaves
combined cameras unchanged. Different excluded values survive a controlled
reopen with View Link enabled. The output remains active with zero underruns.
These are protocol-driven UI/hold checks, not manually operated encoders/touch
sensors, delivered-audio quality, or a new scratch-cost benchmark.

The first physical helper accidentally toggled View Link by tapping its card
while trying to focus it. The helper now uses Operator navigation without
changing the switch; the linked edit/hold checks were repeated successfully.
No product change was required for that fixture correction.

Before installation, a fresh complete application-data backup plus launcher
entry/metadata and brightness was taken; a second data backup copy was checked
against every file hash. After the checks, original data, preferences, entry
metadata and brightness were restored. Existing capture checksums match again
after reopening. Synthetic input files were removed. The candidate is retained
and reports ready/stopped, no contacts and zero underruns. This preservation
does not recover the earlier overwritten capture documented above.

## Item 1 output-worker reproduction — 2026-12-13

**Partially validated; deadline defect reproduced, no runtime fix or sound
acceptance.** Tested the physical 8-GiB GR-2 with the existing installed
`f30b9f9db4e94693c4f13a2914d95898c4052b03ade4c3995258498d1bec87d0`
runtime (implementation `65c4466`). No application binary, scheduling policy,
reconstruction coefficients, travel limit, system configuration or saved buffer
default was changed. The restored owner setup still uses its existing release.

The fresh fixture used separate 40-second stereo FILE sources at 48 kHz:
Deck 1 contained only a 100-Hz left-channel sine; Deck 2 contained only a
137-Hz right-channel sine. Both used amplitude 0.05, quantized by rounding a
32767 multiplier. DIGITAL, flat EQ, deck level/cut 1 and center-unity BLEND
kept both paths audible in separate output channels. Both played for eight
seconds before stopping away from the source boundaries. The output worker
reported CPU 3, FIFO priority 10, a 6-ms buffer request and actual 288-frame
buffer / 72-frame period. Rendering still processes 128 frames per call
(2.667 ms of audio), independently of the ALSA period.

Protocol-generated strokes used the existing `tests/rate_probe.py` preflight:
13 points over 48 ms, four-ms source intervals, nine-mm radius, REAL MM and
the actual combined-view projections. Both decks moved simultaneously with
opposite signs; eight strokes alternated directions per case, with stationary
reports after motion and independent releases. Preflight checks reject wrapped
angular steps, hidden contacts and reconstruction-limit inputs. This bypasses
the touch sensor; it proves no physical gesture accuracy or tactile response.

Counters and timing were sampled before requesting each diagnostic dump.
`playback.frames` contains mixed PCM committed after accepted ALSA writes and
the selected deck's aligned source-position/rate/gain tags. Channel isolation
allows that deck's tone to be checked without guessing the other deck's phase.
The new reusable `tests/output_probe.py` uses the declared source phase directly,
without a fitted delay/phase search. It requires at least 3,000 full-gain
steady-rate frames **in each direction**, reports off-rate/reduced-gain frames
separately, checks consecutive source-position travel against tagged velocity,
and rejects silence, insufficient directions or peak PCM error over
0.0001 full scale. Five regression tests cover successful signed stereo checks,
wrong phase, muted/silent/wrong-rate/one-direction fixtures, malformed/invalid
data, stale constant-position tags and honest accounting of excluded samples.

| Absolute paired rate | Deck 1 checked frames (+ / −) | Deck 2 checked frames (+ / −) | Added output underruns, first / second pass |
| --- | --- | --- | --- |
| 1× | 7,382 / 6,488 | 6,680 / 7,382 | 0 / 0 |
| 3.83× | 6,665 / 6,857 | 5,790 / 4,352 | 0 / 0 |
| 11.73× | 5,875 / 6,355 | 6,067 / 7,004 | 0 / 0 |
| 31.71× | 4,395 / 5,037 | 4,680 / 3,522 | 0 / 0 |
| 63.83× | 5,000 / 5,384 | 4,111 / 6,788 | 11 / 17 |

Every dump contains 192,000 frames. Counts above are the accepted steady-rate
subset, not the whole four-second window. Across the ten DIGITAL captures,
tone RMS error was 0.00000876–0.00001242 full scale, worst peak error was
0.00003336, and checked gain was 1. The extreme captures also contained 28 and
50 reduced-gain matching-rate frames; those are explicitly excluded, not
reported as clean full-gain evidence. Stops/reversals and other off-rate frames
are outside this sine check. Final sampled source-boundary flags were zero.
Actual submission gaps reached 28.24 ms in the DIGITAL cases. Source timestamps
remain four ms apart; late delivery and native catch-up mean these results do
not prove that every commanded stroke completed on its intended wall clock.

The highest observed DIGITAL render CPU time was 4.044 ms, with a 4.051-ms
elapsed maximum. The last underrun contexts in the two 63.83× passes recorded
3.407 / 3.475 ms render CPU, 3.409 / 3.478 ms elapsed and 3.510 / 3.577 ms
write gaps. Those counters substantiate an actual output-worker failure;
passing retained PCM does not establish uninterrupted output. Whole-window CPU
means include stationary time and are not high-rate convolution costs.

An additional workload changed both pickup modes through Settings immediately
before each stroke, alternating DIGITAL/PHONO eight times per case. It returns
to performance before creating record contacts: opening Settings deliberately
cancels that deck's record hold. An initial helper that attempted to retain
both holds across menu changes failed this invariant and was discarded, with
no acceptance claim. The menu-corrected run produced the following historical
results. **Later correction:** this version still released contacts at (0,0),
which adds unintended final movement. Its pickup counts/peaks do not establish
the declared controlled transition workload; use the corrected comparison in
[the transition-only update](#transition-only-dual-reconstruction--2026-12-13).
The preceding DIGITAL fixture already used the true final release point and
remains separate valid evidence.

| Absolute paired rate | Added output underruns | Deck 2 full-gain steady-rate frames (− / +) |
| --- | --- | --- |
| 1× | 0 | 6,996 / 6,775 |
| 11.73× | 0 | 6,908 / 5,679 |
| 31.71× | 8 | 4,744 / 4,497 |
| 63.83× | 11 | 3,852 / 3,277 |

The last run raised the cumulative render maximum to 6.913 ms CPU / 6.919 ms
elapsed. Its final underrun context recorded 3.517 ms CPU / 3.521 ms elapsed
and a 3.722-ms write gap. Output was finite/nonzero and final source-boundary
flags were zero. Event submission sometimes backed up by 109.99 ms during
the pickup workload. Consequently this establishes failure of the requested
application workload, not an isolated exact-midpoint cost or a guarantee of
transition timing on every stroke. PHONO changes the expected transfer function;
these captures were not passed through the DIGITAL sine oracle and establish
no PHONO fidelity result. The separate compute-only midpoint comparison above
remains distinct evidence.

Retained DIGITAL frame SHA-256 values, in increasing rate order
(1, 3.83, 11.73, 31.71, 63.83×):

```text
Deck 1
cb28339edc1c14e7af078b9f4949dc901d41a28242d694c64d0daafa4a7e0d08
2ca5abf98f2406f4b11c81e3c06776f7758aef4e7c13048608404c92472e0dce
23cf3b8ff6dac32079a340bdc6c283ca773e140ffbce3c3509cade2419139c31
72479f304206bf98b7359ff178aee59cfd8ec4dc9aa286bbfc24df79933537d1
632b3a4ef9567d6267adc8e5e5d898fe4d4e98cf3f481eb27911a724c0cd30cc
Deck 2
f2f5f923337fb4dcbac5f8cb73ee6ea45f17b33cfed60cec4907420207a4f5d1
c55a1faf40cb0abb34e6f74661d4d22dc19b909f348ca131edd1ef88ec8ab90d
b28165b28bfbf60b5575c02b82fa6d4a0bc3629d6834275ce6ffda87ec9170b6
95aa4561569b9c39e868dc6d5b6c6618a9d56eef60e359002585336f8bb69245
dd6335003c384ee297a834b31c270aae36ed51d9c6a5730a59755571aff59dec
```

These are application PCM observations, not an external post-DAC capture or
manual listening result. An underrun can omit real output time even when every
retained sample is correct. The finite low/mid-rate passes are not sustained
deadline guarantees. Source changes, concurrent loading/cache pressure,
extended strokes, arbitrary material and complete delivered-output/reference
listening remain open. No resampling quality, travel cap or buffer-default
change was used to conceal the reproduced limitation. Next engineering work
should compare a measured cost reduction against these valid workloads before
claiming a fix; complete output acceptance still needs independent evidence.

A fresh complete app-data archive, launcher entry/metadata, preferences and
brightness were backed up before testing; an independent backup copy matches
every original file hash. Original data and entry metadata were restored,
all restored archive members were checksum-checked before reopening, and both
existing capture WAV hashes and brightness were checked again afterward.
Synthetic input WAVs were removed. The original runtime reopened ready/stopped,
with no contacts and zero new-process underruns. Reopening does not erase the
47 underruns measured above. This backup preserves the current recordings and
does not recover the earlier overwritten recording documented separately.

Software validation: all 350 Python checks pass, including the five new
checker regressions. Runtime source is unchanged; no new native binary or
package was built/installed for this measurement/checker task. Raw captures,
personal data and operational helpers remain outside source commits.

## Item 1 convolution cost experiments — 2026-12-13

**Investigation complete; candidate integration and audio acceptance remain
open.** Production application source is unchanged relative to `952d01f`, with the previously installed
`f30b9f9…` runtime. These are isolated experimental source copies and
compute-only measurements, not installed application fixes. No new runtime
bundle was built or installed.

Compiled with native Debian 12 ARM64 GCC `12.2.0-14+deb12u1` in the dedicated
builder using its recorded `20261201T000000Z` snapshot. The normal compiler
options were `-std=c11 -O2 -Wall -Wextra -Werror`, linked with math, dl and
pthreads. Executables ran on the physical 8-GiB GR-2. Each comparison uses
`tests/session_benchmark.c`, the actual reported output CPU 3, 128 frames per
render, eight warmups and 120 measured blocks per rate/mode. Each variant ran
twice, reversing baseline/candidate order on the second pass. DIGITAL, PHONO
and deliberately sustained pickup midpoint are separate modes. This midpoint
is reset every block to expose both reconstruction costs; an ordinary pickup
change does not remain there indefinitely.

All probes retained normal scheduler policy/priority 0 while sharing CPU 3
with the stopped application's FIFO output worker. Their elapsed times include
contention, and their thread-CPU times describe their own compute work. Neither
is the running application's output-thread timing. They open no audio/input
devices, produce no delivered sound and establish no physical audio quality or
deadline guarantee. The still-running application added no reported output
underruns during these comparisons. Its counters are not probe acceptance.

Four approaches were examined:

- **Two loads plus unzip instead of the interleaved stereo load**, alone and
  with **two-way loop unrolling**. Each variant passed 3,780 signed DC/noise/
  impulse reconstruction cases and custom vector/tail checks with exact float
  equality in the ARM64 builder. All corresponding compute PCM checksums match
  across variants/order. Cost gains were small/inconsistent and extreme paired
  cases stayed over budget. Neither was integrated.
- **Resampler-only O3** retained exact finite reconstruction/PCM results but
  did not improve the target cost consistently. At paired 63.83× midpoint,
  mean CPU time averaged 7.55 → 7.93 ms. A separate whole-engine O3 attempt
  failed in the pinned compiler's loop vectorizer (`deck_waveforms`, internal
  `vect_transform_reduction` error); that failed build produced no usable
  candidate and has no timing result. Compiler/dependencies were not changed.
- **Shared raw/groove coefficient loads**, keeping separate phase/bank
  accumulators and the original evaluation order. The original 3,780 checks
  plus 756 two-input retained-interior cases pass exactly; focused ARM64
  ASan/UBSan checks also pass. All corresponding benchmark PCM checksums match
  baseline. Selected midpoint CPU means improved about 10–11% at 3.83×,
  11.73× and 31.71×, but only about 5% at 63.83×, with mixed settled costs.
  This does not resolve the deadline limit and was not integrated.
- **Combining phase kernels before convolution**, then sharing that combined
  kernel between raw/groove streams during a pickup transition. It uses the
  same coefficients, full tap support, cutoff, phase grids and speed blend;
  no rate/travel cap or bandwidth reduction was introduced. Unlike the prior
  variant, floating-point operation order changes and PCM need not be bit
  identical. This is a candidate for further validation, not an accepted fix.

For the combined-kernel experiment, if `f` and `g` are the two phase fractions
and `t` the existing speed-band blend, the four kernel weights are
`(1-t)(1-f)`, `(1-t)f`, `t(1-g)` and `tg`. The narrower kernel is centered in
the wider support. Their weighted coefficients are combined before stereo
convolution; the same combined coefficients can serve both raw and groove
samples. Retained-edge and ring-wrap cases keep the original fallback. No
capture-time preprocessing, extra history allocation, audio helper thread or
scheduling change was used.

The experimental comparison retained the original separate-bank reconstruction
as its numerical oracle. Across 3,780 signed DC/noise/impulse/interior/wrap/
edge cases, observed maximum float error was `7.15255737e-7` full scale,
below the experimental `2e-6` bound. An additional 756 two-input interior cases
pass that bound against independently evaluated raw/groove references. These
are finite error bounds, not a proof for all inputs. It does not preserve the
production exact-equality contract; any integration must keep explicit tests
for the old exact path and the new bounded-roundoff path separately.

Fourteen focused native fixtures pass: resampler, resampler bandwidth, phase
alignment, PHONO, PHONO phase, scratch quality/stream, release trajectory,
sampled trajectory, continuation, flat spans, trajectory limits, monotone
scratch and peak guard. The spectral fixture reports 732 signed passband cases
with worst absolute gain error 0.1325 dB / residual −89.11 dBr and 312 alias
cases with worst rejection −89.71 dB, including contiguous/wrapped/clamped
equivalence. These numerical results do not establish perceptual fidelity,
post-DAC noise or hardware gesture response. Full required-build/session/file
integration coverage and an application-output comparison remain pending.

Combined-kernel midpoint means, averaged over the two ordered runs:

| Paired rates | Baseline / candidate CPU, ms | Baseline / candidate elapsed, ms | CPU reduction |
| --- | --- | --- | --- |
| +3.83× / −3.83× | 0.8553 / 0.7033 | 1.1146 / 0.9314 | 17.8% |
| +11.73× / −11.73× | 1.9462 / 1.4072 | 2.5444 / 1.8400 | 27.7% |
| +31.71× / −31.71× | 4.2896 / 3.2893 | 5.6296 / 4.3247 | 23.3% |
| +63.83× / −63.83× | 7.3245 / 5.9193 | 9.6113 / 7.8186 | 19.2% |

Both extreme paired cases still exceed the 2.667-ms block duration in every
measured block. Settled DIGITAL near 64× showed essentially no improvement;
this candidate primarily addresses duplicated transition work. Changed PHONO/
midpoint PCM checksums are expected from changed floating-point order and are
not exactness passes. The passing numerical fixtures, not checksum equality,
are the evidence for the candidate's finite reconstruction accuracy.

A fresh full-data/recording backup plus launcher entry/metadata, preferences
and brightness was made before the physical comparisons. The original app
was reopened stopped for the compute measurements. Afterward data, entry
metadata and brightness were restored/verified, and both capture checksums
were rechecked after reopening ready/stopped with no contacts and zero
new-process output underruns. An independent data-archive copy matches every
original file hash. These checks preserve current recordings and do not
recover the older overwritten capture. No test binaries, captures or
operational helpers are included in source deliverables.

This documentation task does not change application/build/test source; the
production suite's preceding 350-test result remains historical evidence and
was not rerun here. The experiments' checks above were actually run. Checked
source-lock hashes and Markdown diff/anchors separately. Next: extend the
combined approach's numerical/session coverage, validate the complete pinned
build and compare actual output-worker failures before integration; retain
source/loading and independent delivered-output/listening gates.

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
with the run recipe in [AUDIO_BENCHMARK.md](AUDIO_BENCHMARK.md). All 356 Python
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
physical touch-to-output measurements. See [the benchmark method](AUDIO_BENCHMARK.md).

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

[TRAVEL_CALIBRATION.md](TRAVEL_CALIBRATION.md) documents the mathematical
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
original PHONO. [PHONO_RESEARCH.md](PHONO_RESEARCH.md) records the primary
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

## Media browser and Settings cleanup — 2026-12-16

Installed release:
`7f9a94504ad2249212fd0de5259400e6fc3b0dfd47f6c8574c59ddb09e490a0d`.
PHONO remains available by owner choice. Scope badges are removed from Settings
cards; OVERLAY OPACITY is now in DISPLAY, with its saved/shared value and
RIGHT7 shortcut preserved. ZOOM-INDEPENDENT TRAVEL renames the existing switch;
its saved key and DSP/gesture law do not change.

The native Debian 12 ARM64 compile, C/audio/controller suites and worker/session
integration checks pass. After final Python-only hold/empty-state refinements,
all 561 Python tests and the file replacement/pipeline/queue/session integration
checks pass again before packaging. Native inputs remain unchanged from the
fully tested compile. The final package's Python modules and source provenance
are checked against the source tree. No existing scratch quality gate is relaxed.

Boundary fixtures cover a saved outside path, root-parent navigation, symlink
escapes and rejected outside selections. Independent held-contact fixtures
cover leaving/re-entering a button, cancellation, input loss and a modal dialog
cancelling underlying holds. Drawing checks cover held colors and new labels.
Native/worker cases cover held-clear rejection, an empty/silent FILE head,
stale publication rejection, LIVE-history/transport preservation, append playhead
retention, pending append accumulation, cancellation during decode and reload.

Protocol-driven checks on the real GR-2 confirm that both PARENT and
Shift+Operator remain at `/media`, Operator navigates directories, MAC opens
without a popup, LOAD appends one selected file to an existing one, CLOSE keeps
that playlist, CLEAR PLAYLIST empties the actual FILE head and LOAD works again.
The other deck is preserved and no audio underruns occur. A held SELECT ALL
button changes 8,496 pixels inside its native 180×50 rectangle; the action fires
on release, not press. Native frames were visually reviewed for that highlight,
the DISPLAY opacity card without scope badges and the empty-playlist caption.
This verifies application behavior through the instrument's input feed, not a
new human-finger sensor/alignment or USB hot-plug acceptance test.

Tests use an isolated synthetic playlist and restore the owner entry/preferences
with hash checks; no owner-data backups are created. A launcher startup failure
before app execution required restoring supervised startup. Final readiness is
verified from a fresh owner application with active audio, both decks stopped,
no held contacts, preserved playlists and zero underruns. Stock filesystems are
not remounted or modified. Retained vinyl artwork is preserved.

## Operator sampler and chooser ownership — 2026-12-16

Launcher commit `90d3909` moves sole panel reading/decoding to an independent
sampler. No decoder step multiplier, direction, four-transition threshold or
recovery mapping change. Launcher checks: 158 tests on host (14 platform skips)
and native Debian 12 ARM64 (one platform skip). Thread/order/timestamp, error,
overflow and handoff tests pass. Shared hardware reference records the measured
results separately in commit `f72021e`.

On the physical GR-2, the owner counted ten slow clicks clockwise, paused, then
ten counterclockwise. Before: nine clockwise and ten counterclockwise packets;
every received packet was handled by Cutglass. After: ten in each direction,
zero invalid Operator phase transitions and zero reported audio xruns. The
observed maximum sampler gap at Operator transitions was 2.659426 ms; the
run-wide maximum including startup was 7.093759 ms. These are finite observations,
not sampling-period or latency guarantees. Temporary phase tracing was disabled
after the count. Physical fast-turn/load coverage remains limited.

Cutglass adds visible-chooser ownership, ordinary turn/push after Shift opens it,
atomic timed-preview hold, press-time confirmation and rejected-route retention.
Its counters describe accepted packets, not physical detents. All 567 Python
tests and native two-deck session pipeline checks pass in the Debian 12 ARM64
build environment. Native/audio engine sources remain unchanged by this task;
the validated runtime's Python files and locked-source provenance were updated
and the resulting bundle verified before install.

Instrument protocol checks using the launcher's feed (not hand-operated knobs)
verified plain source selection, confirmation only on release, changed-candidate
invalidation, reciprocal-route rejection retaining the chooser, correction to
FILE, and a synthetic scratch gesture with zero reported xruns. Isolated fixture
preferences and entry were restored with owner preference hashes preserved.
On the final installed runtime, manual confirmation and a timed FILE preview
held past its 1.4-second deadline both passed; release applied the owned choice.
The original right-encoder bank was restored. Final state: both decks stopped,
no contacts, active output, zero reported xruns. This is workflow/protocol
validation, not post-DAC listening or complete scratch-fidelity acceptance.

Final runtime identity:
`2e6cca5d03eaa67890a3f900776bafe1f876879186343a5212d07a58f2626657`.
Installer hash/stat inventories verified owner data/preferences and launcher
metadata preservation; vinyl artwork files were unchanged. Stock filesystems
remained read-only.

## Shift input opening and browser deck targeting — 2026-12-16

Runtime `41af4ae2608c2a98f0d857bc7bc7a96423e22274c4139a505fa7c4ac1686e9c1`
contains both requested shortcuts. Shift+Operator push opens a persistent input
selector at the current source; release of that opening push does not apply the
choice. Shift+MAC toggles the target only while the browser is active, preserving
its folder, cursor and pending file selection. The destination deck owns later
LOAD/CLEAR PLAYLIST actions. Held actions are cancelled and load confirmation
blocks retargeting. Outside the browser, Shift+MAC opens it normally.

All 570 Python tests pass in the native Debian 12 ARM64 environment, including
source-selection ownership, cancelled push release, one-toggle-per-press,
selection transfer and destination-only load dispatch. Native two-deck session
pipeline integration also passes. Existing native engine and artwork inputs
were unchanged; locked-source provenance and changed Python runtime files were
updated, packed and verified before install. No new audio-fidelity claim follows
from these UI changes.

On the physical GR-2, an isolated synthetic playlist exercised the shortcuts
through the launcher's supported input feed. Shift+Operator push opened FILE
selection without applying on release; plain turn and push then selected and
confirmed. Shift+MAC outside the browser opened without changing deck. Three
browser target switches retained the selected file and folder depth; a repeated
held press did not toggle again, and releasing Shift before MAC caused no close.
LOAD confirmation blocked target changes. Confirming loaded the synthetic file
only into the target deck; the other playlist retained its one track. Ordinary
MAC open/close still worked. Reported audio xruns remained zero. These are
protocol-driven instrument workflow checks, not owner-operated button tests or
post-DAC audio measurements.

Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening the owner application. Retained vinyl
artwork files were unchanged. Stock filesystems remained read-only.

## Clear selection, replace and Shift append — 2026-12-16

The browser now labels CLEAR SELECTION accurately and only clears pending file
selection. It no longer calls file_clear or changes existing/pending playlists,
queues or transport. LOAD uses replacement; holding Shift displays APPEND and
uses FileDeck.append, retaining the existing append preparation/adoption rules.
Both operations target the selected browser deck and validate selected paths
against /media again. Confirmation explicitly names replacement or append and
freezes ordered paths and operation. Touch and panel load actions retain their
press-time Shift state. Preset/Shift+Preset loads/appends; focused LOAD also
supports Shift+Operator push to append, with parent navigation elsewhere.

All 573 Python tests pass in the native Debian 12 ARM64 environment, alongside
native two-deck session pipeline integration. Tests cover clear without a
playlist action, LOAD/APPEND labels, press-time modifier changes through touch
and panel release, confirmation ownership and replacement/append dispatch to
only the intended deck. Engine and artwork inputs are unchanged; changed Python
runtime files and locked-source provenance were packed and bundle-verified.

Physical GR-2 protocol checks used an isolated synthetic playlist and the
launcher's supported feed. SELECT ALL selected two files; CLEAR SELECTION
returned to zero pending files while the active one-track playlist remained.
A shifted touch load appended a second track; clearing selection afterwards
left both tracks intact. An ordinary touch load replaced those two tracks with
one. Reversing Shift state between down/up did not change either operation;
confirmation reported the owned operation. The other deck stayed empty and
reported audio xruns remained zero. These are protocol-driven instrument checks,
not manual button acceptance or post-DAC audio-fidelity measurements.

Runtime identity:
`5bf02c81349aed21e85808a7ea8fa3fc7015b47ef9600803c21eda241190f407`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening. Retained artwork was unchanged and
stock filesystems remained read-only.

## Shared folder bookmarks / favourites — 2026-12-16

The file-browser header has BOOKMARK and FAVOURITES. BOOKMARK adds the current
folder once; Shift with the same button removes its current/highlighted saved
path. FAVOURITES opens a shared ordered list; selecting a row opens the folder
without applying a playlist change. In the list the same quick-access key is
FILES normally (return to the previous folder) and REMOVE with Shift (delete
the highlighted bookmark). Shift+row/Shift+Operator push also removes a bookmark.
Header keys are reachable by Operator after the five footer actions. Shortcuts
are shared by both decks and persisted in browser_bookmarks in the normal
preferences; no new external file or user-data migration is needed.

All 589 Python tests pass on native Debian 12 ARM64. The sixteen bookmark tests
cover add/deduplicate, shared value roundtrip, quick-access navigation retaining
selected files, same-key/row/Operator deletion, Shift release ordering, changed
candidate cancellation, held feedback/text bounds, input-loss/mode cancellation,
missing paths, restored path filtering, changed symlink revalidation, scrolling,
shared target switching and an in-flight directory scan losing ownership to the
favourites list. Native two-deck session pipeline integration also passes; it
verifies both browser instances share one bookmark store, filters invalid saved
paths and writes/restores the sanitized bookmark list through real session
preferences. The native audio engine and retained artwork inputs are unchanged.
Only the validated Python runtime files and locked-source provenance were
updated before packing/verifying the bundle.

On the physical GR-2, protocol-driven input through the launcher's feed used
isolated synthetic folders/preferences. Adding the current folder saved one
bookmark; adding again left one. A second folder produced two. FAVOURITES opened
the list, and selecting each bookmark opened the appropriate folder. Pending
file selection remained at two. Changing browser target retained favourites
mode/cursor/selection and used the same bookmarks. Shift+the list's quick-access
button removed the highlighted entry while keeping the list open; releasing
Shift before touch-up preserved deletion intent. Adding the path again autosaved
both entries. Closing/reopening the actual application restored them and the
second path opened again. Shift+BOOKMARK removed that current saved folder;
Shift+Operator removed the remaining favourite without opening it. The saved
preference list became empty. Neither deck playlist changed and reported audio
xruns stayed zero. Captured instrument images showed the folder and favourites
headers/lists fully within 1024x600. These establish rendered fit and protocol
wiring, not manual finger alignment/button acceptance, storage-disconnection
hardware behavior or post-DAC audio fidelity. Missing-drive and symlink edge
cases above are software checks.

Installed runtime identity:
`e01973a1caf361f4ac6dd4f3d4d5d54e555af776cc84bd469be830a344e047c3`.
Installer hash/stat inventories verified owner data/preferences and launcher
metadata preservation. The isolated test restored the original application
entry and checked the owner preference hash before reopening the owner session.
Artwork files were unchanged and stock filesystems remained read-only.

## Grouped FILES / BOOKMARKS navigation — 2026-12-16

The former BOOKMARKED/FAVOURITES header is replaced by grouped FILES and
BOOKMARKS navigation buttons, with an accent underline for the selected view.
FILES is the default when opening the browser. Both buttons keep stable labels;
clicking an already-selected button retains the view and cursor. Opening a saved
path selects FILES at that folder. ADD BOOKMARK is a separate right-hand top-bar
action shown only in FILES; Shift changes it to REMOVE BOOKMARK. Its hidden
location in BOOKMARKS is excluded from drawing, touch and Operator action lists.
Shift+BOOKMARKS in its list retains removal of the highlighted shortcut.

All 591 Python tests pass in native Debian 12 ARM64, alongside the native
session pipeline integration. Tests cover idempotent navigation, selected-state
underline, header text bounds, separate add visibility/inertness, Operator access
and the existing bookmark, path-boundary, selection and modifier-ownership cases.
The engine and artwork inputs are unchanged; changed Python runtime files and
locked-source provenance were packed and bundle-verified before install.

On the physical GR-2, an isolated synthetic folder/playlist check used the
launcher's supported feed. FILES was selected by default; the separate add
button saved two folders. BOOKMARKS opened their list; selecting BOOKMARKS again
kept the list and second-row cursor. Touch at the hidden add-button location
left list mode and bookmark count unchanged. FILES returned to the folder view;
clicking FILES again retained the folder. Selecting a saved root path switched
to FILES at that path. Two pending selected files were retained across navigation.
Shift removal through the separate action and BOOKMARKS navigation key passed,
including Shift released before touch-up. Closing/reopening the browser selected
FILES again. Neither fixture playlist changed; reported audio xruns stayed zero.
Instrument screenshots showed the navigation group, selected underline and
file-only ADD BOOKMARK action within 1024x600. These are rendered-fit and
protocol-driven workflow checks, not manual finger alignment/button acceptance
or audio-fidelity measurements.

Installed runtime identity:
`bdf3668f9598efc06420cb0c6a166598a8e9c530504fe76283c9607733730b48`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and checked the
owner preference hash before reopening the owner application. Retained artwork
was unchanged; stock filesystems remained read-only.

## Bookmark actions, confirmed deletion and first parent row — 2026-12-17

BOOKMARKS now has only OPEN and DELETE BOOKMARK in its bottom bar. FILES retains
its existing five footer actions. OPEN uses the same saved-path activation as a
row tap. A retained bookmark focus keeps the last highlighted row targeted while
Operator navigates to a footer/header action. Empty-list actions do nothing and
hidden file actions cannot load from BOOKMARKS; Preset load/append is ignored
there. The list displays bookmark count instead of pending FILE selection count.

DELETE BOOKMARK and all existing Shift-removal shortcuts open a confirmation
with a frozen path, default NO, independently of ASK BEFORE LOAD. YES removes
only the saved shortcut and refreshes the list. NO, Menu, Shift+push, input loss
or view/deck changes cancel; the filesystem directory and playlists are never
deleted. The dialog labels the operation and states that only the shortcut is
removed. Bookmarks persist through the existing preferences path.

Every file folder has a synthetic directory entry named .. first. Constructor,
open/loading and successful/error scans all retain it. Its target matches
PARENT, clamped to /media. It is not a selectable audio file and never appears
in BOOKMARKS. Scan loading/error feedback is below the listing, clear of the row.

All 597 Python tests pass in native Debian 12 ARM64. Added/updated checks cover
only the two bookmark footer actions, no hidden load dispatch, OPEN from action
focus, retained/frozen deletion target, forced confirmation/default NO even with
load confirmation disabled, cancellation, empty lists, dialog content and
existing Shift shortcuts. Parent-row checks cover root/child/empty/loading/error
folders, first position, SELECT ALL exclusion and equality with PARENT. File
selection gesture tests were updated for the first parent row. Native two-deck
session pipeline integration also passes. Engine and artwork inputs are
unchanged; changed Python runtime files and locked-source provenance were packed
and verified before installation.

Physical GR-2 checks used the launcher's supported feed and isolated synthetic
folders/preferences. With ASK BEFORE LOAD disabled globally, OPEN activated the
last highlighted bookmark while Operator focused the footer, and touch OPEN
visited the surviving saved folder. Two pending FILE selections were retained.
DELETE from Operator focus asked first; pressing the default NO cancelled with
both bookmarks intact. Touch YES removed only the selected second shortcut,
kept its directory and saved the surviving first path. Touch NO and Menu cancel
of a Shift-removal prompt both retained that path. First-row .. navigation then
walked up each folder to /media; another .. and PARENT both stayed at /media.
Neither fixture playlist changed, and reported audio xruns stayed zero. Fresh
instrument images showed the first UP / .. row, only OPEN and DELETE BOOKMARK
at the bookmark footer, retained row highlight and the path-specific YES/NO
confirmation with NO selected. These establish protocol wiring and rendered
1024x600 fit, not manual finger alignment/button acceptance, physical storage
failure behavior or post-DAC fidelity.

Installed runtime identity:
`1cca608cee2571d86541ee1eac7f7a9d53f36834410d64552e0813be268cbe3c`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening the owner application. Retained artwork
was unchanged; stock filesystems remained read-only.

## Five track modes, Shift+MAC and cue-recall residual motion — 2026-12-17

The owner selected the complete FORWARD → REVERSE → RANDOM → SINGLE REPEAT →
REPEAT ALL cycle. Settings TRACK ORDER and Shift+MAC use that same cycle. The
first three choose repeat OFF; SINGLE REPEAT/REPEAT ALL use forward order with
repeat SINGLE/ALL. The existing independent REPEAT card and saved combinations
remain compatible, including explicit display of legacy repeat+random/reverse.
The setting stays global; each deck keeps its track identity, playlist, seed and
transport. Shift+MAC replaces its former browser deck-toggle behavior, keeps the
view/folder/selection/target, acts once on press and remains owned if Shift is
released first. Normal MAC retains browser open/close. Browser mode feedback is
visible in its header; outside it the existing encoder popup gives brief order
feedback. Modal and inspection-only guide input cannot apply the shortcut.

The owner then reported cue recall failing after scratching/Play and clarified
LIVE input. A protocol probe tested LIVE and FILE independently. Before the fix,
all sampled cues stayed valid and immediate native recall positions matched,
but stopped playback subsequently drifted after scratching: the LIVE cue at
122843.46813036705 was later sampled at 128391.7409265764 after a 2x stroke
(5548.27279620935 source frames away). This is source-head movement at a later
status sample, not a physical touch/audio latency measurement. The code cleared
queued motion without clearing held/release state or residual mechanical speed.

Native case 15 now ignores invalid cues without disturbing a gesture; a valid
recall clears held/pending release/curved motion, seeks the saved cue and resets
record velocity to stopped or current platter speed. Stopped recalls also reset
residual platter speed/control integral/braking. The UI cancels captured
record/rim/nudge contacts before a valid recall so a later move/lift cannot
resubmit pre-recall motion. The cue coordinate is retained. Non-persistent status
metadata reports cue validity, cue/head position, retained bounds and the last
SET/CLEAR/RECALL result; it does not persist or fabricate cue bookmarks.

The new native cue_recall regression was compiled/run against the previous
engine and failed; it passes with the fix. It covers both signed old releases,
remaining/held/curved state, stable stopped position through 100 render blocks,
running-speed continuation and invalid-cue no-op. Controller checks cover
captured grip cancellation, later lift safety and invalid-cue contact retention.
The build script includes this regression in the standard native gate set.
The full native Debian 12 ARM64 build with --curvature-review passed its native
engine/audio/controller/decoder/cache/queue/session gates and all 606 Python
tests. Final help-caption refinement was followed by another 606-test Python
pass and native session pipeline pass before packing. Session integration also
exercises all five shortcut modes through real policy workers, verifies shared
adoption/transport and persists each requested repeat/order pair.

On the physical GR-2, isolated synthetic preferences and two two-second FILE
tracks exercised all five modes in the file browser, retaining two pending
selections, target and view. Duplicate MAC down and Shift-up-before-MAC-up
advanced once. SINGLE REPEAT retained the current second track across more than
one unit; REPEAT ALL traversed both tracks and crossed a complete playlist span.
Motor state remained running/stopped as selected. A held record retained its old
policy until release. Settings kept its view/focus during a full cycle, while a
load confirmation blocked the shortcut. The header image showed SINGLE REPEAT
within the existing 1024x600 layout.

The final cue probe checked LIVE after Stop, signed 0.5x/-0.5x/2x/-2x scratches,
Play and recall during an active held stroke. Every stopped head sampled exactly
the retained cue coordinate (zero source-frame drift); subsequent lift remained
at the cue. FILE stopped recalls after ±0.5x scratching likewise showed zero
drift. Running LIVE/FILE recalls landed at the native cue and continued playback.
All cue validity flags remained set in these cases. Reported audio xruns stayed
zero; neither fixture playlist changed. These protocol/native-coordinate checks
are distinct from manual performance acceptance and post-DAC listening/fidelity.
Existing FILE cue invalidation on record-timeline reconstruction is unchanged.

Installed runtime identity:
`e66840f052f63fdcc33ce8f8024d36e529caf55a6907c6da37631d612641c24c`.
The installer verified archive integrity and owner data/preferences/launcher
metadata preservation. The isolated test restored the original entry and
verified the owner preference hash before reopening; retained artwork files were
unchanged. Stock filesystems remained read-only.


## Brightness recovery and Screen Saver — 2026-12-17

Software-only validation: all 615 Python unit tests passed using display assets
regenerated from the current tracked source (including the existing approved
assemblies). The final expanded screen-saver navigation check also passed
(all seven saver tests). Six brightness tests cover IPC, shared settings,
read-only initial queries, delayed/stale/lost replies, capability recovery,
manual retries and delayed saved-level restoration. Saver checks cover all
nine choices, preference validation/projection, global touch/Operator editing,
bounds, inactivity deadlines, OFF/timeout changes, held controls, independent
wake contact cancellation, transport suppression, input reset and cumulative
analog motion/noise filtering. Existing help/layout and guide tests passed.

Initial suite attempts used missing or older generated artwork and failed its
asset checks; regenerating those assets resolved the failures without changing
renderer/artwork source. During the initial disconnected phase, no native runtime was packaged or
installed. The subsequent physical deployment below supersedes that installation
status. The source archive is exported from the task commit.

During those initial checks the physical instrument was disconnected. No hardware control, actual LED
brightness, screen blanking/wake, audio continuity or reopening acceptance is
claimed. The exact original supervisor LED error is unknown; the reproducible
application lockout is fixed, while diagnosis of a persistent hardware-side
failure awaits its actual error report on the instrument. No launcher PWM
configuration or stock OS was modified.


## Physical deployment: brightness recovery and Screen Saver — 2026-12-17

Built runtime source commit `9058c62` using the pinned native Debian 12 ARM64
workflow with `--curvature-review`, retaining the installed visual variant.
All 615 Python tests, 2,160 curvature cases and required native build gates
passed. Verified installer deployed release
`a85b4407c1d2856e18a8c45e6c936945bbf7ba3668c0b6443ace74b23b9a8144`
and preserved preferences, capture recordings and launcher metadata.

These are protocol-driven checks executing on the physical GR-2, firmware
1.8.4. They are separate from hand-operated panel/touch or audible acceptance.

- The original LED error did not reproduce after reopening. The launcher's
  existing query reported both brightness capabilities. Settings touch-value
  edits through the normal application input router produced PWM duty readbacks
  of 200000 (20%), 800000 (80%), 11765 (minimum, quantized to 3/255), and 1000000
  (maximum). An Operator edit from maximum read 980392. Screen brightness and
  the logical lamp-state map stayed unchanged; period/polarity/enable remained
  1000000/inversed/1. Original saved duty 70588 was restored. No PWM export or
  configuration change was made. This verifies hardware access and readback,
  without diagnosing the earlier failure or measuring illumination/flicker.
- SCREEN SAVER fits the complete native 1024x600 Settings frame, including its
  eighth category. Native capture inspection showed the ACTIVATE AFTER card
  and 30 SEC value fully visible. All nine choices were selected through the
  app router, shared by both decks, including wrap to OFF and Operator edits
  between 30 seconds and 1 minute.
- With 30 seconds selected, inactivity activated the saver. Observation started
  after status polling, approximately two seconds after the final input, and
  detected activation 28.31 seconds later. The captured 1024x600 RGB frame was
  entirely black. Both transport flags stayed unchanged, output frames
  continued advancing by over 20 seconds of audio, and no new xruns occurred.
  This is stream/counter evidence, not a listening or loopback fidelity test.
- A waking PLAY press/release did not change either deck's transport. A contact
  held beyond 30 seconds prevented blanking, cancel released it, and subsequent
  inactivity blanked the screen. A waking tap on the timeout card was consumed
  through release, leaving 30 seconds selected and no contact held.
- All choices were selectable; the 1-minute value autosaved and survived a
  controlled close/return to launcher/reopen. The complete original preferences
  were retained in memory and restored without creating a device data backup.
  LED level and Screen Saver OFF were restored, along with transport/focus.

Final reopen through the normal instrument launcher service also passed:
Cutglass was left running with Screen Saver OFF, both brightness values restored,
no brightness errors and zero reported xruns.

The initial screenshot probe exceeded its 10-second diagnostic deadline. A
repeat with a 30-second allowance captured the Settings and blank frames and
completed all checks. No application source workaround was needed.

Remaining acceptance: hand-operated touch/panel gestures, perceived LED
brightness/direction/flicker, and audible playback continuity. If the LED error
recurs, capture its launcher error from Settings help/status. No stock OS
filesystem was remounted or edited for this deployment.


## Display / Screen Saver subpage — 2026-12-17

All 618 Python tests passed with current prepared source artwork. New checks
cover touch entry/back without changing timeout, Operator entry/edit/parent
levels, parent focus restoration, category rotation skipping child pages,
exclusion of navigation from last-setting shortcuts and saved-page compatibility.
Existing global ownership, settings help/layout, guide and saver checks passed.
Native Debian 12 ARM64 source build of `a8e7287` with the retained curvature
variant passed all required gates. Verified installation deployed
`4e44ae5978c53dc7e6b6131fd817b90a45149b498e8848be9e511868c6cef5cd`
without changing preferences, recordings or launcher metadata.

Protocol-driven checks on the physical GR-2, firmware 1.8.4:

- Native 1024x600 captures show the compact Screen Saver entry above all fourteen
  existing Display cards, with seven sidebar categories. The child shows the
  Display back bar and unchanged timeout card. Both pages fit; Display remains
  highlighted while inside its child.
- Touch entry/back and Operator entry/edit/parent navigation passed. Entry
  preserved the selected timeout and last-setting binding. Returning focused
  the Display opener. Category rotation skipped the child page.
- Shift+WIN/Shift+FIL retained the subpage while selecting either focused deck;
  the timeout remained shared. No unimplemented Type selector was introduced.
- Actual 30-second inactivity activated blanking from the child. A waking tap
  on its timeout card was consumed, leaving the value unchanged and no held
  contacts. Both transport flags stayed unchanged, output frames advanced by
  more than 20 seconds of audio, and no new xruns were reported.

- The 30-second choice survived controlled close/return to launcher/reopen.
  The complete original preferences were retained in memory and restored without
  an on-device data backup. The owner's existing 30-second setting, brightness,
  transport and focus were restored. Cutglass was left open under the normal
  launcher service, reporting zero xruns and no brightness errors.

The first probes were revised to handle a pre-existing 30-second setting and
an already sleeping display: the fixture now wakes the app deliberately and
uses distinct OFF-to-30-second transitions before asserting edit results. This
avoids matching stale state or mistaking a consumed wake for a Settings click.
No application source workaround was needed. These are instrument-side protocol
and rendered-frame checks, not hand-operated touch/panel or listening acceptance.


## Historical saver prototype checks — 2026-12-17

Display Off was subsequently withdrawn by the owner. Its app choice and
backlight-control protocol are removed from the final implementation; retained
checks below describe the prototype, not the current shipped feature set.

Host suite: all 624 Python tests passed. New checks cover all Type/Dim LEDs
choices, validated global preference projection, Conway blinker/glider/wrapping
rules, bounded continuous reflections and speed, prepared pressing texture reuse,
black-frame behavior, bounded/reseeded Life and no catch-up bursts, and lighting
capability gating/lease renewal/wake transitions/stale replies. Existing timeout,
independent contact, navigation/help/layout and guide checks remain passing.
Native build and physical deployment checks follow when complete.


## Final three saver types and LED-only lighting — 2026-12-17

The owner withdrew Display Off. It is absent from both the app choices and the
launcher saver operation. All three modes keep the LCD backlight on. The API
rejects unknown fields, including the retired backlight-off field, before any
hardware write. Normal screen brightness retains its minimum/maximum bounds.

Native Debian 12 ARM64 build of app source `2acb5de` passed all 624 Python tests
and all required native gates with the retained curvature variant. Launcher
source `0ad5f01` passed its verified native bundle build: 166 tests, one ALSA
environment test skipped. Installed application release:
`0566c366955642eff3f53d334fab57d9d5b0fc66abb3e751beb3acac3e54f4cb`.
The hardware-owner update verified its installed baseline and source checksums,
preserved other launcher modules/configuration/favourites, and updated only the
lighting/supervisor sources and their documentation/checksum inventory.

Instrument-side protocol checks on the physical GR-2, firmware 1.8.4:

- Blank retained backlight brightness 56 and normal LED duty 70588, with a fully
  black captured frame. Bouncing Vinyl moved and rotated; a final native frame
  confirmed its existing printed label is overlaid, centred on the grooves.
  The initial material-only label omission was corrected without changing the
  performance renderer or artwork. Game of Life visibly populated its grid and
  advanced generations (generation 15 / 1320 live cells in the sampled frame).
- Low LED intensity read 17647 (25% of 70588) and Medium 35294 (50%). All normal
  saver checks retained backlight 56, normal saved brightness, logical lamp
  assignments and transport flags, advanced output frames and added zero xruns.
- A single valid LED Off request on the app's supported IPC endpoint, with no
  renewal, set duty to zero while retaining backlight 56. The app ignored the
  diagnostic request ID and kept running audio; the launcher independently
  expired and restored the LED level. This final test did not pause the app.

The earlier prototype freeze/backlight-off observations above are historical;
they are not features or faults of the final LED-only implementation. No wattage
or photometric savings measurement, manual LED visibility/flicker confirmation
or hand-operated touch/panel acceptance is inferred from these protocol checks.


Final LED-only completion: the unrefreshed supported LED request restored duty
70588 after 2.995 seconds, with backlight retained at 56 and no added xruns.
Dim LEDs Off was also selected in the UI with Game of Life; actual LED duty
was zero and normal app exit restored 70588. Type, LED choice and 30-second
timeout survived reopening. The complete original preferences were retained in
memory and restored without an on-device data backup, including the owner's
Bouncing Vinyl selection, 30-second timeout, Disabled LED dimming, normal
brightness and transport/focus. PWM period/polarity/enable stayed unchanged.
The final reopened app reported zero xruns and was left under the normal
launcher service. Display Off remains excluded.


## 33 RPM, per-activation random pressing and LEDs Off wording — 2026-12-17

All 626 host Python tests passed. Rotation checks establish 198 degrees after
one second and a full turn after 60/33 seconds, with matching material/label
phase. Forced Deck 2 then Deck 1 choices use different atlas sources and the
correct label texture; selection is made once per session, snapshots theme/
black-vinyl state, and reselects for a new activation token even without an
observed awake frame. UI reads LEDS OFF while old saved OFF values still restore;
DISABLED stays distinct. Native build and physical deployment checks follow.


Native deployment completion: source `e769c5a` passed the full native Debian 12
ARM64 build (626 Python tests plus required native gates and retained curvature
variant). Verified installer deployed
`258288dc0ff19d5b8b0152062061ce8876d3c6da4af734dfe748f5399e167e2e`
without changing preferences, recordings or launcher metadata.

Protocol-driven physical GR-2 checks opened Settings and confirmed the visible
LEDS OFF caption in a native 1024x600 capture. Two separate 30-second idle
activations each reported a 33.0 RPM rotation from frame phase/elapsed deltas;
material and label use the same rendered angle. The copied theme/black-vinyl
state and selected deck stayed fixed within each activation, the record remained
in bounds, focus stayed unchanged and no added xruns occurred. Both random
activations selected SILVER Deck 2; this is a permitted repeat, not evidence
of alternating sides. Forced unit outcomes verified Deck 1/Deck 2 atlas and
label selection and a fresh random call per activation.

The complete original preferences were retained in memory and restored without
an on-device backup. Saver type/timeout/LED choices, brightness, transport and
focus were restored. The app remains open via the normal launcher with zero
reported xruns. These establish animation/protocol behavior, not mechanical
RPM, audio fidelity or new hand-operated acceptance. Display Off remains absent;
all saver types retain the backlight.


## USB headphone cue implementation — 2026-12-17

Source adds independent USB-host cue output, global device/source Settings,
Utility RIGHT1 cue selection, unchanged TOP5 trim and Shift+RIGHT1 recording
input preview. Shared Phones readings set cue gain; onboard/main routing stays
with the launcher. See [implementation/setup](USB_HEADPHONE_CUE.md).

Native cue checks establish unchanged main PCM when cue is enabled, exact
selected post-EQ deck stems despite zero main crossfader contribution, stereo
linkage, bounded queue fill and windowed-sinc reconstruction. Four independent
90-second simulated-clock runs at -500/+500/-1,500/+1,500 ppm settled near
640 queued frames after each 128-frame consumption, with no overflow/starvation
and normalized reconstruction RMS approximately 0.000000168. These are native
software fixtures, not real USB clock/analog measurements. Failure cases cover
absent output, partial writes, persistent EAGAIN/no-progress timeout,
disconnect/reopen and shutdown. Tests also prevent replay of stale queued audio
after producer starvation. Python checks cover discovery and stable connection
identity, missing-device persistence, global settings, discrete controls,
recording-input preservation and valid unchanged launcher volume state.

A source-built ARM64 benchmark was run on the physical GR-2, pinned to CPU 0
while the existing application continued running. Each mode measured 4,000
128-frame two-deck render blocks with synthetic audio; it opened no PCM device:

| Mode | Mean thread CPU/block | P95 | Maximum |
| --- | --- | --- | --- |
| Cue off | 0.364815 ms | 0.395666 ms | 0.500592 ms |
| Cue bus | 0.402807 ms | 0.434277 ms | 0.502593 ms |
| Cue bus plus resampling | 0.425356 ms | 0.461166 ms | 0.562889 ms |

The observed added mean compute cost was 0.060541 ms per block (about 2.27%
of one core at 48 kHz/128 frames). This finite computation test does not include
real USB scheduling, negotiated PCM conversion, sustained dual-device operation,
listening or end-to-end physical latency. It is not a streaming acceptance test.

The owner connected a Tonverk to the upper GR-2 USB-A socket. Initial physical
kernel diagnostics reported hub-port-2 enable/enumeration failures and suggested
a cable problem; no Tonverk USB audio endpoint appeared at that stage. No test
tone was sent without a positively identified separate output. A known data
cable/reconnection was requested. This is a connection blocker, not evidence
that the Tonverk driver or audio format is incompatible. The Tonverk manual's
USB AUDIO/MIDI and USB AUDIO IN → OUT EF settings are documented candidates.
Actual cue playback/isolation, knob behavior, moving-device selection,
unplug/reconnect, simultaneous USB-C input, sustained xruns and analog/physical
latency remain pending until an audio device enumerates and is tested.


Tonverk follow-up: replacing the cable established USB 1-1.2 on the owner-reported
upper socket. The existing snd-usb-audio driver autoloaded but initially exposed
only MIDI, with `bogus bTerminalLink` errors for audio interfaces 4/5. Physical
USB descriptors showed separate MIDI-control and UAC2 audio-control functions.
Rebinding only the Tonverk with UAC2 control first restored stereo playback
at 48 kHz / S24_3LE and four-channel capture. A quiet four-second synthetic
left 440 Hz, right 660 Hz, then both test completed through that PCM; the owner
confirmed hearing all three stages on Tonverk headphones. The initial unprivileged
open failed due to root-only device nodes; the existing launcher session runs
with the required access, and the successful test used that privilege.

The production selected-device workaround was then exercised on the physical
unit: rebinding MIDI control first reproduced the PCM-less failure; production
discovery identified the repair candidate; audio-control-first recovery restored
the same selected identity and playback PCM. No module installation, OS-file
write, stock remount, main PCM change or USB-C gadget rebind was performed.
This is a transient workaround; the installed driver was not replaced.
The earlier paragraph records the initial failed connection stage, not the
current compatibility state. Integrated cue performance and physical latency
still require the separate tests below.


Initial integrated run found a cue startup defect: the Tonverk hardware FIFO
consumed the primed software queue, leading to repeated cue starvation and
EPIPE/reopen. Main playback and both analog/USB-C capture streams retained zero
underruns. The run was stopped before the endurance gate; owner preferences,
recordings and launcher metadata were restored. This failed candidate is not
streaming acceptance. Cue was disabled while the fix was prepared.

The corrected priming window includes the negotiated hardware buffer before
starting cue consumption. A native regression drains hardware buffers of
288/576/1,152/2,048 frames before any producer progress, then verifies continued
bounded delivery without starvation. A subsequent explicit 15-second Tonverk
stream test on the physical GR-2 accepted 719,360 frames, with zero cue xruns,
queue resets and starvation, queue fill 682 frames and ratio 0.999914535; actual
PCM buffer/period were 576/144 frames. The existing main application kept running.
This finite standalone transport check precedes the integrated repeat below.


Accepted integrated release:
`9b92db10727bed7a2bcafa20651e54038f95630578ed22533c47c1492a79c628`.
The native Debian 12 ARM64 source build passed all 632 Python tests and required
native gates; the retained renderer variant was built explicitly. The optional
transport diagnostic also compiles with warnings treated as errors and opens
no device without an explicit PCM argument.

Physical application-feed checks passed MAIN / DECK 1 / DECK 2 selection on
Utility RIGHT1, unchanged recording inputs, global Settings output OFF/on and
source touch editing, main crossfade changes with cue retained, two simultaneous
12-second scratch gestures, independent cue/main operation during a controlled
USB-driver disconnect/reprobe and automatic Tonverk repair, and safe guide
inspection with LIVE CONTROLS OFF. The latter disconnect was a volatile sysfs
reprobe of the external device, not physical cable removal. Phones gain agreed
with the launcher's cubic ADC mapping within one count in the final run; the
monitor permits eight counts for sampling/noise. Manual knob travel/listening
acceptance is distinct. Physical Settings and guide captures were inspected
at 1024x600; new cards, status, labels and explanations fit.

The final endurance workload used two synthetic FILE decks, analog and USB-C
background capture, the Tonverk cue, and a fitted combined view. The screensaver
was disabled. Results over 180.224896 seconds (92 observation samples):

| Counter | Advance / result |
| --- | --- |
| Main accepted frames | 8,552,568 |
| Cue accepted frames | 8,551,168 |
| Analog captured frames | 8,552,556 |
| USB-C captured frames | 8,552,544 |
| Added main / cue / USB capture xruns | 0 / 0 / 0 |
| Added cue queue resets / starvation | 0 / 0 |
| Cue queued input frames | 542.264–933.369 |
| Cue resampling ratio | 0.999427381–1.001044714 |
| Cue negotiated buffer / period | 576 / 144 frames |
| Main negotiated buffer / period | 288 / 72 frames |

Observed fitted-view FPS was 29.21 mean in the preceding cue-OFF phase and
40.12 mean during the subsequent cue-ON endurance phase (minimum 37.05).
These sequential phases straddle gestures/warmup and are not an isolated FPS
A/B benchmark; no rendering improvement is attributed to cue. The finite CPU
comparison above is the separate compute-cost evidence.

Some monitoring attempts flagged repeated capture counters from application
JSON and were stopped/retried. Both input counters could repeat together while
a direct ALSA snapshot showed RUNNING capture, available data and hardware/
application pointers roughly one second ahead of the JSON counter. The final
input/output frame advances agree within a block over the complete window.
Those repeated telemetry samples do not establish a hardware USB receive stall;
those telemetry samples alone are not classified as receive failures. A later
LIVE test below separately checked the hardware pointers. The earlier, independently
documented USB receive-stall investigation remains open and was not repaired
or closed as part of cueing. Test-helper geometry/gain-sampling corrections did
not change runtime code or loosen waveform/audio gates.

The verified installer preserved preferences; recordings and launcher metadata
hashes remained unchanged. After test profiles, original playlists, settings,
transport, view/camera and last-setting shortcut were restored. Tonverk remains
selected with MAIN as the new cue choice. The original 30-second screensaver
setting was restored after the checks. No stock OS filesystems were made writable.
Delivered analog isolation, end-to-end headphone latency, manual knob operation,
actual cable removal and the lower USB socket still require their own evidence.


### Subsequent LIVE USB source check and receiver blocker

The owner enabled a host USB stream, so a separate LIVE source check followed
the FILE/background-capture endurance run. Deck 2 was temporarily set to USB
LIVE at normal pitch/RPM and reduced playback trim, Phones to DECK 2, and main
to Deck 1 (mix 0). The screensaver was disabled. The initial direct capture
pointer check stopped advancing. A positive control then used an explicit
continuous eight-channel 48 kHz float CoreAudio producer targeting the GR-2;
its callbacks and frame counter continued advancing.

A 45-second observation with that producer found 44 consecutive non-advancing
hardware/application-pointer intervals, zero source RMS/peak over 192,000
native diagnostic frames, and no USB capture progress. A controlled volatile
USB-C gadget reconnect completed successfully, followed by a fresh CoreAudio
producer and another 45-second LIVE check. That repeat again had zero capture
hardware/application-frame advance and zero LIVE source RMS/peak. The main
mix remained 0 (Deck 1), while cue accepted 2,090,880 frames and main/cue added
zero xruns. This is a confirmed receive freeze, unlike the repeated application
telemetry samples in the preceding endurance run. Zero xruns and RUNNING state
alone are not proof that capture is delivering data.

The symptoms match the previously documented USB receive problem; no new exact
root cause or installed-driver source provenance is claimed. The transient
reconnect did not fix it. No kernel module was replaced, no per-app driver
switch was introduced, and no stock OS file/remount was used. LIVE USB-C input
therefore remains blocked in this state even though USB-A cue output is healthy.
The successful three-minute FILE/background-capture window is retained as its
own finite result, not generalized into reliable LIVE USB acceptance.

Original preferences, playlists, view, transport, 30-second screensaver setting
and recordings were restored after both LIVE checks. The new Tonverk output
selection remains MAIN. Temporary native audio/transition diagnostics were
removed after computing scalar RMS/peak results; no personal audio or file
names are included in source or this report. Source build and cue-output gates
pass; receiver reliability, physical headphone latency and manual acceptance
remain open.


## USB headphone cue latency profiles — 2026-12-17

The owner reported main/USB phones misalignment with both LIVE USB and FILE.
The existing output paths explain source-independent lag: cue adds its own
software reserve, PCM/USB buffering and 64-frame peak-protection lookahead.
Main retains its existing 6 ms buffer. No stock OS/module/boot write or remount
was used, and this task does not change or diagnose the separate USB-C receiver.

Added saved global USB PHONES BUFFER: FAST defaults to a 384-frame (8 ms)
reserve, 4 ms PCM request and 64-frame writes. ROBUST retains 768 frames (16 ms),
12 ms and 128-frame writes. The cue thread requests FIFO priority 8 below
main/capture; failure is reported and GR2_AUDIO_REALTIME=0 is respected.
Queue-error smoothing separates producer/USB block phasing from clock drift.
Hardware startup primes with bounded silence before consuming fresh cue audio,
rather than assuming the reported PCM size covers all USB staging. Device and
profile changes reopen cue alone. Main PCM, capture, shared volume ownership
and routing stay intact. The Audio footer/help, guide and user documentation
warn that USB phones can lag main in LIVE and FILE and are not sample-synchronized.

The native Debian 12 ARM64 retained-renderer build passed 633 Python tests and
all required native gates. Cue tests exercise both profiles at +/-500 and
+/-1,500 ppm for 90 simulated seconds each, stereo/reconstruction, unchanged
main PCM, overflow/starvation, missing devices, partial writes, prolonged
EAGAIN, disconnect/reopen and shutdown. A finite independently timed fake PCM
with 192/576/1,536 frames of staging but a reported 192-frame buffer verifies
that startup does not drain the software reserve. Settings/help/guide checks
cover global persistence, invalid/default profiles, discrete selection and fit.

Physical Tonverk tests used the upper USB-A connection and synthetic audio.
The initial 256-frame-reserve experiment repeatedly starved and was rejected.
The revised 384-frame/silence-prime path passed a 15-second standalone stream
with zero xruns, starvation or resets (192/48-frame negotiated buffer/period).
A separate 45-second ROBUST stream passed with zero errors (576/144 frames).
These finite stream tests do not establish end-to-end analog latency.

Integrated physical comparison used two synthetic FILE decks, active analog/
USB-C reader ownership, normal rendering with screensaver OFF, and DECK 1 cue.
Each profile ran for 90 seconds with 90 consistent telemetry samples. Both
reported zero main/cue xruns, cue starvation or overflow resets; real-time cue
scheduling succeeded. USB-C reader ownership is not proof of fresh USB input.

| Profile | PCM buffer / period | Cue queue, min / mean / max | ALSA cue delay | Estimated extra cue delay, min / mean / max |
| --- | --- | --- | --- | --- |
| ROBUST | 576 / 144 frames | 559.7 / 700.7 / 842.7 frames | 1,024–1,152 frames | 28.7 / 32.8 / 36.3 ms |
| FAST | 192 / 48 frames | 265.5 / 355.3 / 470.5 frames | 352–384 frames | 8.5 / 10.6 / 13.0 ms |

The estimate is `(cue queued + reported cue PCM delay + 64-frame cue guard -
reported main PCM delay) / 48`, for 48 kHz audio. Driver telemetry is sampled,
not a simultaneous loopback measurement; pending writes, processing phase and
the interface's unreported internal conversion/processing add uncertainty.
The roughly 22 ms reduction supports reduced software/USB buffering, not a
claim of measured headphone-to-main analog alignment. Independent clocks remain
unsynchronized. No automatic main delay was introduced.

ROBUST/main counters advanced 4,294,400 / 4,295,680 frames between sampled
endpoints; FAST/main advanced 4,320,064 / 4,320,640. Sample endpoints follow
application telemetry publication, so they do not have exact 90-second phase.
Rendering remained active; this was not a controlled renderer benchmark.

Touch and both directions of injected Operator rotation selected FAST/ROBUST
through the production Settings router; these were protocol-driven checks,
not owner-operated knob acceptance. Fifteen seconds of simultaneous injected
scratching held both decks, released independently and added no main/cue xruns,
starvation or resets. The test release was
`741724ee6dff517cf4cc75187f054c099f50d3ab939160ec6179f75f90949edb`.
Original preference bytes were held only in RAM and restored after testing;
recording hashes and launcher metadata remained unchanged. Deck 1 returned to
LIVE USB, Deck 2 to its original FILE mode, phones to DECK 1, original transport/
view/focus, and the saved 30-second screensaver timeout. FAST remains the new
default. The physical screen capture confirmed the ninth Audio card and the
persistent warning fit the panel. It also exposed a wrapped USB-name/hint
collision; the final UI suppresses the redundant hint on compact multiline
cards while retaining the complete device label and help access.

Final UI release
`77af3e6aadf07551dcda7d1f1c777471d9fd1aba74ff301add7383e62e5606cd`
passed the complete 633-test Python/native build gates again, verified bundle
installation and reopening. Its native audio library and session/control/
routing Python files are byte-identical to the integrated-test release above;
only the compact-card hint drawing changed in runtime code. A final physical
screen capture confirmed the device name no longer overlaps its hint, all
nine cards fit and the warning remains visible. More than 15 seconds of final
main/cue progress added zero xruns, starvation or resets. Installer preference
bytes, recording hashes and launcher metadata checks passed. Original LIVE USB/
FILE modes, DECK 1 cue, transport/view/focus and 30-second saver were retained.
No analog loopback or new owner-operated listening/knob acceptance is claimed.


## LIVE USB receive recovery follow-up — 2026-12-17

On installed release
`77af3e6aadf07551dcda7d1f1c777471d9fd1aba74ff301add7383e62e5606cd`,
Deck 1 selected LIVE USB while native capture reported zero frames and direct
ALSA snapshots had RUNNING/hw_ptr=appl_ptr=0. Main/cue output continued with
zero xruns. The current launcher had no recovery worker; normal startup
integration remained present. Starting the existing version-checked helper
enabled its recovery mask but did not restore frames during a known positive
Mac CoreAudio test producer. This observation limits the helper-only remedy.

One controlled volatile USB-C gadget reconnect with the helper active restored
the existing Cutglass capture worker, with one recovery and zero capture xruns.
Seven two-second sample intervals advanced frames 90,528 -> 764,688 with input
waiting false, zero reported data age, and zero main/cue xruns. Mac default
output/system-output selections were preserved by UID. Two further host
producer stop/start trials added 144,768 and 144,816 frames over three-second
snapshots without another capture recovery or main/cue xrun. No app restart,
recording clear, saved preference overwrite, source/transport/fader command,
OS/driver write or gadget-descriptor change was used. Test tones were stopped
and no captured audio was exported. Idle host input then correctly waited for
another producer. The live-session helper remains active until launcher exit;
normal startup integration remains installed. This is finite receiver recovery
and does not establish continuous endurance or audible artifact-free reception.


## Periodic LIVE playback fade — 2026-12-17

The owner reported intermittent fading and apparent long-phrase repetition
on both main and USB headphones. Physical state: Deck 1 LIVE USB, 33⅓ RPM,
pitch +0.0009487126685471292 (+0.094871%), MAIN headphone cue and main crossfade
at Deck 1. USB capture advanced continuously, waiting false, with zero main/
cue xruns. A 45-second status observation showed playback lag repeatedly
shrinking to roughly 1–3 ms, then returning to roughly 20–22 ms at the native
LIVE boundary. Playback never sought backwards in those samples. This matches
the source's existing future-boundary fade/wait, not a capture stop.

A four-second/192,000-frame native diagnostic confirmed strong raw source
through the fade: consecutive half-second raw RMS values stayed 0.286–0.356
full scale, while output RMS fell from 0.0796 to 0.00000637. Playback gain
minimum was zero, maximum 0.896914, with 95.1927% of frames below 0.5. Every
source position advanced, with no backwards or stationary frames; maximum
step was 1.00094871223. Source inspection confirms the retained boundary
applies a 512-frame fade with reconstruction support and waits for 1,024 frames
of renewed headroom after catching the live frontier. A slight positive pitch
continually consumes that reserve. PHONO protection, source gain and other
processing were left enabled as selected by the owner.

ENV reset pitch to exactly zero; Shift+Play returned to fresh LIVE without
changing the motor/source/mix. A 44.61-second observation then advanced USB/
main by 2,169,936 / 2,169,944 frames, with no input waiting, no backwards heads,
zero pitch throughout and zero main/cue xruns. Lag stayed 19.6756–22.6756 ms.
The following 192,000-frame diagnostic had gain min=max=1, zero stationary/
backwards positions, raw RMS 0.467086 and output RMS 0.404757. These are native
application measurements on the physical GR-2, not analog loopback/listening
certification. No runtime/stock OS/module files were changed, no app restarted,
no recording exported and no source-player configuration was edited. Temporary
current-task diagnostic PCM was analyzed on-device and removed; only numeric
summaries are retained outside source.

A further 30.1-second status observation retained zero pitch, continuous input,
18.68–22.68 ms lag, no backwards heads and zero main/cue xruns.

This confirms the measured fade's cause and remedy. It does not establish
that the owner's longer repeated musical phrase was produced by Cutglass or
that it has stopped. That observation remains separate and awaiting listening
confirmation/further evidence. No repeated-phrase claim is inferred from the
short native diagnostic or from source-player repeat preferences.


## LIVE edge protection — 2026-12-17

The owner approved an automatic guard after +0.094871% LIVE playback repeatedly
caught the recording front. Added per-deck INPUT / LIVE EDGE PROTECTION, default
ON. It preserves requested pitch/RPM and limits only free-running LIVE record
speed near the capture front. A filtered 1,024-frame reserve follows the live-
monitor clock; 50 ms observation, 200 ms return, 2 ms ceiling smoothing and a
separate release threshold suppress capture-block phasing and chatter. A lower
request releases the guard only after actual velocity has also slowed, keeping
platter inertia from immediately driving the record back into unavailable audio.
The platter model still follows the request; this is a separately documented
application availability policy, not physical turntable certification.

FILE, held record/platter gestures, reverse and stopped transport retain their
original paths. Successive captures separated by rendering and a capture
within 40 ms are required. Missing input and unavailable deliberate gestures
retain the existing finite-boundary fades; the guard never rewinds the source,
replays a phrase or manufactures input. OFF restores the old behavior. Top
SPEED feedback shows LIVE LIMIT and requested/actual speed, with percentages
relative to 33⅓ RPM; the visible deck badge, INPUT page and illustrated guide
also report the limit. Feedback survives hidden lower bars. Touch pitch snaps
within ±0.10% of zero; encoder neutral crossing lands exactly while Shift fine
steps remain available inside that touch-only detent.

The new standalone native gate tests 40-second clock cases at -500/+1,500 ppm
and 128/240/480-frame capture publication, including 1.000949x, 1.1x and 1.485x
requests. Settled minimum reserve was about 959/903/783 frames respectively;
maximum settled per-frame rate step was 0.00000634, and gentle engagement's
maximum was 0.000068825. Real renderer fixtures at 1.000949x and 1.1x retained
unity digital/PHONO boundary gain for the 40-second runs. Bypass reproduced
zero boundary gain. Requested rates remained unchanged; held/reverse/bypass
exclusions and bit-identical FILE output with the guard ON/OFF passed. The
build includes this gate. Python checks cover per-deck defaults/restore/scope,
neutral/fine adjustment and bounded read-only requested/actual feedback.


The complete native Debian 12 ARM64 retained-renderer build passed all 636
Python tests and required native gates. Verified and installed release
`6a22fd56952358297d27a66233045909999a6108ce31433eab5187902a154809`.
The physical test used the real GR-2, its existing USB-C input and Tonverk USB-A
cue, plus a -60 dBFS Mac pilot to keep USB streaming across source-player pauses.
The pilot stopped after testing. No USB reset, driver/stock OS changes or
remount was used. Saved recordings and launcher metadata hashes were unchanged;
installer preference bytes matched, and temporary preferences were restored
from RAM after the checks. No operational user-data backup was created.

| Physical steady window | Requested speed | Samples | Main / USB capture / cue frame progress | Reported lag |
| --- | --- | --- | --- | --- |
| Small positive pitch, 60-second loop | 1.0009487x | 60 | 2,919,720 / 2,919,744 / 2,919,296 | 19.65–23.08 ms |
| +8% at 33⅓ RPM, 25-second loop | 1.08x | 25 | 1,213,568 / 1,213,536 / 1,214,096 | 19.69–23.08 ms |
| +8% at 45 RPM, 25-second loop | 1.458x | 25 | 1,259,904 / 1,259,904 / 1,260,032 | 21.08–22.82 ms |

Endpoint frame counts follow the application's telemetry publication and the
final fresh-status wait; they are not exact sample-phase wall-clock boundaries.
All windows had input waiting false, protection engaged throughout, and no
added main/cue xruns or cue starvation/queue resets. Actual sampled speed stayed
near 1x while the requested pitch/RPM values remained unchanged. Renderer FPS
minimums were 34.90 / 41.62 / 51.40 in these windows; this is not a matched
renderer benchmark or a claim that the guard caused their difference.

Seven four-second native diagnostic clips (192,000 frames each) were analyzed
on-device and immediately removed; only numeric summaries were retained:

| Physical diagnostic | Boundary gain min/max | Stationary / backwards source-position steps |
| --- | --- | --- |
| Small positive pitch, protected | 1 / 1 | 0 / 0 |
| +8% at 33⅓ RPM, protected | 1 / 1 | 0 / 0 |
| +8% at 45 RPM, protected | 1 / 1 | 0 / 0 |
| Protection OFF at 1.458x | 0 / 1 | 59,976 / 0 |
| Re-enabled without seeking | 1 / 1 | 0 / 0 |
| Recorded-history catch-up | 1 / 1 | 0 / 0 |
| After simultaneous scratch/release | 1 / 1 | 0 / 0 |

OFF reproduced the old fade, with 138,886 frames below 0.99 gain. ON recovered
without a seek. The protected 45 RPM clip had actual rate 0.999187–1.000838x
and maximum per-frame rate step 0.000002265; this is application reconstruction
telemetry, not an analog pitch/wow measurement. Native boundary gain is separate
from the owner's retained HF/peak protection. After scratching left recorded
headroom, actual playback ran at the requested 1.08x again. A separate negative-
then-positive pitch sequence also demonstrated full speed in history and
protection re-engagement at the front. No source rewind or manufactured phrase
was used to fill the frontier.

Production Settings touch toggled ON/OFF. Twelve seconds of simultaneous
injected scratches held both decks with protection inactive during the holds;
release regained valid full-gain playback. A pitch-rail touch at the former
+0.094871% accidental offset snapped to zero, then Shift+TOP1 produced +0.04%,
confirming fine steps remain available. The FILE peer stayed ungoverned. These
were protocol-driven checks on the physical instrument, not owner-operated
feel or contact-alignment acceptance. Physical screenshots confirmed the
persistent top requested/actual readout and INPUT switch/status fit the display.

Final reopening restored USB/analog capture choices, LIVE/FILE modes, both saved
zero pitch values, original motor/view/focus and MAIN cue, plus the 30-second
screensaver timeout; protection defaults ON on both decks. No audible
artifact-free, analog end-to-end, manual-control-feel or indefinite-endurance
acceptance is inferred. This implements the approved LIVE-front protection;
it does not diagnose independent source-player musical-phrase repetition.


## Startup delay profile — 2026-12-17

Physical GR-2, installed retained-renderer release
`6a22fd56952358297d27a66233045909999a6108ce31433eab5187902a154809`.
A temporary application-storage Python wrapper timed initialization functions
and removed its timing wrappers immediately after audio start. No stock OS,
driver, application source or rendering behavior was changed.

| Observation | Seconds |
| --- | ---: |
| Instrumented launch to first fresh status | 27.22 |
| Instrumented process to audio started | 25.80 |
| Artwork construction, all three record sizes | 24.94 |
| Pressings preparation, included in artwork | 12.56 |
| Curvature preparation, included in pressings | 10.47 |
| Label generation, included in artwork | 7.39 |
| Control assembly, included in artwork | 3.08 |
| All texture uploads, included in callers | 0.48 |
| Display initialization | 0.31 |
| Session initialization, including audio allocation | 0.21 |
| Audio allocation alone | 0.19 |
| Normal reopening to first fresh status | 28.43 |

Timings overlap where functions call one another; do not sum nested rows.
Both file decks were READY at the first fresh status on both launches. These
are two finite warm reopening observations, not cold-boot statistics or a
before/after release benchmark. Graphics initialization prepares all themes,
record sizes, labels and retained lighting/curvature profiles before audio
starts. Comparing the startup sequence before/after the LIVE protection commit
shows no change to that preparation path; the test does not establish when the
owner first experienced the delay.

The controller restored and byte-verified the normal launch entry, then
reopened the normal application. Original transport/view/focus were restored,
saved recording hashes remained unchanged and the saver was inactive at first
status. No runtime optimization was implemented or claimed. A prospective
build-time graphics cache must preserve exact renderer output and be validated
separately before deployment.


## Build-time startup graphics — 2026-12-17

Installed physical GR-2 release
`176373d4c3f8b4e293846e00c32b333b1973bedbec9022f5cbb6b272e10f347f`.
The source-built audio engine binary is byte-identical to the preceding
installed release. No stock OS/driver, saved control mappings, audio routing,
rendering math or approved source artwork was changed.

The native source builder generates 26 complete chassis/control assemblies,
36 finished labels and the retained renderer's exact float height/normal arrays.
The 63 caches plus their manifest occupy 86,079,331 bytes before outer bundle
compression. Startup checks byte order, exact lengths, bounded decompression
and SHA256 before upload/native import. Native control/lighting registration
remains active before audio starts; no preparation is moved into playback.
Normal builds without the retained-curvature variant generate the 62 pixel
caches. Generated files remain absent from source commits/exports.

Validation:

- Full native Debian 12 ARM64 `bash build.sh --curvature-review` passed all
  required native/application gates and all 641 unit tests. New unit coverage
  checks source fallback, cache use without invoking generators, bounded
  decoding, corruption/truncation/trailing bytes, missing entries and required
  bundle payloads. Native checks clear/import the normal arrays, require exact
  bytes and reject invalid sizes/null pointers before the existing 2,160 cases.
- Build-time parity compares uncached/cached initialization in separate processes:
  all 82 complete uploaded textures, dimensions/sampling flags and 1,440 native
  record/control draw cases match byte for byte. Coverage includes all themes,
  both decks, all three record sizes, black/color variants, both qualities,
  stopped/forward/reverse angles and held-control states. An independent check
  against the preceding installed-source renderer also matched. A final check
  confirms this retained-renderer test is independent of the optional review
  environment override; it does not claim acceptance of that separate overlay.
- Physical first fresh status: 8.302, 7.700 and 7.888 seconds. Both file decks
  were READY each time; file/cue readiness was reached at 8.342, 7.775 and 7.923
  seconds. Compare the earlier normal reopening's 28.431 seconds: approximately
  72% less waiting. These are finite warm reopen measurements, not cold-boot
  statistics or an analog latency measurement.
- Fresh-process resident memory was 347,040 / 348,820 / 354,200 KiB; process
  high-water marks were 446,800 / 445,372 / 448,448 KiB at first status. This is
  finite startup telemetry, not full-capacity history acceptance on every RAM
  configuration. Large decoded normal buffers are released after native import;
  persistent normal/texture allocations retain the previous renderer sizes.
- During a 30-second physical run with the saver OFF, main advanced 1,464,704
  frames and Tonverk USB cue advanced 1,464,832 frames, with zero added main/cue
  xruns, drops or starvation. This is continuity telemetry, not an analog
  fidelity or indefinite-endurance claim. A physical screenshot was inspected.
- The installer preserved preferences byte for byte before testing. Original
  preferences/transport/view/focus and the 30-second saver were restored and
  reopening verified. Saved recording and launcher-entry hashes were unchanged.

The remaining startup includes neutral platter/atlas preparation, uploads,
necessary native registration and file/session initialization. No new visual
redesign or screensaver art/speed was included in this release; the five design
options and faster-bounce animation await the owner's choice before integration.


## Early loading and three-record saver — 2026-12-17

Validated installed release
`4ec31e66970bbb38a3f09a9a527af3d6944d052f2680adff365f70d7c8896e16`.
The original audio engine binary and routing/control code remain byte-identical.
The early bootstrap reuses the normal SDL display and reports completed setup
milestones. No stock OS/boot/driver modification, synthetic delay, time-driven
progress fill or background animation worker was added.

All 643 unit tests and required native/application gates passed in the native
Debian 12 ARM64 retained-renderer build. New checks cover monotonic work-driven
progress, throttled presentation, completion without post-startup loading draws,
text/rectangle bounds, selection lifetime independent of deck settings, 3x bounce
speed/continuity, and bounded independent light drift. The help-layout check
caught an overlong hint; it was shortened and the complete suite rerun to pass.
Existing uncached/cached renderer checks still match 82 complete textures and
1,440 native draw cases byte for byte.

Normal physical bootstrap timings: first frame 0.4217 / 0.3597 seconds, ready
8.0115 / 7.4452 seconds; launcher selection to first fresh status 9.7977 / 8.3939
seconds. Both file decks were READY at first status. The frame timings are from
bootstrap entry, not launcher selection. These are finite warm reopens, not
cold-boot or complete system-boot statistics. The pixel screen was captured and
inspected on the instrument. A separate capture-instrumented reopen is excluded
from normal timing comparisons.

Image-generation produced neutral diffuse art based on the chosen small-label
records. Only cream, silver and ivory/navy are extracted from the source board;
the rejected lower two designs are excluded from the runtime atlas. The atlas
and separate reflection field occupy 4 MiB total, uploaded before audio starts.
Physical screenshots of each selected design at 0 / 198 degrees confirmed a
whole circular record, small rotating label, and mostly stationary reflection.
The gallery used a controlled diagnostic in the actual application display;
it is distinct from normal idle activation and owner-operated acceptance.

The normal physical 30-second test timeout triggered the actual saver. Seven
status observations over approximately 13 seconds retained design 1, 33 RPM,
and the exact 66 / 42 px/s reflected paths within the 800x376 travel bounds,
including edge reversals. Main advanced 731,648 frames during the initial
15-second awake check and 2,085,304 during the saver wait/observation, with zero
added xruns. Wake consumed the Shift gesture without changing deck playing,
source, mode, view or focus. The external USB output was disconnected for this
initial test and is not claimed validated by it.

After the owner reconnected Tonverk, automatic cue reconnection reached ACTIVE.
Two further 15-second windows passed: saver main/cue frame advances 769,424 /
769,296; awake advances 779,008 / 777,728. Both windows added zero main/cue xruns,
starvation or drops. Saved timeout and cue source remained unchanged. This is
finite stream telemetry, not analog fidelity, lighting calibration or indefinite
endurance acceptance.

The temporary capture entry was removed and the normal entry byte-verified.
Original preference bytes were restored before normal reopening, including the
owner's then-current 60-second timeout and BOUNCING VINYL type. Saved recording
and launcher-entry hashes were unchanged. Native first-frame layout, per-style
rendering and protocol-driven activation/wake checks do not substitute for
broader owner-operated aesthetic/feel acceptance.


## Careware source policy integration — 2026-12-17

The owner-approved draft was integrated for newly marked original material
controlled by sdkboi. The full approved text is retained under LICENSES/ and the
root LICENSE points to the exact component boundaries in LICENSING.md and
licensing.json. The transition records the preceding source revision; earlier
MIT/GPL/other permissions remain valid. No restriction is claimed on separately
licensed components or on prior copies where commercial use/distribution was
already permitted. The policy is described as source-available, not OSI-defined
open source. Paid creative output is expressly allowed.

The source checker verified 309 explicitly covered source/art/document files,
byte-identical external MIT renderer/encoder modules, retained GPL markers on
independent builder/install programs, and unchanged full third-party license
texts. Native coefficient generators' --check modes reproduced the newly marked
headers. Three licensing unit tests exercise component relabeling, missing scope,
prior-grant guards, changed license texts and missing runtime payload rejection;
all pass, along with all ten bundle tests. Runtime packaging now copies the
boundary documents and complete licenses; source exports run the source check.
These source/package checks are not independent legal clearance. The installed
UI release predates this policy integration; its prior terms are not rewritten.
A subsequent complete build/deployment must be recorded before claiming its
runtime manifest contains the new documents. No public release was performed.

## TECHNO complete vinyl and BPM integration — 2026-12-17

Source implementation adds TECHNO alongside the retained eighteen schemes.
Image-generated graphite housing is shared between decks. Deck 1 uses the
complete cream saver record and Deck 2 the ivory/navy record, with their original
labels/grooves and a separate slow-drifting reflection. No rotating painted
highlight or replacement pressing is substituted. Label-marker radius scales
with the photographic record at 7/10/12 inches. Both quality modes use the full
512-pixel photo path; retained material/curvature slots stay unchanged.

The initial 659 unit checks pass; all 661 pass after the final sampler/cache
refinement. Cached and uncached rendering agree over 86 texture
uploads and 1,448 native draw cases; the retained curvature check covers 2,160
cases. Native paired frames were inspected for all record sizes, both qualities
and released/held controls. Lamp checks cover 912 assembly/phase/pixel cases
across all 38 profiles, including amber color and old red values. New housing /
control texture allocation is 2,863,616 bytes, reusing the 4-MiB saver atlas.
These layout and numerical checks do not establish physical timing or touch.

After the owner reconnected Tonverk, a 20-second physical baseline on the
preceding installed build advanced main by 973,960 frames, cue by 973,552 and
USB capture by 974,016, with zero added main/cue xruns, cue drops or starvation.
This finite counter check does not measure analog alignment or audible quality.

The complete source build passed and reference integration release
`c1d9af3b0e06d9b5b8f6bd421a9f6b5066b7772894f92ed81d5033e559fb8935`
was installed on the real instrument. Protocol-driven FWD/REV holds, independent
pitch touch/return to zero on both decks, the Settings quality toggle and actual
framebuffer captures pass. The 128/140-BPM generated FILE fixtures returned
127.913426 / 139.910626 BPM with zero spread during the measured window.
Main advanced 1,025,920 frames, cue 1,025,552 and USB capture 1,025,856 with
zero added stream xruns, cue drops or starvation.

A separate real USB source generated quiet 128-BPM percussion, changed to 140,
then went silent. The 24 / 26 / 44-second phases acquired 128.017416 BPM with
zero established-value spread, accepted the sustained change at 139.876038 BPM,
and held through weak evidence before expiring to unknown. USB capture remained
fresh throughout. Main / capture / cue advanced 4,628,040 / 4,628,016 / 4,627,136
frames with zero added xruns, cue drops or starvation. The second deck inherited
the source tempo independently of transport. Mac playback and original device
preferences/transport/view were restored. This is finite known-pattern evidence;
it does not guarantee every musical genre or resolve half/double ambiguity.

Both quality modes were exercised with two decks and detailed monitors. FULL
measured 31.19 FPS (p95 48.07 ms), PERFORMANCE 33.51 FPS (p95 44.18 ms) in these
finite windows. PERFORMANCE's separate 15-second run advanced main / capture /
cue 729,176 / 729,216 / 728,960 frames with zero added stream xruns, cue drops
or starvation. These workloads did not reach 60 FPS; source art is identical
between quality modes and finer FULL scopes add cost. Counters do not establish
analog alignment, audible fidelity or manual touch feel.

New-release first loading frames were 0.333–0.363 seconds after bootstrap entry;
ready was 7.50–8.31 seconds across these runs. SIGUSR1 captures and SIGUSR2
synthetic-output diagnostics were observed only below `data/work/runtime/`.
Saved WAVs, launcher entry and original preferences were preserved/restored.
The packaged license boundary files and careware text were checked on-device.

Final release `8ac9b00e0a225d28abaf0b6ab9304250bab7e2df32b661f102aec1a55381640c`
passed the complete native source build and all 661 unit checks. It excludes
Python bytecode/cache directories from packaging and disables bytecode writes
at bootstrap. On-device 8BIT → TECHNO Settings switching, smooth sampler
restoration, both-deck pad/pitch controls and both quality modes pass. No runtime
Python caches were created, including after a normal reopening. Native audio,
session and source-tempo modules were hash-identical to the preceding live-USB
test release. A final measured window advanced main / capture / cue by
1,021,824 / 1,021,824 / 1,023,088 frames, with zero added stream xruns, cue drops
or starvation. FILE BPM values/spread were unchanged. Bootstrap first-frame
measurements were 0.376 / 0.374 seconds and ready 8.098 / 7.938 seconds; launcher
selection to fresh status was 9.021 / 9.327 seconds. Settings, transport and saved
recordings were restored/preserved. The work directories were cleared afterward,
preserving installed releases and all ten saved WAVs by hash. Manual aesthetic /
touch acceptance, analog end-to-end delay, broad musical and endurance testing
remain separate. No stock OS or driver modifications were made.


## Multi-band source tempo rework — 2026-12-18

The owner reports inaccurate BPM for USB LIVE, analog LIVE and files. Earlier
click-pattern and stability checks did not establish musical accuracy. The new
native detector keeps separate stereo bass/mid/treble transient envelopes,
uses up to 16 seconds, scores fractional harmonic periods and checks a supported
beat grid before refining beat spacing across the window. Band votes and FILE
region consensus supplement the existing temporal lock. Details and method
references are in [TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md).

The native Debian 12 ARM64 source build with retained curvature passes all 668
unit checks and all required native gates, including the actual capture/output
beat pipeline and decoded-file/session checks. New tests cover 40–239 BPM,
fractional clocks, dominant offbeats, missing kicks, anti-phase stereo, sustained
harmony, tone rejection, invalid features, native/reference parity, loop tiling,
bounded eight-second decoder reads and 16–32-second file-tail coverage. Host
AddressSanitizer/UndefinedBehaviorSanitizer checks pass for 84 generated rhythm
cases and feature lengths 399 through 2048. These are software checks.

A separate run on the physical GR-2 analyzes 72 generated PCM cases (18 tempos
across four percussion/pad arrangements). All 72 are within 0.6 BPM, versus
34/72 for the previously installed detector on the same fixtures using its
eight-second limit. Maximum new error is 0.156879 BPM. Complete 16-second PCM
analysis, including feature extraction, costs mean 41.857 ms / maximum 42.068 ms
of CPU time in this finite standalone run. This does not measure continuous
worker cost, end-to-end latency or a representative music-corpus error rate.

The source-built application reports FILE estimates 123.450220 and 90.092499 BPM
for generated 123.45-BPM loud-offbeat/pad and 90-BPM missing-kick/pad tracks.
Twelve-second samples on both decks have zero measured spread, with main and
analog capture counters advancing and zero added xruns. USB LIVE initially locks
123.462565 BPM, then follows a sustained change to 160.006180 BPM; established
samples in both phases have zero spread. These are protocol-driven checks on
the physical instrument, not manual listening acceptance.

The first integration harness is **not an all-checks pass**: USB receive stops
advancing during the final all-zero-input phase while host callbacks, main
output and analog capture continue. Tempo expires correctly, but the harness's
receive-progress assertion fails. A subsequent run repeats FILE success but
receives no USB frames, so its LIVE assertion fails. Both runs restore the saved
preferences. This resembles the already documented receive-freeze symptom;
zero xruns alone is not evidence of healthy capture. No root cause or remedy
is inferred from changing the end-phase stimulus.

A follow-up uses the existing supported live-session receive-recovery helper
and a volatile rebind of the unchanged USB gadget. Stock OS, modules, boot files
and descriptors remain untouched. Host default output selections are preserved.
The follow-up passes its complete LIVE harness: 28 seconds at 123.45 BPM,
32 seconds after the sustained change to 160 BPM, and 43 seconds of steady
low-level 1 kHz input. Established readings are 123.458163 / 159.953064 BPM,
with zero measured spread in both established samples. The non-rhythmic phase
expires to unknown while 2,042,640 fresh USB frames arrive across its sampled
window. Across the measured LIVE sequence, main advances 5,052,856 frames and
analog/USB each advance 5,052,816, with zero added xruns on all three. Both decks
render/play during the check. Ten saved WAV hashes plus two launcher metadata
hashes match before/after; original preferences and transport/view are restored,
and Cutglass remains open through the launcher. Task staging, generated audio
and diagnostics are removed after scalar evidence collection. The existing
receive helper remains tied to this launcher's lifetime. This finite pass does
not resolve the underlying receiver issue or establish endurance.

The initially tested runtime is
`5e47ba683a824ca6165dc3ad5ed1f157f28f01115b91710e0944966f2fcfaf0e`.
Final installed runtime is
`d847d27786120f144fd9381bf5c7e9a0cd152bc9fdf3950a993f2518bc96014c`:
manifest comparison finds only `build-provenance.json` changed, adding checksums
for the new test sources; every executable, Python module and visual asset is
byte-identical. Both bundles pass installer verification. This metadata-only
repack does not substitute a binary-repackaging workflow for the source build.

Known limits: generated fixtures are not representative annotated music;
known-tempo analog accuracy has not been measured. Analog capture operation is
checked concurrently. Bass weighting is a musical heuristic, confidence is not
a probability, and octave/metre ambiguity and variable tempo remain possible.
Further acceptance needs the owner's problem tracks and a diverse annotated
corpus, with exact and octave-tolerant accuracy reported separately.


## Selected-deck Tap Tempo and BPM readability — 2026-12-18

Implemented a source-scoped manual counter and explicit AUTO/TAP ownership,
separately per deck. The selected-deck BPM field uses opaque dark backing and
21-pixel-high white numerals, independently of waveform opacity and monitor
layout. Its popup has 42-pixel-high draft numerals, an automatic comparison,
large touch-down tap target and explicit Use/Auto/Restart/Close actions. The
first interval supplies a preview; three consistent intervals enable Apply.
No tap changes playback speed. Source/FILE-track changes invalidate manual
state; nominal pitch/RPM scales an applied value. This state is not serialized.

The native Debian 12 ARM64 source build passes all required native gates. After
final UI ownership refinements, the complete 688-unit suite passes again; all
native C/header source hashes remain unchanged from that build. The final
runtime's native audio/graphics library is byte-identical to the preceding
installed source-BPM release. Packaging validates the new module pair and
updated original-source license coverage; external component grants remain
unchanged. This remains a source build, with Python UI changes copied from the
checked source and a complete source-lock provenance record.

New checks cover two-/four-tap state, fractional BPM, bounce and missed beats,
bounded history, rough timing rejection, source/track reset, independent manual
values, nominal-speed scaling, source-preview cancellation, pending UI/open/
Apply cancellation, old record contacts, Operator press-time Shift, aborted
recovery chords, reset behavior, non-persistence, guide inspection and every
palette/monitor layout's bounds. A first full-suite run caught a tooltip longer
than the existing help card; the final help text passes that same fit check.

Installed runtime:
`c9c648c54c256137d2d66f47ed62824f52417f1236b2a37b410451ff9ff766e3`.
The verified installer preserves preferences and launcher metadata. Two
synthetic 128/140-BPM FILE fixtures support fourteen finite protocol-driven
checks on the physical GR-2:

- Two taps preview approximately 120 BPM while the active value stays AUTO.
  Four consistent taps enable Apply; the measured applied value is
  119.996165 BPM. The other deck remains on its independent reading.
- Turning TOP2 to 45 RPM scales the manual value by exactly 1.35; returning
  to 33.33 restores it. A native capture shows the large manual field still
  visible when waveform opacity is zero. Another fresh native capture shows
  ACTIVE AUTO 128.0 alongside the 120.0 draft and its four-tap Ready state.
- One previously held record contact and four new popup contacts coexist.
  Releasing one popup contact leaves the other four contacts, including the
  record hold, active. Subsequent independent cancellation/release clears them.
  Play toggles while the popup remains open.
- Close discards a different draft and preserves the prior manual reading.
  Both decks can retain different manual values; Use Auto clears only its owner.
  Loading the other actual FILE track clears only that deck's override.
  Deck navigation closes/discards the previous owner's draft.
- Operator push supplies taps; Shift captured at its press closes on release
  even after Shift is released first. Preset closes without cue navigation.
  An invalid feed message exercises the existing reset path with Apply held:
  the popup/capture cancels and the subsequent old release cannot commit.
  This is protocol reset validation, not a physical kernel-disconnection test.
- Reopening starts both decks in AUTO with no popup. Original settings,
  transport/view, ten saved WAV hashes and two launcher metadata hashes match
  after restoration. Temporary fixtures/staging/captures/diagnostics are removed
  after evidence collection; installed releases and saved recordings remain.

During the measured UI sequence, main advances 3,060,528 frames and analog
capture 3,060,532, with zero added xruns. USB receives no generated input here;
this test does not extend the earlier USB receive-reliability evidence. These
are finite functional/application checks, not listening acceptance or endurance.
The contacts and panel events were delivered through the launcher input API.
Actual human tap precision/feel and manual acceptance of the new physical
screen targets remain unverified. The fresh native frames establish rendered
text fit/readability for the tested SILVER layout, not all-theme aesthetic
acceptance or a touch-sensor calibration measurement.


## Browser deck targeting — 2026-12-18

Shift+WIN / Shift+FIL now select Deck 1 / Deck 2 while remaining in the file
browser, just as their Settings targeting retains its menu. Folder, FILES/
BOOKMARKS view, cursor/scroll and ordered pending files follow the selected
target; the old pending selection clears without changing either playlist.
The next Load/Append belongs to the new deck. Same-target presses are no-ops.
Confirmation and held browser actions cancel, including old recipient pushes;
a cancelled Menu hold cannot intercept later browser Operator movement.
Shared-bookmark version preservation prevents refresh from clamping a copied
footer-action cursor back into the bookmark rows. Plain WIN/FIL/MIX still
leave the browser for the corresponding performance view.

The pinned native Debian 12 ARM64 source build passes required native gates.
The final Python payload passes all 698 unit checks, including ten focused
browser regressions, existing bookmarks, guide/text-fit and button-feedback
checks. Native C/header source hashes remain unchanged through the final UI
ownership refinement; the installed native library is byte-identical to the
prior runtime. License and complete source-lock checks pass.

Installed runtime:
`8c5ca9f52bbc82475d04ad86307791e3e599a9f72b638d2fdb0c2698aed9d9d8`.
The verified installer preserves preferences and existing entry metadata.
Eight finite checks use the launcher input API on the physical GR-2:

- Shift+FIL transfers a scrolled file cursor and two selected synthetic files,
  retaining browser view, camera values and unchanged playlists.
- Selecting Deck 2 again retains the exact navigation state.
- Shift+WIN transfers the same context directly back to Deck 1.
- Holding Menu through the switch cancels its old shortcut ownership; Operator
  then moves the visible browser cursor, and Menu release does not leave it.
- Switching with a load confirmation and held Operator push cancels them; the
  subsequent release neither loads a playlist nor opens another confirmation.
- Explicit confirmation afterward loads the two temporary WAVs on Deck 2 only;
  Deck 1's playlist/frame count is unchanged.
- BOOKMARKS retains its DELETE BOOKMARK footer focus on a deck switch. No
  bookmark is deleted or added by this test.
- The same shortcuts retain browser and camera context over combined view.

During the measured sequence, main advances 1,063,040 frames and analog capture
1,063,032, with zero added xruns. USB receives no test stream. Original
preferences, transport/view and browser-open state are restored; ten saved WAV
hashes and two launcher metadata hashes match. Temporary task files are removed
after collecting scalar evidence. Installed releases and saved recordings are
preserved. These are protocol-driven application checks on physical hardware,
not a new panel-wiring or manual chord-feel measurement. Existing audio and
USB-receive acceptance limits are unchanged.


## Shared encoder detent trial — 2026-12-18

Implemented one encoder zero/default policy across performance, both right
banks, Settings, explicit camera targets and the last-used-setting shortcut.
Two additional same-direction detents are absorbed after crossing an interior
anchor. Reversal or a pause longer than 0.6 seconds leaves immediately; ordinary
range limits and an edit beginning at an anchor do not add holds. Slipmat has
no sticky point during this owner trial. Source timestamps, the canonical
acceleration API, Operator direction normalization and shared volume/fader
ownership remain in their existing paths. CONTROLS.md lists the exact anchors;
AGENTS.md requires consistent behavior across routes.

Software validation:

- Nine new integration regressions cover every interior anchor from both
  directions in normal/fine mode, actual grouped/fractional event counts,
  independent simultaneous holds, reversal/pause, external same-value edits,
  target/deck switches, input loss, both camera families, both DJ EQ columns,
  last-used Settings and the slipmat/endpoint exceptions.
- An initial host-wide run used an obsolete artwork cache and the old
  immediate-next-click pitch assertion. The pitch assertion now checks the
  intended hold; the clean native build regenerates artwork from source.
- The complete pinned native Debian 12 ARM64 build with `--curvature-review`
  passes all 707 Python checks and all required native, gesture/controller,
  decoder/file, routing/session and packaging gates. License and source-lock
  checks pass; bundle verification checks 489 members.
- Comparing the new and preceding installed bundle manifests finds only
  `controls.py`, `camera_settings.py`, `session_controls.py`, `control_guide.py`
  and build provenance changed. Native audio/graphics, decoder and rendering
  assets are byte-identical. Automatic BPM modules are unchanged.

Instrument installation and finite checks:

- Verified and installed release
  `fa7f1741696c956de33622e704b47fbd26087d1d53222a6cfad2fd9ab2573684`.
  Graceful application shutdown leaves the launcher running. The installer
  preserves the saved preferences, launcher metadata and both checked saved
  capture files byte-for-byte (four checked files). Existing releases remain.
- The launcher reopens the new runtime and it reaches ready state. All nine
  focused regressions pass against its installed Python modules with stub
  audio. These are on-device software checks, not operated physical encoders.
- A separate protocol-driven smoke check opens the contextual guide with live
  controls off, sends TOP1/RIGHT1 reports and verifies both decks' parameter
  dictionaries remain unchanged. It closes the guide, retains Deck 2 focus and
  its performance view, restores both prior running motors, and observes output
  frame progression with zero added reported xruns. This is finite protocol
  evidence, not a physical-switch, finger, audio-fidelity or latency test.
- Completed task staging/diagnostics are removed from the dedicated work area.
  Settings and deliberately saved recordings remain in place. No operational
  user-data backup or stock filesystem modification is performed.

Owner-operated assessment of the two-click hold, 0.6-second pause, breakaway,
fine mode and consistency across the physical encoders remains pending. Software
checks and installation do not establish that the hold strength feels right.

## BPM detector improvement research — 2026-12-18

Reviewed current feature extraction, per-band candidate selection/fusion, FILE
window consensus/cache and the separate LIVE TempoLock, then searched primary
Queen Mary, Mixxx, Essentia and FMP references. Findings, links, an implementation
experiment and acceptance metrics are in
[TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md#detector-improvement-research--2026-12-18).
No replacement library, model or algorithm is integrated. The owner-reported
wrong musical tempo remains unresolved; a plausible half-tempo interpretation
and a public catalogue estimate do not constitute an independent annotated
beat-grid measurement. Keep personal audio and operational paths outside source.


## Multi-hypothesis source BPM implementation — 2026-12-18

Initial implementation checkpoint (`5ed5bfc`): no installation or physical
test at that checkpoint. The subsequent physical-installation entry below
supersedes its deployment status; ROADMAP.md records the installed release.

- All **720** Python checks pass on the development host using freshly prepared
  source artwork. The native tempo fixture compiles the actual engine with
  `-std=c11 -O2 -Wall -Wextra -Werror`. Existing single-envelope C/Python parity
  and 72-case energy-front-end regressions remain intact. Added coverage includes
  competing half/full candidates, arbitrary spectral chunk boundaries, atomic
  invalid-chunk rejection, silence expiry, incremental LIVE capture, source-epoch
  reset and overwritten history.
- The 72-case spectral stream sweep also passes with the Debian 12 ARM64
  compiler: **72/72** within 0.6 BPM, no unknowns, maximum error
  **0.108642 BPM**. Inputs are generated kick/snare/hat/pad mixtures across
  40–239 BPM, dominant offbeats, omitted kicks and anti-phase stereo. This is
  synthetic regression evidence, not a held-out music corpus.
- A finite Debian 12 ARM64 software benchmark feeds two independent analyzers
  16 seconds of generated 128-BPM PCM in half-second chunks. Combined
  push/analysis takes **0.246445 seconds process CPU**, with **7.7006 ms** mean
  and **11.4621 ms** maximum poll wall time. It excludes synthesis and decoding,
  includes FFT and periodicity work, and runs without an audio device. These
  figures do not establish physical callback deadlines or playback load.
- Source-router regressions cover complete sequential bounded reads, silence,
  short explicit loops, tail coverage, analyzer-version invalidation, failure
  retries without poisoning the cache, stale-track cancellation, concurrent
  per-deck FILE jobs, FILE/LIVE independence and shutdown cancellation. Existing
  original-source routing and exactly-once RPM/pitch tests continue to pass.
- Whole-track evidence tests reject equal metrical alternatives and incompatible
  region votes, ignore silent/invalid candidates and bound the voting table.
  Benchmark metric tests count unknowns in coverage and separate strict from
  half/double-tempo accuracy. License checks and source-whitespace checks pass.

The complete pinned Debian 12 ARM64 source build (`build.sh --curvature-review`)
passes all 720 Python checks and every required native audio/graphics, input,
controller-motion, decoder, file/cache/publication and two-deck workflow gate.
The resulting local package passes `install.py verify`. Cached upstream decoder
**source** is checksum-verified and compiled by the normal build scripts.
The end-to-end corpus command also passes in FILE and causal-replay modes using
a generated 120-BPM WAV and the source-built decoder: 120.0444 and 120.2891 BPM,
respectively. This is a command/pipeline smoke check, not music acceptance.

No representative annotated music/owner problem-track or Queen Mary/Essentia
comparison was performed.
The benchmark runner makes these comparisons repeatable without bundling music
or external analyzer code. Complex-domain comparison, whitening selection,
beat alignment/drift, changing-tempo behavior, real-input acquisition and
physical dual-playback/scratch load, listening and metrical acceptance remain
open. No stock OS or installed application/data was modified.


## Physical multi-hypothesis BPM installation — 2026-12-18

Release `ce982b4e1d734e18828c116cf447b8a4fbf407d85db14c48ed6f6563bc3411ac`
from runtime source `5ed5bfc` is installed on the physical GR-2. A second native
Debian 12 ARM64 build from the committed source export passes all 720 Python
checks and required native/workflow gates, producing the **same package
identity** as the first build. Package verification passes before installation.
Only audio/source-tempo Python integration, the new worker binding, the native
library, licensing and provenance differ from the preceding installed release;
all decoder, artwork, retained rendering helpers and control modules retain
their hashes.

Music spot checks use existing material in place; no source files/paths,
recordings or operational logs are included in project deliverables:

- The owner manually confirms **144 BPM** for one example. Complete-track
  background analysis returns **143.997668 BPM**; the previous three-region
  detector returns **143.994528 BPM** on the same input. This confirms agreement
  for that example; it does not demonstrate a general accuracy improvement.
- Another example returns **75.013689 BPM**, against **75.001190 BPM** previously.
  A store reference uses 150 BPM while another tempo catalogue uses 75. The
  faster metrical interpretation is still unresolved; there is no blanket
  doubling/range correction. These references and two spot checks are not a
  diverse annotated held-out corpus or independent-analyzer benchmark.
- The separate background music scan runs alongside playback/capture on the
  physical instrument: output/analog advance 2,390,656/2,390,668 frames with
  zero added xruns. This preflight uses the then-running previous application
  and the new worker analyzer; it is separate from the installed-app tests.

Installed-app checks use generated sources and an isolated writable task
session, through the launcher input feed and the real native audio session:

- Concurrent complete-track FILE analysis of 120-second 123.45/90-BPM sources
  returns **123.452366/90.038434 BPM**. Protocol gestures hold/move both records,
  release only one while the other remains controlled, re-grab and release.
  The FILE interval advances **926,928 output frames**, with zero added xruns
  or recoveries. The observed low-priority file-worker interval consumes
  **4.02 process CPU seconds** across its two threads; it excludes earlier
  startup and decoder-child CPU, and is not total per-file processing cost.
- Both USB LIVE analyzers lock at **123.445241/123.447254 BPM**. Sustained source
  change reacquires **160.008276/160.008294 BPM**. The checked established
  Deck 1 values have zero measured spread in each finite stable interval.
- Forty-four seconds of continuously received low-level non-rhythmic tone
  expires both readings to unknown. USB continues advancing; this is not a
  stalled/disconnected-input substitute for silence expiry.
- LIVE output/USB advance **5,279,688/5,279,664 frames**, with **zero** added
  xruns or recoveries. Analog is inactive in this isolated two-USB-deck test;
  it must not be reported as a known-tempo analog validation. No USB gadget
  rebind or driver modification is needed in this session.
- Return/reopening succeeds. Owner preferences and launcher metadata compare
  equal, and **ten saved recording hashes** are preserved. The temporary
  launcher entry is restored; both original transports, view and selected deck
  are restored. Final owner-session output is active with zero xruns. The
  dedicated task staging, generated sources, isolated session and diagnostics
  are removed; installed releases and saved user data remain in place.

These are finite protocol-driven tests on the physical instrument, not manual
encoder/touch/scratching, audio listening, analog accuracy, calibrated latency,
physical disconnection or broad musical acceptance. The initial scratch harness
needed its status-to-geometry adapter corrected before the successful gesture
run; no application change was needed. General metrical accuracy, the remaining
75/150 case, external-method/held-out corpus comparison and owner listening
remain open. Stock filesystems remain read-only throughout.


## Alternating-accent source tempo correction — 2026-12-18

Implementation checkpoint; final installation/physical workflow evidence follows.
The owner reports Deck 2 reading approximately 74 BPM and taps 148 BPM. Read-only
inspection identifies the actual playing file at that moment and confirms normal
RPM/zero pitch. Comparisons pin that file identity while the playlist continues.
Later playback is checked independently, rather than assuming one tempo across
the playlist. No source material or private file paths form part of this record.

- The version 2 spectral pulse profile uses resolved bass-power novelty, 2048
  FFT samples, Fourier pulse coherence before accent compression, metrical
  proposals including anti-correlation from alternating accents, overtone
  checks and strength-weighted FILE regions. The energy-only reference path
  retains its numerical behavior. No audio reconstruction/control change.
- All **725** host checks pass, as does the pinned native Debian 12 ARM64 source
  build with required native/workflow gates. Existing 72-case energy and
  spectral sweeps retain their 0.6-BPM checks. Fifteen generated accent/missing-
  beat cases cover 110–208 BPM and genuine half-rate pulses, plus nonperiodic,
  weak-region and actual FileTimeline advancement/reverse/wrap regressions.
- On the physical GR-2, complete-file preflight on the owner's tapped 148-BPM
  case changes from **73.9984** to **148.006867 BPM**. The earlier 75/150 case
  returns **150.005171**, and the tapped 144-BPM control returns **143.988195**.
  These are development spot checks, not held-out or general music acceptance.

Independent genre checks use music, not generated drum fixtures, without
changing the frozen revision to fit those examples:

- Two 170-BPM drum-and-bass previews are selected by stable ID order from the
  [GiantSteps Tempo dataset](https://github.com/GiantSteps/giantsteps-tempo-dataset),
  metadata revision `d51ab2422e76abacfaa86616a57054bc222ec9fd`, v2 tempo/genre
  annotations. IDs `1240669.LOFI` and `1676961.LOFI` match the dataset's published
  audio MD5s. Complete-file preflight returns **170.954585/169.973564 BPM**
  (prior implementation **42.734170/170.005337**). The first differs from the
  annotation by about 0.95 BPM; it must not be described as within 0.6 BPM.
  Dataset reference: Knees et al., *Two Data Sets for Tempo Estimation and Key
  Detection in Electronic Dance Music Annotated from User Corrections*, ISMIR
  2015, [dataset overview](https://www.cp.jku.at/datasets/giantsteps/).
- Kevin MacLeod's **Griphop** is described by its creator as a 90-BPM hip-hop/
  rap beat. Complete-file preflight remains **179.999783 BPM** (prior
  **180.002985**): a double-time failure against the creator's intended tempo,
  not exact-level success. [Creator tempo/credit reference](https://incompetech.com/music/royalty-free/index.html?Search=Search&isrc=USUAN1100413).
  Credit: “Griphop” Kevin MacLeod (incompetech.com),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- **Trend** by Alex-Productions is published as 90-BPM lo-fi hip-hop.
  Complete-file preflight returns **180.027250 BPM** (prior **180.018150**),
  a second double-time failure. [Track/tempo reference](https://www.free-stock-music.com/alex-productions-trend.html).
  Credit: Trend by Alex-Productions, <https://onsound.eu/>, promoted by
  free-stock-music.com, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

These preflights execute the new worker on the physical instrument alongside
the existing app. Installed-app FILE/LIVE and playback-load results remain
separate. Music, derived features and operational logs are kept out of source
exports; public test audio is not bundled. Held-out genre spot checks are small,
include a known hip-hop failure, and do not establish universal metrical accuracy.


## Installed alternating-accent correction and genre workflows — 2026-12-18

The verified source-built bundle
`33112454bfd8957edf102622dde909636f2b45138c8a2926bd92ee584eefe52e`
is installed on the physical GR-2. Runtime sources match `a059d7c`. Compared
with the preceding `ce982b4e…` package, only `libcutglass.so`,
`tempo_analysis.py` and build provenance differ. Decoder, renderer/art and
control modules are identical. The prior release remains installed for comparison.

Tests use an isolated application session in writable application data storage;
owner preferences are not replaced with test preferences. Two decks play while
FILE analysis runs. Each music pair and the tapped owner case is observed for
42 seconds; the Deck 2 playlist check runs for 46 seconds.

| Installed FILE case | Reference BPM | Final automatic BPM |
| --- | ---: | ---: |
| Owner's reported Deck 2 half-time case | manually tapped 148 | 148.006867 |
| GiantSteps `1240669.LOFI` | 170 | 170.954585 |
| GiantSteps `1676961.LOFI` | 170 | 169.973564 |
| Griphop | published 90 | 179.999783 |
| Trend | published 90 | 180.027250 |

The first DnB example is approximately 0.95 BPM above its annotation, outside
the generated fixtures' 0.6-BPM tolerance. Both hip-hop examples are double-time
failures. They are recorded as failures; no frozen-source tuning follows these
four independent music checks.

- A generated 148→90→74 playlist advances and wraps automatically on Deck 2
  with repeat ALL. The browser remains selected at index zero throughout;
  automatic readings follow the audio-head track and return approximately
  147.9998, 89.9949 and 73.9967 BPM. This exercises the installed app's automatic
  track changes, not just a selected browser row.
- While the tapped owner case is analyzed and both decks play, a separate
  six-second protocol-driven scratch run captures both records, releases one
  while retaining the other, regrabs it, then clears both contacts. Both-held
  and independent-release states are observed; final contact count and output
  xrun delta are zero. This is a finite software-protocol load test on physical
  hardware, not owner-operated touch/encoder or listening acceptance.
- All FILE runs report zero output xruns. Observed full-quality render rates
  range roughly 25–36 FPS across these windows; no before/after frame-rate
  comparison or manual responsiveness acceptance is established.

USB LIVE uses the four full music files decoded at 48 kHz stereo without time
stretching, played at their original rate into the physical instrument's USB
input. Both decks subscribe to that reader with independent analysis. The
sequence observes the first 48 seconds of DnB1, DnB2, Griphop and Trend, followed
by 44 seconds of a low-level continuous 1-kHz tone. These are excerpt windows,
not full-song LIVE evaluations, and the continuous sequence retains lock state
between music changes.

| LIVE excerpt | Observed automatic behavior on the two decks |
| --- | --- |
| DnB1, annotated 170 | Intermittent incorrect ~128.28–128.36; no confident lock; finishes unknown |
| DnB2, annotated 170 | Intermittent ~170.08–171.16; no confident lock; finishes unknown |
| Griphop, published 90 | Acquires a wrong double-time lock near 180.01/180.00 |
| Trend, published 90 | Retains the wrong ~180-BPM level through the next excerpt |
| Nonrhythmic tone | Both stale locks clear; final observations remain unknown |

LIVE genre acquisition is **not accepted**. The first excerpt's spurious
provisional readings also prevent describing the limitation merely as a missing
lock. The final tone still advances over 2.0 million captured frames, proving
that cleared BPM is not caused by a stalled input. Each music window advances
over 2.27 million captured frames. USB and output counters report zero xruns,
and the final LIVE capture status reports zero recoveries. Analog capture is
inactive in this isolated test; these results make no analog-accuracy claim.
Observed LIVE rendering is roughly 48–51 FPS in this finite run.

After testing, the launcher entry and original owner session are restored with
both original transports, combined view and Deck 2 focus. Owner preferences
compare byte-equal before reopening; launcher metadata compares equal; all ten
saved recording hashes are preserved. The reopened owner output is active with
zero xruns. Temporary task staging, music, fixtures, isolated session and device
diagnostics are removed; installed releases and saved user data remain. Stock
filesystems remain read-only. Source exports include no music or derived features.

The correction resolves the privately pinned 74/148 and earlier 75/150 examples,
but slow hip-hop metrical selection, LIVE confidence/acquisition, representative
held-out/external-method comparison, manual feel and listening acceptance remain
open. Whole-file spot checks and generated regressions do not establish general
musical accuracy, audio fidelity, calibrated timing or physical disconnect safety.


## Candidate-distribution LIVE tracking checkpoint — 2026-12-18

Development source only; installed release remains `33112454…`. The complete
native candidate list now feeds a bounded, time-decayed distribution before
scalar lock hysteresis. It preserves competing levels, caps duplicate votes,
requires a consistent lead and current source support, and resets for native
capture epoch changes. The causal benchmark follows this actual application
path and reports lock state. Capture/output/reconstruction code is unchanged.

All **732 host tests pass** with `CUTGLASS_THEME_ART_PATH` pointing to the
source-prepared artwork cache. The first bare test invocation lacked that
required cache; rerunning with the documented environment resolves its asset
errors. Seven added behavioral regressions exercise candidate ambiguity,
duplicate hypotheses, short rank reversals, unsupported old evidence, sustained
changes, capture epochs/stalls and clock reversal. Native source build, physical
workload and real-music acquisition acceptance remain pending. No new build is
installed at this checkpoint.

Offline research freezes 28 development/24 reserved public tracks before
algorithm comparisons, then selects eight further hip-hop examples with artists
reserved for evaluation before inspecting their results. The initial development
subset yields 12/28 strict beat-level results within 4% for the installed method,
15/28 for Librosa 1.1.0, and 10/28 for source-built Queen Mary (14/28 with
whitening), using the respective default settings. These are small-sample
configuration-specific comparisons, not general rankings. Queen Mary is built
and run solely as a separate offline research baseline; its GPL code is not
linked, copied or packaged into Cutglass.

The original experimental percussion-role scorer reaches 23/28 on development
and resolves the two published 90-BPM cases while retaining the two known DnB
cases near 171/170 BPM. It remains outside production pending synthetic/negative,
additional music, reserved evaluation and physical tests. Development accuracy
must not be described as held-out accuracy or installed behavior. Source audio,
derived feature caches, research programs and raw results remain outside exports.
Dataset and initial track attribution remain in the preceding validation record;
final public selection/provenance and independent results follow when frozen.


## Percussion-role and context-aware LIVE prototype — 2026-12-18

Development source only; installed release remains `33112454…`. Adds the
version 3 percussion-role scorer described in TEMPO_ANALYSIS.md, native
available-context reporting, context-gated temporal acquisition and retained
supported-level behavior. No capture/output callback, buffering, playback or
scratch reconstruction code changes.

With the source-prepared artwork cache, `python3 -m unittest discover -s tests`
passes **742 tests** in 54.4 seconds. The generated full spectral sweep retains
72/72 known tempos across 40–239 BPM. Added checks cover isolated kick/noise
pulses, percussion roles, dense subdivisions, actual context/reset duration,
source cache invalidation and LIVE acquisition/retention. These are host
software checks, not new physical audio or control validation.

The frozen complete-file public-music comparison yields **25/31 development**
against installed 12/31, and **18/29 first reserved evaluation** against
installed 15/29, at the annotated beat level within 4%. Unknown counts as a miss.
The two published 90-BPM development examples now read approximately 90, while
some other slow tracks still double. The reserved gain is insufficient to
establish general musical reliability. That 29-track split has now been
inspected and is research material for subsequent candidates.

Causal half-second replays expose a further limitation: retaining credible old
metrical support can preserve an initially wrong level; increasing acquisition
contrast can instead delay a correct 90-BPM lock. Current thresholds remain
experimental. No new physical build is installed and no real-time performance
claim follows from the host replay. A new 32-track stratified public selection
is frozen before the next method is selected. External beat-model experiments
remain separate research: no learned weights or external code are linked or
packaged. Source audio, private examples, features and operational reports stay
outside source exports.


## Hybrid beat model and capture continuity — 2026-12-18

**Implemented in development source; complete application acceptance pending.**
Version 4 combines the original percussion-role candidate scorer with the
MIT-licensed Beat This! small0 pretrained model, a new original C++ feature
frontend and separately source-built ONNX Runtime CPU. BUILDING.md records
pinned inputs, source build/conversion, license notices and update procedure.
No external analyzer code enters capture/output callbacks or reconstruction.

The full host suite passes **767 tests in 56.305 seconds** using the prepared
artwork cache. License checks and `git diff --check` pass. New gates cover exact
frontend shape/normalization, anti-phase stereo, protocol/process reuse, queue
bounds and cancellation, failure/close behavior, native pulse guards, model
expiry, model-ring ordering/reset, capture-discard generation, capture-stall
resume, semantic regional conflict, cancellation after blocking inference,
checksummed build inputs, safe extraction and required bundle/model notices.
The original generated 72-case 40–239 BPM pulse sweep remains correct with the
hybrid enabled. These are software fixtures, not physical scratch acceptance.

The integrated source frontend/model/native-policy comparison gives **85/92**
strict annotated beat levels within 4%, **five wrong levels and two unknowns**.
The installed method yields 44/92 and the percussion-only prototype 68/92.
Unknown counts as a miss. This set includes published slow hip-hop and DnB,
but all 92 have now been inspected during development. Earlier reserved splits
must not be described as untouched tests for this policy. A further 24-track
selection (three per eight genre/tempo groups) is frozen with source/model
hashes before evaluation, excluding all 92. The frozen policy returns **20/24** correct (two wrong levels, two unknowns),
versus 12/24 installed and 17/24 percussion-only. DnB, techno, house, breaks
and trance each pass 3/3; slow and other each pass 2/3; dubstep passes 1/3.
The slow failure doubles 87 BPM; another track halves 179 BPM. Source/model
hashes remain unchanged through evaluation, and all 24 IDs are disjoint from
the preceding 92. This small, stratified public set does not establish general
accuracy or independence from the pretrained model's training music.
Dataset provenance remains GiantSteps annotations revision
`d51ab2422e76abacfaa86616a57054bc222ec9fd`, checked preview MD5s and the published
hip-hop references described in preceding entries. Audio, feature caches,
weights and detailed operational reports remain outside source deliverables.

A standalone source-built backend was exercised on the physical GR-2 while
the preceding installed application continued playback. Three 16-second regions
of the owner's 148-BPM example return 148.148; the 150-BPM control returns 150
in its middle region and unknown in its intro/tail; the 144-BPM control returns
144, 144.231 and 144. Application output advances about 78 seconds with zero
output/analog xruns or recoveries. USB capture did not advance, so that route
was not exercised. This is inference-load and pinned-file evidence only: the
new complete application was not installed, no touch/scratch workload ran, and
no delivered-audio/listening conclusion follows. Installed release remains
`33112454bfd8957edf102622dde909636f2b45138c8a2926bd92ee584eefe52e`.

Remaining gates are the complete native application build/package verification,
additional frozen music results, and physical application FILE/LIVE acquisition,
playlist/source changes, stalled-input recovery and simultaneous scratch/load
checks with saved data preserved. Model CPU cost, queue progress and memory
must be checked with the actual application; backend inference alone does not
establish these. The owner currently has the physical instrument for use.


### Causal model replay correction

The benchmark now explicitly selects asynchronous LIVE analysis, advances its
source cursor on pushed chunks, and paces model-enabled input in real time.
Otherwise a fast offline loop would exercise blocking FILE model semantics
and produce misleading acquisition evidence. Native-only replay still runs
without pacing. A targeted regression verifies half-second pacing, source
cursor progression and LIVE mode selection. The complete application's source
policy is unchanged. Earlier neural-only cached/replayed estimates are research
results, not measurements of this integrated request scheduling.


Two integrated model-enabled host replays now run at actual source cadence,
each for 48 seconds through Analyzer/ModelSlot/ModelPool and TempoLock. The
published 90-BPM hip-hop reference first locks at 17 source seconds and ends
at 89.9945 BPM. The 170-BPM DnB reference first locks at 18 seconds and ends
at 171.1023 BPM. Neither contains a wrong locked observation under the 4%
criterion. Each first publishes a provisional reading at eight seconds;
provisional display is distinct from a lock. Wall durations are 48.020 and
48.019 seconds. This is host scheduling evidence, not physical input latency
or instrument performance. Four complete-file integrated host checks also
retain three correct DnB results and one unresolved DnB track, consistent
with the prior batch comparison. No policy thresholds changed for these runs.


### Complete native hybrid build

The complete native Debian 12 ARM64 build from committed revision `3e227d0`
passes with `bash build.sh --curvature-review`: **768 unit tests**, required
native audio/motor/controller/multitouch/cache/file/workflow checks, complete
startup-graphics parity and the retained curvature renderer gate. The source
model/runtime builder and converter run as part of this normal build. Package
verification accepts all **500 members**, identity
`e4f93cc1a289f3bb0c37fe8532f035ac1a2cfe63e96fad1e3f90993f9db1af0f`.
The preceding `b106d0c` candidate also passes its full build and verification;
all 76 Python/native application components compare byte-identical between
the two builds. Later changes add benchmark pacing/tests and documentation.

The committed source export is checked against every source-lock entry and
required integration/build/license member; it contains no music, model weights,
compiled runtimes, build caches or user data. These are build/package checks;
they do not replace the physical application workload gates below.


### Physical hybrid FILE application and dual-deck protocol load

The verified candidate runs on the physical GR-2 with isolated writable test
configuration, leaving the installed release in place. Complete DnB/hip-hop
FILE scans finish with **170.8997 and 90.0459 BPM**, respectively. Fourteen
model requests complete with zero failed requests; the queue drains and remains
idle. Initial simultaneous protocol-driven record gestures capture both decks;
releasing Deck 1 leaves Deck 2 held, then releasing Deck 2 clears both contacts.
This establishes delivered application/protocol behavior, not manual touch feel.

Across **8,561,864 output frames (178.37 seconds)** and 8,561,816 analog input
frames, output/analog xrun and recovery deltas remain zero. USB does not advance
in this FILE phase, so it is not exercised here. The passing run verifies all
ten saved recording hashes and owner settings unchanged, then restores the
normal entry/session. Eleven sampled load observations show maximum app RSS
958.55 MiB and model-worker RSS 355.79 MiB. The two-record combined scene has
median 28.60 FPS over nine model-active observations and 34.05 over two inactive
observations. That small, non-paired sample is not a controlled renderer-cost
comparison or listening/latency acceptance; further LIVE/load checks follow.

Initial automation attempts do not count as passing workload tests: a camera
helper rejected the status-only `physical_zoom` field, then a short SSH wrapper
timeout interrupted a long scan before its cleanup. The helper is corrected,
the installed launcher template/owner session restored, and the complete FILE
run uses a detached controller with persistent task-local logs. No stock OS
filesystem changes or operational user-data backups are made.


### Physical LIVE, source changes and PCM evidence

On the physical GR-2, two LIVE decks subscribe independently to the same USB
music input. Both lock near 90 BPM, then follow a controlled 90→170-BPM change
at approximately 171 BPM. A seven-second host stream pause produces a genuine
capture-counter stall. Both locks clear on resumed capture instead of using
pre-gap history, then reacquire 170-BPM material. A steady 1-kHz tone expires to
unknown on both decks. **13,141,192 output frames (273.77 seconds)** and
12,794,352 USB frames advance with zero output/USB xruns or recoveries, and
23 model requests finish with zero failures. Analog capture is inactive in this
LIVE phase; this does not establish known-reference analog tempo acquisition.

Measured from each phase's first sample, initial locks take 22.34/30.44 seconds;
new 170-BPM locks take 44.65/41.55 seconds after the music change. The old reading
can remain visible until approximately 34.44 seconds into that transition.
Following the interruption, fresh locks take 33.38/20.20 seconds from the
reacquisition phase's first sample. Tone-phase last known readings occur at
22.30/30.34 seconds. These are sample-relative observations with polling and
shared-worker delay, not input-to-output latency guarantees. Conservative
windowing/holding remains a visible acquisition tradeoff. An earlier run used
an incorrect RPM gesture; another test player stopped its input early. Those
incomplete runs do not count as passing transition tests. The corrected test
verifies continued capture progress and restores host playback/audio routes.

An isolated application FILE check pins the owner's original tapped 148-BPM
file independently of the active playlist and reads **148.0505 BPM**. It cues
to a DnB file, waits for pending inference, then returns to the original source.
No wrong-source DnB estimate appears after the allowed polling interval; the
original source reacquires near 148.0263 BPM. During pending analysis, a
screen-quantized protocol scratch drives a separate, channel-isolated 1-kHz
DIGITAL source. All **192,000 retained PCM frames** pass the continuous-window
reference, including 85,537 positive, 82,246 negative and 23,058 reduced-gain
frames. RMS error is **1.1704e-5**, peak error **3.4143e-5**, maximum absolute
rate 0.78572. Across 3,482,368 output frames (72.55 seconds), output/analog
xrun/recovery deltas remain zero. These are PCM accepted by the output API,
not post-DAC capture or manual scratching/listening acceptance.

Automatic playlist checking follows 148/90/170-BPM sources through indices
**0→1→2→0→1→2→0** while browser selection remains zero. Every source obtains a
correct estimate; FILE→LIVE→FILE changes reset tracking and recover the cached
FILE estimate. A +0.0064 nominal pitch change scales 147.9976516 to
148.9448366 BPM exactly once. A separate physical LIVE check scales about
90.1139 to 121.6537 at 45 RPM, then returns to the original value at 33⅓ RPM.
The successful playlist run advances 7,579,560 output frames (157.91 seconds)
with zero output/analog xruns or recoveries. Owner settings and ten saved
recording hashes remain unchanged through the passing runs.

Separate production-analyzer checks on the physical instrument use pinned
intro/middle/tail windows of the owner's three reference files, including the
native scorer, model and fusion guard. Regional consensus returns **147.9596,
143.9073 and 150.0171 BPM** for the 148/144/150 controls. Nine model requests
complete without failures while the normal app advances 3,042,416 output frames
(63.38 seconds), with zero output/analog xruns/recoveries. This checks production
analysis on selected regions; it is not a full GUI scan of all three files.

### Startup resource ordering

One exploratory mixed LIVE/FILE session remains at 288 accepted output frames
while analog input progresses, so it cannot establish playlist advancement or
audio stability. Controlled reopening restores progress. A matching installed
build startup subsequently advances normally, and the repeated hybrid playlist
run above also starts and passes. No kernel audio error is logged in the
observed failure interval. The cause of that isolated startup stall is not
established, and it must not be described as fixed by the following ordering
change.

Optional FILE analysis now waits until accepted output passes 24,000 frames
(half a second at 48 kHz), beyond the instrument's initial playback buffer,
before creating its tempo decoder/loading inference. This keeps optional work
out of audio initialization without changing audio callbacks, buffering,
reconstruction or classifier rules. Cancellation/close still work while waiting.
All **770 host tests pass in 57.000 seconds**, including two startup-ordering and
cancellation regressions. The final native rebuild and physical startup/FILE
recheck for this ordering change are pending.


### Final startup-ordered build and shutdown handoff

The complete native source build from **`4716ffe`** passes all **770 unit tests
in 58.988 seconds** and every required native audio/controller/cache/workflow,
startup-graphics and retained-curvature gate. Verification accepts **500 files**,
identity `80c722e29e8bbbd43e477620cc47b324e2511f16ea44b6ed62e95b92377fda8f`;
archive SHA-256
`60cb7df929d2bd622ea94d242362678c674f82ca5a6ae22ecefc1b1560d08258`.
Against the preceding fully tested hybrid package, only `source_tempo.py` and
build provenance differ. All native/model/artwork files are byte-identical.

Physical preflight layers the committed startup-ordering Python module over
those verified native/model/artwork inputs. The source module hash is
`9f6c8d2474fa03a3590937d7b3bbb204bbf587e5ee478816fd433ce0ec7ab7c6`, matching the
final archive. Complete simultaneous FILE scans and initial independent
protocol scratching pass again: **170.8997/90.0459 BPM**, fourteen successful
model requests, **8,356,448 output frames (174.09 seconds)**, and zero
output/analog xruns or recoveries. Three subsequent cold-start checks each
advance output (194,816, 195,600 and 195,584 frames over their measured windows),
with zero xrun/recovery deltas, and restore the owner session. Settings and ten
saved recordings remain preserved. These checks do not establish the cause
or permanent resolution of the earlier isolated startup failure.

The owner then ends physical access for the day. No test/controller remains
running and no further device access is made. The normal preceding installed
release remains `33112454…`; **the final package is staged but not installed**.
Final installed-release/reopening verification and physical task-directory
cleanup must wait for the next authorized hardware session. Source/docs/export
completion continues locally. Owner listening/scratch-feel acceptance also
remains open; accepted-output PCM/protocol checks must not be relabeled as
post-DAC listening or manual feel approval.


## Items 17, 11 and 18 — source profile, release audit and manual — 2026-12-18

No physical hardware was used and no runtime was installed. App/DSP/control
sources remain unchanged; matching application revision is `4716ffe`.

- All **775 host tests pass** with the complete source-derived artwork cache;
  its 327 compressed artwork payloads also match their declared pixel digests.
  The initial 773-test attempt used an older cache missing TECHNO and failed one
  artwork load; rerunning the full current 775-test suite with complete artwork
  passes. No runtime workaround or source quality reduction was introduced.
- Profile regressions verify actual Controls/Geometry/scope restoration,
  non-mutating/idempotent scoped merging, preservation of personal session fields
  and rejection of old/malformed schemas. CLI smoke confirms input unchanged,
  separate candidate creation and refusal to overwrite it. There are no physical
  baseline, latency, feel or listening observations in this task.
- Release archive tests reject unsafe paths, links, duplicate/generated members
  and changed source content. The actual final previously native-built package
  `80c722e29e8bbbd43e477620cc47b324e2511f16ea44b6ed62e95b92377fda8f`
  verifies all 500 runtime files; two fresh repacks have identical archive bytes
  and the original bundle identity. Temporary local installation/reinstallation
  preserves synthetic saved-audio/settings/userdata and custom launcher metadata.
  Modules present in app/ match this package. The older canonical local archive
  was rejected for four mismatching modules; the verified final candidate is the
  runtime audit input. This is packaging/local reinstallation evidence, not a
  new native compilation, on-device upgrade, audio or physical test.
- The reusable manual skill validates with skill-creator's validator and is
  installed for reuse, retaining its portable source/template/style/PDF workflow
  in the project. Its PDF pipeline was exercised on the actual manual and full
  control reference. No suitable installed PDF/writing skill was available; the
  workflow is self-contained with pinned authoring dependencies.
- The source-rendered panel/VINYL/AUDIO screens use actual UI drawing with
  synthetic idle state and module/pixel SHA-256 provenance. They establish UI
  labels/layout only. No operational details or personal audio/files appear.
- The final manual PDF has **42 pages**, **40 outline entries**, linked contents,
  page numbers and searchable embedded text. All page contact sheets were
  inspected, with readable-scale inspection of the guide, settings screenshots
  and dense/split control/settings tables. Automated text bounds pass on every
  page. Review caught absent Vera glyphs for one-third and arrows; explicit text
  equivalents replace boxes, and unknown absent glyphs now stop generation.
  Two complete generations produce byte-identical PDF bytes. Reviewed PDF SHA-256:
  `35f69cddd7d1d694d9e3a6b699fef7ed4bb1ca411abd44467023b57636f5640a`.

Generated PDF/renders, package/audit reports and archives remain outside source
commits. The 670-file committed-source export passes exact-HEAD content comparison,
generated/private-member rejection and corresponding license/build/manual checks.
The generated source-audit report records the concrete exported revision.
The current installed runtime and pending hybrid deployment remain unchanged.
Physical manual walkthrough, profile listening/feel and all previously open
product release gates remain pending. A green engineering audit always retains
`release_accepted: false` while these gates are open.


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

The [reference benchmark](SCRATCH_REFERENCE_BENCHMARK.md) records checked primary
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
peaks](PHONO_RESEARCH.md#experimental-phono-iii). Separately, launcher input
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
