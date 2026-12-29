# Playback, tempo and Files optimizations

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Reduce peak guard work during sustained overload

2026-12-26, ARM64 macOS host. 1,209 tests passed. Address and undefined behavior sanitizers passed. The independent full-window calculation matched every gain and stereo output exactly for 32,768 frames at each delay from 1 to 64 (2,097,152 frames). Added narrow overload distributions, ramps, spacings 1 to 64 and near-boundary values. Explicit pending slot checks cover both attack and release. Tuned Debian 12 ARM64 passed the exact guard test, HF limiter, shared limiter, stem, session core, USB cue, mixer, recovery, diagnostics and session I/O tests.

Physical GR-2, separate compute-only process on CPU 0 at nice 15, with Cutglass running and diagnostics off. Compared 35e8b09 and the changed header at release flags with the shared 60-frame guard delay. Four runs each in alternating order, 1,048,576 stereo frames per distribution. Median CPU nanoseconds per frame follow. All output sums matched.

| Synthetic input | Previous | Revised |
| --- | ---: | ---: |
| Below threshold | 14.21 | 14.19 |
| Peak every 137 frames | 26.61 | 26.50 |
| Uniform 0 to 1.05 | 26.55 | 26.30 |
| Uniform 0 to 1.8 | 49.17 | 40.95 |
| Constant 1.4 | 37.92 | 38.23 |
| Uniform 1 to 2 | 82.50 | 52.98 |
| Uniform 1.40 to 1.41 | 748.03 | 205.63 |
| 1.4 with 0.01 sine modulation | 686.30 | 371.53 |
| Rising saw, 1.40 to 1.45 | 393.36 | 233.65 |
| Falling saw, 1.45 to 1.40 | 666.57 | 506.41 |
| Sine of amplitude 1.6 | 98.25 | 45.64 |

The strongest savings concern sustained overload with changing peaks. Constant overload was slightly slower. These timings isolate guard work and say nothing about listening or output latency. Removed test programs and verified diagnostics stayed off.

## Keep listed folder navigation off storage

2026-12-26, ARM64 macOS host. 1,209 tests passed. Debian 12 ARM64 passed 142 focused tests and two offscreen GLES Files regressions. Covered touch and Operator entry, parent navigation during a delayed lookup, selection retention, a replaced directory, changed ancestors, missing media, I/O errors, permissions and late scan cancellation. In 24 host entries per implementation with a synthetic 25 ms delay resolving the child path, median activation time fell from 32.02 ms on 0801a61 to 0.018 ms. Caller lookups fell from 24 to zero, with 24 worker lookups in both runs. Measures return to input only. Folder completion and real storage latency are separate. Revised manual page 5 visually checked after tightening the text to keep the bookmark instructions on the same page. The PDF has 41 pages, 35 figures and 61 outline entries with text bounds passing. No physical device or disconnection test in this study.

## Reuse unchanged Files pixels on exit

2026-12-26, ARM64 macOS host. 1,205 tests passed. Debian 12 ARM64 passed 124 focused tests and both moving Files tests on offscreen GLES. Exact RGB comparisons with forced redraws covered unchanged folders, scan completion, draft changes, overlays, deck changes, reclaimed storage and late worker publication. The initial wider GLES run lacked the two shaders in the temporary test directory. After staging both from source, Guide reuse and swaps passed on both decks across all palettes, with 218 vinyl comparisons and no large pixel differences.

For the first exit frame with an unchanged six-row browser, cached menu body and plain synthetic backdrop, 50 alternating pairs after five warmups measured draw through flush without window presentation or readback. Median software SDL time on the host fell from 1.41 to 1.22 ms and on Debian ARM64 from 2.13 to 1.69 ms. No physical timing or audio claims from this comparison.

## Cross-check the last rounded step of a brake

2026-12-26, ARM64 macOS host. 1,204 tests passed. Debian 12 ARM64 passed 85 motion tests, the tuned monitor checks and eight native audio studies including 156 controller releases. Against 083439e in software, replaying signed rounded 75 mm arcs at combined zoom gave +0.379 and −0.458× on stops versus +0.379 and −0.737×. Half-speed brakes and the two steady glides were unchanged. Across 32,400 rounded cases, the 7,200 brake lifts improved from 0.4263 to 0.4224× mean absolute error. No change in 6,144 step-downs or 10,800 exponential eases. Of 69,600 periodic strokes, 17 improved and three worsened with no new wrong signs.

A separate randomized holdout varied radius, zoom, phase, speed, interval, release gap and slowdown length. In 25,000 cases per pattern, 379 linear brakes improved and nine worsened. Mean absolute error fell from 0.47083 to 0.46946×. Two glides worsened by at most 0.028×. Twelve exponential eases improved and 34 worsened (worst increase 0.276×, mean error 0.25510 to 0.25518×). Sixteen sinusoidal strokes improved and one worsened. These are synthetic inputs. Real finger behavior and listening remain open.

## Physical playback and early tempo on 083439e

2026-12-26, ARM64 macOS host. Source export 083439e matched committed HEAD. Native Debian 12 ARM64 build passed 1,203 unit tests and the build validation suite. Verified 513 files, reproducible repack, reinstall preservation and bundle SHA-256 `6a42959649d6e40f7f2d7d3e4b7c85f2e86f9bd714fe198bed46835a9734910e`. Installed runtime identity `3b5e77657e3a7c18f28bbcd3e7a78ca367237b2d1a2a8a6574902f1cb3056f1f`. All 16 protected files and launcher metadata matched at installation.

Physical GR-2, EMBER FULL combined view with VERTICAL LEFT monitors. One motor after reopen gave one interval above 20 ms in 9,301 frames (20.72 ms peak). Both motors ran 240.29 seconds at 59.943 FPS with a peak of 19.83 ms. Six Files cycles had two intervals above 20 ms in 719 frames, none above 33 ms. Four scripted dual-contact runs gave 59.943–59.944 FPS with one interval above 20 ms (21.57 ms) in 5,764 frames. Focus changes peaked at 19.86 ms in 960 frames. Zero output xruns, recoveries or clips throughout. Verified hold labels, tap controls, file cursor and scroll return. Restored playback and checked continuing PCM movement with diagnostics request removed, unchanged reports and ignored screenshot signal. Temporary staging removed.

Signed 75 mm arcs at 8 ms steps via launcher protocol bypassed the sensor. With precise inputs, 1× and 0.5× glides and brakes targeting 0 and 0.5× matched within 2e-8. Rounded reverse glides reached −0.745 and −0.248 versus −0.349 and 0 on 611a6f4. Forward glides remained +0.873 and +0.379. Rounded stops left +0.379 and −0.737 versus +1.198 and −1.400. Braking to half speed left +0.864 and −0.620. Physical feel and listening unverified.

Separate GR-2 process using the installed engine, synthetic stereo input and model ring enabled without inference. Alternating paired checks in 24 cases with diagnostics off matched all final native summaries. The 23 qualifying cases had median thread CPU 147.61 ms to early proposal versus 291.43 ms to the usual first region, 298.46 ms total with preview. Extra check median 5.64 ms across all 24. The same test on 611a6f4 with an external preview calculation gave 140.75, 279.21 and 285.61 ms. Absolute time varied between sessions. No overall throughput gain established. Excludes decoding, scheduling, model, UI delay and real-track accuracy.

## Show an early FILE tempo while scanning

2026-12-26, ARM64 macOS host. 1,203 tests passed, including weak and competing pulses, changed tracks, early withdrawal before model work, unchanged final votes, mirrored decks and tap overrides. Rebuilt 41 pages with 35 illustrations and 61 outline entries. Text bounds passed and page 11 was visually checked. Debian 12 ARM64 passed 466 focused tests. Across ten rates from 60 to 200 BPM and six synthetic conditions, the eight-second check offered 42 of 50 rhythmic readings, all within 2.5% of target, and none on ten silent inputs. Full native results at 16 seconds matched exactly on all 60 paired runs. Extra native check median 0.81 ms in the builder. Separate 312 short-clip cases gave no tempo below four seconds and all 168 longer readings within 2.5%. Synthetic evidence only. Real-track accuracy, instrument processing cost and time to visible BPM remain unverified.

## Measure and tune BPM input work on the physical GR-2

2026-12-26, ARM64 macOS host. All 1,201 host tests and 464 focused Debian 12 ARM64 tests passed. Direct frequency checks cover 64 hops. All 168 synthetic 4–15 second cases were within 2.5% and 144 shorter one-shot cases withheld a number. The tested optimized engine and current tuned compilation matched byte for byte.

On the physical GR-2, a separate low-priority process compared native tempo functions without opening streams or enabling app diagnostics. Generated PCM only. Discarded a paired initial FFT stage that saved about 1 ms per 16 s in the builder but was slower in 20 of 30 alternating physical input comparisons. Also left per-bin whitening and optimization level unchanged. Timings depended on how the library was built, so repeated the comparison with the installed engine and release-flag engine builds.

With 88 and 137 BPM, five synthetic signals per rate and two opposite library orders, the lag and unroll changes together lowered input thread CPU in 59 of 60 paired runs. Median milliseconds at 4/8/16 s changed from 66.66/134.01/266.88 to 65.43/130.42/260.68. Separate native results fell from 2.91/5.03/9.16 to 2.81/4.86/8.84. Candidate rows and summary bytes matched. These are isolated CPU times excluding decoding, model inference, scheduling and display. Removed temporary libraries. No musical accuracy or playback claim.

## Compare eight BPM lags per pass on ARM64

2026-12-26, ARM64 macOS host. 1,201 host tests and 464 focused Debian 12 ARM64 tests passed. Compared both correlation limits at 22 lengths with random, faint-tailed and silent signals against individual scalar sums. All 168 synthetic 4–15 second windows were within 2.5% and all 144 shorter one-shot clips withheld a reading.

Against a59b17e, 54 Debian ARM64 windows produced identical native summaries, candidate counts and rows. Three tempos, six signal types, 4/8/16 s. Median thread CPU per result for the five non-silent types in alternating ABBA order, five calls per block, fell from 0.740/1.324/2.411 ms to 0.480/0.858/1.523 ms. Median 16 s ingestion remained about 32 ms. No end-to-end timing, musical accuracy or hardware claim.

## Show failed BPM scans as RETRYING

2026-12-26, ARM64 macOS host. 1,201 tests passed. 138 focused tests passed on host and Debian 12 ARM64. Simulated failures retire a provisional tempo on the affected deck and its LIVE follower. The sampler publishes RETRYING without scheduling extra attempts. Verified existing bounded retry times, recovery, cancellation, guide detail, popup and badge width, and status text inside each monitor layout. No physical file failure induced.

Rebuilt PDF with 35 illustrated figures, 61 outline entries and 41 pages. Checked figure pixels and captions, text margins, contents destinations and bookmarks. Inspected draft pages 11, 17 and 23–25 including the revised encoder and tap steps. Draft hash 464ab1799259fbaff0670b19a327cf1e7a8d68206330b3b9c153f1491f6836b0 before the revision footer update. No owner walkthrough.

## Reduce residual spin after a steady approach

2026-12-26, ARM64 macOS host. 1,200 tests passed. Debian 12 ARM64 passed the tuned monitor checks, eight native-backed audio studies including 156 controller releases, and 84 motion tests. Against ac39d0f, the two braking patterns in the 32,400 rounded radius-lock cases (7,200 brake lifts) improved from 0.821 to 0.426× mean absolute error. Other patterns unchanged. Replaying the combined-size rounded arcs in software reduced forward/reverse residual spin from 1.198/1.400 to 0.379/0.737× on a brake to zero. A 0.5× target yielded 0.864/0.620× versus 1.801/1.245×.

Of 69,600 sinusoidal sweeps, all 724 changed releases above 1e-8 reduced error. No additional wrong signs. No changes in 6,144 step-downs. Of 10,800 exponential eases 664 changed, including 28 worse by up to 0.230×. RMS error at a 0.009 radian cell declined from 0.404 to 0.360×. No physical confirmation yet.

## Slow glides across pixel boundaries

2026-12-26, ARM64 macOS host. All 1,199 tests passed. Debian 12 ARM64 passed 83 focused tests and 156 native controller releases. A rounded controller replay at 13.3% zoom with radius lock moved the reverse 0.5× and 1× releases from 0 and −0.349 to −0.248 and −0.745. The forward magnitudes remained 0.379 and 0.873. Explicit stops stayed at zero. An unchanged UP without an intervening stationary MOVE still left 0.205 to 0.229× on a near-stop.

Against 611a6f4, 32,400 synthetic rounded lifts with radius lock covered 40/75/115 mm, five zooms from 12 to 40%, 240 angles with alternating direction, 8 ms reports. Mean absolute error at 0.5× fell from 0.301 to 0.246 and at 1× from 0.253 to 0.228. All 3,600 explicit stop tails stayed at zero. Of 3,600 near-stops ending with 1/0.5/0.1×, 27 acquired positive speed from zero. Mean residual rose from 0.0015 to 0.0040×. Two heavier braking patterns were unchanged. No change above 1e-8 on the prior 69,600 sinusoidal, 6,144 step and 10,800 easing comparisons. Physical confirmation pending.

## Physical playback and source tempo on 611a6f4

2026-12-26, ARM64 macOS host. Verified the committed source export and runtime for 611a6f4. Native Debian 12 ARM64 passed 1,198 tests and the build validation suite. Bundle 464eef36269b26f2cdecd6071657de2ef7919482f0d6cea51ee2d8c93f91b360 verified on the physical GR-2, 513 payload files, 16 protected files and launcher metadata unchanged across installation.

Physical isolated benchmark with synthetic input and the same alternating synchronous CPU test described below. Median per-block thread CPU time fell from 364.75 to 341.25 microseconds. The isolated process had low priority and no device streams. Dual-motor playback reported 858.9 microseconds in its separate timing counter versus 855.3 in the prior trial. No measured improvement in that counter.

Physical FULL, EMBER, vertical left monitors, both decks FILE. The first 3,780 frames stayed below 20 ms, followed by 5,460 frames with one at 20.08 ms. Both motors ran 240.24 seconds at 59.943 FPS, peak 19.94 ms. Six Files cycles had two of 719 intervals above 20 ms and none over 33. Four dual 100 Hz scripted scratch trials at 2/4/7 Hz had one interval above 20 ms in 5,765 frames, peak 20.31 ms. Zero output underruns, recoveries or clips.

Protocol releases at 75 mm with 8 ms reports. Exact 1× and 0.5× glides and brakes to 0× and 0.5× met targets in both directions within 2e-8. Adding one-pixel bounds produced magnitudes 0.753, 0.253, 1.082 and 1.557 versus 0.331, 0, 1.321 and 1.888 on ec1a129. Rounding projected points as well gave forward/reverse magnitudes 0.873/0.349, 0.379/0, 1.198/1.400 and 1.801/1.245. These scripted packets bypass the touch sensor. Focus changes, modal guards, hold labels and BPM and browser checks completed. Restored playback and controls. Removed test staging, confirmed absent diagnostics request, unchanged reports, ignored screenshot signal and advancing playback. No listening or owner acceptance inferred.

## Remove duplicate beat tracking from audio delivery

2026-12-26, ARM64 macOS host. All 1,198 tests passed. Debian 12 ARM64 passed 279 focused tests plus session I/O, core, recovery, USB cue, diagnostics, timing, session pipeline and legacy beat comparisons. Across 160 variable-sized blocks, the assisted source-only path matched serial compatibility output, stereo cue and both stems byte for byte with signed scratching, partial commits, changing routes and diagnostic toggles. Native LIVE analysis state matched on both decks after 450 input blocks. Verified capture, direct routing, accepted and rejected restores, unchanged input and discarding history.

In the ARM64 builder, alternated six runs per mode, each 2,000 dual-deck 128-frame blocks, using thread CPU time around both input appends, synchronous rendering and delivery. At -O2 -mtune=cortex-a72 the median of run means fell from 60.02 to 54.62 microseconds. The actual GR-2 uses different scheduling and may render in parallel. No hardware deadline or audio fidelity inference.

## Scratch releases with rounded touch coordinates

2026-12-26, ARM64 macOS host. 1,198 tests passed. Compared with ec1a129 using rounded projected 75 mm arcs at 17% zoom, 120 starting angles, 8 ms reports. Mean absolute release error in nominal speeds fell from 0.674 to 0.186 for 6× to 1× and 0.500 to 0.324 for 6× to 0.5×. The 2.5/1.5/0.5 brake to rest improved from 1.314 to 0.922. Explicit stops and 1/0.5/0.1 tails after a hard slowdown stayed at zero. Revised two uncertainty fixtures to distinguish unresolved total movement from resolved multi-step evidence. Retained the original widths as positive cases.

Against the same revision, 21,600 fixed and 48,000 uneven synthetic sinusoidal lifts showed no new wrong direction above 0.00001×. The fixed rounded subset dropped from 842 to 784 wrong signs in 10,800. Unrounded results unchanged within 1e-8. Across 6,144 step-downs no error increased. Of 10,800 exponential eases 56 got worse, at most 0.145× extra error. Mean square error declined overall. Debian 12 ARM64 tuned build passed monitor checks, eight native-backed audio studies and 82 motion tests. No new physical or listening result.

## Physical release and installation checks on ec1a129

2026-12-26, ARM64 macOS host. Pinned Debian 12 ARM64 passed 1,196 tests and native validation, including 156 release cases. Verified committed source and reproducible package. On the instrument, 44fac91a04e2e1e70c35ad775b93f50841ed7960905ba601fed74a71a322f2fa verified 513 payload hashes, 16 protected files and unchanged launcher metadata. Confirmed 400 shared read-only assets totaling 77,260,341 bytes with 6e646a2. Additional allocated file blocks totaled 26,787,840 bytes.

Physical GR-2, EMBER FULL combined FILE decks, VERTICAL LEFT. Two intervals over 20 ms in the first 3,841 frames, maximum 21.757 ms. None over 20 ms in the next 5,400. Both motors at 59.943 FPS for 14,404 frames with one interval over 20 ms. Six browser visits saw one such interval in 720 frames versus two in 719 previously. Four scripted dual scratch trials at 59.943 FPS had two in 5,769 frames. No intervals over 33 ms in these windows. Focus, held feedback, tap tempo and browser scrolling checks passed. Output xruns, recoveries and clips stayed at zero. Restored Deck 1 playing, Deck 2 focused and stopped, zoom compensation restored. Removed test request, confirmed no new reports or screenshot and advancing playback.

Scripted 8 ms contacts at radius 75, rim held and zoom compensation off, both signs. With precise coordinates and no cell bounds, four 6× steps and three steady 1× or 0.5× steps gave 1× and 0.5× respectively. Four 3× steps then 2.5/1.5/0.5× or 3/2/1× gave zero and 0.5× within 2e-8. Replaying the same coordinates with one-pixel bounds gave magnitudes 0.33055, 0, 1.32149 and 1.88843×, respectively. These are protocol inputs bypassing the sensor. No assertion about real finger precision or subjective feel.

## Reduce excess scratch momentum during sustained braking

2026-12-26, ARM64 macOS host. 1,196 tests passed. Debian 12 ARM64 passed 80 focused tests, the tuned controller, delivery and monitor checks including 60 pixel cases and 156 native release cases with exact momentum handoff and 0.000008607 worst PCM RMS error. Signed 8 ms steps of 3, 3, 3, 3, 2.5, 1.5, 0.5× previously gave 1.32149× at immediate lift. Without coordinate uncertainty they now stop within 0.00001×. A single speed drop and steps inside the uncertainty margin retain their prior prediction.

Synthetic comparisons with 16eae77 at a 1e-8 change threshold. Across 21,600 sinusoidal lifts, 3,538 improved and none worsened. At 3× peak and 1–10 Hz with exact positions, RMS speed error fell from 1.18013 to 0.98316×. With 0.006 rad cells it fell from 1.19206 to 1.12884×. For 48,000 more sinusoidal trials (seed 378, 0.8–11 Hz, peak 0.25–5×, 6–16 ms cadence with ±25% jitter, alternating lift guard, four cell widths), 4,997 improved and none worsened. The initial slope-only change could erase an easing glide. Final limits improved 2,456 of 10,800 exponential slowdowns without worsening the rest, preserving all 6,144 steady step-down results. These are development fixtures. Some simulated reversals still have the previous sign at lift, especially between sparse reports. No new direction is synthesized from braking.

## Preserve a slower steady stroke after braking

2026-12-26, ARM64 macOS host. 1,193 tests passed. Debian 12 ARM64 passed the tuned controller, delivery, recovery of motion after stops, monitor, 60 pixel and 77 focused checks. All 148 controller release cases matched native momentum exactly with worst PCM RMS error 0.000008607. Four 6× steps followed by three 1× steps at 8 ms spacing previously released at zero after a 6 ms gap. Both signs now keep 1× without cell uncertainty.

Against 748deea, 6,144 synthetic step-down trials across signs, 2/4/6/9× starting speeds, four slower targets, 3–5 final intervals, four cadences, four lift gaps and 0/0.003/0.006/0.012 rad cells. Absolute release error improved in 3,320 cases, none worsened at 1e-8 tolerance. RMS speed error with 0.006 rad cells fell from 0.66817 to 0.39535×. A first approach worsened 134 quantized sinusoidal releases. Accounting for uncertainty in speed and spread kept all 21,600 sinusoidal comparisons unchanged within 1e-8. These synthetic trajectories do not establish physical fidelity.

## Hold the highlighted bookmark through Operator release

2026-12-26, ARM64 macOS host. 1,191 tests passed. Debian 12 ARM64 passed 176 focused tests. Reproduced the old target change with OPEN, DELETE BOOKMARK and Shift+BOOKMARKS. All three now cancel when the highlighted path differs at release. Covered shifted OPEN and preserved unchanged-target confirmation. Previously, removal still required explicit confirmation. Rebuilt the final PDF after shortening the bookmark text to remove an orphan page. Inspected pages 5 and 32. 41 pages, 35 illustrations, 60 outline entries and passing bounds checks. No physical panel test for this change.

## Reuse unchanged Files slides and defer parent lookup

2026-12-26, ARM64 macOS host. 1,190 tests passed. Debian 12 ARM64 passed 122 browser, menu and control tests. The moving Files comparison also passed with offscreen GLES. Matched forced redraw pixels during loading, publication, navigation, selection, held feedback, Shift, deck and policy changes, a popup and its removal. Live background drawn on all 30 frames. Checked worker-only resolution on reopening and changed ancestor protection. Across eight alternating 96-frame groups per path with synthetic rows, a solid test background and software SDL, median thread CPU cost per entry frame fell from 1.890 to 1.503 ms. No physical timing inference.

## Physical playback and tagged WAV checks on 6e646a2

2026-12-26, ARM64 macOS host. Pinned Debian 12 ARM64 build passed 1,188 tests and the native suite. Verified source and reproducible package checks. Physical installation of 1f9dff73540832cc1accbbd2e77af8cf7e8ea20f1ca01e70a18239fb1382615a verified 513 payload hashes, 16 protected files and unchanged launcher metadata. First install from 7df6749 created 400 independent read-only files totaling 77,260,341 bytes.

Physical GR-2, EMBER FULL combined FILE decks, VERTICAL LEFT. Through 3,782 frames there were no intervals over 20 ms. The next 5,461 included one, peak 20.44 ms. Both motors produced 14,401 frames in 240.24 seconds at 59.943 FPS with one interval over 20 ms, peak 24.71 ms. Six browser visits had two intervals above 20 ms in 719 frames. Four scripted dual scratch trials yielded 59.943 FPS with two intervals over 20 ms in 5,765 frames. None above 33 ms in these windows. Focus changes, independent releases, motion guards, hold labels, tap feedback and browser scroll pixels passed scripted checks. Final output xruns, recoveries and clips all zero. Restored Deck 1 playing, Deck 2 stopped and focused. Removed test request, confirmed no new reports or screenshot and an advancing hardware playback pointer. No manual feel, listening or universal timing claim.

Separate low-priority CPU 0 process on the GR-2 with Cutglass active and diagnostics off. Alternated 12 trials per path and channel count for synthetic tagged 48 kHz PCM16. Median mono/stereo probe times were 16.815/26.366 ms with ffprobe and 0.974/0.596 ms directly. Four-second stereo float output starting six seconds plus 23 frames into mono/stereo input took 48.127/53.951 ms via FFmpeg and 2.258/3.165 ms directly. All output hashes agreed per input. Fixtures removed, process unchanged. These are isolated reader timings. End-to-end playlist adoption and BPM readiness remain unmeasured.

## Skip the unused neighboring filter on exact phases

2026-12-26, ARM64 macOS host. 1,188 tests passed. Debian 12 ARM64 passed the resampler, pickup, transition, scratch, shared session and recovery checks. All 128 phases and adjacent representable positions at four offsets matched the two-kernel path byte for byte in both directions. 8,064 clamped comparisons passed. Both spectral sweeps passed 732 passband and 312 alias cases apiece. The existing dual-ring transition differed from separate reconstruction by at most one PCM unit on 13 of 98,304 samples. Two rounds of seven alternating warm measurements, 576,000 stereo reads each, matched sums across six trajectories. Median thread CPU cost at unity on integer positions fell from 31.67 to 21.65 ns in round two. At a 0.3213-frame offset it rose from 31.64 to 31.84 ns. The other fractional trajectories added about 0.2 ns each. Builder microbenchmark only.

## Wake beat counters when their setting changes

2026-12-26, ARM64 macOS host. 1,188 tests passed. Debian 12 ARM64 passed 124 focused tests. With two simulated decks sharing a cached reading, a running sampler did one initial cleanup in 1.25 seconds disabled and handled 100 alternating display signals with correct readings and 101 total samples. Median signal-to-sample time on enabling was 0.058 ms, maximum 0.222 ms. Includes test instrumentation. Covers disabled file notifications, cleanup for retiring jobs, clearing stale capture age, and shutdown from sleep. Excludes real track analysis, display time and hardware input.

## Read tagged PCM WAV files without a decoder process

2026-12-26, ARM64 macOS host. 1,186 tests passed and the 41-page manual rebuilt. Debian 12 ARM64 passed the native file, cache, routing, boundary, queue, prefetch and pipeline suites, 185 focused tests and a follow-up 23 playlist and confirmation tests. Synthetic tagged and plain WAVs matched FFmpeg byte for byte for first and last samples, seeks, tempo chunks and raw and groove windows. Checked cancellation, invalid sizes, extra data, unsupported chunks, padding and header changes. Across 31 warm runs with synthetic tagged audio, median mono/stereo probe times were 2.65/4.75 ms through ffprobe versus 0.028/0.028 ms directly. Four-second reads at six seconds plus 23 frames took 4.91/6.87 ms through FFmpeg versus 0.209/0.333 ms directly. Builder results only.

## Reuse verified read-only assets across installations

2026-12-26, ARM64 macOS host. All 1,185 tests passed. The 21 bundle tests also passed on Debian 12 ARM64. In fresh temporary installations of d8ab65b followed by 7df6749, verified all manifest payload hashes for both versions. The second release shared 400 of 514 files (77,260,341 bytes) and additional allocated file blocks fell from 104,861,696 to 26,783,744 bytes, excluding directory overhead. Covered writable, altered, redirected and unsupported link fallback, release independence after unlink and rejection of an archive replaced between passes. Privileged in-place changes to a shared inode would affect all linked copies. Keep releases immutable. Physical storage savings unmeasured.

## Physical playback and BPM worker checks on 7df6749

2026-12-26, ARM64 macOS host. Debian 12 ARM64 passed 1,182 tests and the required native checks. Rebuilt the C++ tempo worker from the committed source using verified pinned headers and unchanged source-built runtime and model. Worker matched the separately tested executable. Package identity e6752d6c95b75db75b898b47133569f163b1c3beeae5a11e2f9c09c470752d72. Verified 513 installed files and unchanged hashes of 16 protected files and launcher metadata at installation.

Physical GR-2, EMBER FULL combined view with VERTICAL LEFT, launcher protocol. Initial 240 frames and next 3,600 stayed under 20 ms, peak 19.33 ms. On d8ab65b eight of the first 3,837 exceeded 20 ms. Refills were idle at frame 240, active again by 300 and settled by 1,860 vs 1,557 previously. Automatic BPM availability stayed unchanged on the saved pair. The next 5,401 frames averaged 59.943 FPS with one above 20 ms, peak 20.14 ms. Two motors ran 241.24 seconds at 59.943 FPS with one interval above 20 ms in 14,461, peak 20.25 ms. Six Files cycles had two over 20 ms in 719. Four dual scratch runs at 59.943–59.945 FPS had 0, 1, 1 and 0 in 5,769, peak rolling interval 21.15 ms. Focus changes had none in 961. Paired lift checks still gave zero or ±6× as expected. Hold labels, tapping and Files scrolling passed. No output xruns, recoveries or clips. Restored playback and compensation, removed test request and verified no report or screenshot response while playback advanced. This single startup comparison cannot attribute the difference to one change.

Separately ran each tempo worker at low priority on physical CPU 0 in alternating order with Cutglass still running and diagnostics off. Four 16-second synthetic requests per layout and revision. All 800 logits matched each time. Median wall time including pipes and inference for d8ab65b vs 7df6749 was 6.798 vs 6.665 seconds mono and 6.810 vs 6.708 seconds stereo. Ranges overlapped. This excludes decoder, analysis gating and UI, and cannot determine BPM accuracy or perceived wait. No instrument audio counters were collected during that separate comparison.

## Prepare BPM model input with fewer repeated calculations

2026-12-26, ARM64 macOS host. 1,182 host tests passed. Debian 12 ARM64 passed 97 tempo checks. The independent FFT recurrence differed by up to 4.01e-13 in complex double values on the builder, so the FFT test uses a 2e-11 absolute bound. The scalar resampling comparison still requires identical float features. All 102,400 features matched byte for byte against the prior build on each host across six synthetic channel layouts at both rates. Fourteen additional builder cases including impulses and quiet signals also matched. Mean CPU over three 16-second 48 kHz windows was 83.31 vs 29.79 ms for mono and 82.80 vs 37.55 ms for independent channels on the builder.

Recompiled the actual C++ worker against the same source-built runtime and model as d8ab65b. All 800 output logits per request matched byte for byte across three calls per version for each of mono, independent stereo, anti-phase, last-frame channel difference, one silent channel and silence. Median elapsed time including pipe transfer and inference went from 731 to 673 ms for mono and 712 to 670 ms for stereo. These timings exclude decoder, scheduling budget and display. They are builder results only.

## Reduce ring arithmetic at record boundaries

2026-12-26, ARM64 macOS host. 1,181 host tests passed. Normal and address/undefined sanitizer host runs and Debian 12 ARM64 matched the independent per-tap reference byte for byte in 8,064 clamped cases across all 64 banks, seven lengths and three placements, including a large source origin and poisoned unretained samples. Regular and dual builder runs passed 732 passband and 312 rejection cases each. Worst absolute gain error 0.1325 dB, residual −89.11 dBr and alias −89.71 dB. Also passed paired and dual banks, file boundary, pickups, transitions, phase, scratch, session and recovery tests.

Two Debian builder runs with six alternating batches per implementation at each length, 16,777,216 taps per batch, using the scalar reference as baseline. Median ns per clamped bank at 64 taps went from 101 to 95 in both runs. At 256 taps it went from 412 to 419 and 377 to 365. At 1,024 taps it went from 1,608 to 1,457 and 1,451 to 1,391. At 4,096 taps it went from 5,744 to 5,494 and 5,743 to 5,498. No measured audio deadline or xrun benefit yet.

## Read simple mono WAV files without a decoder process

