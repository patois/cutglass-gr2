# Cutglass roadmap and handoff — 2026-12-29

This is the single authoritative document for current task status, remaining
work and handoff. HANDOFF.md is a redirect, not a second status record.
[VALIDATION.md](VALIDATION.md) retains dated evidence, including historical
failures and superseded builds; [README.md](README.md) describes current usage
and [CONTROLS.md](CONTROLS.md) covers every control/page.
[MODEL.md](MODEL.md) / [SCRATCH_ENGINEERING.md](SCRATCH_ENGINEERING.md)
describe the signal and motion models. Historical detail also remains in Git.

## Folder search and FILE track selection — 2026-12-29

**Installed on the physical GR-2. Scripted checks passed.** Source `c6894a5`
supersedes the original search installation below. Development runtime
`918d8dc65ec8255fa24db5fd2be69f45c0118c5a024920705bcfc2fd920cffb6`.
All 513 installed files verified. The 18 protected file hashes and launcher
entry were unchanged. The public release was not updated.

SEARCH visits the current folder and its descendants. The keyboard shows
the starting path. Open `/media` to search across drives. Plain Operator
turns in FILE playback wrap the track preview in both directions. The popup
shows wrapped neighbors without duplicating short lists. Browser navigation
stops at the ends. Confirmation, automatic playback and repeat are unchanged.
See [controls](CONTROLS.md#ordered-file-browser).

All 1,222 Python tests passed on the host and Debian 12 ARM64. The final
ARM64 build passed the native and graphics checks with verified reuse of
the unchanged source-built tempo runtime and model. The tempo worker was
rebuilt. A synthetic USB cue FIFO timing assertion failed intermittently
during an earlier build. Three consecutive single-CPU reruns and the final
single-CPU build passed without changing the assertion. This does not
establish USB audio reliability.

On the GR-2, separate scripted checks exercised the installed modules
offscreen without taking over audio or input. A `.wav` query under
`/media/internal` found 4,754 matches without visiting the USB root.
The mounted USB drive and a nested test folder each returned just the
temporary silent WAV. Searching `/media` returned 4,764 matches including
the fixture. USB cancellation passed. Removed the fixture and verified
the original USB inventory and file sizes. Synthetic Operator events passed
324 preview cases across all nine playback policies and six list lengths,
including single-track and 63-track lists. Browser navigation remained bounded.

Pending live application startup, hands-on touch and Operator checks and
playback continuity during a scan.

## Original browser search — 2026-12-29

**Previous installation.** The original SEARCH scanned supported
audio filenames across `/media`, including internal storage and mounted USB
drives. The US QWERTY touch keyboard submits a case-insensitive substring.
The temporary folder shows source directories and retains ordered selections
across searches and deck changes. CANCEL SEARCH invalidates pending results
immediately. A drive read already in progress may delay the folder refresh.
See [browser controls](CONTROLS.md#ordered-file-browser).

Source `27f6495` built on Debian 12 ARM64 with the pinned compiler and
verified reuse of the unchanged source-built tempo runtime and model. The
tempo worker was rebuilt. All 1,219 Python tests, native and graphics checks
and package verification passed. Accelerated keyboard rendering passed on
both symbol layers. The browser now uses integer source rectangles on SDL
software renderers to prevent clipped text, including a missing underscore.

Previously installed development runtime
`b52009668e9435ad54fac4f9687d2a3a26be889022b6ab78949d5081119ef558`.
Both saved playlists passed the pre-update file check. All 513 installed
files verified. Hashes of 18 protected files and the launcher entry matched
across installation. The public Beta 2 release is unchanged.

A separate process on the physical GR-2 exercised the installed browser
with scripted touch events, software rendering offscreen and no audio
session. Both keyboard layers passed. CANCEL SEARCH returned to the folder
in 0.36 ms in one trial, measuring handler return only. A subsequent
`.wav` query found 4,763 matches in 12.72 seconds without a read warning.
Selection survived returning to Files. A later scripted test on the physical GR-2
found a temporary silent WAV on a mounted USB drive alongside 4,754 internal
matches. Cancellation after reaching USB and ordered selection across drives
passed. Removed the fixture and verified the original USB inventory and sizes.

## Beta 2 ARM64 downloads — 2026-12-29

**Published and verified.** The [Beta 2 pre-release](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.2)
now includes the previously launch-verified ARM64 package, matching installer,
FFmpeg source and checksums alongside the original source pair. Use the
installation instructions on the release page. The tag and installed build
were unchanged at publication. [Publication checks](VALIDATION.md#beta-2-binary-publication)
cover packaging and public assets. Physical acceptance and the Ubuntu CI
follow-up below remain open.

## 0.3.0 Beta 2 — 2026-12-26

**[Published as a pre-release](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.2)
and launch-verified on the physical GR-2. Owner acceptance remains open.**
Both asset hashes matched the audited files. An unauthenticated GitHub API
request confirmed the public pre-release and both attachments.
Main fast-forwarded through
b8717c8. Tag v0.3.0-beta.2 points to 17fdc99, previously installed as aac8b2d2.
The browser search development build above supersedes that installation. The source archive
and checksum were uploaded manually after Ubuntu CI stopped on a compiler
warning. Resolve the host warning and repeat CI before the next release.
Keep the tag fixed and use a new version for source changes.
[Validation](VALIDATION.md#beta-2-deployment-and-draft),
[release notes](RELEASE_NOTES.md) and [controls](CONTROLS.md).
Repeat grouped playback, scratch and Files tests before attributing any
performance change to Beta 2. Listening, touch feel, sustained load and
LIVE USB reliability remain open.

## Reduce peak guard work during sustained overload — 2026-12-26

**Implemented and validated in isolation.** Reuse the nearest pending ceiling to bound how far gain can recover. Drop a redundant preceding recovery deadline when the next ceiling is tighter. Guard delay and output are unchanged in exact comparisons. [Checks and GR-2 timings](VALIDATION.md#reduce-peak-guard-work-during-sustained-overload). Installed 083439e predates this change. Check combined playback, scratch and Files behavior in the next grouped test.

## Keep listed folder navigation off storage — 2026-12-26

**Implemented and validated in software.** Opening a displayed directory or navigating up queues the already known path. The scan worker checks each component, rejects changed links and drops obsolete results. Files now offers recovery hints for missing, changed and unreadable folders. Updated [controls](CONTROLS.md) and [manual](docs/manual/MANUAL.md#load-a-playlist-and-choose-the-next-track). [Checks](VALIDATION.md#keep-listed-folder-navigation-off-storage). A blocked system call can still delay the next listing. Bookmark availability, target deck transfer and individual file selection still perform input-side checks. Physical timing awaits grouped testing. Installed 083439e predates this change.

## Reuse unchanged Files pixels on exit — 2026-12-26

**Implemented and validated in software.** Check the last displayed folder against the retained entry image once when Files starts closing. Repaint on changes and invalidate when Guide reclaims storage. No extra textures. [Pixel tests and timings](VALIDATION.md#reuse-unchanged-files-pixels-on-exit). Compare repeated browser visits in the next grouped physical test. Installed 083439e predates this change. The two longer browser frames in that run remain unattributed.

## Cross-check the last rounded step of a brake — 2026-12-26

**Implemented and validated in software.** Limit residual spin after a steady approach when the final movement fits within endpoint rounding. [Method](SCRATCH_ENGINEERING.md#braking-after-a-steady-approach) and [validation](VALIDATION.md#cross-check-the-last-rounded-step-of-a-brake). The reverse 75 mm stop replay improved from 0.737× to 0.458× residual speed. Some easing strokes still slow too far. Check both directions at the next grouped instrument test. Installed 083439e predates this change.

## Physical playback and early tempo on 083439e — 2026-12-26

**Installed and partially validated on the physical GR-2.** Both motors averaged 59.943 FPS over 14,404 frames, all under 20 ms. One interval over 20 ms in 5,764 scripted two-deck scratch frames. No output xruns, recoveries or clips. Synthetic beats yielded early readings in about half the native analysis CPU time. Rounded glides and brakes improved but some stops still drift. [Measurements](VALIDATION.md#physical-playback-and-early-tempo-on-083439e). Playback restored and diagnostics confirmed off. Next address residual release errors without losing slow glides. Finger feel, listening and real-track timing remain open.

## Show an early FILE tempo while scanning — 2026-12-26

**Implemented and validated in software.** A clear pulse in the first eight seconds of a longer track can appear before the full 16-second region. SCANNING stays visible until completion. Updated the card, popup, Guide and [illustrated manual](docs/manual/MANUAL.md). [Evidence and limitations](VALIDATION.md#show-an-early-file-tempo-while-scanning). Included in 083439e. Real-track accuracy and time to the first visible result remain open.

## Measure and tune BPM input work on the physical GR-2 — 2026-12-26

**Implemented and validated in isolation.** GCC now unrolls two adjacent paired butterflies in the ARM64 middle FFT stages. Discarded a different input pairing that only looked faster in the builder. [Timing and exact checks](VALIDATION.md#measure-and-tune-bpm-input-work-on-the-physical-gr-2). Included in 083439e.

## Compare eight BPM lags per pass on ARM64 — 2026-12-26

**Implemented and validated in software.** Pair adjacent lag calculations while retaining scalar accumulation order for each. [Timing and comparison](VALIDATION.md#compare-eight-bpm-lags-per-pass-on-arm64). Detector inputs, thresholds and persisted results unchanged. Included in 083439e. Model and full-track timings remain open.

## Show failed BPM scans as RETRYING — 2026-12-26

**Implemented and validated in software.** Distinguish an initial queue from a failed scan on the card, waveform, Tap Tempo panel and Guide. Updated [controls](CONTROLS.md#tap-tempo-and-readable-bpm-field), README and [manual](docs/manual/MANUAL.md#match-tempo-and-correct-the-bpm-reading). [Validation](VALIDATION.md#show-failed-bpm-scans-as-retrying). No controls or retry timing changed. Physical status appearance and manual walkthrough remain open. Included in 083439e.

## Reduce residual spin after a steady approach — 2026-12-26

**Implemented and validated in software.** Use the three intervals before braking to check the starting speed. On a consistent ramp, correct excess spin using the final window and its rounding error. [Results](VALIDATION.md#reduce-residual-spin-after-a-steady-approach). Some near-stops still release above zero and some easing strokes slow too much. Scripted signed releases checked on 083439e.

## Slow glides across pixel boundaries — 2026-12-26

**Implemented and validated in software.** A final touch step within one cell may sustain a slower glide after two fast intervals. Continue to require evidence of net travel and guard against turns. [Rounded arc comparisons](VALIDATION.md#slow-glides-across-pixel-boundaries). Followed by the braking correction above. Both checked on 083439e.

## Physical playback and source tempo on 611a6f4 — 2026-12-26

**Superseded by 083439e.** Both motors averaged 59.943 FPS with all 14,401 frames below 20 ms. One interval over 20 ms in 5,765 scripted scratch frames. No output xruns, recoveries or clips. The isolated audio comparison saved 6.4% CPU time. Scripted glides improved with coordinate bounds but rounding still produced asymmetric releases and excess braking momentum. [Results](VALIDATION.md#physical-playback-and-source-tempo-on-611a6f4). Playback restored, diagnostics off. Small-radius rounding improved in 083439e. Real finger response and listening remain open.

## Remove duplicate beat tracking from audio delivery — 2026-12-26

**Implemented and validated in software.** The app leaves source BPM analysis to the worker. Native compatibility sessions retain their separate input and vinyl feature streams. Capture changes, including two-deck restores, now establish an explicit boundary for LIVE BPM history. [Checks and timing](VALIDATION.md#remove-duplicate-beat-tracking-from-audio-delivery). Installed with 611a6f4. Physical synthetic timing improved. Real source changes still need listening and BPM confirmation.

## Scratch releases with rounded touch coordinates — 2026-12-26

**Implemented and validated in software.** Check cumulative travel after a sharp slowdown and resolve braking over three intervals when individual speed drops are ambiguous. Explicit stops and delayed-lift guards remain. The small-record replay still undershoots half-speed and overestimates some brakes. [Comparisons](VALIDATION.md#scratch-releases-with-rounded-touch-coordinates). Tested with scripted releases on 611a6f4. Directional variation on rounded paths, hand feel and listening remain open.

## Physical release and installation checks on ec1a129 — 2026-12-26

**Superseded by 611a6f4.** Both motors averaged 59.943 FPS for 240 seconds. One interval above 20 ms, peak 21.10 ms. No output xruns, recoveries or clips. Precise scripted strokes met release targets but adding one-pixel bounds defeated the correction. See the subsequent rounded-coordinate changes. All 400 eligible assets shared. Restored playback and confirmed diagnostics off. [Results](VALIDATION.md#physical-release-and-installation-checks-on-ec1a129). Physical feel, listening and bookmark button acceptance remain open.

## Reduce excess scratch momentum during sustained braking — 2026-12-26

**Implemented and validated in software.** Limit extrapolated spin when the last three intervals show two drops beyond coordinate and clock uncertainty. Taper the correction near the uncertainty threshold and on easing glides. No held motion, DSP or control change. [Evidence and limitations](VALIDATION.md#reduce-excess-scratch-momentum-during-sustained-braking). Scripted precise cases passed on ec1a129. One-pixel cases need work. Listening and fingertip assessment pending.

## Preserve a slower steady stroke after braking — 2026-12-26

**Implemented and validated in software.** Limit undershoot on lift after the record slows to a new steady speed. Include endpoint uncertainty and retain stop and freshness guards. [Synthetic comparisons](VALIDATION.md#preserve-a-slower-steady-stroke-after-braking). Signed slowdowns on ec1a129 improved only without coordinate bounds. Actual scratch feel and listening remain open.

## Hold the highlighted bookmark through Operator release — 2026-12-26

**Implemented and validated in software.** Prevent an Operator push from opening a different folder or requesting removal of a different shortcut after navigating back to the same action. Corrected browser help and grouped bookmark instructions in the [control reference](CONTROLS.md) and illustrated manual. [Checks](VALIDATION.md#hold-the-highlighted-bookmark-through-operator-release). Physical control acceptance remains open.

## Reuse unchanged Files slides and defer parent lookup — 2026-12-26

**Implemented and validated in software.** During entry, reuse the existing Files target until the frozen list, palette, deck, modifiers or policy change. Bypass reuse for overlays and contacts. Opening the saved folder defers parent resolution to the worker. Activation still rechecks the media boundary. [Checks](VALIDATION.md#reuse-unchanged-files-slides-and-defer-parent-lookup). Repeated six browser visits on ec1a129. The two longer frames on 6e646a2 remain unattributed.

## Physical playback and tagged WAV checks on 6e646a2 — 2026-12-26

**Previously installed and partially validated on the physical GR-2.** Both motors averaged 59.943 FPS over 240 seconds. One interval exceeded 20 ms, peaking at 24.71 ms. No output xruns, recoveries or clips across the grouped run. Tagged stereo WAV reads fell from 53.95 to 3.17 ms for a four-second synthetic window. Restored playback and verified diagnostics off. [Results](VALIDATION.md#physical-playback-and-tagged-wav-checks-on-6e646a2). Asset sharing verified on ec1a129. Investigate remaining frame spikes, BPM readiness, physical touch feel and listening separately.

## Skip the unused neighboring filter on exact phases — 2026-12-26

**Implemented and validated in software.** ARM64 contiguous 64-tap reads on an exact phase retain every weighted tap and omit the zero-weight neighbor. Fractional, wrapped and clamped reads keep their original arithmetic. [Results](VALIDATION.md#skip-the-unused-neighboring-filter-on-exact-phases). Combined playback checked in 6e646a2. No estimate of how often real gestures hit this case.

## Wake beat counters when their setting changes — 2026-12-26

**Implemented and validated in software.** Display changes signal the sampler to restore cached values or retire analysis without waiting for its usual half-second tick. After outstanding jobs retire, disabled counters sleep until signaled. [Thread checks](VALIDATION.md#wake-beat-counters-when-their-setting-changes). Installed in 6e646a2. Physical toggle timing pending.

## Read tagged PCM WAV files without a decoder process — 2026-12-26

**Implemented and validated in software.** Allow bounded LIST INFO and JUNK chunks before terminal mono or stereo 48 kHz PCM16 audio. Verify the layout on each direct read and retain the standard decoder for other layouts. [Checks and timings](VALIDATION.md#read-tagged-pcm-wav-files-without-a-decoder-process). Physical synthetic reader comparison passed in 6e646a2. End-to-end adoption timing pending.

## Reuse verified read-only assets across installations — 2026-12-26

**Implemented and validated in software.** Stage during the second verification pass and reuse unchanged read-only graphics and model files from the active release. Writable installations require a full copy on their first update. [Storage checks](VALIDATION.md#reuse-verified-read-only-assets-across-installations). First physical install passed in 6e646a2. Shared inodes verified on ec1a129. No installed versions removed.

## Physical playback and BPM worker checks on 7df6749 — 2026-12-26

**Previously installed and partially validated on the physical GR-2.** No intervals above 20 ms in the first 3,840 frames, compared with eight early outliers on d8ab65b. Cache workers settled about five seconds later. Both motors averaged 59.943 FPS with one interval above 20 ms in 14,461. No output xruns, recoveries or clips. Playback restored and diagnostics off. [Results](VALIDATION.md#physical-playback-and-bpm-worker-checks-on-7df6749). A small physical inference timing difference needs more samples. Repeat startup observations. Physical listening, touch feel, fader wake, USB cue and end-to-end BPM time remain open.

## Prepare BPM model input with fewer repeated calculations — 2026-12-26

**Implemented and validated in software.** Precompute FFT phases, transform identical channels once and interleave four independent sample conversions away from the endpoints. Preserves the 16-second input, model, stereo power pooling and tap order. [Timings and comparisons](VALIDATION.md#prepare-bpm-model-input-with-fewer-repeated-calculations). Compared both workers on the physical GR-2 with synthetic audio in 7df6749. No accuracy or time-to-first-BPM claim.

## Reduce ring arithmetic at record boundaries — 2026-12-26

**Implemented and validated in software.** Clamped reconstruction walks constant endpoints and contiguous spans in chronological tap order. Retains the interior vector path. [Checks and benchmarks](VALIDATION.md#reduce-ring-arithmetic-at-record-boundaries). Installed in 7df6749. Check physical edge timing separately. This does not address the previously recorded worst-case interior pickup transition budget.

## Read simple mono WAV files without a decoder process — 2026-12-26

**Implemented and validated in software.** Fixed 44-byte header 48 kHz mono PCM16 files can be probed and read directly. The worker duplicates each sample to stereo like the existing decoder. Other layouts keep the general decoder. [Checks and timing](VALIDATION.md#read-simple-mono-wav-files-without-a-decoder-process). Installed in 7df6749. Physical storage, end-to-end tempo and load times remain unmeasured.

## Give the first performance frames a break from optional cache fills — 2026-12-26

**Implemented and validated in software.** Restored FILE decks with safe playback reserves defer optional new refills for five seconds around the start of playback. Initial loading, explicit seeks and low reserves still bypass the slot. The reserve check is shared with BPM preview. [Tests and baseline](VALIDATION.md#give-the-first-performance-frames-a-break-from-optional-cache-fills). Full cache completion may take longer. Installed in 7df6749. The first run had fewer early outliers and cache activity settled about five seconds later. Repeat during the next grouped run.

## Physical playback and steady scratch releases on d8ab65b — 2026-12-26

**Historical physical test, superseded by 7df6749.** Scripted lifts after three steady 6× steps now release at 6× in both directions. Both motors averaged 59.943 FPS with one interval above 20 ms in 14,402. Two intervals above 20 ms in 5,763 dual scratch frames. No output xruns, recoveries or clips. Playback restored and diagnostics off. [Results](VALIDATION.md#physical-playback-and-steady-scratch-releases-on-d8ab65b). Eight early intervals exceeded 20 ms. Continue investigating startup. Physical fader wake, touch feel, listening, USB cue and uncached BPM latency remain open.

## Skip platter dots hidden by the split view — 2026-12-26

**Implemented and validated in software.** The active SDL clip now limits moving strobe generation. Both lamp styles retain dot margins at the divider, with a full-width fallback and a cache keyed by clip. [Checks and timing](VALIDATION.md#skip-platter-dots-hidden-by-the-split-view). The saving depends on framing. No full-frame speedup established. Installed in d8ab65b. No measurable difference with saved framing.

## Hold the mix while the screen rests — 2026-12-26

**Implemented and validated in software.** Small fader movements during sleep cannot change the mix. Waking with the fader re-arms pickup on both decks at the waking position. A repeated report cannot apply the wake jump. Volume-only wake leaves pickup unchanged. Updated [controls](CONTROLS.md#screen-saver-and-brightness), in-app guide, README and illustrated manual. [Checks](VALIDATION.md#hold-the-mix-while-the-screen-rests). Installed in d8ab65b. Recheck wake, pickup and guide inspection on the instrument.

## Shorten decoder lead-in on 44.1 kHz PCM16 WAV — 2026-12-26

**Implemented and validated in software.** Mono and stereo WAV seeks at this rate use 100 ms clock-aligned steps, retaining at least 100 ms of resampler history when available. Groove history remains one second. [Tests and timing](VALIDATION.md#shorten-decoder-lead-in-on-441-khz-pcm16-wav). Installed in d8ab65b. Builder timing does not establish hardware BPM latency.

## Limit excess release speed after acceleration ends — 2026-12-26

**Implemented and validated in software.** The 0.25× to 6× scripted stroke previously released at 7.628× after three steady intervals. It now releases at 6× in software. Held travel is unchanged. [Method](SCRATCH_ENGINEERING.md#levelling-out-before-lift--2026-12-26) and [checks](VALIDATION.md#limit-excess-release-speed-after-acceleration-ends). Scripted lifts passed on d8ab65b. Assess hands-on feel separately.

## Physical playback and lift checks on 93c7926 — 2026-12-26

**Historical physical test, superseded by d8ab65b.** With both motors running, one of 14,404 frames exceeded 20 ms. Four dual scratch runs had one over 20 ms in 5,766. No output xruns, recoveries or clips. Playback restored and diagnostics off. [Results](VALIDATION.md#physical-playback-and-lift-checks-on-93c7926). Investigate nine early frames over 20 ms and excess fitted release speed after an abrupt acceleration to a plateau. Listening, hands-on feel, USB receiver and uncached BPM latency remain open.

## Stop superseded playlist checks between files — 2026-12-26

**Implemented and validated in software.** File workers now check cancellation and request ownership after each retained file lookup and between short loop decodes. They recheck source identities before saving a newly decoded loop. A filesystem call already in progress can still delay cancellation. [Tests](VALIDATION.md#stop-superseded-playlist-checks-between-files). Installed in 93c7926. Cancellation was tested in software.

## Reuse adjacent PCM16 WAV overlap — 2026-12-26

**Implemented and validated in software.** At 44.1 and 48 kHz consecutive four-second refills reuse the shared second of raw samples plus lookahead, in either direction. Filter history still runs in full. [Comparison](VALIDATION.md#reuse-adjacent-pcm16-wav-overlap). Installed in 93c7926. Format-specific speedups remain software measurements.

## Keep both deck faces in sync with the frame header — 2026-12-26

**Implemented and validated in software.** The performance frame snapshots the two deck cameras, themes, control values and contact maps under the existing input lock. Monitors, encoder bank and lower readouts use those values. SDL drawing and native waveform reads remain outside the lock. [Regression and timing](VALIDATION.md#keep-both-deck-faces-in-sync-with-the-frame-header). There is a small increase in lock time. Physical frame timing and scripted focus changes checked in 93c7926. Hands-on camera edits remain open.

## Reduce beat processing during capture and output — 2026-12-26

**Implemented and validated in software.** Three explicit band energy sums preserve stereo accumulation order and double precision. This reduces measured ARM64 work during accepted audio commits and most spectral input cases. [Benchmarks and checks](VALIDATION.md#reduce-beat-processing-during-capture-and-output). The isolated saving is small relative to full rendering. Grouped playback checked on 93c7926.

## Reject paired lift jumps after a slow start — 2026-12-26

**Implemented and validated in software.** With zoom compensation off, a lone unsupported jump after a short slow start cannot justify a second fast lift. Three coherent fast steps remain eligible. The release guard keeps held travel unchanged. [Evidence](VALIDATION.md#reject-paired-lift-jumps-after-a-slow-start). Abrupt two-step flicks can still resemble noise. Signed scripted releases checked on 93c7926. Investigate excess fitted speed after a jump to steady motion. Hands-on feel remains open.

## Physical playback and scrolling on 22cf511 — 2026-12-26

**Historical physical test, superseded by 93c7926.** Both motors averaged 59.943 FPS over 240.23 s with three intervals above 20 ms. Four dual scratch runs had one over 20 ms in 5,763. Scripted Files scrolling moved a row in each direction without selecting. No output xruns, recoveries or clips. Playback restored and diagnostics off. [Results](VALIDATION.md#physical-playback-and-scrolling-on-22cf511). The worst early frame reached 31.70 ms. Repeat startup observations before attributing changes. Physical listening, touch feel, USB receiver and uncached BPM latency remain open.

## Recover from a main output that accepts no frames — 2026-12-26

**Implemented and validated with a simulated output.** A nonblocking PCM that repeatedly accepts nothing now reopens after sustained lack of progress. Pending frames survive. This limits a potential indefinite stall. It cannot prevent lost sound during the stall, recover samples already buffered by a failed device or interrupt a driver call that never returns. [Tests](VALIDATION.md#recover-from-a-main-output-that-accepts-no-frames). The failure has not been observed on the GR-2. Installed in 22cf511.

## Let fully cached file workers sleep — 2026-12-26

**Implemented and validated in software.** Once a complete finite record is resident, seeks, mode edits, queue changes, adoption and shutdown wake the file worker. A consumed native queue wakes cleanup even when first observed by another reader. Partial caches, pending changes and failed cleanup retain timed checks. [Evidence](VALIDATION.md#let-fully-cached-file-workers-sleep). Installed in 22cf511. The saved repeating workload uses partial caches, so it cannot establish a full-cache benefit.

## Scroll Files and Bookmarks directly by touch — 2026-12-26

**Implemented and validated in software.** Each row of finger travel moves the list immediately, including when Operator focus begins at the top. Operator still moves focus within the visible rows first. Releasing a drag selects nothing. A separate held tap checks its original row before acting. Updated [controls](CONTROLS.md), guide and illustrated manual. [Checks](VALIDATION.md#scroll-files-and-bookmarks-directly-by-touch). Protocol-driven scrolling passed on 22cf511. Hands-on touch feel and simultaneous finger checks pending.

## Stop idle Phones polling without delaying route changes — 2026-12-26

**Implemented and validated in software.** With USB cue off or no usable output, the worker sleeps until the next discovery scan, route edit or shutdown. An attached output reads the current Phones volume before activation and keeps the existing 25 ms polling interval. [Tests and read counts](VALIDATION.md#stop-idle-phones-polling-without-delaying-route-changes). Installed in 22cf511. Check volume and attachment behavior with a physical receiver when available.

## Pair the last FFT bins and skip a silent channel — 2026-12-26

**Implemented and validated in software.** The tempo worker skips a silent channel only after every sample in the overlapping window is zero. It still averages both channels. ARM64 processes adjacent positive frequencies together in double precision. [Timing and evidence](VALIDATION.md#pair-the-last-fft-bins-and-skip-a-silent-channel). Shorter processing on test samples does not establish faster estimates on the instrument. Installed in 22cf511.

## Physical playback and Files on 71b1b38 — 2026-12-26

**Superseded by 22cf511.** Both motors averaged 59.943 FPS over 240.26 s. Five intervals exceeded 20 ms, peak 21.91 ms. Four dual scratch runs had eleven over 20 ms. No output xruns, recoveries or clips through testing. Six Files cycles passed, with the focus stripe and hint verified separately. Playback restored and diagnostics off. [Results](VALIDATION.md#physical-playback-and-files-on-71b1b38). No demonstrated startup improvement. Investigate stalls during the first five seconds. Hands-on control, listening and scratch feel remain open.

## Give tight frames room between optional file reads — 2026-12-26

**Implemented and validated in software.** Optional file reads now pause for 50 ms when a frame interval exceeds 20 ms, work before presentation exceeds 15 ms, or the xrun count changes. The existing 250 ms contact pause and immediate directional refills inside eight seconds remain. [Checks](VALIDATION.md#give-tight-frames-room-between-optional-file-reads). Installed in 71b1b38. Startup still had 17 intervals over 20 ms. Sustained pressure can slow speculative fills.

## Clearer Operator focus and hints in Files — 2026-12-26

**Implemented and validated in software.** A stripe marks the focused row. Larger hints explain the next Operator push, including selection number, playlist replacement or append, and bookmark removal. The illustrated manual and control reference cover these actions. Mappings are unchanged. Physical pixels and transitions checked on 71b1b38. Owner legibility review remains open.

## Keep repeat buffer writes outside the audio lock — 2026-12-26

**Implemented and validated in software.** Repeat reads now use the same 512-frame temporary buffer as tempo reads. A new destination can fault in its own pages after unlocking. Each cell still checks source identity and retained bounds. [Tests and timing](VALIDATION.md#keep-repeat-buffer-writes-outside-the-audio-lock) show shorter lock holds at the cost of a small increase in total copy time. Installed and exercised on 71b1b38.

## Reduce repeated work on fader input — 2026-12-26

**Implemented and validated in software.** Fader packets check guide inspection once. Volume-only packets skip fader processing. The saver and upgrade review still see every packet. No assignment, pickup or menu change. [Tests and measurements](VALIDATION.md#reduce-repeated-work-on-fader-input). Installed on 71b1b38. Physical slow-fader feel remains open.

## Physical reversal checks and playback on e8aa4bb — 2026-12-26

**Superseded by 71b1b38.** Short-loop encoding, tempo input and the scratch release fix are installed. All eight scripted reversals passed in both directions. Both motors averaged 59.943 FPS over 240.29 seconds, two intervals above 20 ms, peak 20.77 ms. Four dual scratch runs had five above 20 ms. No output xruns, recoveries or clips. Zoom compensation restored, diagnostics off, playback advancing. [Results](VALIDATION.md#physical-reversal-checks-and-playback-on-e8aa4bb). Early cache work still coincides with slower frames. Investigate without delaying urgent refills. Uncached BPM latency, hands-on feel and listening remain open.

## Keep lift spikes separate from an earlier spin — 2026-12-26

**Implemented and validated in software.** With zoom compensation off, a short reversal now ends support for a fast jump back to the original direction at lift. Coordinate wobble within the combined cell bounds keeps support. The held path and compensation-on behavior are unchanged. [Regression and native checks](VALIDATION.md#keep-lift-spikes-separate-from-an-earlier-spin). Eight scripted reversals passed on the physical GR-2 with e8aa4bb. Listening and feel remain open.

## Block transfers for stereo tempo analysis — 2026-12-26

**Implemented and validated in software.** The tempo worker copies samples up to the next analysis hop or ring boundary, with the same per-sample energy calculation. File and tempo checks share the ARM64 finite-sample validator. [Benchmarks](VALIDATION.md#block-transfers-for-stereo-tempo-analysis) cover decoder and capture block sizes. The time to a usable BPM on hardware is still unmeasured for this revision. Installed with e8aa4bb.

## Reuse verified cycles inside short loop refills — 2026-12-26

**Implemented and validated in software.** A short repeating FILE window can copy a completed section of the groove after both stereo input and encoder history repeat exactly and all 127 preceding velocity samples belong to the cycle. Preserves ordinary rendering, publication, source validation and buffer ownership. [Tests and timing](VALIDATION.md#reuse-verified-cycles-inside-short-loop-refills) show lower preparation time for short loops. No claim about the duration of the installed tracks or the cause of earlier frame spikes. Included in e8aa4bb.

## Physical playback and scratching on 4d216d5 — 2026-12-26

**Earlier physical check.** The grouped build includes pitch drawing, silent EQ and BPM buffers. Both FILE decks averaged 59.939 FPS over 240.31 seconds. Eight intervals exceeded 20 ms, peaking at 28.34 ms. Four scripted dual scratches totaled five such intervals. No output xruns, recoveries or clips. Diagnostics off, playback advancing and protected files preserved at install. [Measurements](VALIDATION.md#physical-playback-and-scratching-on-4d216d5). Next investigate early cache work and frame tails. Concurrent uncached analysis, human touch and listening still need validation.

## Group pitch scale drawing on both decks — 2026-12-26

**Implemented and validated in software.** Cached pitch layouts now submit the scale labels and eligible rectangular caps together. At low zoom, the original SDL path handles collapsed marks. The textured caps keep their separate draw. [Pixel comparisons and timings](VALIDATION.md#group-pitch-scale-drawing-on-both-decks) cover the normal and fallback paths. Included in the grouped 4d216d5 run.

## Skip fully settled stereo EQ blocks — 2026-12-26

**Implemented and validated in software.** A silent deck skips both EQ designs only for a block of exact zeros with empty filter histories and no control ramp. Tails, very small samples and edits still run. [Comparison](VALIDATION.md#skip-fully-settled-stereo-eq-blocks) found the same samples and state through 1,024 varying blocks per implementation. The 4d216d5 run covered playback with one and both motors. No isolated whole-session gain established.

## Control reference organized by task — 2026-12-26

**Implemented and validated in software.** The [reference](CONTROLS.md) now puts cue placement with performance, automatic estimates with Tap Tempo, and motor behavior with file loading. Display feedback, scratch settings and advanced audio have separate contents entries. Corrected popup opacity, duration and pickup descriptions, added the panel lights and shortened USB cue setup. The manual has 42 pages with 35 illustrations. No mapping or runtime changes.

## Physical checks on 1e64842 and reuse of BPM scan buffers — 2026-12-26

**Earlier physical check.** 1e64842 includes delayed scratch restarts, platter dots and direct stream fields. All six scripted restarts matched the requested signed release speed. Both motors averaged 59.935 FPS over four minutes with nine intervals over 20 ms. No output xruns, recoveries or clips. Diagnostics off and playback advancing. [Results](VALIDATION.md#physical-checks-on-1e64842-and-reuse-of-bpm-scan-buffers). Early playback still reached 31.04 ms. Real touch, listening and sustained acceptance remain open.

**Local follow-up, validated in isolation.** Long FILE scans reuse one private eight-second buffer per decoder. Short loops retain their opening for the wrap. The direct WAV path sped up in an isolated test. The external decoder took slightly longer. Installed with 4d216d5. Concurrent uncached analysis remains to be isolated.

## Keep a scratch restart independent of the preceding stroke — 2026-12-26

**Implemented and validated in software.** A delayed movement after a pause could bring the earlier stroke back into the estimated release speed. The release fit now respects the latest confirmed stop even when a later timestamp contains movement from several fingers. Held travel stays unchanged. [Evidence](VALIDATION.md#keep-a-scratch-restart-independent-of-the-preceding-stroke). Verified six scripted restarts on 1e64842.

## Copy stream state directly for display frames — 2026-12-26

**Implemented and validated in software.** Display status now copies buffer sizes, periods, availability and delay through explicit fields per deck. [Tests and timing](VALIDATION.md#copy-stream-state-directly-for-display-frames) cover analog, USB and cross-deck routing. Measured with 1e64842.

## Physical checks on ebbd9a1 and moving platter dots — 2026-12-26

**Previously tested on the physical GR-2.** ebbd9a1 includes partial refills, BPM handoffs, MIX badges and diagnostic gating. Four minutes of dual playback averaged 59.94 FPS with five intervals over 20 ms. Four dual scratch runs averaged 59.90–59.94 FPS with zero output underruns, recoveries or clips. Confirmed diagnostics off and playback advancing. [Measurements](VALIDATION.md#physical-checks-on-ebbd9a1-and-moving-platter-dots).

**Local follow-up, validated in software.** Each moving metal strobe dot now calculates four distinct corners and one opacity. All vertex bytes matched the previous implementation. Measured in 1e64842. Early frame spikes, finger feel and listening remain open.

## Stop polling PCM queue delays outside test sessions — 2026-12-26

**Implemented and validated in software.** Normal two-deck playback skips periodic ALSA availability and delay queries for the main output, both capture streams and USB cue. Turning off diagnostics clears those readings. Actual frame counters, failure handling and cue clock correction remain active. [Checks](VALIDATION.md#stop-polling-pcm-queue-delays-outside-test-sessions). Verified main output timing during the ebbd9a1 test and playback progress after disabling collection.

## Reuse the other deck’s buffered samples during a BPM scan — 2026-12-26

**Implemented and validated in software.** A scan can follow a recording between FILE decks without launching another decoder when the other deck retains the complete requested block. The independent decoder stays available on a miss. [Checks and timings](VALIDATION.md#reuse-the-other-decks-buffered-samples-during-a-bpm-scan) cover cancellation, handoff and fallback. Included in ebbd9a1. The specific handoff remains software-tested.

## Batch MIX badges and separate deck drawing times — 2026-12-26

**Implemented and validated in software.** MIX reuses each badge’s rectangles and text as one group. Opt-in timing separates chassis, pressing, strobe preparation, strobe submission and visible details. Diagnostics stay off during ordinary use. [Checks](VALIDATION.md#batch-mix-badges-and-separate-deck-drawing-times) cover every palette and both rendering backends. Measured with ebbd9a1.

## Physical checks on eda9d8e and partial file refills — 2026-12-26

**Previously tested on the physical GR-2.** eda9d8e averaged 59.94 FPS with both motors. Eight of 14,401 intervals exceeded 20 ms, up from two on the preceding run. No reported output xruns, recoveries or clips. All 12 paused releases with the rim held stopped at zero speed. Verified the three hold labels on screen, restored playback and confirmed diagnostics off. [Results](VALIDATION.md#physical-checks-on-eda9d8e-and-partial-file-refills).

**Local follow-up, validated in software.** Partial cache refills decode directly with fresh padding at the end. Short loops retain their original phase even with an unusually small output buffer. Included in ebbd9a1. Listening and real touch acceptance remain open.

## Decode staged playback windows directly — 2026-12-25

**Implemented and validated in software.** Initial loads, replacements and distant seeks can decode directly into private storage across track boundaries, with a fresh zero tail at the end. [Checks and isolated measurements](VALIDATION.md#decode-staged-playback-windows-directly) show the largest benefit at a track join. Included in eda9d8e.

## Identify simultaneous vinyl and rim holds — 2026-12-25

**Implemented and validated in software.** The focused deck’s existing transport label distinguishes vinyl, rim and both together. The [manual exercise](docs/manual/MANUAL.md#scratch-set-a-cue-and-return-to-it) includes an example of the combined readout. [Checks](VALIDATION.md#identify-simultaneous-vinyl-and-rim-holds). Verified all three labels on eda9d8e.

## Physical checks on 3c289e4 and paused lifts near the label — 2026-12-25

**Previously tested on the physical GR-2.** 3c289e4 includes monitor geometry, silent passage analysis and paused lifts. Both motors averaged 59.94 FPS with two of 14,408 frames over 20 ms. Four scratch runs peaked at 21.80 ms with zero reported output underruns, recoveries or clips. All four paused releases at 75 mm with the rim held settled at zero speed. Verified diagnostics off and playback advancing. [Measurements](VALIDATION.md#physical-checks-on-3c289e4-and-paused-lifts-near-the-label).

**Local follow-up, validated in software.** At smaller radii a stroke can stay within overlapping touch cells on every step. A gap that exhausts momentum and doubles the last interval now allows a cell-scale lift to settle there too. Added 24 unpowered release checks and an illustrated manual exercise on holding the rim. Tested three radii on eda9d8e. Physical listening, actual finger feel and early frame tails remain open.

## Keep expired scratch momentum from returning at lift — 2026-12-25

**Implemented and validated in software.** A tiny change inside the last coordinate cell after two missing report intervals can no longer revive a preceding stroke. The drag path is preserved. A deliberate restart establishes new signed momentum. [Checks](VALIDATION.md#keep-expired-scratch-momentum-from-returning-at-lift) include sparse travel and combined finger endpoints. See 3c289e4 above for the 75 mm lift check and the follow-up at smaller radii. Actual lift feel is open.

## Keep waveform headers and geometry in sync — 2026-12-25

**Implemented and software validated.** When a mode change lands during a peak read, each lane uses the waveform’s FILE or LIVE mode and hides stale input warnings, track metadata and BPM. The short UI-only geometry call keeps the interpreter, while sample extraction and SDL submission can still yield. [Tests and timing](VALIDATION.md#keep-waveform-headers-and-geometry-in-sync). See 3c289e4 above for the combined run.

## Explain startup motor state before the first load — 2026-12-25

**Documentation corrected and checked.** The README, first exercise and control reference now warn that a saved Deck 1 playlist can start playing on launch. Deck 2 starts stopped. No change to behavior. [Checks](VALIDATION.md#explain-startup-motor-state-before-the-first-load).

## Reduce BPM analysis work during digital silence — 2026-12-25

**Implemented and validated in isolation.** Silent windows skip per-bin logarithms while the noise estimate, whitening floor and source history keep advancing. Updated the illustrated BPM caption and [control reference](CONTROLS.md) to explain why an early FILE reading can change. [Measurements](VALIDATION.md#reduce-bpm-analysis-work-during-digital-silence) include separate first-estimate timings on installed 8b69498. Included in 3c289e4.

## Physical playback and scratch checks on 8b69498 — 2026-12-25

**Previously tested on the physical GR-2.** Includes decoder launch and tempo sample reuse. Both motors averaged 59.94 FPS with two intervals above 20 ms in 14,462. Four scripted dual scratch trials peaked at 23.26 ms. No output xruns, recoveries or clips in the measured windows. Restored playback and confirmed diagnostics off. [Results](VALIDATION.md#physical-playback-and-scratch-checks-on-8b69498).

**Open.** One early frame reached 25.61 ms while the monitor took 11.2 ms and the cache worker was publishing. Investigate monitor submission during startup and independently measure uncached BPM latency. Direct listening and finger feel remain unverified.

## Reuse retained audio for BPM analysis — 2026-12-25

**Implemented and tested in isolation.** The tempo worker can reuse retained 44.1 or 48 kHz FLAC and PCM16 WAV samples from its own deck. It keeps the faster direct reader for fixed-layout exports and falls back to decoding on a cache miss. The [physical compute probe](VALIDATION.md#reuse-retained-audio-for-bpm-analysis) measured 14.4 ms versus 235.6 ms to prepare 17 seconds of synthetic 44.1 kHz stereo WAV. This measures sample preparation alone. See 8b69498 above for the combined run.

## Let input and drawing continue during decoder launch — 2026-12-25

**Implemented and tested in isolation.** File loads, refills and tempo scans use a native process launch on supported Linux systems. Workers keep the existing command arguments and pipe formats. Cancellation can arrive before launch returns. Other systems retain the Python subprocess path. The [isolated GR-2 test](VALIDATION.md#let-input-and-drawing-continue-during-decoder-launch) reduced waits for a competing Python thread with slightly longer launch time. See 8b69498 above for the combined run.

## Physical playback, scratch and tap checks on c613da8 — 2026-12-25

**Previously tested on the physical GR-2.** Includes paired PHONO calculations, release momentum after a stop and the revised tap estimator. Both motors averaged 59.94 FPS for four minutes. Main audio CPU averaged 870 µs per block, down from 926 µs on f6c442c. Four scripted dual scratch trials peaked at 22.12 ms. No output xruns, recoveries or clips. All four tap pad prompts matched the expected glyphs. Restored AUTO and verified diagnostics off. [Results](VALIDATION.md#physical-playback-scratch-and-tap-checks-on-c613da8).

**Open.** Early frames still reached 30 ms. Investigate startup work, cold BPM analysis and large folders under storage contention. Direct listening, actual finger lifts, tap feel and manual walkthrough remain open.

## Run both PHONO pickup channels together on ARM64 — 2026-12-25

**Implemented and tested in isolation.** The stereo coil, coupling, arm and stylus calculations share vector instructions. Each channel retains its own double-precision state and overload curve through all eight phases. The [GR-2 compute probe](VALIDATION.md#run-both-phono-pickup-channels-together-on-arm64) matched 35 PCM checksums. PHONO III at unity took 0.786 ms versus 0.871 ms per serial 128-frame block. Extreme serial rates can still exceed budget. See c613da8 above for the combined run.

## Steadier tapped BPM and clearer range feedback — 2026-12-25

**Implemented and validated in software.** Estimate steady runs from all tap times, retain the missed-beat and outlier handling and keep valid 30 and 300 BPM taps at clock boundaries. Consistently out-of-range taps now receive advice on the pad. Updated [controls](CONTROLS.md), the Guide and illustrated manual. [Measurements](VALIDATION.md#steadier-tapped-bpm-and-clearer-range-feedback) cover simulated taps. See c613da8 above for prompt pixels. Actual tapping, Operator feel and readability remain open.

## Fit release momentum from the latest restart — 2026-12-25

**Implemented and validated in software.** A stop now ends the release fit in either direction. A new stroke in the same direction no longer inherits the previous speed. With zoom compensation off, a guarded fast lift needs fresh support after the stop. [Synthetic comparisons](VALIDATION.md#fit-release-momentum-from-the-latest-restart) cover signed restarts, contact rounding and native handoff. Installed in c613da8. Real touch and listening evaluation remain open.

## Physical playback and scratch checks on f6c442c — 2026-12-25

**Previously measured on the physical GR-2.** Includes the audio block, folder sort and FFT changes below. Dual playback averaged 59.94 FPS over four minutes. Main audio CPU averaged 926 µs per block, down from 985 µs on ef7fe33 in the previous run. Four scripted dual scratch trials peaked at 22.04 ms. No output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#physical-playback-and-scratch-checks-on-f6c442c).

**Open.** Investigate early frame delays, test storage contention with large folders and measure cold analysis. See the subsequent local release momentum work above. Listening, physical touch, musical tempo and manual acceptance remain open.

## Process adjacent FFT bins together in the BPM worker — 2026-12-25

**Implemented and validated with synthetic signals.** ARM64 now processes two adjacent bins per butterfly iteration in the middle FFT stages, retaining double precision, the same analysis window and the scalar fallback elsewhere. The [isolated comparison](VALIDATION.md#process-adjacent-fft-bins-together-in-the-bpm-worker) saved about 4% of feature extraction CPU on stereo noise. See f6c442c above for playback counters. Separate cold analysis timing remains open. Musical tempo accuracy still needs listening and reference annotations.

## Keep large folder sorting interruptible — 2026-12-25

**Implemented and tested in isolation.** Files can abandon a large sort when the folder changes. Sorts above 256 entries yield between batches and release temporary keys as the rows merge. The list still appears all at once, with folders first. The [GR-2 sorting probe](VALIDATION.md#keep-large-folder-sorting-interruptible) shows shorter delays for competing Python work at the cost of longer total sort time. Test actual storage contention and leaving a large folder during playback in a future session.

## Reduce repeated motor and pickup work during playback — 2026-12-25

**Implemented and tested in isolation.** Reuse the pressing and torque limits of each locked audio block. Continue to update the hand, bend, slip, nudge and brake every sample. Skip saturated fade divisions and redundant DIGITAL decoder resets. The [synthetic GR-2 comparison](VALIDATION.md#reduce-repeated-motor-and-pickup-work-during-playback) saved CPU in all eight cases with matching stereo checksums. See f6c442c above for combined playback counters. Listening and physical touch acceptance remain open.

## Physical playback and popup checks on ef7fe33 — 2026-12-25

**Previously measured on the physical GR-2.** Includes [loader checks](VALIDATION.md#move-playlist-path-resolution-off-the-input-thread), [fader titles](VALIDATION.md#separate-file-titles-and-track-numbers-in-the-fader-strip), [bounded popup copies](VALIDATION.md#keep-performance-popups-legible-and-limit-translucent-copies), [scratch guide rendering](VALIDATION.md#group-one-finger-scratch-guide-lines-per-deck) and [repeat buffer reuse](VALIDATION.md#decode-complete-repeat-periods-without-allocating-another-track-buffer). Both motors averaged 59.94 FPS over four minutes. Four scripted dual scratch trials peaked at 24.30 ms. No output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#physical-playback-and-popup-checks-on-ef7fe33).

**Open.** Investigate contact-free frame delays around startup and panel changes. Test larger libraries under storage contention. Direct listening, touch feel, musical tempo accuracy and manual review remain separate acceptance tasks.

## Isolated refill and encoder measurements on 4bdb479 — 2026-12-25

**Physically measured in isolated processes.** Synthetic short-loop refills took 30–59% less CPU time than the allocating path with matching raw and groove samples. Changing encoder labels took 14% less preparation CPU with matching vertices. No application diagnostic collection or playback changes. [Conditions](VALIDATION.md#isolated-refill-and-encoder-measurements-on-4bdb479). The later worker update addresses the remaining period allocation.

## Physical playback and scratch checks on 4bdb479 — 2026-12-25

**Previously measured on the physical GR-2.** Includes reusable buffers at [playlist joins](VALIDATION.md#reuse-refill-storage-at-playlist-boundaries) and [short repeats](VALIDATION.md#reuse-stereo-and-groove-buffers-for-short-loops), [platter label spacing and transport batching](VALIDATION.md#separate-platter-and-source-text-and-batch-the-transport-strip), and [direct encoder updates](VALIDATION.md#avoid-texture-updates-during-continuous-encoder-edits). Dual playback averaged 59.94 FPS over four minutes. Four scripted dual scratch trials averaged 59.90–59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Measurements](VALIDATION.md#physical-playback-and-scratch-checks-on-4bdb479).

See the ef7fe33 run above for subsequent measurements.

## Physical tempo, input and scratch checks on 58defb9 — 2026-12-25

**Previously measured on the physical GR-2.** Faster synthetic tempo analysis and lower input wait times. Both decks averaged 59.94 FPS over four minutes. Four scripted dual scratch runs peaked at 23.07 ms with no output xruns, recoveries or clips. Diagnostics are off. [Results and frame tails](VALIDATION.md#physical-tempo-input-and-scratch-checks-on-58defb9).

The playlist copy work shipped locally in 4bdb479. Startup and motor frame delays remain under investigation.

## Ease predicted scratch speed into fast turns — 2026-12-25

**Implemented and software validated.** Optional prediction builds correction velocity more gradually and keeps the quicker brake when the requested correction reverses. The steady 6 ms lead request, measured anchors, release speed and default OFF remain unchanged. [Model](MODEL.md#prediction-correction-continuity--2026-12-25) and [tradeoffs](VALIDATION.md#ease-predicted-scratch-speed-into-fast-turns).

**Awaiting acceptance.** Nine very short 8 Hz cases still exceed the fixed unpredicted trajectory comparison budget. Physical listening and finger response are open.

## Skip idle prediction and reuse track bounds — 2026-12-25

**Implemented and software validated.** Prediction skips idle audio samples while preserving withdrawal velocity even at zero offset. Active prediction reuses the current track instance within an audio block until the epoch or boundary changes. Corrected the existing 0.5× threshold in [MODEL.md](MODEL.md). [Checks](VALIDATION.md#skip-idle-prediction-and-reuse-track-bounds).

**Measured on 58defb9.** Isolated playback with prediction enabled used 12% less render CPU. This changes neither requested lead nor gesture settings.

## Reduce tempo spectrum work — 2026-12-25

**Implemented and software validated.** Combine the first two transform stages, stop the final stage after the positive frequencies and Nyquist, and use fixed frequency boundaries. Existing 48 kHz stereo power, overlapping windows, FFT precision and beat decisions remain in place. [Checks](VALIDATION.md#reduce-tempo-spectrum-work).

**Measured on 58defb9.** Stereo feature preparation took 394 ms versus 437 ms. Real track detection time also depends on file and inference work.

## Compute four BPM correlation lags together — 2026-12-25

**Implemented and software validated.** The tempo worker reuses the onset buffer for cumulative energy and evaluates four adjacent delays together without reordering the individual sums. No changes to beat selection, confidence thresholds or cached readings. [Checks](VALIDATION.md#compute-four-bpm-correlation-lags-together).

**Measured on 58defb9.** Isolated stereo search took 10.85 ms versus 14.93 ms.

## Bound interpreter handoffs on local input reads — 2026-12-25

**Implemented and software validated.** On Linux a local launcher stream uses one nonblocking receive at a time with a reusable 64 KiB buffer. Waiting for input still releases Python. The standard socket path remains available. No change to source timestamps, grip grouping or LED flushing. [Checks](VALIDATION.md#bound-interpreter-handoffs-on-local-input-reads).

**Measured on 58defb9.** Receive and dispatch times fell in settled playback. Intermittent frame delays remain open.

## Physical playback and input timing on ad916ec — 2026-12-25

**Superseded by 58defb9 on the physical GR-2.** Dual playback averaged 59.94 FPS for four minutes. Four scripted dual scratch runs averaged 59.86–59.94 FPS and peaked at 24.59 ms per frame. No output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#physical-playback-and-input-timing-on-ad916ec).

**Follow-up.** The new receive path was tested on 58defb9. The earlier scratch outlier remains unexplained. Touch response and sound need manual assessment.

## Sleep empty file workers until signalled — 2026-12-25

**Implemented and software validated.** Empty decks stop polling the native file queue. Adoption, cancellation and shutdown wake the worker. Active file decks retain their normal refill deadlines. The worker now frees each retired native window before taking another. [Checks](VALIDATION.md#sleep-empty-file-workers-until-signalled).

**Validated on ad916ec.** Four isolated synthetic load and clear cycles passed on the instrument. Real browsing remains open.

## Queue monitor panels and peaks together — 2026-12-25

**Implemented and software validated.** A pending geometry batch and the following translucent layer now cross into SDL together. The same draws run in the same order. Partial failure retries only the missing layer. Long solid runs and software rendering retain their direct paths. [Checks](VALIDATION.md#queue-monitor-panels-and-peaks-together).

**Measured on ad916ec.** Four protocol runs peaked at 24.59 ms. No isolated GPU speedup established.

## Separate input waits from message handling — 2026-12-25

**Implemented and software validated.** Bounded test sessions now show socket read, decoding and handler wall times alongside lock wait and LED time. Slow frames include completed poll and message counts. Diagnostics remain off by default. [Checks](VALIDATION.md#separate-input-waits-from-message-handling).

**Partially validated on ad916ec.** No simultaneous gesture crossed the slow-frame threshold. The three recorded intervals were contact-free.

## File and tempo checks on 89be99d — 2026-12-25

**Superseded by ad916ec on the physical GR-2.** Synthetic file checks passed before reopening. Four minutes of dual playback averaged 59.94 FPS. The first scripted scratch run reached 59.36 FPS with one 41.41 ms frame. The next three reached 59.90–59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#file-and-tempo-checks-on-89be99d).

**Open.** The first-pass cluster did not recur on ad916ec. Investigate slow socket reads separately. Keep real touch, listening and end-to-end browsing separate from scripted checks.

## Recover file preparation after allocation errors — 2026-12-25

**Implemented and software validated.** Failed staging frees the new native window. A loader or queue allocation error reports a readable failure while an active playlist stays in place. Refills discard temporary scratch buffers and retry. A successful retry clears its temporary warning. [Checks](VALIDATION.md#recover-file-preparation-after-allocation-errors).

**Pending.** The instrument ran isolated failure injections. System-wide memory exhaustion remains untested.

## Keep the latest confirmed track change — 2026-12-25

**Implemented and software validated.** A failed decode can only retire the queue that started it. A newly accepted queue replaces a pending seek, including one blocked by a held record. Cached and staged seeks recheck ownership at the native call. Updated the Operator Guide, [controls](CONTROLS.md), README and [manual](docs/manual/MANUAL.md). [Checks](VALIDATION.md#keep-the-latest-confirmed-track-change).

**Pending.** Exercise queue replacement and held seeks with real panel input.

## Reuse playlist ordering across repeat changes — 2026-12-25

**Implemented and software validated.** A repeat-only change keeps the immutable order and track metadata after checking every file identity. OFF and ALL also share track offsets. SINGLE rebuilds loop coordinates. A replacement, append, new seed or new order takes the full preparation path. [Checks and timings](VALIDATION.md#reuse-playlist-ordering-across-repeat-changes).

**Pending.** Measure end-to-end policy changes separately from metadata preparation.

## Recover tempo workers after resource failures — 2026-12-25

**Implemented and software validated.** A failed FILE scan backs off by track identity while another track can start immediately. LIVE snapshot failures keep spectral analysis available. An analyzer startup failure on one deck leaves the other deck's sampler running. No change to PCM, confidence thresholds or the persisted tempo cache format. [Tests](VALIDATION.md#recover-tempo-workers-after-resource-failures).

**Pending.** Resource failures were injected in software on the instrument. Real input interruptions need separate verification.

## Isolate release speed from unpowered platter coast — 2026-12-25

**Implemented and validated in software.** The native release suite now checks the same stopped gestures with the platter free and held. Both receive zero release speed. Only the free platter continues moving after handoff. This extends the normal source build checks without changing the installed application. [Evidence](VALIDATION.md#isolate-release-speed-from-unpowered-platter-coast).

**Open.** Validate slipmat behavior by touch and listening. These fixtures do not establish real bearing or friction coefficients.

## Scratch lift and tempo display on af6e135 — 2026-12-25

**Earlier physical check, superseded by 89be99d.** Two motors averaged 59.94 FPS over four minutes with one frame over 20 ms. Four scripted dual scratches measured 59.86–59.94 FPS. Output reported zero xruns, recoveries and clips. All six rim-held lift checks settled at zero speed. Both vertical tempo labels were read back from display pixels. Diagnostics are off. [Results and limits](VALIDATION.md#scratch-lift-and-tempo-display-on-af6e135).

**Open.** The [unpowered regression](VALIDATION.md#isolate-release-speed-from-unpowered-platter-coast) now separates handoff and coast. Physical finger response, listening and broader material coverage still need assessment.

## Tempo status on both waveforms — 2026-12-25

**Implemented and software validated.** When a number is unavailable, each enabled waveform shows its own tempo status. The Guide explains how to respond. Readings keep priority and a waveform from a different file generation suppresses stale tempo. No additional polling, layout, touch or playback changes. See [controls](CONTROLS.md#tap-tempo-and-readable-bpm-field), the illustrated [Settings walkthrough](docs/manual/MANUAL.md#navigate-settings-and-arrange-the-screen) and [checks](VALIDATION.md#tempo-status-on-both-waveforms).

**Open.** Check readability in use beyond the [instrument pixel checks](VALIDATION.md#scratch-lift-and-tempo-display-on-af6e135).

## Keep a stopped scratch at rest through lift wobble — 2026-12-25

**Implemented and software validated.** After a stationary report, a lift within the combined coordinate bounds can no longer restart the old spin. Several small movements can still accumulate into a new stroke. Two-point motion estimates use the measured slope directly. [Checks](VALIDATION.md#keep-a-stopped-scratch-at-rest-through-lift-wobble) and [policy](SCRATCH_ENGINEERING.md#stop-followed-by-a-small-lift-movement--2026-12-25).

**Open.** The [rim-held protocol checks](VALIDATION.md#scratch-lift-and-tempo-display-on-af6e135) passed. Check actual finger lift, very small flicks and listening separately.

## Preview and label checks on 5395246 — 2026-12-25

**Earlier physical check, superseded by af6e135.** Both motors averaged 59.94 FPS over four minutes. All four simultaneous scripted scratch runs reached 59.94–59.95 FPS with no output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#preview-and-label-checks-on-5395246).

**Open.** Test approval still requires real touch and listening. Measure large zoom separately. Startup and analysis pressure remain variable.

## Reuse label geometry at deck edges — 2026-12-25

**Implemented and software validated.** Rotating labels share the existing pitch display transform and a bounded 18-vertex buffer for clipped or complete quads. Axis-aligned labels retain their SDL copy path. Artwork, sizes, controls and touch geometry are unchanged. [Checks](VALIDATION.md#reuse-label-geometry-at-deck-edges).

**Installed in 5395246.** Combined playback and isolated geometry checks passed. Zoomed display timing remains open.

## Leave a quiet gap for waiting tempo previews — 2026-12-25

**Implemented and software validated.** When both decks have adequate reserves, a waiting BPM preview can request a brief gap between speculative file refills. Existing audio, frame and gesture gates still apply. [Checks](VALIDATION.md#leave-a-quiet-gap-for-waiting-tempo-previews).

**Installed in 5395246.** Synthetic preview and saved cache timing measured separately. Real uncached music and combined disk pressure remain open.

## Startup and autosave on b83c135 — 2026-12-25

**Superseded by 5395246.** Both motors averaged 59.94 FPS for four minutes. Four scripted dual scratch runs averaged 59.86–59.94 FPS. Output xruns, recoveries and clips stayed at zero. Diagnostics are off. [Results](VALIDATION.md#startup-and-autosave-on-b83c135).

**Open.** One early frame took 42.44 ms with ample forward buffers and decoding active. Investigate optional prefetch pacing. No first-frame pixel confirmation, manual touch or listening acceptance yet.

## Reuse active track ordering during saves — 2026-12-25

**Implemented and software validated.** Pending policy changes reuse the active timeline’s immutable order. Forward and reverse mappings need no sort. Matching random targets share one permutation within a save. [Checks](VALIDATION.md#reuse-active-track-ordering-during-saves).

**Installed in b83c135.** Synthetic remaps passed on the physical instrument.

## Keep shuffle sorting outside the input lock — 2026-12-25

**Implemented and software validated.** Autosave captures order, seeds and three track positions while input is locked. The state writer resolves their saved positions off the UI thread and releases the detached data after publication. [Checks](VALIDATION.md#keep-shuffle-sorting-outside-the-input-lock).

**Follow-up.** The worker reuses active orderings as described above. Installed in b83c135.

## Bound playlist serialization in autosave — 2026-12-25

**Implemented and software validated.** The state writer encodes paths in groups of 32 and yields during long saves. Existing atomic replacement, key order and JSON representation remain intact. [Checks](VALIDATION.md#bound-playlist-serialization-in-autosave).

**Follow-up.** Pending shuffle mapping moved to the state worker. Both changes are installed in b83c135.

## Show cached BPM on the first deck frame — 2026-12-25

**Implemented and software validated.** Restored FILE tracks can show completed BPM estimates before the first scene appears, with pitch and RPM applied. Background analysis starts after this draw. [Checks](VALIDATION.md#show-cached-bpm-on-the-first-deck-frame).

**Installed in b83c135.** The first sampled report showed a reading on Deck 2. Uncached tracks still need normal analysis.

## Refresh restored tracks before first draw — 2026-12-25

**Implemented and software validated.** The first performance frame refreshes FILE metadata and the paired poses after artwork preparation. A track that finished loading during setup now shows its actual source and position immediately. The display never waits for a decode to finish. [Checks](VALIDATION.md#refresh-restored-tracks-before-first-draw).

**Installed in b83c135.** Both FILE decks were ready in the first sampled report. The initial visible frame still needs direct confirmation.

## Physical waveform and playback checks on ee57845 — 2026-12-25

**Superseded by b83c135.** FILE position, record pose and waveform now share the sampled head for each retained file. Both motors and all four scripted scratch runs averaged 59.94 FPS with no output xruns, recoveries or clips. Diagnostics are off. [Results](VALIDATION.md#physical-waveform-and-playback-checks-on-ee57845).

**Open.** Early frames still vary more than settled playback. The previous long cluster did not recur in this run. Check startup work, longer playback, listening and real touch separately.

## Align FILE waveforms with the sampled record — 2026-12-25

**Implemented and software validated.** The FILE monitor uses the record position sampled for the frame. Native code checks the file generation and retained range before using it. A replacement no longer inherits the previous file’s countdown or end mask. LIVE continues to sample capture at waveform time. [Checks](VALIDATION.md#align-file-waveforms-with-the-sampled-record).

**Installed in ee57845.** Scripted playback and paired position checks passed. Hands-on assessment remains open.

## Sample each deck pose with its file position — 2026-12-25

**Implemented and software validated.** The performance display samples a deck’s FILE position and rotation together under one native deck lock. Mixer and route decoration keep their own shared read. [Checks](VALIDATION.md#sample-each-deck-pose-with-its-file-position).

**Follow-up.** The FILE waveform now shares this position when available. Both changes are installed in ee57845.

## Playback and tempo on 37b8007 — 2026-12-25

**Superseded by ee57845.** Both motors averaged 59.93 FPS for four minutes. Four scripted scratch runs reached 59.86–59.94 FPS. Output underruns, recoveries and clips stayed at zero. Diagnostics are off. [Results](VALIDATION.md#playback-and-tempo-on-37b8007).

**Open.** Investigate isolated frame delays, including the 42.2 ms early frame and a cluster in the first minute with both decks running. Real touch, listening, short-track UI and memory under load still need evaluation.

## Less work at record release — 2026-12-25

**Implemented and software validated.** Stopped and stale releases skip unused trajectory fits. The lift guard avoids computing a median for final intervals at or below twice normal speed. Faster strokes retain the support check. [Checks](VALIDATION.md#less-work-at-record-release).

**Installed in 37b8007.** Scripted scratch checks passed. Physical release feel and audible results still require hands-on evaluation.

## Four seconds of source for automatic tempo — 2026-12-25

**Implemented and software validated.** AUTO skips single-pass clips under four seconds and explains TOO SHORT on the BPM card, in the Guide and in the manual. Tap tempo and explicit single-track loops remain available. [Checks](VALIDATION.md#four-seconds-of-source-for-automatic-tempo).

**Installed in 37b8007.** Synthetic cutoff checks passed on the instrument. Check real recordings and owner experience separately.

## Less PCM storage for short tempo scans — 2026-12-25

**Implemented and software validated.** Analyzing a single-pass track shorter than 16 seconds no longer allocates the 6,144,000-byte model history. Loops, longer tracks and LIVE retain the full window. [Checks](VALIDATION.md#less-pcm-storage-for-short-tempo-scans).

**Follow-up.** The short-clip guard above addresses the subdivision votes. Both changes shipped to the test instrument in 37b8007.

## Pitch and playback on abb8d12 — 2026-12-25

**Superseded by 37b8007.** Both motors averaged 59.94 FPS with 2 of 14,401 frames over 20 ms. Four scripted dual scratch runs averaged 59.90–59.94 FPS with no output xruns, recoveries or clips. Pitch returned to zero on the stationary held deck without shifting focus or source position. Diagnostics off, playback advancing. [Results and limits](VALIDATION.md#pitch-and-playback-on-abb8d12).

**Open.** Early frames still vary more than settled playback. Investigate file readiness, tempo preview delays and pressure during startup. Real touch, listening and full-load acceptance remain open.

## Mixing and touch close-ups — 2026-12-25

**Implemented and reviewed.** The [manual](docs/manual/MANUAL.md) for abb8d12 has 33 illustrations in 41 pages. Page 9 shows all four crossfader curves, page 10 confirms the USB headphone source, page 12 shows pitch adjustment and page 15 shows two fingers on a record. [Checks](VALIDATION.md#mixing-and-touch-close-ups).

**Awaiting hands-on walkthrough.** The pictures use source-rendered examples. Physical testing of abb8d12 is separate.

## Shorter LIVE tempo copy — 2026-12-25

**Implemented and component tested on the physical GR-2.** LIVE analysis and recent audio export share a wrap-aware stereo copy. The isolated 128-frame copy took about 363 ns versus 729 ns previously. The audio lock still covers at most 128 frames. [Evidence and limits](VALIDATION.md#shorter-live-tempo-copy).

**Installed on abb8d12.** The playback and scratch runs used FILE on both decks. End-to-end LIVE tempo latency and capture reliability remain open.

## Quiet tempo and scratch workers — 2026-12-25

**Implemented and software validated.** Ordinary playback skips inference status polling, tempo lock reports, model statistics and the last-release record. Removing a test request also switches off those paths in the running session. Tempo estimation, release momentum, playback protection and the user-facing About readout stay active. [Checks](VALIDATION.md#quiet-tempo-and-scratch-workers).

**Installed on abb8d12.** After the BPM and scratch checks, verified disarm, no report writes, ignored capture and advancing playback. Internal collection guards were checked in software.

## Lighter pitch drags and panel turns — 2026-12-25

**Implemented and software validated.** Touch pitch edits stay on their captured deck. Record, rim, push pad and pitch captures now use one pair of projections per camera refresh. Shared settings copy the flat last-setting binding independently and reuse scalar values. [Checks and timings](VALIDATION.md#lighter-pitch-drags-and-panel-turns).

**Installed on abb8d12.** Holding a stopped record while adjusting its pitch preserved focus, position and contact ownership. Camera invalidation and simultaneous four-control refresh were checked in software.

## Grip and playback on d1d3218 — 2026-12-25

**Earlier instrument run on d1d3218.** Both motors averaged 59.94 FPS for 241 seconds. Scripted dual scratching averaged 59.86–59.94 FPS with no output xruns, recoveries or clips. A shared grip moved the stopped deck the same distance in both event orders, including when a finger lifted inside the center hold. Diagnostics disabled and playback verified. [Results](VALIDATION.md#grip-and-playback-on-d1d3218).

**Next.** Investigate further frame savings during camera and input changes. Measure file and tempo readiness under load. Listening, hands-on feel and physical touch latency remain open.

## Bounded lighting updates — 2026-12-25

**Implemented and software validated.** When the launcher cannot receive another lighting message, finish the outstanding batch before generating another. Brightness edits retain their latest values and panel input continues. [Backpressure checks](VALIDATION.md#bounded-lighting-updates).

**Protocol checks on d1d3218 completed.** PLAY and REC matched the reported transport and cue state in all 241 checks. Deliberate backpressure was tested only in software.

## Consistent turns when fingers lift — 2026-12-25

**Implemented and software validated.** A lifting finger now contributes its last valid radius to its partner’s turn, dropping out inside the spindle hold. A turn at lift can share the existing 2 ms report window with a new stroke. [Tests and limits](VALIDATION.md#consistent-turns-when-fingers-lift).

**Protocol checks on d1d3218 completed.** Both lift orders produced the expected rotation and returned to the starting position. Hands-on feel remains open.

## Faster multi-finger record joins — 2026-12-25

**Implemented and software validated.** Adding another finger copies the two bounded motion histories without recursively copying immutable samples. Each report now collects membership, weights and uncertainty in one pass. [Comparison](VALIDATION.md#faster-multi-finger-record-joins).

**Protocol checks on d1d3218 completed.** Scripted joins, movement and independent lifts passed. Timing of individual grip joins was measured separately in software.

## Consistent scratch feedback within a frame — 2026-12-25

**Implemented and software validated.** Record arcs, spindle holds, finger markers, rim and nudge highlights now share one visual sample from both decks. The input thread can advance while SDL paints. Contact ownership, scratch travel and audio submission stay unchanged. [Evidence](VALIDATION.md#consistent-scratch-feedback-within-a-frame).

**Protocol checks on d1d3218 completed.** Frame timing checked through simultaneous moves, release and panel transitions. Visual acceptance remains open.

## Playback and worker timing on ba89232 — 2026-12-25

**Earlier physical build, superseded by d1d3218.** In component tests the ten-minute MP3 probe fell from about 696 to 295 ms. With a simulated cooldown, first BPM estimates arrived about 350 ms sooner for supported eight- and fifteen-second synthetic clips. The peak guard used less CPU under dense overload with matching output sums. Dual playback averaged 59.94 FPS, scripted scratches 59.90–59.94 FPS. No output xruns, recoveries or clips. Diagnostics off. [Results and limits](VALIDATION.md#playback-and-worker-timing-on-ba89232).

**Open.** Measure end-to-end file and BPM readiness under load. Frame spikes, extreme pickup switches and cross-deck stress remain open. No new listening or manual feel assessment.

## Bound peak protection work during overload — 2026-12-25

**Implemented and software validated.** The stereo guard skips peaks the fastest release cannot reach and combines consecutive identical limits when the later one already controls recovery. All gain and output values matched the independent reference in [1,048,576 stereo frames](VALIDATION.md#bound-peak-protection-work-during-overload). No change to gain staging, latency or ceiling.

**Physical component comparison completed on ba89232.** Sustained clipping in delivered audio has not been tested.

## Reject changed files at decoder handoff — 2026-12-25

**Implemented and software validated.** An external decoder may keep reading an old file after its path changes. The worker now rechecks identity before returning a playback window or either half of a tempo window. [Regression results](VALIDATION.md#reject-changed-files-at-decoder-handoff).

**Limit.** The check uses device, inode, byte count and modification time. Replacing content while keeping all four fields identical is undetectable by this method. Installed on ba89232. Physical media removal remains untested.

## Batch MP3 duration reports — 2026-12-25

**Implemented and software validated.** The FILE loader reads groups of MP3 packet reports, letting the decoder fill its pipe between partial reads. Identical runs share duration and gapless trim arithmetic. The [builder check](VALIDATION.md#batch-mp3-duration-reports) reduced median time to identify a synthetic ten-minute file from about 101 ms to 45 ms.

**Physical component comparison completed on ba89232.** Time to playable audio under simultaneous dual loading remains open.

## Earlier BPM previews for short single-pass tracks — 2026-12-25

**Implemented and software validated.** The FILE worker now admits four- to sixteen-second non-looped tracks to the same early analysis path as the detector. Quiet-frame, output, buffer, pulse and competing-tempo checks still apply. In the [synthetic worker comparison](VALIDATION.md#earlier-bpm-previews-for-short-single-pass-tracks), eight- and fifteen-second examples showed a reading earlier. The four-second example still waited for stronger evidence.

**Physical worker comparison completed on ba89232.** Time to first displayed BPM under concurrent file loading and playback remains open.

## Platter and WAV performance on 629e9bf — 2026-12-25

**Previously installed and partially validated on the physical GR-2.** Strobe generation used 49–56% less CPU time, with matching sampled vertices. Identifying 12 synthetic WAV exports took about 4 ms versus 74 ms. Dual playback and all four scripted scratch runs averaged 59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Results and limits](VALIDATION.md#platter-and-wav-performance-on-629e9bf).

**Open.** Early frames and scratching still had intervals over 20 ms. Inspect the remaining spikes and extreme pickup switches. Direct visual comparison, real touch response and listening remain unverified.

## Faster metadata for exported recordings — 2026-12-25

**Implemented and software validated.** When opening WAV files matching the complete Cutglass export header and exact byte count, the worker gets the frame count directly. Other layouts keep the existing probe. Twelve synthetic exports took about 0.26 ms to identify in the builder, previously 10.66 ms. [Validation](VALIDATION.md#faster-metadata-for-exported-recordings).

**Physical component timing checked on 629e9bf.** The metadata result excludes decoding, staging and BPM detection.

## Lower platter light calculation cost — 2026-12-25

**Implemented and software validated.** Metal strobe dots reuse their known position for lighting when the screen coordinates cannot round to a different color. Pixel dots and uncertain positions keep the screen-space calculation. The ARM64 builder spent about 35–42% less CPU time producing moving metal dots. [Comparisons](VALIDATION.md#lower-platter-light-calculation-cost).

**Grouped instrument test completed on 629e9bf.** Native vertices matched. Direct display pixel comparison and owner lamp alignment review remain open.

## Finite pickup switch timing — 2026-12-25

**Implemented and validated as a compute probe.** The new `--switch 1` and `--switch 2` modes exercise complete pickup changes and track accumulated render delay. All 11,520 physical compute blocks through paired 31.71× stayed within budget. At 63.83× a change on the fast deck alone can exceed the available margin. Six matching-output filter variants failed to resolve the extreme case and were discarded. [Measurements](VALIDATION.md#finite-pickup-switch-timing).

**Open.** Investigate reducing memory traffic at high speed while retaining the full filter. Check realistic peak gesture durations separately. The isolated probe used d006c23.

## Parallel scratch playback on d006c23 — 2026-12-25

**Previously installed and partially validated on the physical GR-2.** In isolated opposite-direction 63.83× tests, DIGITAL, PHONO II and PHONO III each went from 216 elapsed deadline misses to zero across 216 blocks. PCM checksums matched. During four scripted scratch runs the installed helper rendered 27,440 blocks. Dual motor playback averaged 59.94 FPS, scripted scratching 59.90–59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Results and limits](VALIDATION.md#parallel-scratch-playback-on-d006c23).

**Open.** The deliberately sustained cartridge midpoint still missed every deadline at paired 63.83×. One asymmetric PHONO III block also missed. Investigate these and the increased early frame tail. Actual extreme-speed delivered playback, cross-deck capture under load, concurrent analysis, listening and manual feel remain separate checks.

## Independent scratch rendering on two CPUs — 2026-12-25

**Implemented and partially validated.** When both records are held or either enters a block at 12× or faster, independent decks can render concurrently. The original output thread owns the clock, mix and playback. Cross-deck capture stays serial. Startup failures and unclaimed tasks fall back to serial rendering. [Evidence](VALIDATION.md#independent-scratch-rendering-on-two-cpus).

In an isolated physical prototype, opposite 63.83× PHONO III fell from 3.93–3.95 to 2.24–2.26 ms elapsed per 128 frames with matching PCM checksums. Sustained pickup crossfades at that speed still missed deadlines. Helper scheduling and output counters checked on d006c23.

## Grouped playback and cache timing on 2bbc017 — 2026-12-25

**Previously installed and partially validated on the physical GR-2.** Median cache copy lock time fell from about 6.3 to 3.0 µs. Four minutes of dual playback averaged 59.94 FPS. Six Files cycles and four scripted scratching windows ran at 59.86–59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Results and limits](VALIDATION.md#grouped-playback-and-cache-timing-on-2bbc017).

**Serial baseline.** Dual PHONO III at opposite 31.71× missed 7 of 200 CPU deadlines in isolation. All three tested cartridges exceeded budget at paired 63.83×. See the d006c23 parallel comparison above. PHONO II application timing, listening, manual scratch feel and physical touch latency remain unverified.

## Shorter audio locks during file refills — 2026-12-25

**Implemented and software validated.** The worker checks its raw and encoded buffers for invalid samples before locking the deck. Epoch, bounds, join direction and eviction stay inside each copy lock. ARM64 checks eight samples per iteration. Median lock time in isolated builder trials fell from 1.04–1.13 µs to 0.33–0.42 µs for 512 frames. [Evidence](VALIDATION.md#shorter-audio-locks-during-file-refills). Included with pickup history in 2bbc017.

## Pickup history and high-speed deadline trial — 2026-12-25

**Implemented and partially validated.** PHONO II and III read one contiguous history window per output frame. The ARM64 interpolator applies its 8× gain once per stereo input. The physical dual PHONO III 31.71× compute trial missed 3 of 200 CPU deadlines versus 17 with c1d3b0a and 14 with 01a32df. PCM checksums matched. [Checks and tradeoffs](VALIDATION.md#pickup-history-and-high-speed-deadline-trial).

**Deployed in 2bbc017.** PHONO II at unity cost more in the initial probe. Verify PHONO II in the full application. Both decks at 63.83× still exceed the CPU budget.

## Physical playback and file browsing on c1d3b0a — 2026-12-25

**Previously installed and partially validated on the physical GR-2.** The internal 512-file scan took about 21 ms versus 174–177 ms previously. Dual playback ran at 59.94 FPS for 45 seconds and four scripted scratch windows averaged 59.78–59.94 FPS. No output xruns, recoveries or clips. Diagnostics are off. [Measurements](VALIDATION.md#physical-playback-and-file-browsing-on-c1d3b0a).

**Open regression.** Moderate-speed FILE reconstruction improved. The isolated PHONO III dual 31.71× probe missed more CPU deadlines. The mirrored history trial above reduced misses in isolation. Extreme-speed CPU misses remain open after 2bbc017. Dual 63.83× remains over budget. Physical touch feel, listening and removable media still need separate checks.

## Shared speed calculation for scratching — 2026-12-25

**Implemented and software validated.** The renderer reuses the fractional filter band for FILE cache bounds, edge fades and single-ring reconstruction. Existing filter lengths, speed transitions and travel remain intact. [Tests and limits](VALIDATION.md#shared-speed-calculation-for-scratching). Tested with autosave and Files on c1d3b0a. Sustained extreme dual scratch rates remain an open deadline risk.

## Faster large-folder scans — 2026-12-25

**Implemented and software validated.** Files opens a canonical folder once per scan, resolves aliases individually and yields during long listings. Record and Operator presses share the highlighted row with their feedback. The existing controls and selection order are unchanged. Autosave reads just the folder path. [Results](VALIDATION.md#faster-large-folder-scans). Internal storage timing checked on c1d3b0a. Repeated Files opening during playback checked on 2bbc017. Removable storage and deeper navigation remain open.

## Lower autosave cost — 2026-12-25

**Implemented and software validated.** Autosave now builds a detached settings snapshot once. At 12 tracks per deck this reduced median preparation time from about 207 to 95 µs in the ARM64 builder. [Evidence](VALIDATION.md#lower-autosave-cost). Included in c1d3b0a. The cause of the earlier long frame remains open.

## Extended playback on 01a32df — 2026-12-25

**Previously installed and partially validated on the physical GR-2.** The tuned
engine, scratch filter, monitor and playlist changes ran together. The
settled 150 seconds and four minutes with both motors averaged 59.94 FPS.
Scripted scratching averaged 59.86–59.94 FPS. No output xruns, recoveries
or clips. One early frame took 37.66 ms. Diagnostics are off.
[Measurements](VALIDATION.md#extended-playback-on-01a32df). Investigate
startup contention separately. Longer sessions, listening, physical
scratch response and sustained high-rate playback still need attention.

## Illustrated tap countdown — 2026-12-25

**Implemented and reviewed.** The earlier 29-figure edition introduced the tap sequence. Page 11 shows the two-tap countdown and a ready
six-tap correction. Page 24 explains when to keep tapping. [Checks](VALIDATION.md#illustrated-tap-countdown).
The PDF uses synthetic examples. Physical walkthrough remains open.

## Reuse playlist track bounds during playback — 2026-12-25

**Implemented and software validated.** Display and tempo queries reuse
the last track interval while the head remains inside it. A new SINGLE
loop has its own bounds. Each display read still samples the native head
and returns a fresh dictionary. [Checks](VALIDATION.md#reuse-playlist-track-bounds-during-playback).
Included in the grouped 01a32df playback run.

## Faster shared scratch filtering and bounded zoom copies — 2026-12-25

**Implemented and software validated with physical component measurements.**
Fast strokes use full vectors inside both overlapping filters and preserve
the exact edges. Waveform rebuilds use a single snapshot up to 8,192
frames and per-bin reads above that. [Results](VALIDATION.md#faster-shared-scratch-filtering-and-bounded-zoom-copies).
Included in the grouped 01a32df playback run. Sustained extreme speeds
remain over budget.

## Tuned release playback on 1e40b71 — 2026-12-25

**Previous installation, superseded by 01a32df.** EMBER FULL
averaged 59.94 FPS in settled playback, with both motors and across four
scripted scratch runs. Mean audio CPU fell from 1.050 to 1.012 ms per
block with both motors. No output xruns, recoveries or clips. Diagnostics
are off. [Results](VALIDATION.md#tuned-release-playback-on-1e40b71).
The independent probes for wider waveforms and faster scratching are
excluded from this installation. Long sessions, listening and physical
scratch feel remain open.

## Cortex-A72 release tuning — 2026-12-25

**Implemented and benchmarked.** [The release build](BUILDING.md#release-optimization)
uses `-O2 -mtune=cortex-a72` for the native engine. The generic profile
remains selectable. The physical two-deck probe averaged 2.5% less CPU for
PHONO III and 2.2% less for DIGITAL. Very fast sustained dual scratches
still exceeded the 128-frame budget. [Comparison](VALIDATION.md#cortex-a72-release-tuning).
Installed and checked in the 1e40b71 physical run.

## Physical playback and native timing on 7ccd12c — 2026-12-25

**Previous installation, superseded by 1e40b71.** EMBER FULL
averaged 59.94 FPS over 90 settled seconds and 59.78–59.94 FPS across
four scripted scratch runs. No output underruns, recoveries or new clips.
Diagnostics are off. Synthetic tempo analysis was faster. Wide zoom took
longer overall in one comparison. [Evidence](VALIDATION.md#physical-playback-and-native-timing-on-7ccd12c).
The subsequent 1e40b71 run includes separate zoom and compiler checks.
Listening, finger response and sustained capture remain open.

## Readable PAPER tempo and tap progress — 2026-12-25

**Implemented and software validated.** PAPER keeps its deck colors on a
light tempo badge and tap panel. All themes count down to the four-tap
minimum and tell you when the beat needs to be steadier. Touch and panel
actions are unchanged. [Checks](VALIDATION.md#readable-paper-tempo-and-tap-progress).
Installed in 7ccd12c. Physical PAPER readability is awaiting review.

## Faster stereo and mono tempo analysis — 2026-12-25

**Implemented and software validated.** The tempo worker combines the
first FFT stage with windowing. Each complete overlapping window needs two
transforms for stereo, one for identical channels and none for digital
silence. The detector still updates its history on every hop.
[Timing and accuracy checks](VALIDATION.md#faster-stereo-and-mono-tempo-analysis).
The 7ccd12c synthetic hardware check covers the native detector.
Time to first on-screen reading for uncached music remains open.

## Shorter audio locks during waveform zoom — 2026-12-25

**Implemented and software validated.** After a zoom, layout or source
change, the display copies the visible audio once up to 8,192 frames and
rebuilds the waveform after releasing the audio lock. Wider windows now
use per-bin copies. Scrolling still reuses cached peaks.
[Tests and timings](VALIDATION.md#shorter-audio-locks-during-waveform-zoom).
Separate hardware lock measurements are recorded in the later zoom study.

## Physical playback and BPM visibility on a005f70 — 2026-12-25

**Previous installation, superseded by 7ccd12c.** EMBER FULL
averaged 59.94 FPS in the settled 90-second sample, with both motors for
45 seconds and in four scripted scratch runs. The scratches had 17 frames
over 20 ms across the four runs. All four RPM changes showed the expected
tempo. No output underruns, recoveries or new clips were reported.
Diagnostics were switched off and verified while playback continued.
[Results and limits](VALIDATION.md#physical-playback-and-bpm-visibility-on-a005f70).
Long sessions, listening, physical touch latency and scratch feel remain open.

## Compact launcher input decoding — 2026-12-25

**Implemented and software validated.** Cutglass spends less time decoding
bursts of touch reports. It checks each complete line before applying it
and preserves the order and timing of individual moves and releases.
[Measurements](VALIDATION.md#compact-launcher-input-decoding). Included in the a005f70 instrument run.

## Captured record motion cost — 2026-12-25

**Implemented and software validated.** An owned record move routes directly
after input guards. Each finger can reuse its last projection when the view
and camera still match. No motion samples are dropped or combined.
[Comparison](VALIDATION.md#captured-record-motion-cost). Included in the a005f70 instrument run.

## Keep tempo visible during speed changes — 2026-12-25

**Implemented and software validated.** Top button and travel feedback move
clear of the BPM badge. In combined view, travel messages leave the deck
selectors clear and keep their position as earlier button messages expire.
[Checks](VALIDATION.md#keep-tempo-visible-during-speed-changes). All four speed switches passed the physical pixel check on a005f70.

## EMBER playback and diagnostics shutdown on ee627cb — 2026-12-25

**Previous installation, superseded by a005f70.** With EMBER FULL,
the later 90 seconds of playback averaged 59.89 FPS, both motors averaged
59.86 FPS and four scripted two-deck scratch runs averaged 59.78–59.94 FPS.
No output underruns, recoveries or new clips were reported. Diagnostics are
off. Reports stopped and a screenshot request was ignored while PCM continued.
[Measurements](VALIDATION.md#ember-playback-and-diagnostics-shutdown-on-ee627cb).
The subsequent a005f70 run covers RPM feedback.

## Reuse track order for queued loops — 2026-12-25

**Implemented and software validated.** SINGLE queue changes reuse immutable
track order and metadata, with independent playback coordinates for the new
loop. Track identity lookups use the inverse order built by the loader.
[Benchmark and coverage](VALIDATION.md#reuse-track-order-for-queued-loops).
Included in the grouped ee627cb playback run. Large shuffled SINGLE queues
remain software-tested only.

## File polling and queued tempo identity — 2026-12-25

**Implemented and software validated.** The tempo reader and queue cancellation
recognize a SINGLE track already adopted by audio, including a handoff during
a replacement request. File workers publish one busy flag for the tempo budget.
Normal frames skip copying job details. [Checks](VALIDATION.md#file-polling-and-queued-tempo-identity).
Included in the grouped ee627cb playback run.

## Faster autosave with shuffled playlists — 2026-12-25

**Implemented and software validated.** Autosave skips rebuilding unchanged
track orders while holding the input lock. A pending order or shuffle seed
change still preserves the selected, playing and queued tracks. The 2,048-track
per deck host benchmark fell from 6.55 to 0.09 ms per settings snapshot.
[Evidence](VALIDATION.md#faster-autosave-with-shuffled-playlists). Included in the grouped ee627cb playback run.

## Physical deployment and report shutdown on 12234c1 — 2026-12-25

**Previously installed and partially validated on the physical GR-2.**
The diagnostic request was removed on 12234c1. Reports stopped updating
while the same process stayed running. The short instrumented sample averaged
59.68 FPS with one interval above 33⅓ ms and zero output underruns, recoveries
or new clips. [Details](VALIDATION.md#physical-deployment-and-report-shutdown-on-12234c1).
The owner returned control after testing. Verified staging files were removed.
Group remaining playback and scratch checks with the next build.

## Diagnostics off during normal use — 2026-12-25

**Implemented and software validated.** Normal launches skip status files,
slow-frame traces, touch and diagnostic audio history, profiling and signal
captures. Autosave, display pacing, About, tempo and input warnings stay active.
A [temporary development request](BUILDING.md#physical-diagnostic-storage)
must be present at startup. Remove it immediately after testing and verify
that publication stops. A 15-minute timeout covers interrupted tests.
[Checks](VALIDATION.md#diagnostics-off-during-normal-use). Installed on the GR-2. Report publication
stopped after removal of the temporary request.

## Shorter status writer work intervals — 2026-12-25

**Implemented and software validated.** Batch small fields and yield
between frame-statistic columns on the writer thread. The local status
file now requires an explicit development test. Playback and the launcher
do not read it. Keep input health, About and preference autosave independent
of diagnostic reporting. [Evidence](VALIDATION.md#shorter-status-writer-work-intervals).
Check sustained frame tails in the next grouped physical run.

## Frame selection and scratch input on 5e94f45 — 2026-12-25

**Previously measured on the physical GR-2.** Settled and both-motor
playback averaged 59.94 FPS. Six scripted dual-deck scratch runs averaged
59.61–59.86 FPS with independent release. Zero output underruns, recoveries
or clips. State reads were faster under load. Overall scratch frame timing
remained similar and more early frames exceeded 20 ms. [Measurements](VALIDATION.md#frame-selection-and-scratch-input-on-5e94f45).
Investigate the status writer during long frames, including a 37.67 ms
outlier outside the timed windows. Listening and finger feel remain open.

## Select the frame and panel together — 2026-12-25

**Implemented and software validated.** Select the active panel and copy
its controller under one input lock. Direct painting, slide composition
and fallback drawing use that same decision after unlock. Settled decks
skip panel position assembly. [Checks](VALIDATION.md#select-the-frame-and-panel-together)
include dialog injection and fader pixels. Measured in 5e94f45.

## Reuse touch geometry on scratch reversals — 2026-12-25

**Implemented and software validated.** Keep up to 1,024 projected sensor
cells and 32 guard radii. Camera, resolution and travel changes use
distinct values. Every report still updates motion using its own timestamp
and contact owner. [Dispatch checks](VALIDATION.md#reuse-touch-geometry-on-scratch-reversals)
include identical dual-deck commands under synthetic repeated strokes.
Measured in 5e94f45.

## Reduce interpreter handoffs during frame status reads — 2026-12-25

**Implemented and software validated.** Read the stream, mixer and decks
under separate nonblocking locks. If a lock is busy, discard the partial
snapshot and repeat the complete read with the interpreter released.
[Contention checks](VALIDATION.md#reduce-interpreter-handoffs-during-frame-status-reads)
show fewer slow reads under synthetic load. Measured in 5e94f45.

## FLAC cache and playback on 68a1453 — 2026-12-25

**Previously measured on the physical GR-2.** All three FLAC changes
remain active. A paired synthetic refill took 170.26 ms median versus
194.86 ms with prior behavior. All raw and encoded bytes matched.
Settled and dual-motor playback averaged 59.94 FPS. Four scripted dual
scratch runs averaged 59.69–59.86 FPS. Zero output underruns, recoveries
or clips. [Run details](VALIDATION.md#flac-cache-and-playback-on-68a1453).
Frame timing comparisons continue above.

## Reuse adjacent FLAC window samples — 2026-12-25

**Implemented and software validated.** Forward and reverse four-second
refills reuse 48,123 raw stereo frames in the existing worker buffer.
A changed track, nonadjacent window or failed read invalidates reuse.
The encoder still processes the complete history. [Measurements](VALIDATION.md#reuse-adjacent-flac-window-samples)
cover isolated reads and synthetic groove equivalence. See the grouped physical run above.

## Seek across large FLAC blocks — 2026-12-25

**Implemented and software validated.** Use 32 KiB demuxer packets for
FLAC seeks. This resolves the reproducible 384 kHz timestamp failure
from the previous study. Reads from the start and other codecs retain
the decoder defaults. [Evidence](VALIDATION.md#seek-across-large-flac-blocks).
Included in 68a1453.

## Shorter FLAC seeks for file and tempo reads — 2026-12-25

**Implemented and software validated.** For eligible FLAC reads, decode
100–200 ms before the requested samples on a grid aligned to both clocks.
Keep the full original seek near EOF and for incompatible rates. No change
to groove history, read limits or other codecs. [Comparisons](VALIDATION.md#shorter-flac-seeks-for-file-and-tempo-reads)
include the original high-rate failure addressed above. Included in 68a1453.

## Paired EQ and grouped drawing on 8e46386 — 2026-12-25

**Previously measured on the GR-2.** Settled playback averaged
59.94 FPS. Four scripted dual scratch runs averaged 59.57–59.74 FPS.
No output underruns, recoveries or clips. All 16 isolated synthetic
renders matched across the two builds. The isolated timing gain did
not carry over to normal playback in this run.
[Evidence](VALIDATION.md#paired-eq-and-grouped-drawing-on-8e46386)
includes two early frames over 33⅓ ms during Deck 2 decoding.
Decoder changes measured above. Reporting overlap remains open.
Listening and finger feel remain open.

## Process DJ EQ channels together on ARM64 — 2026-12-25

**Implemented and software validated.** Pair left and right in
double precision for both EQ designs. Preserve channel independence,
per-sample ramps, filter state through bypass and the scalar fallback.
[Comparisons](VALIDATION.md#process-dj-eq-channels-together-on-arm64)
cover rapid changes, quiet tails and full mixer PCM. Both EQs cost
about 43% less in isolation on the builder. The complete session
saving is smaller. Installed and measured in 8e46386.

## Group consecutive SDL deck submissions — 2026-12-25

**Implemented and software validated.** Submit platter, vinyl and
reflection in one native call. Keep blend setup, geometry and reset
together for the strobes and monitor waveforms. The interpreter is
available to other threads throughout each group. Preserve software
drawing and the fallback for older libraries.
[Tests and timings](VALIDATION.md#group-consecutive-sdl-deck-submissions)
show lower submission CPU cost. Installed in 8e46386.

## Faster moving scratch guides and display scheduling measurements — 2026-12-25

**Implemented and software validated.** Project the 17 guide points
in one bounded native call, retaining eight recent curves per display.
The original projection remains available for comparison. No change
to input, audio or thread placement. [Results](VALIDATION.md#faster-moving-scratch-guides-and-display-scheduling-measurements)
include two scripted scratch trials on the earlier 67b0bb1.
Display scheduling delays explain only part of the observed gaps.
Included in the grouped 8e46386 run above.

## Monitor and sticker playback on 67b0bb1 — 2026-12-25

**Previously measured on the GR-2.** Settled playback averaged
59.94 FPS. Four scripted dual scratch runs averaged 59.61–59.74 FPS
with no intervals above 33⅓ ms. No output underruns, recoveries
or clips. Early playback and dual motors each had one longer
interval. The trace preserved the early peak beyond rollover.
[Results](VALIDATION.md#monitor-and-sticker-playback-on-67b0bb1)
show substantial wall time outside display CPU work on both peaks.
Investigate display waits and scheduling with file work active and
idle. Real finger response and listening remain open.

## Consistent monitor zoom and faster loop boundaries — 2026-12-25

**Implemented and software validated.** Snapshot both monitor
scales before reading either waveform so a linked zoom or gain edit
during extraction applies to the next frame. Reuse up to 1024
packed boundary shapes across both decks. The current color, cue and
labels still follow the frame. [Checks](VALIDATION.md#consistent-monitor-zoom-and-faster-loop-boundaries)
cover mid-read edits and dense timelines. Installed in 67b0bb1.

## Project marker stickers in one native call — 2026-12-25

**Implemented and software validated.** Rotate up to eight atlas
stickers in a single bounded call. The fixed record and reflection
vertices also stay on the drawing thread without yielding between
layers during geometry calculation. Keep scalar preview and fallback
paths. [Checks](VALIDATION.md#project-marker-stickers-in-one-native-call)
cover identical vertex bytes, SDL pixels and isolated CPU cost.
Installed in 67b0bb1. See the grouped run above.

## Keep peak deck frames for diagnosis — 2026-12-25

**Implemented and software validated.** Keep the worst slow deck
frame during the first minute, later use and contact separately.
Exclude captures, menus, transitions and the saver. Split setup
and housekeeping from the other poll stages.
[Checks](VALIDATION.md#keep-peak-deck-frames-for-diagnosis)
cover bounded retention and asynchronous output. Installed in 67b0bb1.
See the grouped run above.

## Short track preview and playback on 0221582 — 2026-12-25

**Previously measured on the GR-2.** Settled playback averaged
59.94 FPS. Four dual scratch runs averaged 59.57–59.74 FPS.
No output underruns, recoveries or new clips. Short track preview
saved about a second on a controlled pulse with full analysis
delayed. FILE polling changed little. [Measurements](VALIDATION.md#short-track-preview-and-playback-on-0221582)
include two early frames over 33⅓ ms. Peak retention followed in
67b0bb1. Listening, finger feel and real
music tempo accuracy remain open.

## Earlier BPM for short tracks played once — 2026-12-25

**Implemented and software validated.** A clear pulse in a 4 to
under 16 second track can appear during a quiet prefetch gap.
Analyze the actual audio once, retain the competing tempo check
and keep the stronger direct pulse requirement for repeated loops.
[Policy](TEMPO_ANALYSIS.md#short-tracks-played-once) and
[validation](VALIDATION.md#earlier-bpm-for-short-tracks-played-once)
describe the limits. Installed and measured in 0221582.
Real music accuracy remains open.

## Read ready file snapshots without yielding — 2026-12-25

**Implemented and software validated.** When the deck is free,
read FILE status in one nonblocking call. Contended reads still
release the interpreter while waiting for a fresh snapshot. No
change to adoption epochs. [Checks](VALIDATION.md#read-ready-file-snapshots-without-yielding)
cover busy and refilled windows. Installed and measured in 0221582.

## Transport lights and Guide on 553f86e — 2026-12-25

**Previously measured on the GR-2.** Settled playback averaged
59.94 FPS with two frames above 20 ms in 90 seconds. Four scripted
dual scratch runs averaged 59.36–59.90 FPS without output incidents.
Light updates took less time, and six quick Guide cycles after Files
had two frames over 20 ms compared with 15 previously.
[Evidence](VALIDATION.md#transport-lights-and-guide-on-553f86e)
includes the remaining startup spike. Investigate the first minute
of playback. Listening, physical LED observation and hand feel remain
open.

## Read transport lights without waiting on the audio lock — 2026-12-25

**Implemented and software validated.** An atomic word per deck
publishes Play and cue validity together. Each input drain sees the
latest published pair without entering the audio mutex or reading
a display snapshot. [Checks](VALIDATION.md#read-transport-lights-without-waiting-on-the-audio-lock)
include cue expiry, route changes and staged adoption. Included in
553f86e. See the physical report above.

## Keep Guide images while opening one menu — 2026-12-25

**Implemented and software validated.** When Files or Settings
opens alone, the hidden menu can hold the spare Guide image.
Overlapping slides retain both visible menu surfaces and can evict
the spare. [Evidence](VALIDATION.md#keep-guide-images-while-opening-one-menu)
includes physical baseline cycles on bc9fc79. Both Shift timings
were rechecked on 553f86e.

## Guide and file refill timing on bc9fc79 — 2026-12-25

**Previously measured on the physical GR-2.** Four seconds of
silent WAV cache preparation fell from 73.3 to 60.0 ms with the direct
reader. Settled playback averaged 59.94 FPS. Four scripted dual
scratch runs averaged 59.44–59.78 FPS with no new output incidents.
First Guide entry and settle stayed below the 25 ms trace threshold.
[Measurements](VALIDATION.md#guide-and-file-refill-timing-on-bc9fc79)
include extra startup work and later Guide spikes. The Guide
follow-up is above. Listening, scratch feel and
universal frame stability remain open.

## Skip unpublished groove output during FILE preroll — 2026-12-25

**Implemented and software validated.** Keep every sample needed
to warm the filter. Skip convolution for complete discarded blocks
and trim the temporary stereo output by 384,000 bytes for a full
refill. [Checks](VALIDATION.md#skip-unpublished-groove-output-during-file-preroll)
cover all small offsets, wraparound and invalid data. Included in
bc9fc79. Physical comparison above.

## Reuse the settled Guide image across slides — 2026-12-25

**Implemented and software validated.** Keep separate Shift slide
and settled Guide pixels until Files needs its target. The three
transition textures retain their original total size. [Checks](VALIDATION.md#reuse-the-settled-guide-image-across-slides)
cover repeated openings, Shift release and Files reclaiming the
target. Included in bc9fc79. Recheck repeated opening timings after
Files takes back its texture.

## Playback and About on 8174b6a — 2026-12-25

**Previously measured on the GR-2.** Four seconds of silent WAV
cache preparation fell from 107 to 73 ms. Playback held 59.94 FPS
in the settled and two-motor tests. Four scripted dual scratch runs
saw 118 intervals over 20 ms compared with 115 previously. No new
output underruns or clear overall audio CPU improvement. About
displayed the expected buffer duration and XRUN count.
[Details](VALIDATION.md#playback-and-about-on-8174b6a) include startup
and Guide spikes. Investigate scratch input processing and the first
settled Guide frame. Listening and physical touch feel remain open.

## Reuse stereo samples in the ARM64 phase filter — 2026-12-25

**Implemented and validated in isolation.** ARM64 widens rounded
float samples once before the groove filter and unrolls eight taps.
[GR-2 measurements](VALIDATION.md#reuse-stereo-samples-in-the-arm64-phase-filter)
show lower isolated CPU cost for FILE and capture with exact results.
Included in 8174b6a. See the grouped results above.

## Physical playback and cue placement on be06c91 — 2026-12-25

**Validated on the GR-2 with scripted input.** Build be06c91
averaged 59.94 FPS in settled playback and with both motors on.
Four dual scratch runs averaged 59.53–59.74 FPS with no intervals
above 33⅓ ms and no new output underruns. The cue followed the
finger while the scratch radius stayed locked. Direct WAV reads also
reduced cache preparation time on a silent fixture.
[Measurements](VALIDATION.md#physical-playback-and-cue-placement-on-be06c91)
leave occasional long frames, listening and hand feel open.

## Deck timing and main audio in About — 2026-12-25

**Implemented and software validated.** GLOBAL / ABOUT shows the last
deck FPS and the count of frame intervals over 20 ms, plus actual main
buffer size and XRUNs since launch. See the [control reference](CONTROLS.md#reading-performance-in-global--about)
and page 16 of the illustrated manual. [Validation](VALIDATION.md#deck-timing-and-main-audio-in-about)
covers the sample boundary, menu refresh and installation of be06c91.

**Physical comparison complete.** The instrument ran be06c91
with corrected ring placement, pitch cache, direct WAV reads and
short-loop previews. The About readout was checked on 8174b6a.

## Finger placement with Radius Lock — 2026-12-25

**Implemented and software validated.** The visual cue uses the
current touch radius while scratch travel and grip weighting keep
the locked radius. The control reference and Guide describe the
placement. Manual page 7 illustrates cue placement and marker choice.
The troubleshooting steps distinguish main and USB phones buffers.
See [checks](VALIDATION.md#finger-placement-with-radius-lock).
Included in be06c91. Hand operation and listening remain open.

## Earlier BPM readings for repeated clips — 2026-12-25

**Implemented and software validated.** An explicitly repeated clip
under 16 seconds can show a clear pulse during a quiet prefetch gap.
A competing tempo blocks the preview. The full model and cache still
wait. See [policy](TEMPO_ANALYSIS.md#short-loops-during-file-loading)
and [evidence](VALIDATION.md#earlier-bpm-readings-for-repeated-clips).
Included in be06c91. Real-world time to a correct
reading during concurrent playback remains open.

## Pitch fader layout and physical playback on c199d92 — 2026-12-25

**Implemented and software validated.** Reuse up to four pitch
fader layouts, including the scale and signed percentage. Pixels
matched the previous renderer. Both this and direct WAV reads are in be06c91.

**Physically measured.** The GR-2 ran c199d92. Settled playback and
both motors averaged 59.94 FPS. Four scripted dual scratch runs saw
111 frames over 20 ms, none over 33⅓ ms. No new output underruns,
recoveries or clips. Focus changes did not show a clear improvement
over 491a33f. [Details](VALIDATION.md#pitch-fader-layout-and-physical-playback-on-c199d92)
include Guide timing, grip travel and the remaining limits.
Continue investigating frame tails and the Guide settle frame.

## Direct reading of Cutglass WAV exports — 2026-12-25

**Implemented and software validated.** FILE refills and tempo scans
can read [the export format](BUILDING.md#file-decoder-source-build)
without starting a decoder process for every window. The existing
probe, other formats and DSP remain unchanged. [Builder measurements](VALIDATION.md#direct-reading-of-cutglass-wav-exports)
show lower decoding and staging times with exact samples. The physical
silent WAV check is recorded above. Time to a usable BPM reading remains open.

The GR-2 ran c199d92 before this WAV change. Verified 513
installed files and unchanged hashes for 16 protected files and the
launcher entry. See the c199d92 measurements above.

## GR-2 comparison of 6e318cd and 491a33f — 2026-12-25

**Physically measured, partially complete.** Reinstalled 491a33f on
the GR-2. Four dual scratch runs accumulated 96 frames above 20 ms
and none above 33⅓ ms versus 164 and three on 6e318cd. Output counters
stayed clear. [Comparison](VALIDATION.md#gr-2-comparison-of-6e318cd-and-491a33f)
includes the improved Guide opening and limits. Restored the original
FILE status read locally, retaining detailed timings, Guide and hold
changes. Listening and physical feel remain open.

## Reusing the platter when focus changes — 2026-12-25

**Implemented and software validated.** Both decks reuse the same
native platter renderer when focus changes. Camera movement rebuilds
the support and lamp vertices in C. See [measurements](VALIDATION.md#reusing-the-platter-when-focus-changes).
Included in the c199d92 physical comparison.

## Finding gaps for file tempo previews — 2026-12-25

**Implemented and software validated.** FILE workers vary retry timing
to avoid repeatedly missing quiet preview frames. All admission checks
and inference cooldowns remain. See [timings](TEMPO_ANALYSIS.md#retrying-a-deferred-preview)
and [tests](VALIDATION.md#finding-gaps-for-file-tempo-previews).
Updated the technical references for travel, crossfading and fixed DSP
delay. Included in c199d92. Time to a reliable
reading on uncached physical files remains unverified.

## Fresh FILE snapshots and separate poll timings — 2026-12-25

**Trial retired after comparison.** A FILE status read first tried
the deck mutex without yielding Python. If busy, wait with Python
released and read fresh state in the same playlist epoch. Added three
[poll timings](BUILDING.md) to separate slow source, file and shared
state reads. [Software checks](VALIDATION.md#fresh-file-snapshots-and-separate-poll-timings)
cover contention and cache changes. Measured in 6e318cd.

## Physical playback and Guide opening on 491a33f — 2026-12-25

**Previously measured.** The GR-2 ran 491a33f (64377d1854ae).
Playback averaged 59.79 FPS early and 59.93 settled, dual playback
59.94 and scripted dual scratches 59.74 and 59.69. No new output
underruns, recoveries or clips. The first Guide slide fell from 54.76
to 33.54 ms with a separate 32.15 ms settle frame. See
[comparison](VALIDATION.md#physical-playback-and-guide-opening-on-491a33f).
Physical feel and listening are open.

## Preparing the Shift layer and packing Guide labels — 2026-12-25

**Implemented and software validated.** The Guide now primes the Shift
layer shown on the opening Shift+MIX press and rechecks the signature
on release. A bounded cache reuses the four font corners for each ink.
[Checks](VALIDATION.md#preparing-the-shift-layer-and-packing-guide-labels)
cover exact vertices, pixels, fallback and chord handling. Measured in 6e318cd.

## Recover scratch timing during queued holds — 2026-12-25

**Implemented and software validated.** After a delivery stall, a series
of stationary reports can reclaim extra delay even when the movement
queue stays busy. Preserve the 28 ms reserve. [Synthetic tests](VALIDATION.md#recover-scratch-timing-during-queued-holds)
show recovery before the next stroke. Continuous turns remain open.
Measured in 6e318cd. Assess hold and release by hand separately.

## Clearer tempo feedback and lighter Guide updates — 2026-12-25

**Implemented and software validated.** The BPM card, Guide and tap panel
distinguish waiting, scanning, missing estimates, listening and stalled
capture. See [Tap Tempo](CONTROLS.md#tap-tempo-and-readable-bpm-field)
and the illustrated procedure on manual page 10. Restored texture-based
Guide entry after the measured hitch and skip unchanged labels and
explanations during partial updates. [Checks](VALIDATION.md#clearer-tempo-feedback-and-lighter-guide-updates)
cover rendering and manual overrides. First installed as 491a33f on the GR-2.

## GR-2 decoder and Guide comparison — 2026-12-25

**Previously measured.** The GR-2 ran e3f5ecf (b4ff872f1009).
Settled playback averaged 59.94 FPS with one frame over 20 ms in 90 s.
Two scripted dual scratches averaged 59.57 FPS. Output counters stayed
clean. The first Guide slide worsened to 54.76 ms. See the
[physical comparison](VALIDATION.md#gr-2-decoder-and-guide-comparison).
Listening, hand feel and owner acceptance remain open.

## Reusing the opening Guide frame — 2026-12-25

**Superseded after physical regression.** On supported GLES displays, prepare the Guide using the unpublished window before drawing the initial scene. Capture updates before painting the backdrop. Reuse those pixels during the slide and after it settles. Keep the existing texture target fallback. [Checks](VALIDATION.md#reusing-the-opening-guide-frame) cover partial slides and capture failure.

## Releasing discarded menu frames — 2026-12-25

**Implemented and software validated.** Guide, Settings and Files snapshots release their deck copies as soon as the frame is discarded. Both decks now retain the parameter values observed under the input lock. No change to garbage collection policy. See [measurements](VALIDATION.md#releasing-discarded-menu-frames).

## Reading decoder output without repeated interpreter handoffs — 2026-12-25

**Implemented and software validated.** The FILE worker and source BPM decoder can fill one bounded stereo block without reacquiring Python’s interpreter lock between short reads. Each BPM block still needs its own budget check. [Validation](VALIDATION.md#reading-decoder-output-without-repeated-interpreter-handoffs) covers cancellation, byte comparisons and simulated contention.

## GR-2 repeat playback and Guide updates — 2026-12-25

**Previously measured.** The GR-2 ran 3e0a1bc (441e8d673a11).
Deck 1 reused 83 of 87 windows. Early frames over 20 ms fell from 79
to 38 and the 100-change Guide test went from 95 to zero. Settled and
dual playback averaged 59.94 FPS. Two scripted scratch runs reached
59.78 and 59.69. No new output underruns, recoveries or clips.
[Measurements](VALIDATION.md#gr-2-repeat-playback-and-guide-updates)
include one 34.88 ms early frame. Next investigate decoding on the
other deck, first Guide opening and garbage collection pauses. Physical
touch latency, delayed-stop behavior by hand, listening and owner
acceptance remain open.

## Updating individual Guide controls — 2026-12-25

**Implemented and software validated.** Guide inspection reuses unchanged controls and knob faces on the existing texture. The Shift layer now keeps CLEAR CUE inside Record. [Validation](VALIDATION.md#updating-individual-guide-controls) covers software and GLES pixels, and measured redraw cost. Installed and measured in 3e0a1bc. No mapping change.

## Reusing buffered audio across repeating track joins — 2026-12-25

**Implemented and software validated.** Full FILE refills can reuse the same playlist phase from retained stereo samples, including joins, backward fills and ring wrap. No extra sample pool. Recheck source identity and epoch, then encode the groove as before. [Validation](VALIDATION.md#reusing-buffered-audio-across-repeating-track-joins) covers byte comparisons and timing. Installed and measured in 3e0a1bc.

## Recovering scratch timing at a confirmed stop — 2026-12-25

**Implemented and software validated.** After late input, reclaim added recovery time on an exact stationary report when the movement queue has drained. Preserve the 28 ms reserve and the immediate fader. The [delivery probe](SCRATCH_REFERENCE_BENCHMARK.md#late-reports-and-release) shows why coordination during continuous motion remains unresolved. [Checks](VALIDATION.md#recovering-scratch-timing-at-a-confirmed-stop) cover stops, moving counterexamples, releases and delayed turns. Installed in 3e0a1bc. Exact stall timing is software tested only.

## GR-2 playback, refills and Guide startup — 2026-12-25

**Previous measurement.** The GR-2 ran 9b9ba86 (af5c4d15b641).
Settled playback averaged 59.93 FPS, both motors 59.92 and scripted dual
scratching 59.61–59.78. No new output underruns, recoveries or clips.
The first Guide transition fell from 87.16 to 40.51 ms. The WIN screen
showed the full explanation and focus. [Results](VALIDATION.md#gr-2-playback-refills-and-guide-startup)
include frame tails and limitations. Manual
touch, listening and owner acceptance remain open.

## BPM previews at buffered file endings — 2026-12-25

Implemented and software validated. A short FILE deck or a track near the end of a nonrepeating playlist can allow an early reading during quiet gaps once all remaining audio is buffered. The reverse reserve, playback protection and full analysis budget remain in force. [Validation](VALIDATION.md#bpm-previews-at-buffered-file-endings) covers scheduling. Installed in 9b9ba86. Both physical decks used repeat, so the end condition remains software tested.

## Reusing file cache buffers — 2026-12-25

Implemented and validated in software. Each production FILE cache worker can fill the same private stereo and groove buffers on successive contiguous four-second refills. Short reads, joins and explicit loads retain independent storage. The physical decoder comparison was byte exact. Installed and measured in 9b9ba86. See [validation](VALIDATION.md).

## Readable Control Guide and first opening — 2026-12-25

**Implemented and software validated.** Guide explanations and Shift
previews now fit in full. The tempo strip also shows view, focus, source
mode and encoder bank. Updated the manual illustration and [controls](CONTROLS.md).
Prepare the existing Guide target before audio starts, rechecking live
values on entry. [Validation](VALIDATION.md#readable-control-guide-and-first-opening)
covers 1,007 tests and exact GPU reuse. No control mapping change.
First opening and the WIN explanation were checked on the GR-2 in 9b9ba86.

## GR-2 Guide caching and repeated returns — 2026-12-25

**Previous measurement.** The GR-2 ran a11dfb7 (47593f139cc7).
Ten scripted re-grabs returned to their exact starting position. Guide
drawing fell from 8.84 to 1.81 ms on average, with matching WIN and PLAY
screen checksums. [Instrument results](VALIDATION.md#gr-2-guide-caching-and-repeated-returns)
show 59.94 FPS during settled playback and 59.65 FPS in both dual scratch
trials with zero output errors. First Guide entry still reached 87.16 ms
and the worst early playback frame was 33.58 ms. Physical touch feel, listening and owner
visual acceptance remain open.

## Reusing the settled Control Guide — 2026-12-25

**Implemented and software validated.** Keep the existing Guide slide
texture through inspection and exit. On GLES, copy the changed window
on the GPU to preserve exact glyphs. Software SDL uses matching logical
dimensions on its target. Unsupported renderers retain direct drawing.
No additional texture or mapping change. Slow frame reports distinguish
screenshot work, panels, slides and saver activity. [Checks](VALIDATION.md#reusing-the-settled-control-guide)
cover exact pixels, fallback and reuse. Measured on the GR-2 in a11dfb7.

## Held returns and braking continuations — 2026-12-25

**Implemented and software validated.** Isolated tracked steps from
an exact resting anchor now stop on the measured position. A continuation
in the last two braking ramp lengths keeps the stop and starts the next
span from rest, preventing a one-sample speed spike. [Validation](VALIDATION.md#held-returns-and-braking-continuations)
covers repeated grabs, early and late continuation, release and audio
tests. The a11dfb7 run repeated both orders. Stop/restart feel remains open.

## Grouped GR-2 scratch and playback measurements — 2026-12-25

**Previous measurements.** The physical GR-2 ran 1bb5a1f
(7c4881d1f766), including the selected Corners highlight, shared
vinyl, spindle guard, grip timing and adaptive tracking. [Grouped
checks](VALIDATION.md#grouped-gr-2-scratch-and-playback-measurements)
measured 59.94 FPS in settled playback and 59.69–59.74 during scripted
dual scratching. No output underruns, recoveries or clips. Two finger
orders now differ by 0.0213 source frames on return in the scripted
check. The earlier run showed a roughly 4.8-frame offset and one
early 49.75 ms frame. Physical touch, listening and visual acceptance
remain open.

## Coordinated cuts on both decks — 2026-12-25

**Diagnostic implemented and software validated.** The [cut timing
probe](SCRATCH_REFERENCE_BENCHMARK.md#both-fader-ends-and-both-turn-directions)
now covers 768 held reversals with both fader ends, four pickups, two
directions and several report phases. The gain had returned to unity at
the delivered turn for all 6, 10 and 40 ms cuts. The timing gap remains
open. Check measured cadence, late events and releases next. No runtime
change in this diagnostic.

## Tracking fast scratch reversals — 2026-12-25

**Implemented and software validated.** Stabilized tracking now follows
unexpected fast turns more closely within the original sensor bounds.
Kept DIRECT, the 28 ms queue and the fader path unchanged. All 98 slow
motion reports matched. Position and PCM error fell in 36 fast synthetic
cases ([measurements](VALIDATION.md#tracking-fast-scratch-reversals)).
Included in 1bb5a1f. Physical feel and sound await assessment.

## Consistent timing after a multi-finger hold — 2026-12-25

**Implemented and software validated.** The grip now determines
stroke timing once from the combined movement when it sends a report
to audio. This removes a finger-order dependency on return after a long
hold. Kept the 2 ms coalescing limit, source timestamps, native queue
and fader path. [Checks](VALIDATION.md#consistent-timing-after-a-multi-finger-hold)
reproduce the previous return error and explain the residual tracking
offset. The grouped 1bb5a1f test reproduced closely matched return positions.

## Spindle guard input cost and grouped GR-2 checks — 2026-12-25

**Implemented and software validated.** SPINDLE GUARD and RADIUS LOCK
share the previous touch projection. A geometric test skips the full
crossing calculation for short arcs clear of the center. [Validation](VALIDATION.md#spindle-guard-input-cost-and-grouped-gr-2-checks)
covers 1,000 tests and matching commands over 104,544 simulated events.
Included in 1bb5a1f.

**Previous measurements.** GR-2 build 0b4fc81 (671fece2824b) includes
Corners, grip leverage, loop, BPM and diagnostics changes. SUGAR FULL
averaged 59.92 FPS with one motor, 59.94 with both, 59.65 and 59.57
during scripted dual scratching. No measured interval above 33⅓ ms or
output underruns, recoveries or clipping. Two finger orders gave outward
travel within 0.07 source frames. Return errors reached 13.22 frames before the timing fix. Listening, physical finger feel and visual acceptance remain open.

## Multi-finger scratch leverage and center feedback — 2026-12-25

**Implemented and software validated.** Fingers moving at the same
source timestamp now contribute their latest radii to one grip. Moving
one into the center hold leaves the others in control. The first point
on return sets an anchor. The STANDARD guide square follows a single
finger through the hold. Updated [controls](CONTROLS.md) and the
[illustrated manual](docs/manual/MANUAL.md). [Regression checks](VALIDATION.md#multi-finger-scratch-leverage-and-center-feedback)
cover all contact orders for two to five fingers. Installed in 0b4fc81.
Physical feel and latency remain open.

## Lower CPU cost for playback diagnostics — 2026-12-25

**Implemented and software validated.** The background writer now
encodes one bounded status section, deck or slow-frame event at a time
and checks its yield budget between sections. Frame summaries still
include missing stages as zero. [Paired measurements](VALIDATION.md#lower-cpu-cost-for-playback-diagnostics)
show lower CPU cost and identical output. All 994 tests passed. Included in
the 0b4fc81 instrument measurements.

## Loop reads, BPM handoffs and physical Corners checks — 2026-12-24

**Implemented and software validated.** When a file window contains
a complete loop longer than two seconds, decode each constituent track
once and reuse those samples within the request. The persistent memo
stays at two seconds. A BPM scan waiting for output or a quiet frame
keeps its worker when the track moves to the other deck. [Tests and
measurements](VALIDATION.md#loop-reads-bpm-handoffs-and-physical-corners-checks)
cover 180 PCM comparisons and 992 unit tests. Installed with 0b4fc81. Targeted
loop and handoff performance on hardware remains unmeasured.

**Previous measurement.** GR-2 build c9b28c3 (cd42f44a5557) passed
both Corners screen checks. Later one-motor playback averaged 59.89 FPS,
both motors 59.90 and scripted dual scratching 59.32 and 59.15. Zero
output underruns, recoveries or clips. Occasional frames above 33⅓ ms
remain. Investigate display and input waits during prefetch and scratching.
Physical feel, listening and owner review of the highlight remain open.

## Corners for MIX focus — 2026-12-24

**Design selected, implemented and software validated.** A filled badge
and three-pixel colored corners mark the deck controlled by Play and the
top encoders. The top line and corners follow the visible area between
the monitor docks and lower bars, even when zoom hides both badges.
Kept the original badge targets, camera, selected platter outline and
full brightness on both decks. Updated the [manual](docs/manual/MANUAL.md),
[control reference](CONTROLS.md), contextual Guide and [tour](TOUR.md).
[Software checks](VALIDATION.md#corners-for-mix-focus) compare the actual
renderer with the selected preview. Physical display checks passed on both
sides in SUGAR. Visual acceptance on the instrument remains open.

## Parallel groove encoding and SUGAR playback — 2026-12-24

**Implemented and software validated.** LIVE and FILE now share the
128-tap groove calculation. ARM64 works on eight adjacent stereo frames
in parallel. The scalar reference matched every checked sample. The
[benchmark](VALIDATION.md#parallel-groove-encoding-and-sugar-playback)
shows lower CPU cost per block and a small penalty on single-frame input.
Installed with Corners in c9b28c3. Playback counters below are historical.

**Previous measurement.** GR-2 build 17aa678, identity a9ad04ef5bcd,
includes the earlier browser, BPM, cue and touch changes. SUGAR FULL
settled at 59.94 FPS, both motors at 59.86. Scripted dual scratching
averaged 59.32 and 59.40 FPS with one 34.08 ms frame. No output xruns,
recoveries or clipping. Reusing an ID during Guide entry released only
its original deck. Manual feel, listening and real tempo accuracy remain open.

## Scratch contact handoff during menu slides — 2026-12-24

**Implemented and software validated.** A reused touch ID cancels the
previous gesture before the sliding menu can block the new press. Other
fingers keep their ownership. Record gestures no longer copy shared settings
or rebuild both camera views on landing and lift. Touch uncertainty keeps
the same bounds with less trigonometry. [Tests and timings](VALIDATION.md#scratch-contact-handoff-during-menu-slides)
cover repeated short strokes and continuous motion. The two-deck handoff
passed a protocol check on the instrument running 17aa678.

## Folder scanning and physical playback checks — 2026-12-24

**Implemented and software validated.** Files skips irrelevant artwork,
cancels obsolete scans, lists each resolved path once and keeps Operator
on the same footer action as rows arrive. Long names keep both ends.
See the [illustrated first steps](docs/manual/MANUAL.md#first-five-minutes).
Installed with 35274aa in 17aa678.

**Earlier measurements.** The GR-2 ran a656ce3, identity db369c77783b.
Settled SILVER FULL averaged 59.94 FPS with one motor and 59.90 with two.
Two scripted dual scratches averaged 59.36 and 59.28. No new output
underruns. [Timing and protocol checks](VALIDATION.md#folder-scanning-and-physical-playback-checks)
include startup spikes, menu transitions and BPM captures. Continue reducing
input work on long scratch frames. Listening and finger feel remain open.

## Paired BPM reads and cue snapshots — 2026-12-24

**Implemented and software validated.** Use one decoder process per
16-second FILE analysis region with an independent budget check for each
eight-second read. A cue lookup uses fresh native metadata without copying
waveform samples. A display read begun before the cue changed can no
longer erase its replacement. [Tests and timings](VALIDATION.md#paired-bpm-reads-and-cue-snapshots)
cover cancellation, a playlist mutation, cue replacement and decoder
output. Installed with the browser changes in 17aa678.

## Batch monitor labels and tempo badge — 2026-12-24

**Implemented and software validated.** Submit monitor playhead lines,
deck labels and the BPM badge with their neighboring text in the existing
accelerated UI batch. Skip hidden fader calculations and avoid recomputing
tap intervals for the closed badge. [Pixel comparisons and timings](VALIDATION.md#batch-monitor-labels-and-tempo-badge)
cover both renderer paths. Installed in a656ce3 together with 5cddcc3
and 863f649.

## Physical playback and shared BPM scans — 2026-12-24

**Previous measurement.** The GR-2 ran a8c5bf3, identity 4eec37f4cbe1,
superseding d1658a7. Settled SILVER FULL averaged 59.93 FPS with one motor
and 59.90 with two. Two scripted scratch runs reached 59.11 and 58.99 FPS.
No new audio xruns, recoveries or clips. All four RPM changes showed the
expected BPM in the instrument captures. [Checks and timing](VALIDATION.md#physical-playback-and-shared-bpm-scans)
include one 46.98 ms interval around startup. Further reduce the frequency
of long frames during two-deck scratching. Listening and finger tests remain open.

**Installed, software validated.** Keep scanning
a track while either FILE deck needs it. The spare worker takes the next
track without restarting the shared analysis. Installed in a656ce3.

## Scratch stops and input recovery — 2026-12-24

**Installed, software validated.** A
rejected movement at lift no longer restarts a stationary stroke with
zoom compensation off. The launcher reader releases held controls on bad
touch phases, invalid coordinates and malformed analog messages and accepts
the next valid press. [Checks](VALIDATION.md#scratch-stops-and-input-recovery)
cover both scratch responses and one to five contacts. Installed in a656ce3. Manual lift
feel and physical input loss remain open.

## Reuse transport glyphs and batch small panels — 2026-12-24

**Implemented and software validated.** Changing speeds and clocks reuse
fixed-position glyphs. Short, multicolor groups of solid rectangles can share
one opaque geometry call on the accelerated UI path. The default software
renderer still uses direct drawing. [Checks and benchmarks](VALIDATION.md#reuse-transport-glyphs-and-batch-small-panels)
include fallback, clipping and small buffers. Installed in a8c5bf3 together with
d117ed8 and 04d92c5. See the combined measurements above.

## Shorter input lock and deferred trace formatting — 2026-12-24

**Installed and measured in a8c5bf3.** Read and
decode launcher input outside the frame lock. Keep dispatch, contact loss,
grip deadlines and fresh LED state under that lock. Store immutable binary
diagnostic records in memory and format the complete JSON trace during
diagnostic export. Reuse the calibrated inverse camera for contact checks
and skip idle transition sampling. [Timing and tests](VALIDATION.md#shorter-input-lock-and-deferred-trace-formatting)
show lower input cost and slower diagnostic export. See the grouped physical
scratch comparison above.

## Physical frame comparison and faster BPM feedback — 2026-12-24

**Previous measurement.** The GR-2 ran d1658a7, identity
36d2e6a1614e, superseding 6ec8591c1ea3. Settled SILVER FULL averaged
59.92 FPS with one motor and 59.88 with two. Two scripted scratch runs
averaged 58.86 and 58.91 FPS. Audio CPU per block fell in both playback
samples. Zero output xruns, recoveries and clips. [Measurements](VALIDATION.md#physical-frame-comparison-and-faster-bpm-feedback)
include a 39.55 ms scratch frame. Investigate display waits during simultaneous
input. Touch feel, physical latency and listening remain open.

**Installed and checked in a8c5bf3.** AUTO BPM
follows pitch and RPM between analysis polls, including other-deck routes.
Retire stale model inference and release its snapshot after transfer.
The [manual](docs/manual/MANUAL.md) shows a 120 to 126 BPM pitch example.
See RPM feedback results above.

## Reuse paper and stationary monitor geometry and time collector pauses — 2026-12-24

**Implemented and software validated.** Rotating labels reuse six display
vertices inside the viewport. Scratch stickers reuse their unrotated shape.
Each deck reuses its last waveform triangles while the native grid revision
and all drawing parameters match. Cue and retention checks still run.
Display thread CPU and completed garbage collections now accompany frame
traces. [Validation](VALIDATION.md#reuse-paper-and-stationary-monitor-geometry-and-time-collector-pauses)
includes the small moving-grid cost. Installed together with 6f22ee2
in d1658a7. See the combined measurements above.

## Physical input timing and leaner pickup and touch processing — 2026-12-24

**Previous measurement.** The GR-2 ran source 347d304, identity
6ec8591c1ea3, superseding 9879c1e92512. This includes FILE preparation,
input dispatch and BPM updates. Settled SILVER FULL playback measured
59.94 FPS with one motor and 59.92 with both. Paired scripted scratches
averaged 58.90 and 58.66 FPS. The second trial had a 46.57 ms frame.
Zero output xruns, recoveries and clips. [Measurements](VALIDATION.md#physical-input-timing-and-leaner-pickup-and-touch-processing)
separate overlapping input and render durations. Long scratch frames,
physical touch latency and listening remain open.

**Installed with d1658a7.** Reuse the
camera transform for scratch uncertainty, pair ARM64 stereo pickup inputs
and sample fresh Play and cue lights with a nonblocking first attempt.
Retain the normal status read on contention. The physical comparison below the
latest heading includes the rendering changes.

## Illustrated beatmatching practice — 2026-12-24

**Implemented and visually reviewed.** The [manual](docs/manual/MANUAL.md)
now shows how to identify a late kick, select Deck 2, align the decks with
BEND and correct ongoing drift with PITCH. A fourth new example explains
LIVE LIMIT in troubleshooting. [PDF checks](VALIDATION.md#illustrated-beatmatching-practice)
cover all 40 pages. Manual walkthrough pending. The physical GR-2 now runs
347d304, identity 6ec8591c1ea3. See the grouped physical results above.

## Retire stale tempo decodes and limit loop copies — 2026-12-24

**Implemented and software validated.** The tempo sampler interrupts an
obsolete analysis read on a track switch or exit from FILE. Matching keys
keep their scan. Short loop analysis wraps from the original buffer.
Loading no longer shortens the pause after a slow frame.
[Tests](VALIDATION.md#retire-stale-tempo-decodes-and-limit-loop-copies)
cover the scheduler and native spectral results. Included with e55bda3
and fc49db0 in the grouped 347d304 run. Time to a correct BPM on real material is still unverified.

## Dispatch touches before lighting and group frame reads — 2026-12-24

**Implemented and software validated.** Drain input and flush due grip
motion before looking up current transport lights. Sample both decks,
routes and stream status through a single native call using separate
short locks. [Input counters](BUILDING.md) separate CPU, event lock and
lighting time in the existing rolling window and slow frame trace.
[Tests](VALIDATION.md#dispatch-touches-before-lighting-and-group-frame-reads)
include real binding comparisons. Included in the 347d304 installation. Touch latency is unverified.

## Physical pickup measurements and faster FILE preparation — 2026-12-24

**Installed and physically measured.** The GR-2 runs source 8f3894a,
runtime 9879c1e92512, superseding c7cc309089a6. The grouped PHONO, menu,
tempo and input changes gave 59.94 FPS settled, 59.85 with both motors
and 58.91 / 58.86 during paired scripted scratches. No output xruns,
recoveries or clips. [Measurements](VALIDATION.md#physical-pickup-measurements-and-faster-file-preparation)
show lower audio CPU use, particularly with one deck stopped. Frame
tails during scratching remain open, as do listening and touch acceptance.

**Installed in 347d304 and software validated.** Prepare
neighboring FILE groove samples together, reuse identical MP3 packet
metadata and avoid copying whole repeated windows twice. The grouped physical measurements are above.

## Preserve PHONO tails while reducing silent work — 2026-12-24

**Implemented and host validated.** PHONO II and III now skip work only
after exact zeros have cleared the relevant histories. Both cursors keep
advancing. Active stereo output filters retain their tap order in two
contiguous spans. [Validation](VALIDATION.md#preserve-phono-tails-while-reducing-silent-work)
covers synthetic output equality, filter cost and the existing audio tests.
Included in the grouped 8f3894a installation. No listening verdict.

## Reduce per-frame tempo and touch work — 2026-12-24

**Implemented and host validated.** Automatic tempo display no longer
re-reads two file heads just to maintain empty tap histories. Opening a
tap panel and maintaining a draft or manual override still check the
current source identity and speed. A precise contact reuses its inverse
transform for noise bounds and travel. Dialog guards now query only the
relevant contact while moving. [Checks](VALIDATION.md#reduce-per-frame-tempo-and-touch-work)
include unchanged synthetic motion. Included in the grouped 8f3894a
installation.

## Physical vinyl sweep and faster file feedback — 2026-12-24

**Installed and validated on the physical GR-2.** Source 3748cd5,
version 0.3.0-beta.1, runtime c7cc309089a6 supersedes 6b6c3c981bde.
All 19 schemes now have studio vinyl on both decks. SILVER averaged
59.93 FPS settled and 59.94 with both motors. Short two-motor intervals
across the 19 schemes averaged 59.46 FPS. Two simultaneous scratch
runs averaged 58.70 and 58.57 FPS. Output xruns, recoveries and clips
stayed at zero. [Full results](VALIDATION.md#physical-vinyl-sweep-and-faster-file-feedback).
Long frames during initial file work and scratching still need attention.
Owner listening and manual feel remain open.

**Implemented and included in 8f3894a.**
Wake FILE tempo publication at adoption and track changes, keep the full
browser selection index out of per-frame copies, reuse one Settings
snapshot and cache the now-static TECHNO preview. No change to BPM scoring,
manual tap priority or audio DSP.

## Studio vinyl across all decks and leaner scratch feedback — 2026-12-24

**Implemented, host validated, physical validation partial.** Both decks in
all 19 schemes now use studio lighting in both quality modes, including
TECHNO and its previews. Keep the per-side colors, black override, labels,
subtle motion and original screensaver. [Gallery](demos/studio-light/README.md)
and [measurements](VALIDATION.md#studio-vinyl-across-all-decks-and-leaner-scratch-feedback).

The GR-2 currently runs intermediate source 769ebb5, runtime 6b6c3c981bde,
which still uses the previous TECHNO reflection. SILVER settled at 59.94 FPS
with one motor and 59.92 with two. Dual scratch trials averaged 57.46 and
57.58 FPS. Zero output xruns or recoveries. Earlier installation notes below
are historical. Next, build and test the combined update including the
single diagnostic history, reduced contact work and cached scratch guide.
Check long frames and uninterrupted playback under load. Listening,
finger feel and physical acceptance remain open.

## Studio reflection in performance view — 2026-12-24

**Implemented and host validated.** The owner prefers the studio finish and
accepts subtle motion. Reuse the existing light pass and timing with a shared
1 MiB texture for all performance themes except TECHNO. Preserve the saver,
colors, labels, motor and DSP. Updated manual examples and the browser study.
[Validation](VALIDATION.md#studio-reflection-in-performance-view) covers the
host. Native build, deployment and matched physical runs remain pending.

## Physical playback and studio light study — 2026-12-24

**Installed and partially validated on the GR-2, 2026-12-24.** Source
`e4414d5`, version 0.3.0-beta.1, runtime `4869b88da7e1` supersedes
`4605cdde2371`. Earlier installation and availability notes below are
historical. [Measured runs](VALIDATION.md#physical-playback-and-studio-light-study)
averaged 59.93 FPS with one motor running, 59.90 with two and 57.92 during
scripted dual scratches. Zero output xruns and recoveries in these runs.
Address the remaining long frames during scratching and initial file work.
Manual touch, listening, LIVE sources and sustained reliability still need
acceptance. The original lighting remains installed.

The [studio light comparison](demos/studio-light/README.md) is implemented
and browser-tested separately. The owner prefers the new study. Test its
directional reflection under motion and load, preserving TECHNO, label
artwork, scheme colors, the black override and the original screensaver.

## Shared long-track BPM analysis — 2026-12-24

Implemented and host-validated. For tracks at least 16 seconds long,
changing repeat policy or using the same recording on both decks can
reuse one scan. Short loops retain independent analysis. [Tests](VALIDATION.md#shared-long-track-bpm-analysis)
cover cache reuse and in-flight changes. Measure scanning load during
playback on hardware. No new detection accuracy or latency claim.

## Scratch timing boundaries — 2026-12-24

Implemented and host-validated. Rounding at motion window and lift
thresholds no longer flips a tested reversal as the source clock advances.
[Checks](VALIDATION.md#scratch-timing-boundaries) include 933 tests and
76 controller-to-audio releases. Check signed release and slow holds on
the instrument before assessing feel. No installation change.

## Playlist buffer retirement — 2026-12-24

Implemented and host-validated. The loader and out-of-window seek worker
release the previous audio buffers after unlocking playlist state. The new
native exchange API requires rebuilding the engine with its Python bindings.
[Checks](VALIDATION.md#playlist-buffer-retirement) cover delayed cleanup
and rollback. Measure frame tails and audio counters during replacements on
the instrument. No install or FPS claim.

## First playback walkthrough — 2026-12-24

Corrected the [manual](docs/manual/MANUAL.md) to match the latest
motor-state rule and illustrated the transport indicator. The first six
steps fit one page. [Host checks](VALIDATION.md#first-playback-walkthrough)
passed. A physical walkthrough is still pending. No runtime change.

## Settled crossfader gains — 2026-12-24

Implemented and host-validated. Both renderers stop recalculating fader
gains within a locked block once position and both gain ramps finish.
[Comparison](VALIDATION.md#settled-crossfader-gains) covers all four curves,
moving targets, cue and main output. Measure sustained output deadlines
and listen during rapid cuts on the instrument. No installation change.

## Operator prompts — 2026-12-24

Implemented and host-validated. The transport bar follows the focused
deck’s Operator action. The track popup shows the configured timeout.
Updated the [manual](docs/manual/MANUAL.md) and guide. [Checks](VALIDATION.md#operator-prompts)
cover mode changes and previews. Physical readability remains unverified.
No mapping or installation change.

## Clearer performance overlays — 2026-12-24

Implemented and host-validated. At combined fit, both deck badges clear
the BPM and right-bank panels. The compact legend clears FWD and shows
live utility values, including the correct unused Shift+RIGHT1 slot.
The [manual](docs/manual/MANUAL.md) shows both banks and the current
two-deck layout. [Evidence](VALIDATION.md#combined-overlay-layout)
covers 928 tests and 1,824 fitted deck cases. Check human readability,
touch alignment and custom camera positions on the instrument.
No installation change.

## Background capture export — 2026-12-24

Implemented and validated on the host. Shift+Menu fixes the end of the
recording at Menu release. Each deck writes its own WAV off the input
thread and signals completion. The previous WAV survives failed exports.
[Checks](VALIDATION.md#background-capture-export) include 925 Python tests,
native ring and pickup fixtures and full-size WAV equality. Verify storage
latency, export feedback, scratch continuity and clean exit on hardware.
No installation change.

## Illustrated workflows — 2026-12-24

Implemented and reviewed for application bf7bc06. The [manual](docs/manual/MANUAL.md)
now pairs all 13 task chapters with examples, including browser selection,
the focus badge, cue and scratch guides, fader pickup and tapped tempo.
The PDF keeps the complete reference in 39 pages with 18 figures.
[Verification](VALIDATION.md#illustrated-workflows) covers source captures,
embedded pixels, captions and repeatable builds. A physical walkthrough
remains pending. No runtime or installation changes.

## Lower peak protection cost — 2026-12-24

Implemented and host-validated. The peak guard tracks only active attack
deadlines in its lookahead window. Gain, delay and linked stereo output
matched the full scan for every supported delay. [Checks](VALIDATION.md#peak-guard-deadlines)
include 922 Python tests, seven native fixtures, sanitizers and timed
overload cases. Physical CPU cost and output stability during a loud
two-deck mix remain unverified. No installation change.

## USB cue isolation — 2026-12-24

Implemented and validated with synthetic streams. Disabled cue publication
skips the cue lock. Device and buffering changes invalidate pending work.
New devices start with cleared cue limiter history. The main mixer and
source-change smoothing stay intact. [Tests and limits](VALIDATION.md#cue-queue-isolation)
cover clock drift, partial writes, stalls, disconnects and queue resets.
No installation change. Physical USB playback, reconnects and concurrent
main output counters remain unverified.

## Shorter waveform locks — 2026-12-24

Implemented and host-validated. The monitor reuses complete retained
peak groups while scrolling and positions bars after releasing the deck
lock. [Measurements](VALIDATION.md#scrolling-waveform-locks) include
matched peak data, translated pixels, memory checks and shorter critical
sections. The savings are small. Confirm frame tails and audio stability
on the instrument during dual-deck scrolling. No installation change.

## Faster BPM analysis and publication — 2026-12-24

Implemented and validated on the development host. Shared tracks need one
scan, very short loops use bounded batches, and FILE results wake the
sampler without extra LIVE votes. The FFT reuses rotations and input
indices. [Validation](VALIDATION.md#tempo-worker-comparison) covers 922
tests, matched features and a 47% reduction in spectral processing CPU
time. The estimator and cache version are unchanged. Physical playback,
time to a reliable estimate on real tracks, and frame tails during
simultaneous scans remain open. No installation change.

## Task-oriented manual — 2026-12-24

Implemented and reviewed in software for application 5608cf9. The
[manual](docs/manual/MANUAL.md) starts with one track and a first mix.
Separate chapters cover live recording, cue points, headphone monitoring,
tempo, touch response and symptom-based troubleshooting. The PDF includes
the complete [control reference](CONTROLS.md). Corrected its conflicting
utility Shift+RIGHT1 table entry against the input handler. All 39 pages
were visually reviewed and navigation checks passed. See the
[PDF verification record](VALIDATION.md#task-oriented-manual).
A physical walkthrough remains pending. No runtime or installation changes.

## Pickup, monitors and scratch follow-up — 2026-12-24

Implemented and host-validated. PHONO II and III now calculate all eight
interpolation phases together. The waveform renderer merges adjacent
opaque regions, reuses stationary windows and aligns software pixel edges.
FILE headers show track progress and in-track cues. The transport clock
uses minutes and seconds. Sparse motion correction now covers up to
1.5 coordinate cells. [Validation](VALIDATION.md#pickup-monitor-and-scratch-follow-up)
records 917 unit tests, 15 native checks, lower pickup CPU usage, improved
steady motion and a small changing-speed tradeoff. No installation change.
Next, improve manual navigation and BPM turnaround. Physical validation
still needs matched dual-deck timing, accelerated pixels, audio counters
and listening tests.

## Dual-deck pacing and slow scratching — 2026-12-24

Implemented and host-validated on the local branch. Physical acceptance
remains open. Input dispatch releases the shared lock every 32 messages
during bursts. Each deck reuses unchanged chassis geometry. The fallback
frame clock corrects sleep drift. The peak guard skips unnecessary scans,
and sparse motion correction adapts to the estimated cell crossing time.

All 915 unit tests and 15 selected native checks passed. Synthetic steady
0.005× strokes had lower speed error in both directions. Some changing-speed
cases regressed slightly. See [measurements and limits](VALIDATION.md#dual-deck-pacing-and-slow-scratching).
No installation change. Next, compare matched dual scratching, playback
and concurrent analysis on the physical instrument, checking frame tails,
input dispatch, output and capture xruns, release feel and audible turns.
Stable 60 FPS and uninterrupted hardware audio remain unverified.

## README and remote pushes — 2026-12-24

Implemented and validated in software. [README.md](README.md) now gives a
quick start. The [screenshot tour](TOUR.md) and [technical notes](REFERENCE.md)
hold the detailed examples and background. [CONTROLS.md](CONTROLS.md) remains
the complete mapping reference. All 89 local links and image references across
the three pages resolved, and the license check passed. AGENTS.md requires
explicit user approval before any remote push. No runtime or installation
changes. Existing physical acceptance work remains open.

## Source beta 0.3.0-beta.1

VERSION supplies the beta identifier for About. The release workflow publishes
this tag after source checks. See the latest installation record above for
the physical test build. No tag or remote update was made during testing.

## Global About screen — installed and display-verified, 2026-12-21

Settings → Global → About displays the packaged VERSION, the first 12
characters of the bundle identity, sdkboi, the careware license type and the
project URL. Source runs show UNPACKAGED. The page has no editable settings.
All 208 selected software tests passed, including navigation, rendering and
an installed bundle fixture. The 1024×600 software render was visually checked.

The incremental Debian 12 ARM64 build of d6aa5b2 passed 910 unit tests and the
native checks. It reused verified source-built decoder, tempo and artwork
caches. All 511 installed files verified on the physical GR-2 for build
4605cdde2371. Preferences, both capture WAVs and launcher metadata matched
across installation. After reopening through the launcher, protocol-driven
Settings and tab selection reached About. The 1024×600 device capture showed
0.3.0, the matching build, author, license and project URL without clipping.
Manual panel and finger operation remain unverified.

## Repository cleanup — implemented and host-validated, 2026-12-21

[Launcher compatibility](BUILDING.md#launcher-compatibility) documents the
published interface at `27d3822`. Removed five superseded launcher patches
and their application steps. The earlier license proposal, standalone
galleries and retired rendering experiments remain in Git at `c9fe222`.
[Retained artwork sources](demos/README.md) support builds and tests.

All 908 host Python tests passed with freshly prepared artwork. Both native
and Python curvature checks passed 2,160 cases each. License checks passed.
No application or installed files changed. Existing physical acceptance
items remain open.

## FILE opening estimates — installed, partially validated, 2026-12-21

Current release `2a311179c99510a379598c29eb7abbdfc391c876bef15573d33eea4cca0e8151`
uses a second section when the opening pulse and its octave are nearly tied.
A clear native reading can appear between playback prefetch jobs. Full
inference and final cache entries retain their existing policy. All 907 ARM64
unit tests and required build checks passed. See [TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md)
and [VALIDATION.md](VALIDATION.md). Early results remain provisional.
Unresolved tracks can still wait for inference. Annotated music, touch under
load, LIVE acquisition and listening remain open.

## BPM timing version 5 — preceding installation, 2026-12-21

The source now fits steady beat predictions across missed and inserted peaks,
retaining the flexible estimator as fallback. FILE cache identity advances to
v5. All 119 tempo tests passed. Physical GR-2 checks compared both functions
in memory, including eight generated model inputs and a paced playback check
with zero reported xruns. A separate concurrent model reduced FPS during the
audio fixture run. Production still uses one shared model. See
[TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md#version-5-timing-update--2026-12-21)
for accuracy, timing and limits. Installed from runtime source
`9cd0b69` as `3228c91d00f50f7f364c38c7ad02d98edf3a18baadff5671fac396c0d2d4d4ef`.
All 904 ARM64 unit tests and required native/workflow checks passed. Both FILE
decks resumed. During model work the physical instrument averaged 59.5 FPS
with zero reported xruns and a provisional 142 BPM reading on Deck 2.
Short clips on Deck 1 remained unknown. See [VALIDATION.md](VALIDATION.md).
Annotated music, short clips, LIVE acquisition, touch under load and listening
remain open. Initial FILE analysis can be delayed by playback cache filling.

## Deck selection and temporary bend — 2026-12-21

**Installed and validated with scripted inputs on the physical GR-2.**
The preceding release from commit `34c47db` was
`ca872693b4d6fdb44034b26b106934a7467572a22a20ba3d10abc35bd858b764`.

Hold MIX, SETTINGS or MAC and press WIN or FIL to
select Deck 1 or 2 in the corresponding view. MIX alone preserves focus.
Shift+WIN/FIL is inactive in combined performance and Shift+MIX retains the
guide. TOP2 and its touch strip now request a temporary 160 ms pitch bend.
Shift halves the step and disables acceleration. Shift+ENV still changes RPM.
See [CONTROLS.md](CONTROLS.md) for scope and menu behavior.

Validation passed with 902 host tests using prepared artwork and the native
ARM64 engine fixture. On the physical GR-2, 166 isolated scripted tests and
the synthetic engine fixture passed, including both bend directions and
return to nominal speed. The 22 guide tests passed again after text edits.
The installed app passed deck selection, guide, RPM and normal, fine and
touch bend checks with zero xruns. See [VALIDATION.md](VALIDATION.md).
Hands-on panel, touch and listening checks
remain pending, including fine bend feel and beat alignment.

Earlier deployment entries below are historical.

## Frame pacing, BPM and file loading — 2026-12-21

**Implemented and partially validated.** The previous GR-2 release was
`4afbab6be5388f4ded59ff780a344f9e9829de7e47973f91fc973774f4391eeb`.
Both decks retain PHONO III. The renderer batches moving record geometry,
reuses stable fader artwork and computes frame summaries in the state writer.
The session gives playback priority over BPM, yields speculative file work
during touch and shares one prefetch slot across decks. The fader path
updates shared pickup and gain without rebuilding camera state.

899 automated tests passed. Physical protocol runs averaged 58.15 rolling
FPS during cache fill, 58.91–59.68 during playback and 59.60 scratching one
record. No audio xruns were reported. Simultaneous high-rate scratching
remains below target at 49.96 rolling FPS with 31 of 1,014 intervals over
33⅓ ms. Next, profile input dispatch and dual-record drawing during concurrent
gestures with the model paused. Manual feel, sustained 60 FPS and absence of
all BPM-related interference remain unverified. See the
[frame and audio measurements](VALIDATION.md#frame-pacing-and-playback-priority-on-the-gr-2).

## PHONO III — 2026-12-21

**Installed and protocol-tested on the physical GR-2. Listening acceptance pending.** The new
per-deck choice extends PHONO II with damped arm and tip response and soft
overload. Defaults and hand tracking are unchanged. See [model and synthetic
results](PHONO_RESEARCH.md#experimental-phono-iii). Six native suites passed
(accurate, phono, phono_phase, pickup_transition, source_transition and
scratch_quality) along with 126 Python control, shortcut, guide, settings
and hand-follow tests. Runtime source **fd61081** is installed as release
`7b49bb2813f98ef357a0e3e19c9928fe51adfba2239da1581364a051bab1c45b`.
Both decks retain PHONO III on reopen. Simultaneous baby and fast scratches
produced nonzero output on an audible passage with no reported xruns or clips.
See [physical measurements](VALIDATION.md#phono-iii-on-the-gr-2). Manual
touch feel and matched listening against vinyl remain open.

## Restore scheme vinyl colors — 2026-12-21

**Installed and protocol-validated on the physical GR-2; owner visual acceptance
remains separate.** The owner
clarifies that the requested TECHNO reuse concerns groove structure/texture,
not black color. The all-black interpretation below was incorrect. Restore
all original scheme/side palette assignments and the ALWAYS BLACK VINYL
override while retaining the shared grooves, independent untinted reflection,
labels, controls, geometry and startup improvements. A single additional 3 MiB
neutral groove atlas serves every colored pressing. It is generated in the
builder from the same label-free TECHNO diffuse field; no per-theme preparation
or additional rendering passes return. Settings/marker previews honor color and
black override with a stable preview light phase. TECHNO and screensaver assets
remain exact. Owner visual acceptance remains separate from implementation.

Native Debian 12 ARM64 checks pass **888 Python tests**, **89 exact startup
texture uploads / 1,448 draw cases**, native session/application and menu-cache
checks, and **456 color/black/full-assembly cases on each software and GLES
renderer**. Original black grooves, TECHNO and screensaver assets are byte-exact.
Application libraries rebuild byte-identically; their C sources and dependencies
are unchanged from the fully validated preceding build. No DSP or input mapping
changes. The extra neutral texture is 3 MiB; net texture savings against the
old 64 MiB material atlas remain **42 MiB**. See [validation](VALIDATION.md).

Runtime source **d109a3e** is installed as verified **510-member** release
`d0e7eaf6b5422ca4c694ca7257b6181d3b44a4471036860164b2c0c7b6cb4629`.
Physical protocol/capture checks cover EMBER, ARCTIC, RISOGRAPH, ORBITAL, SUGAR,
SILVER, TECHNO and 8BIT. The 8BIT color → black → color sequence works in both
performance and Settings/marker previews; Files and Guide open/return. Inspected
EMBER amber/ruby and 8BIT red/blue/black captures. No added reported output or
analog-capture xruns/recoveries during the pass; USB streaming is inactive.
No new manual physical-control, touch-alignment or listening acceptance is implied.

First normal startup is **4.539 s**; three warm reopenings in the saved SILVER
paired view take **4.642 / 4.703 / 4.616 s**, median **4.642 s**. Median launcher
selection to fresh status is **5.703 s**. Faster startup is retained; this saved
view/workload differs from the earlier TECHNO single-view timing, so do not
attribute the small difference to color texture overhead.

Installation preserves **16 protected data files** and launcher metadata.
Tests restore the original preference bytes after a controlled close and reopen
with the original SILVER paired view/focus, black override OFF and motor intent.
Current/preceding manifests verify **1,019 files**; task artifacts are removed.
Runtime install/reinstall/repack, license and source-only audits pass.

## Shared TECHNO vinyl and faster startup — 2026-12-21

**Historical deployment: its unintended removal of colored vinyl is corrected
by the newer entry above.** Every scheme used TECHNO's circular groove annulus and
independent slow reflection. Original per-deck labels, chassis, controls,
registered lamps, sizes and touch geometry remain. TECHNO's complete records
and the original screensaver assets are byte-identical to the previous verified
build. A separate label-free shared texture prevents ghost paper.

Runtime source **e2a6eb5** is installed as verified **509-member** release
`e790e8e92a7a8a81724fa9e43f452cf7d808348032a19eafc87c0b2718b21e48`.
Normal startup replaces the 64 MiB material atlas with a cached 16 MiB neutral
support mat/rim and a 3 MiB shared groove texture, and skips 72 lighting variants
in each legacy rendering library, curvature loading and unused surface setup.
All schemes' panels and labels preload before audio, avoiding first-use scheme
loading. PERFORMANCE/FULL and the black-vinyl override retain saved values and
now show the same surface; current help/README/control reference explain this.

Three ordinary warm launches per build, using the saved setup:

| Physical startup measurement | Previous | Shared vinyl |
| --- | ---: | ---: |
| Median app-reported ready time | 9.761 s | 4.528 s |
| Ready-time range | 9.689–9.776 s | 4.495–4.573 s |
| Median launcher selection to fresh ready status | 11.295 s | 5.590 s |

Ready time is **5.232 s / 53.6% lower**. These are warm reopenings, not cold
power-on results; file decoding/analysis can continue after the first ready
scene. A separate settled saved FULL/TECHNO single-view sample reports median
**59.45 FPS**, p95 **17.743 ms**, p99 **24.514 ms**, maximum **31.402 ms**, with
zero added output/analog xruns or recoveries. It does not show a causal FPS gain
or universal 60 Hz. USB streaming is inactive.

All **19 schemes** render in paired view on the instrument. Inspected captures for
TECHNO, SILVER, NOIR, SUGAR and 8BIT plus SILVER's Settings previews; existing
labels, cases, controls and lamp/strobe styles remain. Settings, Files and Guide
return correctly. Five precisely injected contacts retain four held contacts
after one release, and cancel independently. These are protocol/capture checks,
not new manually operated touch/control or listening acceptance. The mixed
switch/capture pass has no added output/analog xruns or recoveries; its frame
windows include screenshot/transition overhead and are not a settled benchmark.

Native Debian 12 ARM64 checks pass **886 Python tests**, all required native,
decoder/file/session/application gates, **88 exact startup uploads / 1,448 draw
cases**, **60 monitor pixel cases**, **218 legacy CPU/GPU comparisons**, and
**456 current shared-surface/assembly cases on each software and GLES renderer**.
Software quads subdivide at high zoom; shared Settings previews retain a stable
light phase for exact menu caching. Application libraries rebuild byte-identically
from committed source. Pinned decoder/model dependencies are verified reuse.
Runtime install/reinstall/repack, license and source-only audits pass.

Installation preserves **16 protected data files** and launcher metadata.
Tests restore the original preference bytes through a controlled closed-app
boundary, then reopen with original scheme, camera/view/focus and motor intent.
Current/preceding manifests verify **1,019 files**; task artifacts are removed.
No user recordings or stock OS files are changed. See the latest detailed
[validation entry](VALIDATION.md). Further load-time work should profile the
remaining panel/cache initialization rather than restore retired vinyl setup.

## Quick dialog slides — 2026-12-20

**Installed and protocol-validated on the physical GR-2; owner visual acceptance
remains open.** The owner rejected the slower bounce. Settings, Files and Guide
now slide in over **200 ms** and out over **180 ms**, using monotone quintic
easing with gentle starts/stops and **no bounce or overshoot**. Black fades
follow the same timings. Preserve the right/top/left directions, contact guards
and fader-layout fix. Current README, control reference and in-app guide agree.

Runtime source **2390948** is installed as verified **510-member** release
`91b7877b159d2ad6e25eb076edb45ba6d3f6dece9c2dd74aa3552e06cdd056f5`.
All **879 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. All **19** focused menu tests pass on
host/native, with the readout regression also exercised on native GLES. Dense
samples enforce bounded monotone travel and the shorter deadline. Native app
libraries rebuild byte-identically; unchanged source-built dependencies/artwork
are verified reuse. Runtime install/reinstall/repack, license and source-only
audits pass.

Inspected **24 physical entry/exit captures** across all three panels; six
exposed fader regions retain baseline geometry after fitting the fade, within
one 8-bit channel level. Reversals, handoffs, five precisely scheduled injected
contacts at **130.08–130.79 ms**, fresh touch after landing, **30** further
uncaptured transitions and normal reopening pass. No added output/analog xruns
or recoveries; USB streaming was inactive. Reported median **55.54 FPS**, median
p95 **26.551 ms**, p99 **36.679 ms** and largest reported frame **48.222 ms** are
scoped observations, not proof of universal 60 Hz or owner feel.

Installation preserves **16** protected data files and launcher metadata; saved
files/cameras/layout/focus restore. Panel actions explicitly restore the original
playing states after reopening. Current/previous manifests verify **1,020 files**
and task artifacts are removed. Transition target storage remains **7,372,800
bytes**, excluding driver overhead. Earlier bounce timings are superseded.

## Softer dialog bounce — 2026-12-20

**Superseded: the owner rejected this bounce as too slow and requested quick
slides without bounce.** Settings, Files and Guide now start gently, make one restrained
2.832% overshoot at 75% of their 400 ms entrance, then settle with zero endpoint
velocity and acceleration. Closing uses a monotone 240 ms glide. The black fade
uses monotone quintic easing at matching durations. This supersedes the earlier
320/200 ms back-ease/smoothstep timings. Keep all directions, handoffs, independent
contact guards, the fixed fader layout and existing transition targets.

Runtime source **b4dc2ca** is installed as verified **510-member** release
`e67a40c493e2b716469c4c6b007b846c65114ef2bdc8e6cd3959f7eca6e59688`.
All **879 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. The **19** focused menu tests include
endpoint speed/acceleration, exactly one bounded bounce, exact landing, monotone
fade/exit, composition and mid-frame dialog input; the readout regression also
passes on native GLES. Native app libraries rebuild byte-identically; unchanged
source-built dependencies/artwork are verified reuse. Runtime install/reinstall/
repack, license and source-only audits pass.

Inspected **24 physical entry/exit captures** across all three panels. Six exposed
fader regions retain baseline geometry after fitting the black fade (at most one
8-bit channel level residual). Reversals, handoffs, five precisely scheduled
injected contacts at **330.12–330.48 ms**, fresh touch after landing, **30** further
uncaptured transitions and normal reopening pass. An initial unscheduled late-
touch fixture failed without measured event ages; the precise rerun passes
without application changes. These are protocol/sample-frame checks, not owner
feel or proof about every display refresh.

| Scoped physical counter pass, same saved setup and switch schedule | Previous | Softer bounce |
| --- | ---: | ---: |
| Median reported FPS | 55.09 | 54.91 |
| Median reported p95 frame time | 27.088 ms | 27.328 ms |
| Median reported p99 frame time | 34.313 ms | 34.366 ms |
| Largest reported frame | 51.963 ms | 61.508 ms |
| Added output/analog xruns or recoveries | 0 | 0 |

These overlapping windows do not show a frame-rate gain or universally locked
60 Hz. The change improves the motion curve; owner satisfaction remains open.
USB streaming was inactive. Installation preserves **16** protected data files
and launcher metadata; saved files/cameras/layout/focus restore, and supported
panel actions explicitly restore transport after reopening. Current/previous
release manifests verify **1,020 files**; task artifacts are removed.

## Dialog/fader frame consistency — 2026-12-20

**Installed and protocol-validated on the physical GR-2; owner visual acceptance
remains open.** Opening a dialog during a direct DJ frame could change its
fader to dialog coordinates halfway through painting. Latch that frame's
controller under the existing input lock, then render outside the lock. Panel
snapshots/motion, fades, deck zoom, audio and render-target allocation stay as
before. The deterministic SDL regression injects Settings, Files and Guide
changes between frame selection and lower-bar painting: all three subcases fail
before the fix and pass after. Settings/Files retain exact readout pixels; Guide
retains the frame's Help state while the next frame receives the input.

Runtime source **686553f** is installed as verified **510-member** release
`0cd87663a926a62a4a198e70794b0761f932c93893199962ac510f9c0be7eca4`.
All **878 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. Native libraries rebuild byte-identically;
unchanged source-built dependencies/artwork are verified reuse. Runtime install/
reinstall/repack and source-only/license audits pass. The initial unprepared host
run lacked generated artwork; the complete native suite passes with those inputs.

On the physical instrument, inspected **24** entry/exit captures across all three
panels; six exposed fader regions match their stationary baseline after fitting
the black fade, with at most **one 8-bit channel level** of rounding difference.
Exclude the guide's held-Shift hint and covered pixels from that comparison.
Rapid reversals, handoffs, **30** further uncaptured transitions and normal
reopening pass. No added output/analog xruns or recoveries; no USB stream was
active in this pass. Reported median **54.49 FPS**, median p95 **27.674 ms**, p99
**37.279 ms**, largest reported frame **54.627 ms** are scoped observations, not
universal 60 Hz or owner motion/listening acceptance. Keep the existing
**7,372,800-byte** transition targets. Installation preserves **16** protected
data files and launcher metadata; saved files/cameras/layout/focus restore.
Transport is explicitly restored with supported panel actions after reopening.

## Guide motion and DJ background fades — 2026-12-20

**Installed and protocol-validated on the physical GR-2; owner motion/gesture
acceptance remains open.** The guide enters from the left with the shared
320 ms bounce and exits back left over 200 ms. All three panels fade the DJ view
to black on entry and reveal it on final close, while panel contents retain
normal brightness. Panel handoffs stay dark; rapid reversals retain brightness
and position. Fully black backgrounds skip deck drawing. The guide remains the
performance Help overlay, preserving its inspection/LIVE CONTROLS rules.

Runtime source **0d83898** is installed as verified **510-member** release
`5d5965c3d95e51858a66888a88a1636424e787e9e5d1ef9b24c764a7032e54db`.
All **877 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. The stronger brightness assertion from
test-only revision **054dc42** also passes its 17-case native panel suite;
74 focused checks pass. Native libraries rebuild byte-identically; unchanged
source-built dependencies/artwork are verified reuse. Runtime install/reinstall/
repack, license and source-only export audits pass.

Three startup targets use **7,372,800 bytes**, excluding driver overhead. Unchanged
moving-guide contents reuse a keyed texture; visible control/context, modifier,
live mode, selection, theme and exact fader changes invalidate it. Settled
performance/menu/guide drawing remains direct. Existing independent contact
guards, input-loss handling and immediate renderer fallback remain.

Seventeen native frames show entry/bounce/settled/exit for all three panels and
dark handoffs. Sampled uncovered DJ readouts darken; a 256x4 exposed handoff gap
is exactly black. Physical protocol checks pass all three panels, reversal,
five injected contact guards, guide inspection/transport isolation and reopening.
A separate **32-guide-switch** pass gives **245 texture hits / 33 paints**, median
**52.72 FPS**, median p95 **33.15 ms**, median p99 **41.67 ms** and largest reported
frame **58.25 ms**, with zero added reported output/analog xruns or recoveries.
These overlapping windows do not establish locked 60 Hz or owner feel.

All **16 protected data files**, camera/view context and launcher customization
are preserved. Original Deck 1 stopped/Deck 2 playing states are explicitly
restored after restarts. Current/preceding releases verify **1,020 files** and
task artifacts are removed. See [validation](VALIDATION.md#guide-motion-and-dj-background-fades--2026-12-20).

## Settings and file-browser motion — 2026-12-20

**Installed and protocol-validated on the physical GR-2; owner motion/gesture
acceptance remains open.** Settings bounces in from the right over 320 ms and
slides out right over 200 ms. The file browser bounces down from the top and
slides out upward with the same timings. Independent positions retain rapid
reversal and menu-to-menu navigation. Focus/page changes do not replay entry.

Two startup-allocated targets use **4,915,200 bytes**, excluding driver overhead.
Moving panels overlay live decks. Settled performance and menu drawing retain
their previous paths, including uncached Settings pages; software RGB comparisons
cover 16 actual Settings/browser cases. Outgoing menu/browser snapshots are
detached under the existing state lock; SDL drawing stays outside that lock.
New touches during motion remain blocked until their own release/cancel;
existing captured releases finish and physical navigation remains active.
Input loss clears guards, and missing/failing targets use immediate menus.

Runtime source **78b820d** is installed as verified **510-member** release
`34afe9abe0a7822bf7363ab568f03750ee15ff8217a5489fe962e539f7934c70`.
All **870 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. Native libraries rebuild byte-identically;
unchanged source-built dependencies/artwork are verified reuse. Runtime install/
reinstall/repack and source-only export audits pass; source licensing includes
the new animation module.

Eight native captures show entry, bounce, settled and exit poses for both menus.
Physical protocol checks pass rapid reversal, Settings/browser round trips,
five injected contact guards and **32 open/close state changes**, with zero added
reported output/analog xruns or recoveries. Twelve overlapping timing reports
measure median **52.74 FPS**, median p95 **29.53 ms**, median p99 **36.48 ms** and
largest reported frame **55.57 ms** in the current FULL workload. This does not
establish locked 60 Hz, manual touch feel or listening quality. Installation
preserves all **16 protected data files**, camera/view context and launcher
customization. Normal reopening passes, with original play states explicitly
restored through panel controls. Current/preceding releases verify **1,019 files**;
task artifacts are removed. See [validation](VALIDATION.md#settings-and-file-browser-motion--2026-12-20).

## Single/two-deck zoom transitions — 2026-12-20

**Installed and protocol-validated on the physical GR-2; owner visual/gesture
acceptance remains open.** MIX eases from a single deck to both tables; WIN/FIL
ease back into the chosen saved single camera over 240 ms. Independent two-deck
cameras, the settled centre split and saved single-camera zoom/pan are retained.
Projected centres, zoom and clipping boundaries animate together, and touch uses
the same transient geometry. Rapid retargeting starts from the visible pose;
repeated navigation and focus-only changes retain the transition. Settings/Help
cancel it. Audio DSP and artwork are unchanged.

Runtime source **bfffb86** is installed as verified **509-member** release
`fdaf7abfe685e0953f453cebcf0943a32e1cce7df5c3cf55b0428edbaf851c84`.
All **857 Python tests**, required native/file/session/application gates, startup,
monitor and CPU/GPU pixel checks pass. The three native libraries rebuild
byte-identically; unchanged source-built dependencies/artwork are verified reuse.
Installer preservation, deterministic repacking and source-only export audits
pass. The earlier incomplete artwork-cache failures are superseded by this
complete native run.

Physical protocol checks cover both zoom directions and 32 repeated switches;
native captures show intermediate and settled poses. The timing pass reports
median **56.83 FPS**, median p95 **24.87 ms**, median p99 **29.17 ms**, largest
reported frame **53.60 ms**, and zero added output/analog xruns or recoveries.
These are overlapping windows during mixed view switching, not a universal
60 Hz result or a matched before/after comparison. All **16 protected data files**
are unchanged at installation; cameras, original combined view/Deck 2 focus,
launcher customization and normal reopening are verified. Play states are not
persisted by the existing app: startup uses Deck 1 playing/Deck 2 stopped.
The original Deck 1 stopped/Deck 2 playing states were explicitly restored using
normal controls after each restart, rather than claimed as automatic restoration.
Current/preceding releases remain intact and task files are removed.

Manual held-touch/gesture feel, appearance acceptance and broader pacing remain
open. See [validation](VALIDATION.md#singletwo-deck-zoom-transitions--2026-12-20).

## Smooth support platter and circular TECHNO grooves — 2026-12-20

**Implemented, source-validated and installed; owner appearance acceptance open.** The eight
illustrated/pixel schemes now sample the existing 2048px common support mat and
metal platter instead of their 352px tiles (including the 128px stepped-circle
material). Their conservative base mesh and opaque-interior coverage remain;
original themes and TECHNO already use that high-resolution base. Chassis,
strobe style, record geometry, calibration, touch and audio DSP are unchanged.
No additional platter texture or draw pass is introduced.

TECHNO uses a separate builder-prepared 512px record atlas. Groove colour follows
distance from the spindle, with quiet band-limited concentric microgrooves;
the source photograph's oval/off-centre ring paths are removed. Each design's
26,252 core pixels, covering paper/spindle, remain byte-identical. All 12,278
checked annular squared-radius groups have zero within-radius RGB differences.
The original screensaver sprites/reflection are byte-identical. Both qualities
and Settings previews use the circular material and independent reflection.
The new startup-only texture costs 3,145,728 bytes; no per-frame asset work.

Workstation/native Debian 12 ARM64 Python validation passes **852 tests**. The
required native/decoder/file/session/application gates, 86 exact startup uploads
/ 1,448 draw cases, 60 monitor pixel cases and 218 CPU/GPU pixel comparisons pass.
The 432 platter cases explicitly check high-resolution UVs and preserved base
geometry; 4,752 scalar/indexed curvature cases retain exact vertex bytes. The
platter check also passes workstation ASan/UBSan without findings. The old
scalar reference's small-platter UV expectation was updated for this deliberate
support-surface change; its independent light/curvature checks remain exact.

Runtime source **4c101c0** is installed as the verified **509-member** release
`03a8ca0a3579fe794d3a72aadcd5278bf56a12f1c98cd577d44208669cccbbd3`.
All three native application libraries rebuild byte-identically from committed
source; the new saver/TECHNO assets regenerate exactly. Seven unchanged model/
decoder source inputs and retained theme/startup assets are verified reuse,
not a clean dependency rebuild. Package verification, byte-identical repacking,
synthetic saved-data reinstall checks, licensing and source-only export pass.

Physical installation/reinstallation preserves all **16 protected data files**
byte-for-byte at the closed-app boundary and retains launcher customization.
Normal entry restores TECHNO/FULL, Deck 1 focus/view, Deck 1 playing and Deck 2
stopped. An initial assertion sampled transport before deferred FILE restoration
finished; that incomplete checkpoint is excluded. The repeat explicitly waits
for loaded files and restored transport. The native screen capture shows the
corrected concentric grooves; original owner-set camera/zoom remain in use.

After observing idle cache workers, twelve one-second reports measure median
**59.94 FPS**, median p95 **17.07 ms**, median p99 **17.42 ms**, largest reported
frame **18.66 ms**, and median mean draw **6.57 ms**. The wait/sample interval
adds zero reported output/analog xruns or recoveries. These are overlapping
240-frame windows in the normal owner workload, not a fixed-input before/after
comparison, listening result or universal pacing bound. Both decks remain FILE;
Deck 2 is stopped and the fader is at its Deck 2 end in the capture. A temporary
8BIT capture is skipped to preserve the owner's active context; its source/
geometry/CPU/GPU cases pass, but no new physical 8BIT capture is claimed.

Current/preceding installed files and final task cleanup are recorded in
[validation](VALIDATION.md#smooth-support-surfaces-and-circular-techno-grooves--2026-12-20).
Further work is specific owner appearance feedback and broader workload/gesture
acceptance; the scratch timing priorities remain open and unchanged.

## Stable scrolling monitor waveforms — 2026-12-20

**Installed and physically validated; owner visual acceptance remains open.**
Source `b9a74d1` is installed as the verified 508-member release
`c0a42c86d9704563da0b343d0d8f16c308bbf37713490cfd43f6ca7ff128f636`.
All 16 protected data files are preserved byte-for-byte at the installation
boundary, along with launcher customization. Normal launcher entry, PLAY/LED,
Settings/browser round trips, exit and reopening pass. Current and preceding
release manifests verify 1,016 files. ARCADE/FULL, VERTICAL LEFT, single Deck 1
view/focus, Deck 1 playing and Deck 2 stopped are retained, including both decks'
monitor gain/window settings. Task artifacts are removed.

The fix replaces moving screen buckets with source-aligned peak groups,
retaining both channels' transients and int16 clipping. Cached source amplitudes
move with fractional pixel coverage instead of being regrouped every frame.
Gain/zoom remain immediate; both orientations and all layouts retain markers
and read-only input behavior. Storage is bounded at about 1.2 MB per deck.
Audio DSP, mappings, camera and vinyl artwork remain unchanged; legacy waveform
APIs remain available. Live partial bins still update as new samples arrive.

All 850 Python tests pass on the workstation and native Debian 12 ARM64, along
with required native/decoded/session workflow gates. 704 exact native peak
cases plus cache/coverage/epoch checks pass, including ASan/UBSan and analytical
fractional-boundary coverage. Sixty software GLES and sixty physical GR-2
synthetic scrolling comparisons show zero shifted-pixel differences for the
new path; the old path changes 12,400 pixels by more than one level in the same
checks. Exact startup graphics and 218 retained vinyl GLES cases pass; native
libraries rebuild identically and packaging/source export audits pass.

Four unchanged-workload ARCADE/FULL vertical-monitor phases add zero reported
xruns/recoveries. Extraction falls from roughly 1.8 ms to **0.36–0.38 ms**;
settled playback remains near **59.9 FPS**. The first twenty normal-entry reports
include cache filling: **58.01 FPS**, maximum **89.99 ms**, zero added reported
xruns/recoveries. These finite samples do not establish universally locked 60 Hz,
owner visual/listening acceptance or elimination of frame tails. Startup decode/
encode and isolated frame-tail work remain open; the owner can now review
scrolling appearance on the installed build.

See [detailed evidence](VALIDATION.md#stable-source-aligned-monitor-waveforms--2026-12-20).

## Cache, frame tails and resident GPU vinyl — 2026-12-20

**Historical resident-GPU deployment; superseded by the monitor update above.**
Runtime source `1e5be8b` is installed as the verified 508-member release
`438a9cc67855563be425251893d9319327bab7647576ccd27e8950a258bf8304`.
The installer preserves all 16 protected files byte-for-byte at the installation
boundary and retains launcher customization. Normal launcher startup, PLAY/LED,
Settings/browser round trips, exit and reopening pass. Current and preceding
release manifests verify 1,012 files. Saved PAPER/FULL, single Deck 2 view/focus,
Deck 1 playing and Deck 2 stopped are retained. Task artifacts are removed.

File windows avoid two payload copies and use bounded 8,192-frame Python/native
publication with unchanged 512-frame native locks, per-cell epoch checks and
reverse prepend ordering. A four-second window needs 24 crossings instead of
375. Worker publication is faster in the sequential comparison, but total
display readiness remains similar (9.22 / 9.30 seconds) and startup FPS still
dips during decode/encode. No total startup-time improvement is established.

Slow-frame context is bounded to 32 events and published asynchronously every
five seconds. Cooperative JSON serialization and shared report snapshots reduce
reporting contention. The resident GLES2 shader keeps retained mesh/normal
fields on the GPU with uniform camera/rotation updates and a six-entry cache.
Saved pressings prewarm before audio starts; CPU compatibility fallback remains.
TECHNO retains its photographic path. No mappings, touch geometry, audio DSP or
source artwork are redesigned; existing CPU caches remain for fallback.

The 849-test Python suites pass on the workstation and native Debian 12 ARM64.
All required native/decoded/file/session gates, cache sanitizer checks, exact
startup regeneration and reproducible packaging/reinstallation pass. Offscreen
GLES comparisons pass 218 cases for each curvature/default-flat variant. On the
physical GR-2, 34 CPU/GPU window/texture comparisons differ by at most one colour
level. Application libraries rebuild identically from committed source; model/
decoder dependencies and prepared assets are verified incremental reuse.

Settled combined FULL comparisons improve PAPER **56.88 → 58.44 FPS** and
ORBITAL **58.26 → 58.72 FPS**; ORBITAL main CPU decreases **86.20% → 77.18%**
of one core. All four phases add zero reported xruns/recoveries and no GPU
mesh/normal uploads. Results remain workload-dependent: an ORBITAL GPU window
still reaches **50.52 ms**. The first normal-entry cache-filling sample measures
**49.13 FPS**, maximum **121.25 ms**. The settled installed saved scene measures
**59.31 FPS**, p95 **18.22 ms**, p99 **23.93 ms**, maximum **32.05 ms**, zero
added reported xruns/recoveries and zero mesh/normal uploads. This does not
establish continuously locked 60 Hz or owner appearance/listening acceptance.
Next performance work is startup decode/encode scheduling and remaining isolated
long-frame causes, using the bounded trace to distinguish active work from idle.

See [detailed evidence](VALIDATION.md#cache-batching-slow-frame-tracing-and-resident-gpu-vinyl--2026-12-20).

## Indexed surfaces, mono peaks and bounded polling — 2026-12-20

**Historical indexed deployment; superseded by the resident GPU release above.**
Runtime source `cc03eb6` is installed as the verified 504-member release
`2487dc5840e774ab19da5b772227889dd11b042c324df69263fd54e09a3e15b4`.
The installer preserves all 16 protected data files byte-for-byte at the
installation boundary and preserves launcher customization. Normal launcher
startup, transport LEDs, Settings/browser round trips and close/reopen pass.
The current and preceding release verify completely (1,007 members).
Settled normal PAPER/PERFORMANCE combined playback measures **58.96 FPS**,
reported p95 **19.25 ms**, maximum **36.89 ms**, with zero added reported
xruns/recoveries. The earlier post-startup sample is slower: **45.07 FPS** and
maximum **173.40 ms**. Startup/cache work and isolated long frames remain open;
this update does not establish continuously locked 60 Hz. Saved transport/view/
focus are retained at reopening and completed diagnostic artifacts are removed.
The active pressing renderer now reports preparation/submission time. Rolling
240-frame telemetry adds p99, counts above 20 / 33⅓ ms and per-stage
distributions, including polling and status construction/writer submission.
Shared-corner indexed rendering preserves all expanded triangle attributes;
mono extraction preserves exact four-pixel monitor rectangles and both-channel
transients. No artwork, calibration, mapping or audio DSP is redesigned.

A separate source profile identified redundant status decoration and empty
record-contact projections. Display frames share one PCM-status/routes read;
panel LEDs retain fresh native transport/cue reads without repeated PCM
queries. Empty record-contact refreshes skip projection while still checking
held nudge/rim/pitch controls. Expanded graphics APIs remain available.

All **844 Python tests** pass on the workstation and native Debian 12 ARM64.
All required native/decoded workflow gates pass; final binding/gesture gates,
432 indexed material cases and 4,752 indexed/scalar curvature cases pass.
The build recompiles application libraries from source and verifies reuse of
unchanged source-built decoder/model dependencies and prepared assets; it is
an incremental build, not a clean dependency rebuild.

Fourteen same-input render-target comparisons on the physical instrument's
GLES2 renderer produce identical expanded/indexed pixels. The initial 14-phase
physical matrix finds small preparation savings but **no consistent FPS gain**
from indexing/mono extraction alone. All phases retain both FILE motors running
and zero added reported audio xruns/recoveries. Initial matrix phase scene IDs
were not retained, so those results do not establish a controlled two-record
rendering improvement.

The follow-up explicitly selects combined view and FULL ORBITAL with both FILE
motors running. Alternating redundant/optimized polling reports **42.04 / 58.88**
then **57.36 / 58.73 FPS**. The first pair has substantial startup/workload
variation; do not claim its full gain as causal. In the later pair reported
p95 improves **21.23 → 19.78 ms**, p99 **28.58 → 25.87 ms**, mean draw
**15.99 → 15.51 ms**, and maximum **33.65 → 28.89 ms**. All four phases have
zero added reported xruns/recoveries. These are finite sequential comparisons,
not locked 60 Hz, listening or manual touch/control acceptance. Isolated long
frames remain; the largest optimized follow-up frame is 43.60 ms.

See [detailed evidence](VALIDATION.md#indexed-surfaces-mono-peaks-and-polling--2026-12-20).

## Uniform small record labels — 2026-12-20

**Installed and physically checked; owner appearance acceptance remains open.**
Source `1549568` was installed as the verified 503-file release
`b20ce7d2188a95c67f1820be954246940af888cf2688ec52a63abdb698e01b46`.
The installer preserves all 16 protected files byte-for-byte at the installation
boundary and retains launcher customization. The normal entry opens the update.
A physical before/after comparison confirms smaller DUB labels in the owner's
unchanged 12-inch combined view. Final context is DUB/FULL, selected Deck 1,
both FILE decks playing. The post-update sample measures 58.25 FPS, reported
p95 20.52 ms and maximum 29.65 ms, with zero added reported xruns/recoveries.
These short samples do not establish a causal FPS gain or locked 60 Hz.
Current and four recent retained release manifests verify (2,515 files);
older releases are untouched. Task staging, captures and diagnostics are removed.
 The owner asks
for every scheme to use the same small label as NOIR, replacing the larger
illustrated-theme labels. Performance, Settings previews and marker previews
now share one paper radius: 50 mm, capped at half the disc radius on smaller
records. Label-relative markers follow the paper edge; source artwork,
extraction measurements, camera, controls and audio DSP remain intact.

TECHNO's full photograph already matches at 12 inches. At 7/10 inches the
existing cached paper artwork overlays its smaller embedded label, retaining
the common NOIR rule without scaling the surrounding vinyl. No additional
texture/upload or normal 12-inch render pass is introduced. Its previews now
use the same 360 mm frame as other schemes.

All 838 Python tests pass on native Debian 12 ARM64. Projection checks cover
19 themes × two decks × three record sizes, with matching marker bounds,
unchanged camera state and Settings/marker preview dimensions. Every native
C/header input matches the preceding source-built runtime; native libraries
are retained unchanged. Exact startup graphics comparisons pass 86 complete uploads and 1,448 native
draw cases across cached/generated assets. The physical baseline uses the owner's DUB/FULL combined
view with both FILE decks playing: 53.30 FPS median, reported p95 25.00 ms,
maximum 67.02 ms, zero added reported xruns/recoveries. This is the current
workload's baseline, not a new universal FPS claim.

## Prior circular vinyl and frame pacing follow-up — 2026-12-20

**Installed and verified; roughly 59 FPS in the tested playback scenes, with
isolated long frames still present. Owner appearance/listening acceptance open.**
Source `05f6367` is installed as the 503-file release
`4475f9a1cf5f08cdbc3bf45cfa8dd0196889cefcc40085e77dc8b3d7847e9ee0`.
The installer preserves all 16 protected files byte-for-byte at the installation
boundary and retains launcher customization. The normal launcher entry opens
this release, with no diagnostic hooks.

The installed check runs both FILE decks through ORBITAL, INDUSTRIAL, SUGAR,
8BIT, RISOGRAPH and TECHNO in FULL. Phase median FPS ranges **59.20–59.69**
(median **59.45**), with median reported p95 **19.11 ms**. A later ORBITAL
PERFORMANCE phase measures **58.75 FPS**, p95 **19.71 ms**. Refills and workload
vary between phases; these do not establish an unconditional quality-mode
speed ordering. The largest installed-check frame is **50.84 ms**. Across the
sample intervals output advances **3,030,800 frames** and analog capture
**3,030,756**; reported xruns/recoveries remain zero. Minimum observed file
lookahead is **16.17 / 15.82 seconds**. This is finite near-60-FPS evidence,
not locked frame pacing or an audible-fidelity claim.

The saved FULL choice, colored vinyl, ORBITAL, selected Deck 2/single view,
SIMPLE opaque monitors and original Deck 1 playing / Deck 2 stopped intent are
restored. A normal combined-view capture shows both complete record surfaces.
All 503 members of the current and three retained releases verify (2,012 files),
with no extra release files. Display is physically verified on CPU 2, audio
output on CPU 3 and capture workers on CPU 1. Temporary task artifacts are removed.

The owner reports broken/incomplete records in ORBITAL, INDUSTRIAL, SUGAR,
8BIT and RISOGRAPH, unrealistic grooves and imperfect circles in FULL too.
A clean circular PVC material replaces the source-derived vinyl albedo/light
maps in both modes. Its analytical edge has no platter fragments or radial
reconstruction seams. Existing labels, chassis, controls, nominal radii,
physical calibration and audio DSP remain intact. Replacement material is not
owner-approved yet; the old approved PNGs remain comparison inputs.

PERFORMANCE again uses the complete lit reduced mesh, rather than an unshaded
quad. FULL retains its fine curved shading. TECHNO keeps the complete photo
and slow reflection in both modes. Shared-corner shading is fused before
triangle expansion; 4,752 native comparisons preserve every reference vertex
byte. The fully opaque encoder legend now uses its exact pixel cache too.

Both FILE decks running on the physical instrument, in the saved camera/view:

| Mode | Range of five phase median FPS | Median reported p95 | Largest frame |
| --- | ---: | ---: | ---: |
| FULL | 59.43–59.47 | 18.47 ms | 40.55 ms |
| PERFORMANCE | 58.74–59.94 | 17.63 ms | 53.36 ms |

These are short settled comparisons with render-only scheme/quality overrides,
not installed-release measurements or a locked-60-Hz claim. All ten phases
report zero added audio xruns/recoveries. Ten captures show complete records;
owner appearance acceptance and listening remain open. Isolated long frames
remain. Saved FULL preference is retained. A shorter Python thread-switch interval shows no repeatable benefit and is
not shipped. The normal installed-runtime result is recorded above.

Validation also exposed an inherited small-cache seek loop. An empty cache
must fill through the head before backfilling history; otherwise the next pass
resets and discards that preparation. The fix passes the new five-second-cache
regression with one window reset; the preceding implementation fails it.
The original decoded file pipeline and all remaining integration gates pass.
The native Debian 12 ARM64 unit suite passes 835 tests, with native graphics,
audio/motion/file gates, circular coverage, and eight GLES legend/header pixel
comparisons. The incremental source build recompiles application libraries and
regenerates artwork/startup caches while verifying unchanged source-built
model/decoder dependencies. It is not a clean dependency rebuild.

See the [detailed evidence](VALIDATION.md#circular-vinyl-and-frame-pacing--2026-12-20).

## Previous near-60-FPS physical deployment — 2026-12-20

**Installed and verified; finite near-60-FPS result, owner acceptance open.**
Source `7256868` is installed as 503-file release
`d003c298d9e056f0deb9e24779190dd96ca101306e164f2e7b9ae9aa55838296`.
Installation preserves all 16 protected files byte-for-byte and retains launcher
metadata. Normal launcher startup is verified. Subsequent intentional rendering
choices are saved: PERFORMANCE, SIMPLE monitors and opaque overlays. ORBITAL,
the saved camera, Deck 2's view/focus and original transport intent are retained.

A 214.17-second installed check runs both FILE decks through ORBITAL → TECHNO →
ORBITAL, with one measured minute per scene after short transition settling.
Median reported FPS is **59.70** overall (sample range **58.55–60.00**), with
median reported p95 **17.64 ms** and maximum **37.46 ms**. Phase medians are
59.94 / 59.70 / 59.45 FPS. Main output advances **10,294,456 frames** and analog
capture **10,294,468**, with **zero added reported xruns/recoveries**. The minimum
observed file lookahead is 15.68 / 15.91 seconds; neither deck leaves its cached
window. No automatic tempo-model request is active in these samples.

This reaches the requested approximate 60 FPS in the tested scenes; isolated
long frames remain, particularly during later refills. It does not establish a
locked 60 Hz under all workloads. Listening, scratch feel, touch acceptance,
active model inference and broader sustained-load checks remain separate.
Settings/browser protocol return and a native-frame readability check pass.
The normal app is restored to Deck 1 playing / Deck 2 stopped, selected Deck 2.
All 503 members of the new and both retained releases verify (1,509 files),
with no extra release files. Temporary task artifacts are removed.
See [detailed evidence](VALIDATION.md#installed-performance-follow-up--2026-12-20).

## Earlier flat PERFORMANCE implementation — superseded

**Implemented, source-validated and installed above; owner acceptance remains open.** The owner now puts stable
roughly 60 FPS and uninterrupted audio ahead of vinyl artwork fidelity.
Detailed stereo/grid monitors and their style selector are retired. Both
quality modes use native peak-preserving mono envelopes with fresh per-deck
windows, retaining either channel's transients and source/cue/playhead/time/BPM
feedback. Legacy style preferences canonicalize to SIMPLE; a saved style
shortcut migrates to monitor layout.

PERFORMANCE uses a flat rotating source-albedo quad plus fixed lamp reflection,
keeping sharp separate labels, controls, markers and calibrated touch geometry.
FULL retains curved shading. TECHNO keeps its complete photographic record, with
its extra slow reflection reserved for FULL. File loader/cache workers and their
decoder children use the analysis CPU on eligible hosts; opt-out/fallback remains.
Exact per-deck last-geometry caches reuse unchanged surfaces and strobes;
outline caching retains every projected point. A separate bounded header cache
avoids repainting unchanged top parameter text. Audio/DSP sources are unchanged.

A moving-playhead prefetch starvation bug is also fixed. While the cache is
partially filled, tiny forward target changes no longer repeatedly outrank
missing history. Cache capacity and published samples stay unchanged; the
existing full-cache margin takes over once filling completes. A native regression
uses at most five preparation jobs with the fix; the preceding implementation uses 402
in its negative-control run and fails the bound. The installed physical result is recorded above; earlier renderer-only numbers
precede this fix.

Historical renderer-only comparisons, corrected test invocations and the
moving-playhead negative control are retained in VALIDATION.md. Use the current
installed result above for the final candidate; earlier prototype observations
are not interchangeable with it.

## Previous physical deployment — 2026-12-20

**Installed and verified; frame-drop acceptance remains open.** Source `9846e00`
is deployed as 503-file release
`f6e8e35fe0ffb40937acf977605793d6525daf3789165cbe51c2f5bbe6a96cfd`.
All members verify, all 16 protected files retain their installation-boundary
hashes, preferences are byte-preserved and launcher metadata is preserved.
Reopening restores ORBITAL/FULL, Deck 2's view/focus and the latest transport
intent (Deck 1 playing, Deck 2 stopped). The preceding release remains intact.

Five within-session comparison pairs across ORBITAL, SUGAR, 8BIT and TECHNO
show lower median 95th-percentile frame times and typically 8–10% higher FPS.
One early ORBITAL pair improves more amid substantial baseline variation;
worst-frame maxima do not improve in every pair. These are finite sequential
observations, not identical-phase playback or a controlled dual-motor test.
Both FILE decks are loaded; per-row transport states were not retained.
See [physical evidence](VALIDATION.md#frame-pacing-physical-comparison-and-deployment--2026-12-20).

The requested separate-core investigation confirms graphics/UI already pinned
to CPU 2, output to CPU 3, capture to CPU 1 and analysis to CPU 0. The main thread
uses about 83–85% of CPU 2 in the sampled workload. Excluding eleven other app
threads from CPU 2 changes repeated FPS by less than 1%, with inconsistent tail
timing; original affinities are restored and no CPU-policy change is shipped.
Parallel frame preparation or a separate renderer process remains a proposed
architecture experiment, not an implemented or validated 60 Hz solution.

A 61.87-second installed-runtime check retains that transport state and advances
2,960,128 output frames with zero added reported xruns/recoveries. Median FPS is
48.41, median reported p95 is 25.93 ms and the largest reported frame is 46.83 ms.
Settings/browser protocol navigation and native-frame inspection pass. Final
hashing verifies all 503 members of both releases; task artifacts are removed
and the normal updated application remains running. The owner's frame-drop
complaint remains open; image quality and sampling cadence have not been
reduced to obtain the measured gains. Actual panel/touch, listening and broader
timing/owner acceptance remain distinct from these finite protocol checks.

## Frame-pacing source work — 2026-12-20

**Implemented, source-validated and deployed above.**
The owner still finds frame drops objectionable at the saved settings and with
some schemes. This task preserves artwork, mesh detail, waveform sampling,
audio and physical-control behavior. It does not declare smooth 60 Hz accepted.

- Cache the stable encoder legend before applying live opacity; invalidation
  follows displayed rows, palette/bank/type and panel position. One additional
  bounded 2,457,600-byte startup target replaces repeated panel repaints.
- Copy only disjoint monitor lanes and enabled lower bars from their opacity
  target. At the observed VERTICAL LEFT layout with both bars, this samples
  131,200 pixels instead of 614,400 (78.6% fewer). Frame-latched layout flags
  keep painting and copying aligned through input changes.
- Reduce source-waveform columns in stereo together, with ARM64 NEON and a
  portable scalar path. Preserve every original sample/column interval,
  interpolation, source locking and output quantization. No DSP is changed.

All 822 unit checks pass on the workstation and native ARM64 builder. The final
layout latch additionally passes the nine opacity checks and native decoded
two-deck application workflow. Exact offscreen GLES2 checks pass for shared UI,
legend caching and 288 readout cases. Native waveform/graphics/engine/session
and startup-cache checks pass. See [detailed evidence](VALIDATION.md#frame-pacing-source-changes--2026-12-20).

Physical within-session comparisons use the saved FULL, DETAILED, VERTICAL
LEFT, 44.49% opacity camera with both FILE decks loaded. Their finite results
are recorded above and leave frame spikes; the complaint remains awaiting
acceptance. Scheduling and interpreter-call experiments are excluded because
they did not establish a repeatable gain. The preceding immutable release below
is retained as the comparison baseline.

## Previous physical deployment — historical, 2026-12-19

**Installed and finitely validated on the physical GR-2; broader owner acceptance
remains open.** Source commit `d185b43` is deployed as verified 503-file release
`6b452af177d69dd85875b557d55f057b09685f26ff123b75f2e3d602fdc7d655`,
superseding `f7f5386a…` while retaining the preceding immutable release.

- Source/export/package and reinstallation audits pass. Installation preserves
  preferences; all 16 protected saved/integration files retain their hashes.
  Reopening confirms the requested runtime and original view/deck/transport.
- Fourteen matched SILVER rendering cases cover combined view with all six
  monitor layouts in both qualities, plus both single views in FULL. Sampled
  FPS improves 5.7–12.0%; every before/after measurement interval has zero new
  reported audio xruns/recoveries. This is finite sequential evidence, not an
  all-schemes or guaranteed-FPS claim.
- Settings, browser and inspection-guide navigation pass through protocol input.
  Five protocol-fed contacts remain independent across both decks through
  release/cancel. A further 60-second two-deck FILE playback check passes with
  zero new reported xruns/recoveries. Physical touchscreen/panel operation,
  listening, live USB and disconnected USB cue are not established by this task.

All 503 installed members pass final manifest hashing. Completed task artifacts
are removed and the application closes cleanly. The instrument is shut down at
the owner's request after the tests pass; the subsequent SSH probe is offline.
See [detailed validation](VALIDATION.md#physical-rendering-deployment--2026-12-19).
Remaining work: owner listening/control-feel acceptance and broader sustained,
scheme/camera, touch/latency and live-input coverage. No DSP or mapping source
change is introduced by this deployment task.

## Shared rendering optimization — source-phase record, 2026-12-19

**Implemented and software-validated during the source phase.**
The owner initially made the instrument temporarily unavailable and requested
higher FPS across modes without lost functionality. That source phase accessed
no instrument and performed no installation; its baseline was `f7f5386a…`.
The subsequent authorized deployment and finite physical checks are recorded above.

- Shared GPU text/rectangle submission preserves order, clip/opacity/target
  boundaries and existing font pixels. Encoder-bank opacity copies use their
  padded panel bounds instead of sampling the unrelated canvas (96.3% fewer
  pixels in that composite). A bounded 163,800-byte buffer reduces
  repaint calls, while large solid runs and software renderers retain their
  compact paths. Geometry failures replay the existing fallback.
- Retained PERFORMANCE/FULL meshes reuse identical shared-corner calculations;
  curvature skips only previously unused PERFORMANCE corners and precomputes
  fixed emitter terms. The original profiles, vertex counts, detail and signed
  angle response remain intact; fixed native cache growth is 390,004 bytes.
- Both host and native ARM64 comparisons pass **12,960 byte-identical vertex
  cases**. Native compute speedups are 1.96×/2.27× for retained PERFORMANCE/FULL
  meshes and 2.48×/1.32× for curved PERFORMANCE/FULL surfaces. These are isolated
  compute comparisons, not GR-2 FPS measurements.
- Recording-backend counts fall 32→6 for performance readouts (monitors OFF),
  79→7 for live audio Settings and 43→1 for browser repaints. Existing cached
  menus already use one copy; these counts describe repaint construction.
  Solid idle draw counts remain unchanged. No refresh/frame sampling is reduced.
- Exact pixels pass on SDL software and offscreen OpenGL ES 2 across the tested
  menu/palette, guide, idle, clipping, opacity, capacity and fallback cases.
  All **818 final native unit checks**, 12 offscreen GLES2 rendering checks and
  the required native/workflow gates pass. Final package verification is recorded
  in [validation](VALIDATION.md#shared-rendering-optimization--2026-12-19).

Verified 503-file candidate:
`6b452af177d69dd85875b557d55f057b09685f26ff123b75f2e3d602fdc7d655`.
Packaging/reinstallation audits pass; 411 art/startup/decoder/model members are
byte-identical to the preceding installed baseline. No runtime was installed
during the source-only phase; subsequent deployment is recorded above.
The source-only export follows the standard committed-source workflow.

At source-phase completion, physical FPS/interaction/listening remained
unverified. The subsequent finite SILVER comparison above adds instrument FPS
evidence; it does not close broader configuration or owner acceptance. Audio,
controls and touch geometry retain their paths.

## Previous installed integration — historical, 2026-12-19

Installed release `f7f5386aab075d913db7e4d93216c41ea314f07e294486567d62f020e9dc0479`
supersedes `33112454…`. It includes the source-built version 4 hybrid BPM
analyzer, optional-analysis CPU placement, persistent completed FILE analysis,
and the preceding configuration and
menu/persistence source changes. The clean native Debian 12 ARM64 build passes
all **801 unit tests** and required native/workflow/graphics gates. The final
Python-only cache integration passes **805 native unit tests** and repeated
decoded-file/session workflows; native/model/artwork source hashes are unchanged. Its 502-file
bundle verifies; local packaging is byte reproducible and reinstall preserves
fixture data/custom launcher metadata. Physical installation preserves all 14
protected user files and the saved preferences during installation, then
restores owner view/transport. Detailed track/timing checks are recorded in
[VALIDATION.md](VALIDATION.md#deck-2-double-time-report-and-bpm-scheduling--2026-12-19).
Both completed physical task folders are cleaned up; installed releases,
preferences, saved recordings and the new derived cache are retained.
Broader listening, control-feel and release-acceptance gates remain open.
Historical records below retain their original pre-installation scope/status;
this current integration supersedes their older installed-build claims.

## Deck 2 double-time report and BPM scheduling — 2026-12-19

The owner reports approximately 118 BPM against an automatic 234.074651 BPM.
The exact originally playing source is pinned before playlist advancement.
Physical whole-source preflight with version 4 returns **117.026889 BPM** over
353.219833 seconds, with 22 successful model requests and no failures. This
resolves this reported source; it does not establish universal beat-level accuracy.

Optional FILE/LIVE analysis threads and decoder children now use the first
originally allowed CPU when four-CPU separation is available, alongside the
single-thread model worker. Display/capture/output placement is preserved.
Restricted/noncontiguous CPU masks, opt-out and denied nice/affinity calls are
covered. Completed FILE results also persist in a bounded 32-entry application
cache, keyed by source fingerprint, loop mode and the complete analyzer/model
identity. Provisional and cancelled/failed analysis is never persisted. Malformed,
oversized or obsolete caches are ignored; write failures preserve in-memory
results. The original source's measured complete result is migrated through the
new cache writer after fingerprint verification. Physical install and a further
reopen restore **117.026889 BPM** without spawning the model or submitting
inference, preserving both playing decks, selected deck and combined view.
 Actual physical placement confirms analysis/model CPU 0, display CPU
2, capture CPU 1 and output CPU 3.

The preceding application measures median **39.47 FPS off / 39.15 FPS on**
after the playlist advances to a successor source. The original source measures
26.91 FPS during an additional headless analysis workload and 27.47 FPS in the
final cached build with no model process. These are different source sections;
the 39-versus-27 comparison does not isolate a BPM cost. Persistence removes
repeated analysis on reopen, but it does not resolve the remaining approximately
27-FPS performance-view rendering. New tracks still incur first-scan contention.
The final same-source 20-second intervals measure **27.76 FPS off / 28.38 FPS
on**, with zero new audio xruns/recoveries and no model process. **Remaining
rendering FPS is unresolved**; first-scan performance is not claimed fixed.
See the linked validation for exact scope and limitations.

## Menu and persistence optimizations — 2026-12-19

The owner selected optimization suggestions **2 and 3**: move routine JSON
publication off the render thread and cache unchanged Settings/browser content.
Implemented and software-validated with a bounded single writer, detached snapshots, atomic replacement,
latest-value coalescing, preference retry and shutdown drain. One preallocated
2,457,600-byte menu target preserves live overlays and invalidates from visible
state; AUDIO, animated previews and transient help/choosers use direct drawing.
No physical access, installation, DSP or control-mapping change is part of this
task. Installed integration above remains the physical baseline. Software
validation and candidate identity are recorded in
[VALIDATION.md](VALIDATION.md#menu-and-persistence-optimizations--2026-12-19).
All 798 host/native Python checks and required native/workflow gates pass;
502-file source-built candidate `91b42f03…` is verified. Physical timing/feel and
the existing release-acceptance gates remain open.

## Configuration simplification — 2026-12-19

**Implemented, source-built and software-validated; physical validation pending.** The owner requests simplifying playback gain,
playlist policy and scratch setup, removing utility Shift+RIGHT1 and removing
LEGACY ANGLE. No hardware access or installation is part of this source session.

- MIXER now has VINYL TRIM and post-EQ DJ TRIM. Restoring old preferences folds
  VINYL CUT into VINYL TRIM and resets the internal compatibility gain to unity,
  preserving the old product and making a saved mute visible/recoverable.
- FILES has one PLAYBACK POLICY card for all nine forward/reverse/random and
  once/track-loop/playlist-loop pairs. Shift+MAC uses the same cycle. Existing
  saved pairs restore exactly; changing repeat within random preserves its
  saved permutation. Policy workers retain deferred adoption and transport.
- VINYL keeps primary choices, with tracking, hand-follow, radius lock, mass and
  slip under its ADVANCED VINYL child. Shared prediction and HF limiter move
  under AUDIO / ADVANCED AUDIO. Touch and Operator support entry, value edits,
  parent return and the existing per-deck/global ownership.
- Utility Shift+RIGHT1 is unassigned. Plain RIGHT1 still selects USB cue; Shift
  remains fine adjustment in the DJ EQ bank. Shift+Operator and Settings retain
  recording-input selection. Old shortcut bindings cannot reactivate it.
- LEGACY ANGLE and its pixel-angle calculation are removed. Saved old flags
  migrate to calibrated STANDARD while keeping zoom compensation. This changes
  that retired mode's travel under unequal X/Y calibration; supported calibrated
  and spindle-guard behavior remains covered by the numerical/gesture checks.
- CONTROLS.md, illustrated guide, README, profile and editable manual/screens
  reflect the new arrangement. The regenerated searchable PDF is 44 pages;
  its contents/outline, source-screen provenance and text bounds pass, and all
  pages were reviewed with screenshot/table detail checks. The matching app
  revision is `d4d6146`; repeated PDF generation is byte-identical.

All **782 host and native Python tests pass**, including seven new migration/
navigation/input-path regressions. The complete pinned native Debian 12 ARM64
source build with `--curvature-review` and its required native/workflow/graphics
gates passes. Its verified 500-file package is `8320ddc91501…`. Compared with
`80c722e2…`, only the eight changed Python modules and build provenance differ;
all native libraries, model/decoder and artwork remain byte-identical.
Local packaging/reinstallation audits pass with byte-identical repacks and
preserved synthetic data/custom launcher metadata. The 675-file source export passes exact committed-HEAD comparison, required
license/build/manual-content checks and generated/private-member rejection. Physical controls, feel and walkthrough require a later authorized
session. No installation occurred; the installed release remains `33112454…`.
The preceding `80c722e2…` candidate is retained as a comparison; `8320ddc91501…`
is the current combined BPM/configuration source-built candidate.
See [validation](VALIDATION.md#configuration-simplification--2026-12-19).

## Items 17, 11 and 18 — source implementation, 2026-12-18

This preceding task record is superseded for the current UI/manual by the
configuration-simplification section above. Its validation evidence remains historical.

**Implemented and software-validated; physical walkthrough, recommended-profile
acceptance and overall product release acceptance remain open.** Hardware was
unavailable for this task. No installed runtime, saved preferences, recordings,
panel mappings or DSP path changed; the pending hybrid installation above/below
retains its status.

- **17:** [Starting point](PROFILE.md) now defines a precise, provisional
  clean/default profile in `profiles/starting-point.json`, explains the choices
  and comparison/reset procedure, and supplies an offline diff/candidate tool.
  It never edits the input, overwrites an existing candidate or applies changes
  to a running app. Scope tests preserve routing, playlists, calibration,
  camera, crossfade, bookmarks and unrelated preferences; actual controller
  restoration tests confirm the intended sound/travel values. Advanced options
  remain available. Recommended sound/latency/feel still needs physical evidence
  and owner acceptance; an offline profile is not that acceptance.
- **11:** [Release engineering](RELEASE.md) now has one local audit for source
  locks/licenses, exact committed source exports, verified runtime packaging,
  byte-identical repacks and fixture-data/custom-entry preservation on reinstall.
  Root build/install scripts, docs, licenses, profiles and skills join the source
  lock. Export refuses a dirty checkout. The final prior native-built candidate
  `80c722e2…` passes its 500-file runtime audit; a stale local archive is correctly
  rejected for mismatching modules. This task does not repeat native compilation
  or imply a physical install/upgrade. Overall release acceptance stays blocked
  by the core audio, latency, memory/workflow, USB input and manual-control gates.
- **18:** [User manual](docs/manual/MANUAL.md), first-five-minutes guide,
  troubleshooting, three current source-rendered screens and their provenance,
  build/maintenance instructions and a reusable `user-manual` skill/template/
  style/PDF workflow are implemented. The skill is installed for reuse. The
  searchable **42-page PDF** includes CONTROLS.md directly, 40 outline entries,
  contents and page numbers. All pages were visually reviewed, with detailed
  screenshot/table inspection and automated text-bound/searchability checks.
  Repeated generation is byte-identical. Screens use synthetic state and are
  explicitly labelled; physical walkthrough and sound/feel acceptance remain
  pending. USB cue timing and LIVE input limitations are included in onboarding.

Validation: **775 host tests pass**, profile CLI preservation/exclusive-output
smoke checks pass, skill validation and whitespace checks pass. Generated PDF,
reports and runtime/source artifacts stay outside source commits. Detailed
checks, PDF identity and remaining scope are in
[VALIDATION.md](VALIDATION.md#items-17-11-and-18--source-profile-release-audit-and-manual--2026-12-18).
The 670-file source export passes exact committed-HEAD comparison and required
license/build/manual-content checks. Generated audit reports identify the concrete
revision without conflating engineering results with physical acceptance.

## Beat selection and LIVE evidence tracking — preceding candidate

Final installation is superseded by the current integration above.

The following records the preceding BPM candidate `80c722e2…`; the combined
BPM/configuration candidate above supersedes it for the next physical review.
The installed release and remaining physical cleanup/acceptance stay unchanged.

**Implemented and finitely validated; installed release remains `33112454…`.** The owner requests
both more reliable musical beat selection and stronger LIVE evidence tracking,
without sacrificing audio stability or scratching robustness. The hybrid
candidate passes the physical FILE/LIVE/change/stalled-capture, playlist and
protocol scratch/PCM checks below.
The final startup-ordering change passes all **770 host/native unit tests**,
full native/workflow build gates and package verification. Its matching Python
source also passes repeated physical FILE/load and three cold-start checks.
Final package identity is `80c722e2…`, built from `4716ffe`. The owner has ended
physical access for the day: **final installation/reopening verification and
task-folder cleanup remain pending**, with installed release still `33112454…`.
No on-device tests remain running. Owner listening/feel acceptance remains open.

The current version 4 development source combines the original percussion-role
candidate scorer with the MIT-licensed Beat This! small0 model in a separately
source-built, single-threaded ONNX Runtime CPU worker. It retains bounded
16-second source context, prioritizes LIVE requests, cancels obsolete results,
and preserves clear native pulse evidence. FILE retains weighted whole-track
consensus; LIVE retains a decaying candidate distribution and source-scoped
hysteresis. Capture stalls discard old history before reacquisition. Audio
callbacks, reconstruction, buffering and physical mappings retain their paths.
See TEMPO_ANALYSIS.md and BUILDING.md for policy and reproducible integration.
All **770 host/native unit tests**, required native/workflow gates, license
checks and whitespace checks pass. Detailed evidence is in VALIDATION.md.

The hybrid preserves all 72 generated 40–239 BPM cases and reaches **85/92**
strict annotated beat levels within 4% (five wrong, two unknown), compared with
44/92 for the installed method and 68/92 for the percussion-only prototype.
Those 92 public tracks have now informed development; they are not an untouched
holdout. A further frozen, disjoint 24-track evaluation returns **20/24**, versus
12/24 installed and 17/24 percussion-only (two hybrid errors, two unknowns).
The classifier/model policy remains unchanged through that evaluation. Audio,
derived features, weights and research outputs remain outside source exports.
Paced integrated host LIVE checks acquire the 90-BPM reference at 17 seconds
and the 170-BPM reference at 18 seconds, with no wrong locked observations in
two 48-second excerpts. These timings apply to the host, not the instrument.
Remaining work: install the staged verified final package in the next
authorized physical session, verify reopening/user data, remove completed
physical task artifacts, and obtain owner listening/feel acceptance.
Physical candidate checks pass 170/90-BPM FILE scans, two-deck USB LIVE
acquisition/change/real interruption/tone expiry, automatic playlist advancement
and two wraps with fixed browser selection, pending-result source changes,
exact nominal pitch/RPM scaling, independent protocol contacts, and a complete
192,000-frame DIGITAL scratch PCM reference. Output/active-capture xrun and
recovery deltas remain zero in those passing workloads; settings and ten saved
recordings are preserved. The original source reads 148.05 BPM; selected-region
production analysis also retains the 144/150 controls. LIVE acquisition remains
conservative (initial 22–30 seconds; measured change 42–45 seconds).

One separate startup accepted only its first output buffer; reopening restored
progress and matching baseline/repeated candidate starts progressed normally.
Its cause remains unestablished. Optional FILE tempo jobs now wait for proven
output progress before decoding/loading the model, keeping optional work out
of initialization. Audio/DSP callbacks and classifier rules remain unchanged.
The final ordering source passes its complete native build, repeated FILE
workload and three cold starts. See VALIDATION.md for failed-attempt scope,
exact measurements and pending final installation; do not present this guard
as a proven fix for the isolated startup stall.


## Alternating-accent / half-time correction — 2026-12-18

**Implemented, installed and finitely tested on the physical GR-2. Intended
beat selection remains only partly validated.** The owner identifies Deck 2's
74-BPM reading as a 148-BPM pulse. That report is pinned to the actual playing file while the
playlist continues; later tracks are not treated as the same reference.

The spectral worker now resolves bass log-power onsets with a 2048-point FFT,
combines magnitude-autocorrelation proposals with pulse coherence before accent
compression, checks overtones against half/third rates, and retains metrical
alternatives through grid scoring. FILE consensus retains absolute regional
evidence so weak sections cannot get a full strong-section vote. The legacy
energy-only diagnostic/reference API is preserved. Analyzer version 2
invalidates old cache identities. No tempo-range or track-specific correction
is imposed; no controls or playback reconstruction change.

All 725 host checks and the complete native Debian 12 ARM64 build/native/
workflow gates pass. Added regressions cover alternating accents versus actual
missing intervening beats, nonperiodic input, weak-outro votes, versioned cache
invalidation, and audio-head playlist advancement/wrap with a fixed browser
selection. On the physical GR-2, complete-file preflight returns **148.0069**
for the owner's 148-BPM case, **150.0052** for the earlier half-time case and
**143.9882** for the tapped 144-BPM control. These three development examples
are not a representative held-out corpus.

Independent music checks now include two GiantSteps drum-and-bass previews
annotated 170 BPM: the installed FILE app returns 170.9546 and 169.9736. Two
published 90-BPM hip-hop examples return 179.9998 and 180.0273. These remain
double-time failures, not exact-level successes. The first DnB result differs
from its annotation by about 0.95 BPM. Tap Tempo remains available for manual
correction; general metrical accuracy is unresolved.

The physical installed FILE app returns 148.0069 on the owner's tapped case.
A separate 148→90→74 playlist advances and wraps automatically on Deck 2 while
the browser selection stays fixed at zero; estimates follow the playing track.
A finite six-second simultaneous, protocol-driven scratch check confirms both
captures, independent release and cleared contacts, with zero output xruns.
These checks do not establish manual feel, audio fidelity or listening acceptance.

USB LIVE tests use the same four real-music excerpts in sequence, 48 seconds
per excerpt, with two independently analyzed decks. DnB1 intermittently displays
an incorrect ~128 BPM; DnB2 intermittently displays ~170–171 BPM. Neither gains
a confident lock and both finish unknown. The two 90-BPM hip-hop excerpts lock
near 180 BPM. LIVE genre acquisition is therefore not accepted. During a final
44-second nonrhythmic tone both stale locks clear; capture continues advancing.
Output/capture xrun counters stay zero throughout this finite run.

Owner preferences and launcher metadata are preserved, ten saved recordings
retain their hashes, original transports/view/selected deck are restored, and
the task files are removed. The reopened owner session runs with zero xruns.
Next work is held-out corpus/external-method comparison, correcting hip-hop
metrical selection, and calibrating LIVE confidence/acquisition without adding
wrong locks. Listening, manual control feel and broad musical acceptance remain
open; generated fixtures and these four music excerpts do not establish them.

## Preceding source BPM installation (historical) — 2026-12-18

**Historical `ce982b4e…` evidence, superseded by the correction above.** The owner manually taps the music
reference at 144 BPM; the new complete-file analyzer returns 143.9977 BPM
(previous estimator 143.9945). A second music example still returns 75.0137
against a 150-BPM store reference, while another catalogue uses 75. This
metrical ambiguity remains unresolved; these two spot checks do not establish
an improvement in general musical correctness or replace a held-out corpus.
No music files, paths or recordings accompany the evidence.

Known 123.45/90-BPM FILE fixtures return 123.4524/90.0384 during dual-deck
protocol scratching. Both held records and continued independent control after
one release are observed through the application feed/status on the physical
instrument. Two USB LIVE analyzers lock at 123.4452/123.4473, reacquire
160.0083 BPM, then expire on continuously received non-rhythmic input. Main
and USB each advance over 5.27 million frames during LIVE checks with zero
added xruns/recoveries; FILE adds 926,928 output frames without xruns.
These are finite physical protocol/audio-stream checks, not manual scratching,
capacitive touch, listening or kernel-disconnection acceptance. No known-tempo
analog feed is tested in this session. See
[detailed validation](VALIDATION.md#physical-multi-hypothesis-bpm-installation--2026-12-18).
Next: diverse annotated/held-out music and external-method comparisons,
remaining metrical failures, analog acquisition and owner listening/feel.

## Multi-hypothesis source BPM implementation — 2026-12-18

**Implemented, source-built and software-validated; subsequent physical
installation/checks are recorded above. Broader music acceptance remains open.** Implements the researched original-method
experiment: up to twelve period hypotheses per feature survive band fusion;
onset coverage and timing residual compare each supported beat sequence.
Worker-only stereo spectral flux augments the aggregate without replacing the
independent energy bands. LIVE consumes only new causal capture samples, resets
on source epochs/gaps, and retains existing lock/expiry behavior. Two separate
FILE workers scan the complete track with bounded reads/memory, publish
provisional consensus, preserve ambiguous alternatives, cancel stale sources
and use analyzer-versioned cache identities. Audio reconstruction and callback
feature collection, playback scaling and manual Tap Tempo behavior are retained.

The complete pinned native Debian 12 ARM64 source build, all required native/
workflow gates, package verification and all 720 Python checks pass; the host
suite passes too. On Debian 12 ARM64, the new
spectral synthetic sweep returns all 72 known tempos within 0.6 BPM (maximum
error 0.109 BPM). Two causal analyzer handles over 16 seconds of generated input
consume 0.246 seconds of process CPU; their half-second polls average 7.70 ms
and peak at 11.46 ms in this finite software benchmark. These are builder
measurements, not physical instrument timing, load or audio acceptance.
See [method and benchmark use](TEMPO_ANALYSIS.md) and
[detailed validation](VALIDATION.md#multi-hypothesis-source-bpm-implementation--2026-12-18).

The corpus runner separates strict/octave-tolerant accuracy, confidence coverage,
tempo contours, CPU/wall time and process RSS for development/held-out splits,
and can compare externally generated Queen Mary/Essentia predictions. The
finite physical checks above add two music spot checks and FILE/LIVE load
checks. A representative annotated corpus and external-analyzer comparison,
spectral-vs-complex-domain/whitening selection, beat alignment/drift (no beat
timestamps), variable-tempo tracking, analog acquisition and owner listening
remain open. Continue corpus comparisons and resolve metrical failures without
treating the existing finite checks as general accuracy acceptance.

## Shared encoder detent trial — 2026-12-18

**Implemented, source-built and installed; owner-operated feel acceptance open.**
One source-timed policy covers normal/fine continuous edits in performance,
DJ EQ, utility, Settings, explicit camera editors and SETTINGS + Operator.
Crossing a chosen zero/default lands exactly there, absorbs two further clicks,
then moves away. Reversal or a pause longer than 0.6 seconds releases the hold.
Already-at-anchor edits and range endpoints move immediately. Slipmat friction
is deliberately excluded during the trial; sources/tracks/choices stay discrete.
See the [complete anchor list and behavior](CONTROLS.md#shared-encoder-zerodefault-holds).
AGENTS.md records the shared-policy requirement and trial exception.

Nine focused regressions cover both signs/fine modes, every interior anchor,
grouped/fractional reports, concurrent holds, touch/external invalidation,
input loss, camera families/deck targeting, DJ EQ columns and the last-used
Settings shortcut. All 707 Python checks and the complete native/workflow build
pass. The nine focused checks also pass against installed modules on the GR-2
with stub audio; these are on-device software checks, not physical-knob tests.
A separate finite launcher-protocol smoke check verifies guide inspection
blocks encoder edits, restores the performance view and prior transport, and
adds zero reported xruns while output advances. The installer preserves
preferences, launcher metadata and both checked saved capture files byte-for-byte;
the completed task staging is removed. [Detailed evidence](VALIDATION.md#shared-encoder-detent-trial--2026-12-18).
Next: owner trial of hold strength, pause/breakaway and consistency using the
physical encoders; refine the single shared policy from that feedback. No claim
of manual encoder feel or new audio/listening acceptance is made.

## Browser Shift+WIN / Shift+FIL targeting — 2026-12-18

**Implemented, source-built, installed and checked through protocol-driven input
on the physical GR-2.** In FILES or BOOKMARKS, Shift+WIN targets Deck 1 and
Shift+FIL targets Deck 2 while keeping the browser, folder, cursor/scroll and
ordered pending files. Pending selection moves to the recipient; Load/Append
then affects that deck only. Same-deck selection is a no-op. Switching cancels
confirmation and pending browser touches/pushes without turning their releases
into loads, cue recall, source toggles or Settings actions. A cancelled Menu
hold no longer redirects Operator to the inactive deck. Plain view-button
behavior, playback parameters and cameras are retained. The guide and
[control reference](CONTROLS.md#ordered-file-browser) describe the shortcut.

Ten focused regressions and the full 698-unit suite pass. Eight finite physical
protocol checks cover both directions, no-op selection, cancelled Menu hold,
confirmation/held push, actual selected-deck-only Load, bookmark footer focus
and the combined view. Main/analog each advance over one million frames with
zero added xruns; USB receives no test stream. Preferences, ten saved recordings
and launcher metadata are preserved, and task files are removed. See
[validation](VALIDATION.md#browser-deck-targeting--2026-12-18).

## Selected-deck Tap Tempo and readable BPM — 2026-12-18

**Implemented, source-built, installed and checked on the physical GR-2 through
protocol-driven input and fresh framebuffer captures; hand-tap acceptance open.**
The opaque large-number BPM field opens a deck-labeled popup. Two taps give a
running draft; four consistent taps enable USE TAPPED BPM. Only explicit Apply
replaces that deck's automatic reading; USE AUTO clears it. Close/Restart never
silently replace an active value. Source/FILE-track changes and app restart
restore AUTO; an applied manual value follows nominal pitch/RPM. Same-route
LIVE music changes do not silently unlock a manual reading. No motor speed is
changed by tapping. See [complete controls](CONTROLS.md#tap-tempo-and-readable-bpm-field)
and [method](TEMPO_ANALYSIS.md#manual-source-scoped-tap-tempo).

The 688-unit suite includes robust tap timing, bounce/missed beats, source/deck
ownership, stale/cancelled release safety, input reset, popup/guide text fit,
all palettes/monitor layouts and package dependency checks. Fourteen physical
protocol checks pass: running preview, Apply/Auto, both decks, exact RPM scaling,
zero-opacity readability, independent five-contact ownership, transport during
the popup, track/deck changes, Operator/press-time Shift, Preset close,
invalid-feed reset and reopening. The 120-BPM timed tap sequence reads
119.9962 BPM. Main and analog each advance over three million frames with zero
added xruns. USB receives no test stream in this UI check. Ten saved recordings,
preferences, transport/view and launcher metadata are preserved; generated task
files are removed. [Detailed evidence](VALIDATION.md#selected-deck-tap-tempo-and-bpm-readability--2026-12-18).

Manual tapping feel/accuracy with human input and new physical target acceptance
remain open; source-routed protocol contacts do not establish capacitive touch
alignment or a kernel-disconnection test. Existing automatic music-accuracy and
USB-receive limitations remain separately recorded below.

## Source BPM detector rework — 2026-12-18

**Implemented, source-built, installed and finitely validated on the physical GR-2.** The owner
reports inaccurate BPM on both LIVE inputs and files; the earlier regular-click
checks and display smoothing did not establish real-music accuracy. Replaced the
broadband eight-second detector with independently normalized stereo bass/mid/
treble transient envelopes, up to 16 seconds of context, fractional harmonic
periodicity search, supported beat grids and multi-beat spacing refinement.
Separate band votes favor bass pulse over treble subdivisions. FILE looks ahead
in three longer regions using bounded decoder reads and cached consensus.
Existing source routing, speed scaling and lock/expiry semantics remain.

The 72-case generated kick/snare/hat/pad sweep passes on the physical GR-2
(maximum error 0.157 BPM versus 34/72 correct with the previous detector at the
same 0.6-BPM tolerance). These are synthetic fixtures, not a music corpus.
Instrument FILE checks return 123.4502 and 90.0925 BPM for known 123.45/90-BPM
material, with zero measured spread. After the existing USB receive-stall recovery,
LIVE locks 123.4582 and 159.9531 BPM, then expires on continuously received
non-rhythmic input. Main/analog/USB each advance over five million frames with
zero added xruns. Preferences, ten saved recording hashes and launcher metadata
are preserved; task files are removed. Receive reliability remains a separate
known limitation, not a BPM fix. See [method](TEMPO_ANALYSIS.md) and
[dated evidence](VALIDATION.md#multi-band-source-tempo-rework--2026-12-18).

Representative annotated music, the owner's problem tracks and known-tempo
analog input remain acceptance work. Half/double metrical ambiguity and changing
tempo remain limitations; this implementation is not universal music accuracy.

## TECHNO complete-vinyl scheme — 2026-12-17

**Implemented, source-built, installed and checked on the physical instrument.**
Nineteenth shared scheme: image-generated graphite housings and complete first /
third saver records, with their small labels, grooves and independently drifting
reflections. Matched silver held/released controls, amber lamps, dynamic pitch
range, scheme previews and palette feedback use calibrated existing geometry.
Both quality modes retain the same 512-pixel photo art; original eighteen
material profiles and FULL/PERFORMANCE paths are retained. PHOTO schemes keep
their own housing in optional development appearance studies too.

Cached/uncached graphics parity passes over 86 texture uploads / 1,448 native
draw cases; native paired frames were inspected for 7/10/12 inches and both
qualities/held states. Physical protocol checks pass both-deck FWD/REV, pitch
sliders/zero, Settings quality switching and 8BIT → TECHNO sampling restoration.
Actual framebuffer captures show the complete records and independent light.
Additional housing/control texture storage is 2,863,616 bytes, reusing saver art.
Full-detail two-deck monitor workloads measured about 31–34 FPS across the two
quality modes; they do not currently reach 60 FPS. Main/input/Tonverk counters
remain clean in the finite runs. Manual aesthetic/touch feel and long endurance
remain open. See [evidence](VALIDATION.md#techno-complete-vinyl-and-bpm-integration--2026-12-17).

## Previous source BPM smoothing — 2026-12-17 (detector superseded)

**Implemented, source-built, installed and finitely validated on real hardware.**
Confidence/time hysteresis protects an established LIVE tempo from ordinary
jitter, brief weak readings and octave errors. Small retunes wait eight seconds
and slew at most 0.08 BPM/s; larger changes need at least five seconds, octave
changes sixteen. Missing evidence holds a known value at most thirty seconds.
Input/mode changes reset state; frozen capture cannot refresh it. FILE analysis
compares up to three independent eight-second regions and caches consensus.

Tracker/source tests and the synthetic 112/128/140/160-BPM feature study pass.
Physical generated FILE fixtures return 127.9134 / 139.9106 for 128 / 140 BPM
with zero measured spread. A separate live Mac → GR-2 USB test locks 128.0174,
accepts a sustained change to 139.8760, holds through silence then expires to
unknown. Established 128-BPM spread was zero; main, capture and Tonverk added
zero xruns, cue drops or starvation over the nominal 24 / 26 / 44-second phases.
The final release's native audio library and tempo modules are hash-identical
to that physically tested integration. Mac playback was restored. These are
finite known-pattern checks, not universal music accuracy or endurance claims;
half/double ambiguity and genuinely nonperiodic content remain possible.

## Approved careware policy integration — 2026-12-17

**Integrated in source and the installed runtime, with license checks passing.**
Original material controlled by sdkboi is expressly marked/listed under the
approved Careware Source-Available License 1.0. Voluntary charity/kindness appeal;
paid creative work is permitted; covered software sales/access fees/paid-product
bundling require permission; shared/network derivatives provide corresponding
source under the same terms. Existing grants remain valid, including sale rights
already granted. External MIT modules are byte-identical; GPL builder/install
programs and LGPL FFmpeg retain their terms. Root LICENSE is a component index.

Coefficient templates, artwork provenance, notices, build/export checks and
runtime payload requirements are reconciled. License checks, all eleven bundle
tests and coefficient reproduction pass; installed boundary documents/text were
checked. This is local integration, not public publication or independent legal
review. See [policy/boundaries](LICENSING.md) and [validation](VALIDATION.md#careware-source-policy-integration--2026-12-17).

## Physical temporary-file cleanup — 2026-12-17

**Device cleanup and installed diagnostic paths validated.** Removed 34 obsolete
staging/diagnostic/operational-backup directories totaling 17,900,546,508 bytes.
Installed releases, launcher entry and eight current recordings were preserved.
Two unique saved captures isolated in older backups were restored under
`data/recovered-recordings/` before deleting the folders; duplicate copies and
test audio were removed. Final-task work files were also removed after testing;
the work root is empty, with all ten saved WAVs hash-preserved.

Future physical testing uses `data/work/<task>/{staging,captures,diagnostics}`;
SIGUSR1/SIGUSR2 paths below `data/work/runtime/` were exercised on hardware.
Generated Python caches are excluded from bundles and disabled at app bootstrap;
the final installed release creates none. Both project instruction files enforce
the dedicated root. The stock OS remained read-only; no user-data backup was
created. [Detailed evidence](VALIDATION.md#techno-complete-vinyl-and-bpm-integration--2026-12-17).

## Early retro loading and dedicated saver records — 2026-12-17

**Implemented, source-built, installed and checked on the physical instrument.**
Validated release `4ec31e66970bbb38a3f09a9a527af3d6944d052f2680adff365f70d7c8896e16`
adds an early single-display pixel-art bootstrap, real initialization milestones
and a segmented progress bar. First visible loading frame was 0.422 / 0.360
seconds after bootstrap entry in normal physical runs; startup completed at
8.012 / 7.445 seconds. Launcher selection to first status was 9.798 / 8.394
seconds. There is no artificial wait, time-driven fill or animation worker.

BOUNCING VINYL now randomly selects one of the three owner-selected dedicated
small-label records (cream, silver, ivory/navy), independently of decks. The two
rejected lower designs are not included in the runtime atlas. Matte record/label
art rotates at 33 RPM beneath a separate reflection field with a slow ±2.6-degree
drift; reflections do not spin with the record. Bounce speed is 66 / 42 px/s,
three times the preceding speed. All 4 MiB of new textures preload before audio.
The existing schemes and performance renderer retain their appearance.

All 643 unit tests and required native gates passed; existing performance art
still matches across 82 textures / 1,440 native draw cases. Physical captures
checked boot screens and all three dedicated records at two angles. Actual
idle activation, 13 seconds of bounded motion and consuming wake passed with
zero added main xruns. After the owner reconnected Tonverk, separate 15-second
saver and 15-second awake runs advanced both main and USB cue with zero added
xruns, drops or starvation. Original settings/transport/view and saved recordings
were preserved/restored. Broader manual aesthetic/long-endurance acceptance
remains open. See [validation](VALIDATION.md#early-loading-and-three-record-saver--2026-12-17).

## Build-time startup graphics — 2026-12-17

**Implemented, source-built, installed and checked on the physical instrument.**
Initial validated release `176373d4c3f8b4e293846e00c32b333b1973bedbec9022f5cbb6b272e10f347f`
retains the approved renderer and unchanged audio engine. The builder now
precomputes complete chassis/control pixels, finished labels and exact retained
curvature float arrays. Runtime loads bounded, lossless, checksummed caches;
native control/lighting registration still completes before audio starts.

Physical reopening reached its first fresh status in 8.30, 7.70 and 7.89 seconds,
versus the preceding measured normal reopening at 28.43 seconds: approximately
72% less startup waiting. Both file decks were READY at first status each time.
These are finite warm reopens, not cold-boot statistics. All 641 unit tests and
required native gates passed. Separate uncached/cached processes matched all
82 complete texture uploads and 1,440 record/control draw cases byte for byte;
a comparison against the preceding installed-source renderer also matched.
The 30-second physical main/Tonverk run added zero xruns, cue drops or starvation.
Preferences, saved recordings and launcher entry were preserved/restored.
No stock OS/driver change or rendering redesign was made. Source-only build
instructions/export retain all generators; generated caches stay out of source.
See [validation](VALIDATION.md#build-time-startup-graphics--2026-12-17) and
[build workflow](BUILDING.md#build-time-startup-graphics). Original diagnostic
measurements remain in VALIDATION.md. Further cold-boot/endurance profiling is
not claimed; remaining neutral platter/atlas preparation still runs at startup.

## Dedicated screensaver selection — completed, 2026-12-17

The owner selected the first three of five generated designs and rejected the
two lower designs. Dedicated sprites, independent drifting illumination and the
faster bounce are implemented and checked above; the earlier deck-derived saver
and five-option proposal are superseded.

## LIVE edge protection — 2026-12-17

**Implemented, source-built, installed and checked on the physical instrument;
finite continuity/control gates pass; broader listening/feel acceptance remains open.**
Installed release `6a22fd56952358297d27a66233045909999a6108ce31433eab5187902a154809`
retains the current renderer. New per-deck INPUT / LIVE EDGE PROTECTION defaults
ON. Free-running LIVE record speed follows the incoming clock near the front,
while requested pitch/RPM stay saved and usable in recorded history. Filtered
reserve control, onset smoothing and exit hysteresis prevent recurring frontier
fades without rewinding or replaying audio. FILE, held record/platter gestures,
reverse and stopped transport retain their paths; absent input retains the
finite-boundary handling. OFF restores the old behavior. Top SPEED, visible
deck badges, INPUT and the illustrated guide show LIVE LIMIT/requested/actual
speed. The touch rail has a ±0.10% neutral detent; fine encoder travel remains.

All 636 Python tests and required native gates passed, including independent
clock/block publication, smooth onset, inertia-aware release, full-gain motor
playback, bypass and bit-identical FILE output. Physical USB-C/Tonverk tests
passed 60 seconds at the original small positive offset and 25 seconds each at
+8% / 33⅓ RPM and +8% / 45 RPM, with zero added main/cue xruns, starvation or
queue resets. The four-second protected diagnostics had unity boundary gain
on every frame and no stationary/backwards head steps. OFF reproduced the fade;
re-enabling recovered without a seek. Recorded-history speed, simultaneous
scratch/release, Settings touch, neutral snap and +0.04% fine adjustment passed
through the normal physical-device input protocol. Screenshots confirmed fit.

Recordings/preferences and original sources, modes, motor/view/focus, MAIN cue
and 30-second saver were preserved/restored. Both guards default ON. The pilot
and temporary diagnostics were removed/stopped; no stock OS/driver or gadget
changes were needed. Remaining acceptance: owner-operated feel/listening,
analog pitch/timing measurements and broader USB endurance. Independent long-
phrase repetition remains unconfirmed and is not claimed solved by this guard.
See [validation](VALIDATION.md#live-edge-protection--2026-12-17),
[controls](CONTROLS.md) and [model](MODEL.md#live-recording-front-availability-policy).

## Periodic LIVE playback fade diagnosis — 2026-12-17

**Fade reproduced and configuration remedy measured on the physical instrument;
long-phrase repetition remains unconfirmed.** Deck 1 selected LIVE USB at
33⅓ RPM with +0.094871% pitch. USB capture remained continuous with zero added
main/cue xruns, while playback repeatedly caught the capture front. A four-
second native diagnostic held strong raw source audio but playback gain fell
to zero; 95.2% of frames were below half gain. The engine's existing future-
boundary fade explains this measured fade without a USB receive dropout.

Reset Deck 1 pitch to exactly zero through ENV and returned it to fresh LIVE
with Shift+Play, preserving motor/source/mix/other DSP choices. Over 44.61 seconds,
input/main advanced 2,169,936 / 2,169,944 frames, with no waiting or added xruns.
Lag stayed 19.68–22.68 ms. A subsequent four-second native diagnostic had unity
playback gain on every frame, no stationary/backward head and healthy source/
output levels. README/CONTROLS now explain how faster LIVE playback consumes
recorded headroom and the correct normal-speed remedy. No runtime, driver or
OS build changed. No source-player repeat setting was changed.

The owner described a longer musical phrase repeating on both main and USB
phones. All observed heads advanced; that repetition was not established by
the measured fade and is not claimed fixed. Awaiting listening confirmation or
further source/content evidence if it continues. See
[validation](VALIDATION.md#periodic-live-playback-fade--2026-12-17).

## LIVE USB receive restored in the current session — 2026-12-17

**Current stalled input recovered and repeated host stop/start checked;
sustained receiver reliability remains open.** Deck 1's LIVE USB route was
correct, but native capture/ALSA hardware and application pointers were zero.
No recovery helper was running in this launcher session despite normal startup
integration remaining installed. Restarting that helper enabled its supported
recovery mask but did not clear this instance. One controlled volatile USB-C
reconnect with the helper active restored capture without restarting Cutglass.
Main and USB-A cue continued with zero xruns; capture reported one recovery
and no xrun. Two further Mac producer stop/start trials each advanced about
144,800 frames in three-second windows without another recovery or xrun.
Mac audio-output selections and application settings/transport were preserved;
test producers were stopped afterward. An idle host leaves input waiting until
streaming resumes. No OS/driver/gadget-descriptor files or installed app build
changed. The installed cue/latency release below remains current.
See [recovery evidence](VALIDATION.md#live-usb-receive-recovery-follow-up--2026-12-17).

## USB headphone cue latency profiles — 2026-12-17

**Implemented and physically checked; reduced software/USB buffering validated;
analog synchronization and listening acceptance remain open.**
Installed final release `77af3e6aadf07551dcda7d1f1c777471d9fd1aba74ff301add7383e62e5606cd`
retains the current renderer. Global AUDIO adds USB PHONES BUFFER:
FAST (default) / ROBUST. FAST uses an 8 ms cue reserve and 4 ms PCM request,
versus ROBUST's 16/12 ms, without delaying main. Cue-only reopening, bounded
silent hardware priming, smaller writes, filtered clock following and a cue
scheduling priority below main/capture support the
smaller reserve. Footer/help, illustrated guide, README and CONTROLS warn that
USB phones can lag main in LIVE and FILE and are not sample-synchronized.

The retained-renderer native Debian 12 ARM64 build passed 633 Python tests and
all required native gates. On physical Tonverk/upper USB-A, 90 seconds per
profile and 15 seconds of simultaneous scratch protocol passed with zero main/
cue xruns, starvation or resets. Sampled queue/ALSA estimates averaged 10.6 ms
extra cue delay for FAST versus 32.8 ms for ROBUST; this is not an analog
loopback measurement and excludes unreported interface processing. A smaller
reserve experiment that repeatedly starved was rejected. Touch and both
injected Operator directions switched profiles without stopping main.

The final UI-only correction passed the full build gates, verified installation/
reopening and another 15-second stream check with zero added errors. Its audio
library/session/control/routing files are byte-identical to the compared build;
a physical screen capture confirmed the wrapped USB label no longer overlaps.

Owner recordings/preferences, transport/view/focus and original source modes
were restored: Deck 1 LIVE USB, Deck 2 FILE, phones DECK 1, saver 30 seconds.
FAST is the new default. No driver/stock OS changes or gadget resets were made;
this task does not resolve or further diagnose the separate USB-C receive issue.
Remaining: analog end-to-end delay/listening, other USB devices, lower socket,
manual new-setting acceptance and sustained interruption/recovery endurance.
See [validation](VALIDATION.md#usb-headphone-cue-latency-profiles--2026-12-17)
and [latency guidance](USB_HEADPHONE_CUE.md#latency).

## USB headphone cue implementation — 2026-12-17

**Implemented, source-built, installed and checked on the physical instrument;
finite cue-output/gesture gates pass; LIVE USB receive and analog/manual acceptance remain open.**
Initial implementation release `9b92db10727bed7a2bcafa20651e54038f95630578ed22533c47c1492a79c628`
retains the existing renderer variant. Global AUDIO adds USB PHONES OUTPUT and
PHONES SOURCE (MAIN / DECK 1 / DECK 2). Utility RIGHT1 selects cue; TOP5 retains
trim, Shift+RIGHT1 retains recording-input preview, and DJ EQ is unchanged.
Missing devices never fall back to main. Main keeps its existing PCM/Master
path; cue follows the shared Phones reading on an independent bounded worker,
with peak protection, smooth switching, clock following and failure handling.

The full native Debian 12 ARM64 build passed 632 Python tests and all required
native gates, including the cue hardware-prefill regression. An initial cue
startup starvation defect was reproduced physically and corrected before the
accepted run. Physical compute comparison measured 0.060541 ms additional mean
CPU per 128-frame block for cue plus resampling (about 2.27% of one core).
Tonverk required a narrow, volatile audio-control-first binding workaround;
no driver installation/replacement or stock OS write/remount was used.

Physical protocol checks passed Settings touch controls, all three cue choices,
crossfader/source independence, shared Phones gain, two simultaneous scratches,
safe guide inspection, USB disconnect/reprobe recovery and reopening. The
owner heard the separate direct left/right/both Tonverk tone. A 180.225-second
run advanced about 8.55 million frames on each of main, cue, analog capture and
USB-C capture, with zero xruns, cue starvation or queue resets. Repeated UI
telemetry samples were not treated as physical USB stalls: direct ALSA status
was running/ahead of the report, and complete-run input/output progress agreed.
A later LIVE USB check with a verified continuous Mac source separately froze
both capture hardware/application pointers for 45 seconds and produced zero
source RMS. A volatile USB-C reconnect and fresh source did not recover it;
cue/main output continued with zero added xruns. LIVE USB input is therefore
blocked in that state. This is separate from the repeated JSON telemetry and
matches the independently documented receive issue (item 2), which remains open.

Owner recordings, playlist/preferences, transport and view were restored;
At that checkpoint, Tonverk remained selected with MAIN cue. The saved 30-second screensaver setting
was restored after testing. No personal audio/diagnostic recording is included
in source or deliverables. Physical headphone latency, analog isolation/listening
across cue choices, manual knob operation and the lower USB socket remain
unverified. See [validation](VALIDATION.md#usb-headphone-cue-implementation--2026-12-17)
and [setup, architecture and limits](USB_HEADPHONE_CUE.md).

## Independent headphone cue feasibility — 2026-12-17

**Investigation complete; built-in stereo separation blocked by codec topology;
external USB cue is now implemented above, with remaining acceptance tracked in item 16.**
Read-only physical inventory confirmed SSM2603, one onboard playback PCM and
an active stereo stream. Datasheet Figures 1/21 show the shared line/headphone
mixer; separate headphone volume does not provide an independent deck bus.
Cutglass source already has separate pre-crossfader deck stems but only one
stereo output worker. External USB cue/main arrangements are feasible in
principle and require routing, volume ownership and physical validation.
See [evidence, options and limits](HEADPHONE_CUE_FEASIBILITY.md). Further read-only
inspection confirmed the installed USB audio driver and simultaneous host/gadget
controller inventory. USB-A headphone output need not replace USB-C input;
no driver installation or stock OS change is expected for a compatible
class-compliant device. Attachment/concurrent-stream acceptance remains open.
Validation: physical inventory/mixer/active-stream reads, source review,
manufacturer datasheet review and documentation link/whitespace checks.
No runtime code, installed build, preferences, mixer values or OS files changed;
no analog isolation, external-interface or listening test was performed.

## Saver rotation, random pressing and LED wording — 2026-12-17

**Implemented, source-built, deployed and checked on the physical instrument
through the normal input/renderer protocol. Owner settings restored.**
Bouncing Vinyl now spins at exactly 33 RPM (198 degrees/second) independently
of its unchanged slow bounce. Each activation snapshots the current theme and
black-vinyl state and randomly selects Deck 1 or Deck 2, using its matching
prepared material and printed label throughout that session. A new session
reselects even if rendering missed the awake interval. There is no per-frame
random switching; consecutive activations may choose the same side.

DIM LEDS now displays LEDS OFF instead of OFF. DISABLED still means leave normal
brightness unchanged. Stored values and the LED-only launcher protocol retain
compatibility. The timeout's OFF label is unchanged. All three visual saver
choices and the exclusion of Display Off remain in place.

All 626 Python tests passed, including rotation phase/full-turn timing, both
random deck outcomes, retained snapshots, reactivation and the LED label/saved
value compatibility. Native Debian 12 ARM64 build from `e769c5a` passed all 626 Python tests and
required native gates, retaining the existing renderer variant. Installed release:
`258288dc0ff19d5b8b0152062061ce8876d3c6da4af734dfe748f5399e167e2e`.
Two real idle activations reported 33.0 RPM from rendered phase/elapsed values,
with a stable copied pressing throughout each run and no added xruns. Both
happened to choose Deck 2; deterministic unit cases verified both deck assets
and fresh selection on re-entry. A native Settings capture shows LEDS OFF.
Preferences, recordings and launcher metadata were preserved; original saver,
LED, brightness, transport and focus settings were restored.

## Original user-manual plan — 2026-12-17 (source implementation recorded above)

**Historical planning scope for item 18.** The skill, template, manual and PDF
are now implemented in the 2026-12-18 section above; physical acceptance remains
open. The following preserves the original requirements and plan.
Expand the existing first-five-minutes guide item into a reusable user-manual
skill for all GR-2 ports, with Cutglass as its first application. Combine clear
technical writing with the PDF skill for polished layout. Establish a shared
editable manual template and style guide covering structure, terminology,
typography, screenshots, annotations, control diagrams and evidence labels.
This incorporates the earlier onboarding work rather than creating a second
guide backlog; retain CONTROLS.md and the in-app illustrated guide in their
existing roles.

**Acceptance criteria**

- The reusable skill, template and style guide support other GR-2 ports without
  carrying over Cutglass-specific instructions. User instructions are separate
  from developer/build documentation, with appropriate links between them.
- The Cutglass manual starts with a concise first-five-minutes quick start and
  common tasks, then covers advanced features, troubleshooting and a complete
  control reference. The quick start includes loading or live input, cue/play,
  a first scratch, two-deck crossfading, Settings/Help and the stereo/independent
  headphone-cue limitation (item 16).
- Concise, plain language uses exact current on-screen labels. Explain defaults,
  settings, modifiers, deck/global scope and context-dependent actions, including
  modal overrides, confirmation/cancellation and controls that remain active.
  Current screenshots have readable annotations; useful control diagrams follow
  the physical panel arrangement and agree with the documented mappings.
- Verify instructions against the actual application and [CONTROLS.md](CONTROLS.md),
  resolving discrepancies before publication. Record the application revision,
  evidence and verification scope; distinguish verified behavior from pending
  physical acceptance. Validate the walkthrough on the physical GR-2 before
  claiming physical acceptance; do not imply sound/feel acceptance from UI checks.
- Deliver editable source and a searchable PDF with contents, bookmarks, page
  numbers and consistent typography. Render and visually inspect every PDF page
  for readability, clipping, overlap and screenshot/annotation quality; fix
  defects and inspect affected regenerated pages before release.
- Define the update process: application/control/default changes trigger a
  same-task manual review, updates to affected text/screenshots/diagrams and
  CONTROLS.md, PDF regeneration, verification and page inspection. Record the
  manual's matching application revision and outstanding acceptance limits.

**Dependencies**

- Review the available skill-authoring, technical-writing and PDF capabilities
  when implementation begins; establish the authoring/export/rendering toolchain.
- Use item 17's accepted recommended profile for final quick-start defaults;
  drafting can proceed with explicitly provisional choices. Items 5 and 16,
  current application behavior, CONTROLS.md and the illustrated guide supply
  control evidence and limitations. Pending physical acceptance stays visible.
- Capture current application screens and arrange authorized physical validation
  for changed/unverified workflows. Release readiness (item 11) includes the
  completed manual and its accurate acceptance status.

**Next steps, when implementation is requested**

1. Audit existing user documentation, application workflows and control coverage;
   establish evidence gaps and the shared outline/style rules.
2. Create the reusable skill and editable template, combining technical-writing
   guidance with the PDF workflow; draft the Cutglass quick start and task chapters.
3. Complete the reference and troubleshooting sections, capture/annotate current
   screens and create control diagrams; verify instructions and record limits.
4. Export the searchable PDF, inspect every rendered page and correct defects;
   deliver editable sources and document the ongoing update process.

Planning validation: reconciled item 18 and its priority/release references,
reviewed the roadmap diff and checked whitespace. No application, runtime,
physical-device or PDF-rendering tests are part of this planning-only update.

## Saver types and temporary lighting — 2026-12-17

**Implemented, source-built and deployed; final instrument protocol checks,
persistence and owner-settings restoration passed.**
Screen Saver now has TYPE (BLANK, BOUNCING VINYL, GAME OF LIFE)
and DIM LEDS (DISABLED, OFF, LOW INTENSITY, MEDIUM INTENSITY), shared/autosaved
with the existing independent timeout. All modes keep the backlight and audio on. Display Off was withdrawn at the
owner's request and is excluded from both the app choices and saver protocol. LED Low/Medium use
25%/50% of normal brightness; Disabled/default does not touch it. Type and LED
choices use discrete touch/Operator navigation and the last-setting shortcut.

The bouncing record reuses the current prepared pressing and separate label pixels, stays in bounds
and moves at 22/14 screen pixels per second with gentle rotation. Life uses
Conway B3/S23 with wrapping edges, four generations per second maximum, no
catch-up bursts and fresh patterns after repetition. Neither changes the
performance renderer or audio engine.

Launcher-owned leased LED dimming preserves the exact normal raw duty; wakes, app
exit/disconnection and a three-second lease expiry restore them. The protocol
rejects stale requests after input and exposes capability/errors. Unsupported
launchers leave hardware levels untouched; normal saved brightness remains
separate. Full controls and in-app guide were updated. All 624 host Python tests
passed, including animation/rules/bounds and preference/lease behavior. Native Debian 12 ARM64 build of source `2acb5de` passed all 624 Python tests
and required native gates. Earlier installed release, superseded by the 33 RPM update above:
`0566c366955642eff3f53d334fab57d9d5b0fc66abb3e751beb3acac3e54f4cb`.
The paired launcher hardware-owner source is `0ad5f01` (166 native tests,
one environment case skipped), installed without changing user configuration.
Final protocol checks on the real GR-2 verified the three modes, live Life
progress, corrected labelled vinyl movement, normal backlight retained at 56,
and LED duties 70588/17647/35294/0. A single unrefreshed LED request expired
independently while audio continued, without added xruns. Type/LED/timeout preferences survived reopening, and app exit while LED Off
restored the normal duty. The owner's 30-second Bouncing Vinyl / Disabled LED
dimming choices, normal brightness and transport/focus were restored; Cutglass
remains open under the normal launcher service. See VALIDATION.md. The first native capture exposed a missing centre label in the
saver material-only draw; the correction overlays the existing label at its
physical radius and shared angle, leaving performance artwork unchanged. No wattage savings or hand-operated acceptance is claimed.

## Screen Saver nested under Display — 2026-12-17

**Implemented, source-built and deployed; instrument-side navigation and idle/wake
checks passed; hand-operated acceptance remains separate.**
SCREEN SAVER is now a subpage entered from DISPLAY, leaving seven sidebar
categories and the existing Display cards intact. The compact entry shows the
current timeout. The child retains global scope and highlights Display; its
visible back bar and Shift+Operator parent navigation return to the opener.
Normal category rotation skips the child. Navigation is excluded from the
last-setting shortcut; the timeout remains eligible and saved values/page
positions remain compatible. No unimplemented Type selector is shown. Future
saver options can share this subpage.

All 618 Python tests passed, including touch/Operator entry/back, parent focus,
category rotation, global ownership, saved-page compatibility, shortcut safety,
help/layout and existing saver/brightness checks. CONTROLS.md, README and the
in-app control guide were updated. Native Debian 12 ARM64 build from `a8e7287`
passed all required gates, retaining the existing curvature variant. Installed
release: `4e44ae5978c53dc7e6b6131fd817b90a45149b498e8848be9e511868c6cef5cd`.
Installation preserved preferences, recordings and launcher metadata. Physical
instrument protocol checks covered touch/Operator entry/back, parent focus,
category rotation, global scope across focused decks and idle/wake. Native
screenshots confirm both pages fit without moving existing Display cards.
Close/reopen retained the timeout; original preferences, brightness, transport
and focus were restored, including the owner's existing 30-second timeout.
Cutglass remains open under the normal launcher. See VALIDATION.md for scope
and the remaining hand-operated acceptance limits.

## Brightness error recovery and Screen Saver — 2026-12-17

**Implemented, source-built and deployed; instrument-side protocol checks passed;
manual physical acceptance remains pending.**
Cutglass formerly removed a brightness capability on missing/error readback,
then refused edits and never queried it again. It now retains the last known
edit position, permits explicit retries even after an initial capability error,
re-queries errors/missing capabilities and lost replies at two-second intervals,
and restores saved levels when their capability becomes available. Hardware
writes still go through the launcher. Error help/status retain the actual
supervisor reason; unavailable queries are distinguished from failed edits.
On the reconnected physical instrument, the original error did not reproduce
after reopening. Launcher-owned brightness writes/readbacks passed at 20%, 80%,
minimum and maximum, plus Operator adjustment, without changing screen brightness
or logical lamp states. This verifies recovery and actual hardware output access;
the original hardware-side cause remains undiagnosed. Launcher PWM configuration
checks and stock OS files remain unchanged.

Global DISPLAY / SCREEN SAVER / ACTIVATE AFTER implements OFF (default), 30 seconds,
1, 3, 5, 10, 15, 20 and 30 minutes, shared/autosaved/reset with global settings.
The saver paints black without changing backlight/LED settings or audio.
Touch/panel input and meaningful analog movement wake it; wake gestures are
consumed through release/cancel. Held controls prevent sleep; ADC noise and
brightness replies do not count as activity. Guide, Settings help, controls
reference and README describe the new section. Native Debian 12 ARM64 build
from source commit 9058c62, including the retained curvature variant, passed all
615 Python and required native gates. Earlier installed release, superseded by the Display subpage update above:
`a85b4407c1d2856e18a8c45e6c936945bbf7ba3668c0b6443ace74b23b9a8144`.
Installation preserved preferences, recordings and launcher metadata.

Validation: see [VALIDATION.md](VALIDATION.md) for instrument-side timeout,
black-frame, wake, audio-counter, persistence and restoration checks. Remaining:
hand-operated panel/touch acceptance, visible LED brightness/flicker and audible
continuity. If the original LED failure recurs, capture the actual error now
shown in help/status; its application-side edit lockout is removed.

## Five track modes and stopped-cue drift — 2026-12-17

**Implemented, validated and deployed; owner session restored.**
Shift+MAC cycles the owner-selected FORWARD → REVERSE → RANDOM → SINGLE REPEAT
→ REPEAT ALL sequence, in place from performance, Settings and either browser
view. It replaces the former browser target-deck shortcut; normal MAC retains
open/close behavior. The browser header shows mode/WAIT/ERROR, with brief order
feedback outside it. Settings TRACK ORDER uses the same five modes. The first
three disable repeat; repeat presets use forward order. Saved independent
repeat/order combinations remain compatible and are shown explicitly. Global
mode applies to both decks, retaining independent transport, playlists, shuffle
seeds and track identity/offset where possible. Pending browser selection is
retained and policy adoption waits for record release. Modals/guide inspection
block the shortcut; duplicate downs and releasing Shift first are safe.

The reported cue issue was clarified as Preset recall after scratching/Play.
A physical protocol probe found that the cue coordinate remained valid and the
recall initially landed correctly, but residual scratch momentum then carried
the stopped head away (one sample was 5,548 source frames off cue). Native recall
now clears queued/held/release motion and resets residual platter/record velocity
when stopped; running transport continues at platter speed. Captured UI gestures
are cancelled so later movement/lift cannot re-inject stale motion. Invalid
recalls leave active gestures unchanged. Non-persistent status cue metadata
distinguishes saved validity/coordinates from later head movement.

The full native Debian 12 ARM64 build, audio/controller/file gates and all 606
Python tests pass with the retained curvature build variant. The new native cue
regression fails the prior implementation and passes the fix. Final Python/help
and session integration checks pass. On the real GR-2, isolated protocol checks
passed the five-mode cycle, single/all repeat boundaries, transport preservation,
Settings/browser behavior, modifier ownership, modal rejection and held-record
policy deferral. In the final cue probe, stopped LIVE heads stayed exactly at
the cue after signed 0.5x/2x scratches, Play/Stop and recall during a held stroke;
a later finger lift did not move the head. FILE stopped recalls also had zero
sampled drift. Running playback continued. Reported xruns stayed zero, owner
preferences/entry were restored, and playlists stayed unchanged. These are
native-coordinate/protocol checks, not owner listening/ergonomic acceptance or
post-DAC fidelity measurements. FILE cue invalidation when rebuilding the record
timeline remains the existing policy; this fix addresses residual recall motion.

Installed runtime identity:
`e66840f052f63fdcc33ce8f8024d36e529caf55a6907c6da37631d612641c24c`.
Retained artwork is unchanged. See the dated evidence in VALIDATION.md.

## Bookmark OPEN / DELETE confirmation and parent rows — 2026-12-17

**Implemented, validated and deployed; owner session restored.**
BOOKMARKS now has only OPEN and DELETE BOOKMARK on its bottom bar. The file-view
footer remains exclusive to FILES. OPEN visits the highlighted saved path, like
tapping its row. The last highlighted bookmark remains selected when Operator
moves onto an action, so both footer buttons keep an explicit target.
DELETE BOOKMARK opens a path-specific confirmation, default NO, independently
of ASK BEFORE LOAD. YES removes only that saved shortcut; cancellation leaves
it intact and the directory/playlist is never deleted. Existing Shift removal
shortcuts now also confirm. Empty-list actions do nothing. Preset load/append
is ignored in BOOKMARKS; MAC and FILES retain close/return navigation. Help and
the complete control reference are updated.

Every file folder now starts with a `..` parent entry, including while loading,
when empty/unreadable and at `/media`. It matches PARENT and cannot escape
`/media`; SELECT ALL ignores it and BOOKMARKS never includes it. Loading/error
feedback stays below the listing so the parent row remains clear. BOOKMARKS
shows its bookmark count instead of the pending FILE selection count.

All 597 Python tests and native session pipeline checks pass, including the
two-action footer, retained target during action focus, OPEN equivalence,
confirmation default/cancel/frozen target, empty lists and unchanged loading.
Verified installed runtime identity:
`1cca608cee2571d86541ee1eac7f7a9d53f36834410d64552e0813be268cbe3c`.
The installer preserved owner data/preferences and launcher metadata; artwork
and native engine inputs are unchanged. Isolated protocol-driven checks on
the real GR-2 passed OPEN by touch/Operator with retained row target, default-NO
and touch-NO cancellation, YES deleting the exact shortcut, Shift shortcut
confirmation, Menu cancellation and confirmation with ASK BEFORE LOAD disabled.
The folder and both fixture playlists remained intact; the removal autosaved.
First-row `..` navigation worked up through each parent and stopped at `/media`,
matching PARENT. Instrument images showed the first parent row, only the two
bookmark footer buttons and the confirmation dialog within 1024x600. Reported
xruns stayed zero. Owner preferences and entry were restored. These are rendered
fit and protocol checks, separate from manual finger/button acceptance and audio
fidelity. See VALIDATION.md. This supersedes earlier bookmark footer/deletion
behavior and installed identities below.

## Browser navigation buttons and separate bookmark action — 2026-12-16

**Implemented, validated and deployed; owner session restored.**
FILES and BOOKMARKS are grouped top-bar navigation buttons with a persistent
accent underline on the active view. FILES is selected by default; clicking
an already-selected navigation button retains its view/cursor. Selecting a saved
path opens its folder and selects FILES. Labels stay fixed under Shift.
ADD BOOKMARK is a separate right-hand top-bar action, visible only in FILES;
Shift labels it REMOVE BOOKMARK and removes the current folder's shortcut.
Shift+BOOKMARKS in its active list and Shift+row/Operator retain deletion.
The hidden add action is excluded from drawing, touch and Operator navigation.
Pending file selection, shared saved paths and target-deck behavior are retained.
Help and the complete controls reference describe the new grouping and labels.

All 591 Python tests and native session pipeline checks pass, including selected
navigation behavior, repeated clicks, active-state/text bounds, add-action
visibility/inertness and the existing bookmark and file-load ownership checks.
Verified installed runtime identity:
`bdf3668f9598efc06420cb0c6a166598a8e9c530504fe76283c9607733730b48`.
The installer preserved owner data/preferences and launcher metadata; artwork
and the native audio engine are unchanged. Isolated protocol-driven checks on
the real GR-2 passed navigation/default/repeated-click behavior, separate add,
hidden-action inertness, bookmark opening back to FILES, retained pending
selection, Shift deletion and default FILES on browser reopening. Playlists
were unchanged and reported xruns were zero. Instrument images confirm the
grouped navigation, active underline and separate action fit 1024x600. Owner
preferences and entry were restored. Manual finger/button acceptance remains
separate. See VALIDATION.md. This supersedes the earlier bookmark header labels
and installed identity recorded below.

## Shared folder bookmarks / favourites — 2026-12-16

**Implemented, validated and deployed; owner session restored.**
The browser header offers BOOKMARK for the current folder and FAVOURITES for
quick access to saved paths. Selecting a favourite opens its filesystem folder
without changing the pending file selection or playlist. Bookmarks are shared
between both decks, keep insertion order, deduplicate and autosave with normal
preferences. In the list, FAVOURITES becomes FILES to return to the last folder.
Shift+BOOKMARK removes the current/highlighted bookmark. Shift+FILES in the list
removes its highlighted entry; Shift+row/Shift+Operator push also removes rather
than opens. Only the shortcut is deleted, never the folder or its contents.

Missing drive paths remain saved, report unavailable when opened and can still
be removed. Every bookmark open revalidates the `/media` boundary. The browser
retains favourites mode, cursor and pending file selection on deck retargeting.
Header keys are also reachable with Operator after the existing footer actions.
Press-time modifiers and bookmark ownership are retained; changed-candidate,
view-change and input-loss paths cannot apply a stale deletion. Help and controls
cover the shared scope, entry/exit, Shift actions and unavailable-drive behavior.

All 589 Python tests and native session pipeline checks pass, including native
session preference save/reopen, both browsers sharing one store, scan/list races,
path filtering/revalidation, missing paths, scrolling, touch/panel ownership,
held feedback and browser target changes. Runtime identity:
`e01973a1caf361f4ac6dd4f3d4d5d54e555af776cc84bd469be830a344e047c3`.
The verified update preserves owner data/preferences, launcher metadata and the
retained artwork/native engine. On the real GR-2, protocol-driven checks using
isolated synthetic folders/preferences passed add/deduplicate, quick access,
opening both paths, selection retention, shared-deck retargeting, Shift deletion
with both header keys and Operator, and autosave/reopen. Deletion was persisted;
playlists stayed unchanged and reported xruns were zero. Instrument screenshots
showed the header/list within 1024x600. Owner preferences and entry were restored.
These are protocol-driven instrument checks, separate from manual finger/button
acceptance; missing-drive and changed-symlink cases were software-tested. This
is the latest installed identity; earlier installed-build records below are
historical. See the dated evidence in VALIDATION.md.

## Browser selection clearing and explicit append — 2026-12-16

**Implemented, validated and deployed; owner session restored.**
CLEAR SELECTION restores the old deselection behavior and leaves the playlist,
queued/pending loads and playback alone. LOAD replaces the target playlist;
holding Shift changes its label to APPEND and adds files instead. Touch and
physical load actions retain their press-time Shift state. Confirmation freezes
both the ordered paths and operation and names replacement or append explicitly.
Preset loads normally and appends with Shift in the browser; Shift+Operator push
appends when LOAD is focused and remains parent navigation elsewhere. MAC closes
the browser; Shift+MAC still retargets it. Help and controls are updated.

All 573 Python tests and native session pipeline checks pass. Runtime identity
`5bf02c81349aed21e85808a7ea8fa3fc7015b47ef9600803c21eda241190f407`
is installed with owner data/preferences and launcher metadata preserved. Native
engine and artwork inputs are unchanged. This supersedes the earlier append-only
LOAD / destructive CLEAR PLAYLIST behavior and installed-build claims below.
Instrument protocol checks with isolated files passed deselection without playlist
changes, append, replacement and press-time modifier/confirmation ownership.
The other deck was unchanged and reported xruns stayed zero. Owner preferences
and entry were restored before reopening. These checks use the real instrument
through its launcher feed; owner-operated shortcut acceptance remains separate.
See the dated validation entry.

## Input selector opening and browser target shortcut — 2026-12-16

**Implemented, validated and deployed; owner application restored.**
In performance, Shift+Operator push opens this deck's persistent input selector
at its current source. Releasing the opening push does not apply or switch inputs.
It cancels a pending track draft. Plain turn/push then selects/confirms as before;
Shift+turn remains available. An already-visible input selector retains push
confirmation. Settings/browser Operator behavior is unchanged.

While the file browser is active, Shift+MAC toggles its target deck, preserving
the folder, cursor and pending file selection. The DECK label identifies the
destination for LOAD and APPEND. Held browser actions are cancelled;
duplicate held presses do not toggle again. Load confirmation blocks target
changes. Outside the browser, Shift+MAC opens it normally. Normal MAC closes it.
Help and the complete controls reference describe both changes.

All 570 Python tests and native two-deck session pipeline checks pass. Runtime
identity `41af4ae2608c2a98f0d857bc7bc7a96423e22274c4139a505fa7c4ac1686e9c1`
is installed; installer inventories verify owner data/preferences and launcher
metadata preservation. Native engine and retained artwork are unchanged.
The earlier deferred test/deploy request was superseded by the owner's request
to deploy these two fixes together. Instrument protocol checks passed input
opening/confirmation, three browser target toggles with selection retained,
correct-deck loading, duplicate-press suppression, modifier-release ordering,
confirmation blocking and ordinary browser close. Isolated test data was used;
owner preferences and entry were restored. These are protocol-driven checks on
the real instrument, not hand-operated shortcut acceptance. See VALIDATION.md.

## Operator detents and input chooser ownership — 2026-12-16

**Implemented, tested and deployed; owner-counted detent check passed.**
Shift+Operator opens input selection. Once this deck's source chooser is visible,
plain Operator turn selects and plain push confirms its press-time candidate.
Operator can take over a timed source popup and makes it persistent until
confirmation, including while push is held past the timer. A failed route remains
unchanged and keeps the chooser open. Hidden/expired or another deck's readout
does not capture this deck's Operator. Turns during a held push, input loss and
view/deck changes invalidate confirmation.

The missed-click fix belongs to the launcher: commit `90d3909` samples the panel
independently of UI/ADC/mixer work, preserving the decoder's four transitions per
step, direction and source timestamps. On the physical GR-2, the owner's counted
10 clockwise + 10 counterclockwise pass yielded 9 + 10 before and 10 + 10 after,
with zero invalid Operator transitions after the change. This finite slow-click
pass does not establish every speed/load combination. Cutglass applies no event
multiplier. Non-persistent per-deck operator_motion counters expose received
events, normalized net steps and absolute travel for diagnostics only.

All 567 Python tests and native session integration checks pass. Instrument
protocol checks cover plain selection/push, press-time ownership, rejected-route
retention, timed-preview hold/release and scratch playback with zero reported
xruns. These are separate from the owner's actual knob count and do not establish
analogue audio fidelity. Installed runtime identity:
`2e6cca5d03eaa67890a3f900776bafe1f876879186343a5212d07a58f2626657`.
Playlists/preferences and launcher metadata were preserved. Temporary launcher
phase tracing is disabled; both decks are stopped and the application is ready.
See the dated [validation record](VALIDATION.md).

## Browser and Settings workflow cleanup — 2026-12-16

**Implemented, validated and deployed; manual UI acceptance remains open.**
PHONO remains an additional tone choice beside DIGITAL and PHONO II, per owner
preference. Settings cards drop repeated scope badges. OVERLAY OPACITY moves to
GLOBAL / DISPLAY with the same shared scope, saved value and RIGHT7 shortcut.
ZOOM-INDEPENDENT TRAVEL names the former zoom compensation setting; its saved
key, MOD behavior and next-grab law are unchanged.

The browser stays in `/media`, with saved outside paths clamped there, parent
navigation stopped there and symlink escapes hidden/rejected. New file selections
are rechecked before append. This is a browser boundary, not an OS sandbox.
SELECT ALL selects the current directory. The later explicit-append update
above supersedes its original LOAD/CLEAR behavior: CLEAR SELECTION only deselects,
LOAD replaces, and Shift+LOAD appends while retaining position/motor state.
CLOSE discards pending selections. Opening the browser/MAC clears prior popups
and creates no new one. Touch rows/actions and matching panel action buttons
highlight independently while held; cancellation, input loss and modal/view
transitions clear held feedback.

See [the controls](CONTROLS.md#ordered-file-browser) and the dated validation
entry for test scope and acceptance limits.

The native build/audio/controller checks, all 561 final Python tests and
file-worker/session integration checks pass. On the real GR-2, an isolated
protocol-driven workflow verifies the media root, Operator navigation, no MAC
popup, held highlight, append, close, clear and reload with no underruns. Native
frames confirm the Display opacity card and held feedback. Owner entry and
preferences are restored and playlists retained. Human-finger alignment and USB
hot-plug behavior are not newly certified by these checks.

Final release: `7f9a94504ad2249212fd0de5259400e6fc3b0dfd47f6c8574c59ddb09e490a0d`.
The instrument is available in Cutglass with both decks stopped and supervised
launcher/stock return preserved. [Detailed evidence](VALIDATION.md#media-browser-and-settings-cleanup--2026-12-16).

## Hand-follow A/B, pickup naming and transient audition — 2026-12-16

**Implemented, fully built, physically checked and deployed; listening/feel acceptance remains open.**
VINYL / HAND FOLLOW adds independent per-deck CURRENT (default) and experimental
OBSERVER, latched on the next grab and included in autosave/copy. OBSERVER fits
source-time angular coordinate cells, estimates slow travel/curvature and
refines unplayed endpoints within their cells. It retains the bounded playback
trajectory and existing release estimator. Missing metadata uses CURRENT.
It is not a joint 2D finger observer or a sensor-cadence change.

ACCURATE is now PHONO II; saved names migrate without changing its DSP. PICKUP
Help briefly distinguishes clean DIGITAL, speed-sensitive PHONO and PHONO II's
loaded cartridge/20 Hz coupling. Renderer/artwork are preserved. The source
includes an original dry 90/110/130 BPM break and isolated drum generator for
transient-rich audition material.

The native Debian 12 ARM64 build passes 556 Python tests, C and integration
suites, the original CURRENT regressions, OBSERVER motion checks and 216
screen-limited comparisons across zoom, compensation, scratch response, radius,
tracker and prediction choices. Both modes retain fastest small-stroke limits:
13 comparison-budget exceedances occur at 8 Hz, documented rather than treated
as perceptual acceptance. Steady 0.005×–0.1× fixtures improve with OBSERVER;
0.25× and fast results are mixed. CURRENT remains the baseline/default.

Both modes pass 46 combined known-signal/contact/reanchor checks on the physical
instrument with no underruns. Twelve additional short-arc configurations retain
PCM transfer/position continuity, while their speed-change comparisons are mixed
and retain sharper braking in some configurations (including OBSERVER regressions). These are protocol-driven runtime/accepted-PCM
checks, not a sensor calibration or analogue turntable/listening comparison.
See [detailed results and limits](VALIDATION.md#hand-follow-ab-and-phono-ii--2026-12-16).
Further work remains on fast short strokes, joint contact reconstruction,
release estimation and measured human/analogue latency and feel.

Final release: `ce649443f67a6d359bacc2a600a6cccb9996e38cd374ef791f5eac42055d3380`.
Its runtime/artwork match the physically measured build byte-for-byte; only
the final test/source provenance differs. Six generated drum tracks are loaded
on both decks: 90/110/130 BPM dry breaks and isolated kick/snare/hat material.
Decks 1/2 are cued to the 90/110 BPM tracks and stopped; CURRENT remains selected
on both, with existing DIGITAL/PHONO II pickups retained. Final transient
playback/scratch smoke checks complete without underruns. Other preferences,
recordings and launcher metadata are preserved. The instrument is available.

## Sparse slow-stroke repair — 2026-12-16

Historical deployed baseline; superseded by the hand-follow comparison above.

**Implemented, fully built, physically checked and deployed; listening/feel acceptance remains open.**
Actual cell-scale source time now survives both the Python estimator and native
queue: neither turns quiet gaps into short bursts. First anchors and policy
handoffs land at the declared 28 ms timeline, avoiding the permanent cold-start
and reversal delay found during expanded testing. Sparse continuation activates
only after a confirmed monotone run; reversing gestures return to the responsive
queue. Tight cell bounds trigger braking before the edge rather than a velocity
clip. Lift, reanchor, cancellation and contacts remain independent per deck.

STABILIZED reduces kinematic model noise at low speed while retaining the
original fast-stroke ceiling and cell bounds. Prediction requires coherent
reports above 0.5x and leaves slow strokes unchanged. The shared near-zero fade
finishes at 0.002x rather than 0.02x. PHONO and ACCURATE retain their separate
pickup models; controls, renderer and artwork are preserved.

The full native Debian 12 ARM64 build passes 553 Python tests, C suites and
controller/decoder/session integration checks, including 196 slow-motion replays
(36 steady signed cases and 160 reversing sweeps, both tracker choices and
prediction states, with starts from rest). Dedicated C cases cover long source
time, fixed startup deadlines, tight stops, turns, release, cancellation,
reanchor and acceleration handoff. The default 28 ms policy passes all 40 queue
comparison cases; 24/20 ms variants still fail quality gates and remain unused.

In the committed 0.01x fixture, rate RMS error falls from 0.01804x to 0.00259x;
stationary time falls from 73.4% to zero. At 0.05x, RMS error falls about 42%.
These are declared software trajectories, not a sensor calibration or proof of
real-vinyl fidelity. Sensor-cell uncertainty, the slow estimator's response
tradeoff and physical listening/feel acceptance remain explicit limitations.
See the dated [evidence](VALIDATION.md#sparse-slow-stroke-repair--2026-12-16).

Final release: `2a0559a1216b712a3a29b808354e3221da25602baef4a8648ac29f0b8eaa4180`.
All 23 combined checks pass on the real GR-2: three fast pickup checks,
18 slow OFF/ON cases, a slow-to-fast reanchor/stop and independent five-to-four
contact tracking. No audio underruns occur. The 0.01x physical cases have no
repeated stops; every mode produces nonzero output matching its known-signal
reference. Owner entry/preferences are restored. Final packaging changes only
test provenance from the physically tested build; runtime code/assets match
byte-for-byte. The instrument is available. Preserve the immutable retained
baseline and prior comparison releases.

## Slow-scratch regression audit — 2026-12-16

**Historical investigation; superseded by the repair above.**
The owner reports poor slow scratching in every pickup mode. The comparison
completed 96 device-free history/long-gap-policy replays and 36 prediction-ON
replays. Seven native-engine revisions from `0b33c3f` through `a292514` received
identical commands from the current controller and a fixed quantized fixture.
These isolate engine changes; they are not full historical-UI or hardware tests.

With prediction OFF, the retained baseline, ACCURATE addition and latest fixes
behave essentially identically in the six tested steady-speed cases. The
long-standing slow path is poor: at a declared 0.01x forward speed, its read head
is stationary about 76.5% of the evaluated time and bursts up to about 0.0978x.
The >50 ms gap rewrite dates to `82bd6d5` on December 12. It can compress sparse
slow movement into short bursts. Removing that rule alone is insufficient and
causes a worse peak in another case; an unqualified rollback is not justified.

Experimental prediction, introduced in `f2743e1` on December 15, makes several
slow cases worse. In the 0.1x case, current prediction-ON rate RMS error is about
0.0444x versus 0.01418x OFF and includes false reverse motion down to -0.1162x.
The latest prediction correction improves several rates over its predecessor,
but one 0.25x fixture's rate error is about 5.9% worse; it is not uniformly better.

Prediction was ON on the instrument. It has now been switched OFF through the
supported Settings path, preserving pickups, sources, transport and other sound
parameters, and restoring the view. No new runtime was installed. This is a
mitigation; slow tracking is not fixed or accepted. The GR-2 is available.
See [evidence](VALIDATION.md#slow-scratch-historical-comparison--2026-12-16).
Next: add slow/change-only trajectory-quality gates, then address sparse movement
and pauses together without reintroducing fast-start, stop or reversal defects.
Signal-transfer passes at generated read-head positions do not establish faithful
slow finger tracking. Commit this investigation separately and refresh the
source-only export; retain the existing immutable releases.

## Audible scratch crackle follow-up — 2026-12-16

**Reproduced faults corrected and deployed; native and finite physical signal checks pass; listening acceptance remains open.**
The owner reports crackles while scratching in DIGITAL, PHONO and ACCURATE.
The prior zero-underrun result did not establish clean sound and must not be
presented as listening acceptance. Both decks had experimental prediction ON.

Replaying seven recent physical-input gesture sequences reproduced prediction
correction-speed steps of about 0.75--2.08x per sample. A source correction now
smooths prediction velocity as well as position, and pairs current source
position with its actual forward step for signed pickup velocity. Generic
regressions reject the preceding algorithm and pass the new one; measured base
anchors and prediction-OFF behavior remain unchanged. The full native build and
sanitizer checks pass. See [model](MODEL.md#prediction-correction-continuity--2026-12-16)
and [validation](VALIDATION.md#scratch-crackle-prediction-velocity-and-state-alignment--2026-12-16).
Installed final release:
`08bfe4fa9ff5b4dc325cbda8da1657ab8a3550daef14d631a5db38988a315557`.
The first corrected physical retest removed all position/speed inconsistencies
but retained one sharp DIGITAL stop. A separate generic regression then exposed
nonzero arrival velocity into a refined stationary span. The final candidate
brakes into such spans, including when their raw reports differ, and preserves
opposing tangents. The full pinned native build, extended prediction/flat-span regressions, negative
controls and sanitizer checks pass. Nine physical application-feed windows show
zero source-step/velocity inconsistencies and no new underruns. One first-window
DIGITAL stop remains in that motion evidence; its captured PCM was silent at
the stop, so it is not evidence of an audible click. It is not discarded.

An isolated generated-tone test then checked actual accepted-output PCM during
scratching in all three modes: maximum error about 3.87e-5 full scale against
the declared model, with zero new underruns and explicit nonzero-signal checks.
The initial short-file fixture reached its end; the corrected long/looping run
passes. These checks cover model transfer rather than post-DAC output, independent
finger truth or reference-turntable equivalence. Owner listening remains open.

The original application entry and preference hash were restored after isolated
testing; personal playlists/recordings were not used as test inputs or backed up.
Cutglass is reopened and available. Completed source/validation are committed
together and the source-only export is refreshed.

## ACCURATE pickup A/B — 2026-12-16

**Implemented and installed; owner reports scratching crackles across all pickup
modes; follow-up above. Finite workflow checks are not sound acceptance.** Settings / DECK / VINYL / PICKUP adds ACCURATE beside
original PHONO and DIGITAL, saved independently per deck. The added linear
loaded-MM circuit and IEC replay coupling use eight-times oversampling. PHONO,
touch motion, motor behavior, fader mapping, original renderer and its retained
curvature build variant remain available. No cosmetic redesign is resumed.

See [research/model limits](PHONO_RESEARCH.md), [controls](CONTROLS.md) and
[validation](VALIDATION.md#accurate-pickup-research-and-comparison-mode--2026-12-16).
The complete native Debian 12 ARM64 build, 552 Python checks, native circuit/
controller/cache/session suites and sanitizer checks pass. Physical single-engine
CPU measurement and protocol-driven two-deck playback, five injected contacts/
independent release, mode editing and reopen/persistence checks pass with zero
new underruns or audio errors in that finite run. Injected gestures bypass the
physical sensor and switches. Reference-turntable matching, post-DAC output and
owner scratch/listening acceptance remain unverified.

Initial A/B release (superseded by the crackle follow-up above):
`384724c6f3237e32c7fbbd56c10af6ef07b832f79506c5180b6f89f275d51cb4`.
All renderer/art files match the retained baseline; only the audio library, four
control/help modules and build provenance differ. Installation preserved data,
preferences and launcher metadata. Tests restored original PHONO choices,
performance parameter values and pre-test transport states. The app is reopened
and ready. Completed source and this record are committed together; the usual
source-only export retains build files/licenses. The retained baseline below
remains the immutable rollback reference.

## Retained rollback baseline — 2026-12-16

**Historical retained baseline; preserved for rollback after the audio update above.** Annotated tag
`gr2-retained-2026-12-16` identifies runtime source commit
`5f46b64093febbd92158b31b0fd2e9ea8db0448a`. At that baseline the installed release was
`58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53`.
Read-only inspection verified all 389 installed runtime manifest files and all
468 application/build-tool/test/optional-renderer source files against that
commit, with zero mismatches. Rebuild this retained variant with
`bash build.sh --curvature-review`; omitting that flag selects the different
normal-build material path. That baseline verification installed no new build and changed no preferences.

The tag retains the approved controls and current BAUHAUS/lamp fixes, including
the installed earlier option 3 surface response. Later browser studies remain
unaccepted; ray tracing is rejected and paused. This baseline does not imply
final vinyl appearance acceptance. The tagged source includes historical unused
preview files; they are not selected by the retained runtime build. Full source
provenance also hashes those preview files, so the tag's source archive is an
implementation baseline, not a claim of identical whole-archive provenance.
The subsequent main-branch commits document the paused experiments and baseline.

## Owner paused redesign; retain current GR-2 build — 2026-12-16

**Paused at owner request. Ray-traced appearance rejected.** The owner sees no
useful visual progress and asks to keep the build currently on the GR-2. The
offline bake and ray-traced viewer have been stopped. No ray-traced or subsequent
browser curvature study has been installed. The retained physical runtime is
`58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53`,
with the approved buttons and latest BAUHAUS/lamp fixes. A read-only release
check confirms that identity. This is a pause, not final vinyl acceptance.

The genuine Mitsuba source is archived in [Git](https://github.com/patois/cutglass-gr2/tree/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-raytrace) with a rejected /
incomplete status. The stronger pair's 108 native-resolution hybrid frames
finished; gentle and flat sequences were interrupted. Geometry, camera, fixed
light and pixel-preservation checks passed; a complete browser/animation
validation was not performed. Generated frames and engine binaries are excluded
from source commits/exports. Do not resume rendering or integrate these studies
until the owner explicitly requests further work.

## Assembly fixes and revised reflection-contour study — 2026-12-16

**Assembly fixes implemented and installed; owner appearance acceptance pending.**
Current physical review runtime:
`58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53`.
This supersedes the installed-build claim in the historical section below.
BAUHAUS Deck 2's upper control-column rule and blue boundary are raised to match
Deck 1's control-column rule. Its approved cap faces/ink are unchanged; their
chassis surround is recomposed. All 36 lamp assemblies use source-registered
aperture positions, fixed rim illumination and rotating strobe samples. The
legacy baked lamp is removed before that replacement, with bounded startup
lookups and no extra GPU batch/texture. Audio/control mappings are unchanged.

551 Python tests and required native ARM64 gates pass, including 864 lamp cases
and 2,160 optional curvature cases. Physical protocol checks cycle all 18 schemes
in both qualities and capture both decks; all report zero output underruns.
Captures include the actual corrected BAUHAUS, ARCADE and 8BIT assemblies.
Matched before/after timing and the post-restart repeat are recorded in
VALIDATION.md: FULL is roughly 41–43 FPS after restart in these contexts,
with zero output xruns and about 0.4–0.9 ms higher p95 frame time. Initial
faster results did not repeat; no performance gain is claimed. These
checks do not establish owner visual approval or manual finger verification.
Targeted physical protocol checks also pass both-deck cap hits/releases and
independent peer holds after cancellation in BAUHAUS, ARCADE and 8BIT. Final
device state is 8BIT / FULL, combined view, Deck 2 selected, both playing,
with zero contacts.

**Revised option 3 remains an isolated, unaccepted native-rendered study.** The
owner still finds the installed vinyl response too subtle. The browser study in
[demos/vinyl-lighting-v4/groove-study.html](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v4/groove-study.html)
compares the previous option 3 against localized gentle edge lift and actual
normal/half-vector redirection of the same empirical reflection field. The
0–1 mm assignments, flat centre, original materials, labels and calibrated
geometry remain. It is not a measured PVC BRDF or stylus simulation. All 2,160
native cases pass; lossless browser checks cover both qualities, three sizes,
black vinyl and signed/stopped motion. Owner review of visible contour movement
is required; numeric differences are not appearance acceptance.

The original all-theme browser's lossless checks now pass all 18 stopped schemes,
representative forward/reverse/scratch playback in both qualities, responsive
layout and stopped stability without script errors. The revised viewer's full
native canvas matches its source PNG byte for byte. Historical H.264 clips are
not used by either default motion viewer.

## Option 3 physical review and preview-quality correction — 2026-12-16

**Device review explicitly requested; appearance not accepted.** The owner says
the response is generally much too subtle and wants each record's bend angle /
location informed by actual vinyl. The exact existing all-theme proposal is now
packaged as an optional native source build; further visual revisions remain
separate studies. Initial physical review runtime (superseded above):
`295fe652c5491fac79a01789d679400a05ee268eaaf5ef0327276643c37f9744`.
RISOGRAPH/FULL, combined view, both playing: Deck 1 has the assigned 1 mm lift,
Deck 2 0.5 mm, with distinct profiles. Both comparison options remain immutable.
Preferences, recordings and launcher metadata were preserved. No stock mount
was changed. That initial review was subsequently superseded by the assembly-fix audit above.

The optional renderer uses the same source, profiles, native function and atlas
as the browser proposal. The main core library is byte-identical to option 2.
550 Python tests and required native ARM64 gates pass, including 2,160 curvature
cases. Reported output underruns remain zero. Native curvature arrays are
84,934,944 bytes plus 1,092,072 bytes of separate prepared field/geometry tables;
this is a measured cost, not performance or final appearance acceptance.

Owner also reports SILVER/CLUB label degradation and rejects quality loss.
Lossless native label interiors are byte-identical between options 1/3 for
SILVER, CLUB, CLASSIC, PAPER and NOIR. The presentation path used compressed /
subsampled lower-rate video. Replace that with lossless native PNG-frame playback
on one shared 108-angle timeline and native-width inspection; never reduce label
or material fidelity as a shortcut. Browser/source checks are recorded separately.

An image-creation study in
[demos/vinyl-lighting-v4/art/ARTWORK.md](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v4/art/ARTWORK.md)
uses actual pressing-plant/renderer references and a high-effort photographic
brief. It illustrates more readable curvature-directed material reflection;
it is not the deployed record texture, an instrument screenshot, or proof of
physical correctness. Next: owner assesses the device and the separate study;
refine true per-record bends and specular response without exaggerated lift.

## Researched all-theme option 3 lift preview — 2026-12-16

**Implemented as an isolated software preview; awaiting owner review.**
[All-theme viewer](demos/vinyl-lighting-v4/README.md) extends option 3 across all
18 schemes and both decks. Options 1/2 remain unchanged; the instrument stays
on option 1. Research distinguishes a vendor's 0.1–1 mm mild-warp category from
2 mm manufacturing tolerance and a different supplier's 0.5 mm flatness limit.
No population average/common maximum is claimed. The selected mild-range ceiling
is 1 mm, with seven levels down to flat across 36 explicit profiles.

Every nonflat pressing has distinct shape balance and radial progression.
Millimetre heights, seated centre, actual shape normals and one stationary scene
light are preserved, with both quality/black modes and crisp pixel sampling.
2,160 native actual-map cases pass, plus all 36 geometric envelopes. All 324
matched visual clips and 18 paired galleries are generated. Browser checks pass
all schemes, selected motion/quality combinations, flat reference, stop/negative
angle and responsive views. Native array storage increases to 84,934,944 bytes;
this is a measured preview cost, not an approved instrument budget.

Next: owner reviews the distributed lift under the single light. Device
integration, hardware performance/memory and physical tracking/playability are
unverified. [Research](demos/vinyl-lighting-v4/RESEARCH.md) and
[validation](VALIDATION.md#researched-all-theme-option-3-lift-preview--2026-12-16).

## RISOGRAPH option 3 preview — 2026-12-16

**Implemented as an isolated software preview; awaiting owner decision.** The
owner names the running original-response build **option 1** (`6ec4a523...`) and
the newer shared-light candidate **option 2** (`ba1d9a2b...`). These names and
full identities are preserved in AGENTS.md and
[demos/vinyl-lighting-v3/options.json](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v3/options.json).
The GR-2 remains on option 1; this request does not authorize installing option 3.

[Option 3 RISOGRAPH preview](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/demos/vinyl-lighting-v3/README.md) adds restrained,
record-fixed compound curvature to option 2, using its same single scene light
and distinct blue/red bows, curls and twist. This follows the owner's clarification
that the vinyl should be slightly bent rather than locally pitted; later schemes
must also receive their own per-deck profiles. It perturbs only the
existing light response: no second glare layer, whole-disc wobble or independent
animation. Both quality modes receive it. A native viewer compares actual
application rendering for options 1/2/3 with matched angle, exposure and camera,
including smooth forward/reverse/scratch clips and stopped-angle inspection.
Native checks cover 120 actual-map cases and unchanged geometry/UVs/alpha.
The revised prepared physical shape arrays use 4,718,608 bytes. No option 3
hardware performance, audio, touch or appearance acceptance is claimed.
The current preview now applies the playable-curvature constraint: explicit
millimetre heights, a flat seated centre, nonnegative lift bounded by 0.30/0.22 mm
for blue/red, and normals derived from the same smooth surface. Arbitrary
reflection gain is removed; normalized GGX/Smith shading responds to that normal
under the one fixed emitter. Entirely flat matches option 2 exactly. Numerical
height/slope/45-RPM vertical-acceleration checks pass. This remains a visual
material model, not physical cartridge/stylus tracking certification.
Next: owner reviews the revised millimetre-scale RISOGRAPH preview and flat
reference. Physical stylus tracking remains unverified; broader scheme work or
integration follows the owner’s visual decision. The preceding all-scheme tests below apply
to option 2, not this new option 3.

## Approved paired lighting, controls and popup interaction — 2026-12-16

**Current physical comparison build:**
`6ec4a5230c293c61f0a6ef1f09940fd2946976d1407f2e91bd4b2bac5a1b6a2d`.
At the owner's request the preceding original vinyl response is back, with the
approved buttons and popup settings. RISOGRAPH/FULL, combined view, Deck 2 focus
and both playing states are restored; contacts are clear and output underruns
remain zero. Automated device interactions have finished. The newer candidate
below remains available for comparison and further material-response work.

**Controls/popup work implemented and approved; lighting candidate requires
material-response refinement.** The owner explicitly approved both
the second retained-pressing browser lighting study and the current device build
with new buttons/popup settings. Retained integrated candidate runtime:
`ba1d9a2b545466c1df54bae4ee6a06b33b640f223dace71b7f1eb41c0daaa075`.
The first uniform/CD-like lighting candidate remains rejected. Integrated-device
appearance/feel acceptance is separate from the approved direction. The owner
now reports no visible PERFORMANCE/FULL difference sufficient to justify FULL
and requests the preceding `6ec4a523...` device build for comparison after checks.
Keep the integrated release available; this feedback is not final acceptance.
The missing cue is angle-dependent vinyl unevenness/roughness catching the fixed
reflection. Current albedo motion plus finer sampling omits it. Next lighting
step: prototype restrained per-pressing surface response using the actual signed
record angle, preserving the shared broad light, then obtain rendered approval.
Show the requested preceding-build comparison before changing that candidate.

All 36 original pressing identities retain their actual grooves, grain, colors
and finish. Directional illumination is separated in all color channels, then
each material's own response is registered to one scene emitter with different
incident directions for the two decks. Black variants use their own neutral
pairs. Record UVs follow signed angle; fixed light colors do not rotate or run
on a clock. PERFORMANCE and FULL use the same material/field, with finer FULL
sampling and no extra additive sheen. Pixel sampling/contours remain crisp.
The original 2048px metal platter, spindle and strobe/lamp sampling remain.
All sizes share a bounded 64 MiB atlas plus 1,092,072 bytes of prepared native
arrays; the existing surface and chassis batches are retained. The matched
software startup allocation count falls by 54.69 MiB; driver/peak hardware
residency is unmeasured.

The exact approved released/held faces are frozen as 36 corresponding PNG source
boards. Native clean builds include them by default and decode exact pixels
without resampling. Shared draw/hit bounds preserve complete recesses, rim/case
clearance and usable projected target size. Existing press ownership/cancellation
stays intact. Saved scheme IDs, recordings, installer preference bytes and
launcher metadata are preserved, with immutable preceding releases for rollback.

Settings hold-release consumes the displayed 400 ms hint even without an
Operator turn. Only a short click toggles Settings. Global DISPLAY / POPUP TIME
adds SHORT, MEDIUM (default) and LONG with separate brief/value/detail/error/
browsing times. It saves globally once and does not alter source-route
confirmation/application or the hold threshold. All 13 DISPLAY cards fit with
retained fonts. [Complete values and controls](CONTROLS.md).

All 549 Python tests and required native Debian 12 ARM64 gates pass. Native
lighting checks cover 432 combinations; the actual application artwork path
passes 864 scheme/deck/size/black/quality/button cases, with an explicit guard
against unrelated additive sheen. Browser/geometry checks cover motion and
monitor/camera layouts. These software results do not establish instrument feel.

Matched physical RISOGRAPH, combined view, 12-inch records and HORIZONTAL
STACKED monitors: PERFORMANCE 59.92 → 59.79 FPS; FULL 52.19 → 45.22 FPS.
Reported output underruns remain zero. FULL's cost increase is documented,
without silently lowering the approved appearance. These are finite rolling
telemetry samples with matching saved scene/camera/playback context, not identical
source frames/angles, latency/fidelity or endurance acceptance. Physical launcher-feed checks passed all 18 schemes in both qualities, including
all four cap hits/releases and independent opposite-deck cancellation, with zero
reported output underruns. Manual physical feel and integrated-device appearance
acceptance remain open and are recorded separately in [VALIDATION.md](VALIDATION.md#approved-retained-pressing-integration--2026-12-16).

## Historical first physical candidate preview — 2026-12-16

**Device review authorized; appearance NOT approved.** The owner says the new
pressings often look like CDs, currently prefers the preceding RISOGRAPH vinyl,
and finds the retro pressing no longer fits its scheme. Each scheme and each
deck must keep its own surface character under coherent lighting. AGENTS.md
records that feedback; no material revision was silently applied before showing
the existing candidate in motion.

Historical review checkpoint: an optional source-built review package was installed:
`571e72e055385cd3354f0b2189753e07a2b2a34ab954387933c99f9bf9588f3b`.
The preceding `618e20122e73418d8f47ec4bae17a3d27be5f022e212e585b978b0e4a9b36b15`
release is retained for an atomic rollback. The app ID, data paths, recordings,
preferences and launcher entry are preserved. At that checkpoint normal builds used
the preceding renderer; the explicit `--visual-review-assets` option enables the
candidate without creating a saved preference. This is review integration, not
final design approval or release acceptance.

The candidate is connected to the live record angle, quality/black controls,
per-deck chassis and FWD/REV hit bounds, with independent contact handling left
in the existing router. Its Settings previews use the same surfaces. Native
Debian 12 ARM64 compilation, all 540 Python tests, required native gates and the
432 candidate combinations pass. The physical installation verifies the runtime
manifest and unchanged recordings/installer preferences/launcher metadata.
Current selection and transport were restored for owner review.

Finite readings with both decks playing reported PERFORMANCE 59.58 FPS and FULL
41.43 FPS, zero reported output underruns. Earlier pre-install readings were
59.94 / 54.89 FPS; complete identical scheme/source-file/camera context was not
retained in those summaries, so these are not a controlled acceptance comparison.
The FULL candidate remains unoptimized and needs investigation before acceptance.
Its tracked texture payload is 150,029,312 bytes, with 11,523,600 bytes
of native lighting corners. The former atlas-derived status field says layered;
the explicit review flag and 5,214/13,854 surface counts identify the actual
single-batch candidate path. [Evidence](VALIDATION.md#physical-visual-review-installation--2026-12-16).

**Next step:** let the owner review the live candidate first. Then retain,
revise or revert it according to feedback, emphasizing vinyl rather than CD
material and preserving RISOGRAPH/retro/per-deck character. Broader all-scheme
physical checks, strict matched cost comparisons and final fidelity/gesture/
listening acceptance remain open. No new appearance is declared accepted.

## Eighteen-scheme lighting and held controls — review candidate, 2026-12-16

**Historical prototype checkpoint. New isolated implementation and rendered
review prepared; final integration and owner acceptance pending.** This resumes
the previously postponed FWD/REV work and supersedes the older deferment below.
At this checkpoint the installed runtime remained the SUGAR housing build.
The later owner-requested physical review above supersedes this deployment status.

[demos/appearance-redesign](demos/appearance-redesign/README.md) contains the new
native lighting candidate, offline asset preparation, full image-created
released/held cap and recess artwork, checks and browser review. All eighteen
schemes and both decks have new rendered frames, complete control pairs at
native/enlarged size and direct access to the three unchanged study references.
The review supports synchronized PERFORMANCE/FULL, stationary/forward/reverse/
scratch angles, all record sizes, black override, single/paired views and
monitor layout guides. Those guides are illustrative; production monitor/camera
and hit routing integration remains outstanding.

A single scene lamp illuminates both deck positions. Per-scheme finish profiles
share complete PERFORMANCE lighting with FULL's finer sampling and tiny
angle-attached surface response. New rotating albedo has no painted broad glare;
black uses its own neutral surface. The generic additive sheen and rejected
held-cap approaches are not appearance inputs. Both button states contain full
colored material/recess faces with registered bounds and stable deterministic
lettering. Existing sublegends and deck colors are retained. The candidate uses
the application's SDL geometry path, with proposed shared paired-control bounds;
it does not change application input behavior or establish physical fidelity.

Software checks cover 432 native surface combinations, stopped determinism,
signed/periodic rotation, bounded shared-light FULL shading, neutral black,
reference hashes, complete sprite opacity, rim/case/pitch/inter-button clearance,
and browser scheme/state/motion/responsive operation. All 18 paired frames were
visually reviewed. [Detailed evidence and limits](VALIDATION.md#eighteen-scheme-renderer-review-candidate--2026-12-16).
The candidate's native table budget and surface vertex increases are explicit
in its README. They still need matched before/after instrument measurements.

**Next step:** owner review of the new rendered lighting and released/held pairs,
including fidelity to the preserved studies. After direction approval, integrate
faithfully, align draw/hit geometry and Settings/fallback rendering, run native
Debian 12 ARM64 build gates, and validate both decks/all schemes/sizes/views/
monitors, independent holds/releases/cancellation and simultaneous gestures on
the physical GR-2. Measure matched frame timings and reported output underruns.
Concept approval alone must not be recorded as implementation acceptance.

## SUGAR housing, spindle and paired hardware — 2026-12-16

**Implemented, source-built, installed and protocol-validated; owner visual
acceptance pending.** Current runtime:
`618e20122e73418d8f47ec4bae17a3d27be5f022e212e585b978b0e4a9b36b15`.
Both decks now use the right reference's housing bounds and spindle offset,
with equal 21.476 mm world clearance from the left case edge to the platter rim.
Shared FWD/REV dimensions and 14 mm rim clearance, pitch rails/thumbs and label
size accompany that common frame. Original record/label extraction coordinates
are independent of display anchors; their prepared pixels and lighting are
unchanged. An image-created clean case plate removes old baked platters/rims
and caps, preventing duplicate record crescents. Decorative case art remains
distinct. The held-button redesign was still postponed at this checkpoint; the newer
review candidate above supersedes that status.

All 538 Python tests and required native Debian 12 ARM64 gates passed. The
physical screenshot shows matching case/rim margins and spindle positions.
Protocol-driven checks on the instrument verified all four cap hits/releases,
independent simultaneous release and both pitch endpoints/restoration. No
reported underruns; recordings and launcher entry checksums unchanged, installer
preference bytes preserved. SUGAR/FULL combined view and Deck 1 focus restored.
Matched restart samples showed PERFORMANCE 52.71 / 53.48 FPS and FULL
45.76 / 45.85 FPS before/after, with zero reported underruns. Short samples
are not endurance or audio-fidelity acceptance. The earlier button-only
correction was incomplete and is superseded here.
AGENTS.md records the housing-first/source-anchor lesson and whole-record audit.
[Detailed validation](VALIDATION.md#sugar-housing-and-spindle-coherence--2026-12-16).

## 8BIT clearance/reflections, SCHEME naming and retained study — 2026-12-16

**Implemented, source-built, installed and protocol-validated.** Checkpoint
runtime: `4c70d5e7de8cf1176bbef5bae38b50f3fa8fd08e3dd8a7b458b959199447b3d3`.
8BIT's reference artwork and matching control boxes now leave a visible rim
clearance (minimum 4.014 world mm). Its rotating body is neutral groove/grain,
with the illustrated colored illumination separated into two additional fixed
light maps. PERFORMANCE rotates detail below cached lighting; FULL adds the
angle-dependent relief response in the existing surface batch. The base has
no baked directional glare. The bounded material budget is 69,244,928 GPU bytes.
Settings now calls the existing saved theme selector SCHEME. The prior 400 ms
hold hint and suppression inside Settings are also deployed and checked.

All 534 Python tests and full native Debian 12 ARM64 gates passed. Physical
protocol checks verified the Settings label, delayed/suppressed hint screenshots,
8BIT control hits/releases and both quality modes. Six-sample combined-view
before/after means: PERFORMANCE 59.94 / 59.94 FPS; FULL 59.21 / 55.61 FPS.
Reported underruns stayed zero. These short measurements do not establish
endurance or independent audio fidelity. Recordings/launcher entry checksums
are unchanged; the owner's SUGAR/FULL combined view and settings were restored.
The 114 non-8BIT pixel payloads and original six lighting slots are byte-identical.

**Historical checkpoint: held-button redesign was postponed by the owner.** Both implementation attempts
were rejected and removed; the held-state renderer/builder is unchanged. The
exact retained browser reference is [held-controls-preview.html](demos/held-controls-preview.html),
with the two original studies and their [reference notes](demos/theme-concepts/HELD_CONTROLS_STUDY.md).
AGENTS.md records the deferment, study-fidelity requirement and ongoing learning
rule. Resume only on a new owner request.

At this checkpoint SUGAR paired hardware coherence was still in progress.
The SUGAR housing/spindle correction above supersedes that pending status.
[Detailed validation](VALIDATION.md#8bit-clearance-and-separated-lighting--2026-12-16).

## Delayed SETTINGS hint and Settings suppression — 2026-12-16

**Implemented and software-validated; deliberately not installed or tested on
the instrument at the owner's request.** The current installed runtime remains
`8c1f044494e3ed9fdf61e8a3807cd8648674331f825474e4f9ea5cdf9ba285df`.
The current-value shortcut hint now waits for a 400 ms hold; a quick SETTINGS
press opens/closes Settings without a flash. Turning while holding bypasses
that delay and shows change feedback immediately outside Settings. All shortcut
popups, including source-route cards, are suppressed inside Settings; editing
and normal menu controls remain available. No background timer is introduced.

All 532 software tests pass, including deterministic checks just before/at the
delay, quick-release cancellation, immediate turn feedback, both regular/source
hints, popup suppression while editing in Settings and the prior redraw race.
The control guide and reference documentation match this behavior. Next step:
build and deploy when instrument testing is authorized again. No runtime bundle
was produced and no physical access/testing was performed for this change.
[Detailed validation](VALIDATION.md#delayed-settings-hint--2026-12-16).

## Last-used Settings shortcut and value feedback — 2026-12-16

**Implemented, source-built, installed and protocol-validated on the physical
GR-2; manual control feel/appearance acceptance remains with the owner.**
Current runtime: `8c1f044494e3ed9fdf61e8a3807cd8648674331f825474e4f9ea5cdf9ba285df`.
Holding SETTINGS and turning Operator now edits the adjustable Settings item
used last, superseding theme-only cycling. The remembered name, deck/global
scope and camera family survive reopening. Performance edits do not replace
that target. The invoking press shows its current value; subsequent turns
cycle choices, toggle switches or edit numeric values. Feedback shows the
setting name, new value, scope and type. Source routes retain current-choice
entry, ACTIVE/PREVIEW cards and timed validation/application. Linked monitor
and camera settings retain their intended editing source/family. Reset, copy,
export and calibration actions are excluded. Normal SETTINGS and Shift export
keep their existing meanings; releasing after editing keeps menu context.

All 529 Python checks and the complete native Debian 12 ARM64 build gates pass.
Bundle verification, source-lock provenance and changed runtime modules match
this tree. Physical protocol checks passed choice/toggle/numeric entry and
feedback, remembered Deck 2 edits with Deck 1 focused, inert Operator push while
SETTINGS is held, release behavior, persistence across controlled close/reopen,
and restored settings. An intermediate redraw race was fixed and regression
tested. Final reported output underruns: zero. Recordings and launcher metadata
checksums are unchanged. SUGAR is left showing in the combined view, with the
owner's settings and Deck 1 focus restored. Next step: owner acceptance during
normal use; switch/sensor feel, endurance and audio fidelity are not established
by these protocol checks.
[Detailed validation](VALIDATION.md#last-used-settings-shortcut--2026-12-16);
[complete control map](CONTROLS.md).

## 8BIT theme completed after SUGAR — 2026-12-16

**Implemented, source-built and installed; owner visual/manual acceptance
pending.** Validated predecessor runtime:
`2a6e1d880530dda25c80b1eba4aa29eb1038b20830bf0c0c39ca8e1757388407`.
The owner requested a separate 8-bit gaming theme after SUGAR, then authorized
autonomous completion of all queued work. 8BIT adds original gray console
housings, red/blue caps, stepped rims/lamps and PLAYER 1 spacecraft / PLAYER 2
castle labels. Each housing has independent measured world/source bounds and
nearest-neighbor artwork sampling. Existing themes' prepared texture payloads
are byte-for-byte unchanged. Source proportions, saved theme names, the installed app ID and data paths stay
intact. Image-created pixel-control relief preserves 8BIT's own print/colors.
The expanded texture budget is 68,752,896 bytes; audio budgets are unchanged.
Normal SETTINGS release also clears the held-theme feedback before opening the
menu; cycling still retains its result feedback and current context.

All 517 Python checks and the complete native Debian 12 ARM64 build gates pass.
The built provenance's source lock and runtime source modules match this tree.
Physical protocol checks verified both pixel nudge buttons, independent release,
both slider endpoints with pitch restoration, black override, marker placement,
full case fit and both quality modes. Matched samples: PERFORMANCE 59.75 FPS
ARCADE / 59.94 8BIT; FULL 48.19 / 49.14 FPS, with zero added reported underruns
or application errors. Saved recordings and launcher entry checksums still
match their initial task values. The owner's quality, marker selection/position,
black override and pitch values were restored; SUGAR is left showing on the
instrument. Switch/sensor feel, broad endurance and independent audio fidelity
are not established by these protocol/cosmetic checks.
[Detailed validation](VALIDATION.md#8bit-console-theme--2026-12-16).

## Approved SUGAR, cue stickers and theme shortcut — 2026-12-16

**Implemented, built and installed; owner hardware feel/appearance acceptance
remains separate from protocol checks.** Validated predecessor runtime:
`812b38cabe70939e62f8649b69fb83fe61abd861270978261dade2306ccfbc78`.
The approved SUGAR concept now supplies distinct measured A/B housings, labels,
ceramic caps, lamp and pitch artwork, with the same separated record-material
and fixed-light path as RISOGRAPH/ORBITAL. Its printed PITCH legend is retained;
only source scale numerals are replaced with live range ticks. The former
procedural pink illustration is removed. New image-created LINE/STRIPE/ARROW/
DOT/TAPE stickers share one bounded startup atlas and one draw batch. SETTINGS
press displays the current theme; held Operator turns cycle both decks, with
release suppression, press-time modifier ownership and retained menu context.
The contextual guide and complete controls reference document the shortcut.

FWD/REV pressed states now derive from image-created material artwork for all
illustrated themes and the ten retained housings. Original letters, alpha,
colors and hit geometry remain; packed pressed caps reuse the chassis batch.
The expanded texture budget is 60,425,216 bytes, including both SUGAR decks,
six light maps and the cue-sticker atlas; audio history/cache budgets are intact.

All 517 Python checks and the complete native Debian 12 ARM64 build gates pass.
Physical protocol checks applied all five markers, retained count/selection,
verified the theme chord and unchanged view, and exercised simultaneous FWD /
REV and independent release on SUGAR, SILVER, RISOGRAPH, ORBITAL and ARCADE.
Matched combined-view playback samples: PERFORMANCE 59.84 FPS ORBITAL / 59.97
SUGAR; FULL 52.72 / 52.83 FPS. Sampled worst p95 frames were 20.94 / 20.17 ms
and 21.81 / 22.65 ms respectively, with zero added reported underruns/errors.
Installation preserved recordings, preferences and launcher metadata. Combined
framing was reset for complete-deck review and the requested stacked monitors
selected; saved single-deck framing and the owner's quality/marker choice were
retained. SUGAR is left visible. These checks do not establish physical switch/
sensor feel or independent audio fidelity. [Details](VALIDATION.md#sugar-and-image-created-controls--2026-12-16).

## Image-created FWD/REV pressed states — 2026-12-16

**Requirement documented; artwork redesign in progress.** AGENTS.md requires
high-effort imagegen artwork for pressed states, with restrained physical depth,
stable correct typography, alignment/alpha footprint and shared draw geometry.
Review both states on the actual decks at performance size. This entry does not
claim the existing pressed artwork has already been replaced or accepted.
Validation for this instruction addition: review and whitespace check.

## Theme dimensions and quality reference — 2026-12-16

**Documented.** AGENTS.md requires designing within actual DJ deck dimensions,
using existing theme source/crops/world bounds/control geometry and rendering
as the implementation knowledge base. Preserve native proportions and uniform
scale; review both decks and matching hit geometry. The approved SUGAR concept
joins RISOGRAPH/ORBITAL as a quality/material/finish reference, without requiring
other themes to copy its style. Runtime integration remains in progress.
Validation for this instruction addition: review and whitespace check.

## Choice popup entry requirement — 2026-12-16

**Documented.** AGENTS.md requires multi-choice popups to open on the current
selection without advancing or applying it; only the next distinct press/turn
may advance. Reinitialize from current state on each opening, retaining draft,
confirmation/cancellation and ownership semantics. This is a documented rule;
a general audit or runtime rewrite of existing popups is not claimed.
Validation: instruction review and whitespace check; no runtime changes/tests
for this documentation addition.

## Image creation required for new scratch markers — 2026-12-16

**Documented.** AGENTS.md now also requires the imagegen skill with high effort
for new scratch-marker artwork. Review contrast/legibility on actual themed
records across size, zoom, rotation and placement; retain geometry,
touch-through, existing styles and startup-only asset preparation.
Validation: instruction review and whitespace check; no runtime changes/tests.

## Image creation required for new themes — 2026-12-16

**Documented.** AGENTS.md requires the imagegen image-creation skill with high
effort for every new theme: original artwork, detailed composition/materials,
visual review and refinement against RISOGRAPH/ORBITAL. Use the highest exposed
quality/effort setting, or explicit high-quality prompt requirements and careful
review when the tool has no such setting. Code-only decoration is insufficient.
Validation: instruction review and whitespace check; no runtime changes/tests.

## New theme quality standard — 2026-12-16

**Documented.** AGENTS.md now requires every requested new theme to match
RISOGRAPH and ORBITAL in polish and completeness, using the same vinyl record
foundation and equal care for deck layout, materials, lamp, controls, typography
and interface integration. Review both decks and supported visual-quality modes
against those references. Validation: reviewed the instruction and checked the
documentation diff for whitespace errors. No application changes or runtime
tests were made for this documentation-only task.

## SUGAR theme and compact monitor width — 2026-12-16

**Implemented; software validation complete; physical acceptance pending.**
HORIZONTAL STACKED now matches each HORIZONTAL L/R lane's 496-pixel width,
centered at x=264, retaining the requested 39/38-pixel half-heights and
77-pixel total stack. Warning spacing fits the narrower header. Bar reservation,
read-only touch-through overlays and record geometry are retained.
SUGAR adds a coordinated light pink interface/chassis, raspberry ink, original
ribbon prints, cream SOFT POWER / HARD FEELINGS labels and ROSE / BLACK vinyl.
Illustration generation runs only at startup using the existing texture path.
No external artwork or character assets are included.

All 504 existing Python checks pass with generated artwork, including all
bottom-bar combinations and monitor warnings. Appearance review is exploratory;
it establishes no physical display/touch, audio or instrument compatibility
claim. The physical instrument's installed runtime has not been changed.

## Centered half-width stacked monitors — 2026-12-15

**Implemented and visually checked in software; physical testing deferred by
owner request.** HORIZONTAL STACKED uses two 504-pixel-wide lanes centered at
x=260..764, replacing the former 1008-pixel span. Heights (39/38 pixels), bottom
bar reservation and touch-through behavior are preserved. Other layouts are
unchanged. All 50 control/layout and four monitor-rendering checks pass,
including content bounds with warnings, timing labels and all bottom-bar states.
A live browser preview was opened for owner layout review. These software
checks establish no instrument timing, touch, audio or compatibility claim.
The physical instrument remains on its previously installed runtime.

## Input popup retains Operator selection — 2026-12-15

**Implemented, validated and installed.** Current runtime: `f32d4b586ca639590aaff6b879797edb263b6844113b2c3ead8bc3996680caf9`.
Shift+Operator opens
manual input selection; unshifted Operator continues selecting inputs while
that popup is visible, in LIVE and FILE. Shift+push still confirms the
press-owned candidate; plain push remains inert. Hidden, replaced and timed
popups retain normal Operator behavior. Control feedback and documentation
reflect the visible input context. All 504 Python checks and the complete
native Debian 12 ARM64 build gates pass. Physical protocol checks on Deck 1
LIVE and Deck 2 FILE verified continued input selection after releasing Shift,
no track selection or source application, inert plain push and cancellation
on closing the popup. There were zero reported output underruns; installation
preserved preferences, both recordings and launcher metadata.

## Scratch Guide and per-grip Radius Lock — 2026-12-15

**Implemented, validated and installed; owner touch-feel acceptance pending.**
Earlier runtime: `a54581052ce64066b488d163ac2f2707262c4d51eefdc8dce8fd6ca62378457b`.
DISPLAY / SCRATCH GUIDE replaces the DYNAMIC MARKER label and draws the same
contact arc with zoom compensation ON and OFF. Its saved preference/global
scope/default are preserved. Settings help and the control guide use the new
name consistently.

VINYL / RADIUS LOCK is per deck, saved and default OFF. The first finger fixes
the sensitivity reference and all guide arcs through radial drift, additional
fingers and handoff until the grip ends. Reference radii retain safe center
limits; input loss ends the grip. Edits apply next grab. COPY VINYL SETUP
includes the preference; active radius/grip state is never saved or copied.

All 502 Python checks and the complete native Debian 12 ARM64 build gates pass.
Physical protocol-driven checks on each deck exercised five contacts, moved
and lifted the first finger, retained its 40 mm reference with the other four,
and selected a fresh 75 mm reference after ending the grip. Matched ON/OFF
captures had identical guide-colored pixels in the arc region (162 pixels).
There were zero reported output underruns. Cameras, compensation, guide/radius
preferences and motor states were restored; both saved recordings and launcher
metadata passed checksum comparisons. Manual sensor/feel, fast-scratch listening
and kernel-level disconnect acceptance are not claimed.
[Detailed validation](VALIDATION.md#scratch-guide-and-radius-lock--2026-12-15).

## Counter-rotating Full reflections accepted — 2026-12-15

**Reflection behavior retained; earlier owner visual acceptance confirmed.** The owner
preferred the current opposite-direction reflections after comparing the builds
on the physical instrument and requested retaining and committing this version.
Earlier runtime:
`d4a1efc39d42b52e013b4e668887546eca29fed5c61f01c99f62457d0ce486f2`.
The reflection renderer retains the previously validated trial from
`71e7cb6` exactly. FULL reverses the moving gloss phase
and RISOGRAPH/ORBITAL colored normal response; fixed lighting and pressing
UV/label rotation retain their prior behavior. PERFORMANCE is unchanged.

The existing validation includes all 495 Python checks, the complete native
Debian 12 ARM64 build gates and graphics ASan/UBSan checks. The latest physical
reinstallation verified all runtime files and preserved preferences, both
recordings and launcher metadata; prior motor states were restored with zero
reported output underruns. This acceptance records the owner's visual
preference, not measured optical accuracy or new audio/control acceptance.
No additional reflection changes were needed for that acceptance.
The intermediate rollback and renewed comparison remain recorded in Git and
[VALIDATION.md](VALIDATION.md#full-reflection-direction-accepted--2026-12-15).

## RISOGRAPH grain in theme colors and stronger Full lighting — 2026-12-15

**Implemented and previously installed; superseded by the accepted version above.** Earlier runtime:
`a49b2db6e50e98202023441508cc86e3631218aa390d63a3c24e2da02f137216`.
The earlier original-theme rework was too subtle for the owner. The ten original
themes now use RISOGRAPH's actual separated groove/grain texture, neutralized
and applied through their existing vinyl palette colors. Their chassis, labels,
platters and spindle remain their own. The source grain is resampled into the
existing startup atlas; no new GPU texture or surface pass is added.

On accelerated renderers, grain rotates with the record in both modes beneath
stationary cached lighting. PERFORMANCE uses the 3,486-vertex lean mesh. FULL
uses the 9,246-vertex fine mesh with rotating normal variation and a distinctly
stronger curved gloss layer. The same 3,072-vertex gloss pass now interpolates
128 cached normal/light phases (80,145 shared bytes), with alpha capped at
48/255 and both outer bands unlit. Black stays dark at the rim. RISOGRAPH and
ORBITAL colored reference surfaces retain their existing response path; other
reference artwork remains intact. No-atlas fallback retains legacy rendering.
The global quality selector and OUTER/INNER/LABEL marker setting are unchanged.

All 495 host checks, the complete pinned native Debian 12 ARM64 build gates and
graphics ASan/UBSan checks pass. Native cases validate neutral source extraction,
unchanged platter/spindle/alpha mask, palette tinting, both quality meshes,
UV/phase closure, bounded visible specular change, dark outer bands and tiny
negative angles at the phase wrap. Ten original-theme captures, paired stopped-
angle quality captures and moving Full phase captures were checked on the
physical instrument through the application feed. Full/Performance switching
preserves stopped record angles. In the retained two-deck workload, PERFORMANCE
samples are 59.69–59.95 fps and FULL samples 46.86–47.36 fps for SILVER, CLUB and
CLASSIC, with no added output underruns. Source context differs from the earlier
USB/FILE comparison; this is not an isolated renderer speedup claim or a frame-
rate guarantee. Preferences, cameras, sources, playlists, selection, motor
states, both recordings and launcher metadata are restored/verified.
[Detailed evidence](VALIDATION.md#risograph-grain-in-theme-colors-and-stronger-full-lighting--2026-12-15).

## Heritage vinyl, all-theme Full reflections and marker placement — 2026-12-15

**Earlier implementation and physical validation; superseded by the update above.** Earlier runtime:
`c49d43cf154b846f0b1658a19e8d6f6e6bdaa47562dfed6b66cb74c552e4bab9`.
The ten original themes now have clearer concentric grooves, four track
divisions, a quiet runout and a dark lead-in/rim, preserving their colors.
This structure is prepared in the existing startup textures in both modes;
there are no additional texture uploads or Performance drawing passes.
The six reference themes retain their original pressing artwork.

FULL enables a smooth, record-angle-driven reflection in all 16 themes,
including neutral BLACK overrides. RISOGRAPH/ORBITAL colored pressings retain
their existing normal-response batch. Other surfaces use one restrained
specular layer (3,072 vertices per visible deck, alpha at most 12/255, zero at
the outer edge). A shared 11,700-byte coefficient cache and a 61,440-byte vertex
buffer per deck are prepared before playback. PERFORMANCE skips that layer
and retains the earlier mesh/rim and waveform optimizations.

Global DISPLAY / MARKER POSITION adds saved OUTER (default), INNER and LABEL
choices, independent of style/count and Camera Link. Touch cycles; Operator
edits discrete choices with Shift retaining that behavior. Placement follows
each theme's actual label radius and record size. All five styles appear above
the label when selected, preserving rotation/cue phase and the independent
finger cue ring. Settings help, the illustrated guide and CONTROLS.md agree.

Bounded shared line/text/color caches reduce repeated renderer preparation;
SDL fixture comparisons retain identical pixels across 12 theme/marker scenes
with transparent overlays. Full-resolution artwork remains intact. A smaller-
texture diagnostic did not consistently resolve the legacy fitted-view cost and
is not part of this update. The 60 fps target remains workload dependent;
the final fitted two-deck sample measures PERFORMANCE at 52.44 fps for SILVER,
50.16 for CLASSIC, 59.69 for RISOGRAPH and 59.90 for ORBITAL. FULL samples are
48.52 fps for SILVER and 53.27 for ORBITAL. The original themes' fitted view
still falls short of 60 fps; further renderer work remains. The earlier saved-
zoom sweep was near 60 in PERFORMANCE, so these rates are view/workload limits,
not universal theme frame rates. No added output underruns occurred during
sampled runs.

All 494 host checks, the complete pinned native Debian 12 ARM64 build gates
and graphics ASan/UBSan checks pass. Native checks cover all supported record
sizes, bounded/dark-rim material, reflection phase closure and stationary
geometry, and all five marker styles in all three positions at multiple angles
with eight markers. Device results and remaining acceptance limits are recorded
in [VALIDATION.md](VALIDATION.md#heritage-vinyl-all-theme-reflections-and-marker-placement--2026-12-15).

Physical application-feed checks pass for all three positions on both decks,
Operator direction/Shift choices, context help and LABEL/DOT persistence after
reopening. Full captures cover all themes plus RISOGRAPH/ORBITAL neutral BLACK;
the label sticker is visible above the artwork. Saved cameras, parameters,
palette/quality/style/position, routes, playlists, selection and motor states
are restored. Both recordings and launcher metadata remain hash/byte verified.
These checks do not replace owner visual, panel-feel or multitouch acceptance.


## Settings capture gain, direct Vinyl Trim and ORBITAL reflections — 2026-12-15

**Earlier implementation and physical validation; superseded by the update above.** Earlier runtime:
`7c14ae44581a4255f04ca486ce95e45f0bf448678d0b47aecc06b6ea04b8d121`.
Capture INPUT GAIN
is now Settings / DECK 1 or DECK 2 / INPUT only. Utility RIGHT1 edits selected-
deck VINYL TRIM (0–100%) for LIVE history and FILE playback. TOP5 retains the
same trim and Shift-fine adjustment; its top-strip label is now explicit.
Shift+RIGHT1 keeps timed source preview. DJ EQ and shared Master/Phones stay
unchanged. The utility legend's rows now agree with the actual encoder map.

FULL visual quality extends the same smooth, once-per-revolution reflection
response to both ORBITAL decks as well as RISOGRAPH. PERFORMANCE keeps the
nine-band mesh and original four outer lighting rings, and BLACK keeps its
existing path. No new texture or render pass is added; the extra ORBITAL relief
coefficients add 234,000 startup cache bytes. Help, control reference and the
illustrated guide describe the final behavior.

All 492 host checks, the complete pinned native Debian 12 ARM64 build gates and
host graphics ASan/UBSan checks pass. Native checks exercise all four lighting
slots at every supported record size, including phase closure, half-turn
symmetry, bounded RGB and unchanged Performance outer-ring vertices.
Physical application-feed checks pass on both decks: RIGHT1 changes trim without
changing capture gain or peer-deck trim; Shift+TOP5 gives finer trim; Settings
Operator edits capture gain independently. The illustrated guide shows the new
labels and blocks parameter edits with LIVE CONTROLS off. ORBITAL Full and
Performance GPU captures were inspected at two record phases; sampled combined-
view rates are 59.94 fps in both modes, with no added output underruns.

The retained Shift+RIGHT1 timed preview test exposed a cleanup assumption: its
pending route can apply when Settings opens. Gain/trim, palette, quality, bank,
playback state, recordings and launcher metadata were restored; Deck 1 returns
to LIVE/USB and Deck 2 to FILE. The owner expressed no preference for Deck 2's
background capture route, which is left Analog. This was a test-cleanup issue,
not a change to the existing timed-preview behavior. Other reflection themes were not enabled at that checkpoint.
[Detailed validation](VALIDATION.md#settings-capture-gain-direct-trim-and-orbital-full-reflections--2026-12-15).

## Visual Quality: Performance / Full — 2026-12-15

**Implemented and installed; owner visual acceptance pending.**
Runtime validated for that task:
`5a346e4362416417598049aabf07b12236826cd8a00e9d00cb720b90fd50c7ad`.
Global DISPLAY / VISUAL QUALITY replaces the proposed individual reflection
switch. PERFORMANCE defaults on for both decks and targets 60 fps with minimal
visual loss. FULL keeps fine shading and adds one broad, once-per-revolution
RISOGRAPH reflection response. The later ORBITAL rollout is described above; other themes still await owner
authorization.

PERFORMANCE retains full-resolution theme textures and all 64 angular boundary
vertices, camera/touch geometry, markers, cues, labels and stereo visibility.
Radial lighting uses coarse interior bands and all four original outer rings
(9,246 → 3,486 vertices). Native two-pixel stereo envelopes retain either column's extrema;
SIMPLE uses native batching of its unchanged four-pixel mono shapes. Fresh data
and the saved scope-style choice remain in both modes. Audio, controls, input
sampling, DSP settings and the display refresh target are unchanged.

The global choice persists and supports touch and discrete Operator/Shift edits.
Its context help explains the 60 fps target, visual tradeoff and workload limit.
Display cards and help fit the existing screen; CONTROLS.md and the illustrated
Menu guide describe the choice. All 491 host Python checks and native graphics
checks pass, including exact angular bounds, texture coordinates, independent
stereo/extrema, odd-column tails, clipping, vertical transposition, global
persistence and unchanged native audio calls. The full pinned Debian 12 ARM64 source build passes all 491 Python checks and
all required native, controller, decoded-file and session gates. Host graphics
AddressSanitizer/UndefinedBehaviorSanitizer checks also pass.
The corrected Performance build measures 57.55 fps single-deck / 59.46 fps
combined in the settled repeat, versus Full 50.00 / 52.67 fps in the same
sequence. The first post-reopen Performance sample is only 47.39 / 50.06 fps;
loading/warmup and transient stalls remain limits, not a constant-60 guarantee.
Physical application-feed checks verify touch, Operator/Shift edits, shared
state, persistence through reopening in both modes and unchanged sound/source/
camera/playlist preferences. Sampled output underruns remain zero. Both saved
recordings and launcher metadata survive installation unchanged. The owner-
reported white rim regression is corrected by retaining the original four
outer lighting rings. The app is left in PERFORMANCE.
[Detailed validation and limits](VALIDATION.md#visual-quality-modes--2026-12-15).
Next: owner visual acceptance; the later authorized ORBITAL rollout is recorded
above.

## PHONO headroom and irregular FILE stress investigation — 2026-12-15

**PHONO gain/headroom behavior reproduced; exact owner-reported buzz remains
awaiting correlation. No new audio change deployed.** At the time of this investigation the runtime
was `daf8ed5b310457a64e2da0a81c965a131a3459623910f9238b7d99c8b2dae03a`,
including the earlier scratch-prediction fix.

66 scripted cases on the physical GR-2 cover irregular reversals, sparse reports,
small oscillations, stop/jump motion, rapid regrabs, grip membership, quantized
center crossings/spirals, opposed grips, FILE starts, replacement while held,
transport/focus changes and continuous forward/reverse cache traversal. Output
underrun/clipped counters stay at zero. No unexplained source step exceeding one
frame is found in the analyzed windows, and no sustained unexpected zero-output
run is found by the probe. Continuous traversal observes 33 distinct forward
cache-bound pairs, no sampled cache miss and no moving attenuation in the six
fresh diagnostic windows. These are physical application-feed checks, not
owner-operated touchscreen/feel or analog-output acceptance.

Matched compute-only native replay on the instrument isolates the pickup model
from FILE decoding, motion and the limiter. Source samples match exactly, and
PHONO replay matches delivered PCM to quantization-scale residuals. Identical
stop/jump motion produces a 1.8413-full-scale PHONO peak versus 0.7010 DIGITAL,
requiring 5.311 dB peak protection. A different irregular stroke produces PHONO
0.8991 versus DIGITAL 0.3416 (8.407 dB peak difference) with no limiter reduction:
the change is already present before protection. Temporary 50% trim in replay
removes limiting for the three checked trajectories; this is a bounded diagnostic
comparison, not a chosen gain policy or a deployed fix.

All modified settings, original transport, launcher metadata and both saved
recordings are restored/verified after each physical sweep. Raw audio and input
traces remain on the instrument; no personal captures are included in source or
exports. [Detailed measurements and limits](VALIDATION.md#phono-headroom-and-irregular-file-stress--2026-12-15).
Next: correlate the exact owner-heard buzz with a real gesture and review PHONO
transient gain/headroom without conflating it with a new FILE read-head fault.
No universal clean-audio or authentic-turntable conclusion is established. A
final two-minute observation sees no owner contacts and adds no listening
acceptance; the request for a real recurrence remains pending.

## Bold cut cue and shared popup opacity — 2026-12-15

**Implemented and installed; owner visual acceptance pending.** This supersedes
the subtle grey fade described in the earlier cut-cue entry. FADER CUT CUE now
uses 10-pixel outlined strips, expanding the last 20% of gain into visible
shrinking travel, with amber/red warning colors, contrast-backed percentages
and a bright exact-zero CUT badge. It retains the saved toggle, existing bar
geometry and physical/pickup markers. OFF retains the original thin rails.

The separately authorized popup-opacity task is implemented: button messages,
encoder/source/route/curve/track previews, zoom-compensation feedback and file
loading banners now follow OVERLAY OPACITY as complete panels, including text
and backing. 100% is opaque; 0% hides these performance messages. Timed zoom
feedback retains its exit fade without nested opacity layers. Settings,
browsers, help and confirmations retain their normal readable appearance.
Audio, input routing, preview/confirm actions and saved sound settings are
unchanged. CONTROLS.md and Settings help describe the policy.

All 488 host/native Python checks pass; the full native Debian 12 ARM64 source
build passes all required native/decoded-file gates. Numerical SDL checks cover
0/50/100% popup compositing, source/curve/track cards and timed zoom feedback;
a bright-background 50% render verifies the stronger cue's contrasting shape.
Physical runtime is manifest-verified:
`daf8ed5b310457a64e2da0a81c965a131a3459623910f9238b7d99c8b2dae03a`.
The verified update preserves preferences, both saved recordings and launcher
metadata. Output reports zero underruns. Five physical opacity/saved-mix cases pass at 0/50/100% opacity, with source
and track cancellation preserved and Settings readable. Settled cue OFF/ON
comparisons both report about 59.94 fps with zero output underruns. Owner
configuration, both recordings and launcher metadata are restored/verified.
See [VALIDATION.md](VALIDATION.md#bold-cut-cue-and-shared-popup-opacity--2026-12-15).
Owner acceptance of the revised appearance and the separate Deck 2 scratch
listening/PHONO headroom questions remain open.

## Mixer fader cut cue and resumed acceptance — 2026-12-15

**Implemented and installed; owner visual/listening acceptance pending.**
GLOBAL → DISPLAY → FADER CUT CUE is a saved global ON/OFF preference, default
ON. Below 20% crossfader gain, each mixer lane and its percentage gradually
fade toward grey; exactly zero shows `0% CUT` and an outlined lane. Tiny
nonzero gains show `<1%`. The cue follows BLEND, SHARP (including cut lag),
EQUAL POWER and LINEAR. OFF restores the constant-color bar. Physical-position
and pickup markers, geometry, touch-through, audio and mappings are unchanged.
Settings has explicit help, choices/default and touch/Operator editing.

Host and native Debian 12 ARM64 builds pass all 486 Python checks; the complete
native source build also passes its required native and decoded-source gates.
Software rendering covers every palette/curve, both branches, muted outlines,
readout spacing and OFF restoration. On the physical instrument, application-
feed Settings taps and screenshots check the new card/help; OFF and ON both
survive reopening. The silent endpoint is also inspected on the physical screen.
A two-minute observation sees no fader movement or contacts and adds no owner
sweep/listening evidence. The verified installer preserves preferences and launcher
metadata; both saved recording hashes remain unchanged. Output reports zero
underruns after reopening. Detailed evidence: [VALIDATION.md](VALIDATION.md#mixer-fader-cut-cue--2026-12-15).

Installed runtime:
`29cdd9466e0888844348de9b8074d770b1270748f6e543ef122f5881fc7e83d3`.
The earlier shutdown pause is superseded by the owner's request to resume
physical testing. Original sound configuration is restored with the new cue ON,
Deck 1 running and Deck 2 stopped/focused for the erratic-scratch listening
check. Manual fader-cue acceptance and the report of any remaining scratch
buzzing are pending; PHONO headroom remains a separate unresolved review.
This change makes no audio-engine or gain-policy changes.

## Session closed at owner request — 2026-12-15

**Paused; owner listening acceptance remains pending.** The owner was not
attending and requested closing the session, shutting down the physical GR-2
and asking again tomorrow. The bounded owner-contact observation window ended
without contacts; it supplies no new listening evidence. Cutglass was closed
cleanly, saved data flushed, and the physical system accepted `systemctl
poweroff`. Three subsequent independent SSH/TCP checks timed out. This confirms
loss of remote reachability after the accepted shutdown; electrical power
removal cannot be verified remotely. The stock OS remained read-only.

The tested runtime and restored settings/recordings from the preceding section
remain the handoff state. Resume with the owner's listening result for Deck 2
erratic scratching, retaining the separate PHONO headroom question. No automatic
follow-up was scheduled because reminder creation was unavailable in the
session. Do not resume unattended audio testing while this session is paused.

## Erratic-scratch read-head jump — 2026-12-15

**Implemented, installed and validated through the physical GR-2 application
feed; audible acceptance remains open.** With scratch prediction enabled,
closer same-direction targets could discard the existing lead instantly. Actual
Deck 2 captures show spurious 28x/221x pickup speeds on moderate reversing
strokes. Lead now retires through its bounded slew instead of snapping to the
new target. Source travel, timing, pickup, gain and saved prediction choice stay
unchanged. See [detailed evidence](VALIDATION.md#erratic-scratch-prediction-snap-and-utility-rows--2026-12-15).

The full native source build passes all 482 Python tests and required native
and decoded-source integration gates. Installed runtime
`0f8c7fa98b42eee69fb7a27603b9a46957207e2c67ba86851b0f14f324dfdd3b`
is manifest-verified. Seven physical application-feed strokes plus a
multi-contact handoff add zero output underruns/clipped samples. Loud-passage
6/12 Hz peaks are now 1.010244x / 3.391588x; irregular motion peaks at 8.698372x,
without the earlier prediction spikes. Full-trim PHONO still activates the
existing peak limiter on some strokes. This fixes a demonstrated discontinuity;
owner listening and the separate PHONO headroom question remain open. Original
preferences, launcher metadata, view/transport and both saved recording hashes
are restored/verified after reopening. Next:
reassess the reported harsh buzzing with the fixed build and capture any
remaining owner-operated failure before changing the pickup or gain policy.

## Utility encoder lower-row swap — 2026-12-15

**Implemented, installed and checked through the physical GR-2 application
feed; owner-operated feel remains unverified.** Utility row 3 is now monitor gain/window (RIGHT5/RIGHT6), and row 4
is overlay opacity/slipmat friction (RIGHT7/RIGHT8). Shift fine adjustment moves
with each parameter. DJ EQ retains its existing High/Mid/Low/Trim rows and deck
columns. Performance, Settings and browser control references, contextual-guide
labels/live values/Shift explanations and setting help agree with the new map.
[CONTROLS.md](CONTROLS.md) remains the complete control reference.

The 22 contextual-guide checks pass, including the new lower-row values/help
check in all single/combined and LIVE/FILE contexts, drawing fit, and unchanged
DJ EQ labels. All 15 Settings-help checks pass. The complete native source build passes all 482 Python checks and required native gates.
Sixteen physical application-feed cases pass all four moved encoders on both
focused decks with both directions and fine mode; the DJ EQ bottom-right trim
assignment remains unchanged. These checks do not establish owner-operated
encoder feel; the existing panel-event reference remains applicable.

## Finger-position cue placement — 2026-12-15

**Implemented, installed and checked through the physical GR-2 application
feed; owner-operated touch feel remains to be tried.** Record on a held vinyl sets the playback cue and positions its
visual cue under the first remaining finger. A small ring marks the touch radius
and the first decorative scratch marker aligns with its angle. Signed source
coordinates keep the marker aligned through reverse motion and cue recall.
Each deck and LIVE/FILE mode owns its placement; no-touch Record, Shift+Record
clear, browser selection and guide preview retain their existing actions.
All 480 Python checks and the pinned native Debian 12 ARM64 build pass,
including real native cue placement/recall and rendering. Physical protocol
checks verified two held contacts, first-remaining-finger placement, exact
source-position recall, Shift clear while held, and independent deck/LIVE/FILE
cues. Screenshots confirmed the cue ring at the supplied contact coordinates
and its unchanged position after recall. Output xruns/clipping remained zero.
These checks do not establish actual finger/sensor feel. The guide remains
Shift+MIX. Popup opacity is still deferred. Placement lasts for the current
runtime session, like the audio cue.

Installed runtime `404c7beee80c3af82f4350fc5790f10917b3fdcfa63d6ac9bb45e58b1375eaca`;
archive SHA-256 `5c9ac2c93f871353034b11afe606ecf391983a034d4e4e0cc9937c297f1058ba`.
The original preference values, launcher metadata and both saved recordings
were restored and verified after reopening; synthetic fixtures were removed.
This installation supersedes earlier runtime identities below.

## Operator controls and motor-preserving loads — 2026-12-15

**Implemented, installed and checked on the physical GR-2.** Plain Operator
previews FILE tracks; push confirms. Shift+Operator previews input sources;
Shift+push confirms the press-owned candidate even when Shift is released first.
Plain push without a preview toggles LIVE/FILE. Plain push cannot apply or dismiss
an input draft. Settings/browser/dialog navigation retains its existing meaning.
The guide remains Shift+MIX; Shift+Settings remains capture export.

Ordinary file/playlist loads, replacements and restoration preserve the current
motor state at adoption, including transport changes while decoding or waiting
for a held record. Each deck remains independent. All 474 Python checks and the
full pinned native Debian 12 ARM64 build passed, including decoded load/session
checks and gated transport changes with held adoption.

Installed runtime `db864a024a03a5e12a3f8e5c7201baf28a6f4652476aaf503d1b512b75d18f27`;
archive SHA-256 `7d73c961cd148f3653bf951e5baf28f330f330081cdd52eef8699b5078c697d9`.
Physical application-feed replay verified normal track selection, shifted source
confirmation/release order, mode toggles, settings navigation, guide open/close,
and single-file/three-file browser loads with both motor states on both decks.
Output xruns and clipping stayed zero. These were protocol-driven checks on the
instrument, not owner-operated encoder/touch feel acceptance. Original preference
values, launcher metadata and both saved recordings were verified unchanged after
restoring/reopening; synthetic audio was removed. Source export excludes binaries.

The subsequent finger-position cue task is tracked above.

## Experimental scratch prediction — 2026-12-15

**Installed and validated through the physical GR-2's application/input path;
owner-operated feel/listening A/B remains pending.** GLOBAL / AUDIO / SCRATCH PREDICTION is a saved global
OFF/ON choice, default OFF, independently latched on each deck's next grab.
NEXT GRAB identifies a held-policy change. Prediction adds a temporary read-head
lead after coherent, timely motion, up to 6 ms and capped at 20 ms of source
material. It does not seek on first touch or change measured anchors, cues,
release-speed fitting, mechanics or the existing source scheduler. Current
track/cache/history/kernel bounds constrain the correction; prediction cannot
advance a queue or wrap a repeat instance. Worker-owned track metadata travels
with staged/queued FILE caches. Source and control details are in MODEL.md and
[the control reference](CONTROLS.md#global-audio-scratch-prediction).

The full pinned native Debian 12 ARM64 build passed, including all 472 Python
checks, required native/controller/multitouch tests and decoded FILE/session
workflows. Added synthetic checks cover signed lead, stops/reversals, stale
input, release, first/middle/last and repeat boundaries, queue non-consumption,
next-grab behavior and independent decks. Four additional OFF-mode comparisons
were byte-identical to prior PCM/diagnostics; four fast-stroke cases retained
exact final anchors without clipping. See [detailed validation](VALIDATION.md#experimental-scratch-prediction-toggle--2026-12-15).

Installed, verified runtime identity:
`844dde56bf10effaa07541f2620435299e1669fd9044cf3b8b8ecc071136ca54`.
Physical protocol checks passed for the toggle, signed movement, repeated
back-and-forth/angle wrapping, five independent feed contacts, separate decks,
held-policy edits, first/last track edges and queued adoption after release.
DIGITAL/PHONO paths and shared-output HF reduction were exercised; no output
underruns or clipping were added. Matched back-and-forth replay observed about
0.374/0.409 ms mean native render CPU per block with prediction OFF/ON. These
are finite app-path measurements, not sensor/gesture latency or feel acceptance.
See [physical evidence](VALIDATION.md#physical-scratch-prediction-session--2026-12-15).

The original preference values, selected view/deck and launcher metadata were
restored and checked after reopening; both saved recordings matched their
original hashes. Synthetic tracks were removed. Cutglass is open with prediction
and HF limiting OFF. Earlier installation identities below are historical.
The source export excludes runtime/build artifacts. Next: owner compares OFF/ON
with normal finger-operated back-and-forth scratching. Actual sensor-to-audio
latency and perceived improvement remain unmeasured; 6 ms is an engineering
preset rather than calibrated sensor delay.

## Deferred owner request: popup opacity — 2026-12-15

**Requested for later; not implemented in this task.** Make popups adhere to
the existing opacity setting. Audit the popup drawing paths so the setting is
applied consistently, including the compact zoom-compensation feedback.
Preserve their existing interaction behavior. No popup-opacity behavior was
changed during the prediction implementation or physical testing.

## Earlier touch-delay compensation feasibility — 2026-12-15

**Exploration complete; no runtime change requested after clarification.**
Goodix lists the previously identified GT911 controller at nominal 100 Hz;
this is not a physical sensor-to-audio latency specification. No first-contact
seek or prediction setting was implemented. A constant forward seek would
change the scratch anchor without removing ongoing response delay. MODEL.md
records a future bounded signed prediction design, including reversals,
independent grips, current-track/queue boundaries and source/cache support.

The existing source-queue comparison completed 120 synthetic cases. The default
28 ms timeline / 12 ms reserve passed all 40 checks; 24 ms / 12 ms missed checks
in two cases and 20 ms / 8 ms in three. The current scheduler remains unchanged.
See [validation](VALIDATION.md#touch-delay-feasibility-and-queue-comparison--2026-12-15)
and [the design review](MODEL.md#touch-delay-compensation-feasibility--2026-12-15).
The reusable manufacturer-spec distinction is in the shared hardware reference.
No device session, end-to-end measurement or runtime update was performed.
A future implementation should start with physical latency measurements rather
than using a nominal report interval as a seek/prediction constant.

## Global HF limiter and compact zoom feedback — 2026-12-15

**Implemented and software validated; awaiting pinned ARM64 build and physical
acceptance.** GLOBAL / AUDIO now has HF ENERGY LIMITER, a saved global OFF/ON
choice defaulting OFF. It reduces high-band energy above a 4 kHz crossover
with stereo-linked gain, after both decks' EQ/crossfade and before existing
peak protection. Low-band amplitude, source capture and cross-deck taps stay
independent. Help, Operator/touch editing, status telemetry, control guide and
redistributable build checks are included.

MOD feedback is now a small 30-pixel-high message beneath the performance top
bar, fading after 1.1 seconds. It shows deck/active state and NEXT GRAB when
held. Repeated toggles replace the message; the active-state LED and held-grip
law are retained. The large choice cards and separate delayed hint are retired.
The message remains available with Dynamic Marker/Button Popups hidden.

All 469 Python checks and 12 relevant native suites pass. One existing host
scheduling assertion in `session_io` also fails on unchanged source; the full
pinned native build is pending. See [detailed validation](VALIDATION.md#global-hf-energy-limiter-and-compact-compensation-feedback--2026-12-15)
and [the control reference](CONTROLS.md#global-audio-hf-energy-limiter).
No runtime bundle or device update was made. Next: native Debian 12 ARM64 build,
physical performance/display checks and representative fast-spin listening.
Neither implementation nor digital test levels establish safe acoustic volume.
The installation identities below refer to previously recorded builds.

## Compensation-off finger-lift guard — 2026-12-15

**Implemented and software validated; awaiting native ARM64 build and physical
acceptance.** Compensation OFF now rejects an unsupported fast final lift
coordinate and excludes isolated terminal speed spikes from release estimation.
Held movement stays unchanged; sustained signed fast spins remain available.
The policy covers independent fingers and the final combined-grip release;
compensation ON retains its existing behavior. Pending compensation edits use
the active grip's law. The control reference and contextual guide are updated.

All 462 Python tests pass after generating the required artwork caches. The
existing 76-case controller/native release suite and 12 supplemental OFF-mode
native fixtures pass. See [validation](VALIDATION.md#compensation-off-finger-lift-spike-guard--2026-12-15)
and [the heuristic and its limits](SCRATCH_ENGINEERING.md#compensation-off-lift-guard--2026-12-15).
No runtime bundle or device update was made for this change; the runtime below
is the last previously recorded installation, not this source revision.
Next: pinned Debian 12 ARM64 build and physical lift/flick acceptance. Very
short deliberate fast flicks may also be rejected; this is not spectral or
hearing protection. Output filtering and peak protection remain unchanged.

## Global Camera/Files and performance controls — 2026-12-14

**Implemented, natively built, installed and validated through the physical
launcher input path.** Final runtime:
`be517391eb7ded5cfaf953340ec51a126e44caa40bd8a7e03aaa45029304ea57`.
Owner setup is restored and Cutglass is open. Manual feel/listening acceptance
of the reorganised interface remains with the owner.
Global CAMERA dynamically shows shared linked controls or paired deck columns,
with explicit SINGLE/TWO DECKS framing and a 100% maximum. Global FILES owns
repeat/order and LOAD NOW/QUEUE NEXT; independent deck playlists, current tracks,
cursors and queues persist. Queue audio is prepared by the file worker; the
sample renderer exchanges prepared caches at the current track boundary and
reclaims them off-thread. Late preparation waits at the boundary. Holding,
reverse motion and stopped transport defer adoption.

Shift+MIX is the guide; MAC is the file browser. ENV resets pitch, Shift+ENV
selects 33/45, MOD toggles compensation with its LED showing active state.
Utility RIGHT5 restores opacity, RIGHT4 zoom/Shift fine. A held grip retains its
compensation until release. That revision used OFF/ON cards for ACTIVE and NEXT GRAB; the compact feedback above supersedes them.
Shift+Operator FILE previews five fading rows centered on selection. Preset or
five idle seconds cancels; expired presses cannot confirm a stale selection.
CURRENT is the sole interpolation policy; the old selector/path are removed.
MIXER only duplicates vinyl trim/cut; DJ EQ bands/trim and global type persist.
Redundant Input source/playlist cards and obsolete menu handlers were removed;
source choice includes FILE and MAC opens the browser. The guide now reports
fine adjustment for all eight DJ EQ encoders, including Deck 2 High.

456 Python checks and the complete pinned Debian 12 ARM64 build pass. New
native/decoded queue tests cover boundary adoption, late preparation,
hold/reverse/stop deferral, epochs, cancellation and ownership. Final physical
launcher-feed checks cover the camera layouts/families/cap, shortcuts, deferred
compensation, all eight EQ fine controls, both queues and popup cancellation.
Reopening restores separate playlists/current tracks/cursors/queues and EQ;
consuming a restored queue preserves the separate browsing cursor. No output
underruns/clipping occurred. Seven 12 Hz FLAC bursts using the identical native
library also had no inconsistent source steps, non-finite values, underruns,
clipping or limiting; peak speed was 13.8543×. Earlier loud-section PHONO
headroom findings remain separate. Original settings/playlist selections,
launcher metadata and both recordings were restored/verified. AGENTS.md now
requires an owner request before operational device-data backups.

See [detailed validation](VALIDATION.md#global-camera-file-queues-and-control-reorganisation--2026-12-14)
and [the complete control reference](CONTROLS.md). Next: owner tries the new
layout, shortcuts and queue workflow; no routine debugging is delegated to the
owner. Historical runtime identities below are superseded.

## Previous accepted scratch/FILE boundary fix — 2026-12-14

**Implemented, natively built, installed and validated through the physical
launcher's input path; the owner reports fast FILE scratching now sounds
consistently good.** The previously accepted
runtime is
`098248534495651dca82e3881add3e43dedabe72e54c31ef2dcc4ce7b9e1e87b`.
Earlier installation identities below are historical and superseded.

VINYL separates SCRATCH RESPONSE (STANDARD / SPINDLE GUARD / LEGACY ANGLE)
from independent per-deck ZOOM COMPENSATION (OFF / ON). Default STANDARD/ON
preserves FIXED 100%; the other three saved laws retain their behavior. Response
changes retain compensation. Both choices persist and appear in the seven-item
frozen COPY VINYL SETUP review, with explicit card help. Tracking, interpolation
selection and buffering stay independent. Captured scratches continue beyond
the rim/divider with their original deck. Background-down routing rejects
unprojected-record grabs. DYNAMIC MARKER adds a circular path only without
compensation, plus a brief mode hint, without capturing touch.

446 Python tests and the complete pinned Debian ARM64 build pass. Physical
launcher-feed checks cover every response/compensation choice independently,
12 STANDARD/SPINDLE GUARD × compensation × view combinations, five contacts,
independent releases/decks, inward/outward radii, full turns, beyond-rim/divider
captures, center protection, Operator editing, copy review/cancellation and
reopening. Measured interior source-travel error was below 0.000001 frame.
Original settings and launcher metadata were restored; both original recordings
were decoded and verified by checksum after reopening the final runtime.

Fast FILE checks used existing FLAC material at several sections, both
interpolation choices, compensated/uncompensated strokes, abrupt reversals,
cues and rapid jumps among three tracks. The first 41 diagnostic windows found
a real FILE-edge failure: a curve outside available content could accumulate
false speed against a clamped head, reaching 4,379× and muting. The fix projects
the held curve into FILE limits before differentiating it. It preserves interior
curves, their timing and the existing CURRENT/PREVIOUS choices. A new native
regression reproduces 2,880× before the fix and zero false motion afterward,
covering first/last boundaries and preserving inward motion/interior turns.
Eight repeated device jump/burst captures now have no inconsistent source steps,
peak measured rate 14.007×, and zero output underruns/clipping.

**Separate PHONO headroom behavior remains documented.** At louder 75/150-second
sections, fast uncompensated PHONO produced modeled peaks above full scale and
engaged the output limiter. DIGITAL, compensation ON, and a temporary lower-trim
comparison avoided that limiting in the tested cases. Source/PCM checks identify
limiter modulation separately from the fixed boundary fault; no PHONO model,
normalization, interpolation default or saved trim was changed. Do not equate
these finite PCM/feed checks with listening acceptance or reference fidelity.
A subsequent owner-operated gesture capture had consistent source motion, peak
rate 6.4205×, zero underruns/clipping and observable limiter engagement; the owner
then reported “sounds consistently good.” The reported fast-scratch case is
accepted by the owner. Broader reference fidelity, extreme-rate headroom and
end-to-end latency/feel remain separate work. See
[validation](VALIDATION.md#physical-installation-fast-file-scratches-and-boundary-fix--2026-12-14)
and [controls](CONTROLS.md#scratch-response-and-zoom-compensation).

## Explicit settings areas and deck vinyl setup copying — 2026-12-14

**Implemented, validated within the stated workloads and installed.** Settings separates GLOBAL,
DECK 1 and DECK 2. Global categories are DISPLAY, MONITORS, AUDIO, WORKFLOW and
TOOLS; each deck has INPUT, VINYL, MIXER, MONITORS, CAMERA and FILES. Every
card identifies its scope, and Operator stays within the current area's
category list. Header tabs select the editing scope; Shift+WIN/FIL retains
its existing focus/context behavior.

Pickup, tracking, mass, slipmat, all four travel choices and pitch range remain
independent per deck, preserving saved values and defaults. COPY VINYL SETUP
reviews those six choices for the other deck, defaults to Cancel, freezes the
source/recipient, and refuses Apply while recipient contacts are held. No
copy is queued for later. Mixer levels, sources, playlists, transport/cues,
record size, cameras and shared CURRENT/PREVIOUS are preserved. Pitch range
changes retain the recipient's fader fraction. VINYL TRIM and VINYL CUT now
live in each deck's MIXER, with explicit help explaining their multiplication.

Display preferences, marker style/count, panel/bars, monitor layout and warning
preferences are global. Waveform gain/window remain per deck with separate
global link switches. The redundant LINK LAYOUT switch is removed; every
travel mode remains. Globals have one canonical model and one saved schema-3
record. Existing deck VINYL differences are never globalized. Conflicting
legacy interface choices get an explicit first-upgrade review; no preferences
are overwritten before a choice, and conversion first backs up the original.

437 host/native Python tests and the pinned ARM64 build pass, including the
complete native/controller/audio/decoder/file/session checks and 32 coherent
multi-contact PCM comparisons. Physical launcher-feed checks passed separate-area navigation, independent
tracking/all-mode edits, copy in both directions, Cancel and held-recipient
protection, untouched mixer/source/A/B state, and independent setup persistence
across normal reopening. Final navigation/copy-cancel/LED-command checks and
framebuffer inspection passed. Settled two-file RISOGRAPH playback measured
59.94 fps with zero output underruns; no dense-stress or latency improvement
is claimed.

The installed tested runtime is
`4306b1ec33a55c90290ea2f199ae6a34e0b946dc02bd36a5ca69d7865a3fcd5b`.
Complete fresh app data and normal launcher metadata were restored. Both
recordings decoded and retained their checksums after reopening; owner
preferences remain byte-identical and each VINYL setup matches its original.
The app awaits only the explicit first-upgrade ENCODER OVERLAY OFF/ON choice;
no vinyl configuration or factory default was changed. The stock OS remained
read-only. Details are in
[VALIDATION.md](VALIDATION.md#explicit-settings-areas-and-vinyl-setup-copying--2026-12-14).
Earlier installation identities below are historical and superseded by this
task's final installation record. Manual visual/touch/scratch/listening
acceptance and the broader sound/latency work remain open.

## Dynamic marker, combined grip and artwork — 2026-12-14

**Implemented, validated within the stated workloads and installed.** DISPLAY / DYNAMIC MARKER is a
saved global ON/OFF setting, default ON, for all four travel modes and all
three deck views. VINYL / SCRATCH TRAVEL replaces the misleading OVERVIEW
TRAVEL label; it remains per deck. SETTINGS and MAC feedback now independently
represent Settings and the visible guide.

Multiple contacts on one record form a single radius-squared angular fit.
Membership changes contribute no travel, source reports retain one interval,
and lifting the first finger preserves motion history and the interpolation
latch until the final release. This is measured position fitting, without a
pressure sensor or a claim of matching real finger friction. Independent decks,
all four travel modes/defaults/saved choices and CURRENT/PREVIOUS are retained.

RISOGRAPH preserves the approved chassis pixels beside the left hand instead
of exposing replacement platter-fill fragments. FWD/REV pressed caps gain
inset relief while retaining normal typography, border and center artwork.
Reference files and normal caps are unchanged. The earlier rotating-reflection
and BAUHAUS line fixes remain included.

427 host/native Python tests and the complete pinned ARM64 build pass. Added
32 native multi-contact/handoff cases match the coherent single-finger PCM at
0 LSB; 54 legacy single-finger command traces remain byte-identical. Final
physical launcher-feed checks pass all 12 mode/view cases, moving handoff,
marker toggle/persistence, separate LED output commands and A/B deferral through
finger handoff. Framebuffer checks cover the hand print and both decks' caps.
Normal two-file playback measured 59.94 fps; dense five-contact 125 Hz stress
measured 44.65 fps. Both had zero output underruns. The dense frame-rate limit
remains open; this does not establish manual feel, audio fidelity or latency.

At this earlier checkpoint, the tested installed runtime was
`e2c73298ff49167003f2a7863697648dee5a0830d709d6641d1f7a6096bbb03c`.
The complete fresh backup and normal launcher metadata were restored; both
recordings decoded and retained their checksums after reopening. Saved settings
match, allowing only the new default-ON marker preference. The original BAUHAUS
palette, distinct per-deck travel flags and interpolation choices are restored.
The stock OS remained read-only. Detailed evidence and limits are in
[VALIDATION.md](VALIDATION.md#dynamic-marker-combined-grip-and-artwork--2026-12-14).
Owner-operated touch, scratch/listening and visual acceptance remain open;
keep every mode until that feedback justifies removal. Earlier installation
identities below are historical and superseded by this task's final record.

## Integrated record angle and reference graphics — physical checks 2026-12-14

Commit 4334aa1 from `experimental-record-angle` is integrated into the current
work. RECORD ANGLE is an experimental, per-deck opt-in alongside REAL MM,
ANGLE and FIXED 100%. Their behavior, factory FIXED 100% default and saved
selections are preserved. The pending angular-only override was replaced;
no mode is retired. The shared CURRENT/PREVIOUS scratch interpolation A/B
and its next-grab latch remain independent and unchanged.

RISOGRAPH and ORBITAL separate moving reference-surface detail from fixed
illumination. The build prepares the material/light caches; startup samples
fixed per-size vertex colors. Playback rotates UVs in the existing surface
batch, with no added GPU texture or draw pass. Added theme texture storage
stays 49,966,080 bytes, within the 50,998,272-byte limit. The bounded native
lighting mesh cache adds 2,211,840 UI-only bytes. Software rendering retains
the startup-composited static reference fallback.

BAUHAUS retains its source grid outside the platter and reconstructs the
right deck's concealed grid lines. Strictly bounded chassis UVs also fix the
missing BAUHAUS A/B and RISOGRAPH A caps: tiny negative coordinates caused
SDL to reject the geometry and fall back without the packed button quads.
Geometry, original reference PNGs, per-deck artwork, existing normal/pressed
typography, all sixteen themes, cameras and touch inverses remain intact.

**Validated:** 409 Python tests, the complete pinned native Debian 12 ARM64
build and its required native/controller/audio/decoder/file/session checks,
plus 54 byte-identical complete legacy gesture-command traces against the
unchanged revision. Physical GR-2 launcher-feed checks exercised all four
travel choices on both decks, Operator/touch selection, five injected contacts
with independent release, interpolation deferral and next-grab adoption, and
restart persistence of RECORD ANGLE and PREVIOUS. These contact checks do not
replace owner-operated touchscreen or scratching acceptance.

Physical framebuffer captures covered both RISOGRAPH/ORBITAL records at four
measured quarter-turn phases, with rotating detail and stationary broad
reflections. BAUHAUS captures confirm continuous lines and restored FWD/REV
caps. Earlier checks also exercised FWD/REV, pitch endpoints and focus ownership
on both decks in all six illustrated themes; the corrected renderer was then
checked again on the final build. Matched playback measurements with two
synthetic file decks retained about 59.94 fps and zero output underruns. See
[the detailed validation](VALIDATION.md#integrated-record-angle-and-reference-graphics--2026-12-14)
for draw-time costs and workload limits.

The complete application data and normal launcher entry/metadata were backed
up before tests, restored and verified byte for byte before reopening. Both
existing capture WAVs decoded successfully and retained their SHA-256 hashes
after reopening. Saved preferences match, apart from the new false opt-in flag.
At this earlier checkpoint, the tested runtime was installed with the owner's original settings restored:
`b6e088ae5343927c78f4a942126ad7bed06f1f88e2a5ce1efb68f31d803ea371`.

**Awaiting owner acceptance:** visual fidelity on the panel, physical touch,
scratch feel/listening and comparative mode preference. The finite protocol and
playback checks establish no turntable equivalence, end-to-end latency or
endurance claim. Keep every travel mode and both interpolation choices until
owner testing and feedback justify a change. The broader settings-scope and
core sound/latency acceptance work below remains open. Later sections retain
historical implementation checkpoints; their installation IDs are superseded
by the latest task installation record above.

## Live scratch interpolation A/B — validated, owner comparison pending

Settings → VINYL → SCRATCH INTERPOLATION offers CURRENT (default) / PREVIOUS.
The saved choice applies to both decks independently of Camera Link. PREVIOUS
selects the motion-profile behavior immediately before e52326b; CURRENT retains
that revision. Both preserve earlier queue, tangent, recovery and release fixes.
The native engine latches the choice on the next record grab, so edits do not
reshape held/queued strokes. No restart, sample replacement, resampler change or
audio-buffer change is needed. Direct/stabilized tracking remains independent.

An isolated candidate based on the installed theme/settings source keeps the
existing geometry, travel choices, calibration and MAC mapping for this A/B;
pending artwork, direct MAC guide and angular-only travel changes stay separate.
Host tests: 389 Python cases passed for this candidate; 391 passed in the later
working-tree candidate. A native switch test verifies sample-identical active
strokes despite edits, safe release and next-grab adoption. Thirty-six complete
PCM/position/velocity traces match the respective archived versions byte for byte.
Physical feel and preferred sound remain awaiting the owner’s live comparison. Physical protocol checks passed both-deck
editing, held-stroke deferral, next-grab adoption and restart persistence. The
physical fader readback/pickup/settings roundtrip also passed. Matched combined
playback was 59.94 fps for each policy, with zero output underruns. Runtime
`1037a231fbbeccbade76fabf337904c67ea23c16f4b066b29469288fdb4765ca`
is installed; original data and recordings are restored. See the latest dated
[validation record](VALIDATION.md).

## Camera-only linking and monitor links — validated baseline

FX links only camera zoom/pan in the active single/combined family. Presets,
contact region, markers and BPM visibility stay per deck. MONITORS has separate
LINK LAYOUT / GAIN / WINDOW switches, default OFF, independent of FX; style and
opacity remain global. Each waveform lane uses its own gain/window. The bank
selection and physical fader readback/pickup target persist correctly. The
source and physical checks for these baseline features are recorded in
[VALIDATION.md](VALIDATION.md); later artwork revisions are tracked above.

## Original themes, retained NOIR and shared pitch faders — validated 2026-12-14

The owner rejected the generalized appearance family. All nine original themes
are restored; NOIR retains its approved studio charcoal style. PAPER II is
removed. Every theme has a neutral metal pitch-fader cap, recessed rail and
clear ticks, preserving pitch range, travel, hit geometry and deck ownership.
Controlled 1024×600 combined renders match each original theme outside the
20×60-pixel fader areas; NOIR likewise matches its approved refined frame
outside those areas.

Full native Debian 12 ARM64 build and required validation passed, including
375 Python tests and native graphics checks. Physical runtime
`482b53db83a4330cb6acde26a29a52a484b0d8f998b8a20afe4cfe29c1fe060f`
was installed and all runtime hashes verified. Launcher-feed checks exercised
all ten shared palettes, both pitch-fader endpoints/centre (Deck 1 ±10%,
Deck 2 ±8%), stable focus and peer values. Frame capture passed, with zero
reported output underruns. Original data was restored by checksum; recording
hashes still matched after reopening. These are protocol-driven physical
checks, not owner-operated touch or aesthetic acceptance.

The owner approved six additional concepts: DUB, BAUHAUS, RISOGRAPH, ORBITAL,
INDUSTRIAL and ARCADE. These additions are now implemented above, preserving
the existing themes. Artwork must be cached before playback and physical frame
timing/audio-underrun comparisons must gate acceptance.

## Earlier generalized appearance family — rejected and superseded

SILVER implements the refined brushed-metal/cream-and-sage direction; NOIR
implements satin charcoal with steel-blue/copper accents and black pressings.
The other dark themes share satin chassis, dark machined caps, restrained
lowercase sleeve printing and muted colored pressings while retaining their
own color families. All palette changes still apply to both decks together.

PAPER is preserved: its original palette, native chassis path, sleeve artwork,
typography and black/ruby pressing colors remain unchanged. A controlled
before/after software render of its complete 1024×600 combined frame matched
byte for byte. PAPER II is implemented as a separate warm-ivory candidate,
with petrol/terracotta accents and black pressings. Existing saved PAPER
preferences are never migrated to PAPER II. Owner inclusion/appearance approval
of PAPER II is pending; do not install this candidate on the physical instrument
until that decision is received.

Validation: full pinned native Debian 12 ARM64 build and required checks passed,
including 375 Python tests, native graphics/material checks and the two-deck
application pipeline. Cached labels/Settings previews cover all eleven themes;
control-guide text/contrast checks pass. Materials are generated before audio
starts, using the existing texture sizes, record atlas/fallback and draw/hit
geometry. No appearance generation was added to playback or audio callbacks.
Candidate runtime identity:
`5fc1672925d1727421d1401500ee8ba75cc57b9c5678971648c240b1ca498e06`.
The physical instrument still has the preceding shared-theme fix described
below. Next: owner decides on PAPER II, then physical install/validation of the
refined family with a fresh data/recording backup. See
[VALIDATION.md](VALIDATION.md#refined-theme-family--2026-12-14) for evidence limits.

## Shared color theme — implemented, installed and validated 2026-12-14

DISPLAY → PALETTE always changes both decks through touch or Operator,
independently of VIEW LINK and focused deck. Individual selection is removed;
distinct deck artwork/materials and the black-vinyl override remain. Older
saved palettes migrate to the selected deck's valid theme, falling back to the
other valid theme or SILVER. Settings help, View Link footer, illustrated guide
and [CONTROLS.md](CONTROLS.md) describe the shared scope. Earlier per-deck-palette
descriptions are superseded.

The full native Debian 12 ARM64 source build and required validation passed,
including 374 Python tests and the two-deck native application pipeline.
Source-lock checksums match. Physical GR-2 runtime
`a8bb340dc63845d151b1a9cd676ee23caaa6a60300ed1ad0de5d0f2be9fcbc42`
is installed and every runtime manifest hash was verified. Launcher-feed checks
on the physical instrument completed 80 touch/Operator palette edits across
all ten themes, both focus selections and both View Link states, preserving
nonvisual state with zero reported output underruns. Shared save/reopen and
Settings frame capture passed. Original data was restored by checksum; both
recording hashes also matched after reopening. This is protocol-driven physical
validation, not owner-operated touch/encoder or aesthetic acceptance. See
[VALIDATION.md](VALIDATION.md#shared-color-theme--2026-12-14).

The source appearance refinements are recorded above; this installed build
predates them.

## Historical direction and installation evidence from December 2026

Item 6's **numerical audit and selected physical ruler/finger checks pass**;
broader acceptance remains partial. Audio investigation resumed on 2026-12-14
after an unattended FILE playback freeze and is now paused at the owner's
request pending reproduction; see the investigation below.
The owner confirms the 50/20 mm rulers and temporary 30/60/10 mm
markers, signed REAL MM / 100% strokes on 7/10/12-inch records without jumps,
and a stationary finger during zoom changes. Valid 7/12-inch native traces agree
with the reported-coordinate travel reference; the 10-inch result is visual
confirmation only because its capture window expired. A recording-start boundary
invalidated earlier 7-inch attempts; the successful repeat starts inside history.
Saved data, preferences, normal entry/metadata, brightness and all installed
hashes are restored and verified; the app reopened ready/stopped with zero
new-process output underruns after calibration. The owner subsequently resumed
playback. No application behavior, defaults or installed runtime changed.
See [the physical evidence](VALIDATION.md#physical-travel-markers-and-finger-checks--2026-12-14)
and [calibration reference](TRAVEL_CALIBRATION.md). Other travel modes, a broader
physical matrix, independent sensor accuracy and reference-deck feel remain open.

### Unattended FILE freeze — investigation paused, 2026-12-14

The reported complete freeze is **not reproduced or fixed**. The first
track had played unattended; earlier Operator use and occasional scratching
are context, without an established causal link. Previous-boot journal and
kernel crash records were unavailable after reboot. The retained status had
about 39 minutes of output and 32 output underruns.

Two eight-round MIX-view track/source/scratch checks and 64 distant FILE seeks
added no output underruns. One run materialized all 3,870,720,000 history bytes
before audio started. Resident memory across the 64 seeks ended 440 KiB above
its initial sample, without sustained growth. A subsequent 371-second
continuous first-track/next-track window also added no output underruns.
These are finite, instrumented application checks, not a long-run leak exclusion
or listening/touch acceptance.

A separate USB receive stall **was reproduced** while host audio continued;
FILE playback and drawing kept advancing. Read-only inspection establishes
different driver contents in the boot image and root module tree, not which
is vendor-stock. Cutglass has no bundled/per-app USB controller driver.
An attempted persistent module-selection correction changed a root module and
six dependency indexes, but reboot still loaded the unchanged boot image's
driver. The boot image/configuration were not changed. The owner explicitly
authorized a one-time rollback: the original module and all 13 saved module
indexes now match independent pre-task backups, and the OS backup directory
created by the experiment is removed. Reboot verified both the root and boot
filesystems read-only, with the original boot driver still active. The owner
prohibits further writable OS remounts. Saved application data, captures,
preferences, entry/manifest and package hashes were restored and verified.

The owner stopped root-cause investigation and will report if the freeze can
be reproduced. Do not continue testing until requested. Retain the existing
OS driver; do not introduce per-app driver switching or OS/boot edits.
Any future diagnostic artifacts belong in writable application/data storage.
See [the evidence and limits](VALIDATION.md#unattended-file-freeze-and-usb-driver-identity--2026-12-14).

### Item 6 follow-up tests — session-close handoff

The owner ended the preceding calibration session after this handoff. Its audio
pause was superseded by the freeze investigation above; further calibration
gestures remain separate work. Software audit: `a51abf0`; physical record:
`04455cf`. Installed runtime and package identity below remain unchanged.
All 373 Python checks and required pinned native gates passed for the audit.
The normal app and original saved setup are restored; temporary stroke markers
are removed. The owner resumed playback afterwards; check current activity on
resumption rather than assuming the instrument remains stopped. A brief apparent
analog-output loss was resolved by the owner raising the external speaker volume;
no GR-2 routing or mixer changes were made. A fresh test session needs a newly
armed recorder and visual guide.

**Already accepted within the recorded scope:** owner ruler confirmation of
50/20 mm and marked 30/60/10 mm distances; no-jump REAL MM / 100% up/back strokes
on 7/10/12-inch records; valid native-position comparisons for 7/12-inch; steady
physical contact during programmed 100% → 231.6367% → 100% zoom. Do not repeat
these baselines merely because broader item 6 acceptance remains open. See
[the detailed evidence](VALIDATION.md#physical-travel-markers-and-finger-checks--2026-12-14).

**Prepare each physical session:**

1. Establish instrument availability and have the owner present for actual
   ruler/finger observations. A millimetre ruler is sufficient for geometry;
   speakers and a turntable are not required. Reference feel/listening remain
   separate, deferred work.
2. With no held contacts and both motors stopped, back up all application data,
   existing captures, preferences, normal entry/manifest and ownership/modes,
   plus brightness. Verify an independent backup by per-file hashes before
   changing settings or driving input. Record the installed identity and each
   deck's existing mode, tracker, travel choice, camera and record size.
3. Use a temporary, touch-through guide showing the actual spindle, starting
   crosshairs and stroke endpoints. At 100%, the previous guide used 30/60 mm
   rightward starts and a 10 mm upward segment, with the spindle at (300,300)
   screen pixels. Check the guide with the ruler when its calibration changes.
   At other zooms label screen millimetres and record millimetres separately;
   place the camera so the complete stroke stays visible and inside the record.
4. Ensure available material on both sides of the head. For LIVE, allow capture
   to accumulate and use Shift+Play to move near the newest captured position,
   preserving the stopped motor. Verify headroom for the planned backward and
   forward travel before each attempt. For FILE, begin inside the playlist,
   away from its limits. Earlier head-at-start attempts blocked upward travel;
   exclude boundary-limited attempts from mapping acceptance.
5. Confirm the recorder is armed **immediately before** asking for the gesture.
   Keep it armed until completion or explicit cancellation; re-arm after any
   timeout. The earlier four-minute window expired before the final 10-inch
   capture. Retain the native-position baseline before contact and the full
   stroke/release interval. The native diagnostic ring holds four seconds;
   longer gestures need bounded overlapping snapshots with exact output-frame
   ranges, checked overlap and no gaps. Keep diagnostic disk writes outside
   mixer/source locks. Take a final snapshot after release and verify the
   contact/interval is actually present before declaring a numerical result.

**Next checks, in order; use a staged matrix rather than asking for every
combination at once:**

| Stage | Setup and gesture | Required evidence / remaining question |
| --- | --- | --- |
| 1 — finish the missing measurement | 10-inch Deck 2, REAL MM, 100%; yellow 60 mm start → 10 mm up → start; pause at both ends, then lift. Motors stopped; head inside available history. | Obtain the missing quantitative trace. Existing owner confirmation already covers both directions without a jump; this is a capture-completion check. |
| 2 — radius and deck consistency | REAL MM / 100%, fixed record size; 30/60 mm starts with the same measured stroke on both decks. | Record actual contact centroids and stroke lengths. Check the declared radius dependence; nominal crosshair placement alone does not establish an exact 2:1 ratio. |
| 3 — zoom and travel policies | At one known record-relative radius, compare 50/100/200% zoom in REAL MM and FIXED 100%; then ANGLE. Use marked, visible paths and change one variable at a time. | Compare with each policy's endpoint reference below. Keep world radius and measured screen radius distinct. Retain each deck's saved choice; this is not a request to change defaults. |
| 4 — tracker, release and held-camera behavior | Compare DIRECT/STABILIZED on slow signed strokes and reversals; radial movement; stop/pause before lift; moving release; pan/zoom while holding in single/combined views, including the other deck. | Keep contacts independent. Separate actual finger drift/encoded-cell variation from camera-induced travel. Check final velocity, cancellation, ownership and absence of unexpected source displacement; retain owner observations with the trace. |

**Reference and evidence rules:** at REAL MM / 100%, a straight vertical stroke
of length `L` starting `r` mm directly right of the spindle has angular change
`atan2(±L, r)`. For a world radius `r` at zoom `z`, use `atan2(±L, z*r)`;
FIXED 100% multiplies that angle by `z`. ANGLE uses wrapped screen-pixel polar
angles, including unequal X/Y pixel densities. General paths use their measured
endpoint angles. The circular-arc rule `s/r` is not an exact straight-stroke
reference. Convert mapped radians using `48,000 * 1.8 / (2*pi)` source frames;
the 33⅓/45 RPM choice changes motor behavior rather than this hand-angle unit.

For every accepted case record deck, source/mode, record size, calibration,
camera/zoom, travel policy, tracker, source bounds, contact IDs, original source
timestamps, reported coordinates/rounding cell, full native frame range,
displacement/velocity and counter changes, plus the owner's visual observation.
Use the declared reference without fitting it to native positions. Report
deviations and cell/placement uncertainty; a received-coordinate match does not
independently establish physical sensor accuracy. A missing trace permits only
an explicitly labelled visual result. A boundary hit, recorder timeout or lost
contact requires investigation/repetition rather than a pass.

Finish by restoring and verifying all saved hashes except live status, the exact
saved-data file set, preferences and entry/manifest bytes and ownership/modes,
brightness and installed hashes. Reopen normally ready/stopped with no contacts;
verify new-process output counters and remove temporary guides/captures from
application data where absent originally. Keep operational helpers and raw
captures outside source deliverables. Update this roadmap and VALIDATION.md with
accepted scope and remaining limits, commit the completed task, and verify the
source-only export against committed files. No audio, end-to-end delay or
reference-turntable claim follows from these visual/geometry checks.

Handoff validation: local links, whitespace, unchanged application/tests/source
lock and the original assessment retained exactly once. No new runtime build or
physical acceptance result is claimed by this documentation update.

Item 1's cue/source-head seams and scratch-profile corrections are
**implemented, validated within the declared workloads and installed; broader
sound/latency acceptance remains partial**. Source jumps blend 64 outgoing
samples into the incoming reconstruction. Timely refinement retains the chosen
C1 onset/finish, and an already known stationary successor uses the fixed-time
finish from the preceding span's start. Endpoints, source deadlines, uncapped
travel, reconstruction support and output buffering remain unchanged. Genuine
opposing tangents and rational monotone curves retain their existing policy.

All 369 Python checks and the complete pinned native build pass. New signed
real-queue regressions retain exact endpoint/time/current-state continuity and
add no recovery time; all earlier recovery, analytic-join, coalescing, controller,
72 whole-gesture and 76 release gates remain required and pass. The captured
1,086-command ARM64 replay removes all 409 excess-rate frames, reducing the
peak from 3.964123× to 3.384995× with unchanged remaining times/deadlines.

Normal-runtime checks on the physical GR-2 now pass the original continuous
waveform and 3.5× rate gates:

- All 32 cue recalls during peer scratching: 436,152 frames per deck, including
  every fade/gain-ramp frame. The former 17 cue seam failures become zero;
  scratch peak is 3.400868× and cue-deck peak step 0.006622 full scale.
- Three-minute dual scratching: both full 189.10-second streams, 9,076,848 /
  9,076,904 frames, peak rates 3.388997× / 3.383113×. Every frame passes, with
  exact overlaps and no gaps; all six selected workflow windows also pass.
- Separate held-replacement repeat: both complete 35.16-second streams,
  1,687,680 frames each, including the 64-sample adoption fade and stopped Deck 2
  while its peer scratches. Peaks are 3.425791× / 3.384835×, with no gaps or
  waived transition/silence frames. Adoption stays stopped and preserves the peer.

All these finite workloads add zero output underruns and sampled cache
boundaries. Original saved data/capture hashes, exact preference/launcher bytes
and ownership/mode, brightness, installed hashes and ready/stopped state are
restored and verified. Checks use protocol-driven gestures and application-
accepted PCM; they do not establish physical touch/control feel, post-DAC sound,
reference listening or complete touch-to-output latency. Continuous diagnostic
writing lowers the sampled dual-phase UI minimum to 8.43 fps and arrival age
reaches 97.327 ms under that load. The targeted replacement repeat also logs
a retained 1,278.647-ms application input-age spike with correctly paced
producers. Three valid timing follow-ups have not reproduced it: profiled
replacement maxima are 53.689 ms with diagnostics and 25.833 ms without;
a lower-overhead run reaches 24.538 ms. Rendering-thread generation-2 collections
also take 37–42 ms and coincide with a smaller processed-input pause. The long
spike remains unresolved. These are application/component observations, not
physical touch-to-output results; waveform agreement does not close timing
acceptance. Earlier failed runs remain in VALIDATION.md.

- Installed runtime: `2fb91896d0d5a8044a098774b6ae0692e4260a2470a300021fb19f0edb46ac60`.
- Package SHA-256: `28b34bb22a7ac2e8636121bbdc41a1eb2c132e980e0d4b0820b5d2f145c0c84b`.
- All 52 package files verify and pinned provenance matches the source lock.
  Earlier analytic joins, delivery-aware recovery, touch-cell transform, cache
  prepend, input-cost/binding, allocation/recorder and reconstruction corrections
  remain included. The selected UI/control contract below is retained.

When audio work resumes: attribute the rare long input gap with external, nonblocking sampling;
quantify the observed allocation/collection component before changing it. The
instrumented diagnostic/no-capture comparison is recorded in
[the timing follow-up](VALIDATION.md#input-delay-attribution-and-diagnostic-load-comparison--2026-12-14).
Then broaden
ordinary source/mixing and material checks, independent analog/reference listening and complete physical touch-to-output measurement
under load. Clearly bounded extreme paired-rate/output-worker limits remain
open behind those core checks. Items 1, 7 and 10 stay partially complete; no
finite PCM pass closes their separate acceptance gates. See
[current motion/workflow validation](VALIDATION.md#preserving-refined-onsets-and-known-stops--2026-12-14),
[cue seam evidence](VALIDATION.md#cue-recall-seams-during-peer-scratching--2026-12-14)
and [the benchmark protocol](AUDIO_BENCHMARK.md).

## Prior UI installation context — historical package identity

The preceding UI baseline includes stereo DJ EQ, its default lit EQ bank,
Classic/Isolator type and utility toggle, plus FX View Link and confirmed
Operator input selection. It also retains curve graphs, FIXED 100% scratch
travel, Tools/brightness, SIMPLE scopes, compact full-width stack and bottom
status. Focused physical checks are recorded in the current task below; owner
listening/tactile acceptance remains open.

The selected visual, Settings and guide/mapping tasks are implemented and
installed. The owner has now authorized unattended continuation through the
remaining roadmap, including physical checks, and asked for autonomous progress
without questions while away. Earlier broad-work pauses no longer gate that
requested continuation. Manual listening, reference comparisons and tactile
acceptance still require evidence; authorization is not acceptance.

That earlier physical installation included the themed contextual guide,
revised performance mappings, overlay transparency fix and atlas renderer:

- Source implementation: `65c4466` (narrow View Link and clearer Camera/Display
  settings, retaining the preceding fine-edit/reset/source-BPM/camera-slide update).
- Bundle identity: `f30b9f9db4e94693c4f13a2914d95898c4052b03ade4c3995258498d1bec87d0`.
- Package SHA-256: `578fb3f082b131684922f8b077070814161e13e42262d02365e2f5c13352eb83`.
- Pinned native Debian 12 ARM64 build passed all 345 Python tests and required
  graphics, engine, session, decoder and file-integration gates.
- Protocol checks on the physical GR-2 confirm that all removed link fields stay
  independent through FX enable, edits, focus changes and reopening. Retained
  camera linking preserves held contacts and single/combined family isolation.
  Physical display captures confirm the new card/help and taller Display cards.
- The preceding source-BPM batch measured 310.7–320.6 µs CPU per 128-frame block
  in two five-second dual-scratch fixtures with zero underruns. This UI/link-only
  update does not establish a new audio-cost benchmark or close audio acceptance.
- Owner-operated feel, listening and reference fidelity acceptance remain open.
  See [current validation](VALIDATION.md#narrow-view-link-and-settings-clarification--2026-12-13).

Older references to the installed `e5f2d2d` build, nine palettes, pending theme
installation, automatic help, corner SLOW pads or WIN toggling decks are
superseded. Do not recover current instructions from those historical notes.
The guide is available through Shift+MAC and defaults to preview-only.

See [atlas evidence](VALIDATION.md#single-batch-colored-record-surfaces--2026-12-13)
and [current control validation](VALIDATION.md#cue-chooser-and-camera-control-physical-update--2026-12-13).

## Narrow View Link — installed and validated

The former VISUAL SCOPE is now VIEW LINK in CAMERA; FX retains its toggle and
lamp. It links zoom/pan within the active view family, single-view preset/region,
marker style/count, BPM visibility and scope style/gain/window. Palette, monitor
layout, overlay opacity, encoder panel visibility and both lower-bar visibility
choices always stay per deck. Enabling still copies current linked values to
the peer absolutely. Saved link preferences retain their state and narrower scope.

The card lists linked groups, its selected footer lists independent choices,
and explicit ? help explains copying and camera families. Moving the switch to
Camera reduces Display from nine dense cards to eight taller cards. All 345
Python checks and required pinned native gates pass, including a real-session
save/reopen regression with different linked-deck appearance/visibility choices.
Physical input-feed checks confirm both-deck local edits of every removed field,
FX re-enable copying the active camera while both records remain held/stationary,
separate releases, view-family isolation and persistence with linking enabled.
Inspected physical captures show the Camera summary/help and taller Display cards.
Output underruns remain zero. These are protocol/display checks, not manual
encoder/touch feel or a new sound-quality measurement. A fresh complete data
backup and launcher entry/metadata were restored, with capture hashes and
brightness verified after reopening. The updated app is ready/stopped with no
contacts and zero underruns.

## Settings, source BPM and camera update — installed and validated

Shift+Operator turn fine-edits numeric Settings cards directly from Items and
in value editing; Shift+push retains Back. Tools now offers RESET ALL SETTINGS
with confirmation initially NO. Reset restores both decks and shared controls,
calibration and brightness, while retaining recordings and loaded playlists.
EMBER vinyl now matches Deck 1 yellow / Deck 2 red. The BPM display follows
original source audio and nominal RPM/pitch, independently of scratching.
Single-deck switches ease over 240 ms into each destination's own saved camera;
rapid switches retarget from the visible pose. Combined framing remains fixed.
The obsolete performance size/zoom/travel legend is removed; Settings retains
those controls.

343 Python tests and all required pinned native gates pass, including the
original-PCM tempo estimate and real shared-session reset integration. Physical
protocol checks cover fine edits in both directions, default-No reset/cancel,
confirmation, reopening, source BPM during dual scratching, nominal pitch/RPM,
other-deck routing, individual saved cameras, rapid retarget and held contacts.
The obsolete legend is absent in inspected physical display captures; Ember
matches each deck accent. Combined view retains its x=512 split. The short
scratch fixtures have finite nonzero output and zero underruns. This is measured
application behavior, not manual panel/touch or reference-fidelity acceptance.
Shared PCM recovery and build-selection fixes below are included; fault-recovery
behavior is covered by native fixtures, not a physical suspend/disconnect test.
A fresh full-data backup, launcher entry/metadata and brightness were restored
and verified after testing. Capture-file hashes match before and after reopening;
the new build is ready, stopped, with no contacts and zero underruns.

## Current control and monitor update — installed and validated

The source now includes Shift+REC cue clearing, cue/playlist monitor landmarks,
proportional curve graphs and matching input/curve choice cards, the delayed
FILE-mode input-preview race fix, repeated MIX focus toggle, MOD nonzero-pitch
lamp, removal of the performance RESET button, Shift+utility ZOOM opacity and
FX VISUAL SCOPE linking. Linked cameras copy absolute values within the active
view family; combined cameras never overwrite single-view framing. Utility
RIGHT5 is free; assigning Record Mass was proposed but not accepted. Vinyl cue
artwork remains postponed. Pan/zoom use smaller direct steps and moderate
acceleration; shifted vertical pan is faster. Direct pan/zoom edits have no queued animation; single-deck view switches now have the separate transition described above.

All 320 Python tests and required native packaging gates pass. Protocol-driven
checks on the physical GR-2 verified the controls, view-family isolation and
landmark rendering. Dual-deck scratching measured 313–315 µs CPU per 128-frame
block with zero underruns in two five-second fixtures. Physical detent feel,
finger-operated pan/zoom and listening acceptance remain open. Saved data, launcher entry/metadata and brightness were restored; both current
capture WAV checksums match the fresh pre-test backup. The app reopened ready,
stopped, with no contacts and zero underruns. This backup does not recover the
earlier overwritten recording described in the recovery entry.

## Fixed screen-center combined view — installed and validated

The owner reported that side meter docks moved the Deck 1+2 split. Combined
framing, draw clips and touch geometry now use equal 512-pixel screen halves;
the divider is fixed at x=512 rather than the center of the meter-free region.
Read-only monitor lanes overlay these halves. Footer visibility and all six
meter layouts cannot move the split. Single-deck cameras remain separate.

All 321 Python checks pass. The new regression reproduced the old side-dock
failure, then passed all six layouts, four footer combinations and both focused
decks. Existing software SDL compositing checks now inspect pixels immediately
on either side of x=512 and assert the rendered one-pixel divider is centered.
The complete native build passes. Physical display checks confirm the actual
center pixel across all six layouts and with both footers hidden; two independent
held deck contacts survive MIX focus changes and separate releases. Output
underruns stay zero. The then-unfinished audio recovery investigation was not included in this
installed package; its later source candidate is recorded below. Saved data, capture checksums, launcher metadata
and brightness are restored/verified. The app reopened ready/stopped with no
contacts and zero underruns.

## Valid extreme-rate measurement fixture — source validated; finite physical rerun recorded

Roadmap item 1: the earlier delivered-output stress fixture mixed high-rate
cost with angle wrapping and muted output. A new 48-ms controller/native probe
uses four-ms source intervals, declared scheduling/guard alignment and retained
100-Hz material. It proves source displacement, endpoint completion, steady
rate, full gain and phase-aligned output in both directions through 63.83×.
Preflight compensates FIXED 100% camera zoom and rejects wrapped angular steps,
hidden contacts and rates lacking reconstruction headroom. It supports both
combined-view touch halves without crossing the divider.

All 332 Python checks and ten host/native-ARM64 signed rate cases pass. The worst
observed source-position error is 0.00000131 frames, output gain remains 1 and
PCM RMS error is below 0.00001. These are software-only correctness checks with
ideal precise coordinates; they establish no sensor behavior, CPU deadline,
FILE-cache pressure or delivered GR-2 audio. The fixture is a required native
source-build gate and the complete pinned ARM64 build passed it automatically.
The checksum-handling follow-up also passes the complete pinned native build,
including all 332 Python checks and required native/decoder integrations. No reconstruction quality or
travel cap was changed. Next physical cost comparison must use preflight-valid
inputs and reject muted/boundary windows rather than interpreting them as passes.

The later installed-build rerun now uses these preflight checks with short
unwrapped strokes and checks retained output PCM against known source phase.
It reproduces actual output underruns near 64×; pickup-change bursts fail at
31.71× as well. This supersedes the pending-rerun status, without closing the
remaining sustained/source/loading, external-output or listening gates.
See [current evidence](VALIDATION.md#item-1-output-worker-reproduction--2026-12-13).

The source-build dispatcher now also treats the runtime archive and its SHA-256
file as a pair: successful legacy/current builds receive a fresh canonical
checksum, failures restore both previous files, and a checksum-backup failure
restores an archive already moved aside. First-build failures leave no partial
archive/checksum. The regression fixtures cover these cases. No runtime source
changed in the rate-fixture or checksum work; the previous rate package differs
from the recovery candidate only in provenance and its manifest.

Historical source candidate at this checkpoint: `ec43020` (rate fixture `ca4d47f`, recovery
implementation `b67a04f`). Runtime identity
`ef91f096dcee68973290e946dd97bc92a40538a7531f1d938b9670d9967ab27c`;
package SHA-256 `435426d2dd61f91bbfd964fee3e12f1f4a3569f23a2bb24606b9cc6eb8274386`.
The 49-file bundle, source-lock provenance and canonical checksum verify. It is
not installed at that checkpoint; the owner was using the centered-view build.
No physical device was accessed or updated in that source follow-up. Later
installed revisions include these changes; use the current installation record
above rather than this historical package identity.

## Shared audio recovery — installed; physical interruption checks pending

Roadmap items 1/2: an interrupted read previously called start on an already
running capture stream; the new regression reproduced that failure. Shared
session workers now retry EINTR unchanged and do not count it as a recovery or
xrun. Suspend recovery owns a cancellable resume loop instead of the ALSA
convenience helper's internal wait. Successful resume retains running capture;
prepare fallback restarts capture once, while playback starts through writes.
Failed preparation/start retain errors and the existing close/reopen path.

All 321 Python checks, focused ARM64 session I/O/recovery tests and host
ASan/UBSan recovery checks pass. The stateful tests cover all three streams,
resume retry/interruption/fallback, failure telemetry and joined shutdown while
all streams remain suspended. The initial candidate passed the prior native
build suite, with the new recovery fixture passing separately. A further
required check uses real ALSA null PCM handles: the old wrapper
fails the interrupted capture check and the corrected wrapper passes. The builder
now declares libasound2 explicitly. An audit found that the cached archive
runner retained its older required-test list. Source selection now delegates
to the selected revision’s own build rules, preserving prior bundles on failure
and retaining older-revision compatibility. All 326 Python checks pass, including
real child-process selection/failure fixtures and rejection of an embedded
prebuilt archive as build output. The complete native build now passes all 326 Python checks and required native
gates, including the recovery and real-ALSA checks executed automatically by the
selected source’s build rules. The 49-file bundle verifies and its provenance
matches the source lock. This candidate
was not installed at that checkpoint; later installed revisions include the
recovery changes, as recorded in the current installation above.
Actual analog/USB interruption/recovery and delivered-audio acceptance remain
open. Legacy standalone deck workers are outside this shared-session change.

Earlier validated candidate: `0a90328` (recovery implementation `b67a04f`);
source archive SHA-256 `c37d2fb9d17ee9d89afb798b361756b6c2c3b7a9156aedc0e4bb6b7110745332`.
Runtime identity `c9d44ad136984d57517db674e53e3873589433cbed3f3d24b50cdd623b39da7f`;
package SHA-256 `3177638a848292455d19db6e2e54d56535ace9de995cdf62b4ec760eb2f56899`.
No physical device was accessed or updated in that source follow-up. The later
installation supersedes the pending-install step; actual interruption/recovery
validation remains open.

## Startup artwork preparation — installed with the centered-view update

Roadmap item 4: a pixel-preserving CPU preparation change combines world/tint
atlas generation and reuses groove calculations only where their original
floating-point coordinates match exactly. It removes the temporary 16 MiB square
used for each production atlas. Chassis screws skip distance calculations outside
their bounding squares. No rendering, camera, sound or texture-resolution change
is intended. This implementation is included in the installed centered-view build.

All 320 Python tests, full-size host pixel comparisons and graphics ASan/UBSan
checks pass. Three-run host comparisons retained all output hashes and reduced
median atlas-generation CPU time by 32–43%, and chassis generation by 35%.
These are software-only measurements, not GR-2 startup claims. A reproducible
compute-only probe is documented in BUILDING.md. The complete pinned ARM64 build
passes all 320 Python tests and required native/decoder integrations. A separate
ARM64 software comparison retained identical hashes and reduced median atlas
CPU time by 43–52%. The library rebuilt from another path and repacked bundle
were byte-identical. The combined update opened and rendered on the physical
GR-2 across all six monitor layouts. A controlled physical startup-speed
comparison and broader performance acceptance remain pending.

Original standalone candidate implementation: `edbae7a`; runtime identity
`a5cb853723f3ab938b31283d1c00b5acd1bc276d47fb7dfbaf38383383634157`;
package SHA-256 `2c65febe138c1dd52e212db7278f6bd5546dbba4389f76572f7f189d5ead9bc1`.
That standalone candidate was not installed separately. Its implementation is
now included in `a8350af` and the current 49-file bundle above verifies.

## Audio deadline follow-up and package installation — 2026-12-13

Roadmap items 1/10 remain partially validated with explicit extreme-rate limits.
A fresh physical CPU-3 compute-only probe reconfirmed paired high-rate DIGITAL
cost above the nominal 128-frame budget. Exact-output loop splitting and pinned
compiler tuning did not produce a useful improvement and were discarded.
Production reconstruction quality, travel and compiler flags remain unchanged.

A separate protocol-driven test of the actual FIFO output worker held both FILE
decks at five requested rates. ALSA counters stayed zero, but cache-boundary and
velocity excursions occurred. The two fastest trajectories contained wrapped
intervals; the 63.83× diagnostic window was muted and contained no valid full-gain
samples. This is a demonstrated test limitation, not clean extreme-speed audio
acceptance. The next controlled comparison must separate cache availability,
trajectory delivery and reconstruction deadlines before judging extreme rates.
See [detailed limits](VALIDATION.md#physical-audio-deadline-follow-up--2026-12-13).

The native source build of `62ae53c` passed 286 Python checks and all required
native integration gates. Its verified 47-file package was installed on the
physical GR-2; original preferences and normal entry were restored, synthetic
fixtures removed, and the app reopened ready/stopped with no held contacts and
fresh-session zero underruns. Package metadata is the only retained functional
change since the installed DJ EQ implementation. Listening/tactile and overall
roadmap acceptance remain open.

## Modal panel-map correction — installed and validated 2026-12-13

Roadmap item 5: Settings/browser Help still showed the obsolete GAIN/FREE bank
and omitted the EQ toggle and FX return-to-LIVE behavior. Its compact map now
tracks the active EQ/utility bank and lists paired deck rows, fine adjustment,
curve selection and current FX function. This changes help text only. Physical
control assignments, illustrated performance guide and audio remain unchanged.
All 287 host/native Python checks and required native integrations pass. Four
physical display captures cover Settings/browser in EQ/utility banks; labels fit
and were visually inspected. Protocol checks confirm opening/closing Help, bank
switching and browser Back without changing sound parameters or transport, with
zero reported underruns. Original saved state and normal capacities are restored;
EQ is lit/default on return. See
[physical Help verification](VALIDATION.md#modal-panel-map-physical-update--2026-12-13).

## Scaled USB/history validation — 2026-12-13

Roadmap items 2/3: a physical short-wrap gate passed. At the owner's request,
the full-capacity observation was shortened to a test-only 30-second history
per deck. Production capacities and file-cache budgets remain unchanged.
The actual installed native library, capture/output workers and two playing
FILE decks ran with shared known USB input. Over 113.52 seconds, each deck
captured 4,367,280 new frames (more than three buffer lengths). All 28 valid
retained-window comparisons were byte-identical; the observer rejected 56
expired references, and all 24 sampled raw/groove windows contained the expected
left/right tones. Sampled output/capture underrun counters remained zero.

This completes finite scaled-wrap/retention evidence, not full installed-memory
pressure, sustained USB endurance, independent-input isolation or analog audio
acceptance. The original full-size observation stopped before wrap; it supplies
451 seconds of sampled progress without reported underruns, not a capacity pass.
Original preferences/entry were restored. The short-wrap evidence remains
applicable to the Help update's byte-identical native library. See
[scaled physical checks](VALIDATION.md#scaled-physical-history-wrap--2026-12-13).

## CPU budget diagnostic — source validated 2026-12-13

Roadmap item 1: the compute-only shared-session probe now reports sampled CPU
maximum and CPU over-budget counts alongside elapsed-time figures. This separates
measured CPU cost from elapsed time that can also include preemption/waiting.
Source review confirms both probe and running output worker render 128 frames;
72-frame ALSA periods do not change that render size. The worker retains partial
writes. BUILDING.md and the physical timing description now make this explicit.

Host and native Debian 12 ARM64 checks preserve all 21 baseline PCM checksums
across DIGITAL, PHONO and pickup-transition cases, validate the added metrics,
and pass all 287 Python checks. Only the diagnostic source and documentation
changed. The installed app and its bundle remain as identified above; no device
access or installation was performed while the owner is trying the unit.
Future target measurements can use the added counters after device testing resumes.

## Owner follow-up controls — implemented and installed

FIXED 100% is now the default for new/unspecified travel choices; saved explicit
REAL MM/ANGLE/FIXED 100% modes remain intact, including older overview_scale
preferences. VINYL help distinguishes tracking from distance and explains the
inner/outer radius dependence. Both settings remain per deck. Factory help,
README, model and contextual control guide match; no SL-1200 reference match is
claimed. CUT LAG help clarifies that it moves the opening point, not the slope.

The EQ/utility encoder panel follows OVERLAY OPACITY as one opaque-background
layer, including labels/values, and DISPLAY → ENCODER OVERLAY separately toggles
it (default ON, per deck, linked by Visual Scope). DISPLAY → BUTTON POPUPS toggles
brief top-row result messages (default ON, shared). View, RPM, pitch reset, live
input, bank and Settings/Help feedback follows actual actions and press-time
ownership; guide inspection remains non-editing. Nine DISPLAY cards fit within
the existing card/footer bounds using compact previews.

All 296 host checks pass, including factory/legacy travel, radius dependence,
release geometry, numerical SDL panel compositing/visibility, shared notification
settings, delayed deck ownership and guide/modal suppression. The final combined
build passes all 297 host/native checks and required native integrations. Physical
protocol/display checks verify opacity 0/50/100%, both visibility settings and
result messages for all eight top buttons, with zero reported underruns. See the
latest follow-up validation entry for scope and limits.

The owner has finished trying the unit and authorized physical testing again.
Next audio priorities: resolve rejection of Deck 2 recording Deck 1 FILE when the
background capture routes are reciprocal; then prioritize grip/release reference
checks (breakaway, held drag, stopped/moving release and catch-up) over adding
slipmat presets or digital Slip mode. The earlier startup-artwork experiment
was parked here; its later validated source candidate is recorded above.
No reference friction values or new digital Slip mode have been implemented.

## FILE-aware cross-deck routing — installed and validated finitely

The owner's Deck 2-from-Deck 1 FILE rejection is reproduced against the prior
source: the old guard rejected every reciprocal background graph, even with an
independent FILE head. The replacement accepts reciprocal capture with at least
one actual FILE head, renders dependency order and appends any deferred FILE
background from the current pre-fader stem. It retains separate raw/groove RAM
histories, EQ/trim placement and one output owner.

A shared atomic route/mode word protects capture edits, direct LIVE actions,
FILE mode/prepare/adoption and simultaneous mode requests. The final FILE head
cannot leave for LIVE until an input changes. Blocked requests preserve playback
and report an error rather than displaying a successful LIVE action. Deferred
held requests roll back on rejection; saved reciprocal routes restore only after
the required FILE head is actually ready. Startup failure keeps safe inputs.

The host regression reproduces the old rejection and passes the new route in
both directions, verifies current-block stereo captures/background histories,
rejects unsafe LIVE/prepare/inactive adoption, accepts active FILE replacement,
and passes 200 concurrent transition cases. Address/undefined sanitizers pass;
all 297 host Python checks pass. Focused native decoder/load/replacement and
application integrations also pass, including persistence/reopen and held
transitions. The full required-suite rebuild and physical GR-2 protocol/audio
checks pass. A dedicated native error accessor preserves feedback reporting
for both borrowed and standalone file-source bindings.
The combined package is installed. Physical checks accept the reported route,
verify nonzero stereo source data in Deck 2, reject unsafe FX return-to-LIVE,
and restore the reciprocal FILE/LIVE graph after saving and reopening. Both
five-second paired scratch runs report zero underruns and about 0.40 ms mean
render CPU per 128-frame block; this does not close extreme-rate acceptance.

Grip/release remains the next audio priority, ahead of optional slipmat modes.
A physical output-worker baseline of stopped holds reaches 99% speed after
981.42 / 249.65 / 113.83 ms at slip 0.0406 / 0.1596 / 0.35. The powered platter
remains near nominal while held. These are application model measurements,
not reference-turntable matching or hand-feel acceptance. Mechanics coefficients
remain unchanged; signed moving releases, inner-radius gestures and tactile
reference comparison remain open.

## Grip near-lock correction — installed; finite physical check passed

Continuing roadmap items 7/8 found a reproducible mechanical defect near platter
speed: the previous static-lock branch limited steady driving torque but omitted
the torque needed to absorb the record/platter velocity difference in one sample.
At a 0.019 rad/s difference, inferred record torque exceeded the configured
static limit by 22.7–795.9 times across three grip values. The reported slip
torque also omitted that impulse. This can create an artificial final catch-up
step unrelated to the selected grip.

The correction includes relative momentum in the static-lock decision and
reports the complete transfer, including a dynamic crossing that becomes locked.
It retains grip coefficients, motor/startup/brake settings, mass, contact travel
and release estimation. A regression fails on the previous implementation and
passes 2592 signed moving near-lock cases (256 samples each), bounding inferred
record torque and equal/opposite platter reaction, reported transfer and
unpowered energy. Existing mechanical checks, address/undefined sanitizers and
all 297 host Python checks pass. The complete native build and integrations
pass, including 76 controller releases. An additional native engine regression
covers 12 signed/near-platter handoffs with bounded transfer and matched PCM
phase; all 21 held-render PCM checksums match the prior source in DIGITAL,
PHONO and transition cases. The correction is now installed with the Operator
update. A physical output-worker capture measures peak near-lock inferred
torque 0.0256171 N m against a 0.0256087 N m static limit; the 0.0000084 N m
difference fits float diagnostic rounding. Zero reported underruns. This closes
the demonstrated near-lock impulse defect, not reference grip/hand-feel acceptance.

## Operator FILE input selection and marker-count taps — installed and tested

Performance OP now previews input sources in both LIVE and FILE, with push-only
confirmation. FILE Shift+OP turn selects a track silently; the next push cues
that candidate with Shift held or released. Normal OP turns return to source
preview. With no pending track, Shift+OP push retains the LIVE/FILE toggle.
Track confirmation validates its load generation and selected index; a changed
candidate, replacement, deck/view change or input loss cannot cue a stale track.
The performance footer, popup, guide and control references match.

MARKER COUNT taps now advance 0–8 and wrap; drag and Operator adjustment remain.
A tap commits once on release inside the card; cancellation, Help and a drag
do not add an extra step. All 302 host/native Python checks and required native
integrations pass. Physical protocol checks on both decks confirm FILE input
preview remains inactive until push and shifted tracks cue with Shift held or
released. The marker card cycles through all nine values correctly. Actual
display captures were inspected for input/track popup and footer fit. Two
five-second paired scratch windows report zero underruns, finite stereo output
and 0.319–0.322 ms mean render CPU per 128-frame block for this fixture. This is
finite workload evidence; extreme-rate and manual/reference acceptance remain open.

The earlier physical persistence probe mistakenly invoked Shift+SETTINGS, which
exports deck audio, instead of relying on preference autosave. It replaced the
existing Deck 2 capture WAV. Preferences/entry were restored, but the backup
excluded recordings and no other copy has been found in available backups.
The owner was informed. The probe now uses autosave; future physical sessions
must back up all application data, not only preferences, before any test.

## Settings button feedback — source checked, physical update pending

Normal MAC and Menu Settings opening/closing now clear prior button messages
and produce no result popup. Shift+MAC Help feedback remains available. The
BUTTON POPUPS description and control reference identify this exception. All
303 host Python checks pass; required native build and physical checks remain
pending. The installed package is still 017755a as listed above.

## Earlier capture recovery — read-only extent check completed

A read-only filesystem metadata scan found the pre-overwrite capture with its
original size/timestamp and a single uncompressed extent. Its complete 5760044
bytes now read 0xFF, including the WAV header. The logical-to-physical mapping
was independently checked against the current file header. No audio could be
recovered from that extent. The configured filesystem uses async discard; these
observations do not establish which mechanism erased those bytes.

The restoration utility refused the mounted filesystem. It was not bypassed
or unmounted: supported read-only metadata inspection and narrowly targeted
O_RDONLY block reads were used instead. No repair, discard or remount operation
was issued, and the app/control session was left untouched. Complete app-data
backups remain mandatory before future tests. The earlier recording remains
unrecovered; the owner has been informed.

## Reproducible package metadata — 2026-12-13

Roadmap item 11: source implemented and validated. Packaging identical runtime
inputs previously embedded current gzip time, changing archive checksums while
keeping the content identity equal. Gzip metadata is now stable across time and
output filenames. Canonical 0644/0755 file modes also prevent restrictive builder
umasks from making installed runtime modules unreadable to the app user.
Manifest format/app identity and saved-data paths stay compatible.

All 290 host/native Python checks pass, including time/name reproducibility,
permission normalization, archive validation and saved-data preservation. Repacking
the actual 47-file font-batching runtime at two artificial times/names produces
identical bytes and the same content identity. Two full source builds of `ce220cd` under normal and restrictive umasks passed all
290 Python checks and native DSP/decoder/session integrations, producing identical
archives. Source export checks and temporary actual-package updates pass. Candidate
identity: `4095e61737e873c8593a1cd4f87018f7b50e24ecaf34acece59b128332b69f3c`.
The GPU comparison below rejected font batching. Its candidate is superseded; the packaging fix remains, with the established renderer restored in source (286 Python checks pass).

## Adjacent font batching — evaluated and withdrawn 2026-12-13

Roadmap item 4: controlled physical evaluation complete. All 204 paired GPU
frames matched exactly across monitor layouts/styles/opacity, Settings/help,
SILVER/PAPER/CLUB themes and LIVE/FILE guide banks. Zero audio underruns occurred.
However, alternating immediate/batched/batched/immediate runs showed 2.0–5.5%
more UI-thread CPU and no useful FPS gain. The extra batching buffer/path was
therefore removed; the established immediate renderer is restored. The four
batch-specific checks were retired with it; all 286 remaining host checks pass.
Packaging reproducibility improvements above are retained.

The tested candidate was temporary. Original preferences/entry and the previously
validated EQ installation were restored. Detailed numbers are in
[validation](VALIDATION.md#physical-font-batching-evaluation--2026-12-13).
Next: profile the actual moving/scratched scene and investigate measured hot
paths rather than infer performance from fewer SDL submissions.

## Stereo DJ EQ and right bank — 2026-12-13

Implemented and installed; 284 host/native Python checks, the complete pinned
native build and EQ transfer/session fixtures pass. Physical controls, stereo
PCM and simultaneous-scratch checks pass, including 400 active EQ/trim edits with no underruns. Band encoders support Shift fine adjustment and exact zero-crossing detents.
EQ toggles the right bank and its lamp; startup is DJ EQ/lit. Columns belong to
Deck 1/Deck 2, with High/Mid/Low/Trim rows. Shift is fine adjustment throughout
EQ; the utility bank retains its existing modifiers. The active bank/labels and
values appear in a touch-through performance legend and contextual guide.
FX now returns the selected deck to LIVE; Operator remains source preview/push
confirmation. Shared Classic/Isolator type preserves positions; both stereo
EQs and trims smooth changes over 20 ms, before crossfade and cross-deck taps.
Classic is −26/+6 dB shelves/bell; Isolator is full kill/+6 dB with compensated
250 Hz/2.5 kHz LR4 splits. Existing saved audio/settings remain supported.

Matching protocol-driven two-deck scratching runs on the physical GR-2 with
synthetic stereo material reported 0→0 xruns before and after DJ EQ. Mean render
CPU increased from 337.03 to 400.12 µs per 128-frame block (63.09 µs, 2.37% of
the nominal block budget). Combined-view UI averaged 32.27/29.26 fps in these
runs. Stereo output diagnostics verify neutral response, Classic limited cuts,
Isolator kill and trim mute. Source/control/Settings/guide changes are documented
in CONTROLS.md and [physical validation](VALIDATION.md#stereo-dj-eq-bank-controls-and-processing-cost--2026-12-13).
All 24 physical neutral-crossing cases passed (six band encoders, both sides, coarse/fine), including the next detent leaving zero normally. The heavier 400-edit stress run averaged 498.68 µs render CPU with zero underruns; its combined-view UI averaged 17.16 fps. Owner listening/tactile acceptance and broader audio/soak work remain open.

## Crossfader curves, fixed travel and LIVE input selection — 2026-12-13

Implemented; 278 host and ARM64 Python checks plus the complete pinned native build, DSP/transfer/session and decoder/file integration checks pass. The curve/fixed-travel/operator build was installed and focused physical protocol checks passed; see VALIDATION.md. The new EQ build above is installed and validated.
RIGHT2 selects four shared gain laws: existing BLEND/SHARP plus EQUAL POWER
(sine/cosine, −3 dB per deck at center) and LINEAR (−6 dB). Gain graphs appear
in the setting, encoder popup and fader strip. Existing preset/API IDs are preserved;
the native gain slew and linked peak protection remain active. Manufacturer
terminology varies: [Allen & Heath](https://support.allen-heath.com/hc/en-gb/articles/39799443772689-Xone-24-User-Guide)
describes constant-power/transition/fast-cut modes; [Steinberg](https://www.steinberg.help/r/wavelab-pro/13.0/en/wavelab/topics/offline_processing/creating_individual_crossfades_t.html)
distinguishes linear equal-gain and sinus equal-power laws. These are explicit
Cutglass laws, not a measured transfer function of the pictured switch.

VINYL / OVERVIEW TRAVEL adds per-deck FIXED 100% independently of tracking.
It scales angular vinyl motion and its touch-cell uncertainty by effective
display zoom, preserving the 100% travel per screen arc at the same radial
fraction. Draw/hit geometry, rim pushing and camera transforms remain unchanged.
Changing the mode cancels that deck’s existing scratch captures safely.

LIVE Operator now previews the selected deck input indefinitely; unshifted push
confirms its candidate. Changing decks, leaving performance, input loss and
LIVE/FILE changes cancel manual previews. A candidate changed during a held
push requires a fresh push. FILE tracks, Settings hierarchy and Shift+push
LIVE/FILE retain their roles. FX/Shift+RIGHT1 retain timed preview behavior.
Controls/reference/guide/help and focused regression checks are updated.
Physical interaction feel and owner acceptance remain open until verified.

## Combined-view overlay transparency — source fix completed 2026-12-13

The owner reported overlay opacity fading toward black in the two-deck view.
Reproduced: combined scene clipping stopped deck rendering before the monitor
lanes and lower readouts, so transparency exposed empty background. The source
fix extends each deck's draw/contact viewport under those read-only overlays,
while preserving camera fit/pan/zoom and the existing split between decks.
Strobe rendering and pitch hit bounds use the extended viewport as well.
No extra texture, compositing pass or audio-callback work is introduced; the
larger visible draw area has not received a new physical performance comparison.

Status: implemented, software-validated and included in the latest physical
installation. Focused physical overlay observations are recorded in the latest
validation entry; the original software regression scope follows.
The pixel regression reproduced eight failing layout/opacity cases before the
fix, then passed all four monitor layouts at zero/half/full opacity. Touch
regressions check covered record contact routing, independent deck ownership,
unchanged focus and release. The complete host Python suite passes 234 checks.
The original source correction did not include device tests; the subsequent
installation and focused checks are separate evidence. Broader audio and
manual feel acceptance remain open.
[Evidence](VALIDATION.md#combined-view-overlay-transparency--2026-12-13).

## Complete control reference — completed 2026-12-13

Created CONTROLS.md from the current session router, input handlers, browser,
Settings registry and labels. It covers every panel button, Shift action,
encoder and physical fader in the three performance views, all seven Settings
categories and their navigation/edit levels, marker chooser, display calibration,
ordered browser, load confirmation, contextual help and panel-map Help.
Global controls, modal exceptions, touch operations, focus/deck ownership and
entry/exit behavior are explicit. AGENTS.md requires updates in the same commit
whenever these functions change; README.md links the full reference.

Status: documentation complete and reviewed against source. Validation checked
coverage of all current Settings cards, local Markdown targets and whitespace.
No runtime code, package or physical installation changed; no new application
or hardware test was needed or performed. Physical acceptance remains scoped
to the validation log and the later focused device checks.

## Contextual performance control guide — source completed 2026-12-13

Shift+MAC now opens an illustrated interactive GR-2 control map in every
performance view. All 30 physical controls have distinct button/encoder/fader
shapes in panel order, printed and functional labels, Shift functions and
contextual explanations. View, focused deck, LIVE/FILE mode and encoder/fader
values update from current controls. Tap to inspect; SHOW SHIFT previews
modifiers without sending input. View/menu buttons offer an explicit action
through the same handlers as physical navigation. Physical controls remain
live and existing record contacts can release safely. Pending guide actions
retain press-time context and cancel on dismissal, slide-away or input loss.
Scene/waveform rendering is skipped while the guide is shown; no new textures
or audio-callback work is added. Settings/browser retain their existing panel
Help behavior. AGENTS.md requires updates with future menu/mapping changes;
CONTROLS.md and README.md describe the guide.

Initial source-check scope (superseded by the themed/mapping update below): nine
new guide checks cover all physical controls, three views and LIVE/FILE modes,
Shift layers, source mapping coverage, every selected explanation's text fit,
navigation, non-editing inspection, cancellation, live controls and independent
held-record release. The complete host Python suite passes 243 checks. Normal
and Shift-layer SDL software screenshots were inspected at 1024×600. No native
ARM64 release build, physical readability/touch/performance test or installation
was performed. At that checkpoint the last verified physical installation predated this
and the overlay transparency source fix at that checkpoint. The later installation
above supersedes that pending status. Broader audio testing remains paused.
[Evidence](VALIDATION.md#contextual-performance-control-guide--2026-12-13).

## Themed guide and revised performance mappings — source completed 2026-12-13

The guide now follows all ten palettes and the focused deck accent. SILVER has
light metal surfaces around a warm dark display; PAPER stays light. Readable
text/accent contrast is checked in both deck contexts. Touching a drawn control
only inspects it; the separate USE THIS BUTTON navigation action is retained
at the owner's request. Drawn Shift previews modifiers, and physical Shift
keeps the selected explanation visible.

ENV toggles 33⅓/45 RPM. In the utility bank, RIGHT1 is input gain; Shift+RIGHT1 selects input source.
RIGHT2 now selects the shared crossfader curve (see the current task below). RIGHT3 is PAN X, with Shift for PAN Y; RIGHT4
is zoom. RIGHT5 remains opacity and RIGHT6 now edits SLIP, with Shift fine.
Input gain can be fine-edited in Settings; LIVE Operator now previews inputs.
The guide, controls reference, Settings hints and panel-map Help follow these
mappings. They supersede the earlier separate source/PAN Y/zoom assignments
and the Settings-only SLIP rule. All 250 host and native-builder Python checks, the complete native source
build and file/session integration checks pass. The verified bundle was
installed on the physical GR-2 with saved data preserved. Focused device
results and their validation limits are recorded below; installation alone
is not manual control-feel or sound acceptance.

The preceding guide/mapping physical pass also exercised two held records
plus three guide contacts: releasing either record left the other independently
held, and releasing help contacts did not edit the deck. All ten guide palettes
were rendered on the instrument and classified from captured background colors.
A later settled guide sample averaged 34.48 fps / 25.18 ms draw with zero added
reported underruns; guide rendering cost remains an optimization opportunity.
These are protocol/display checks, not manual sensor/feel acceptance.

## Guide geometry cache — 2026-12-13

Status: implemented, host/native-builder validated, physically compared and
installed. Fixed cap rectangles, grip ticks, pointers and
selection rings now use a bounded cache of native drawing buffers. The normal
renderer reuses its existing rectangle/line batch API instead of reconstructing
roughly 1,500 rectangle objects and 180 tick-line buffers each guide frame.
Palette colors, live values, control ownership, inspection gating and touch
geometry are unchanged; no audio code or texture storage changed.

All 261 host Python checks passed. The added regression compares the original
integer drawing commands with both cached native and fallback paths at every
encoder position, in all ten palettes, both deck accents and selected/unselected
states. A local SDL dummy-video/software-renderer sample of 200 warm full-guide
draws per version measured median draw+flush time of 6.880 ms before and
3.391 ms after. This is host rendering cost without presentation, not an
instrument FPS, touch, audio or deadline measurement.

The subsequent complete pinned native Debian 12 ARM64 build passed all 261
Python checks, native regressions and decoder/file/two-deck integration. The
verified bundle was installed with saved data preserved and both playlists
READY/stopped. A same-state DESERT/Deck 1 guide comparison on the physical GR-2
measured 34.68 → 54.45 fps and 24.98 → 12.65 ms mean draw time. GPU captures
were byte-identical; parameters and saved preferences were unchanged, the guide
closed with zero held contacts and no added reported output underruns. This is
finite application-protocol/display evidence, not manual sensor/feel, audio
fidelity, continuous 60-fps or all-palette performance acceptance. Broader audio
work stays paused. Control behavior and the controls reference remain unchanged.
[Detailed evidence](VALIDATION.md#cached-guide-geometry--2026-12-13).

## Split vertical monitor lanes — source completed 2026-12-13

MONITORS → MONITOR LAYOUT now includes VERTICAL L/R: one 60-pixel lane at each
edge, Deck 1 left and Deck 2 right, with central bounds 60..964. Existing layout
choices and saved preferences remain valid; bar visibility, overlay opacity,
clipped camera fitting, reset-button position and touch-through routing use the
same layout geometry. The Settings help and control reference describe it.
All 251 host Python checks pass, extending native-session drawing coverage and
camera/opacity/contact regressions to the fifth layout. Native-builder and focused physical checks passed subsequently, including both
deck focus states, lane placement/highlights and saved choices. The new split
layout is selected on both decks for review; other owner preferences were restored.

## Guide live-control switch — source completed 2026-12-13

A top-bar LIVE CONTROLS OFF/ON switch sits beside SHOW SHIFT. Every guide opening
starts OFF; app buttons/encoders/fader then select explanations without changing
parameters, cues, transport, source or camera. ON restores normal active-deck
actions and the global crossfade. Shared Master/Phones and Shift+MAC remain
available. Fader pickup re-arms on mode changes, stale button releases cancel,
and existing gesture releases are safe without applying ignored motion. The
separate explicit view/Settings navigation remains; camera reset requires LIVE
ON. This supersedes the earlier unconditional-live guide behavior.

All 255 host checks pass, including default OFF, enabled active-deck ownership,
reopen/input-loss reset, fader pickup/noise, pending-button cancellation and
preview camera-reset blocking. All 255 native-builder checks and native decoder/session integration passed.
The physical protocol pass confirmed default OFF gating, active-deck edits
when ON, reopening OFF, correct left/right monitor order and focus feedback,
and saved layout choices with no added reported underruns. A final Silver
deck-label contrast correction passed all 256 host/native-builder checks and
native session integration. Physical GPU pixels confirmed darker deck inks on
the metal surround and brighter deck inks inside the display. This final build
is installed, with LIVE CONTROLS OFF and the split layout saved on both decks.

## Symmetric single-deck reset shortcuts — source completed 2026-12-13

The owner found that Shift showed RESET for WIN but not FIL. This reflected an
actual mapping asymmetry. Single-view Shift+WIN/FIL now select and reset Deck
1/Deck 2 respectively; the guide shows RESET D1 / RESET D2 in both single views.
Resetting the already displayed deck retains that view and an open guide.
Combined view and Settings retain focus-only shortcuts. Both reset actions are
blocked by guide preview mode and enabled by LIVE CONTROLS. Control reference
and maintenance instructions were updated. Host checks cover all source/target
view combinations and the Deck 2 guide reset guard. All 258 host/native-builder
checks and native session integration pass. Physical protocol checks confirmed
both single-deck Shift labels, preview blocking and live reset actions while
retaining an open guide. Saved preferences were restored; the existing linked
visual-scope policy still applies to single-view cameras. No added reported
underruns occurred in the finite run.

## Stacked horizontal monitors and full-width footer — source completed 2026-12-13

HORIZONTAL STACKED initially added two full-width waveform lanes, Deck 1 above
Deck 2. The compact-height correction below supersedes their original height
and strip ordering.
The original layout is displayed as HORIZONTAL L/R; saved HORIZONTAL values
retain their meaning. All six choices are covered by Settings help, source
persistence and the control reference. Monitor geometry reserves enabled
transport/fader bars, and the record-size/zoom readout stays above them.
Global lower bars now use full screen width instead of inheriting vertical
monitor dock bounds, addressing the reported VERTICAL L/R footer truncation.
All 260 host checks pass, extending camera, opacity, footer bounds, saved choice
and native-session rendering coverage. The 260-check native-builder suite and
real decoder/native session integration also pass. The verified build is installed.
Physical GPU checks confirmed full-width footer corners and half-opacity blend
in VERTICAL L/R, plus stacked lane order and footer fit with the fader shown
or hidden. Both single-deck reset paths were rechecked with preview/live modes.
No added reported underruns occurred; owner preferences and VERTICAL L/R were
restored. Manual touch/encoder feel and broader audio acceptance remain open.

## Compact stacked monitors and bottom status — correction 2026-12-13

The owner clarified that HORIZONTAL STACKED must retain its full width and use
half its previous height. This supersedes the intervening half-width/centered
implementation. The lanes now span x=8..1016 and total 77 pixels (39 for Deck 1,
38 for Deck 2), with compact single-row headers and retained waveform, playhead,
time labels, gain/window, BPM and warning feedback. The separate decorative
waveform rail is omitted in compact lanes to keep their contents clear.

The motor/status strip stays at the very bottom (y=569..600) when shown, across
all monitor layouts. The optional fader strip sits directly above it, and
horizontal monitors sit above the enabled bars. Vertical docks and camera/touch
bounds use the same lower-bar reservation. Saved layout choices need no
migration. Help, README, controls and maintenance instructions follow the change.

Status: implemented, host/native validated, physically checked and installed.
All 262 host/native-builder checks pass, including compact-content bounds,
positive waveform height, feedback/header spacing, all lower-bar visibility
combinations and existing camera/opacity/touch-through regressions. The complete
native build and decoder/file/two-deck integration pass. Physical protocol/GPU
checks passed all four stacked bar combinations and bottom status in all six
layouts, with and without the fader. Full-width footer corners, compact lane
order and width were checked; no added reported output underruns occurred.
The installer preserved saved data, test settings were restored and playlists
reopened READY/stopped. Shared physical fader input remains live; a subsequent
small mix change means final saved preferences were not byte-identical to the
pre-install snapshot. No other preference differences were observed. The earlier
half-width build is superseded. Manual acceptance and broader audio work remain
open/paused respectively. [Evidence](VALIDATION.md#compact-stacked-monitors-and-bottom-status--2026-12-13).

## Tools and simplified scopes — source work 2026-12-13

TOOLS is the eighth Settings category. It owns the display calibration ruler,
SCREEN BRIGHTNESS and LED BRIGHTNESS; calibration is removed from DISPLAY and
from the old category-list shortcut. Operator hierarchy, touch actions and
explicit contextual help cover the new category. Brightness is Settings-only,
shared across decks independently of Visual Scope, and uses the launcher's
hardware-owner IPC. Actual levels are queried before editing; explicit choices
are saved/restored only after capability discovery. Unsupported output remains
unavailable, failed writes show NOT APPLIED and superseded replies cannot undo
new edits. Minimum levels keep outputs on; no PWM export/enable/period/polarity
or logical lamp-bit changes occur. Stock behavior was analyzed directly with IDA
MCP, and reusable findings were added to the shared hardware reference.

MONITORS now offers SCOPE STYLE: DETAILED (default, existing stereo/grid view)
or SIMPLE (solid panels and bold mono envelopes matching the earlier Silver
appearance study). SIMPLE retains peaks from either channel in four-pixel
blocks, with source, playhead, time, BPM and warning feedback. It supports all
six layouts, the compact full-width stack, touch-through and Visual Scope
linking/persistence. Global overlay opacity still fades the whole panel.

Status: implemented, host/native validated, installed and physically checked.
The complete pinned native build and decoder/file/two-deck integration pass.
All 268 host/native-builder checks pass. The final patch/provenance refresh
reran all 268 native-builder checks and real decoder/session integration before
packaging; packaged Python and source lock match source. The launcher passes
154 host checks (14 platform skips) and 154 ARM64 checks (one skip), including
filesystem fixtures and a process-level brightness roundtrip. Its host/ARM64
source runtime bundles are byte-identical. The checked patch and its base/final
revision are retained for independent rebuilding.

The owner authorized installation/testing after finishing prior verification.
The installers preserved saved app data and launcher configuration/favourites;
startup queried brightness without changing outputs. Physical protocol checks
opened/closed Tools calibration without changing dimensions, exercised both
brightness controls and endpoints with actual readback, preserved PWM setup,
and restored initial brightness. SIMPLE/SILVER opaque panels rendered in all
six layouts; zero/half/full global opacity agreed with the underlying/full blend.
No added reported output underruns occurred; test settings were restored and
playlists reopened READY/stopped with zero held contacts. A first precondition
failure while a deck was playing made no test edits; the subsequent pass stopped
the motor through the app for stable visual checks. Manual illumination/control
feel and appearance acceptance remain separate. Broader audio testing stays
paused. [Evidence](VALIDATION.md#tools-brightness-and-simple-scopes--2026-12-13).

## How to read status

**Implemented** means the feature/fix exists. **Validated** names the actual
scope of passing checks. **Awaiting acceptance** identifies a separate remaining
requirement, not unfinished implementation. **Open limitation** means a problem
was demonstrated within the stated conditions. Protocol-driven application
checks on the physical GR-2 bypass the touch sensor and panel switches; they
are not manual touch/control acceptance or external audio measurements.

## Audio and scratching: completed work

These are completed corrections or features, not stalled implementation tasks.
Their evidence does not establish overall reference-turntable equivalence.

| Area | Completed work and evidence | Remaining boundary |
| --- | --- | --- |
| Scratch trajectory and release defects | Fixed artificial reverse motion in monotone strokes, premature braking during late continuation, false movement in collapsed spans, same-direction final-segment reversal, and wrong-sign release after a fresh reversal. Native/full-controller fixtures cover signed endpoints, PCM transfer and release; installed protocol checks exercise the path. | Physical sensor accuracy, manual feel, arbitrary material and reference listening remain unaccepted. See the [trajectory](VALIDATION.md#queued-reversal-timing-sparse-reports-and-source-clock-conservation), [flutter](VALIDATION.md#late-continuation-flutter-and-terminal-stopping), [flat-span](VALIDATION.md#collapsed-tracked-spans-and-false-return-motion) and [release](VALIDATION.md#release-momentum-after-a-fresh-reversal) evidence. |
| Touch tracking | DIRECT and optional STABILIZED tracking, encoded-cell bounds, sparse-report recovery and fractional source-clock conservation are implemented. Modeled comparisons improve selected quantized scenarios without increasing the scheduling reserve. | Inner-radius/high-frequency modeled errors remain substantial in some cases; real sensor noise and complete touch-to-output delay are unmeasured. [Evidence](VALIDATION.md#encoded-cell-touch-stabilization). |
| Reconstruction quality and cost | Speed-scaled tables, ARM64 convolution, zero-weight-bank removal at unity/below and shared adjacent-bank source traversal are implemented. Spectral fixtures cover signed/fractional rates; exact comparisons cover the later traversal optimization. | Extreme paired rates and some pickup transitions still exceed the compute budget. Numerical response is not a physical output/fidelity result. [Spectral evidence](VALIDATION.md#speed-scaled-reconstruction-tables-and-arm64-convolution). |
| Audio scheduling and diagnostics | FIFO output/capture scheduling, priority-inheritance locks, explicit scheduling fallback, render wall/CPU/lock/write-gap timing and underrun context are implemented. Native file validation releases Python execution during sample scans. | Prior underruns are not erased by later zero-counter samples; delivered-output stress/listening acceptance remains open. [Evidence](VALIDATION.md#audio-deadlines-scheduling-and-unused-waveform-work). |
| PCM buffering | Saved 6/12/20 ms output requests, reopen-to-apply behavior and actual PCM geometry/delay reporting are implemented. All three choices were configured and reopened on the instrument. The measured median output queue fell from 10.17 to 5.08 ms for 12 → 6 ms requests. | This is queue reduction, not measured finger-to-sound latency; the source scheduling reserve is separate. [Evidence](VALIDATION.md#pcm-queue-measurements-and-saved-buffer-control). |
| Output overshoot protection | Linked-stereo peak protection is implemented; native fixtures verify its delay/ceiling/recovery. A subsequent physical sample showed zero post-protection clips with active gain reduction, unlike the preceding increasing clip counter. | Sampled pre-Master protection does not establish post-DAC quality or perceptual acceptance. Do not retain the old overshoot defect as an unfixed implementation task. [Evidence](VALIDATION.md#linked-stereo-peak-protection). |
| USB freeze remedy | Application-only mitigations did not fix the receive stall. The retained original driver subsequently passed 600.10 seconds with 28,794,816 advancing frames and no stall/reported underruns; a separate 240-second trace saw no ENODATA event. | Do not keep diagnosing this as history exhaustion or call it currently reproduced with the retained driver. Longer endurance and induced interruption/recovery remain unverified. [Evidence](VALIDATION.md#original-usb-driver-comparison-and-retained-remedy). |
| Two-deck audio/source foundation | One shared output owner, independent histories/playlists, shared capture readers, pre-crossfader cross-deck taps and native reciprocal-route rejection are implemented. Nineteen physical protocol-driven source checks produced nonzero rendered output with no added underruns. | That run began with seven prior underruns. Distinct-signal isolation, external output and long mixed-source operation remain separate requirements. [Evidence](VALIDATION.md#physical-source-switch-and-shared-capture-checks). |
| Continuous files and loading | Continuous WAV/AIFF/FLAC/MP3 timelines, OFF/SINGLE/ALL, stable shuffle/order, countdowns, held adoption and rollback are implemented. Natural SINGLE/ALL wraps were observed on the instrument. The premature old-record activation race is fixed; new/restored loads start stopped at zero, while seeks/policy changes preserve transport. | Audible joins, rapid policy/cue changes under scratching and sustained dual-loop/cache pressure remain open. [Playlist evidence](VALIDATION.md#continuous-repeat-and-playlist-ordering), [rollback evidence](VALIDATION.md#live-replacement-isolation-and-failure-rollback), [stopped-load evidence](VALIDATION.md#menu-camera-and-transport-follow-up-2026-12-12). |
| History capacity | Both 42-minute histories crossed full capacity on the physical 8-GiB unit with zero reported underruns. Sixteen sampled raw/groove windows survived a later wait; eight on one deck were silent. | This was the preceding unity-optimized build, not a full-capacity pass of the current build. Known signals on both decks, cache replacement and lower-memory hardware remain unverified. [Evidence](VALIDATION.md#physical-capacity-wrap-sampled-retention-and-shared-bank-installation-2026-12-12). |
| Mixer and optional pickup | Center-unity BLEND, SHARP with adjustable nominal cut lag, linked stereo peak protection and DIGITAL/PHONO comparison are implemented and covered by native transfer/transition fixtures. | Physical cut-in calibration, rapid cuts and cartridge-specific response remain open. PHONO is a model, not measured cartridge matching. [Mixer evidence](VALIDATION.md#optional-sharp-crossfader-contour-and-cut-lag), [pickup evidence](VALIDATION.md#optional-velocity-pickup--phono-comparison). |

Earlier owner feedback reported improved crackle but still unsatisfactory
scratch fidelity. Later numerical fixes and finite zero-underrun runs are real
progress; no later recorded reference-listening acceptance closes that feedback.
Treat audible scratch quality as awaiting reassessment, rather than asserting
that every historical defect is still present or that audio is now accepted.

## Current deadline evidence and open limitations

Transition-build (`9d936ec`) checks used corrected final release coordinates and a
fresh known-tone fixture for each phase. Corrected pickup bursts add 0/0/12/15
underruns on the baseline and 0/0/7/20 on the candidate at 1×/11.73×/31.71×/
63.83×. Observed cumulative pickup render CPU maxima fall from 5.085 to
4.144 ms at the end of 31.71× and from 7.043 to 5.833 ms after 63.83×, while
the highest-rate underrun count rises. These finite results establish reduced
cost without proving fewer underruns for all workloads. Both extreme compute
midpoint cases still exceed the 2.667-ms block budget. Twenty DIGITAL dumps
(ten per build) pass the independent phase/source-travel checker; both builds
add no underruns at 1× through 31.71× in those short bursts and still fail at
63.83×. See [current validation](VALIDATION.md#transition-only-dual-reconstruction--2026-12-13).

The preceding installed application's initial output-worker rerun confirmed the limitation
with finite, preflight-valid dual-deck bursts. At a saved 6-ms output request,
eight 48-ms DIGITAL strokes per pass added no underruns at 1×, 3.83×, 11.73×
or 31.71×; two 63.83× passes added 11 and 17. Each channel has more than 3,000
phase-correct, full-gain samples in each direction. The highest observed
DIGITAL render CPU time was 4.044 ms per 128-frame call. The accompanying pickup
counts used incorrect release coordinates and are superseded by the corrected
comparison above. Late event delivery means these
are application workloads, not isolated midpoint-cost measurements or proof
that every commanded stroke completed on schedule. Retained PCM cannot show
the output gaps across ALSA recovery. Detailed counts, limits and restoration
are in [validation](VALIDATION.md#item-1-output-worker-reproduction--2026-12-13).
No runtime change, quality reduction, travel cap or buffer-default change was
made in that initial reproduction task. The reusable committed-PCM checker is implemented and documented; its
five regressions and the complete 350-test Python suite pass, and it validates
all ten original DIGITAL captures, including consecutive source travel.
Original app data, capture checksums, launcher metadata and brightness are
restored and verified. Sustained/source/loading checks and delivered analog/manual acceptance
remain open. The older compute-only comparison below is separate evidence.

Earlier CPU-0 compute tables are not measurements of the configured output
worker on CPU 3. The corrected same-source CPU-3 probe measured the following
for two decks, against a 2.667-ms / 128-frame budget:

| Paired rates | DIGITAL / PHONO / midpoint mean, ms | Result in that finite probe |
| --- | --- | --- |
| +3.83× / −3.83× | 0.608 / 0.734 / 0.980 | No over-budget blocks in 160 per mode. |
| +11.73× / −11.73× | 1.270 / 1.485 / 2.265 | No misses in settled modes; one midpoint block reached 2.798 ms. |
| +31.71× / −31.71× | 2.767 / 2.987 / 5.313 | Over budget in 113 / 149 / 160 blocks. |
| +63.83× / −63.83× | 4.731 / 4.886 / 9.688 | Every measured block over budget. |

This was a separate normal-policy compute process sharing CPU 3 with the live
FIFO output worker, not a delivered-audio stress test. Extreme thread-CPU costs
also exceeded budget, so contention alone does not explain them. Common-rate
headroom is demonstrated within this fixture; ordinary playback is not thereby
proven broken, and the extreme-rate limit is not thereby resolved. Use actual
application timing/counters and known material for the next acceptance run.
[Timing methodology and checksums](VALIDATION.md#explicit-benchmark-placement-and-output-cpu-comparison-2026-12-12).

Helper-thread and boundary-split convolution experiments were not integrated:
finite exactness checks passed, but gains were insufficient/inconsistent and
some extreme cases still exceeded budget. Do not list these as installed fixes
or obligatory implementation tasks.

Later stereo-load replacement, two-way loop unrolling and resampler-only O3
experiments also failed to establish a sufficient consistent improvement.
Sharing coefficient loads between raw/groove convolutions preserved exact
sample results in its finite checks and saved roughly 10% at selected pickup
midpoints, with mixed settled-mode costs. A separate experiment combines the
four existing weighted phase kernels before convolving both input rings; it
reduces selected midpoint CPU means by 18–28%, with observed floating-point
differences below 0.00000072 full scale and passing focused spectral/trajectory
checks. Both remain experiments. The combined approach still takes about
3.29 ms at paired 31.71× and 5.92 ms at paired 63.83× in the finite compute
comparison, exceeding the 2.667-ms block duration even before output-worker
integration in that experiment. The later transition-only adaptation is now
installed and passes extended numerical, complete pinned build and actual
output-worker checks described above. The whole-renderer combined-kernel
variant remains unintegrated; settled reconstruction retains its exact path.
No default, build flag or travel limit changed.
Source/loading and independent delivered-output acceptance remain open.
See [detailed methods and limitations](VALIDATION.md#item-1-convolution-cost-experiments--2026-12-13).

## Visual, Settings and control work completed

- **Deck style:** Silver Reference brushed aluminium, machined rim, refined
  buttons/caps/screws, fixed red lamp and rim reflection; Silver Heritage
  grooves, track bands, stationary sheen and warm paper labels. All ten themes
  share the chassis improvements and retain coordinated panel/vinyl colors and
  20 distinct theme/deck labels. SILVER defaults for new/invalid preferences;
  valid saved themes remain. Theme-integrated artwork supersedes separate
  label/material pickers; ALWAYS BLACK VINYL is a saved global override and
  Settings previews actual cached pressings.
- **Scratch markers:** LINE, STRIPE, ARROW, DOT and TAPE with actual-record
  previews; MARKER COUNT is 0–8 and zero hides markers. Phase, source position
  and audio are unchanged; persistence and visual linking are implemented.
- **Pitch:** independent touchable deck faders and saved ±8%/±10% ranges. Range
  changes preserve normalized position: +4% at ±8% becomes +5% at ±10%, with
  proportional negative values and zero unchanged. The other deck is unaffected.
  Touching its fader does not switch encoder focus; top/menu values describe
  the focused deck. The global crossfade overlay remains read-only. BRAKE is
  the corrected stop-time label.
- **Settings help:** explicit ? toggles only, no automatic opening/timers.
  The 520×286 outlined HELP box uses 14-pixel main text and centers within the
  Settings content area, leaving categories clear. It persists until interaction,
  dismisses without editing covered settings, and shows function/current value/
  allowed values/meaningful defaults. It also covers setting-specific choosers,
  stays out of performance/browser, and preserves existing edit mode.
- **Rendering:** fractional clipping and inverse draw/touch cameras preserve
  zoom/pan. Prebuilt 4096×2048 atlases and one native surface batch reduce
  colored-record overdraw while retaining original pixels/spindle/filtered
  edges. Requested texture storage stays 32 MiB per size / 96 MiB across sizes;
  no added audio-callback work or per-frame material generation. Layered fallback
  handles software/smaller-texture renderers and allocation failure. Bounded
  camera-transform caching is also implemented.
- **Physical evidence:** focused protocol/display checks covered help persistence/
  toggles, signed proportional pitch changes and native motor-rate telemetry,
  held-record pan reanchoring, 400% zoom and clipped half-screen views. Controlled
  two-colored-record A/B improved 39.33 → 51.75 fps (~32%). Finite production
  samples measured 59.06 fps stopped and 51.81 fps playing both colored records,
  with zero reported output underruns. These do not guarantee continuous 60 fps,
  manual touch feel, output fidelity or latency. Final larger-help reading
  comfort and appearance/readability across all palettes await owner acceptance.

See the [Settings/pitch checks](VALIDATION.md#focused-checks-on-the-physical-gr-2),
[larger help](VALIDATION.md#larger-physical-help-text) and
[atlas checks](VALIDATION.md#single-batch-colored-record-surfaces--2026-12-13).

## Current interaction contract

Overview has Deck 1, Deck 2 and combined views. WIN/FIL select Deck 1/Deck 2;
MIX selects combined and repeated MIX toggles focus. Shift+WIN/FIL focus a deck while retaining combined view
or Settings context; outside those contexts Shift+WIN/FIL select and reset the corresponding deck camera.
MAC/Menu toggles Settings; Shift+MAC opens Help. Operator previews inputs in
LIVE and FILE and push applies them. FILE Shift+Operator turn selects a track;
the next push cues that candidate with Shift held or released. MOD retains quartz reset.
Operator must not become a tempo-nudge control. Touching an inactive record
retains encoder focus. Contacts/buttons keep independent press-time ownership.

EQ defaults lit with High/Mid/Low/Trim rows for Deck 1 left and Deck 2 right. EQ unlit selects utility: RIGHT1 input gain (Shift: input source); RIGHT2 crossfader curve.
RIGHT3 provides horizontal PAN (Shift: vertical); RIGHT4 zoom (Shift: opacity); RIGHT5 free;
RIGHT6 SLIP grip; RIGHT7/8 waveform amplitude/time. Cameras and clipped
hit geometry match, with separate combined framing per deck. Zoom 100% is
calibrated actual size; REAL MM, legacy ANGLE and FIXED 100% scratch mappings are selectable. Visual linking does not link sound, record size, source or scratch
mapping. VIEW LINK is in CAMERA and links camera, markers, scope style/gain/window
and BPM visibility only; layout, opacity and panel/bar visibility stay
per deck. Palette is shared across both decks independently of VIEW LINK. SOURCE TO LIVE is per deck and defaults OFF.

Deck 1/Deck 2 waveform lanes and the global fader overlay are read-only and
pass touches through. The physical fader mixes the decks with pickup and
BLEND, SHARP, EQUAL POWER or LINEAR, with read-only gain graphs. Settings uses full-screen grouped cards,
hierarchical Operator navigation and explicit contextual help. Preserve shared
Master/Phones, launcher input ownership and recovery behavior. Detailed controls
are in README.md and AGENTS.md.

Owner confirmation closes the earlier view-button/LED, touch alignment,
five-contact independent-release and combined Shift-focus acceptance gaps for
that implementation. Later changed mappings/gestures still need their own
checks. Corner SLOW pads, Operator nudge, the separate 1:1 page and standalone
label/material selectors are retired, not backlog items. Direct rim and FWD/REV
platter hand controls are implemented; manual mechanics tuning remains open.

## Product assessment and revised priorities — 2026-12-13

Planning assessment recorded at the owner's request. Cutglass has a strong
identity as a dedicated scratch instrument; its engineering is ahead of its
demonstrated musical reliability. This is a judgment from source and recorded
checks, not a new hands-on playing/listening result or an acceptance claim.

**Strengths to preserve**

- Application-specific GR-2 controls, independent touch/deck ownership and
  visible feedback form a coherent instrument design.
- Reconstruction, scratch trajectories, pickup behavior and platter mechanics
  have substantial engineering and regression coverage.
- Independent two-deck recordings/files, routing, EQ and crossfading provide
  useful musical scope.
- The distinctive visual identity is worth retaining.
- Source builds, data-preservation checks and comprehensive control references
  provide a strong maintenance foundation.

**Weaknesses and risks**

- Sound and feel remain insufficiently accepted. Numerical checks do not settle
  convincing scratch sound, natural response or the owner's earlier listening
  concerns; a repeatable reference reassessment is needed.
- Extreme paired-rate and pickup-change workloads still exceed processing
  headroom. Finite common-rate passes do not establish sustained reliability.
- Tracking, travel, camera, mechanics, pickup and file-policy options create
  substantial learning and diagnostic complexity.
- Complete touch-to-output delay and its variation under load remain unmeasured;
  reduced PCM queue capacity alone does not establish responsiveness.
- The missing independent headphone cue feed limits conventional two-deck DJ
  use and must be clear in product positioning and onboarding.
- Visual polish has progressed faster than core sound/feel acceptance. The next
  phase should establish dependable musical behavior.

**Improvement order**

1. Establish a repeatable listening benchmark: a recorded build/settings
   baseline, known material, representative gestures, captured delivered output
   and a reference-turntable comparison (items 1, 6, 7 and 8).
2. Measure complete physical touch-to-output latency and variation under load
   (item 7, promoted to P0).
3. Resolve or clearly bound measured performance limits while preserving
   reconstruction quality and uncapped travel (item 1).
4. Stress ordinary musical workflows alongside extreme fixtures: scratching
   during loading, source changes, cueing and mixing (items 1, 2, 9 and 10;
   item 10 promoted to P0).
5. Establish an evidence-based recommended default profile and simplify the
   normal learning/diagnostic path while retaining advanced options (new item 17).
6. Defer discretionary musical features and cosmetic polish until core clean
   output, latency and representative listening/feel gates are accepted.
   Correctness, legibility, accessibility and diagnostics remain eligible work.
7. Create the reusable user-manual skill and apply it to Cutglass (item 18),
   incorporating the short “first five minutes” guide, the accepted default
   profile and the headphone-cue limitation. Keep [CONTROLS.md](CONTROLS.md)
   and the existing illustrated guide consistent with the manual.

The [remaining work index](#remaining-work-index) incorporates these priorities
without renumbering existing items. The source profile and guide are now implemented (2026-12-18 section above);
physical recommendation/walkthrough and broader acceptance remain distinct.
Validation for this documentation update: checked item numbers, priority order,
internal references and whitespace. No new runtime or physical test evidence
is claimed by this assessment.

## Research and record/fader coordination baseline — 2026-12-20

**Validated finitely; correction and listening acceptance open.**
[The reference benchmark](SCRATCH_REFERENCE_BENCHMARK.md) checks primary scratch,
touch-interface and musical-latency research against the retained source. It
adds a reproducible synthetic shared-mixer diagnostic, executed on the
workstation and physical GR-2 with matching results. A constructed 10 ms fader
cut centered on a negative-to-positive record turn is already fully reopened
23.083 ms before the delivered turn. Prediction OFF/ON reproduce the same
case. A diagnostic-only 28 ms shift of fader commands aligns that cut; this is
neither an installed fix nor a recommended workaround. Do not add blanket
fader latency to close the test. Treat relative record/fader timing as P0 work
under items 1 and 7, together with motion accuracy and total physical latency.

All 33 application C/header hashes match installed source provenance. The
standalone probe passes strict workstation/native ARM64 compilation and
workstation ASan/UBSan. Its hardware execution is compute-only and adds zero
reported live-application xruns/recoveries; no physical gestures or analog
output are measured. Existing 40-case controller and 196-replay slow-motion
checks pass. The latter still has a worst steady relative speed RMS error of
47.20% at 0.005× in its declared quantized scenario; passing uncertainty-aware
limits is not perceptual acceptance. Normal physical status sampling records
a 5.833 ms median output queue over 10.042 seconds, not finger-to-sound delay.

Installed runtime/settings remain unchanged. No reference deck/recorder is
available for this session; web papers and example pages supply research, not
a matched listening result. Next: broaden coordinated cuts across both fader
ends, pickups, cadence and recovery, then compare reduced-delay record-path
candidates without weakening existing travel/waveform bounds. Details and
reproduction commands are in the linked benchmark. Item 15 remains deferred;
cartridge coloration/noise cannot fix this relative timing gap.

## Remaining work index

Stable item numbers are retained. Priorities describe remaining evidence/work,
not a claim that every gate is accepted. Unattended roadmap work is authorized. Implemented parts above must
not be re-created simply because their broader acceptance gate stays open.

| Item | Priority | Status | Remaining work / completion evidence |
| --- | --- | --- | --- |
| 1 | P0 | Cue seams, retained C1 profiles and known stops installed; finite full-stream cue/dual-scratch/replacement passes; broader acceptance open | All source gates pass. Normal physical protocol runs pass every frame of 32 recalls, both three-minute dual-scratch streams and both 35.16-second held-replacement streams at unchanged waveform/rate limits, with zero added underruns. First isolate the retained 1.279-second application input-age spike during replacement; waveform passes do not establish responsiveness. Then prioritize broader ordinary musical/source/mixing, independent analog/reference listening and complete physical touch-to-output checks. Extreme paired-rate/output-worker pressure remains bounded separately behind core acceptance. Preserve reconstruction, raw travel, source timing and existing limits. See current evidence above and AUDIO_BENCHMARK.md; finite application PCM does not establish overall sound/latency acceptance. |
| 7 | P0 | Retained onset/finish profiles, delivery recovery and analytic joins implemented; physical latency/reference feel pending | Compare DIRECT/STABILIZED, small inner-radius movements, slow reversals, chirps, high-frequency material, stop-before-lift and moving releases using known material. Resolve the observed application input-age spike during replacement. Measure complete physical touch-to-output delay and its variation during dual playback/loading using synchronized input/output evidence rather than PCM queue size; preserve the current scheduling policy until evidence supports a change. Use the repeatable listening/reference baseline from item 1. |
| 10 | P0 | Cue seams, load-stop/rollback and held adoption validated finitely; broader source/mixing/listening acceptance pending | All 32 cue transitions and continuous held-replacement PCM pass the original gates during peer scratching; new loads remain stopped. Isolate the 1.279-second input-age spike during replacement/diagnostic load before accepting timing. Broaden material, bidirectional joins, source/mixing changes and rapid policy/cue work under sustained dual-deck load. Repeat failed/new/restored-load checks only for regressions or broader coverage. Record audible results and timing/counters together; protocol/application PCM passes do not establish manual or analog acceptance. |
| 2 | P0 | LIVE USB receive freeze confirmed during cue testing; unresolved | With a verified continuous Mac source, capture hardware/application pointers remained frozen for 45 seconds and source RMS was zero. A volatile gadget reconnect/fresh source did not recover; cue/main output continued with zero xruns. This does not establish the installed driver’s source provenance. Keep the existing driver/OS read-only and do not implement per-app switching. Separate receiver diagnosis remains open; see the cue validation record. |
| 3 | P0 | Current-build scaled wrap/known-signal retention pass; full-size memory acceptance pending | Current-build full capacity with known signals on both decks, decoder/cache replacement pressure and 2-GiB hardware. Preserve total-installed-RAM budgets, independent histories and bounded caches. |
| 4 | P1 | Legend/readout/SIMD optimizations installed and finitely compared; frame spikes remain | Most of five sequential physical theme pairs improve FPS 8–10% and median p95 frame time, with variable worst-frame maxima. Graphics/UI already uses CPU 2; excluding other app threads adds less than 1% in two repeats. Preserve image/mesh/waveform quality and sampling cadence. Profile remaining CPU frame preparation, held/combined/camera transitions and file-analysis/loading pressure; evaluate parallel preparation or renderer-process isolation with measured input/display latency. Smooth 60 Hz and owner acceptance remain open. See the 2026-12-20 deployment and validation record. |
| 5 | P1 | Earlier owner checks accepted; revised guide/mappings pass physical protocol checks; manual acceptance pending | Validate the installed shared-detent trial with physical encoders, then subsequent menu/camera/transport changes, both encoder directions/fine mode, physical fader pickup/slow travel/endpoints, modal workflows and input-loss cancellation. Keep protocol checks separate from physical switches/touch. Validate the recommended default profile and learning path from item 17 with the existing contextual control guide. |
| 6 | P1 | Numerical audit and selected physical ruler/finger checks pass; broader/reference-feel acceptance pending | The previous 2,376-case audit is historical; current tests pass 1,440 signed calibration cases for supported modes plus migration/ownership checks. Owner ruler checks and signed REAL MM / 100% strokes on 7/10/12-inch records pass visually; 7/12-inch native travel traces agree with the reported-coordinate reference, while 10-inch has visual confirmation only. Stationary touch remains steady during zoom. Recording-start-limited attempts are excluded; repeat inside available history. Original data/settings/entry and unchanged runtime are restored/verified. Follow the [session-close test plan](#item-6-follow-up-tests--session-close-handoff): capture 10-inch travel, then stage radius/deck, zoom/policy and tracker/release/held-camera checks. Independent sensor accuracy and reference-deck feel remain unverified. See [reference](TRAVEL_CALIBRATION.md), [numerical evidence](VALIDATION.md#scratch-travel-calibration-audit--2026-12-14) and [physical evidence](VALIDATION.md#physical-travel-markers-and-finger-checks--2026-12-14). |
| 8 | P1 | Platter/rim/FWD/REV implemented; reference feel pending | Compare record holds, simultaneous rim/record gestures, signed nudges, slip transfer, startup and brake with reference behavior. Tune demonstrated differences; do not restore retired corner pads. Use the same recorded material/settings and reference comparison as items 1 and 7. |
| 9 | P1 | Four fader curves and smooth stereo DJ EQ implemented; manual performance acceptance pending | Check pickup, headroom/center, endpoints, rapid cuts and cut-in with both decks playing and touch/external target changes. Nominal cut-lag millimetres are not measured calibration. |
| 17 | P1 | Starting-point profile plus simplified gain/playlist/scratch setup implemented; physical acceptance pending | Choose a dependable recommended setup from measured sound, latency, control and reference comparisons. Document tracking/travel/pickup/mechanics/file-policy choices and a reproducible reset/diagnostic baseline. Reduce redundant choices or unclear terminology while retaining advanced options and saved user preferences; validate learning and ordinary workflows with the owner. |
| 18 | P1 | Reusable skill/template, manual/quick start and inspected 41-page searchable PDF implemented; physical walkthrough pending | Maintain the source-verified manual, screen provenance and directly included CONTROLS.md appendix. Complete the physical walkthrough and incorporate accepted default-profile choices when items 5/17 close; preserve USB cue/input limitations and explicit evidence scope. See [manual](docs/manual/MANUAL.md) and [maintenance](docs/manual/AUTHORING.md). |
| 11 | P2 | Source/export and verified runtime/reinstallation audits implemented and validated; overall release acceptance pending | Repeat relevant reproducibility/integration/data-preservation/export checks after changes; finish open core gates before claiming full release acceptance. Include the accepted default profile, user manual/quick start (18) and explicit headphone-cue limitation in release readiness. |
| 12 | P2 | PHONO model implemented; cartridge research pending | Measure a reference cartridge/needle before claiming matching response; preserve DIGITAL comparison. |
| 14 | Owner-requested | Approved buttons and retained-pressing shared lighting implemented and installed | Owner approved the second study and current controls. Native ARM64 gates, 864 actual-artwork cases and matched physical RISOGRAPH timing are recorded; All-scheme instrument protocol checks are complete; the retained renderer is preserved in the current integration. Appearance acceptance remains open. Prototype the missing angle-dependent unevenness/roughness response before further lighting acceptance. FULL rendering cost remains higher. This explicit request resumes the postponed button work; it does not close core sound/latency/feel gates. |
| 13 | P3 | Nineteen schemes implemented; optional polish | Further work only for specific contrast/readability findings in deck, waveform, menus and playhead feedback. Discretionary polish waits for core audio/latency/feel acceptance; concrete legibility/accessibility defects remain actionable. |
| 15 | P3 | Not implemented; deferred | Optional independently controlled, default-off surface crackle/wear after clean scratch acceptance. Never mask playback defects. |
| 16 | Owner-requested | USB cue and FAST/ROBUST buffering installed; finite output/latency-estimate/protocol gates pass; LIVE USB receiver and analog/manual acceptance open | Device/source/buffer Settings, Utility RIGHT1, shared Phones cue gain, Tonverk recovery and source builds are implemented. The new 90-second-per-profile runs and concurrent scratch protocol added zero xruns; estimated extra cue buffering fell from 32.8 to 10.6 ms, with analog alignment unmeasured. The 180-second simultaneous input/output run and dual-scratch/control protocol checks pass with zero added xruns. LIVE USB capture separately froze under a verified host source despite a volatile reconnect; cue output remained healthy. Resolve receiver reliability, physical latency, analog/listening isolation, manual controls, actual cable removal and lower-socket acceptance. See [USB cue](USB_HEADPHONE_CUE.md). State this practical DJ-workflow restriction in onboarding (item 18) and release positioning. |

For continuing audio work, first establish delivered-output cleanliness with
known material and synchronized timing; then assess scratch reversals/releases,
physical distance and delay, and reference platter feel. Endurance/source/
cache-pressure checks remain separate gates. This is the recommended agenda,
not a claim that every possible investigation needs another implementation.

P0 now also includes end-to-end latency and ordinary musical workflow stress.
Use the listening/reference baseline to guide default-profile decisions (17)
and the user manual with its quick start (18). Discretionary feature/cosmetic work waits
for core sound, latency and representative feel acceptance, with correctness,
legibility and accessibility fixes still eligible. See the [product assessment](#product-assessment-and-revised-priorities--2026-12-13).

## Documentation audit completed — 2026-12-13

ROADMAP.md and HANDOFF.md were reconciled against dated validation and source
history, then consolidated here. Corrected stale installed-build/theme claims,
outdated controls and pending features; separated completed audio fixes, finite
passes, actual extreme-rate limits and still-unaccepted sound/feel. The CPU-3
correction governs timing interpretation; older CPU-0 tables are historical.
Added the documented headphone-cueing limitation to the future-work index.
HANDOFF.md now redirects here and AGENTS.md requires updates to this single
record at task completion. Detailed historical evidence remains in VALIDATION.md
and Git rather than a second current-status narrative.

Validation for this documentation-only task: reviewed local Markdown targets and
validation-section anchors, checked the diff for whitespace errors and retained
all existing item numbers 1–15. No application/runtime/physical tests were run;
no installed artifact was changed. Broader audio/scratch acceptance remains
incomplete; subsequent unattended authorization is recorded above.


## BPM detector research — 2026-12-18

Research completed; its original-method experiment is now implemented in the
source-only multi-hypothesis section above. Reviewed Queen Mary/Mixxx,
Essentia and FMP primary references and compared their methods with the current
native estimator and FILE cache/router. The present per-band winner reduction
and weighted fusion can lose competing metrical hypotheses; an observed wrong
FILE result cannot be fixed by tuning LIVE lock hysteresis. See
[TEMPO_ANALYSIS.md](TEMPO_ANALYSIS.md#detector-improvement-research--2026-12-18)
for the proposed multi-candidate spectral/beat-sequence experiment, separate
FILE/LIVE execution, analyzer-version cache invalidation, dependency/license
constraints and real-music acceptance plan. Research itself did not change
runtime behavior; the new source implementation is separately recorded above.
The owner's reported musical correctness problem still requires representative
music acceptance. Next: compare the implementation and external baselines on
privately held failing examples and a held-out annotated corpus, then validate
remaining physical input/listening acceptance.
