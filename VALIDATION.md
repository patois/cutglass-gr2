# Validation evidence

See [the roadmap](ROADMAP.md) for current priorities and the last verified
installation. Add dated results here with the revision, environment, measured
scope and remaining limits. Distinguish scripted checks from hands-on use.

## LIVE beat counters — 2026-12-31

The comparison uses synthetic stereo input with known timing. The
[paired benchmark](TEMPO_ANALYSIS.md#live-pulse-selection) gives the previous
and new LIVE locks identical native observations. Each has its own model
request history so the comparison counts skipped work correctly. Capture tests
also exercise gaps, source changes, irregular block sizes and expiry.
Instrument measurements are separate from synthetic accuracy checks.

The first instrument comparison with model inference disabled used 512
full-window polls per build on the physical GR-2. Eight alternating passes
per build measured thread CPU time for capture, native analysis and lock
decisions. The input switched from 128 to 90 BPM. Beta 3 averaged 14.074 ms
per deck per poll. The first implementation averaged 14.530 ms. Two polls
per second on two decks add about 0.18% of one core in that comparison.
Model inference and presentation timing were outside this measurement.

The host sanitizer check exercised 310 one-second windows with irregular
input blocks, silence, restarts, resets and 40–240 BPM candidates. Address
and undefined-behavior sanitizers reported no errors. The new native state
uses 16,320 bytes per active LIVE analyzer. FILE allocates none of it.

The first build, `ce7932b` (runtime `d4b404a4`), passed both 1,233-test
suites and the native build after updating the session check to compare
independently allocated histories by content. A three-minute physical
test then exposed a timing-dependent octave error on a four-second fill.
A single frame reached 37.75 ms in the packaged run. Both audio streams
remained uninterrupted. The build was tested in isolation.

A follow-up native replay varied the phase of the signal and sampler and
included missed polls. It covered 18 offsets for each direction of 75 ↔ 150,
85 ↔ 170, 90 ↔ 180, 96 ↔ 192 and 110 ↔ 220 BPM. The first implementation
switched on 58 of 180 short fills. A four-second minimum switched once.
A 4.5-second minimum held through every fill and followed all 180 sustained
changes, with a median of 7.7 seconds and a maximum of 8.5 seconds. These
timings use source time with the optional model disabled.

Revision `75787ef` (runtime `cc6116ce`) passed both 1,235-test suites and
the native build. In one three-minute GR-2 run only the first deck tracked
the step down before scratching. The second caught up after the gesture.
One frame reached 38.32 ms. Neither stream reported an xrun. This package
was tested in isolation. Separate poll tracing showed that a busy frame
can defer just the second pass on an identical input.

The follow-up shares one analysis when the session sends the same hardware
stream to both LIVE decks at the same nonzero gain. Regression tests cover
budget changes between reads, different gains, source and file changes,
pending locks, pitch and RPM, capture stalls, expiry and resource failure.

## Earlier measurements

The archive preserves the original log order within each file. Some topics
span several files. Search all entries with
`git grep -in "search term" -- VALIDATION.md docs/validation`.
Use the [CPU placement correction](docs/validation/foundation.md#explicit-benchmark-placement-and-output-cpu-comparison-2026-12-12) when reading older compute tables.

- [Playback, tempo and Files optimizations](docs/validation/playback.md) — 204 entries
- [Scratch gestures, rendering and audio deadlines](docs/validation/gestures.md) — 82 entries
- [Early application and hardware checks](docs/validation/foundation.md) — 95 entries
- [Reconstruction, calibration and performance](docs/validation/calibration.md) — 33 entries
- [Scratch prediction, controls and artwork](docs/validation/controls.md) — 40 entries
- [Sources, USB cue, menus and tempo](docs/validation/sources.md) — 37 entries
- [Display, configuration and release preparation](docs/validation/display.md) — 30 entries

## Beta 3 publication

2026-12-30. Published [v0.3.0-beta.3](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.3)
at `bd9b3ca`. Host and Debian 12 ARM64 suites each passed 1,222 tests.
The native application build passed graphics, controller, audio, decoder
and session checks. The tempo worker was rebuilt with verified headers.
The build reused verified source-built ONNX Runtime, converted model and
FFmpeg dependencies. [Ubuntu CI](https://github.com/patois/cutglass-gr2/actions/runs/52740719220)
passed and produced the same 751-file source archive as the local export.

Runtime `6f5b2af1` matched the tagged source lock. All 513 files verified
and two repacks were byte-identical. The packaged installer preserved
synthetic recordings, preferences, custom launcher metadata and the previous
release through a Beta 2 upgrade and Beta 3 reinstall in temporary storage.
All eight public asset digests matched. Runtime SHA-256
`5517e971ee569c8bda10bbb28632f5a6a86167fcc0de051270ae41b48d643a68`.
No physical installation or acceptance test was performed.

## Beta 3 preparation

2026-12-30. Initialized all four chassis point pairs before the two geometry
passes to address the Beta 2 compiler warning. Recaptured the manual from
source. All 35 illustrations matched pixel for pixel, so their original
encodings were retained. The 43-page manual passed automated checks and
matched the previously reviewed PDF SHA-256
`e2dc16a1ff72e8b43f3c759e4ae52003c28a9ffc9d8fb4314bcc0a3ad061cc99`.
No new installation or physical acceptance is claimed.

## Documentation checks — 2026-12-29

Checked repository Markdown paths, local heading links, fenced blocks,
licensing, source lock and whitespace. Compared the archived evidence with the
previous log. Recaptured 35 manual illustrations from application `c6894a5`.
Only the browser pixels changed. Retained the original encoding for the
34 identical images. The 43-page PDF passed checks for text bounds,
illustrations, bookmarks and contents links. Reviewed the contact sheets
and inspected pages 5, 18, 33 and 37 in more detail. PDF SHA-256
`e2dc16a1ff72e8b43f3c759e4ae52003c28a9ffc9d8fb4314bcc0a3ad061cc99`.
No runtime suite or physical walkthrough was performed.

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

## Beta 2 binary publication

2026-12-29. Reused the [previously tested build](#beta-2-deployment-and-draft)
at identity `aac8b2d2`. The embedded source lock matched tag 17fdc99.
The release audit in a clean checkout passed for all 737 source files and
the 513-file runtime, including licenses, matching application sources,
repeatable repacks and fixture data and metadata preservation on reinstall.
The installer exported from the tag verified and installed the package in
temporary storage. FFmpeg 9.1 source matched the decoder provenance.

GitHub reported all eight public assets uploaded with matching SHA-256
digests and the updated install instructions. The runtime SHA-256 is
`b25ce1e1beb371fb5d9fd989bed8371da37ba42db566d629a9a710f453bd0051`.
No new compilation, device installation or physical test was performed.

## Beta 2 deployment and draft

2026-12-26. Tag v0.3.0-beta.2 at 17fdc99. The host and Debian 12
ARM64 suites each passed 1,209 Python tests. The native application build
passed its graphics, audio, gesture, decoder and session checks. It rebuilt
the tempo worker with verified headers and reused the verified source-built
ONNX Runtime and converted model from Beta 1, plus the decoder dependency
cache. A fresh dependency rebuild remains outstanding. The runtime audit
verified matching application sources, byte-identical repacks and fixture
data preservation on reinstall.

The physical GR-2 verified the package before controlled shutdown. The
installer switched to
`aac8b2d2ab15f4508836d456d3a7cdad18c48a1061dfebd8ffc0acb1c0905924`.
All 513 installed file hashes matched. Preference and deck capture file
inodes, sizes and modification times, data and userdata directory metadata
and parsed launcher entry were unchanged across installation. Launcher
selection reopened this release. Its ALSA output thread owned a RUNNING
stream with hardware pointer advancing from 372080 to 530560. The status
snapshot predated this launch. No current xrun count, listening, physical
gesture or sustained playback result is claimed.

The tag archive reproduced all 735 locked inputs. The 737-file export
matched the commit. [GitHub Actions](https://github.com/patois/cutglass-gr2/actions/runs/51926513524)
stopped compiling the artwork helper on Ubuntu with
`-Werror=maybe-uninitialized` at `app/graphics.h:151`. The two loop passes
write point pairs 0/1 and 3/2 before use. Review compiler portability before
publishing. At this checkpoint the manually prepared GitHub pre-release was a draft.
GitHub digests matched both the local checksum file and source archive
(SHA-256 `35faeea68461c6dac7cd85e52d123a47a1b58294413ecc5140a3426e48fcd6e1`).