2026-12-26, ARM64 macOS host. 1,181 host tests passed including mono odd and even lengths, every header byte changed individually and mismatched lengths. Debian 12 ARM64 passed the native file pipeline, cache, seek, routing, queue, prefetch and replacement checks plus 185 focused tests. Direct mono and stereo reads, analysis chunks and encoded groove bytes matched the pinned decoder with the full signed 16-bit range. Verified short reads, cancellation and no process launch. For synthetic mono data and warm native buffers, 30 alternating comparisons each matched exactly. Median read time fell from 5.008 to 0.181 ms per four-second window and from 6.407 to 0.341 ms per eight-second window. These are isolated builder measurements.

## Give the first performance frames a break from optional cache fills

2026-12-26, ARM64 macOS host. The physical 22cf511, 93c7926 and d8ab65b runs had 6, 6 and 8 intervals above 20 ms by the second sampled snapshot, with cache fills active. This association does not establish cause. 1,180 host tests passed. Debian 12 ARM64 passed the native file prefetch, session I/O, dual rendering, PCM recovery and session pipeline checks plus 365 unit executions including repeated tempo and timeline cases. A synthetic 48-second cache held at ten seconds of forward reserve and refilled at five seconds before the pause expired, with no epoch change. Tests also cover finite ends, short reverse history, both LIVE, a peer loading, gesture pressure and expiration. No timing improvement claimed pending hardware measurement.

## Physical playback and steady scratch releases on d8ab65b

2026-12-26, ARM64 macOS host. Debian 12 ARM64 completed 1,179 tests, native and pixel validation. Verified package identity 6b2d88d7e8fafe93a01586d3fab773d80ecbbab489d6caa9e3fd28d17309ac2b. Verified all 513 installed files and unchanged hashes for 16 protected files and launcher metadata at the installer boundary.

Physical GR-2 with scripted launcher input, EMBER FULL combined view and VERTICAL LEFT. Six intervals above 20 ms in the initial 238, two in the following 3,599, peak 24.51 ms. Over the next 90.09 s, 5,400 frames at 59.943 FPS peaked at 19.10 ms. Median rolling mean strobe preparation was 0.370 vs 0.367 ms on 93c7926. No gain established for this framing. Both motors ran 240.26 s at 59.943 FPS with one interval above 20 ms in 14,402, peak 20.51 ms. Six Files cycles had two in 719. Four dual scratch trials at 59.941 to 59.944 FPS had 0, 1, 1 and 0 in 5,763. Peak rolling window 21.42 ms includes the preceding transition. Focus changes had none in 961. Output xruns, recoveries and clips stayed at zero.

With compensation off, both signed 0.25, 6, 6 sequences stopped and adding a third 6× interval gave ±6.000000006× compared to ±7.628× previously. Accelerating 1, 3, 6 retained ±6.419×. Restored compensation. Paused lifts, restart, hold labels, tap feedback and file scrolling passed. Restored left playing and right stopped, removed the test request and verified no new reports or screenshot response while playback advanced. These are protocol checks. No human finger, listening or fader-wake acceptance inferred.

## Skip platter dots hidden by the split view

2026-12-26, ARM64 macOS host. 1,179 host tests passed. Host and Debian 12 ARM64 passed 912 lamp cases and 1,792 clipped batches. All retained vertices matched in order and every omitted triangle was outside the clip. On both offscreen GLES and software, 24 additional left/right pixel comparisons across the window and texture target matched the original scissored batch, including switching back at fixed angle. Also passed 456 assembly and vinyl cases per renderer and 58 focused tests. Builder CPU medians over six 1,200-angle batches using the same binding with full vs half width at x=512 and scale 1.7 fell from 21.02 to 11.85 µs for metal and 8.79 to 5.10 µs for pixel. At x=256 and scale 1.3 all dots remained visible, 18.66 vs 18.67 µs and 8.98 vs 9.50 µs respectively. This excludes SDL submission and physical GPU work.

## Hold the mix while the screen rests

2026-12-26, ARM64 macOS host. Reproduced a hidden change from 10000 to 10120 before wake, followed by a jump to 40000 on a duplicate wake sample. Tests now cover both endpoints, a wake within pickup tolerance, a crossing during wake, repeated input, guide inspection, deck switch, volume wake and slow fader motion. 1,179 host tests passed. Debian 12 ARM64 passed 116 rendering and guide tests and 90 saver and control tests. GLES checks covered guide pixels on both decks, 218 preview cases and 20 label checks. Rebuilt 41 pages and 35 figures with text bounds passing and inspected pages 13 and 41. No physical input or shared volume claims.

## Shorten decoder lead-in on 44.1 kHz PCM16 WAV

2026-12-26, ARM64 macOS host. 1,176 host tests passed. Debian 12 ARM64 passed the native file pipeline, decoder, routing, cache, seek, queue, prefetch and replacement checks plus 183 focused tests. Compared random PCM to full lead-in reads with the pinned decoder at seek boundaries and the tail. All 16 regression comparisons and 100 additional native pipe comparisons matched byte for byte. Across 40 four-second windows per channel layout, median mono read time was 13.26 ms before and 11.32 ms after. Stereo was 15.09 and 12.18 ms. Timings are local to the builder and include process startup. Other rates and multichannel WAV keep the prior path.

## Limit excess release speed after acceleration ends

2026-12-26, ARM64 macOS host. 1,176 host tests passed. Compared with 93c7926 across 4,608 synthetic cases covering both signs, three timing patterns, four absolute clock origins, two guard settings, two coordinate widths and three lift delays. Maximum absolute error against the final steady rate fell from 3.08× to under 0.000011×. All 1,008 constant or accelerating controls agreed within 4e-14×. Median host cost per guarded four-step release rose from 5.78 to 6.36 µs in seven sets of 4,000. Debian 12 ARM64 passed 75 focused tests, monitor checks, native controller, slow stroke, observer, short stroke, multitouch, queue delivery, rate probes and 136 releases with exact momentum handoff and worst PCM RMS error 0.000008607. These are synthetic inputs.

## Physical playback and lift checks on 93c7926

2026-12-26, ARM64 macOS host. Debian 12 ARM64 completed 1,174 unit tests and the required native validation. Verified package identity 6627d0b6ee6c2290bb5a7eccddcb7f11a78b66f672baf5632f5bdd6a00e59ad6. All 513 files verified on installation, with 16 protected files and launcher metadata unchanged.

Physical GR-2, launcher protocol, EMBER FULL combined view with VERTICAL LEFT monitors. Initial 179 frames had three intervals over 20 ms. Next 61.07 s had six in 3,661. Worst early interval 25.16 ms included 13.06 ms polling. Next 90.09 s at 59.943 FPS had none in 5,400, peak 19.09 ms. Both motors ran 240.29 s at 59.943 FPS, peak 20.68 ms, one in 14,404 above 20 ms. Six Files cycles had two over 20 ms in 719. Four approximately 24 s scripted dual scratches measured 59.943 to 59.944 FPS with 0, 0, 0 and 1 interval above 20 ms, peak 20.83 ms. Focus changes had none in 960. No output xruns, recoveries or clips. This comparison cannot isolate individual effects or prove constant frame pacing.

With zoom compensation off, scripted signed 8 ms steps at 0.25, 6, 6 times nominal speed released at zero in both directions. Adding a third 6× step released at ±7.628×. Accelerating 1, 3, 6 gave ±6.419×. Eight reversal sequences retained signed results. Restored compensation. Paused lifts, delayed restarts, grip and rim labels, tempo feedback and Files scrolling passed. Playback returned to left on and right stopped. Removed test request, verified reports stopped, screenshot signal ignored and playback pointer advancing. Scripted inputs and counters cannot verify listening quality or finger feel.

## Stop superseded playlist checks between files

2026-12-26, ARM64 macOS host. 1,174 host tests passed. Cancelling during the first identity lookup on a synthetic 512-track repeat stopped after one lookup, down from 512 at 5d7be7a. Partial ranges, full loops and superseded staging are covered. Debian 12 ARM64 passed the native file pipeline and related file checks. One new mutation fixture initially missed a same-length write within one filesystem timestamp tick. Changing its size made that case deterministic and the corrected case passed 100 repetitions, the 183 focused builder tests and a focused host rerun. Identity still uses device, inode, size and mtime, so writes preserving all four are undetectable.

## Reuse adjacent PCM16 WAV overlap

2026-12-26, ARM64 macOS host. 1,172 host tests passed. Debian 12 ARM64 passed the native file pipeline, decoder, routing, cache, seek, queue, prefetch and replacement checks plus 181 focused tests. For each WAV rate the pinned pipeline matched every stereo and groove byte across two forward steps, two reverse steps and a nonadjacent seek. In 24 timed adjacent reads per variant with synthetic audio, median read time with and without reuse was 12.090 vs 13.499 ms at 44.1 kHz and 0.336 vs 0.399 ms at 48 kHz. These measure builder reads only.

## Keep both deck faces in sync with the frame header

2026-12-26, ARM64 macOS host. 1,172 host tests passed. Before the fix a controlled mid-frame edit paired an EMBER header with PAPER decks and changed pitch, calibration, peer pan and monitor gain during paint. The regression now checks both focus directions, next-frame adoption, audio identity and prompt snapshot disposal. Debian 12 ARM64 passed 211 tests per software SDL and offscreen GLES backend including fader pixels, dialogs, readouts, control guide and multi-contact tracking, plus 60 monitor pixel cases. Fixture manual screens unchanged.

Two 25,000-frame runs per version with no SDL drawing. ARM64 builder median lock section grew from 1.04 to 3.42–3.46 µs, p99 from 1.17 to 3.58–3.63 µs. Total CPU per selection including the readout copy where needed rose from 2.60–2.62 to 4.62–4.73 µs. Host medians were 1.25–1.29 and 4.00 µs. No physical timing claim.

## Reduce beat processing during capture and output

2026-12-26, ARM64 macOS host. 1,171 host and 271 focused Debian 12 ARM64 tests passed, with native session, recovery, USB cue, diagnostics, I/O timing and session pipeline fixtures. The new native regression compares crossover state and band sums against indexed accumulation over 11,520 stereo frames. Synthetic capture and 45 RPM playback gave 90.03 and 121.58 BPM. Complete spectral analyzer bytes matched for 16 s each of noise, mono, opposite channels, left alone, right alone, quiet and silent PCM with whitening off and on on both systems.

Two ARM64 builder comparisons, six alternating runs of 12,000 whole two-deck commits per variant and case. With diagnostics off, median µs per commit fell from 4.69–4.71 to 2.35 for deterministic noise, from 3.91–4.70 to 2.26–2.34 for sparse pulses and from 2.82–3.06 to 2.18 for silence. Retained feature bytes matched after each run. Separate spectral ingestion for 16 s stereo noise went from 71.38 to 65.16 ms, digital silence from 11.16 to 11.55 ms. This comparison excludes physical ALSA writes and full deck rendering.

## Reject paired lift jumps after a slow start

2026-12-26, ARM64 macOS host. 1,171 host tests passed. Compared 3,456 synthetic three-step gestures with a small first interval then two equal 4–10× jumps over four clock origins, six cadences, both signs and three coordinate bounds. Accepted final jumps fell from 3,264 to zero. Decisions and fitted release speeds matched on 1,584 accelerating ramps, 1,152 steady strokes and 1,728 additional abrupt launches. One fixture previously produced 7.91× momentum from steps at 0.1×, 6× and 6×. The updated guard leaves that release stopped. No change with compensation on.

Debian 12 ARM64 passed 73 focused tests, 704 source-grid cases, waveform and 60 monitor pixel cases plus tuned controller, slow, observer, short stroke, multi-contact, delivery, rate and release suites. Thirty-two multi-contact comparisons had zero PCM difference. All 136 release handoffs matched native momentum with worst PCM RMS 0.000008607. These fixtures cannot establish fingertip realism.

## Physical playback and scrolling on 22cf511

2026-12-26, ARM64 macOS host. Debian 12 ARM64 build passed 1,170 tests and native validation including the simulated main output stall. Package SHA-256 687a2a816d24cd627c4f19dd7efd2deaef297d9f98c416817ef7e8d0c366a4ea. On the physical GR-2 all 513 installed files verified against db9cc725d1f4426c9aa0f850b73d6cb7992be00a28dac3327b2a7c6abc190127. Sixteen protected files and launcher metadata unchanged across installation.

Saved EMBER FULL combined view with VERTICAL LEFT. First 239 intervals had three over 20 ms. Next 3,600 in 60.07 seconds had three more, peak 31.70 ms, all six before the second sample. The longest overlapped a busy file worker with 13.89 ms presentation and 9.5 ms display CPU. Both cache workers reached 88 jobs by 30 s. Next 5,401 intervals in 90.10 s averaged 59.943 FPS, peak 18.85 ms. Fewer early long frames than 71b1b38 but a higher maximum. One comparison cannot establish a lasting gain.

Launcher protocol on the instrument. Both motors for 240.23 s gave 14,400 intervals with three above 20 ms, peak 21.38 ms and mean main audio CPU 853 µs per block. Six Files cycles gave 720 intervals with one above 20 ms. Four dual scratch runs of about 24 s each averaged 59.943–59.944 FPS with 0, 1, 0 and 0 above 20 ms, peak 22.99 ms. Focus changes gave 960 intervals with none over 20 ms. Signed restart and eight reversal checks passed. Three hold labels and tap feedback matched. In Files, dragging up 62 pixels and back moved the cursor 0 to 1 to 0 with no selection. All 280 first-row stripe pixels remained lit and none of the second stripe lit after the first drag. Parent hint matched before and after. Restored automatic tempo, zoom compensation and left motor only. No output xruns, recoveries or clips. Removed the diagnostic request, confirmed reports stopped and screenshot signal ignored while the playback pointer advanced. No physical fault injection or listening conclusions.

## Recover from a main output that accepts no frames

2026-12-26, ARM64 macOS host. A fixture accepting 17 frames then returning zero or EAGAIN reached the five-second failure guard before the change. The final regression mixes zero, EAGAIN and EINTR. With diagnostics off, the worker samples monotonic time only every 16 unsuccessful attempts. After a second from the first such sample it closes the output and follows the existing interruptible reopen delay. Successful partial writes reset the timer. The fixture observed one reopen, one block rendered and committed, exact pending tail length and bytes, one recovery and zero reported xruns. Passed with address and undefined-behavior sanitizers on the host. All 1,170 host tests passed. Debian 12 ARM64 passed 242 focused tests, I/O, core, recovery, USB cue, diagnostics, timing and session pipeline fixtures including real ALSA null PCM interruption handling. No intentional physical fault injection.

## Let fully cached file workers sleep

2026-12-26, ARM64 macOS host. 1,170 host tests passed. Two synthetic fully resident decks made 94 background status calls in 2.5 s before and zero after. Both versions woke on each of 120 alternating mode edits and joined cleanly. The deterministic worker check covers failed retirement cleanup, outstanding mode intent, loading and queue readiness. Debian 12 ARM64 passed 181 focused tests, format decoding, native file engine, cache, scratch boundary, deck routing, publication, pipeline, prefetch, replacement and four queue runs. No measured instrument timing or power claim.

## Scroll Files and Bookmarks directly by touch

2026-12-26, ARM64 macOS host. All 1,169 host tests passed. Debian 12 ARM64 passed 229 focused tests per SDL software and offscreen GLES backend and 60 monitor pixel cases. Drag tests cover reversing to the initial row, both list bounds, highlight removal, independent release and cancellation, tapping after a drag, and Shift on a bookmark scrolled away by Operator. Manual rebuilt with 41 pages, 35 illustrations and passing bounds. Reviewed the playlist walkthrough page. No physical input claim.

## Stop idle Phones polling without delaying route changes

2026-12-26, ARM64 macOS host. 1,166 host tests passed. Debian 12 ARM64 passed 241 focused tests plus session I/O, core, recovery, USB cue, diagnostics, I/O timing and session pipeline fixtures. Exercised identical settings, route changes during sleep, gain adjustment and shutdown. A simulated gain reader and device list counted calls for 2.5 seconds per route after 120 ms warmup. With cue off or disconnected, gain calls fell from 73 or 77 to zero, native status polls from 73 or 77 to two. Connected gain calls were 75 before and 74 after. Discovery ran twice in every window. These counts establish reduced idle work only. No physical Phones test.

## Pair the last FFT bins and skip a silent channel

2026-12-26, ARM64 macOS host. 1,165 host tests and 456 focused Debian 12 ARM64 tests passed. The direct spectrum regression now spans 38 overlapping windows covering isolated left and right input, channel transitions, polarity and silence. All 168 synthetic 4–15 second one-shot readings were within 2.5% and all 144 shorter clips withheld a reading. No change to confidence rules or model.

Compared complete native state with 71b1b38 after eight seconds of deterministic stereo, mono, opposite channels, left only, right only, quiet and silent input with whitening on and off. Matched byte for byte on both systems. Two Debian ARM64 runs alternating four variants and reversing order gave median thread CPU for independent stereo ingestion of 36.09–36.76 ms before and 35.33–35.49 ms after. Isolated left or right fell from 37.52–37.86 to 30.09–30.46 ms. Silence varied from 4.57–5.68 before to 5.59–5.61 after. These are isolated analysis costs excluding decoding, inference and display.

## Physical playback and Files on 71b1b38

2026-12-26, ARM64 macOS host. Debian 12 ARM64 source build passed 1,165 tests and the native build checks. Package SHA-256 30b0cf1f5868bc3bbe02ac7d43dcd81cdbceebdd5767f639fdfc37c45cc9547b. Physical GR-2 verified all 513 files against c4eead149893fea4ef508077cdce7ca0d85f450637f603a23ccf15d172ca772e. Sixteen protected files and launcher metadata unchanged across installation.

Saved EMBER FULL combined view with VERTICAL LEFT. First 238 intervals had four over 20 ms, followed by 13 in 3,597 over 60.06 s, peak 27.23 ms. Same combined count as e8aa4bb. Nine occurred in the first second after the initial sample. Three trace events included one long presentation and two with work on both file and display threads. No causal attribution. Cache workers reached 87 and 88 jobs by 30 s. Next 90.14 s averaged 59.943 FPS with two over 20 ms, peak 21.24 ms.

Launcher protocol on the instrument. Both motors for 240.26 s gave 14,402 intervals, five over 20 ms, none over 33 ms. Mean audio CPU about 857 µs per block. Six Files cycles gave 719 intervals, two over 20 ms. Four simultaneous scratch runs of about 24 s each averaged 59.943 FPS with 3, 5, 2 and 1 over 20 ms, worst 22.08 ms. Focus changes gave 961 intervals with none over 20 ms. Signed restart and eight reversal checks passed. Screen samples matched three hold labels, tap feedback, all 280 first-row stripe pixels and the parent hint. No output xruns, recoveries or clips. Restored automatic tempo, zoom compensation and left motor only. Removed diagnostic request, confirmed reports stopped and screenshot signal ignored while the playback pointer advanced. No listening or hands-on judgment.

## Give tight frames room between optional file reads

2026-12-26, ARM64 macOS host. 1,165 host tests passed. Debian 12 ARM64 passed 180 focused tests, format and decoder checks, native file engine, cache, scratch boundary, routing, publication, pipeline, prefetch, queue and replacement fixtures. The new regression checks each pressure source, threshold equality, repeated deferral, expiry and independence from the tempo file cooldown. Stationary and moving fixtures filled both directions in three and four jobs respectively. No instrument gain inferred.

## Clearer Operator focus and hints in Files

2026-12-26, ARM64 macOS host. 1,164 host tests passed. Debian 12 ARM64 passed 215 checks per backend with software SDL and offscreen GLES, including browser, modal and guide coverage, plus 60 monitor pixel cases. The manual rebuilt with 41 pages, 35 illustrations and passing text bounds. Browser screenshot uses fixture files. Physical legibility remains open.

## Keep repeat buffer writes outside the audio lock

2026-12-26, ARM64 macOS host. 1,162 host tests and 179 focused Debian ARM64 tests passed. File engine passed with and without address and undefined behavior sanitizers. Cache, publication, routing, pipeline, boundary, prefetch, queue and replacement checks passed. The new unlock probe checks both read modes through two full cells and a partial tail. A replacement on the second lock rejected the stale read and left that destination cell untouched.

Isolated Debian ARM64 timing. Fifty runs per condition after two warmup runs, 245,760 stereo frames per read, 480 measured lock spans per run including clock overhead. Alternated repeat and tempo calls with fresh anonymous pages or previously written pages. Median per-run 99th percentile for repeat holds fell from 1,167 to 167 ns on fresh pages and from 250 to 167 ns on warm pages. Median whole-copy time increased from 357 to 401 µs fresh and from 109 to 144 µs warm. Output bytes matched. These tests had no competing audio thread and do not measure xruns or frame pacing.

## Reduce repeated work on fader input

2026-12-26, ARM64 macOS host. 1,162 host tests and 338 focused Debian ARM64 tests passed alongside session I/O, core, recovery and pipeline checks. A seeded 25,000-packet comparison against e8aa4bb matched per-event pickup, previous and applied values, mix, guide state, wake and latest commands across deck changes. Both versions recorded 7,660 and 6,853 command calls for the respective decks. New tests include wake consumption, 96 individual steps, out-of-range values and volume-only reports. Median host CPU time per dispatch over thirteen groups of 8,192 messages fell from 2.445 to 1.851 µs idle, 2.474 to 1.872 µs during slow movement, 2.656 to 2.063 µs moving, 1.912 to 1.773 µs during inspection and 1.528 to 1.223 µs for volume only. Synthetic routing with stub audio excludes socket reads, decoding and contention. No inference about physical startup spikes.

## Physical reversal checks and playback on e8aa4bb

2026-12-26, ARM64 macOS host. The source archive matched e8aa4bb. Native Debian 12 ARM64 passed 1,161 unit tests and the required native and pipeline checks. Repacking reproduced the same bytes. Verified all 513 installed files against identity d0d1b459e1651a025b38d6c2bac30b0d878a21d59bd3f9a0a33731007d301980. All 16 protected files and launcher metadata remained unchanged across installation.

Physical GR-2, EMBER FULL combined, VERTICAL LEFT, PHONO III, 72-frame period and 288-frame output buffer. Seven of the initial 237 frames exceeded 20 ms. Next 60.09 seconds averaged 59.894 FPS with ten of 3,599 above 20 ms and a 26.32 ms peak. On 4d216d5 the corresponding counts were two and seven. In both runs sampled increases in that minute coincided with cache decode or encode and deferred tempo work. This does not isolate a cause or demonstrate short-loop reuse on this material. Next 90.09 seconds averaged 59.943 FPS with zero of 5,400 above 20 ms and a 19.92 ms peak. Both motors averaged 59.943 FPS over 240.29 seconds with two of 14,404 above 20 ms and a 20.77 ms peak. Audio CPU averaged 885 µs per block. Six Files cycles had three of 721 above 20 ms. Four scripted dual scratch runs at 59.943–59.944 FPS had 2, 1, 2 and 0 above 20 ms with a peak of 22.17 ms. None of the 960 focus frames exceeded 20 ms.

Launcher-driven physical checks on stopped Deck 2 with the rim held, compensation temporarily off, 75 mm radius and 8 ms timestamps. A 3× stroke followed by one or two reverse 1× movements and a single spurious forward jump released at reverse 1×. Two jumps after a one-step reversal preserved the reverse direction at 0.212×. Three return movements produced 3× in the original direction. Mirrored signs matched. Net position change was zero. Restored compensation. Paused lifts, six delayed restarts, independent contacts, hold readouts, RPM and Tap Tempo passed. Final xruns, recoveries and clips all zero. Restored AUTO and original motor states, cleared staging and diagnostic request, confirmed reports stopped and screenshot signal ignored while the PCM pointer advanced. No human touch or listening inference.

## Keep lift spikes separate from an earlier spin

2026-12-26, ARM64 macOS host. 1,161 host tests passed. In a targeted synthetic sweep over two clock origins, four report periods, two directions, three prior speeds, three reverse speeds, one or two reverse intervals, three return speeds and two cell widths, 3,072 of 3,456 first or second return spikes were accepted or caused a wrong-way release on 0825b3b. Zero did with the fix. All 1,728 three-step return spins remained signed and within 1e-5 of command. Tests cover cumulative reversal, subcell movement, both scratch response modes and one to five contacts. The manual build passed.

Debian 12 ARM64 passed 72 focused tests, source-grid and waveform checks, 60 monitor pixel cases and native controller, slow stroke, observer, short stroke, multi-contact, delay, rate and release suites. All 136 release handoffs passed with worst PCM RMS 0.000008607. These synthetic tests do not establish physical feel.

## Block transfers for stereo tempo analysis

2026-12-26, ARM64 macOS host. 1,158 tests passed. Debian 12 ARM64 passed 184 focused tests, file engine and file cache. The new scalar comparison checks complete native history after fourteen chunk sizes, with and without whitening. A separate regression rejects NaN and both infinities in every lane of six sizes without advancing a pending feature tick. Existing model snapshot, wrap, reset and tempo fixture checks passed.

Debian ARM64 isolated comparison against 014619c with the model ring enabled. Twenty-four alternating pairs after two warmup pairs per case. For eight seconds of antiphase stereo, median thread CPU ms fell from 27.869 to 25.606 in one push, 27.174 to 25.947 in 24,000-frame pushes and 32.744 to 31.222 in 128-frame pushes. Mono medians fell from 20.091 to 18.600, 19.966 to 18.715 and 23.133 to 21.278. Silence also improved. Final candidates, summaries and chronological 16-second PCM snapshots matched byte for byte. Isolated validation changes had mixed timing. The committed combination includes block transfers. No decoder, inference, capture locks or instrument timing in these benchmarks.

## Reuse verified cycles inside short loop refills

2026-12-26, ARM64 macOS host. 1,156 host tests and manual generation passed. Debian 12 ARM64 passed 178 focused tests, file engine with and without address and undefined behavior sanitizers, cache, scratch boundary, routing, publication, pipeline, prefetch, queue and replacement checks. Reuse occurred in 18 of 20 synthetic periodic windows. The scalar single-sample tails stayed on the full path. Exact bytes matched, including changed final samples, mismatched initial filter history after an impulse and twelve decode phases spanning both sides of the short-clip memo limit. Nonfinite input failed.

Isolated Debian ARM64 comparison with 4d216d5 using identical synthetic stereo input and the tuned build flags. Ten alternating pairs after two warmup pairs per period. For a four-second output with one second of preroll, median thread CPU ms changed from 9.298 to 2.063 at a 24,000-frame period, 10.282 to 5.866 at 96,000 and 10.470 to 7.773 at 132,413. At 190,004 frames the full path took 10.430 versus 10.384 previously. Nonrepeating input took 10.491 versus 10.463. Output bytes matched each time. This isolates encoding only, without physical playback or decoding.

## Physical playback and scratching on 4d216d5

2026-12-26, ARM64 macOS host. The source export matched 4d216d5. Native Debian 12 ARM64 passed 1,156 unit tests and the required native and pipeline checks. Repacking was byte reproducible. Verified all 513 installed files against identity 1c39194e577a1f94de876687742b7314a9a4a71200cb9885f2642b840ff42d13. Hashes of 16 protected files and launcher metadata were unchanged across installation.

Physical GR-2, saved EMBER FULL combined view with VERTICAL LEFT, PHONO III, 72-frame period and 288-frame output buffer. On reopening, two of the first 239 frames exceeded 20 ms. The next 60.07 seconds averaged 59.927 FPS, seven of 3,600 above 20 ms with a 25.72 ms peak. Early samples included cache decoding, encoding and publication with tempo work deferred. The following 90.09 seconds averaged 59.944 FPS with zero of 5,400 above 20 ms and a 17.93 ms peak. Median reported mean display CPU time was 8.113 ms versus 8.351 on 1e64842. With both motors enabled the next 240.31 seconds averaged 59.939 FPS, eight of 14,404 above 20 ms and a 28.34 ms peak. Reported audio CPU cost was 882 µs per block versus 849 previously. These runs differ in workload and do not establish an overall CPU improvement or isolated decoder performance.

Launcher-driven checks on the physical unit. Six Files cycles had two of 719 intervals over 20 ms. Four dual scratch runs at 59.943–59.944 FPS had 3, 1, 1 and 0 over 20 ms, peak 22.33 ms. The focus run had none in 960. Independent releases, paused lifts, six signed restart speeds within 5e-12, all three hold label pixel checks, RPM and Tap Tempo passed. Final output reported zero xruns, recoveries and clips. Restored AUTO and original motor states, removed staging and the diagnostic request, confirmed reports stopped and screenshot signal ignored while the PCM pointer advanced. No listening or hands-on judgment inferred.

## Group pitch scale drawing on both decks

2026-12-26, ARM64 macOS host. 1,156 host tests passed. Debian 12 ARM64 passed 133 focused tests each on software SDL and offscreen GLES, plus 60 monitor pixel cases. The new comparison covers 19 schemes, both sides, fractional origins, negative zero, small zoom, restricted capacity and rejected geometry, using a contrasting test shape in place of the texture. Rendered pixels match individual commands. Host medians over five groups of 3,000 calls for warmed submission preparation with stubbed flush and blit, in µs at 1.3 px/mm, fell from 9.87 to 1.24 for EMBER, 5.18 to 1.48 for TECHNO and 7.70 to 1.54 for ARCADE. At 0.84 px/mm EMBER fell from 9.34 to 5.48. No device performance inference from these timings.

## Skip fully settled stereo EQ blocks

2026-12-26, ARM64 macOS host. 1,155 host tests and manual build passed. Both host and native Debian 12 ARM64 passed scalar and paired EQ tests. Each compared 512 blocks per setting against the full recurrence, including late right-channel impulses, changes of type, nonzero histories and ramps. With neutral mids 367 blocks skipped, with a deep cut just three because residual state remained. All output and state bytes matched. An isolated ten-pair host timing of 20,000 calls per run measured median CPU time per 128-frame stereo block of 2.726 to 0.068 µs at rest and 2.727 to 2.727 µs with a tone. These are host EQ costs only. Debian also passed 239 focused tests and native DJ EQ session, stem, session I/O, core, recovery and pipeline checks. Physical audio and timing still need a grouped run.

## Control reference organized by task

2026-12-26, ARM64 macOS host. 210 focused tests passed for controls, session routing, feedback, opacity, popup timing, source tempo, grip, cue markers and USB cue. Checked the panel lights against session_controls, popup behavior against button_feedback, settings_ui and popup_time, and DIGITAL fade against engine.c. The manual build passed text bounds and illustration checks with 60 outline entries. Inspected the rendered contents, feedback table and USB cue page. No physical test was required for the text changes.

## Physical checks on 1e64842 and reuse of BPM scan buffers

2026-12-26, ARM64 macOS host. 1,155 tests passed. Debian 12 ARM64 passed the six-rate WAV, AIFF, FLAC and MP3 decoder suite, native file and queue tests and 178 focused checks. Verified complete stereo block equality, cancellation, source replacement, retained cache and independent decoder buffers. A 15-second loop retained its opening across two reads while a 16-second file reused storage.

After the instrument run, compared the candidate decoder in a separate low-priority process against the installed decoder on 17 seconds of synthetic 48 kHz stereo PCM16 in an anonymous file. All bytes matched. Ten interleaved runs each gave median 20.195 to 16.949 ms for the direct reader and 179.950 to 181.771 ms via external decoding. Median longest gaps between polls by a second thread sleeping 250 µs were 6.087 to 2.323 and 5.126 to 4.212 ms respectively. The earlier fresh-mapping prototype slowed both paths. These are sample preparation and scheduling observations only. They do not measure tempo accuracy, user input latency or a causal link to frame spikes.

**Physical GR-2, preceding revision 1e64842.** Tuned Debian 12 ARM64 build with verified cached tempo components passed 1,152 tests and native validation. Verified package 7bbbfbd9daa1a63a847c73daccff0f7936fa111f42e4070adef29df8ab7ef76d, all 513 installed files and unchanged hashes of 16 protected files and launcher metadata at installation. Used launcher-driven input in EMBER FULL combined view with vertical left monitors, two FILE decks, PHONO III and 72/288 output.

- Two of the first 239 intervals exceeded 20 ms, then seven of 3,600. One 31.04 ms frame included 29.09 ms drawing and 10.12 ms display CPU. The next 90.10 s averaged 59.9435 FPS, peak 18.63 ms, with none of 5,401 above 20 ms. Compared to ebbd9a1 in that settled window, median rolling mean stream polling went from 0.230 to 0.182 ms and strobe preparation from 0.406 to 0.391 ms. Strobe p95 rose from 0.715 to 0.750 ms. No overall smoothness improvement established.
- Both motors averaged 59.935 FPS over 240.26 s with nine of 14,400 intervals above 20 ms and none over 33.3 ms. Peak 26.77 ms, main audio CPU 849 µs per block. Six Files cycles had three intervals over 20 ms. Four 24 s dual scratch trials averaged 59.943–59.945 FPS with 1, 2, 5 and 1 intervals over 20 ms and a peak of 23.32 ms. Focus changes peaked at 19.85 ms.
- The twelve paused releases with the rim held returned to the starting position as a group. Six 105 mm restarts followed a 21 ms pause with 8 and 24 ms movement intervals, including reversals. The latest release timestamp matched the final event in every case. The signed speed sent to the engine matched the zoom-compensated request within 0.000000000005×. Verified hold label pixels, pitch return, RPM readouts, tap messages and restoration of AUTO.
- No output xruns, recoveries or clips. Removed staging and diagnostic request, confirmed reports stopped, screenshot signal ignored and playback advanced. These were scripted gestures. The release values describe the command sent to audio and do not establish tactile feel or measured acoustic response.

## Keep a scratch restart independent of the preceding stroke

2026-12-26, ARM64 macOS host. 1,152 tests passed. In 2,592 synthetic restart gestures, 2,016 previously missed the requested release speed by more than 0.000001×. All passed after the change with maximum absolute error below 0.000000002×. Travel, samples, cell bounds and held path velocity matched exactly. Covered both directions, 21–30 ms pauses, 7–10 ms restart intervals followed by 24–30 ms delayed reports, three lift shifts and two clock origins. Checked both the initial and revised positions of a shared grip at the same timestamp.

Eight of twelve added controller cases failed before the change. All passed after it on host and Debian 12 ARM64. The tuned builder passed 136 full-controller releases with exact native momentum handoff and worst synthetic PCM RMS error 0.000008607. Also passed 24 paused and 12 unpowered lifts, 64 motion and grip tests, mapped queue and native controller, slow, observer, short stroke, multi-contact, rate and monitor suites. A separate session run passed 228 focused tests and native recovery, core and pipeline checks. Test-only deck reports now copy the most recent release speed, timestamp, motion age and cadence. Verified collection disables and clears this information. Real touch behavior and listening remain open.

## Copy stream state directly for display frames

2026-12-26, ARM64 macOS host. 1,151 tests passed. Debian 12 ARM64 passed 228 focused tests and session I/O, core, recovery and two-deck pipeline checks. Reused a deck state through analog, USB, OTHER, USB and analog routes. Confirmed capture readings clear for OTHER and shared output data, stream activity and error counters remain correct. Six interleaved runs of 10,000 two-deck status copies per route pair took median 8.60–9.21 µs with generated names and 5.48–5.84 µs with explicit fields. Native status bytes matched. This excludes audio lock waits and SDL.

## Physical checks on ebbd9a1 and moving platter dots

2026-12-26, ARM64 macOS host. 1,150 tests passed. Debian 12 ARM64 passed the native lamp, graphics, light, vinyl and curvature tests, including 912 assembly cases and 4,752 curvature comparisons. Added shared diagonal, opacity and capacity guards. The focused run initially lacked lighting fixtures. Reran native checks with both files and 56 unchanged Python checks with the complete project fixtures.

The tuned builder compared 6,144 batches from the original and revised implementations across 12 scales, four projections, 64 signed phases and both default and assembly lighting. All 336,307,536 bytes including counts matched. After 32 warmups, 3,000 moving batches in each order averaged 32.99–33.06 versus 23.97–24.06 µs at scale 0.8, 27.77–28.04 versus 18.12–18.32 µs at 1 and 1.3, and 23.53–23.89 versus 15.21–15.31 µs at 1.75. Excludes SDL and instrument rendering.

**Physical GR-2, preceding revision ebbd9a1.** Tuned Debian 12 ARM64 build with verified cached tempo components passed 1,150 tests and native validation. Verified package bf62cc1b8c581f735503e6195d63c4f8b855330d0125dedc3f456a85d919a977, all 513 installed files and unchanged hashes of 16 protected files and launcher metadata at installation. Used launcher-driven input in EMBER FULL combined view with vertical left monitors, two FILE decks, PHONO III and 72/288 output. Diagnostic mode reported valid main PCM delay.

- Seven of the first 298 intervals exceeded 20 ms, with another seven in 3,602. The following 90.09 s averaged 59.943 FPS with no intervals above 20 ms in 5,400. Median rolling p95 wall times were 1.47 ms chassis, 1.02 pressing, 0.71 strobe preparation, 0.51 strobe submission and 1.14 remaining deck details. These percentiles need not coincide.
- Both motors averaged 59.943 FPS over 240.26 s with five of 14,402 intervals over 20 ms, peak 21.78 ms. Main thread audio CPU averaged 853 µs per block. Six Files cycles had two intervals above 20 ms, peak across the trace 25.19 ms including 13.98 ms presenting.
- Four dual scratch runs of about 24 s averaged 59.944, 59.898, 59.944 and 59.944 FPS with 1, 5, 2 and 0 intervals above 20 ms, peak 24.81 ms. Focus changes peaked at 19.37 ms. Rechecked grip, pitch, all 12 paused lifts with the rim held, hold labels, RPM readouts and tap messages. All paused lifts settled at zero speed with exact paired return. Restored AUTO and the initial motor states.
- No output xruns, recoveries or clips. Staging and diagnostic request removed. Playback advanced, reports stopped and screenshot signal was ignored. This run did not independently trace driver calls after switch-off, test USB cue hardware, force a tempo scan handoff or establish listening quality or finger feel.

## Stop polling PCM queue delays outside test sessions

2026-12-26, ARM64 macOS host. 1,150 tests passed. Debian 12 ARM64 passed 227 focused checks, native session I/O, core, recovery, USB cue, diagnostics, I/O timing and the two-deck application pipeline. The fake driver received no delay calls in 4,000 attempts with collection off. Checked all four delay fields with collection on, disabled collection inside a query on each stream and verified that no stale result survived. Serial and assisted PCM comparisons and cue drift tests passed. The alternate standalone engine test path is unchanged. No physical timing or audio benefit inferred.

## Reuse the other deck’s buffered samples during a BPM scan

2026-12-26, ARM64 macOS host. 1,150 tests passed. Debian 12 ARM64 passed 175 focused tests plus the native file and queue suite. Simulated a handoff between eight-second blocks and checked local-first lookup, cancellation before peer access, and each worker’s original pipe and priority on a double miss. With two separate native handles, an empty first cache and a populated second cache, every sample matched a separate decode of 17 seconds of synthetic 44.1 kHz stereo WAV and FLAC.

On the builder, six interleaved trials per path measured median sample preparation time of 35.291 ms for WAV and 28.187 ms for FLAC on a local miss, falling to 1.286 and 1.348 ms with a peer hit. Excludes estimator work and instrument playback. No change to confidence rules or evidence grouping.

## Batch MIX badges and separate deck drawing times

2026-12-26, ARM64 macOS host. 1,149 tests passed. A warmed loop preparing both badges in EMBER with Deck 2 selected, clearing the batch between badges and excluding SDL calls, took a median 6.19 µs before and 3.08 µs after (six interleaved runs of 20,000 pairs each). This is command preparation only. A mocked clock verified per-frame addition across two deck draws and no artwork clock reads when disabled on the tested path.

Debian 12 ARM64 passed 132 focused tests each on software SDL and offscreen GLES, plus 60 monitor pixel cases. Badge pixels matched direct text and rectangle drawing across every theme, focus and limiter state at three batch capacities. Existing rendering rejection and fallback checks passed. The new times include any SDL work deferred to the measured call. Pressing time includes existing surface measurements. Attribution of physical frame spikes and overall FPS impact remain open.

## Physical checks on eda9d8e and partial file refills

2026-12-26, ARM64 macOS host. 1,147 tests passed for the partial refill follow-up. Debian 12 ARM64 passed 174 focused tests plus the native file pipeline, cache, engine, publication, routing, scratch boundary, prefetch, queue and replacement checks. Twelve variable WAV and FLAC refills matched independent reads in every raw and encoded byte, including one remaining frame and incomplete lookahead. All four refills of the 17 s fixture used direct buffers. Before the fix a nine-frame loop in a five-frame staging buffer returned zero samples and rotated its memo. Verified three phases with one decode per track. This reduced capacity is synthetic.

**Physical GR-2, preceding revision eda9d8e, December 25–26.** Tuned Debian 12 ARM64 build with verified cached tempo components passed 1,145 tests and native validation. Verified package identity ab122b7c8423795384619022263de0aab3fc0937c48fab96e6b6cbe71bd4b516, all 513 installed files, unchanged hashes for 16 protected files and unchanged launcher metadata at installation. Used launcher-driven input, EMBER FULL combined view, vertical left monitors, two FILE decks, PHONO III and 72/288 output.

- Two of the first 239 frames exceeded 20 ms. Six of the following 3,602 exceeded 20 ms, peak 23.95 ms. The next 91.09 s averaged 59.943 FPS with no intervals above 20 ms in 5,460.
- Both motors ran 240.26 s at 59.939 FPS, eight of 14,401 above 20 ms and none above 33.3 ms. Main output thread averaged 852 µs CPU per block. The 26.38 ms frame included 12.31 ms artwork and 3.06 ms monitor work. That association alone cannot identify a cause. Six Files cycles had three intervals over 20 ms in 719.
- Four dual scratch runs of about 24 s each averaged 59.943–59.945 FPS with 2, 3, 4 and 2 intervals over 20 ms, peak 22.70 ms. Focus changes peaked at 19.96 ms. With Deck 2 unpowered and its rim held, both directions at 55, 75 and 105 mm with 21 and 50 ms pauses settled at zero speed. Maximum absolute travel error was 2.014 frames or less and the paired strokes returned exactly. All three hold labels matched every sampled glyph cell. Verified pitch return, RPM popup and BPM changes, tap range messages and return to AUTO.
- Zero output xruns, recoveries and clips through the run. Removed staging and the diagnostic request. Reports stayed unchanged, screenshot signal was ignored and playback advanced. No inference about listening quality, finger feel or guaranteed frame rate.

## Decode staged playback windows directly

2026-12-25, ARM64 macOS host. 1,145 tests passed. Debian 12 ARM64 passed the native file, cache, scratch boundary, publication, routing, pipeline, prefetch, queue and replacement checks plus 195 unit tests. Twenty staged WAV and FLAC windows matched every raw and encoded byte of independent reads, including partial preroll, joined tracks, repeat and seven remaining frames. Verified cancellation between tracks, fresh tail padding and actual buffered publication.

A development pass on the physical GR-2 used anonymous synthetic stereo PCM16 at 48 kHz, warm pages and ten interleaved trials per path, including encoding. Median milliseconds for independent reads and direct staging were 74.38 and 74.31 at the start, 81.48 and 74.47 at a join, 37.88 and 37.54 near the end, 78.66 and 77.97 in a loop. All bytes matched. These are isolated window timings before the final guard refactor. They exclude adoption, real storage latency and output playback.

## Identify simultaneous vinyl and rim holds

2026-12-25, ARM64 macOS host. 1,144 tests passed. Checked all four running and contact combinations against the next source label. Debian 12 ARM64 passed 108 checks per SDL backend and 60 waveform pixel comparisons. No new drawing pass or change to touch routing. Rebuilt 41 pages with 35 illustrations and 52 outline entries. Inspected the new source-rendered transport bar and page 6 after shortening the exercise to keep the waveform explanation on the same page. Text bounds passed. No new hardware run.

## Physical checks on 3c289e4 and paused lifts near the label

2026-12-25, ARM64 macOS host. Verified the 3c289e4 source archive, native Debian 12 ARM64 validation with 1,144 tests and native suites, reproducible package and local reinstall. Physical installation matched all 513 runtime files against identity `d6f95e1981b03ec34e3e1abffeb2c5ddb3d72ac1a0534f2e40cceeb14bfa56d8`. All 16 protected files and launcher metadata matched at installation.

Physical GR-2 with EMBER FULL, VERTICAL LEFT, PHONO III and 72/288 output. Six of the first 238 frames exceeded 20 ms. Another four over the next 60.07 seconds, with a sampled maximum of 23.05 ms across startup. The following 91.14 seconds averaged 59.944 FPS with all 5,463 frames under 20 ms. Both motors ran 240.36 seconds at 59.943 FPS with two intervals above 20 ms, peak 21.66 ms and mean main audio CPU 866 µs per block. Six Files cycles averaged 59.86 FPS. Four 24-second scripted simultaneous scratches averaged 59.943–59.944 FPS with 2, 2, 1 and 1 intervals over 20 ms. Sampled maximum 21.80 ms. Median sampled p95 input dispatch ranged from 4.36 to 4.59 ms. No intervals over 33⅓ ms in these windows. No reported output xruns, recoveries or clips. Focus, modal, independent release, signed travel, pitch, speed and tap prompt checks passed and AUTO was restored.

Launcher-driven Deck 2 lifts with motor off at 75 mm, eight 0.023-radian steps spaced 8 ms apart and a 0.001-radian final shift after 21 or 50 ms. Without holding the rim, the platter coasted with signed residual velocities of 0.0049–0.0171× in magnitude. This did not isolate release speed. A first repeat stopped on an incorrect test assumption that no contact should remain during a rim hold. Cleanup ran. With a verified independent rim hold, both signs ended at zero speed. Absolute position errors were 1.637 and 0.136 source frames at 21 and 50 ms respectively, with zero net displacement. Verified all contacts released, diagnostics off, screenshot signal ignored and playback pointer advancing.

Subsequent local change only. A 55 mm synthetic movement at 13.3% zoom exposed a residual 0.01045× handoff after 50 ms when preceding coordinate cells overlapped. Host passed 1,144 unit tests. Debian 12 ARM64 passed 63 motion tests, the 124 native release checks and 12 earlier unpowered lifts. All 24 new combinations of 55, 75 or 105 mm, both directions, both gaps and rim held or free requested the expected travel and handed off zero velocity. Tracking stayed within the reported cell. Only the free platter coasted. Rebuilt 41 pages with 34 illustrations and passing text bounds. Inspected the revised page 6 exercise.

## Keep expired scratch momentum from returning at lift

2026-12-25, ARM64 macOS host. 1,144 tests passed. Compared release with and without spike protection over 4,032 synthetic cases with expired momentum, prior rates ±1× or ±6×, 6–12 ms steps, three source clock origins, gaps up to 52 ms and angular changes of ±0.001 or ±0.003 radians within overlapping cells. The previous estimator returned nonzero speed in 1,608 cases with maximum magnitude 0.933×. The revised estimator returned zero throughout. On the next one to three positive 0.75× steps mean absolute speed error fell from 0.301× to below 1e-8×. Additional tests cover negative restarts, same-time finger updates, unchanged travel, steady sparse changes and the exact cell boundary.

Debian 12 ARM64 passed 63 motion tests, the 704 grid cases, waveform checks and eight native controller and delivery scripts. All 124 release cases handed off velocity exactly, with worst synthetic PCM RMS error 0.000008607. The pixel check initially used a stale scratch runtime without the new geometry binding. Reran against current modules and all 60 comparisons passed. Generated gestures do not establish physical feel.

## Keep waveform headers and geometry in sync

2026-12-25, ARM64 macOS host. All 1,142 tests passed, including opposite mode changes during horizontal and vertical reads. Debian 12 ARM64 passed 93 checks per SDL backend and 60 scrolling comparisons per backend with no changed stable pixels. The two bindings returned identical counts and vertex bytes. The native session core, I/O, recovery, pipeline and 273 focused tests passed.

An isolated low priority Python process on the GR-2 called the installed geometry function with synthetic alternating peaks. Only this bounded arithmetic call changed binding. At 412 columns under artificial Python contention, p95 over 6,000 calls per binding dropped from 71.8 to 45.6 µs. At 1,024 columns it fell from 366.8 to 80.8 µs but the single largest sample rose from 2.92 to 3.37 ms. Uncontended medians at 412 columns were 18.0 and 17.7 µs. This does not identify the cause of the earlier 11.2 ms monitor stage or demonstrate an improvement to full application FPS or input response.

## Explain startup motor state before the first load

2026-12-25, ARM64 macOS host. Checked the motor arguments in session_core.h, the restore path in session_app.py, the exchange in file_deck.py and the session_pipeline.py assertions. The earlier physical 8b69498 restart reported Deck 1 running and Deck 2 stopped with Deck 2 focused. No new device test. Rebuilt 41 pages with 34 illustrations and 52 outline entries. Text bounds passed and pages 3 and 35 were visually inspected.

## Reduce BPM analysis work during digital silence

2026-12-25, ARM64 macOS host. 1,141 tests passed, including a signed-zero reference that forces FFT processing through gaps of 2,049, 7,919 and 48,000 frames. Verified identical analyzer state after sound returned, with and without whitening. The rebuilt manual passed text bounds on 41 pages with 34 illustrations. Inspected the page 11 rendering and extracted appendix text. Debian 12 ARM64 passed 447 focused tests. The synthetic timing sweep returned all 168 expected readings from four through fifteen seconds within 2.5% and no reading in 144 shorter fixtures.

Isolated physical GR-2 comparison using synthetic eight-second inputs, two pairs in both orders per whitening setting. The entire native analyzer state matched byte for byte for every input on the instrument, builder and host (host compared the silence branch before the final power initialization change). Old and new median thread CPU ms on the instrument were 47.04 and 30.55 for silence, 90.18 and 81.47 for very quiet mono with gaps, 125.39 and 124.12 for very quiet mono without gaps, 180.88 and 179.87 for mono, 251.36 and 250.35 for opposite polarity, 251.17 and 249.16 for stereo. Small differences in active material may be noise. No device audio access or production diagnostics.

Separately, on installed 8b69498 before this change, measured an isolated first FILE estimate using generated 16-second 44.1 kHz stereo percussion, an empty tempo cache each time and a fully populated playback ring. Three alternating timed pairs per tempo after warmup. Median ms from scan entry to first nonempty publication, fresh decoding then playback cache reuse, were 543.9 and 251.0 at 90 BPM, 580.9 and 284.9 at 120 BPM, 622.2 and 320.6 at 156 BPM. Final estimates and confidence matched in every pair. The first eight seconds alone lacked direct pulse agreement at 90 and 120 BPM. Retained the existing preview rules. This excludes initial loading, budget waits and display time. Real recordings and competing loads remain open.

## Physical playback and scratch checks on 8b69498

2026-12-25, ARM64 macOS host. The committed source archive matched HEAD. Native Debian 12 ARM64 passed 1,140 unit tests and the required native and packaging checks. The runtime package reproduced byte for byte and passed a local reinstall. Physical installation verified all 513 files against identity `0b578959a0ea54e5886a73362b9ddc45a0b725e5706545f339eac11745beca3d`. All 16 protected files and launcher metadata matched at the installer boundary.

Physical GR-2 with saved EMBER FULL, VERTICAL LEFT, PHONO III and 72/288 output. Four of the initial 239 intervals already exceeded 20 ms when sampling began. The next 60.07 seconds averaged 59.927 FPS with eight more over 20 ms and a sampled maximum of 25.61 ms. That frame included 11.2 ms of monitor drawing during Deck 2 publication. The next 90.08 seconds averaged 59.943 FPS with none of 5,400 intervals over 20 ms. Automatic tempo pairs can contain a missing BPM. Presence of both pairs cannot establish readiness or a cold analysis time.

Launcher-driven checks on the physical instrument ran both motors for 241.26 seconds at 59.943 FPS with two intervals over 20 ms, sampled peak 21.56 ms and mean main audio CPU 845 µs per block. Six Files cycles averaged 59.864 FPS. Four dual scratch runs of about 24 seconds each averaged 59.944, 59.943, 59.943 and 59.943 FPS with 0, 2, 2 and 3 intervals above 20 ms. Peak 23.26 ms. No intervals over 33⅓ ms in these windows. No reported output xruns, recoveries or clips. These trials cannot attribute differences between builds to either optimization.

Scripted focus changes, independent releases, pitch and speed checks passed. Deck 2 alternated between 87.7 and 118.4 BPM while Deck 1 showed NO BPM during the speed test. The four tap prompts matched expected pixels. Applied 120 BPM and restored AUTO. Removed staging and the diagnostic request. Reports stopped, screenshot signal was ignored and the same playback stream advanced. Hand feel, listening and end-to-end cold BPM timing remain open.

## Reuse retained audio for BPM analysis

2026-12-25, ARM64 macOS host. All 1,140 unit tests passed. Debian 12 ARM64 passed 193 focused tests plus file engine, retention, boundary, routing, publication, pipeline, prefetch, queue and replacement checks. Cached stereo WAV and FLAC matched the separate scan byte for byte across 17 seconds at 44.1 kHz, including a simulated miss after eight seconds. Tests also cover repeat policies, cancellation, stale epochs and file replacement during a copy. The native worker rechecks retention and epoch every 512 frames and touches fresh destination pages outside the lock.

On the physical GR-2 a low priority isolated process used the candidate reader and test engine with no device I/O for playback. Five alternating timed pairs followed one warmup pair per synthetic PCM16 WAV. Each scan covered 17 seconds. Chunk digests matched throughout. Median preparation time in ms for ordinary and candidate scans respectively was 230.810 and 15.320 at 44.1 kHz mono, 235.609 and 14.418 at 44.1 kHz stereo, 96.814 and 15.455 at 48 kHz mono. The 48 kHz stereo fixed-layout case used the same direct reader on both sides (12.033 and 12.332). Forcing a cache copy there had taken 15.955 versus 13.433 in an earlier comparison. Temporary inputs and test engine removed. No change to production diagnostics. The measurements exclude cache fill and model inference. They do not measure display latency, playback contention or BPM accuracy.

## Let input and drawing continue during decoder launch

2026-12-25, ARM64 macOS host. All 1,139 host tests passed. Debian 12 ARM64 passed the native file, cache, seek, queue, prefetch, replacement, routing, transition, session, I/O and recovery checks, plus 192 and 222 focused tests with overlap. Added checks for descriptor closure, literal arguments, missing executables, timeout, cancellation during launch and while reading an incomplete sample, descriptor counts and exact decoded output. The native path requires glibc close-from spawn actions and Python and kernel process descriptor support. Each decoder reader owns its child through reap. Cancellation signals only its pinned process descriptor.

Two c613da8 frames above 25 ms in the early window coincided with Deck 2 decode. They had 9.6 and 9.9 ms display CPU against 30.02 and 26.24 ms elapsed between presentations. The trace cannot identify a sole cause.

On the physical GR-2 a separate low-priority probe started the packaged decoder with the version flag 72 times per method in alternating pairs. A second thread on another core waited 0.65 ms between samples. During launches, median longest gap was 2.611 ms with the Python subprocess path versus 0.999 ms with the new worker path. The largest observed gaps were 4.802 and 1.612 ms. Median launch duration rose from 2.495 to 2.774 ms. No audio devices or app diagnostics were opened by the probe. It does not measure video frames or decoding under storage pressure.

## Physical playback, scratch and tap checks on c613da8

2026-12-25, ARM64 macOS host. The verified Debian 12 ARM64 build passed 1,139 tests and native validation. Installed runtime 366fb8593ae158bd86ac34ac0c2a8c3902b864c6d899534f5fec9f5ec6ab643e on the physical GR-2. All 513 files verified, 16 protected files and launcher metadata unchanged across installation. Used scripted launcher inputs with combined EMBER FULL, VERTICAL LEFT, both FILE decks, PHONO III and 72/288 output.

| Protocol workload | Seconds | FPS | Intervals over 20 ms | Sampled peak ms |
| --- | ---: | ---: | ---: | ---: |
| Left motor early | 60.06 | 59.911 | 12 / 3,598 | 30.02 |
| Left motor settled | 90.09 | 59.943 | 0 / 5,400 | 18.50 |
| Both motors | 240.28 | 59.943 | 4 / 14,403 | 21.46 |
| Six Files cycles | 12.01 | 59.865 | 2 / 719 | — |
| Dual scratch 1 | 24.07 | 59.944 | 0 / 1,443 | 19.94 |
| Dual scratch 2 | 24.07 | 59.942 | 4 / 1,443 | 22.12 |
| Dual scratch 3 | 24.06 | 59.943 | 1 / 1,442 | 21.32 |
| Dual scratch 4 | 24.04 | 59.944 | 0 / 1,441 | 19.54 |
| Focus switching | 16.02 | 59.944 | 0 / 960 | 19.44 |

No interval above 33⅓ ms in these windows. Main audio CPU per block averaged 567 µs in settled single-motor playback and 870 µs with both motors, versus 594 and 926 µs in the previous run. Comparisons include run variation. Zero output xruns, recoveries or clips. Signed dual gestures, independent release, grip, focus and pitch checks passed. The badge and lane followed both RPM cycles between 87.7 and 118.4 BPM.

Deck 2 read five taps at 180 ms as too fast and four at 2.1 s as too slow. Seven taps at 200 ms gave a 300 BPM draft. Eight at 500 ms gave 120 BPM. All four prompts matched every sampled glyph cell. Applied 120 BPM and restored AUTO. Verified the former motor states, removed staging and disabled diagnostics. The request was absent, reports unchanged, screenshot ignored and playback advanced in the same process. Scripted inputs do not establish human gesture feel, specific restart speed under a finger, listening quality or accuracy on music.

## Run both PHONO pickup channels together on ARM64

2026-12-25, ARM64 macOS host. All 1,139 host tests passed. The host pickup suite passed at O2 and with address and undefined behavior sanitizers. The existing chronological test failed on the unchanged host baseline because Clang fused only the scalar reference multiply and add. Separate statements now retain exact equality against the chronological reference at O2. Added an independent scalar circuit comparison across 8,192 input frames, all eight phases and both channels with overload, partial wet mixes, quiet tails and one-sided input. Debian 12 ARM64 passed the pickup, transition, phase, scratch, session core and recovery checks, waveforms, monitor pixels and eight controller scripts. A separate generated stereo probe matched all 393,216 frames byte for byte within each build across wet values 0, 0.5 and 1.

Physical GR-2, low-priority isolated serial session probe pinned to CPU 0, without audio device access or application diagnostics. Four runs per build alternating in pairs. Each case measured 64 blocks of 128 frames after warmup. The median of mean thread CPU times in milliseconds is shown below. The final source reproduced the candidate session probe binary byte for byte. All seven stereo speed pairs matched PCM checksums for DIGITAL, PHONO II, PHONO III and switching one or both pickups between DIGITAL and PHONO III.

| Serial workload | 1× both before / after | ±11.73× before / after | ±63.83× before / after |
| --- | ---: | ---: | ---: |
| DIGITAL | 0.218 / 0.218 | 0.929 / 0.917 | 3.348 / 3.345 |
| PHONO II | 0.678 / 0.641 | 1.514 / 1.477 | 3.963 / 3.942 |
| PHONO III | 0.871 / 0.786 | 1.816 / 1.724 | 4.182 / 4.096 |
| Switch one | 0.814 / 0.738 | 1.792 / 1.706 | 4.661 / 4.547 |
| Switch both | 0.756 / 0.697 | 1.774 / 1.717 | 5.199 / 5.085 |

The 2.667 ms serial CPU budget was also exceeded at ±31.71× in PHONO III and both switching tests. This excludes live scheduling, device delivery and the parallel helper. Listening and physical touch remain separate.

## Steadier tapped BPM and clearer range feedback

2026-12-25, ARM64 macOS host. All 1,139 host tests and 225 focused Debian 12 ARM64 tests passed. Added synthetic checks for timestamps up to 1 billion seconds, debounce and reset limits, both BPM endpoints, an isolated late final tap, an interior outlier and the pad prompts. Regenerated the 41-page manual with 34 illustrations and 52 outline entries. Text bounds passed and page 11 was visually checked after shortening the instruction to keep all steps together.

Compared with f156ea4 on the host. A seeded simulation used 500 runs each for 75, 90, 120, 150 and 180 BPM, 4, 8 and 13 taps and independent Gaussian timestamp jitter of 5, 10, 15 and 20 ms. All twelve groups had lower RMS error among ready estimates with unchanged ready counts. At 10 ms the RMS error in BPM changed from 1.525 to 1.453 at four taps, 0.688 to 0.541 at eight, and 0.383 to 0.258 at thirteen. These are aggregate results over generated timings. A particular tap series can still be less accurate. No automatic detection, motor or audio behavior changed.

## Fit release momentum from the latest restart

2026-12-25, ARM64 macOS host. All 1,136 host tests passed. Debian 12 ARM64 passed 69 focused tests, the monitor grid, waveform and 60 pixel cases and eight controller and motion scripts. The host and Debian controller fixtures passed 124 releases, including 48 new restart cases, with exact velocity handoff and worst synthetic PCM RMS error 0.000008607. Twelve unpowered lifts retained zero handoff with independent rim and coast behavior.

A stationary report between two 1× strokes in the same direction previously gave 0.512× at immediate lift after one fresh 10 ms step. The new fit gave 1×. Across 3,888 constructed restarts at 8, 10 and 12 ms, absolute error exceeded 0.05× in 1,776 cases before and none after. In a separate controller probe with rounded 800 × 480 coordinates, mean absolute speed error fell from 0.309× to 0.029× across 144 same-direction restarts. The 36 reversal cases stayed at 0.041×. These are synthetic inputs. They cannot establish sensor noise, finger response or delivered audio quality.

A deliberate flick above 2× with only one or two new intervals after a stop can be suppressed by the lift guard. Three coherent new intervals restore fast momentum. The held path and audio queue are unchanged.

## Physical playback and scratch checks on f6c442c

2026-12-25, ARM64 macOS host. Verified the Debian 12 ARM64 build after 1,134 tests and native validation. The source and runtime passed the release audits. Runtime identity d70c5f9b9ca6de27cff55c6cb12c972f1db8a1c76d7ebc3d5a91c350123c2c63. The installer verified 513 files on the physical GR-2 and preserved the hashes of 16 protected files and launcher metadata. Reopened through the launcher with EMBER FULL, VERTICAL LEFT, combined view, PHONO III, 72-frame period and 288-frame output buffer.

| Physical protocol workload | Seconds | FPS | Intervals over 20 ms | Sampled peak ms |
| --- | ---: | ---: | ---: | ---: |
| Left motor early | 60.06 | 59.894 | 8 / 3,597 | 30.41 |
| Left motor settled | 90.08 | 59.943 | 0 / 5,400 | 19.48 |
| Both motors | 240.23 | 59.943 | 6 / 14,400 | 21.53 |
| Six Files cycles | 12.01 | 59.864 | 3 / 719 | — |
| Dual scratch 1 | 24.04 | 59.941 | 2 / 1,441 | 22.04 |
| Dual scratch 2 | 24.09 | 59.942 | 1 / 1,444 | 20.20 |
| Dual scratch 3 | 24.02 | 59.944 | 0 / 1,440 | 19.34 |
| Dual scratch 4 | 24.07 | 59.943 | 2 / 1,443 | 21.09 |
| Focus switching | 16.02 | 59.944 | 0 / 960 | 19.28 |

No interval above 33⅓ ms in these windows. Zero output xruns, recoveries or clips. Main audio CPU during dual playback averaged 926 µs per block versus 985 µs previously. This comparison includes run variation. Scripted contacts moved both decks in both directions and released independently. Grip, pitch and focus checks passed. The lane and badge followed two 33⅓ to 45 RPM cycles between 87.7 and 118.4 BPM. Restored the original motor states, cleared staging and disabled diagnostics. Verified the request was absent, reports unchanged, screenshot ignored and playback advancing in the same process. This run does not establish sustained frame guarantees, physical finger behavior, listening quality or accuracy on annotated music.

## Process adjacent FFT bins together in the BPM worker

2026-12-25, ARM64 macOS host. All 1,134 host and 442 focused Debian 12 ARM64 tests passed. A new analytic check covers all 1,024 positive frequency bins with asymmetric impulses on a wrapped window. In the native synthetic sweep the 168 cases from 4 to 15 seconds were within 2.5% of the generated rates. All 144 shorter cases returned no estimate as intended.

An isolated low-priority physical GR-2 process compared four implementations, alternating forward and backward twice per whitening setting on eight-second generated windows. The complete analyzer state matched byte for byte within each comparison on the instrument, Debian 12 ARM64 and the host. Median thread CPU in ms over the eight runs per signal (whitening off and on combined) for the former and retained pair loops was 247.84 to 238.04 for stereo, 176.33 to 171.63 for mono, 248.44 to 238.81 for opposite polarity, 122.58 to 118.41 for quiet mono and 45.75 to 45.33 for silence. Grouping more pairs did not help. An earlier separate final-stage variant yielded little additional benefit and was omitted. The timing excludes file decode, periodicity search, model inference and display. No app diagnostics or audio devices were used by the probe.

## Keep large folder sorting interruptible

2026-12-25, ARM64 macOS host. All 1,133 host tests and 95 focused Debian 12 ARM64 tests passed. New coverage checks stable ordering of case-folded names across batches, cancellation while preparing and merging, and navigation to another folder while a merge is paused. Regenerated the 41-page manual and checked text bounds.

An isolated low-priority process on the physical GR-2 sorted synthetic names with mixed directories and Unicode, checking every result against the former stable sort. The second thread waited 0.5 ms between samples. Times in ms are medians of seven runs, including the median of each run's longest interval between samples.

| Rows | Old sort | New sort | Old longest gap | New longest gap |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 0.99 | 0.94 | 1.51 | 1.31 |
| 1,024 | 4.75 | 9.30 | 5.26 | 2.69 |
| 8,192 | 52.77 | 91.41 | 25.49 | 4.70 |
| 32,768 | 239.40 | 406.09 | 133.52 | 6.59 |

This covers sorting in memory. Directory I/O, retiring old lists, cancellation cleanup, display pacing and audio delivery were outside the measurement. The installed app stayed on ef7fe33 with diagnostics off.

## Reduce repeated motor and pickup work during playback

2026-12-25, ARM64 macOS host. All 1,130 host tests passed. Debian 12 ARM64 passed the native mechanics, engine, PHONO fit and phase, scratch quality, monitor grid, waveform and 60 pixel cases, eight controller and delivery scripts, file cache, pipeline, replacement, routing, prefetch and queue checks, session core, I/O, recovery and pipeline plus 88 and 222 focused Python tests (overlapping). On each platform a separate comparison against ef7fe33 matched every output float, platter and record velocity and position at block boundaries across 1,843,200 stereo frames including pickup changes, edge fades, signed strokes, pitch, bend, grip, mass and braking.

On the physical GR-2 an isolated process rendered generated FILE data with a 96-track layout, six 72-frame blocks and one 48-frame block per 10 ms. No audio devices or app diagnostics were opened by the probe. Median thread CPU ns per stereo frame over eight runs per binary, alternating four variants forward and backward, 76,800 frames per case. Columns show ef7fe33 and the retained version, then the same comparison with optional scratch prediction.

| Pickup and motion | Before | After | Before with prediction | After with prediction |
| --- | ---: | ---: | ---: | ---: |
| DIGITAL motor | 687.41 | 608.65 | 769.57 | 702.14 |
| DIGITAL signed strokes | 853.34 | 796.18 | 1056.18 | 998.97 |
| PHONO III motor | 3043.78 | 2927.59 | 3010.89 | 2896.19 |
| PHONO III signed strokes | 3375.53 | 3313.66 | 3615.76 | 3577.72 |

Strokes switched between ±1.125× every 160 ms. All eight rolling checksums over stereo float bits matched across variants. A separate shortcut for locked motion increased PHONO III scratch cost in this comparison and was discarded. Generated groove values exercise compute cost only. These measurements do not establish end-to-end playback deadlines, sound quality or scratch feel.

## Physical playback and popup checks on ef7fe33

2026-12-25, ARM64 macOS host. Host and native Debian 12 ARM64 passed 1,130 tests each and the package audit passed. Both saved lists passed the media-root check before shutdown and reopened. Verified all 513 installed files against runtime 50dfb63c591b04ca41433ffad1b3a861b74b9c2918adc1b6ac81197218f2ba93. The installer preserved all 16 protected files and launcher entry.

Physical GR-2 with scripted launcher input, EMBER FULL combined view, VERTICAL LEFT, two FILE sources, PHONO III and 72/288 output. Left motor only, first 60.12 s averaged 59.91 FPS with 7 intervals over 20 ms, then 91.12 s averaged 59.94 FPS with 1 of 5,462 over 20 ms. Both motors over 240.29 s averaged 59.943 FPS with 5 of 14,404 over 20 ms and sampled maximum 22.10 ms, mean main audio CPU 985 µs per block. Six Files cycles averaged 59.86 FPS. Four dual scratch trials of about 24 s each gave 59.944 / 59.943 / 59.902 / 59.946 FPS and 1 / 1 / 7 / 1 intervals over 20 ms, sampled peak 24.30 ms. No intervals over 33⅓ ms in these samples. Five traced events over 25 ms had zero contacts, maximum 28.92 ms. The two builds both had seven intervals over 20 ms in the third scratch trial. This comparison cannot isolate the effect of guide submission.

Guide, independent release, focus, signed grip and pitch restoration checks passed. The full-opacity speed popup had higher measured glyph contrast for the requested 45.00 or 33.33 RPM than the alternative in all four captures, alongside matching 118.4 and 87.7 BPM badge and lane readings. The fader strip was hidden. This run does not verify its new titles, fractional popup opacity, large-library timing, musical accuracy or scratch feel. Zero output xruns, recoveries and clips. Restored playback and checked request absent, report timestamps unchanged, screenshot ignored and playback pointer advancing.

## Move playlist path resolution off the input thread

2026-12-25, ARM64 macOS host. All 1,130 host tests passed. Compared 657b3a4 and this handler on a temporary folder with 1,024 empty files, no decoder running and an idle request queue. Median elapsed time from 15 calls for 16, 128 and 1,024 paths fell from 0.372 / 3.025 / 30.653 ms to 0.004 / 0.010 / 0.054 ms. This measures request submission only. Verification, decoding and cancellation of an existing decoder can still take time.

Blocked path resolution in a worker test and verified the input call returned and the metadata lock remained available. Redirecting the confirmed path outside the allowed tree failed before decoding. A cached track moved outside with a link back and unchanged inode was also rejected on append. This is path validation at probe time, without a claim of continuing filesystem isolation after that point. Debian 12 ARM64 passed native session IO, core, recovery and end-to-end session checks, 269 focused tests, file engine, cache, routing, pipeline, publication, prefetch, queue and replacement checks plus 93 focused tests. Physical large-library performance remains open.

## Separate file titles and track numbers in the fader strip

2026-12-25, ARM64 macOS host. Host passed 1,128 checks including widths of 9–27 characters, distinct long take names, uppercase expansion, queue and error feedback. A host test with a long queued title in VERTICAL LEFT, two visible lower bars, no monitors and drawing calls stubbed, measured 33.01 to 15.87 µs median thread CPU per draw in nine batches of 1,000. The 16-entry line cache avoids repeated text wrapping. Debian 12 ARM64 passed 106 checks per software and GLES test configuration plus 60 stable monitor comparisons. Reviewed synthetic lower bar pixels, both regenerated manual images and the 41-page manual build with 34 illustrations and passing text bounds. No hardware FPS claim.

## Keep performance popups legible and limit translucent copies

2026-12-25, ARM64 macOS host. Host passed 1,127 tests. Reviewed synthetic track, queue and blocked input screens. Covered an input change between selecting a popup and changing render targets, an 80-character routing error and a queued filename exceeding 200 characters. Debian 12 ARM64 passed 88 tests per software and GLES backend, including comparison against full-layer pixels for nine popup types at 44.5% and full opacity, plus 60 stable monitor cases.

Instrumented offscreen GLES at 55% opacity. A pitch popup copied 47,880 pixels, a source popup 89,880 and a track preview 147,840, previously 614,400 each. Pitch and source used one geometry submission and one copy, skipping two direct rectangle fills and four blend calls apiece. The underlying transparent target still clears in full. These counts do not measure display throughput. Hardware checks remain pending.

## Group one-finger scratch guide lines per deck

2026-12-25, ARM64 macOS host. Host tests passed 1,124 checks. On Debian 12 ARM64, 55 focused tests passed plus 456 assembly comparisons per offscreen GLES and software backend. Compared single contact pixels with and without radius lock, multi-contact fallback, window and texture targets and all sizes. Simulated each rejected polyline and verified retry starts at the failed line. The native call preserves three separate lines.

Two sets of 20 alternating runs with 400 draws each on the builder, moving one radius-locked contact, gave median thread CPU 62.72 to 56.95 and 61.99 to 56.45 µs per draw. Stationary cases varied from 29.48 to 24.62 and 27.06 to 17.92 µs. Earlier tests concurrent with other checks included a stationary regression from 22.33 to 28.09 µs. This excludes presentation and does not establish physical FPS or input latency.

## Decode complete repeat periods without allocating another track buffer

2026-12-25, ARM64 macOS host. All 1,124 host checks passed. Debian 12 ARM64 passed the native file suite, four queue runs and 93 focused tests, including native raw and groove equivalence for a 4.5-second SINGLE loop. Covered cancellation between tracks, workspace overwrite after rotation, both sides of the four-second threshold, exact half turns, zero phase and a full 240,123-frame refill.

A separate low-priority process on physical GR-2 CPU 0 ran the candidate worker and timeline methods against installed 4bdb479 with anonymous synthetic PCM16 files. Three equal tracks in reverse ALL order, without native cache reuse. At seven offsets each, raw and encoded outputs matched independent allocating reads byte for byte. Median thread CPU over nine alternating batches of 15 warm reads at 12,345 frames before origin, excluding groove encoding, for 144,000 / 192,000 / 192,003 / 216,000 / 240,123 frames fell from 7.03 / 8.46 / 8.71 / 8.94 / 10.85 ms to 4.18 / 4.72 / 5.84 / 6.01 / 6.55 ms. This isolates refill work and does not measure storage contention, real playback deadlines or overall FPS. Diagnostics remained off.

## Isolated refill and encoder measurements on 4bdb479

2026-12-25, ARM64 macOS host. Host orchestrated low-priority processes on physical GR-2 CPU 0 with installed 4bdb479. No application diagnostics or settings changes. Three synthetic 48 kHz stereo PCM16 tracks in anonymous memory files, one or two seconds each. Compared FileTimeline.read against warm RefillBuffers.read at 12,345 frames before origin, without retained native cache. Median thread CPU in nine alternating batches of 15 reads, including PCM conversion where needed but excluding groove encoding, fell from 12.86 to 7.20 ms for three-second reverse ALL and 9.73 to 3.99 ms for six-second reverse ALL. Memoized SINGLE dropped from 2.17 to 1.52 ms at one second and 3.97 to 1.66 ms at two seconds. At four offsets per case the complete raw and encoded groove output matched byte for byte.

Seven alternating sweeps of 500 changing full-opacity values with a counting texture cache compared c515ec7 with 4bdb479. Median preparation CPU fell from 438 to 376 µs for DJ EQ and 284 to 245 µs for Utility. Rebuild requests fell from 500 to zero per sweep. Vertex bytes matched at 100 distinct readings per bank. Excludes GPU submission, real render target costs and human input. Neither check measures wall time during interactive playback.

## Physical playback and scratch checks on 4bdb479

2026-12-25, ARM64 macOS host. Host and Debian 12 ARM64 passed 1,123 tests each. Native release checks and package audit passed. Verified 513 installed files against runtime 19df64c5ad31639acdcabfc71dad914f8c6299d2d764db31e59ccd9c4706dbbf. The 16 protected files and launcher entry matched across installation.

Physical GR-2 via scripted launcher input, EMBER FULL combined view with VERTICAL LEFT, two FILE sources, PHONO III and 72/288 output. First measured 60.09 s with left motor on gave 59.91 FPS with 11 intervals above 20 ms. Subsequent 90.10 s gave 59.94 with 1 of 5,401 above 20 ms. Both motors over 241.24 s gave 59.943 FPS with 5 of 14,461 above 20 ms, worst sampled 21.78 ms and mean main audio CPU 971 µs per block. Six Files cycles gave 59.86 FPS. Four dual scratch runs of about 24 s each gave 59.94, 59.94, 59.90 and 59.94 FPS with 1, 0, 7 and 3 intervals above 20 ms. No interval above 33⅓ ms in these windows. One 25.16 ms interval during two contacts spent 15.94 ms in artwork, 0.41 ms in surface submission and 10.53 ms of display thread CPU overall. The measurements do not identify a single cause or establish a universal frame rate.

Independent release, Guide, focus changes, signed grip travel and return, pitch restoration and 87.7↔118.4 badge and monitor updates passed. No output xruns, recoveries or clips. Restored playback and verified the diagnostic request was absent, reports unchanged, screenshot signal ignored and playback pointer advancing. These runs do not isolate short loop memory savings or changing opaque encoder values, verify platter text by eye or establish touch response and audible quality.

## Avoid texture updates during continuous encoder edits

2026-12-25, ARM64 macOS host. Seven sweeps of 1,000 changing DJ EQ readings, cycling the high band from 0 to −0.99 in 0.01 steps, reduced median host preparation CPU from 24.48 to 18.82 µs per reading. A counting cache recorded 1,000 to zero rebuild requests during each sweep. This excludes real texture costs. The initial test also ran against the independent header cache. Separated the fixtures, then passed all 1,123 host checks. On Debian 12 ARM64, 46 checks per SDL software and GLES backend passed including direct pixel comparisons for both banks, one cache fill after motion stops, stable reuse and fractional opacity. All 60 stable monitor comparisons matched. Physical editing feel and timing remain unverified.

## Separate platter and source text and batch the transport strip

2026-12-25, ARM64 macOS host. Checked mode, cross-deck source, clock, signed speed and Operator label spacing. Median host CPU for preparing the transport readouts, including Operator text with scopes and fader omitted, fell from 9.44 to 4.58 µs at steady speed and 11.49 to 7.31 µs at varying speed over 11 runs of 3,000 calls. This excludes SDL submission. All 1,122 host tests passed. Debian 12 ARM64 passed 41 checks per software and GLES backend including direct versus grouped pixels, forced failure and small capacity replay. All 60 stable monitor comparisons matched. Physical appearance and frame tails remain open.

## Reuse stereo and groove buffers for short loops

2026-12-25, ARM64 macOS host. Full host discovery passed 1,120 tests. Using the preceding join benchmark with three one-second synthetic tracks and a 123-frame offset, warm median CPU per refill dropped from 58.83 to 34.89 µs for SINGLE and 191.09 to 157.64 µs for reverse ALL. Temporary traced Python peak fell from 2,426,296 to 619 bytes and 3,265,572 to 1,608,188 bytes respectively. These exclude decoding, disk access and native encoding. Tested phase boundaries from one frame through a full refill, cancellation and source mutation. Debian 12 ARM64 file suite including four queue passes and 92 focused tests passed. Native two- and four-second loop refills matched the separate raw and groove reference byte for byte. Physical timing remains unverified.

## Reuse refill storage at playlist boundaries

2026-12-25, ARM64 macOS host. All 1,119 host tests passed. Seven runs of 100 synthetic in-memory reads using three two-second tracks in reverse order reduced median thread CPU per join from 86.33 to 35.06 µs and per wrap from 120.31 to 36.40 µs. With storage warm, traced temporary Python allocations peaked at 680 bytes in both cases, previously 2,785,500 and 3,961,264 bytes. This isolates assembly and excludes decoding and I/O. Debian 12 ARM64 native file engine, cache, routing, scratch boundary, publication, pipeline, prefetch, queue and replacement checks passed, as did focused timeline and cache tests. Raw and groove PCM matched across tested joins including one frame overlaps, ALL and SINGLE wraps. Covered cancellation and changes to an earlier file while reading a later one. Physical timing and listening remain open.

## Physical tempo, input and scratch checks on 58defb9

2026-12-25, ARM64 macOS host. Host and pinned Debian 12 ARM64 passed 1,118 tests each plus native release checks and reproducible repacking. Installed 58defb9, identity 336c5ad932c64fa8667503c4ff63b771a4b509c532370aa6a1869e97dff3ddcf. Verified all 513 files. All 16 protected files and launcher metadata matched at the installer boundary.

Physical GR-2, isolated synthetic computation on CPU 0 before reopening, compared with ad916ec. Four alternating trials per build and signal, each ingesting 16 seconds and searching three times. Median feature preparation and search CPU in ms went from 436.97 and 14.93 to 394.47 and 10.85 for stereo, 272.04 and 14.91 to 245.81 and 10.26 for mono and 426.23 and 14.91 to 382.57 and 10.27 for opposite channels. All native result fields matched. The pulse fixtures gave approximately 120 BPM and silence remained blank. No decoding or model inference. Native prediction and local socket tests passed. Six synthetic 96-track DIGITAL trials per condition gave median ns per sample 913→912 and 1,037→912 during playback with prediction off and on, 1,102→1,102 and 1,300→1,271 during scratching. PCM checksums matched except for intentionally changed prediction-on scratches.

Application via launcher protocol, EMBER FULL combined, vertical left, PHONO III, 72/288. Initial 60.07 s measured 59.91 FPS with seven additional frames over 20 ms. The first rolling window already included a 43.60 ms interval during cache work. The next 90.08 s averaged 59.94 FPS with no interval over 20 ms, worst 19.17 ms. Settled medians of one-second samples of rolling p95 fell from 1.38 to 0.27 ms for receive, 2.02 to 1.13 ms for dispatch and 0.90 to 0.81 ms for input CPU across separate runs. Both motors over 240.34 s averaged 59.935 FPS, 10 of 14,405 over 20 ms, mean main output CPU 1,001 µs per block. The rolling windows included a 39.56 ms contact-free event with 26.36 ms artwork, 12.70 ms display CPU and 0.17 ms receive. File work was idle. The cumulative count over 33.33 ms did not increase between endpoints, so this overlapping window maximum cannot be attributed to the timed stretch alone.

Six Files cycles reached 59.94 FPS. Four 24-second scripted simultaneous 2/4/7 Hz scratch runs averaged 59.94, 59.94, 59.90 and 59.94 FPS with 4, 1, 4 and 2 intervals over 20 ms. Sampled worst intervals were 21.85, 20.69, 23.07 and 20.12 ms. Dual-contact median rolling p95 receive ranged from 0.61 to 0.65 ms per display interval. Focus changes reached 59.88 FPS. Independent releases, Guide ID reuse, signed grip returns, pitch and 87.7↔118.4 badge and lane checks passed. Zero output xruns, recoveries or clips. Restored prior motor state, removed staging and disabled diagnostics. Report and screenshot timestamps stayed fixed through a capture signal as playback advanced. No listening, hand feel, capture supply or end-to-end tempo accuracy claim.

## Ease predicted scratch speed into fast turns

2026-12-25, ARM64 macOS host. 1,118 host tests passed. ASan and UBSan passed signed onset, near-full-slew braking, repeated track edges and correction retirement. The brake fixture enters at 390 samples to reach 0.499× correction speed, which it had not reached at 360. Both signs stopped outgoing velocity within 96 samples with less than 24 frames of coast at unity. Steady signed lead reached 288 frames. Compared 45 native controller sine replays at 2, 4, 6, 8 and 10 Hz, peak speeds 1, 1.8 and 2.4×, 8/10/12 ms cadence. Every trial reduced RMS velocity error against the requested 6 ms advance and RMS consecutive velocity change. At 8 Hz mean error fell from 0.3945 to 0.3733× and mean RMS speed change from 0.00242 to 0.00202× per sample. Projected lead at 10 Hz fell from 3.19 to 3.07 ms. Peak speed rose in 11 cases by at most 0.0173×. The fixed nominal lead is a comparison reference, not a sensor measurement.

Tuned Debian 12 ARM64 passed prediction, waveform, 704 source-grid and 60 pixel cases plus controller, slow, observer, short stroke, multi-contact, delivery, rate and release suites. Across 144 quantized short strokes, all 72 prediction-off position RMS values matched. With prediction on, 39 decreased, 28 matched and five increased by at most 0.48%. The same nine 8 Hz strokes exceeded the separate unpredicted position budget. No physical or listening claim.

## Skip idle prediction and reuse track bounds

2026-12-25, ARM64 macOS host. 1,118 host tests passed. Native prediction passed under ASan and UBSan, including two directions across repeated boundaries. Block output matched single-frame rendering for PCM, positions and speeds. A first test started at a boundary where lead is correctly suppressed. Moving that start into the track exercised a nonzero correction velocity with zero offset. Tuned Debian 12 ARM64 passed prediction, waveform, 704 source-grid and 60 pixel cases plus controller, slow, observer, short stroke, multi-contact, delivery, rate and release suites. An initial pixel run used an older renderer without grouped submission and was rerun against ad916ec. Short-stroke checks enforce continuity and finite rates. Their separate trajectory comparison remains open.

Synthetic 96-track DIGITAL rendering, median of six trials per version on the ARM64 builder, 139,200 samples per condition. With prediction enabled, playback went from 100.31 to 89.97 ns per sample and signed scratching from 124.41 to 122.50. Disabled results were 93.81 to 89.83 and 113.49 to 113.23. All four PCM checksums matched. No inference about physical deadlines or sound quality.

## Reduce tempo spectrum work

2026-12-25, ARM64 macOS host. 1,118 host tests and 441 focused Debian 12 ARM64 tests passed. Expanded direct DFT comparison to 14 bins including band edges and Nyquist. On both platforms 16-second deterministic stereo noise, mono, opposite channels, quiet input and silence with whitening off and on produced identical worker state bytes against the previous transform. With grouped lag search included, all returned native fields matched f20ee50 for 54 synthetic windows. Median ARM64 builder thread CPU for PCM ingestion fell from 8.55 to 7.41 ms at 4 seconds, 19.58 to 16.27 ms at 8 and 37.48 to 32.87 ms at 16. All 168 eligible short synthetic patterns retained estimates within 2.5% and 144 shorter one-shot cases returned no reading. No physical or musical accuracy conclusion.

## Compute four BPM correlation lags together

2026-12-25, ARM64 macOS host. 1,118 host tests and 441 focused Debian 12 ARM64 tests passed. Compared every lag to scalar sums for both limits and 17 window sizes with noise, faint tails and silence. On each platform 369 before/after feature runs gave bit-identical BPM, confidence and all returned candidate fields. On Debian 12 ARM64 the full native result also matched for 54 synthetic 4, 8 and 16 second windows using three rates and six signal types. Median thread CPU per native result fell from 1.01 to 0.43 ms, 1.84 to 0.79 ms and 3.70 to 1.58 ms respectively, excluding PCM ingestion, decoding, scheduling and learned inference. The independent synthetic sweep gave all 168 eligible 4–15 second windows within 2.5% and no reading in 144 shorter one-shot cases. No end-to-end or real-music gain inferred.

## Bound interpreter handoffs on local input reads

2026-12-25, ARM64 macOS host. 1,117 tests passed on host. 131 focused Debian 12 ARM64 tests passed, including fragmented gestures, lock boundaries, input loss and lighting. Checked EAGAIN, binary payload reuse, peer closure, invalid descriptor, interrupted system call, I/O failure and unavailable binding. A separate ARM64 software benchmark timed a 160-byte read and a drain through EAGAIN on a ready local socket. With no competing work median wall time rose from 1.21 to 1.62 µs over 20,000 pairs. With a competing Python thread alternating 3 ms CPU and 2 ms sleep and a 1 ms interpreter interval, two 3,000-pair trials each in ABBA order gave standard p99 of 1,588 and 1,593 µs and new p99 of 80 and 68 µs. Counts over 500 µs fell from 337 of 6,000 to 3 of 6,000. Timings exclude select, decoding and dispatch. This is a contention experiment, not physical touch latency.

## Physical playback and input timing on ad916ec

2026-12-25, ARM64 macOS host. Host and Debian 12 ARM64 suites each passed 1,115 tests. Native release checks, source audit, package checks and reproducible repack passed. Installed ad916ec, identity 116c8eeeb18ba7c11165b5c55c6110ccdec2c6e4885d5bd0337da27da863e801. All 513 files verified on the GR-2, with 16 protected files and launcher metadata unchanged across installation. Isolated synthetic instrument checks passed worker cleanup failure, four load and clear cycles with idle and active polling checks, queue and replacement. These used a separate native test engine without live device I/O.

Physical application, launcher protocol, EMBER FULL combined, vertical left, PHONO III, 72/288 frames. The first sampled 60.07 seconds reached 59.89 FPS with 12 intervals over 20 ms, worst 33.24 ms. The next 90.08 seconds reached 59.94 FPS with two, worst 21.65 ms. Both motors ran 240.33 seconds at 59.94 FPS with 6 of 14,406 intervals over 20 ms, worst 21.35 ms and mean main audio CPU 969 µs per block. Six Files cycles reached 59.86 FPS. Four 24-second scripted simultaneous 2/4/7 Hz scratch trials reached 59.90, 59.94, 59.86 and 59.94 FPS with 9, 2, 9 and 1 intervals over 20 ms. Worst intervals were 24.32, 20.26, 24.59 and 20.43 ms respectively. All three slow events above 25 ms through the scratch trials had zero contacts. The longest included 3 completed polls and 3 messages, 6.89 ms in receive including interpreter resumption, 0.14 ms decode, 0.18 ms handlers and 0.03 ms lock. These intervals overlap drawing.

Focus switching gave 960 frames in 16.02 s, worst 19.61 ms. Guide contact reuse, independent release, off-focus pitch return, signed delayed motion and both orders of lifting a contact with a spindle contact passed. Measured 329.251304 source frames and zero net return. Two RPM cycles showed 87.7 and 118.4 on the selected badge and lane, with NO BPM on the other lane. No output xruns, recoveries or clips. Restored prior motor state, removed test artifacts and disabled diagnostics. Verified report and screenshot timestamps stayed fixed through a capture signal and the same playback stream advanced. No listening, capture supply, hand feel or universal frame guarantee.

## Sleep empty file workers until signalled

2026-12-25, ARM64 macOS host. 1,115 host tests passed. Two empty decks with synthetic sources each made 30 retirement checks in 3.05 seconds before and one initial check after. Both variants completed 100 immediate startup and shutdown cycles, alternating a signalled cache event. A scripted allocation error during retirement verified unlocked disposal of the first native window, a timed retry and subsequent event-only waits. Debian 12 ARM64 passed 85 focused tests plus file engine, retention, boundary, routing, publication, pipeline, prefetch, replacement and four queue runs. This does not measure power savings.

## Queue monitor panels and peaks together

2026-12-25, ARM64 macOS host. 1,114 host tests passed after fixing an assumption about the presence of a UI batch in the fallback test. Debian 12 ARM64 passed 36 focused tests on each of software SDL and offscreen GLES2. The 60 scrolling cases showed zero changed stable pixels. Both orientations at five zoom levels matched split submission pixel for pixel on panels with and without text, including second-layer failure. First-draw failure matched direct fallback in ten cases. A no-op native draw harness isolated dispatch and packing only. Median thread CPU over 12 × 5,000 calls per variant dropped from 2.64 to 2.15 µs for the two-rectangle panel and 3.93 to 3.22 µs with a label compared with the same code disabling the combined call. This excludes real SDL and GPU time and cannot predict instrument FPS.

## Separate input waits from message handling

2026-12-25, ARM64 macOS host. 1,114 host tests and 139 focused Debian 12 ARM64 tests passed. A deterministic clock distinguishes receive through Python resumption, decode, lock and handling, including a partial line and an idle poll. The disabled path delivers messages without reading the profiling clock. With diagnostics off, socket pairs carrying 1, 2, 8 and 32 messages per packet took 15.11, 11.52, 9.02 and 8.52 µs per message before and 14.58, 11.06, 9.27 and 8.48 after (median of five, 3,840 simulated dual scratch messages per trial, stub audio). No speedup claimed. Completed polls can span display intervals. Their wall times overlap rendering and cannot establish causality.

## File and tempo checks on 89be99d

2026-12-25, ARM64 macOS host. Verified the 89be99d release from Debian 12 ARM64 after 1,113 unit tests, native validation and reproducible repack. Installed on the physical GR-2, runtime aaaed3c71c21519a6966c19baec53908a8aec32f63f0722d832a89b11f43f330. All 513 files verified, 16 protected files and launcher entry unchanged at the installation boundary. The first readiness probe after reconnection returned before the process was detected. Verified the new process path and fresh status separately before measuring.

On the GR-2 with Cutglass closed, a separate native test renderer without device I/O passed synthetic queue, replacement and prefetch checks including stale decode, held seek and allocation failures. Seven focused Python checks passed on installed modules. Isolated median thread CPU over nine preparations of 8,192 synthetic shuffled tracks was 89.18 ms → 26.93 µs for OFF to ALL, 67.39 ms → 37.98 µs for ALL to SINGLE and 88.85 ms → 22.29 ms for SINGLE to OFF. At 32 tracks the corresponding measurements were 285 → 30, 283 → 36 and 275 → 75 µs. File validation, decode, adoption and panel interaction were outside this microbenchmark.

Physical playback used EMBER FULL combined view, vertical left monitors, two FILE sources, PHONO III and 72/288 output. The first sampled window began after the readiness recheck.

| Sample | Frames | FPS | Over 20 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: |
| 61.07 s | 3659 | 59.91 | 8 | 30.58 |
| Following 90.08 s | 5400 | 59.94 | 1 | 22.78 |
| Both motors 240.31 s | 14404 | 59.94 | 4 | 28.80 |
| Dual scratch 1 | 1427 | 59.36 | 38 | 41.41 |
| Dual scratch 2 | 1440 | 59.90 | 7 | 23.37 |
| Dual scratch 3 | 1441 | 59.94 | 1 | 21.59 |
| Dual scratch 4 | 1441 | 59.94 | 2 | 21.74 |

The 41.41 ms frame included 33.56 ms drawing with 11.72 ms display CPU. Input dispatch reported 20.97 ms with 6.64 ms input CPU. These timings overlap. No GC time was recorded there. Another frame without contacts had 22.04 ms in scope drawing. These observations do not identify a single cause. Main audio CPU averaged 990 µs per block with both motors. No output xruns, recoveries or clips in the sampled runs. Six Files cycles reached 59.86 FPS. Focus changes reached 59.94 FPS. Independent releases, pitch return, delayed reports, spindle contact and Guide checks completed. Pixel readback showed NO BPM alongside 87.7 or 118.4 BPM following two RPM cycles. Restored RPM, focus and motor states and cleared fixtures and staging. Verified diagnostics request absent, reports unchanged, screenshot ignored and playback advancing. No manual feel, listening, latency or capture-supply claim.

## Recover file preparation after allocation errors

2026-12-25, ARM64 macOS host. Passed 1,113 host tests. Debian 12 ARM64 passed 84 focused tests, native file engine, cache, scratch boundary, routing, publication, pipeline, prefetch, replacement and four queue runs. Injected allocation failures at loader decoder construction, encoding a replacement and encoding an active cache refill. The loader remained alive, the previous epoch and motor state survived and the next replacement succeeded. The refill worker kept the retained window, dropped its busy flag and filled the intended range without a lingering error after recovery. A simulated staging API released its handle exactly once on boundary allocation or validation failure and retained it on success. Failure injection does not test the OS under actual memory exhaustion.

## Keep the latest confirmed track change

2026-12-25, ARM64 macOS host. Reproduced a stale decode clearing the newer queued track on the Debian 12 ARM64 native-backed FILE pipeline. A deterministic gate holds the first preparation until the next confirmation, then injects a decoder error. After the fix the replacement arms and the obsolete error stays hidden. A failure on the current job still reports and retires it. Confirming QUEUE NEXT during a hand-blocked LOAD NOW prevents a late seek from dropping the newer queue on release. Four native queue runs passed, along with file engine, cache, boundary, routing, publication, pipeline, prefetch, replacement and 83 focused controller tests. All 1,112 host tests passed. Rebuilt 41-page manual and checked updated text and bounds. Software checks only.

## Reuse playlist ordering across repeat changes

2026-12-25, ARM64 macOS host. 1,112 host tests passed. Debian 12 ARM64 passed 90 focused tests plus file engine, cache, scratch boundary, routing, publication, pipeline, prefetch, queue and replacement checks. Tested all 27 combinations of source repeat, destination repeat and ordering with duplicate entries. The native-backed pipeline retained the audible track and shared shuffled order through SINGLE to OFF to ALL. A changed inaudible track blocked adoption and preserved the old playlist and position.

For 8,192 synthetic tracks and a fixed shuffle, median builder thread CPU across 25 isolated constructions fell from 12,574 to 3 µs for OFF to ALL, 9,534 to 4 µs for ALL to SINGLE and 12,463 to 2,696 µs for SINGLE to OFF. At 32 tracks the same steps fell from 42.6 to 3.0, 38.7 to 4.0 and 41.5 to 11.5 µs. Timings exclude file checks, audio preparation and adoption. No physical timing claim.

## Recover tempo workers after resource failures

2026-12-25, ARM64 macOS host. 1,111 host tests and 437 focused Debian 12 ARM64 tests passed. A synthetic broken track shared by both decks started seven attempts across 60 half-second polls, spaced 0.5, 1, 2, 4 and then 8 seconds apart. A new track ran immediately and a successful retry cleared the delay. Cancellation and source retirement clear or bypass retries. An actual background analysis thread survived an injected allocation failure, analyzed a replacement and joined on shutdown. Covered LIVE startup isolation, five-second model snapshot retry, preserved provisional confidence and native handle ownership on failed initialization.

Debian ARM64 native short-clip sweep with a stub model pool used six rates from 75 to 176 BPM and four synthetic patterns. All 168 cases from 4 to 15 seconds were within 2.5% and all 144 shorter cases returned no estimate. No new hardware run or real-music accuracy claim.

## Isolate release speed from unpowered platter coast

2026-12-25, ARM64 macOS host. Debian 12 ARM64 builder at -O2 -mtune=cortex-a72. Twelve synthetic controller-to-engine lifts used ±0.18 radian strokes, a radial stop and 0 or ±0.0005 radians of final movement. Each matched expected hand travel within 0.01 frame and handed off at zero velocity. Matching free and held cases agreed within 0.000001 frame at handoff. The final delivered frame in the 200 ms render after release showed no drift with a fixed rim and 87.91–97.15 frames of signed coast in magnitude with a free platter. This separates two causes of post-release movement. It does not reconstruct the earlier physical test timing. The original 76 controller release cases still passed with worst PCM RMS error 0.000008607. No runtime edits or new instrument run.

## Scratch lift and tempo display on af6e135

2026-12-25, ARM64 macOS host. Verified committed source and reproducible packaging after the optimized Debian 12 ARM64 build passed 1,105 unit tests and native validation. Installed af6e135 on the physical GR-2, runtime 24c7b7c355a7671057cab67d54ad264a24ca478bfb3e10deb67e53a4af8a02f1. Verified 513 files plus unchanged hashes of 16 protected files and unchanged launcher entry across installation. Protocol-driven checks used EMBER FULL combined view, vertical left monitors, two FILE sources, PHONO III and 72/288 output.

| Window | Frames | FPS | Over 20 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: |
| First sampled 60.06 s | 3600 | 59.94 | 8 | 23.76 |
| Following 90.10 s | 5401 | 59.94 | 0 | 19.83 |
| Both motors 240.28 s | 14403 | 59.94 | 1 | 20.74 |
| Dual scratch 1 | 1441 | 59.94 | 4 | 21.53 |
| Dual scratch 2 | 1439 | 59.86 | 8 | 24.81 |
| Dual scratch 3 | 1440 | 59.94 | 2 | 22.82 |
| Dual scratch 4 | 1442 | 59.94 | 5 | 24.99 |

Mean main audio thread CPU during both motors was 1,005 µs per block. Six Files cycles averaged 59.86 FPS. Focus changes averaged 59.94 FPS. Independent releases, delayed moves and the off-focus pitch return passed. The two-contact spindle move or lift yielded 329.251304 frames in both report orders. No output xruns, recoveries or clips were observed. Frame maxima are sampled rolling windows. These are separate workloads, with no causal performance comparison.

The first lift test assumed a stopped motor held the platter fixed. Travel reached 1,218.69 frames against 330.14 expected from finger travel alone and speed was still 0.02201×. The test stopped and diagnostics switched off. The model allows back-drive through the slipmat. This observation alone cannot isolate the release estimate. A second session held the rim stationary with an independent contact. Six 0.18 radian strokes, both directions, ended with a radial stop and either no lift shift or ±0.0005 radians. Absolute travel errors were below 0.001 frame, both velocities settled at zero and paired travel returned to zero. This does not imply immediate rest on a free platter.

In five screen readbacks Deck 1 showed NO BPM and Deck 2 matched the card at 87.7 or 118.4 BPM through two 33⅓ to 45 RPM cycles and returns. These checks cover display consistency, not source tempo accuracy. Restored RPM, focus and motor states, removed staging and test captures, verified absent diagnostic request, unchanged reports, ignored screenshot request and advancing playback. Actual finger motion, listening and capture supply remain unverified.

## Tempo status on both waveforms

2026-12-25, ARM64 macOS host. 1,105 tests passed. New coverage checks six missing-tempo states across monitor layouts and both focus choices, lane bounds, disabled counters, source mismatch, Guide advice fit and positive reading priority. Rebuilt the illustrated manual with a source-rendered example of SCANNING in Deck 1, checked page 13 visually and kept all 34 illustrations within 41 pages with 52 outline entries and passing bounds checks.

Debian 12 ARM64 builder passed 209 focused tests and offscreen GLES checks for the Guide, 20 paper-label cases and 218 record comparisons. The monitor examples use synthetic data. These checks do not establish device legibility or frame timing.

## Keep a stopped scratch at rest through lift wobble

2026-12-25, ARM64 macOS host. The synthetic touch regression first reproduced a −0.584× release after a stop and a 0.0005 radian lift shift. Both directions, both signs of shift, one, two and five contacts and both zoom policies now preserve the last displacement and release at zero. Tested successive stops, five accumulating steps, unequal bounds, trimmed spikes and existing uninterrupted reversals. 1,103 host tests passed.

Debian 12 ARM64 builder, synthetic fixtures. A separate comparison holding the new stop rule constant matched path velocity, full derivatives and guarded release on 100,000 reports including sparse and repeated timestamps. Five runs of 20,000 estimate calls per case gave median thread CPU 1,372 → 476 ns for 150 ms reports and 2,104 → 1,981 ns at 10 ms. Controller, slow, observer, short stroke, multitouch, queue delivery, rate and release audio checks passed along with waveform, monitor grid, 60 translated pixel cases and 61 motion and grip tests. No physical or listening claim.

## Preview and label checks on 5395246

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1,101 tests, native and pipeline checks and reproducible repacking. Verified all 513 installed files against runtime a421aa655931d66823e2ce209f4136c850456ebdf76457b00335ba48af90d8aa from 5395246 on the physical GR-2. The 16 protected files and launcher metadata matched across installation.

While Cutglass was closed, compared 500 rotating paper label submissions per full and half-width viewport on the GR-2. All matched the reference vertex bytes or culling with a stub submission. The GLES pixel checks were on the builder. A synthetic eight-second percussion fixture used the installed native analyzer, in-memory decoder, simulated 60 Hz frame notifications and back-to-back 150 ms optional jobs for 1.5 s. Without requesting a gap the first observed estimate took 1,767 ms, with a gap 767 ms. Final values were identical at 119.984 BPM and 0.778 confidence. The simulation admitted 10 and 9 jobs respectively. One trial each, with no PCM output or real storage contention.

Saved EMBER FULL combined playback used vertical left monitors, PHONO III and 72/288 output. The first sampled 60.09 s averaged 59.91 FPS, 8 of 3,600 above 20 ms, maximum 33.09 ms. Both refill counters first reached their final values while idle at 22.02 s of sampling, compared with 22.05 s on b83c135. This separate run does not establish a pending scan. Settled playback over 90.10 s averaged 59.94 FPS, 1 of 5,401 above 20 ms, maximum 21.65 ms. Both motors over 240.28 s averaged 59.94 FPS with 5 of 14,402 above 20 ms, maximum 25.68 ms and mean main audio CPU 987 µs per block.

Six Files cycles, focus changes, independent releases, pitch and RPM checks passed. Four simultaneous scripted scratch runs of about 24 s each averaged 59.94–59.95 FPS with 2, 1, 3 and 1 frames above 20 ms respectively, maximum 22.26 ms. No output xruns, recoveries or clips observed. Restored left motor running and right stopped, removed staging and the diagnostics request, verified reports unchanged and screenshot signal ignored with playback advancing. Real touch, listening and sustained worst-case stability remain unverified.

## Reuse label geometry at deck edges

2026-12-25, ARM64 macOS host. The host passed all 1,101 tests. Debian ARM64 passed 110 focused tests, the GLES Guide checks, 218 material comparisons and 20 new paper-label pixel cases. Both window and texture targets matched the reference exactly for the labels, including an eight-corner clipped polygon. Compared vertex bytes or culling in 31,185 sampled combinations and projected coordinates for another 20,000 angles. The paper buffer grows by 240 bytes per display.

Debian ARM64 median CPU cost per call over five batches with a stub SDL submission changed from 2.98 to 1.95 µs for 3,846 visible quads, 14.58 to 7.27 µs for 20,245 clipped quads and 2.72 to 1.63 µs for 7,094 culled quads. Projection with a transform already needed for pitch went from 1.80 to 0.39 µs per angle over seven batches. These exclude GPU time. No instrument frame rate or owner visual acceptance inferred.

## Leave a quiet gap for waiting tempo previews

2026-12-25, ARM64 macOS host. All 1,101 host tests passed. Debian ARM64 passed focused controller, budget, state and tempo tests, native session I/O and recovery, decoded session tests, file caching, queue, replacement and prefetch checks. Covered stale requests, the half-second rate limit, reserve checks and gestures. Urgent work bypasses speculative scheduling. A brief gap never grants full inference permission.

Simulated two alternating refill workers with a shared slot and 60 Hz frame checks for five seconds. Tested 50 starting offsets per pair of job durations in ms (120/192, 150/150, 95/130 and 75/90). A scanner seeking five opportunities 140 ms apart found the first within one second in 163 of 200 runs before and 200 of 200 after. With randomized job duration and retry jitter the figures were 182 and 200. Median jobs completed per five seconds fell by one or two for fixed durations and two or three with jitter. The chosen 95 ms leaves time for 25 ms quiet, a retry of up to 50 ms and a display interval. This models admission only. It does not measure BPM publication time, audio quality or physical performance.

## Startup and autosave on b83c135

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1,099 tests, native and pipeline checks and reproducible repacking. Verified all 513 installed files against runtime 28b68e822798f38b856d63a870a2ebb6b69462425891814a9c3d6ebc92421485 from b83c135. Installation preserved 16 protected files and launcher metadata. No change to the audio library from ee57845.

Isolated tests of the installed code while the app was closed used temporary synthetic data. A cached 120 BPM value yielded 122.4 at +2% pitch and 165.24 on a peer running at 45 RPM. Five runs per size compared the old independent source and target sorts with active order reuse for two decks requesting the same new shuffle. Median mapping CPU at 512 and 8,192 entries per deck changed from 10.34 to 2.72 ms and 187.31 to 46.50 ms respectively. Saved files matched standard JSON bytes. This was separate from live playback.

Within 6.23 s of launcher selection the first sampled report had both FILE decks ready, no writer errors and a reading on Deck 2 only. The first draw was not captured. EMBER FULL combined view used vertical left monitors, PHONO III and 72/288 audio. Over 60.09 s, 59.91 FPS with 7 of 3,600 frames over 20 ms, one over 33⅓ ms. The 42.44 ms frame had 39.54 ms draw, 2.63 ms present and 10.59 ms display thread CPU. The state writer was idle and Deck 2 was decoding with 82 s ahead. Deck 1 had 89 s ahead. This identifies overlap only. Settled playback over 91.12 s averaged 59.94 FPS with 1 of 5,462 above 20 ms, maximum 20.23 ms.

Both motors averaged 59.94 FPS for 240.28 s with 3 of 14,403 above 20 ms, maximum 21.50 ms and mean main audio CPU 1,003 µs per block. Six Files cycles, focus changes, independent release, pitch and RPM checks passed. Four simultaneous scripted scratch runs of about 24 s each averaged 59.94, 59.86, 59.94 and 59.94 FPS with 0, 9, 0 and 5 frames over 20 ms respectively, maximum 26.33 ms. Zero observed output xruns, recoveries or clips. Restored left motor running and right stopped, removed staging and diagnostics request, verified reports unchanged and screenshot signal ignored with playback advancing. Manual listening, touch and longer loads remain open.

## Reuse active track ordering during saves

2026-12-25, ARM64 macOS host. The host passed 1,099 tests and Debian ARM64 passed 210 focused tests plus native session, recovery and decoded pipeline checks. Compared every track identity in a 93-entry playlist across all nine source and target order pairs, equal and differing seeds, missing indices and invalid cursor sentinels. Verified matching shuffle work is shared for only one save and no ordering array enters preferences.

Median worker CPU for 13 remaps of two 8,192-entry playlists on Debian ARM64 dropped from 30.86 to 7.78 ms for a common target shuffle, 30.55 to 15.40 ms for different target shuffles and 15.44 to 0.03 ms for reverse. Every resolved snapshot matched the prior implementation at 512, 1,024 and 8,192 entries. The benchmark excludes serialization and display timing. Real playlists and touch response remain untested for this revision.

## Keep shuffle sorting outside the input lock

2026-12-25, ARM64 macOS host. All 1,097 host tests and 208 focused Debian ARM64 tests passed along with native session, recovery and decoded application checks. A gated worker test edits both playlists while sorting is paused, checks the saved positions against the original snapshot and verifies the new edits remain dirty. A weak reference checks idle worker retention after flush.

On Debian ARM64, measured thread CPU inside the input lock for 13 snapshots per size while both decks changed shuffle seed from 51 to 72. At 32, 512, 1,024 and 8,192 synthetic paths per deck, median locked work changed from 200, 1,715, 3,420 and 30,057 µs to 96, 97, 99 and 134 µs respectively. Resolved snapshots matched the prior implementation. The largest case still used 29.87 ms of CPU to remap the positions outside the lock. These timings do not establish scheduling or touch latency on the instrument.

## Bound playlist serialization in autosave

2026-12-25, ARM64 macOS host. All 1,095 host tests passed. Debian ARM64 passed the native session and recovery checks, decoded session tests and 190 focused tests. Two initial test module names were incorrect. The corrected selection used the existing settings, reset, playlist and timeline suites. New cases compare serialized bytes at group boundaries, Unicode, escaped characters, field order and empty lists. An invalid final entry leaves the old file intact and no temporary file behind.

Median Debian ARM64 atomic save wall time over 13 writes per path count per version changed from 0.214 to 0.110 ms with empty playlists, 0.214 to 0.125 ms at 32 entries per deck, 0.962 to 0.627 ms at 1,024 and 15.89 to 10.85 ms at 8,192. The largest synthetic JSON was about 968 kB. Compared every write with the standard encoder. Measurements include thread yields and temporary storage on the builder. They exclude UI snapshot construction and cannot establish instrument timing.

## Show cached BPM on the first deck frame

2026-12-25, ARM64 macOS host. All 1,093 host tests and 179 focused Debian ARM64 tests passed, plus the native session, recovery and decoded application checks. The new regression covers the cached deck at 45 RPM, no decode or queued work before startup, the other deck scanning after worker startup and safe repeated start and close calls.

In 12 isolated application restores on Debian ARM64, a matching synthetic file with a saved 120 BPM reading at +2% pitch showed 122.4 BPM in all 12 first-frame updates. Before the cache lookup the display value was empty in all 12. Median thread CPU was 34 µs for the in-memory refresh and controller update, excluding reading the cache file. This tests display of a known value, not analysis accuracy. No instrument test in this pass.

## Refresh restored tracks before first draw

2026-12-25, ARM64 macOS host. The host passed all 1,092 tests. Debian ARM64 passed 120 focused tests and native session I/O, core, recovery and decoded session checks. The application regression verifies a stale USB source becomes FILE with the sampled position before audio starts, both controllers share the correct states and the optional timing fields remain available.

In 12 isolated application restores on Debian ARM64, a synthetic WAV finished loading between session construction and the first scene. Sampling native status alone left the source label at USB all 12 times. Refreshing the paired states returned FILE and the correct head all 12 times. Median thread CPU was 30 µs for the native-only poll and 50 µs with the file refresh. These isolated measurements exclude asset preparation, drawing and output startup. No instrument test in this pass.

## Physical waveform and playback checks on ee57845

2026-12-25, ARM64 macOS host. The Debian 12 ARM64 optimized build passed 1,092 tests and native, pipeline and rendering checks. Verified reproducible repacking, the source match and all 513 installed files for runtime fbb1a7d725294ada7885a1b04f6342ba3bbdaf6d25dd33fcd660d729f7c9926d on the GR-2. All 16 protected files and launcher metadata matched across installation.

With the application closed, an isolated session using the installed library without opening PCM checked 1,000 positions per deck. Between pose and waveform reads the test moved synthetic heads by ±128 frames. Both frame-aligned and current-head queries matched the intended source, and replacement discarded stale heads on both decks. Mean thread CPU per 2,048-frame, 480-column query measured 11.9 µs for the independent head and 13.5 µs for the sampled head. This measures raw queries without drawing.

Physical scripted playback used EMBER FULL combined view, vertical left monitors, two FILE sources, PHONO III and 72/288 output. The first 60.07 s sampled averaged 59.91 FPS with 9 of 3,599 intervals above 20 ms, maximum 25.48 ms. The next 90.08 s averaged 59.94 FPS with none of 5,400 above 20 ms, maximum 18.48 ms. Median settled per-report 95th percentiles for poll, waveform extraction and monitor drawing were 1.73, 0.61 and 1.33 ms. With both motors running 240.28 s, 4 of 14,403 frames exceeded 20 ms, maximum 21.37 ms, 59.94 FPS, mean main audio CPU 1,000 µs per block. No extra remote inspection during the timed window. Run-to-run variation prevents attributing the difference from 37b8007 to code alone.

Six Files cycles, focus changes, independent releases, grip and pitch checks, and RPM badge changes passed. Four simultaneous scratch runs of about 24 s each averaged 59.94 FPS with 3, 0, 3 and 1 intervals above 20 ms and a 21.22 ms maximum. Zero output xruns, recoveries and clips observed. Restored left motor running and right stopped, removed staging and the diagnostic request, verified unchanged reports and ignored screenshot signal with playback advancing. Real touch, listening and longer-term stability remain unverified.

## Align FILE waveforms with the sampled record

2026-12-25, ARM64 macOS host. The 1,092 host tests passed. Debian ARM64 passed 704 grid cases, waveform checks, 60 pixel comparisons, session, routing and recovery tests, 120 focused tests and a further 20 monitor, landmark and reuse tests. New coverage checks retained fractional heads, unchanged revisions, stale epochs, out-of-range and nonfinite positions, forced audio advancement and replacement during a frame.

Two synthetic FILE decks on the ARM64 builder advanced independently of display polling. With a deliberate 2 ms pause after sampling the poses, the later native waveform heads differed from the sampled positions in 2,700 of 2,700 polls. With the frame position supplied, zero of 2,700 differed. Median batch mean wall time to obtain both windows increased from 8.57 to 9.60 µs at 2,048 frames and 480 columns. This controlled timing gap illustrates the race and does not measure typical visual offset or hardware frame pacing. LIVE, source changes and discarded FILE history use fresh native heads.

## Sample each deck pose with its file position

2026-12-25, ARM64 macOS host. All 1,091 host tests passed. Debian ARM64 passed 120 focused tests, native session I/O, core and recovery, decoded session and file tests including queue handoff, replacement, prefetch and scratch boundaries. New regressions held individual locks, forced fallback and advanced native audio three blocks between the per-deck read and mixer decoration. The sampled positions and rotations survived both paths.

With concurrent native synthetic rendering, separate FILE and pose reads disagreed on at least one deck in 480 of 36,000 paired display polls. The combined path had zero disagreements in 36,000. Median batch means for wall time were 14.85 and 14.58 µs respectively over six alternating batches per path on the Debian ARM64 builder. This isolated comparison does not imply a hardware frame-rate improvement. Each deck has its own sample instant. Shared levels, capture metadata and waveform reads remain independent.

## Playback and tempo on 37b8007

2026-12-25, ARM64 macOS host. The Debian 12 ARM64 optimized build passed 1,091 tests and the native, pipeline and rendering checks. Verified the reproducible repack and installed runtime cd1aa124a0178a45e42de5ea7674f6162066bf30801755ea40caba3fdad171d7 from 37b8007 on the physical GR-2. Compared all 513 installed files with the bundle, with 16 protected files and launcher metadata unchanged across installation. While Cutglass was closed, synthetic pulse trains supplied directly to the installed native library produced no candidates at 191,999 frames. At 192,000 frames, targets of 90, 120 and 150 BPM yielded 89.968, 119.957 and 149.950 BPM. The test did not load those clips into the browser.

Physical scripted playback used the saved EMBER FULL combined view with vertical left monitors, FILE on both decks, PHONO III and 72/288 output. The first 60.11 s of sampling averaged 59.91 FPS with 12 of 3,601 intervals above 20 ms, one above 33⅓ ms. That 42.20 ms frame spent 30.53 ms presenting and 11.51 ms drawing. The next 90.10 s averaged 59.94 FPS with one of 5,401 above 20 ms and a 21.69 ms maximum. With both motors running, 240.24 s averaged 59.93 FPS with 9 of 14,398 above 20 ms, one above 33⅓ ms and a 35.41 ms maximum. Mean main audio CPU was 1,018 µs per block. Three long frames coincided with status writing and remote inspection in that first minute. The sample cannot establish causation or production timing with diagnostics off.

Six Files cycles, four approximately 24 s simultaneous scripted scratch runs, focus switches, independent contact releases, held-record pitch return and two RPM cycles passed. Scratch averages were 59.94, 59.86, 59.94 and 59.94 FPS with 4, 7, 4 and 4 intervals above 20 ms respectively, none above 33⅓ ms. No output xruns, recoveries or clips. Restored left motor running and right stopped. Removed test staging and diagnostics request. Confirmed no new reports or screenshot after signaling, with playback advancing in the same process. Scripted checks cannot establish listening quality, real finger response or sustained worst-case behavior.

## Less work at record release

2026-12-25, ARM64 macOS host. All 1,091 host tests passed. Debian 12 ARM64 passed 37 focused touch checks and the tuned native controller, slow motion, observer, short stroke, multitouch, queue delivery, rate and release suites. The 76 full-controller releases matched the native momentum handoff with worst PCM RMS error 0.000008607. Also passed 704 grid cases, waveform checks and 60 pixel cases.

Compared 48,000 deterministic synthetic releases with and without lift filtering against e32cef3 on both hosts. Numerical speeds agreed, treating signed zeros as equal. Debian ARM64 median thread CPU per guarded release over five sets of 10,000 calls went from 6.59 to 5.18 µs for a steady stroke, 2.43 to 0.15 µs stopped and 6.62 to 0.29 µs stale. A coherent fast spin still needs support checks and measured 6.57 to 6.67 µs. These are isolated software measurements. No end-to-end latency improvement inferred.

## Four seconds of source for automatic tempo

2026-12-25, ARM64 macOS host. All 1,090 host tests and 420 focused Debian 12 ARM64 tests passed. The native regression checks one frame below and exactly at four seconds. The FILE tests cover old cache entries, worker scheduling, a peer deck and switching to repeat. The rebuilt manual passed layout checks with 41 pages and 33 illustrations. Reviewed pages 11 and 17.

On Debian ARM64, synthetic fixtures covered six tempos from 75 to 176 BPM, four patterns and 13 durations. Before the guard, 122 of 144 sub-four-second clips produced readings and 110 missed by more than 2.5%. Interpolating subdivisions let short inputs pass the tick threshold. The guard now abstains on all 144, including the 12 formerly correct estimates. At 4, 5, 6, 8, 10, 12 and 15 seconds, 168 of 168 remained within 2.5%. This measures synthetic evidence only. No instrument test in this pass.

## Less PCM storage for short tempo scans

2026-12-25, ARM64 macOS host. 1,088 host and 394 Debian 12 ARM64 tests passed. Checked native model buffer absence for 4 s and one frame below 16 s, presence at 16 s and in the unbounded path. A separate ARM64 sweep covered four lengths, four source rates in BPM and four synthetic rhythmic patterns. All 64 sets of native and model-policy results matched, including candidates. Median CPU per frame for the analyzer push was 77.17 versus 76.33 ns. The allocation difference refers to requested storage, not resident memory or a claim of faster detection.

## Pitch and playback on abb8d12

2026-12-25, ARM64 macOS host. Checked committed source abb8d12, Debian 12 ARM64 build with 1,086 tests and native validation, and package SHA-256 `fe8971e43ccb584618fc0082f6470ace147548bb97bc5547e9f806f3365dd8b2`. Physical GR-2 runtime `f1f73fb406e64d6d91d9da103b7fca864dbaff2af0e1602656500d3b6a54779e`. Verified all 513 installed files and unchanged hashes of 16 protected files and launcher metadata at the installer boundary.

Physical GR-2, launcher protocol, EMBER FULL combined view, VERTICAL LEFT, two FILE decks, PHONO III, 72/288 output. First 60.10 seconds with one motor averaged 59.88 FPS with 18 of 3,599 frames over 20 ms, worst 28.36 ms. Following 91.09 seconds averaged 59.94 FPS with none of 5,460 over 20 ms. Both motors over 240.24 seconds averaged 59.94 FPS, 2 of 14,401 over 20 ms, worst 20.64 ms, main audio CPU 985 µs per block. PLAY and REC matched the selected deck transport and cue flags in 241 status samples. Six Files cycles gave 719 frames in 12.01 seconds with two over 20 ms.

Four approximately 24-second scripted simultaneous scratches gave 59.94, 59.94, 59.90 and 59.94 FPS, with 2, 2, 6 and 2 frames over 20 ms respectively. None of the measured playback, browser or scratch windows had frames over 33⅓ ms. Verified both lift orders at the spindle at 329.2513 source frames and exact return, delayed reports in both directions, guide isolation, tracking ID reuse, focus changes and 87.7 to 118.4 BPM and back over two RPM cycles. With Deck 1 focused and running, held Deck 2 and slid its pitch through 60 moves to +2.65236% and back. Releasing the slider left one held contact, zero pitch and no position shift. Focus stayed on Deck 1. Restored pitch, focus and transport.

No output xruns, recoveries or clips. Cleared test staging and disarmed diagnostics. Status and capture timestamps stayed unchanged, the screenshot request was ignored and the same playback stream advanced. Software tests cover the internal collection guards. No physical listening, finger timing, LIVE capture or general performance guarantee.

## Mixing and touch close-ups

2026-12-25, ARM64 macOS host. Recaptured the manual from the software renderer using synthetic state. The original 29 image files were unchanged. Reviewed the four new figures, their pages and all five contact sheets. Trimmed the slider close-up and kept the fade explanation with its plot. Checked settings routes and graph directions against the handlers and crossfader laws. PDF generation verified 41 pages, 33 figures with exact pixels and matching captions, 52 bookmarks, 74 contents links, searchable text and text bounds. PDF SHA-256 `05c536cfcc846efc4dbcfb3ef296efbfdc1aeb0dfab3b54f3e3e3a800897702e`. No physical screen or personal audio was used for these examples.

## Shorter LIVE tempo copy

2026-12-25, ARM64 macOS host. All 1,086 host tests, 397 focused Debian 12 ARM64 tests and the tuned engine capture/export fixture passed. The new regression crosses both 16-second model and 20-second test capture boundaries at irregular offsets, compares complete stereo history and a 119-frame PCM16 export, and checks rejection of a non-finite block without partial writes.

Separate low-priority synthetic probe on the physical GR-2, without opening audio devices or enabling application diagnostics. Matched the former per-sample copy for 16,384 combinations of lengths and offsets near wrap with a large source timestamp. Six alternating batches of 150,000 copies each measured 728–730 ns versus 353–370 ns of thread CPU per 128-frame block with matching sums. This excludes mutex acquisition and scheduling. A separate experimental bulk write to the model ring took 236 versus 231 ms per eight seconds of synthetic input in short blocks, and 229 versus 233 ms in long blocks. Excluded that mixed result. No change to model evidence, FFT, capture or playback processing.

## Quiet tempo and scratch workers

2026-12-25, ARM64 macOS host. All 1,085 host tests and 391 focused Debian 12 ARM64 tests passed. Repeated the focused run with native tempo fixtures and the benchmark module included after the isolated test directory lacked those files. In the new tests, ordinary and disarmed BPM sampling never called pool_status. The fixture returned the same BPM with and without diagnostics. A child process supplied a third 120 BPM result after disarm without incrementing its prior count of two. One- and two-finger lifts sent identical audio commands with and without release metadata. Disarming cleared the previous release and preserved active input and autosave. The internal counters are separate from the already disabled report writer and capture signals.

## Lighter pitch drags and panel turns

2026-12-25, ARM64 macOS host. All 1,083 host and 252 focused Debian 12 ARM64 tests passed. A four-contact fixture held a record, rim and push pad on Deck 1 and pitch on Deck 2. Ten pitch moves kept focus and physical fader pickup intact with no extra projection. A camera edit refreshed both decks once, reanchored without a drag and blocked the obsolete pitch target. Verified the last-setting binding stays independent in both controllers and the global snapshot.

Debian builder median thread CPU over five batches of 2,000 reports, input history off, with test audio and the same new settings snapshot on both routes. Pitch dispatch went from 56.1 to 6.5 µs and refreshing four held controls from 37.6 to 16.3 µs. Separately, seven batches of 2,500 operations comparing the settings implementations gave 12.9 to 2.8 µs per snapshot and 33.6 to 22.1 µs per alternating TOP5 event. No physical latency or FPS claim. An experimental longer-lived projection cache increased single-deck pan work and was excluded.

## Grip and playback on d1d3218

2026-12-25, ARM64 macOS host. Checked committed source d1d3218 and the 513-file package from the Debian 12 ARM64 build with 1,081 Python tests and native validation. Package SHA-256 `34f2ed53fa6fba9e4f7cd3330189b229bca7fa45ae374b3ae4bf697933301052`. Physical GR-2 runtime `c78ef92ad601fe3cd8eb1240a3c41cbe8245bbbf8845db22170a498ab0aaf959`. Verified all installed files, unchanged launcher metadata and hashes of 16 protected files across installation. Native audio binary matched ba89232.

Physical launcher protocol tests used EMBER FULL combined view, VERTICAL LEFT, two FILE decks, PHONO III and 72/288 output. The first 61.12 s and following 90.10 s with one motor each averaged 59.94 FPS with 9/3,664 and 2/5,401 frames over 20 ms. Both motors over 241.29 s delivered 14,464 frames at 59.94 FPS with three over 20 ms, worst 21.17 ms and main audio CPU averaging 990 µs per block. PLAY and REC matched the selected deck transport and cue flags in 241 status samples. Six Files cycles gave 719 frames in 12.01 s with two over 20 ms.

Four scripted dual scratch runs of about 24 s each gave 59.94, 59.94, 59.86 and 59.94 FPS, with 2, 1, 6 and 0 frames over 20 ms and helper use in 27,442 of 36,065 blocks. None of those measured playback, browser or scratch windows had a frame above 33⅓ ms. Checked guide isolation, tracking ID reuse, focus changes and two RPM toggle cycles with the displayed tempo changing from 87.7 to 118.4 and back.

With radius lock and spindle guard enabled on the stopped deck, sent one 0.18 rad turn while a second contact moved or lifted at 1 mm radius. Both report orders for each gesture yielded 329.25130355 source frames against 329.25130358 expected, then zero net displacement after return. Delayed reports in both directions also returned to origin. No output xruns, recoveries or clips. Restored transport, removed test staging and disabled diagnostics. Verified unchanged report and capture timestamps, ignored screenshot request and advancing playback. Protocol injection bypasses the touch sensor. Listening, real touch timing, physical lights, capture supply and universal frame stability remain unverified.

## Bounded lighting updates

2026-12-25, ARM64 macOS host. A simulated writer refusing every send during 12,000 alternating brightness updates grew the old buffer to 877,114 bytes and generated 12,000 requests. The new buffer held 290 bytes and one request. A partial write regression splits the initial JSON, blocks 1,000 edits, dispatches Shift while blocked, then drains the stream and checks both the latest brightness and Shift LED. With a real socket pair and a small send buffer, 12,000 edits left 71 bytes waiting on the host and 70 in Debian 12 ARM64. Both recovered with complete JSON and current panel state. All 1,081 host and 149 focused ARM64 tests passed. No launcher stall was induced on the physical instrument.

## Consistent turns when fingers lift

2026-12-25, ARM64 macOS host. On a constructed two-finger report with 35 and 60 mm starting radii, a stationary outer finger lifting inside the center hold previously left either 0.025389 or 0.1 rad of a 0.1 rad stroke depending on event order. Both orders now yield 0.1 rad in RECORD ANGLE. Checked all three travel modes, both radius lock states, moving and stationary starts, radial lifts, final turns, guard crossing, cancellation and timeout. A separate five-finger sweep over all 120 permutations, three modes, both lock states and two starts matched travel, path velocity and noise bounds within 1e-8 across 1,440 reports, one audio drag each.

All 1,080 host tests passed. Debian 12 ARM64 passed 120 focused tests, source-grid, waveform and monitor pixel comparisons and the tuned controller, slow, observer, short stroke, multi-touch, queue, rate and release suites. The 32 multi-contact cases had zero PCM difference and maximum position error 2.33e-10 frames. These are software fixtures. They do not measure sensor delivery or subjective realism. Reports separated by more than the coalescing window may reach audio independently.

## Faster multi-finger record joins

2026-12-25, ARM64 macOS host. All 1,077 host tests and 117 focused Debian ARM64 tests passed. The new full-history regression confirms the first finger and aggregate retain separate deques, capacity and prior samples after a join without new travel. Both platforms matched the preceding implementation for 3,000 randomized reports each at two, three, four and five contacts. Checked weighted changes, noise, completion flags, aggregate samples, cell widths and path velocity.

Median of four 2,500-iteration means for isolated construction with one, eight and 32 previous samples in the Debian builder fell from 25.07, 33.21 and 66.35 µs to 1.61, 1.74 and 2.04 µs. The benchmark excludes audio submission, hardware timing and rendering. Physical touch response and feel remain unverified.

## Consistent scratch feedback within a frame

2026-12-25, ARM64 macOS host. All 1,076 host tests passed. An injected change during painting clears contacts, changes a motion object's suspension and guard radius, releases radius lock and removes one of two nudge owners. The captured frame retains the correct marker, arc, spindle radius, rim and pad flags. The following frame shows the release while preserving the other owner.

Debian ARM64 passed 138 focused tests. Offscreen GLES guide reuse checks across palettes and 218 graphics comparisons passed against ba89232 native code, with zero large pixel differences. A separate software comparison of old and new contact processing with drawing calls recorded matched positions, colors and flags. Using empty drawing functions, minimum of four 12,000-iteration means per deck fell from 1.11 to 0.22 µs idle, 4.79 to 3.95 µs with one contact and 7.93 to 5.97 µs with five. This excludes real painting, lock contention and physical gesture timing.

## Playback and worker timing on ba89232

2026-12-25, ARM64 macOS host. Debian 12 ARM64 build passed required validation including 1,075 Python tests. Verified source and reproducible repackaging. Physical installation verified 513 files against runtime fd31f8bbc8bb31450f282455c60ed554dd4ae0a2177cef072405c769d6e2bf87, bundle SHA-256 d6e11a773c4c1f4437169e83b3cfb671719e77165cad621fd320a13a392d4c45. All 16 protected file hashes and launcher entry matched across the installer.

Physical GR-2 application closed. Compared prior and revised standalone guard probes on CPU 3 in both orders, 1,048,576 stereo frames per distribution. Output sums matched. Approximate mean CPU ns/frame by input follows.

| Input | Prior | Revised |
| --- | ---: | ---: |
| Below threshold | 13.74 | 13.71 |
| Isolated peak | 28.05 | 27.96 |
| Uniform 0 to 1.05 | 47.22 | 26.92 |
| Uniform 0 to 1.8 | 336.22 | 49.92 |
| Constant 1.4 | 341.57 | 38.91 |
| Uniform 1 to 2 | 710.60 | 85.38 |

On CPU 0 in both orders, 629e9bf vs ba89232 installed code, median of five probes per pass. Silent ten-minute 96 kb/s MP3 metadata took 695–696 vs 294–296 ms elapsed, 287 vs 33–34 ms reader CPU. Exact 28,800,000 frames. Fed synthetic 120 BPM fixtures in memory to the native-backed FILE worker under a simulated 350 ms cooldown permitting previews. First publication fell from 526–527 to 175–176 ms at eight seconds, 671–672 to 320–321 ms at fifteen seconds. Estimates and confidence unchanged at 119.994 BPM (0.777) and 119.996 BPM (0.877). These are component timings without concurrent playback or display.

Physical GR-2 running EMBER FULL combined, VERTICAL LEFT, both FILE PHONO III. First sample at frame 296 had eight intervals over 20 ms. The next 60.09 s averaged 59.90 FPS with ten more. Settled 90.08 s averaged 59.94 FPS, one over 20 ms, mean audio CPU about 646 µs per render block. Protocol-driven dual playback for 240.28 s averaged 59.94 FPS with two over 20 ms in 14,403 frames, mean audio CPU 995 µs per block. Six Files cycles averaged 59.86 FPS with two over 20 ms. Four 24 s scripted scratch runs averaged 59.90–59.94 FPS with 1/0/7/2 over 20 ms. Helper rendered 27,445 of 36,085 blocks. Focus changes averaged 59.94 FPS with none over 20 ms. No intervals over 33⅓ ms in these windows. Grip and hold checks passed. RPM badge read 87.7 and 118.4 across two cycles. Zero output xruns, recoveries or clips. Removed fixtures, staging and diagnostic request, restored left motor playing and right stopped, verified reports and screenshot stayed unchanged after screenshot signal while playback advanced. No inference about actual extreme scratches, analog output, listener preference or live capture reliability.

## Bound peak protection work during overload

2026-12-25, ARM64 macOS host. Address and undefined behavior sanitizers passed. Across all delays from 1 through 64, 16,384 stereo frames each, the independent full-window calculation matched every gain and both output samples exactly. Added dense random overload, adjacent values around the release bound, flat ceilings interrupted by stronger attacks, recovery and wrap. All 1,075 host Python tests passed. Debian 12 ARM64 tuned build passed guard, HF limiter, shared HF, stem, session core, USB cue and mixer checks.

Four paired runs per version, order reversed within each pair of runs, 1,048,576 stereo frames per distribution. Median builder CPU costs in nanoseconds per frame for the isolated guard follow. Stereo output sums matched in every pass.

| Input | Prior | Revised |
| --- | ---: | ---: |
| Below threshold | 9.25 | 9.25 |
| Isolated peak every 137 frames | 9.88 | 9.88 |
| Uniform 0 to 1.05 | 10.84 | 9.86 |
| Uniform 0 to 1.8 | 68.11 | 12.84 |
| Constant 1.4 | 92.06 | 12.29 |
| Uniform 1 to 2 | 119.16 | 16.05 |

This isolates the guard. It does not measure overall hardware render time or delivered audio quality.

## Reject changed files at decoder handoff

2026-12-25, ARM64 macOS host. Three regression cases failed before the change. Injected file changes during a single read, the first chunk of a two-part tempo scan and the second chunk now raise the reload error and close the child stream. All 1,075 host tests passed. Debian 12 ARM64 passed 88 playlist, timeline and tempo tests plus the pinned decoder, FILE pipeline and replacement checks. Seek PCM RMS error remained zero. No file I/O was added to audio rendering. Files already delivered or cached are outside this check. Physical media replacement was not tested.

## Batch MP3 duration reports

2026-12-25, ARM64 macOS host. 1,074 host tests passed. Debian 12 ARM64 tests passed for segmented reads, MP3 duration and gapless trim changes, bounds, cancellation, pinned decoding of CBR/VBR/untagged MP3 and WAV, FLAC and AIFF with zero reported seek error. The FILE pipeline passed staged replacement, held adoption and cache reuse checks.

Generated silent 48 kHz stereo WAVs, encoded to 96 kb/s MP3 with the builder's LAME. Pinned the reader and inherited ffprobe process to one CPU. Two passes in opposite order, five measurements per median, frame count exact in every run. Six seconds of audio took 2.64–2.70 ms before and 2.54–2.55 ms after, three minutes took 31.52–31.90 and 15.07–15.22 ms, ten minutes took 100.24–101.56 and 44.72–44.99 ms. Reader process CPU for ten minutes fell from 38.57–39.29 to 0.97–1.01 ms excluding child CPU. These timings isolate metadata work and exclude subsequent decoding, audio delivery and hardware I/O.

## Earlier BPM previews for short single-pass tracks

2026-12-25, ARM64 macOS host. The regression failed before the change at 4 s and one frame below 16 s. It now reaches a supported preview at both lengths, leaves a clip one frame below 4 s waiting and prevents inference or cache completion during the preview gap. All 1,074 host tests and 130 Debian ARM64 tempo tests passed.

Software comparison with the native 629e9bf library in the builder, two passes in opposite order. Fed synthetic 120 BPM test fixture PCM from memory to the FILE worker. A simulated 350 ms full cooldown permitted previews throughout. Time to first published estimate for eight seconds of audio fell from 388–437 ms to 32 ms, for fifteen seconds from 415–468 ms to 59 ms. The four-second fixture waited 367–370 ms after the change (369–422 ms before). All readings and confidence values matched, respectively 119.994, 119.996 and 119.938 BPM. This excludes real file I/O, screen refresh and instrument resource contention.

## Platter and WAV performance on 629e9bf

2026-12-25, ARM64 macOS host. Debian 12 ARM64 build passed required validation including 1,073 Python tests. Verified source and reproducible repackaging. Physical installation verified all 513 files against runtime 4133e164e410cfb9e05768eb1ce4d0e9803e001ac49947668a98f9d34ee03666 from bundle SHA-256 424eeb27114735f25631efa95116db5ef7b0c81e899fb08c1901a06b0bc15c17. All 16 protected file hashes and launcher entry matched across the installer.

Physical GR-2 application closed, normal scheduling CPU 2. Compared d006c23 and 629e9bf shipped libraries in both orders. At horizontal scales 0.8, 1, 1.3 and 1.75, vertical 98% of horizontal, mean CPU microseconds per strobe batch over 1,200 angles fell from 311–312 to 158–159, 288 to 129, 297 to 130 and 250 to 110. Full vertex batch hashes agreed every ninth angle at each scale. Median elapsed probe time for 12 synthetic WAV exports over five repetitions fell from 74.42/74.12 to 4.16/4.02 ms. All Track fields matched.

Physical GR-2 running EMBER FULL combined, VERTICAL LEFT, both FILE PHONO III. Early cumulative count at frame 4,073 was 16 intervals over 20 ms versus 27 at 4,072 on d006c23 and 10 at 4,078 on 2bbc017. The first sampled 60.06 s started at frame 475, averaged 59.91 FPS with ten new intervals over 20 ms. The next 90.10 s averaged 59.94 with none. Differences across launches cannot establish causation.

Protocol-driven dual motors over 240.31 s averaged 59.94 FPS, zero new intervals over 20 ms in 14,405 frames. The rolling maximum including pre-window frames reached 20.80 ms. Mean audio CPU about 1,000 µs per block. Six Files cycles averaged 59.86 FPS with three over 20 ms. Four 24 s scripted dual scratches each averaged 59.94 FPS with 3/4/6/3 over 20 ms, helper active for 27,439 of 36,085 blocks. Focus changes averaged 59.94 FPS with none over 20 ms. No intervals over 33⅓ ms in these windows. Grip, hold and return checks passed. Two RPM cycles showed 87.7 and 118.4 on the captured badge. Zero output xruns, recoveries or clips. Restored left motor playing and right stopped, cleared staging and diagnostic request, confirmed unchanged report and screenshot timestamps after screenshot signal while playback advanced. These scripts do not verify extreme-speed timing, physical finger response, listening or owner acceptance.

## Faster metadata for exported recordings

2026-12-25, ARM64 macOS host. All 1,073 host Python tests passed and the manual rebuilt. Direct probe tests cover every header byte, extra and missing bytes, empty files, uppercase extension, file identity mismatch on open and after reading, and cancellation.

Debian 12 ARM64, synthetic stereo 48 kHz signed 16-bit WAV files of 48,000 through 48,011 frames. Two passes in opposite order with six 12-file measurements each, comparing the original c600e54 module against the revision. Identical Track fields, median 10.662 and 10.667 ms before, 0.261 and 0.254 ms after. The pinned decoder tests passed WAV, AIFF, FLAC, CBR, VBR and untagged MP3, six rates and cross-track seeks with zero reported seek RMS error. Tuned FILE engine, cache, scratch boundaries, routing, publication, pipeline, prefetch, queue and replacement checks passed. No instrument performance or listening claim.

## Lower platter light calculation cost

2026-12-25, ARM64 macOS host. Host address and undefined behavior sanitizers passed the lamp tests, all 1,072 Python tests passed and the 41-page manual rebuilt. Debian 12 ARM64 tuned build passed graphics and lamp tests. The latter includes 912 moving-light cases and 2,112 byte comparisons with distinct synthetic colors for each row and phase, including clipping, minimum footprint thresholds, pixel grids, signed angles, half-bin ties and partial output capacity.

Builder timing for 3,000 moving metal strobe batches per camera after 32 warmups, original then revised then reversed. At horizontal scales 0.8, 1, 1.3 and 1.75 with vertical scale 98% of horizontal, mean CPU microseconds per batch fell from 50.95–51.26 to 33.22–33.44, 48.32–48.63 to 28.37–28.98, 48.31–48.59 to 28.36–28.94 and 40.83–41.06 to 23.93–24.04 respectively. Sampled red-channel checksums matched. These are isolated software timings, excluding SDL and display work. No new physical FPS or audio result.

## Finite pickup switch timing

2026-12-25, ARM64 macOS host. Address and undefined behavior sanitizers passed both 64-block PHONO III switch modes. Debian 12 ARM64 tuned build matched serial and parallel PCM checksums for seven modes × seven signed speed pairs, rejected invalid deck counts, incomplete cycles and combined midpoint/switch requests.

Physical GR-2, compute only, application closed, CPU 3 plus helper 0, normal scheduling. Six prototype dual FIR loops (planar vs interleaved accumulation, unroll 1/2/4) each matched 32,256 four-float reference results in the builder. Two 100-block passes in opposite order on hardware matched PCM across seven speeds in DIGITAL, PHONO III and sustained DIGITAL/PHONO midpoint modes. Even the best paired ±63.83× midpoint variant missed 192/200 deadlines (2.786 and 2.802 ms means vs original 2.833 and 2.855). No prototype retained.

Original filter, two passes of PHONO, II and III in reverse order on the second pass. Each tested one or both pickups changing every 32 blocks, 192 measured blocks per speed. Every fade reached its endpoint within 19 blocks. Repeated PCM checksums matched. No misses at the five rates up to paired ±31.71×. At +63.83× against 1×, switching Deck 1 alone incurred peaks of 3.9–4.0 frames of render deficit for PHONO, 150.2–286.2 for II and 210.7–278.8 for III. With both changing at opposite 63.83× the respective ranges were 200.4–302.2, 1304.8–1559.2 and 1118.2–1202.9 frames. These repeated synthetic switches model elapsed render debt without device writes. They do not measure xruns or actual queue depth. Each batch restored the running app and motor states, removed the temporary probes and diagnostic request, confirmed reports and screenshot stayed unchanged and verified playback advanced.

## Parallel scratch playback on d006c23

2026-12-25, ARM64 macOS host. Built d006c23 on pinned Debian 12 ARM64 with verified cached tempo components. All 1,072 unit tests and native, pixel and pipeline checks passed. Verified reproducible repacking, runtime a5645efd86e708b0966deba193d0f061db636d2e382b86b55bbc58a8331f45c4 and all 513 installed files. Protected file hashes (16) and launcher metadata matched at installation.

Physical GR-2 with application closed. The final session benchmark used CPU 3 plus an optional helper on CPU 0 with normal scheduling and synthetic inputs. Each cartridge ran serial/assisted/assisted/serial with eight warmups and 108 timed 128-frame blocks for each of seven speed pairs per pass. PCM checksums matched in all cases. Elapsed render cost at paired +63.83× and −63.83× follows. Each deadline is 2.667 ms.

| Mode | Serial mean ms | Assisted mean ms | Serial / assisted misses per 216 |
| --- | --- | --- | --- |
| DIGITAL | 3.1557 / 3.1699 | 1.9236 / 1.8990 | 216 / 0 |
| PHONO II | 3.7358 / 3.7168 | 2.1522 / 2.1309 | 216 / 0 |
| PHONO III | 3.8974 / 3.9431 | 2.2207 / 2.2625 | 216 / 0 |
| Sustained DIGITAL/PHONO midpoint | 5.0019 / 5.0228 | 2.8784 / 2.8556 | 216 / 216 |

At opposite 31.71× PHONO III went from 30 elapsed misses to zero and the midpoint from 216 to zero. At 63.83× alongside 1× PHONO III, serial had zero misses and assisted had one. The benchmark holds both records even at nominal rates. It does not exercise ALSA or measure audible playback at extreme speeds.

Installed application with temporary diagnostics, EMBER FULL combined view, VERTICAL LEFT, two PHONO III FILE decks and 72/288 output. Verified FIFO priority 10 on CPU 3 for output and CPU 0 for the helper. Ordinary dual playback completed zero helper blocks over four minutes. The scripted contact windows included independent releases and idle time. The helper completed 6,859 / 6,861 / 6,860 / 6,860 blocks out of 36,059 total blocks. These movements were not sustained extreme-speed inputs.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 61.06 | 3653 | 59.83 | 21 |
| Settled playback | 90.10 | 5401 | 59.94 | 0 |
| Both motors | 240.23 | 14400 | 59.94 | 6 |
| Six Files open/close cycles | 12.01 | 719 | 59.86 | 1 |
| Scripted dual scratch | 24 each | 1441 / 1440 / 1441 / 1441 | 59.94 / 59.90 / 59.94 / 59.94 | 3 / 6 / 2 / 2 |
| 100 focus changes | 16.02 | 960 | 59.94 | 0 |

No frame over 33⅓ ms in these windows. Early frames over 20 ms increased from nine in the previous 60-second run. Cause unverified. No output xruns, recoveries or clips. Mean output CPU was 642 µs settled and 984 µs with both motors. Both contact orders and signed hold returns reached zero displacement. All four RPM changes displayed 118.4 or 87.7 BPM as expected. Restored focus, speed and left-only motor operation. Cleared probes, staging and diagnostic request. Status, trace and screenshot timestamps stayed unchanged after a capture signal with PCM advancing in the same process.

## Independent scratch rendering on two CPUs

2026-12-25, ARM64 macOS host. Host address, undefined behavior and thread sanitizers passed session_core and file_deck_routing. All 1,072 host tests passed. Debian 12 ARM64 passed the native core, I/O, recovery, USB cue, cross-deck boundary, DJ EQ, pickup transition, FILE deck routing and session pipeline suites. Tests compare serial and assisted stems, mixed PCM, cue, EQ, partial commits, signed motion, FILE queue handoff, diagnostic gating, blocked or absent helpers and causal routing. A single-CPU software run of session_core also passed. All seven PCM checksums matched for each of DIGITAL, PHONO, PHONO II, PHONO III and sustained cartridge midpoint in the final builder comparison at 90 blocks per speed pair.

Physical GR-2, application closed, synthetic session_benchmark prototype with normal scheduling and CPU 3 as output owner. Timed elapsed render cost after eight warmups, 100 blocks per rate per pass. Tested serial, then helpers on CPUs 0, 1 and 2 for PHONO III or 0 and 1 for the other modes, then reversed. PCM checksums matched for each pair and mode. Results for CPU 0, the intended helper CPU, at simultaneous +63.83× and −63.83× follow.

| Mode | Mean elapsed ms per block, two passes | Over 2.667 ms per 200 |
| --- | --- | ---: |
| DIGITAL | 1.8986 / 1.8640 | 0 |
| PHONO II | 2.1799 / 2.1550 | 0 |
| PHONO III | 2.2595 / 2.2358 | 0 |
| PHONO III serial | 3.9459 / 3.9306 | 200 |
| Continuous DIGITAL/PHONO midpoint | 2.9044 / 2.8865 | 200 |

PHONO III opposite 31.71× elapsed misses fell from 46 to zero across 200 blocks. The sustained midpoint also missed 7 of 200 asymmetric 63.83×/1× deadlines. Earlier single-thread CPU times measure a different quantity. No device I/O inside this probe. Production scheduling and timing fields were integrated after the prototype comparison. Restored 2bbc017, original motor and focus state. Temporary probes and diagnostic request removed. No status or screenshot changes through a capture signal with PCM advancing in the same process.

## Grouped playback and cache timing on 2bbc017

2026-12-25, ARM64 macOS host. The pinned Debian 12 ARM64 build passed 1,072 unit tests and native, pixel and pipeline suites. Reused the verified source-built model components. Only engine and build provenance changed from c1d3b0a. Repacking was byte reproducible. Verified runtime c254d4536aae1f9d0269768a580e11aef432afa65e967cb227fe8ade3e5e8c5a and all 513 installed files. The 16 protected files and launcher metadata matched at the installer boundary.

Physical GR-2, normal scheduling on CPU 3, Cutglass closed. Repeated the 20,000-cell synthetic [refill test](#shorter-audio-locks-during-file-refills) comparing 97afb1e with 2bbc017. Median lock time in µs fell from 6.20–6.28 to 3.00–3.11 for appends and 6.22–6.30 to 2.95–3.08 for prepends. The corresponding 99th percentiles fell from 14.89–15.54 to 10.83–10.95 and 7.74–8.04 to 4.20–4.44. No competing audio worker in this comparison.

For each cartridge the shared session probe ran c1d3b0a, 97afb1e and 2bbc017 then reversed the order, eight warmups and 100 measured blocks per speed pair. All seven PCM checksums matched across builds for DIGITAL, PHONO II and PHONO III. Opposite 31.71× PHONO III exceeded 2.667 ms thread CPU in 12, 0 and 7 of 200 blocks respectively. On 2bbc017 the two mean times were 2.6320 and 2.6213 ms. All three cartridges still exceeded budget on every paired 63.83× block. At unity PHONO II measured 0.6726/0.6815 ms versus 0.6824/0.6492 ms on c1d3b0a. PHONO III measured 0.8941/0.8625 versus 0.8550/0.8731 ms. The probes did no device I/O. Results vary between runs.

Physical application playback used the saved EMBER FULL combined view, VERTICAL LEFT, PHONO III FILE decks and 72/288 output. Temporary diagnostics were active during these scripted windows.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 60.09 | 3599 | 59.89 | 9 |
| Settled playback | 91.14 | 5463 | 59.94 | 2 |
| Both motors | 240.26 | 14401 | 59.94 | 7 |
| Six Files open/close cycles, both motors | 12.01 | 719 | 59.86 | 3 |
| Scripted dual scratch | 24 each | 1442 / 1440 / 1440 / 1442 | 59.94 / 59.86 / 59.94 / 59.94 | 0 / 7 / 6 / 3 |
| 100 focus changes | 16.01 | 960 | 59.94 | 0 |

No frame over 33⅓ ms in these windows. No output xruns, recoveries or clips. Mean thread CPU per render block was 661 µs settled and 1,018 µs with both motors. The previous run measured 647 and 1,015 µs over different windows. No general playback speedup established. Files reported loading finished and no selection in all six cycles. Grip and signed hold returns reached zero displacement. All four RPM changes displayed 118.4 or 87.7 BPM as expected. Restored focus, speed and left-only motor operation. Cleared probes, staging and diagnostic request. Report and screenshot timestamps stayed unchanged after a capture signal with PCM advancing in the same process. No manual or listening acceptance inferred.

## Shorter audio locks during file refills

2026-12-25, ARM64 macOS host. All 1,072 host tests passed. Address and undefined behavior sanitizers passed file_cache and file_engine. Native tests cover both signs and every binary32 exponent, infinities, quiet and signaling NaNs, finite extremes, unaligned vector starts and tails. A mutex wrapper verified zero acquisitions on 2,048 invalid cells. A simulated seek under the second acquisition invalidated a matching join by epoch alone. Three acquisitions then published a valid 1,025-frame request. Debian 12 ARM64 passed file_engine, file_cache, file_scratch_boundary, file_deck_routing, file_publish, file_pipeline, file_prefetch, file_queue and file_replacement.

Compared 97afb1e and candidate with tuned -O2 on the ARM64 builder. Two runs each in old/new/new/old order. Each measured 20,000 synchronous 512-frame copies in each direction across a 262,147-frame ring with a monotonic timer immediately after lock acquisition and before release. Median lock times in ns fell from 1,042–1,083 to 333 for appends and 1,125 to 375–416 for prepends. The 99th percentiles fell from 2,458–2,625 to 1,834–1,917 and 1,334–1,375 to 625 respectively. Whole-call medians including instrumentation fell from 1,125 to 583 and 1,167 to 625–667. No competing audio thread in this test. Physical lock timing and effects on playback remain open.

## Pickup history and high-speed deadline trial

2026-12-25, ARM64 macOS host. All 1,072 host tests and the address and undefined behavior sanitizer pickup test passed. The new chronological reference covers all 257 output cursor positions at wet values 0, 0.5 and 1. The existing silence and restart checks also passed. Debian 12 ARM64 passed accurate pickup, phono phase, alignment, pickup transition, scratch quality, source transition and shared session tests. Compared to c1d3b0a, all 393,216 synthetic stereo frames matched byte for byte across the three wet values in an isolated builder comparison. The extra history uses 4,112 bytes per pickup, 16,448 bytes across two engines and two transition snapshots. The final source reproduced the tested session benchmark binary byte for byte.

Physical GR-2, normal scheduling on CPU 3, Cutglass closed, synthetic inputs only. No audio devices opened by the probes. In an initial group, scaling each input once and explicitly vectorizing the output dot product improved isolated filter times but increased whole-session PHONO III unity CPU from 0.849–0.882 to 1.227–1.272 ms. Rejected. In a second group, tested both reference builds, separate interpolation or output functions and three mirrored ring variants in both orders. Each session run used eight warmups and 100 measured 128-frame blocks per speed pair. All seven PCM checksums matched across versions for each of PHONO II, III and DIGITAL.

| Both deck rates and pickup | c1d3b0a mean CPU ms | Mirrored history mean CPU ms |
| --- | ---: | ---: |
| 1× PHONO III | 0.8571 / 0.8814 | 0.8647 / 0.8834 |
| ±11.73× PHONO III | 1.7450 / 1.7679 | 1.7085 / 1.7225 |
| ±31.71× PHONO III | 2.6281 / 2.6490 | 2.5936 / 2.5959 |
| ±63.83× PHONO III | 3.9348 / 3.8982 | 3.8792 / 3.8482 |
| 1× PHONO II | 0.6642 / 0.6506 | 0.6918 / 0.6885 |
| ±31.71× PHONO II | 2.4366 / 2.4467 | 2.3918 / 2.4071 |

PHONO III opposite 31.71× CPU over 2.667 ms on 3/14 blocks per 100 with c1d3b0a, 6/8 with 01a32df, and 0/3 with the candidate. At opposite 63.83× all blocks still missed with all three cartridges. A small sample at the deadline is sensitive to variation. The trial does not identify a unique cause of the earlier slowdown or prove a reduction in actual output xruns. Probes removed, original application reopened with left playback and Deck 2 focus, diagnostic request removed. Reports and screenshot timestamps stayed unchanged after a capture signal with PCM advancing in the same process. No new runtime installed.

## Physical playback and file browsing on c1d3b0a

2026-12-25, ARM64 macOS host. Built c1d3b0a on pinned Debian 12 ARM64 with verified cached source-built tempo components. All 1,072 unit tests and the native, pixel and pipeline suites passed. Repacking was byte reproducible. Verified runtime 62a09af6376b086f855c325642b7b08bf036de2a56f1336c86bcbd1e7312c6a9 and all 513 installed files. All 16 protected files and launcher metadata matched at the installer boundary.

Physical GR-2 with Cutglass closed, comparing 01a32df and c1d3b0a in old/new/new/old order. Warm synthetic internal storage listings of 512 empty WAV placeholders in a nested temporary folder took 173.50, 21.01, 21.26 and 176.51 ms respectively, median of five scans after one warmup, polling every 0.2 ms. Verified every sorted listing. No decoder or audio device involved.

On CPU 3, 400 blocks of 128 frames per rate with one synthetic held FILE deck gave 1019–1023 → 863–890 ns per frame at 1.0004×, 1608–1610 → 1444–1465 at 3.83× and 3337–3339 → 3173–3214 at −11.73×. All seven PCM checksums matched. The independent shared session benchmark used eight warmups and 84 measured blocks per speed pair. All seven checksums matched for each cartridge. Dual opposite 31.71× PHONO III cost 2.6268/2.6273 ms before and 2.6453/2.6622 ms after. Blocks over the 2.667 ms thread CPU budget rose from 2/1 to 9/16. Unity also rose from 0.8480/0.8568 to 0.8674/0.8691 ms. At paired 63.83× every block exceeded budget with PHONO III and DIGITAL on both builds. These were isolated compute probes with synthetic inputs.

Physical application playback used the saved EMBER FULL combined view, VERTICAL LEFT, PHONO III FILE decks and 72/288 output. Temporary diagnostics were active during these scripted windows.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 60.07 | 3599 | 59.91 | 9 |
| Settled playback | 91.10 | 5461 | 59.94 | 0 |
| Both motors | 45.04 | 2700 | 59.94 | 0 |
| Scripted dual scratch | 24 each | 1443 / 1439 / 1441 / 1443 | 59.94 / 59.78 / 59.94 / 59.94 | 3 / 10 / 4 / 1 |
| 100 focus changes | 16.03 | 961 | 59.94 | 0 |

No frame over 33⅓ ms in these windows. No output xruns, recoveries or clips. Mean thread CPU per render block was 647 µs settled and 1,015 µs with both motors. No isolated claim about autosave or early stalls. Both grip orders and signed hold returns reached zero displacement. All four RPM changes showed 118.4 or 87.7 BPM as expected. Restored focus, speed and left-only motor operation. Cleared probes, staging and diagnostic request. Reports and screenshot timestamps stayed unchanged through a capture signal with PCM advancing in the same process. Scripted checks cannot establish listening quality or manual response.

## Shared speed calculation for scratching

2026-12-25, ARM64 macOS host. All 1,072 host tests passed. Address and undefined behavior sanitizers passed the resampler test with signed adjacent floating-point values at every speed boundary. Debian 12 ARM64 passed the resampler, 3,780 exact pair cases, dual reconstruction, pickup transition, scratch quality, session core, file engine/cache/boundary and live edge checks. Both bandwidth suites passed 732 passband and 312 alias cases apiece, worst alias −89.71 dB. The existing dual-ring transition against separate filtering changed 13 of 98,304 samples by at most one PCM unit.

Compared with 5230bf8 at tuned -O2 in the builder. All seven PCM checksums matched at 100 blocks for each of DIGITAL, PHONO I/II/III and midpoint. A separate single FILE deck with synthetic stereo data and 128-frame held segments invoked log three times per frame above unity before and once after, counted via a linker wrapper. In uninstrumented 1,200-block runs in baseline/candidate/candidate/baseline order all seven FILE checksums matched. At 1.0004× mean CPU ns/frame moved from 179.5–179.9 to 167.7–168.1, at 3.83× from 242.7–244.6 to 219.1–222.1, at −63.83× from 1956.5–1959.7 to 1941.0–1941.6. Unity was 118.7–118.9 versus 117.2–118.9. A further exact-speed cache rarely hit during held motion and was discarded. These are isolated software timings. No claim about physical output or sustained deadline compliance.

## Faster large-folder scans

2026-12-25, ARM64 macOS host. 1,072 host tests passed. 119 focused tests passed here and on Debian 12 ARM64, including cancellation during alias resolution, replacement of a parent with a link outside the root, stable footer targeting and a single cursor read per press. Timed asynchronous open through sorted publication for 4,096 empty WAV placeholders in a nested temporary folder, polling every 0.2 ms, one warmup then five scans per median, f37a963/candidate/candidate/f37a963. Both complete listings matched the expected count and sort order. Host medians fell from 176–177 to 42–43 ms. Builder medians fell from 102–103 to 27–28 ms. These are warm synthetic listings. Removable media latency and physical frame timing remain unverified.

## Lower autosave cost

2026-12-25, ARM64 macOS host. All 1,069 host tests passed, including a stalled writer test that mutates both playlists and live settings after submission. 68 focused tests passed on Debian 12 ARM64. Serialized preferences matched 4e75be0 for 120 synthetic variants on each platform. The builder timed save_preferences(background=True) up to a queue sink, excluding disk and worker time, five groups of 120 calls per run in baseline/candidate/candidate/baseline order. Baseline and candidate medians in µs for empty lists were 200.84–202.21 and 94.96–95.74. For 12 entries per deck they were 206.07–207.03 and 94.77–95.18, for 512 entries 391.11–394.96 and 98.33–99.12, for 4,096 entries 1668.20–1679.40 and 124.92–126.26. Physical timing remains unverified.

## Extended playback on 01a32df

2026-12-25, ARM64 macOS host. Verified 01a32df through the pinned Debian ARM64 build with 1,068 tests, native and pixel checks and reuse of the unchanged source-built model components. Verified reproducible repacking and runtime 9b4ff9b8857bbcfa2c3aa07b276443452d27c8aaec6d1bd2bb5767633f17d16e. All 513 files verified on the physical GR-2. The 16 protected file hashes and launcher entry matched across installation.

EMBER FULL, combined view, VERTICAL LEFT, two FILE PHONO III decks, 72/288 output. These timed windows exclude the later screenshot checks and used temporary diagnostics.

| Activity | Seconds | Frames | FPS | Over 20 ms | Over 33⅓ ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early playback | 61.09 | 3660 | 59.91 | 9 | 1 |
| Settled playback | 150.16 | 9001 | 59.94 | 0 | 0 |
| Both motors | 240.28 | 14402 | 59.94 | 9 | 0 |
| Four scripted dual scratches | 24 each | 1442 / 1443 / 1440 / 1441 | 59.94 / 59.94 / 59.86 / 59.94 | 3 / 5 / 9 / 4 | 0 |
| 100 focus changes | 16.03 | 961 | 59.94 | 0 | 0 |

Mean audio thread CPU per render block was 654 µs settled and 986 µs with both motors. No output underruns, recoveries or clips were reported. The longest early frame took 37.66 ms with 10.42 ms draw, 4.26 ms report stage and 22.68 ms presentation. Preferences were being written and diagnostics were active. The trace cannot isolate a single cause or predict the same stall in ordinary use. Settled maximum was 19.64 ms and the two-motor maximum was 26.50 ms. The latter run checked Play and cue lights against the session state in 241 reports.

Both grip orders and signed returns reached zero displacement. All four speed switches yielded the expected 118.4 and 87.7 BPM. Restored focus, speed and left-only motor operation. Cleared staging and the diagnostic request. Status, frame trace and screenshot timestamps remained unchanged through a capture signal with PCM advancing in the same process. Scripted operation does not verify physical finger response, listening quality or all-day stability.

## Illustrated tap countdown

2026-12-25, ARM64 macOS host. Recaptured the new countdown from the application renderer. The previous figures were unchanged. Reviewed all five contact sheets and pages 11 and 24 at readable size. The final PDF for app revision a682e32 has 41 pages, 29 figures, 52 outline entries and SHA-256 29d2891fa76854f6c50709fedc3920952cdf1c23ab879a0c09effd27998aa453. The manual builder passed source, embedded image, text bounds, caption, navigation and bookmark checks. All 48 tap tempo and control guide tests passed. No app behavior changed and no hardware validation was performed for this documentation change.

## Reuse playlist track bounds during playback

2026-12-25, ARM64 macOS host. All 1,068 host tests passed. Compared 1,080 serialized snapshots with 5ffeb2c across nine playback policies, forward and reverse boundary crossings, queued tracks, loading and both diagnostic states. All matched. Added regression checks for half-open intervals in both directions and a queued SINGLE switch between equal-duration duplicate entries.

Debian 12 ARM64 passed 87 targeted tests and native-backed file engine, cache, boundary, routing, publish, pipeline, prefetch, queue and replacement checks. Two paired runs used a synthetic native status object with no socket, rendering or audio lock waits. Median of five groups of 30 × 512 calls per configuration. An advancing playhead inside one track on a shuffled 600-track timeline took 3.82–3.87 µs per snapshot before and 2.34–2.35 µs after. Alternating across a boundary took 3.79–3.88 versus 3.55–3.57 µs. An empty deck took 2.25–2.37 versus 1.82–1.85 µs. Physical frame-time impact remains unmeasured.

## Faster shared scratch filtering and bounded zoom copies

2026-12-25, ARM64 macOS host. With Cutglass closed on the physical GR-2, compared compute-only probes on CPU 3 compiled with -O2 -mtune=cortex-a72. Each session run covered seven speed pairs, eight warmups and 84 measured blocks per pair. Tested in both orders. All PCM checksums matched the reference.

| Mean CPU ms per 128-frame block | 1e40b71 | Shared interior loop |
| --- | ---: | ---: |
| PHONO III, seven pairs | 2.019 / 1.999 | 1.977 / 1.966 |
| DIGITAL, seven pairs | 1.286 / 1.294 | 1.227 / 1.226 |
| PHONO III, opposite 63.83× | 4.121 / 4.068 | 3.978 / 3.924 |
| DIGITAL, opposite 63.83× | 3.294 / 3.350 | 3.110 / 3.129 |

Two- and four-way unrolling worsened the fastest pair and were discarded. Some nominal-speed cases were slightly slower, including PHONO III unity at 0.871–0.872 versus 0.847–0.850 ms. The candidate still exceeded 2.667 ms of CPU on 152 and 154 PHONO III blocks and 84 DIGITAL blocks in each run. These are isolated renders without playback or capture.

Separate physical probes used synthetic ring data, 496 columns, 800 calls per size, alternating adjacent frame counts. Median elapsed time from entry until immediately before unlock, with no competing audio thread, was 8.11 µs per bin-based rebuild versus 2.72–2.76 µs bulk around 2,048 frames. At 8,192 it was 16.13–16.41 versus 9.30–9.33 µs. At 65,536 it was 182.83–195.15 versus 195.83–199.24 µs. Median total cost at that widest setting was 303.83–328.91 versus 338.24–351.48 µs. Parallel peak reductions had mixed results and were excluded. These comparisons used separate implementations. The selected threshold is conservative. Recheck the integrated build on hardware.

Host sanitizers passed the monitor and paired filter tests. Debian ARM64 covered 3,780 exact paired cases, extended overlap tests, 35 matching PCM checksums across five cartridge or transition configurations, 732 passband and 312 alias cases in each bandwidth suite. Worst measured alias level was −89.71 dB. The native monitor tests covered 704 reference cases plus seam and threshold checks. All 1,066 host tests, 60 SDL scrolling checks and native-backed gesture, queue and release suites passed.

## Tuned release playback on 1e40b71

2026-12-25, ARM64 macOS host. The pinned Debian ARM64 build passed 1,066 tests plus native, pixel and pipeline checks. Reused the verified source-built model components. Only engine and build provenance changed from 7ccd12c. The packaged engine matched the separately compiled Cortex-A72 library byte for byte and provenance recorded -O2 -mtune=cortex-a72. Verified runtime 24c163221e11211ca532f27fc8bbb64bda75b80612d47d95139002b08143de9e, reproducible repacking and all 513 installed files. Protected file hashes (16) and launcher metadata matched at the installer boundary.

Physical GR-2, EMBER FULL, VERTICAL LEFT, PHONO III on both FILE decks, combined view and 72/288 output. Temporary diagnostics enabled for these timed windows.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 60.11 | 3599 | 59.88 | 15 |
| Settled playback | 90.12 | 5402 | 59.94 | 2 |
| Both motors | 45.04 | 2700 | 59.94 | 1 |
| Scripted dual scratch | 24 each | 1441 / 1442 / 1440 / 1443 | 59.94 each | 4 / 7 / 5 / 2 |
| 100 focus changes | 16.02 | 960 | 59.94 | 0 |

No frame over 33⅓ ms in these windows. No output xruns, recoveries or clips. Mean thread CPU per render block compared with the previous generic 7ccd12c run fell from 699 to 663 µs settled and 1,050 to 1,012 µs with both motors. The workloads used the same saved setup at different times. This does not isolate a universal speedup or establish a reduction in late frames. The early and settled late counts increased from 11 and 1.

Both contact orders and signed hold returns reached zero displacement. All four RPM changes yielded the expected 118.4 or 87.7 BPM. Restored focus, speed and left-only motor operation. Cleared all temporary probes, staging and diagnostic request. Status, trace and screenshot timestamps remained unchanged through a capture signal with PCM advancing in the same process. This was scripted operation. Listening and physical touch acceptance remain open.

## Cortex-A72 release tuning

2026-12-25, ARM64 macOS host. Built the session benchmark from 7ccd12c in the Debian 12 ARM64 builder with GCC 12.2.0. On the physical GR-2, lscpu identified four Cortex-A72 CPUs. With Cutglass closed, ran on CPU 3 in normal scheduling, five variants in order then reversed for each cartridge, 88 measured 128-frame blocks per speed pair after eight warmups. Each cell below averages the two runs and seven speed pairs equally, in ms of thread CPU per render.

| Engine flags | PHONO III | DIGITAL |
| --- | ---: | ---: |
| -O2 | 2.086 | 1.316 |
| -O3 | 2.121 | 1.377 |
| -O2 -mtune=cortex-a72 | 2.034 | 1.287 |
| -O3 -mtune=cortex-a72 | 2.065 | 1.360 |
| -O3 -mtune=cortex-a72 -fno-math-errno | 2.102 | 1.365 |

All seven PCM checksums matched the generic reference in every run of each cartridge. Tuned -O2 reduced average CPU in both orders. It still exceeded 2.667 ms on 176 of 616 PHONO III blocks per run and 88 of 616 DIGITAL blocks. Both PHONO III decks at opposite 31.71× and 63.83× exceeded budget on average. The fastest DIGITAL pair also exceeded it. The benchmark opens no devices. It cannot establish delivered audio, actual xruns or frame pacing.

The Debian builder matched all 35 PCM checksums at 180 blocks per case across DIGITAL, PHONO, PHONO II, PHONO III and midpoint transition. Generic recompilation matched the installed build library byte for byte. Tuned dual resampling, session core, monitor grid, scratch quality, session I/O, phono phase and release trajectory probes passed. All 1,066 host tests passed including explicit target forwarding, legacy defaults and invalid target rejection. The profile keeps runtime numerical guards. The GPU helper and model worker retain their existing optimization levels.

## Physical playback and native timing on 7ccd12c

2026-12-25, ARM64 macOS host. Verified 7ccd12c in the pinned Debian ARM64 build, including 1,064 tests, native and rendering checks. The unchanged source-built model components were reused. Verified reproducible repacking and runtime 93604152e80c403781f1d0813e76f119de366d080e0b521a498997184bc46fb9. All 513 files verified on the physical instrument. The installer preserved 16 protected files and launcher metadata.

With the app closed, separate processes loaded the previous a005f70 and new shared libraries on the physical unit. A 16-second synthetic pulse produced 119.997 BPM on both builds. Median thread CPU over three runs for native analysis including search fell from 505 to 315 ms for mono and 505 to 468 ms for stereo. Silence returned no estimate in 443 and 97 ms respectively. These exclude decoding, model inference, budgeting and UI publication.

A synthetic FILE ring alternated adjacent frame counts and cycled 496, 480 and 408 columns. Across 500 calls after 40 warmups per size, median whole-grid thread CPU changed from 25.30 to 23.75 µs at 2,048 frames, 40.13 to 37.76 µs at 8,192 and 350.13 to 375.00 µs at 65,536. Vertex hashes matched. The widest window regressed in this single comparison. It did not time the lock separately. The runs were separated by a compiler study and installation, without frequency controls.

Playback used the standard generic -O2 engine, EMBER FULL, VERTICAL LEFT, combined view, two FILE PHONO III decks and 72/288 output. Temporary diagnostics recorded the following windows.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 60.07 | 3598 | 59.89 | 11 |
| Settled playback | 90.09 | 5400 | 59.94 | 1 |
| Both motors | 45.04 | 2700 | 59.94 | 0 |
| Scripted dual scratch | 24 each | 1441 / 1440 / 1443 / 1436 | 59.90 / 59.94 / 59.94 / 59.78 | 6 / 1 / 6 / 17 |
| 100 focus changes | 16.02 | 960 | 59.94 | 0 |

No listed window had a frame over 33⅓ ms. No output xruns, recoveries or clips were reported. Signed hold recovery returned to zero displacement. All four RPM switches showed the expected 118.4 or 87.7 BPM. Restored the prior motor, focus and speed state. Removed temporary probes, staging and diagnostic request. Status, trace and screenshot timestamps stayed unchanged after a screenshot signal while the same process advanced PCM playback. No physical listening or touch claims.

## Readable PAPER tempo and tap progress

2026-12-25, ARM64 macOS host. All 1,064 host tests and 84 targeted Debian 12 ARM64 tests passed. Reviewed a 1024 × 600 software render of PAPER with two taps and the disabled apply button. The badge matched direct SDL pixels in the batched renderer. Contrast checks across both decks of all 19 schemes require 4.5:1 for the main, secondary and deck text at rest and for the tap value and guidance against the pressed surface. Tests cover each prompt, four regular taps and four irregular taps. Physical display appearance and owner acceptance remain open.

## Faster stereo and mono tempo analysis

2026-12-25, ARM64 macOS host. All 1,062 host tests passed. The first Debian 12 ARM64 test staging omitted the benchmark script. With it present all 150 targeted tests passed. An independent direct spectrum calculation checked 24 windows of 480 new frames apiece at four frequencies, including an isolated right-channel impulse, ring overlap, mono, reversed polarity and silence.

Compared with 88239c1 on both hosts. Feature histories, summary values and candidate arrays matched byte for byte for 28 synthetic 16-second inputs and settings including quiet signals, varied transients, percussion, channel differences and whitening on or off. With whitening off, two paired Debian ARM64 runs measured CPU time for the native input step. Independent stereo noise took 100.50–100.53 ms before and 96.12–96.27 ms after. Quiet identical channels took 89.15–90.04 ms before and 57.17–57.24 ms after. Digital silence took 84.74–85.28 ms before and 23.57–23.74 ms after.

This covers the spectral input step only. It excludes decoding, worker scheduling, inference, final evidence and display. Real music accuracy, time to the first reading and playback under load on the physical instrument remain unverified for this change.

## Shorter audio locks during waveform zoom

2026-12-25, ARM64 macOS host. The native grid test passed under AddressSanitizer and UndefinedBehaviorSanitizer, including cold snapshots across the ring seam and partially or entirely unavailable windows. Compared against a005f70 on 12,000 synthetic configurations with three head positions each. The serialized bar counts, offsets, widths and peak arrays matched byte for byte. All 1,061 host tests passed.

On Debian 12 ARM64 the native grid and waveform tests passed, with 704 reference cases and no changed translated pixels across 60 offscreen SDL checks. Session I/O, core, recovery and pipeline checks passed including null PCM and decoded file cells.

In two paired ARM64 builder runs, 10,000 calls per setting used a 496-column synthetic monitor and an uncontended mutex. Timing from call entry until just before unlock includes setup. Alternating 65,535 and 65,536 frames lowered median time from 21.96–22.08 to 16.79–16.96 µs. Alternating 2,047 and 2,048 lowered it from 1.58 to 0.71 µs. Fixed 2,048-frame scrolling stayed around 0.71 µs and mean whole-call cost increased slightly from 1.75–1.76 to 1.78–1.81 µs. These are isolated software measurements. Physical frame tails and audio stability during repeated zoom changes remain unverified.

## Physical playback and BPM visibility on a005f70

2026-12-25, ARM64 macOS host. Source a005f70 passed the Debian 12 ARM64 build with 1,061 tests, native and rendering checks. Verified reproducible repacking and runtime 6076772099813559a8b4700cddc1f193432dbedaddf18f07099170e37a8ce42e. The installer preserved all 16 protected files and launcher metadata at the installation boundary. Verified 513 installed files on the physical GR-2.

Measurements used EMBER FULL, VERTICAL LEFT, combined view, two FILE decks, PHONO III and 72/288 output. These are separate timed windows with temporary diagnostics enabled. Counts over 33⅓ ms were zero throughout the listed windows.

| Activity | Seconds | Frames | FPS | Over 20 ms |
| --- | ---: | ---: | ---: | ---: |
| Early playback | 60.09 | 3599 | 59.89 | 10 |
| Settled playback | 90.09 | 5400 | 59.94 | 0 |
| Both motors | 45.06 | 2701 | 59.94 | 0 |
| Dual scratch runs | 24 each | 1440 / 1441 / 1441 / 1442 | 59.94 each | 3 / 5 / 2 / 7 |
| 100 focus changes | 16.02 | 960 | 59.94 | 0 |

No output underruns, recoveries or clipping were reported. The longest observed frame in the early window was 29.88 ms, versus 18.60 ms settled and 19.07 ms with both motors. These samples do not isolate the effect of decoding changes or establish universal frame pacing. Scripted launcher events exercised both contact orders and signed hold recovery with return to zero displacement. Screenshot requests issued 95–97 ms after speed changes yielded four readable BPM badges, alternating 118.4 and 87.7. This checks pixels, not touch latency.

Restored focus, speed and left-only motor operation. Cleared staging and removed the diagnostic request. Status, frame trace and screenshot timestamps remained unchanged through a capture signal and eight seconds of playback, with the same process and an advancing PCM pointer. Listening quality, real finger interaction and sustained capture reliability remain unverified.

## Compact launcher input decoding

2026-12-25, ARM64 macOS host. All 1,061 host tests and 145 targeted Debian 12 ARM64 tests passed. A socket test split a UTF-8 character between writes, interleaved 110 reports across five contact IDs with 50 malformed lines and checked every timestamp and input reset in order. Decoding still happens outside the display lock.

On Debian 12 ARM64 the socket-pair benchmark ran 4c491b5, candidate, candidate and 4c491b5 in separate processes with confirmed module paths. Each result was the median of five groups of 60 × 128 synthetic moves. With a no-op receiver, 32-report packets took 2.76 and 2.60 µs per report before versus 2.18 and 2.24 after. With the two-deck router and an audio stub, these times were 13.01 and 12.65 versus 12.27 and 12.57. Single-report routed timings overlapped. This measures software throughput only. Physical latency and audio quality remain unverified.

## Captured record motion cost

2026-12-25, ARM64 macOS host. All 1,060 host tests passed. Compared e008224 and the new code on synthetic two- and five-contact traces with varying cadence, mixed precision, camera changes, spindle crossings, guard and radius lock on and off. All 9,554 serialized audio commands matched. The regression test compares cached points against forced fresh projections including release state.

On Debian 12 ARM64 a synthetic two-deck 100 Hz trace with 2, 4 and 7 Hz strokes, spindle guard, radius lock and disabled event tracing took 12.65 and 12.58 µs per report before versus 11.45 and 11.30 µs after. Each run used the median of seven groups of three 6,000-report traces with a recording audio stub. The initial benchmark imported the same module twice and was discarded. Corrected runs loaded the reference and candidate modules from verified distinct paths in separate processes. This excludes socket decoding and native lock waits. It does not measure physical latency.

Native-backed controller, slow movement, observer, short stroke, multi-contact, whole gesture queue delivery, signed rates and release tests passed. The 32 multi-contact cases reported zero PCM difference and the 76 releases preserved momentum. Real scratching feel and device frame tails remain to be checked.

## Keep tempo visible during speed changes

2026-12-25, ARM64 macOS host. The new SDL software comparison failed against the pre-change source on the EMBER Deck 2 speed and travel overlays. With the fix, pixels in the complete badge matched the unobscured reference at 87.7 and 118.4 BPM with VERTICAL LEFT. Geometry checks cover both deck selections in single and combined views, all six monitor layouts, tempo on and off, pending travel changes, label fit and stable placement during expiry. Host suite passed 1,059 tests. Debian 12 ARM64 passed 130 focused tests plus the GLES guide and 218 existing pixel comparisons. No new physical timing or quick RPM pixel measurement yet.

## EMBER playback and diagnostics shutdown on ee627cb

2026-12-25, ARM64 macOS host. Verified the committed source export and Debian 12 ARM64 build with 1,056 tests and native gates. Runtime 2fa76c0279882ad17fb4cf8d97fc65f57b34d67fde1f4c721d9f7ed5c41219ad. Verified 513 installed files on the GR-2 and unchanged hashes of 16 protected files and launcher metadata at the installer boundary.

Temporary reporting enabled, EMBER FULL combined view, VERTICAL LEFT, two FILE decks, PHONO III, 72/288 output. The first 60.07 seconds of observation with one motor averaged 59.81 FPS (33 intervals over 20 ms, one over 33⅓ ms, peak 34.59 ms). The next 90.22 seconds averaged 59.89 FPS (39 over 20 ms, none over 33⅓ ms, peak 29.82 ms). Both motors averaged 59.86 FPS over 45.09 seconds (32 over 20 ms, none over 33⅓ ms). Mean render CPU was 710 µs per block in the later single-motor window and 1,084 µs with both motors. No direct comparison with a different theme or claim about the cost of large shuffle changes on hardware.

Launcher-protocol gestures on the physical instrument yielded four 24-second two-deck scratch windows at 59.94, 59.90, 59.78 and 59.86 FPS. Respectively 9, 10, 19 and 13 intervals exceeded 20 ms and none exceeded 33⅓ ms. Focus changes averaged 59.88 FPS over 16 seconds. Contact reuse cleared and both grip orders and delayed forward and reverse holds returned to zero displacement. Output counters ended at zero underruns, recoveries and clips. These are scripted tests. No listening or physical touch assessment.

The badge initially read 87.7 BPM. The pixel reader could not decode four samples requested about 95 ms after RPM changes. The button popup begins at y=78 and overlaps the digits at y=66–86. RPM was restored. Cleared staging and removed the request. After three seconds, report and screenshot timestamps stayed unchanged over eight more seconds despite SIGUSR1. The application PID, PCM owner and trigger time stayed fixed and the playback pointer advanced by 386,552 frames.

## Reuse track order for queued loops

2026-12-25, ARM64 macOS host. Compared SINGLE timeline creation with 6f061c0 on synthetic RANDOM playlists. Median group means over seven groups of 30 preparations each fell from 40.69 to 3.46 µs at 32 tracks, 578.09 to 3.55 at 512, and 2,444.08 to 3.50 at 2,048. This excludes decoding, actual button delivery and native handoff. The 1,056 host tests passed. New coverage checks duplicate track entries, independent loop origins, boundaries, starts, invalid choices and unchanged active timelines across all three orders. Debian 12 ARM64 passed 42 focused tests and native-backed engine, routing, cache, scratch boundary, publication, pipeline, prefetch, queue and replacement checks. Physical performance pending.

## File polling and queued tempo identity

2026-12-25, ARM64 macOS host. Host suite passed 1,055 tests. A synthetic idle cache and loaded repeat-all timeline with eight tracks, fixed status and diagnostics off took 4.74 µs before and 3.86 µs after per snapshot plus busy check (median of seven batches of 20,000). This excludes native locking and physical rendering. Injected SINGLE handoffs before tempo lookup and during cancellation retained the new track, boundary and epoch. Overlapping loader and cache phases kept the budget busy until both finished. Debian 12 ARM64 passed 80 focused tests, the session pipeline, file engine, cache, scratch boundary, deck routing, publication, file pipeline, prefetch, queue and replacement checks. Physical timing and listening remain untested for these changes.

## Faster autosave with shuffled playlists

2026-12-25, ARM64 macOS host. Compared preference_value against d813d9f. All 500 synthetic snapshots matched with varying path counts, shuffle seeds, orders, queues and pending restoration. Alternating seven groups of 30 calls in each version, two unchanged RANDOM decks took median group means of 0.1704 to 0.0741 ms at 32 entries each, 1.6520 to 0.0770 at 512, and 6.5452 to 0.0899 at 2,048. This covers snapshot construction only. It excludes writer submission, disk I/O, native playback and physical frame timing. The 1,052 host tests passed. Debian 12 ARM64 passed 55 focused tests and the native-backed session pipeline. On the physical instrument, verified installer and bundle hashes before removing the temporary staging files and confirmed the diagnostic request was absent. No new build was installed.

## Physical deployment and report shutdown on 12234c1

2026-12-25, ARM64 macOS host. Checked the source export from 12234c1 and the Debian 12 ARM64 build with 1,051 tests and native gates. Runtime identity b0c62f06a99a922f097199fb7b2d88f30980ab6a865fb49717e8b6ae482afe88. The installer verified all 513 runtime files on the physical instrument, with identical hashes for 16 protected files and unchanged launcher metadata across installation.

With temporary diagnostics active, 39 distinct snapshots covered 38.069 seconds of early SUGAR FULL combined FILE playback, VERTICAL LEFT, Deck 1 playing and Deck 2 stopped. The 2,272 frame intervals averaged 59.68 FPS. 29 exceeded 20 ms and one exceeded 33⅓ ms. The longest observed rolling maximum was 40.59 ms. Output advanced 1,827,200 frames with zero new underruns, recoveries or clips. Mean render CPU was 620 µs per block. Repeated reads of stale snapshots were excluded.

Removed the request at owner handover. After two seconds, status and slow-frame file timestamps stayed unchanged over a further three seconds while the same Cutglass process ran. The request remained absent. Stopped the external reader. No signal test, listening assessment, sustained playback measurement or scripted scratch run was performed on this revision. The frame measurements cover only the reporting-enabled interval.

## Diagnostics off during normal use

2026-12-25, ARM64 macOS host. All 1,051 host tests passed. The manual rebuilt with 41 pages, 28 illustrations and 52 outline entries. On Debian 12 ARM64, 49 focused Python tests and the native-backed session pipeline passed. Coverage includes request freshness and removal, a dormant writer after removal, preference saving, Settings reset, contact preservation, every monitor layout and cached Settings pixels. The reduced recovery fixture exposed a missing core guard on output errors. After correction the native recovery matrix, ALSA null, fake I/O and shared core passed. Two synthetic stereo sessions returned identical PCM and vinyl beat state over 180 blocks including a seek, scratch, release and disarming one session. The default session recorded zero diagnostic frames and no render lock timings. No physical listening or frame-rate result follows from this comparison.

## Shorter status writer work intervals

2026-12-25, ARM64 macOS host. 1,049 host tests and manual layout passed. Debian
12 ARM64 passed 32 focused writer, frame and settings checks. On the
installed GR-2 a separate low-priority process measured 3.15 ms median
CPU to summarize a synthetic 240-frame window, 1.07 ms to detach a
status object and 2.69 ms to format it in memory, over 24 iterations.
These are baseline component costs. No direct attribution of frame drops.

On the ARM64 builder, 120 alternating pairs of 14,775-byte synthetic
reports matched byte for byte. Median snapshot CPU dropped from 118 to
73 µs, worker CPU from 912 to 848 µs. A 24,441-byte sparse variant
also matched. Median elapsed publication rose from 1.68 to 4.14 ms
as the worker yielded. Median longest observed 200 µs probe sleep
per report dropped from 1.35 to 0.76 ms. Synthetic scheduling results
do not establish physical input response. No new installation.

## Frame selection and scratch input on 5e94f45

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1,047 unit tests and the
native validation suite. Source archive SHA-256
`9997db772ac90403879d7e257e8eeeb49c16cb7a3c0e97c799d5d676c95b0d3a`.
Runtime archive SHA-256
`16622c990b1256c92d858b6726148aae54077b0c2aab2c2c81ebfa5c7249a267`.
Verified byte-identical repack and all 513 installed files on the GR-2
(runtime 05e743ec25d9). All 16 protected files and launcher entry matched
across installation. Reopened in 6.22 s with original motors and focus.
Same combined SUGAR FULL setup and vertical left monitors as 68a1453.

| Physical workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.073 | 3594 | 59.83 | 23 / 0 | 615 |
| Settled | 90.085 | 5400 | 59.94 | 1 / 0 | 608 |
| Both motors | 45.059 | 2701 | 59.94 | 4 / 0 | 978 |
| Focus changes | 16.015 | 959 | 59.88 | 12 / 0 | — |
| Guide | 20.019 | 1200 | 59.94 | 0 / 0 | — |

The first sample covered 118 frames with four over 20 ms and none over
33⅓ ms. Early peak 27.62 ms versus 31.05 previously, but seven more
frames above 20 ms in the early window. Settled peak 20.47 ms. Four
approximately 24 s scripted 100 Hz dual scratch runs produced
1440/1434/1439/1440 frames, 19/26/25/17 above 20 ms and none above
33⅓ ms. Settings, Files, Guide, focus, grip, late hold recovery and two
93.0 to 125.5 BPM badge round trips passed via launcher events.
Guide WIN, PLAY, WIN selection reproduced the original WIN pixels.
Screenshot intervals excluded from timed playback windows.

Two additional 24 s runs per build quantized both arcs to a synthetic
800×480 grid. Each 2/4/7 Hz arc retained Deck 2 on releasing Deck 1,
also true on all four standard runs. Per-run medians of rolling P95
state reads during dual holds fell from 1.214/1.104 to 0.265/0.358 ms.
Input CPU P95 went from 3.949/4.058 to 3.831/3.700 ms, input lock wait
P95 from 0.040/0.039 to 0.044/0.044 ms. Grid FPS 59.86/59.61 before
and 59.61/59.69 after. Frames over 20 ms 17/23 before and 22/24 after,
none above 33⅓ ms. Separate runs and overlapping rolling windows.

Retained traces include a non-screenshot 37.67 ms frame after settled
sampling and a 30.23 ms two-contact frame, both with status publication
active. No causal inference. Output counters remained clear, with original
motors and focus restored. No manual touch or listening assessment.

## Select the frame and panel together

2026-12-25, ARM64 macOS host. 1,047 unit tests and manual layout passed.
Debian 12 ARM64 passed 87 menu, Guide and batch checks, GLES Guide
window reuse on both decks across all palettes and 218 vinyl cases
with zero large pixel differences. Tests inject Settings, Files and
Guide immediately after releasing the selection lock and verify one
lock entry with and without target textures. Additional checks verify
fader pixels during dialog opening and shallow controller field identity.

Two runs per version in ABBA order timed frame selection on the ARM64
builder with a no-op painter. Median of 13 batches of 10,000 calls
took 4.96 and 5.05 µs per call before, 1.81 and 2.08 µs after.
This excludes rendering, input contention and audio. No physical
frame or latency result yet.

## Reuse touch geometry on scratch reversals

2026-12-25, ARM64 macOS host. All 1,045 tests passed. Manual layout passed with
41 pages and 28 figures. Debian 12 ARM64 passed 125 focused geometry,
motion, grip, routing and travel tests. Regressions cover mutable camera
and resolution inputs, cache eviction, fresh source timestamps, zero
round-trip travel and invalid resolution fallback.

On the builder, two runs per version in ABBA order sent 4,100 paired
reports per run through a local socket with SPINDLE GUARD, RADIUS LOCK
and zoom compensation. Simulated 800×480 grid, 100 mm radius, 10 ms
source intervals, 0.48 radian oscillation. The two median dispatch times
were 53.33 and 53.75 µs before, 44.42 and 44.25 µs after. Median lock
time fell from 40.63–40.96 to 31.71–31.92 µs. Fake audio command
hashes, including velocity, noise and timestamp, matched on both decks.
Separate single-deck changing subpixel coordinates measured 14.50–14.71
µs before and 14.24–14.51 after, with little benefit when coordinates
never repeat. Neither benchmark establishes physical latency or feel.

## Reduce interpreter handoffs during frame status reads

2026-12-25, ARM64 macOS host. All 1,043 unit tests passed and the manual rebuilt
with 41 pages and 28 figures. Debian 12 ARM64 passed session I/O, core,
recovery and two-deck pipeline checks. Forced contention separately on
each mutex returned a miss and left the next complete read usable.
The Python fallback replaced partial output, and native frame fields
matched independent status reads.

In five ARM64 builder trials with a synthetic render thread and a
competing Python worker, 440 of 125,000 original frame reads and 153
of 125,000 new reads took over 100 µs. Alternated order, 25,000 pairs
per trial, 1 ms interpreter switch interval. Median per trial went from
12.1–12.6 to 8.5–8.6 µs. The 99.9th percentile was worse in two trials.
Separate immediate probes missed 2,138 times in 125,000 attempts.
Without the competing Python worker, medians were within 0.3 µs.
This isolates the status call. Hardware frame timing, audio continuity
and user input latency require a grouped physical comparison.

## FLAC cache and playback on 68a1453

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1,042 unit tests and the
native package checks. Source SHA-256
`4dc841811904b799b87fad5fcc02cb536dff4872e33dbfe8b2d80c38dc4eccf6`.
Runtime archive SHA-256
`22b441f861fe424da2301ee4967e4c6ae53ba7b0d383b0ab1abad1516449a155`.
Repacked byte identically. Verified runtime 2adccedad9b4 and all 513
files on the GR-2. All 16 protected files and launcher metadata matched
across installation. Reopened in 6.22 s with original motors and focus.
Same combined SUGAR FULL setup and vertical left monitors as 8e46386.

| Physical workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.056 | 3596 | 59.88 | 16 / 0 | 622 |
| Settled | 90.085 | 5400 | 59.94 | 2 / 0 | 607 |
| Both motors | 45.042 | 2700 | 59.94 | 4 / 0 | 993 |
| Focus changes | 16.032 | 961 | 59.94 | 5 / 0 | — |

The first sample covered 116 frames with six over 20 ms and none over
33⅓ ms. One early trace above 25 ms (31.05 ms, Deck 1 publishing, writer idle, 8.81 ms
input dispatch). Settled peak 21.08 ms. Deck 2 sampled decode median fell
from 172.78 to 120.93 ms across 25 distinct job counts per run. Both
reached 88 jobs. Sampling started at job 25 previously and 14 this time.
Different playlist positions and timing preclude attributing the frame
difference solely to decoding.

Physical synthetic comparison in a separate worker used seeded stereo
44.1 kHz FLAC and the native pipe and groove encoder. After one priming
pair, twelve alternating-order adjacent forward and reverse four-second
pairs took 194.86 ms median with FLAC optimizations disabled and 170.26 ms
enabled. Same build, ordinary fixed-second decoder path as control.
Matched raw and groove hashes in every pair. Excludes cache publication.

Four scripted dual scratch runs of about 24 s each at 100 Hz yielded
1437/1438/1437/1434 frames, 19/19/23/23 over 20 ms and zero over
33⅓ ms. Measured peaks 25.44–26.39 ms. Focus changes, modal checks,
independent release, late hold recovery and two 93.0 to 125.5 BPM badge
round trips passed via launcher events. Restored original motors and focus.
Zero output underruns, recoveries or clips. No listening, hand-operated
gesture or long-duration reliability claim.

## Reuse adjacent FLAC window samples

2026-12-25, ARM64 macOS host. 1,042 tests passed, including ownership and
cancellation checks. Manual rebuilt successfully. Debian 12 ARM64 passed
the native file engine, cache, scratch boundary, routing, publication,
pipeline, prefetch, queue and replacement checks. The production pipe reader
and encoder gave the same raw and groove bytes as independent source WAV
reads in six 44.1 kHz windows spanning forward, reverse and nonadjacent jobs.

On the same builder, 18 timed adjacent pairs per rate alternated order on
seeded stereo noise after a priming read. All raw windows matched with and
without reuse. Median read milliseconds fell from 9.97 to 8.43 at 44.1 kHz,
6.17 to 5.60 at 48 kHz, 18.73 to 15.75 at 96 kHz and 89.38 to 74.30
at 384 kHz. Excludes encoding and publication. Hardware timing pending.

## Seek across large FLAC blocks

2026-12-25, ARM64 macOS host. All 1,041 tests passed. Manual build passed.
Debian 12 ARM64 reproduced the old failure on the new seeded large-block
fixture. With the larger packets the pinned decoder suite passed, including
32,768-sample blocks at 48 and 384 kHz against source WAV. The file engine,
cache, scratch boundary, routing, publication, pipeline, prefetch, queue
and replacement tests passed. For ten rates from 8 to 384 kHz, 47 reverse
spot reads per rate matched the seeded WAV exactly. Ten paired interior
reads per common rate showed small median differences (9.81 to 9.95 ms
at 44.1 kHz and 5.81 to 5.83 ms at 48 kHz). No physical measurement or
general speedup claim.

## Shorter FLAC seeks for file and tempo reads

2026-12-25, ARM64 macOS host. 1,041 unit tests passed and the manual rebuilt
with 41 pages and 28 figures. Debian 12 ARM64 passed the pinned decoder
suite, seven playlist tests and file engine, cache, scratch boundary,
routing, publication, pipeline, prefetch, queue and replacement checks.

On that builder, ten paired 240,123-frame reads each at 8, 16, 22.05, 32,
44.1, 48, 88.2, 96, 192 and 384 kHz matched the old seek sample for sample.
Fixtures used seeded stereo int16 noise, alternating order and reverse
spot checks every 18,481 output frames. Median milliseconds at 44.1, 48
and 96 kHz respectively went from 11.44 to 10.00, 6.92 to 5.85 and
22.75 to 18.81. These isolated synthetic timings exclude groove encoding.
The 384 kHz noise fixture used 4,096-sample blocks because default blocks
gave a timestamp seek error on the original reader before comparison.
That decoder limitation remains open. The initial unguarded shorter seek
changed an 8 kHz tail. Retaining the original seek within 65,535 source
samples of EOF passed that regression. No new physical or listening test.

## Paired EQ and grouped drawing on 8e46386

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1040 tests, native validation
and both SDL rendering paths. Source archive SHA-256
`65d49a6c97bf84a1c1e4befbf2fc5167efc53d5adafcf9e5c48d7029481ffd5b`.
Runtime archive SHA-256
`c1da7562115721b6a69dde3a9f22b49c5bcf51a60bb0bcec09b67dde45043589`
repacked byte identically. Verified runtime 801a1b40ca73 and all
513 files on the physical GR-2. All 16 protected files and launcher
metadata matched across installation. Reopened in 6.23 seconds with
original motors. Same combined SUGAR FULL setup as 67b0bb1.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.104 | 3595 | 59.81 | 23 / 2 | 649 |
| Settled | 90.085 | 5400 | 59.94 | 2 / 0 | 640 |
| Both motors | 45.043 | 2698 | 59.90 | 12 / 0 | 1018 |
| Focus changes | 16.015 | 960 | 59.94 | 11 / 0 | — |
| Guide | 20.019 | 1200 | 59.94 | 0 / 0 | — |

The first sample covered 418 frames with none above 33⅓ ms.
Early peaks 42.04 and 34.17 ms, both with Deck 2 decoding. Status
writer active during the first. All six early trace entries had
decoding active. No causal attribution. Settled maximum 20.48 ms.
Median rolling settled P95 record submission dropped from 0.92 to
0.80 ms and monitor drawing from 1.30 to 1.23 ms. Output CPU rose
from 621 to 640 µs settled and 974 to 1018 with both motors. These
are separate runs with advancing playlists.

Four roughly 24 s scripted 100 Hz dual scratch runs yielded
1436/1432/1435/1434 frames, 21/29/26/27 above 20 ms, none above
33⅓ ms. Contact maximum 29.80 ms. All twelve sampled releases
kept the second deck held. Both grip orders and delayed reports
returned to the original head after 407.224 frames of travel.
Guide, Settings, Files, reused ID, focus, cue clearing and two RPM
cycles passed. WIN restored the same reference pixels after PLAY
inspection. The stopped cue showed 32 samples at 75 mm and zero at
110 mm. Output counts ended at zero underruns, recoveries and clips.
These are protocol checks without manual touch or listening.

Separate compute check on the GR-2, using the installed 67b0bb1
and 8e46386 libraries without opening another audio device. Eight
runs per revision in alternating pairs, low priority on the analysis
CPU. Each run fed generated stereo tones through 1200 blocks of 128
frames with simultaneous signed PHONO III strokes, EQ retargets,
type changes and crossfader edits. All 614400 output bytes identical
across runs, also matched on the ARM64 builder. Median of per-run
mean render thread CPU after 100 warmup blocks was 1134.70 versus
1107.81 µs. Individual means overlapped from ranges 1107–1165 and
1100–1160 µs. This comparison excludes hardware output and deadline
behavior.

## Process DJ EQ channels together on ARM64

2026-12-25, ARM64 macOS host. All 1040 host tests, manual layout checks and the native
DJ EQ test passed. On Debian 12 ARM64, both paired and forced scalar
EQ passed a separate scalar recurrence check across 96000 stereo
frames. Compared float output bytes and every filter delay value
after every frame during noise, silence, frequent retargets and
both EQ types. A separate variable-block comparison with c7619cf
matched all 254160 output samples and block-end filter states.
DJ EQ session, session core, mixer, HF limiter session, stem render
and cross-deck boundary tests passed.

Two warmed stereo EQs at 128 frames took 6.19 µs paired versus
10.92 µs scalar in the standalone builder test. Compared the full
session benchmark against c7619cf over seven rate pairs in DIGITAL,
PHONO, PHONO II, PHONO III and the DIGITAL / PHONO transition.
All 35 PCM checksums matched over 600 measured blocks per case.
In a separate alternating PHONO III comparison with 1000 blocks
per rate pair, mean CPU across seven pairs was 353.57 and 353.13 µs
before versus 348.27 and 349.23 µs after. Synthetic compute timings
exclude device I/O, deadline behavior and listening evaluation.

## Group consecutive SDL deck submissions

2026-12-25, ARM64 macOS host. All 1040 host tests and manual layout checks passed.
Debian 12 ARM64 passed 456 cases each on SDL software and GLES2.
The 228 clipped full assemblies on GLES2 were pixel identical with
grouping on and off across both render targets, all schemes, sizes
and sides. All 60 scrolling comparisons passed, with zero changed
stable pixels and exact grouped versus direct waveform snapshots.
Injected failures at each layer stopped submission at that layer.
Colored geometry failure still reset the blend mode. Tested helper
absence and loss of geometry support on flush.

Isolated Debian ARM64 offscreen GLES2 queue trial. Two decks,
one-pixel textures, 1182 support vertices, two moving quads, 5280
strobe and 2100 monitor vertices per deck. Synthetic support and
colored buffers held zeroed positions to isolate submission. Flush
outside timing, two 2000-frame runs per path in alternating order.
Median thread CPU was 408–410 µs direct versus 394 grouped. With
a Python worker requesting 0.5 ms CPU then sleeping 2.5 ms, two
further 5000-frame runs per path gave 417–419 µs direct and
400–402 grouped. P99 submission wall time ranged from 960 to
1027 µs direct and 933 to 934 grouped. Worker wake overshoot P95
remained around 1.34 ms both ways. This excludes real presentation,
finger latency and physical playback.

## Faster moving scratch guides and display scheduling measurements

2026-12-25, ARM64 macOS host. All 1038 host tests and manual layout checks passed.
Debian 12 ARM64 compared 3474 arc projections byte for byte with
the Python reference. Each of software SDL and GLES2 passed 18
full-frame guide comparisons across both render targets, all three
sizes and one, two or five contacts plus the 456 shared-vinyl cases.
The fixtures include a suspended contact and locked radius. With
stub line submission and 500 moving positions, best of five runs
of ten passes each, guide preparation took 13.38–13.42 to 7.63–7.64
µs per single contact frame, 22.93–22.99 to 11.46–11.48 for two
and 51.49–52.85 to 22.62–22.73 for five. These timings compare
scalar and native arc projection in the updated drawing routine.

Separate GR-2 baseline on 67b0bb1, before the new guide. Display
on CPU 2 at nice −8, FIFO output CPU 3, capture CPU 1 and analysis
CPU 0. External read-only sampling of the display task's scheduler
counters at median spacing 4.206 ms during two scripted 100 Hz
dual scratch runs. An earlier sampling attempt lost its counters
during collection and was excluded. The successful runs averaged
59.53 and 59.40 FPS with 31 and 33 frames over 20 ms, none over
33⅓ ms, no new output underruns, recoveries or clips. Both kept
independent release. Of 14 trace events above 25 ms, samples
bracketing each interval showed 1.45–5.22 ms of accumulated run
queue wait, median 2.45 ms. Display CPU ranged from 10.31 to
12.29 ms. Sampling can affect performance, includes time just
outside each interval and cannot separate blocking on rendering,
locks or interpreter access. No change to scheduling based on
this evidence. Listening, physical touch latency and the updated
guide on the instrument remain unverified.

## Monitor and sticker playback on 67b0bb1

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1038 tests and native validation,
including 456 shared-vinyl cases per renderer and 218 graphics
comparisons. Source archive SHA-256
`a2e4c4c5c9db8c2f14a9af8902393ad2462587241bd6514fe67a66f296027be1`.
Runtime archive SHA-256
`57a434e2a4c60efa86473ca49a0628f05a8b193ce1f9bb6145eedee7eb4b98b3`
repacked byte identically. Verified runtime 03f442042d44 and all
513 files after installing on the GR-2. All 16 protected files and
launcher metadata matched. Reopened in 6.22 s with original motor
states. Same combined SUGAR FULL setup as 0221582.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.071 | 3592 | 59.80 | 26 / 1 | 634 |
| Settled | 90.085 | 5400 | 59.94 | 7 / 0 | 621 |
| Both motors | 45.059 | 2700 | 59.92 | 10 / 1 | 974 |
| Focus changes | 16.015 | 956 | 59.69 | 14 / 0 | — |
| Guide | 20.019 | 1200 | 59.94 | 0 / 0 | — |

The first sample covered 296 frames with none over 33⅓ ms.
Early worst 38.33 ms, 36.47 drawing and 11.39 display CPU.
The second deck was encoding. Scope drawing occupied 13.32 ms
of wall time. Settled maximum 23.06 ms. Both motors peaked at
34.80 ms with file work idle, 33.38 drawing and 12.18 display CPU.
These intervals include waits. The measurements do not identify
the cause. At event 40, the last 32 events and archived event 6
retained all three peaks. Later Guide screenshots took 38–45 ms
and did not replace them. The initial and restored WIN images
matched the reference and the PLAY image differed.

Four roughly 24 s scripted 100 Hz dual scratch runs yielded
1436/1435/1434/1435 frames with 23/25/24/26 above 20 ms, none
above 33⅓ ms. Contact peak 31.46 ms with 12.35 ms display CPU.
Independent releases, Guide, Settings, Files, reused contact ID
and focus changes passed. Grip order and late motion checks
returned to the same head after 407.224 frames of travel.
Stopped cue showed 32 samples at 75 mm and zero at 110 mm.
Clearing restored both to zero without head movement. Two RPM
cycles showed 93.0 and 125.5 BPM. Output counts ended at zero
underruns, recoveries and clips. These protocol checks do not
establish an overall FPS improvement, dense-loop performance on
hardware, listening quality, physical finger feel or LED appearance.

## Consistent monitor zoom and faster loop boundaries

2026-12-25, ARM64 macOS host. All 1038 host tests and manual layout checks passed.
Debian 12 ARM64 passed 15 monitor and landmark checks. A simulated
linked edit during the first native read kept both lanes at the old
window and gain, then applied the change to both on the next frame.
Compared 2000 seeded host draw streams with 592c68f across five
layouts, both lanes, four bar configurations, varied zoom, loop
periods and cues. Packed rectangle bytes, colors, labels and cue
commands matched exactly. The cache stayed within 1024 entries.

ARM64 builder timings per lane in µs, best of three runs of 350
moving heads after 32 warmups. Window 65536 frames, vertical 438
pixels or horizontal 480 pixels, stub SDL output. For one-frame
loops, vertical went from 1090.5 to 114.7 and horizontal from
810.4 to 120.4. At 4096 frames per loop the values were 164.6 to
21.7 and 112.0 to 20.2. These stress cases isolate the cost of
preparing boundary draws. Physical frame and audio results pending.

## Project marker stickers in one native call

2026-12-25, ARM64 macOS host. All 1036 host tests and manual layout checks passed.
Debian 12 ARM64 passed 456 shared-vinyl pixel and full assembly
cases each on software SDL and GLES2. On each path 1800 batches
matched the scalar sticker vertices byte for byte across three
sizes, five styles, three positions, counts 1–8 and five angles.
Separate native checks rejected a short buffer and counts 0 and
9 without writes.

On the same builder, best of three 20,000-call timings with a
stub draw sink for ARROW gave 5.04 to 3.72–3.76 µs per deck with
one sticker, 13.47 to 3.84 with four, 24.72 to 4.06 with eight.
For two decks with one LINE each and both record layers, paired
geometry calls took a median 13.17–13.21 versus 10.25 µs idle.
With a synthetic Python worker requesting 0.5 ms CPU then sleeping
2.5 ms, two 12,000-pair trials had 5 and 3 pairs above 100 µs
before and zero in both after. Caller slept 0.4 ms every ten
pairs with a 1 ms interpreter switch interval. No actual display
submission, input latency or physical FPS measured in these timings.

## Keep peak deck frames for diagnosis

2026-12-25, ARM64 macOS host. All 1036 host tests and manual layout checks passed.
Debian 12 ARM64 passed 18 frame profile and writer checks.
The trace retains 32 recent events and up to three older rows.
Peak sequence numbers reference the rolling ring until eviction,
then archived_peaks. A two-entry test exercises exclusion, turnover,
replacement and earlier detached snapshots. Serialization encodes
one archived row at a time. First minute starts at display loop
entry. Contact takes precedence over elapsed time. File activity
is sampled independently. No performance gain or instrument result
claimed for the new fields.

## Short track preview and playback on 0221582

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1035 tests and native validation.
Source archive SHA-256
`4d4670ffce9ea0e9bc4323673946c7e1920fa34020aa2ccaf27913442821c370`.
Runtime archive SHA-256
`b97cb93b3c52149a52e6c4f34ef008805917ce73f57c87ca35683dec72a5fc65`
repacked byte identically. Verified runtime 4909f206e6c9 and 513
files on the physical GR-2. All 16 protected files and launcher
metadata matched across installation. Reopened in 6.22 seconds
with original motor states. Same combined SUGAR FULL setup as 553f86e.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.073 | 3590 | 59.76 | 24 / 1 | 648 |
| Settled | 90.085 | 5400 | 59.94 | 4 / 0 | 630 |
| Both motors | 45.042 | 2700 | 59.94 | 6 / 0 | 990 |
| Focus changes | 16.015 | 960 | 59.94 | 9 / 0 | — |

The first sample already counted one long frame in 355. The trace
showed 46.30 ms including 44.92 ms drawing before this window.
The next was 34.98 ms including 21.16 ms presenting. Neither was
a screenshot. Settled maximum 22.66 ms. Median rolling settled P95
FILE polling 0.86 ms versus 0.87 on 553f86e. No clear gain.

Four scripted dual scratch runs of about 24 s yielded 1434/1435/1437/1432
frames with 26/26/21/29 over 20 ms and none over 33⅓ ms.
Independent releases, Guide, Settings, Files, tracking ID reuse and
focus changes passed. Grip order and delayed moves returned to the
same head after 407.224 frames of travel. PLAY reports stayed on
for 46 dual motor samples. Stopped REC reports followed cue placement
and clearing. The 75 mm ring showed 32 samples and the initial 110 mm
radius zero. Clearing restored both to zero with no head change.
Two RPM cycles showed 93.0 and 125.5 BPM. Output counters ended
at zero underruns, recoveries and clips. These are protocol checks,
without listening, finger feel or physical LED confirmation.

Separately on the instrument, an isolated analysis worker processed a
12 s synthetic 120 BPM WAV with ready file metadata and full admission
delayed one second. First publication took 1.399 and 1.382 s without
preview versus 0.392 and 0.380 s with preview. All read 119.994 BPM,
confidence 0.922 on completion. Partial results stayed out of cache.
This excludes loading and display and does not predict speed or
accuracy on music.

## Earlier BPM for short tracks played once

2026-12-25, ARM64 macOS host. All 1035 host tests and manual layout checks passed.
Debian 12 ARM64 passed 82 focused tempo tests. Four single-pass
native cases at 4, 8, 12 and 15 seconds matched completed native
evidence within 0.6 BPM of 70, 90, 174 and 112 BPM respectively.
Silence produced no preview. Software tests check the four-second
boundary, exact sample count, bass support, rival veto, separate
full admission, cache timing and unchanged stricter loop policy.

An exploratory host sweep used the six existing synthetic PCM fixture
modes at 4, 6, 8, 12 and 15 seconds for 16 rates from 60 to 239 BPM.
The native support check plus single-window rival veto admitted
3/10/75/88/92 of 96 cases respectively. All 268 admitted values
were within 0.6 BPM. The other 212 cases did not qualify for early
display. This tests deterministic source patterns, without measuring
time to display, real music accuracy or the physical instrument.

## Read ready file snapshots without yielding

2026-12-25, ARM64 macOS host. All 1032 host tests and manual layout checks passed.
Debian 12 ARM64 passed file_engine, file_cache, file_scratch_boundary,
file_deck_routing, file_publish, file_pipeline, file_prefetch,
file_queue and file_replacement. Verified a busy read leaves the
destination untouched, retry returns a new epoch, and a subsequent
refill updates loading state and range.

Two ARM64 builder runs each measured 12,000 pairs of native FILE status
reads with a synthetic Python worker requesting 0.5 ms CPU then
sleeping 2.5 ms. The caller slept 0.4 ms every ten pairs, with a
1 ms interpreter switch interval. Old direct ctypes calls had 46 and
67 pairs over 100 µs, versus zero in both new runs. Single idle reads
took about 0.52 and 0.47 µs. No real playback or audio owner in that
comparison. Physical timing remains open.

## Transport lights and Guide on 553f86e

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1031 tests and native validation.
Source archive SHA-256
`e3fa8c14824ea5b3d27067ea88f1fb29448b142d8a1bc8b20d7ab3889e6b4fe6`.
Runtime archive SHA-256
`2ce57a18505dbe90180e9cb76040faf28852c6bb567c2495dd3835df053476e4`
repacked byte identically. Verified runtime 8cd11e8e844b and all 513
files on the physical GR-2. Same 16 protected files and launcher
metadata across installation. Reopened in 6.24 seconds with original
motor states. Same combined SUGAR FULL setup as bc9fc79.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.073 | 3592 | 59.79 | 26 / 1 | 644 |
| Settled | 90.102 | 5401 | 59.94 | 2 / 0 | 632 |
| Both motors | 45.042 | 2700 | 59.94 | 3 / 0 | 981 |
| Focus changes | 16.015 | 960 | 59.94 | 5 / 0 | — |

Sampled early maximum 33.83 ms and settled maximum 21.29 ms.
Median rolling settled P95 light work fell from 1.00 to 0.25 ms,
input CPU from 1.26 to 0.87 ms and dispatch from 2.31 to 1.89 ms.
Four scripted dual scratch runs of about 24 s yielded
1428/1433/1442/1435 frames with 36/24/14/24 above 20 ms, none
above 33⅓ ms. Results vary enough to preclude a general FPS claim.
Reported PLAY stayed on in 46 samples with both motors on. Stopped
Deck 2 reported REC off/on/off with its temporary radial cue and
PLAY off throughout. The 75 mm marker went 0/32/0 pixels with zero
head displacement. Grip order, delayed travel, independent release,
reused ID, modal navigation and RPM badge checks passed.

Guide preparation took 92.62 ms. No first-entry Guide trace above
25 ms except diagnostic captures. Settled 1201 hits in 20.036 s,
none over 20 ms. Six scripted cycles after Files with Shift held
through entry gave two intervals over 20 ms in 780 frames. Six
quick releases gave two in 720 frames with 12 misses vs 18 misses
and 15 intervals previously. No traced Guide interval above 25 ms
in those cycles. WIN and PLAY checksums matched, including WIN
after Files. Staging cleared. No new output xruns, recoveries or
clips. The LED checks read application reports. Actual lamps,
listening, input supply and touch latency remain unverified.

## Read transport lights without waiting on the audio lock

2026-12-25, ARM64 macOS host. All 1031 host tests and manual layout checks passed.
Debian 12 ARM64 passed cue_recall, file_queue, file_deck_routing,
file_engine, session_core, session_io, session_recovery and
source_transition. Checked fresh reads while holding the deck mutex,
both initial motor states, ring expiry, mode changes, rejected and
successful file exchange, queue replacement, route restore and clear.
The intermediate bookmark switch in file exchange stays private.

An isolated ARM64 contention check made 500 native reads per version
at 333 µs requested sleep intervals with a separate thread requesting
650 µs inside the mutex and 850 µs outside. P95 elapsed time changed
from 796 µs for try-lock with blocking status fallback to 0.125 µs
for a single lock-free read. This deliberately contended comparison
excludes Python, sockets and actual audio. Panel LED output, real
frame effects and physical response remain unverified.

## Keep Guide images while opening one menu

2026-12-25, ARM64 macOS host. All 1031 host tests and manual layout checks passed.
Debian 12 ARM64 passed 85 focused tests, GLES Guide comparisons and
218 record cases. Checked complete asymmetric RGB surfaces after
alternating Files and Settings, repeated Guide comparison to direct
pixels, Shift release during entry and both menus requiring their
own surfaces. Three transition textures remain allocated.

Physical baseline on bc9fc79 before this change. After opening and
closing Files, six scripted Guide cycles with Shift held through
entry took 720 frames with three over 20 ms. Repeating with Shift
released about 90 ms after MIX press took 720 frames with 15 over
20 ms and one 26.99 ms settled Guide frame. No intervals over 33⅓
ms, no new output xruns, recoveries or clips. This small sample does
not isolate timing effects from other workload changes.

## Guide and file refill timing on bc9fc79

2026-12-25, ARM64 macOS host. Debian 12 ARM64 passed 1031 tests and native validation.
Source archive SHA-256
`ffc019463cb59332583d872a3312b216b4d455c035a21994c4a9980ea47ea530`.
Runtime archive SHA-256
`61641ea81f1c879a007b9981f9bf223b3c08f35d521225277b1352e4d2987346`
repacked byte identically. Verified runtime 920ec1c24aa2 and all
513 installed files on the physical GR-2 with 16 protected files and
launcher entry unchanged across installation. Reopened in 6.09 s
with original motors. Same combined SUGAR FULL setup as 8174b6a.

| Workload | Seconds | Frames | FPS | Over 20 / 33⅓ ms | CPU µs/block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early | 60.089 | 3597 | 59.86 | 24 / 0 | 638 |
| Settled | 90.085 | 5400 | 59.94 | 5 / 0 | 634 |
| Both motors | 45.042 | 2700 | 59.94 | 6 / 0 | 988 |
| Focus changes | 16.015 | 960 | 59.94 | 9 / 0 | — |

The first sample at 294 frames already included a 36.83 ms frame.
Four 24 s scripted dual scratch runs gave 1434/1435/1436/1429 frames,
29/24/22/33 over 20 ms, none over 33⅓ ms. Grip order, delayed
motion, independent contact release, reused ID, menus, RPM and radial
cue tests passed. No new output xruns, recoveries or clips.

Guide preparation took 93.61 ms before audio vs 62.76 previously.
First opening produced no traced Guide intervals above 25 ms except
diagnostic captures. Settled 1200 frames in 20.019 seconds with none
over 20 ms. WIN and PLAY checksums matched the prior build. WIN
also matched after Files. The later trace included 29.37 ms moving
and 26.67 ms settled without screenshots. Several openings intervened,
so attribution needs separate tests.

Repeated silent WAV measurements on the GR-2 gave FFmpeg/direct read
62.962/7.223 ms and four-second cache preparation 101.961/60.035 ms,
matching raw and groove hashes. On CPU 0, twelve alternating pairs
after two warmup pairs of deterministic stereo floats in a separate
process produced identical retained bytes. Median thread CPU was
69.827 ms full and 57.882 ms trimmed. No audio devices opened by the
benchmark. Staging cleared. No physical listening or touch claims.
