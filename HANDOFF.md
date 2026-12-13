# Cutglass handoff — 2026-12-12

## Completion-record maintenance — 2026-12-13

Completed: AGENTS.md requires updates to both ROADMAP.md and HANDOFF.md whenever
a task completes, including documentation-only tasks. Record explicit status,
completed scope, actual validation and results, limitations and remaining work;
separate implementation from acceptance and distinguish evidence types.
Reconcile stale current-status text and label retained history clearly.
The instruction and corresponding roadmap/handoff entries were reviewed and
passed `git diff --check`. No application behavior changed or runtime/physical
testing was performed for this documentation task. Broader audio and scratching
validation remains open and paused; the discussion of its agenda did not run
or authorize those tests.

## Appearance build update — 2026-12-13

The owner chose the original Silver Reference chassis, requested believable
red illumination of the platter's strobe rim, then selected the Silver Heritage
record finish for its more realistic vinyl. This is implemented as SILVER in
DISPLAY → PALETTE, the default for new/invalid preferences. Valid saved themes
are preserved; choose SILVER explicitly to change an existing saved deck.
Linked visual scope still retains distinct deck sleeves. The other nine
palettes now share the same chassis layout, metal caps, screws and red lamp, with palette-colored panels and their existing vinyl colors.

The record textures now contain fine grooves, quiet track bands and broad
stationary sheen. Silver sleeves have warm paper, rust/teal print bands and an
original continuous-stroke lowercase wordmark. Red rim lighting is baked;
rotating dot colors use a prepared angular table. The chassis reuses the
existing metal texture and excludes the opaque platter area from its draw mesh.
The existing zoom/pan, size, spindle and touch mapping are retained. The axis-
aligned world surface uses SDL's fractional copy path to preserve rendering
when its corners leave the viewport. Existing held-pad feedback remains live.

The chassis pitch fader now accepts independent touch dragging. VINYL → PITCH RANGE saves ±8%/±10% per deck and rescales nonzero pitch proportionally to preserve fader position. DISPLAY → SCRATCH MARKER opens five actual record previews (Line, Stripe, Arrow, Dot, Tape); MARKER COUNT preserves the existing 0–8 repetitions.

Settings help is now medium sized (520×286, scale-2 main text, contrasting blue outline and HELP header) and opens only through ?. There are no automatic popups or idle timers; tapping ? again closes open help. Brief help shows function/current value/allowed values and meaningful factory defaults. It stays until interaction, centers within the Settings content area and stays out of performance and the browser. The scratch-marker chooser also has an explicit ? button. AGENTS.md requires this behavior and wording for future settings.

See the latest VALIDATION.md entry for the final source build and checks.
The owner subsequently authorized a physical instrument update and focused
Settings/pitch validation. The verified build was installed with saved data
preserved; explicit help and proportional pitch changes passed protocol-driven
checks on the real GR-2. See VALIDATION.md for physical checks and the unresolved
combined-view rendering cost. Remaining audio/fidelity and soak work stays paused.

## Colored-record rendering optimization — 2026-12-13

Accelerated record rendering now packs the existing world/neutral images into
one 4096×2048 atlas per cached size. A preallocated native batch draws each
surface once, omitting hidden opaque interiors and transparent corners while
retaining the original filtered edges/spindle. Requested GPU texture storage
stays 32 MiB per size (96 MiB across 7/10/12 inch); software/smaller-texture
renderers retain the layered fallback. Status reports the active surface path.

Controlled physical trials with two colored PLUM records averaged 39.33 fps
before and 51.75 fps with the new native path. These finite samples do not
establish a steady 60-fps guarantee or physical audio/scratch fidelity. See the
latest VALIDATION.md for installed-build checks, comparisons and limits.
The top stop-time parameter label is corrected from BREAK to BRAKE.

## Read first: current owner direction

The owner selected theme integration as the next priority. The earlier pause
still applies to remaining audio tests, soak runs, compute investigations and
general physical instrument updates. The owner authorized the current Settings/
pitch update and its focused physical checks; do not resume the broader agenda
automatically.

Read AGENTS.md, the prioritized ROADMAP.md index and the latest VALIDATION.md
sections. Theme integration now replaces the standalone label/material pickers:
nine palettes each select two original, distinct deck labels and coordinated
vinyl materials. The chassis matches the unselected Palette card background; original
vinyl colors remain. DISPLAY → ALWAYS BLACK VINYL adds a saved app-wide
override for both vinyl surfaces while retaining labels and chassis colors.
Individual and linked visual scope remain available. No
physical instrument update or acceptance is part of this appearance work.

## State at stop

The active physical check was interrupted with SIGINT; its finally block ran.
An independent status read confirmed zero contacts, both decks stopped, and
starting scene view and deck selection restored. Reported underruns remained
zero. The application was left running for the owner. There are no active
checks from this batch. The interrupted run is not an acceptance pass.

Both saved FILE playlists had reopened READY and stopped after the last update
(15 and 12 tracks). No runtime update was installed during the latest benchmark
investigations. The installed native library SHA-256 remains
`d3d65be9534fb0d7d016fd65824256e5ad5c6e12aa915ce0989a1c74b55a1951`, from the
shared-bank renderer build at `e5f2d2d`. Saved data was preserved on that update.

## Completed work and evidence

- `00b4b9f`: omit the exactly zero-weight neighboring filter at unity/below,
  retaining conservative reconstruction support.
- `e5f2d2d`: adjacent ARM64 filter banks share source traversal while preserving
  separate phase sums, lane grouping and scalar tails. Exact numerical tests
  and the required native source build passed; the update is installed.
- `7030f8b`: records the preceding build's full cyclic-history observation and
  sampled retention, plus installation/reopen of the shared-bank build.
  Both 42-minute histories crossed capacity on the physical 8-GiB unit; sampled
  raw/groove windows survived a later wait. One sampled deck was silent.
  This is not known-source retention acceptance on both decks or a full-capacity
  pass for the newer installed renderer.
- `a66d2bc`: benchmark accepts explicit CPU/count options, reports affinity and
  scheduler, checks active travel/gain/boundary state and prints PCM checksums.
  Host/native compilation and finite physical compute checks passed. Source
  export was verified against that committed revision.
- Shared hardware reference commits `0dd408a` and `833fcd7` record tracing support
  and the limited affinity/scheduler timing observation. Its required tests
  passed (75 checks, two skipped).

Earlier compute probes ran on CPU 0; actual app output runs on CPU 3, FIFO
priority 10, with display CPU 2 and capture CPU 1. Standalone CPU-3 probes were
normal policy, sharing the CPU with the live app. Paired ±3.83x fit the 2.667-ms
compute budget in DIGITAL, PHONO and midpoint, 160 blocks per mode. Extreme
paired rates still exceed it; this does not establish clean delivered audio.
See VALIDATION.md for complete timing, scope and checksums. The cause of the
CPU-placement difference is not established.

A helper-thread prototype remains outside the application: finite PCM/transport
checks passed, but ordinary cases gained little or slowed and extremes still
missed budget. A subsequent boundary-split convolution prototype also remains
outside the application: exact pair tests passed, all seven output checksums
matched in each mode across two 80-block repeats, but timing gains were small
or inconsistent. Neither experiment changed installed runtime or source.

The final interrupted physical application check started both FILE motors and
completed only its first 12-second single-view sample before interruption in
the next view. That sample reported zero added underruns, about 59.93–59.98 fps
and 0.494-ms mean shared render time. Combined/held-record/moving-rim phases
were not completed. Protocol events bypass touch sensing; no external audio or
reference listening acceptance was performed.

## Pending work and latest theme request

P0 audio deadlines, USB endurance/interruption, known-source history retention,
cache-replacement pressure and the 2-GiB memory tier remain open and postponed.
P1 display/controls/scratch/fader/playlist acceptance is also incomplete. Use the
roadmap index for scope, without resuming tests until the owner chooses work.

Theme-integrated labels (P2, item 14) are implemented. The separate label,
label-target and vinyl-material pickers are removed. Each saved theme derives
unique artwork and coordinated material for its deck; legacy appearance
selections cannot override that theme. Settings previews both actual records
from the same cache used by the performance renderer. Artwork remains original
procedural source with no downloaded image dependencies. See the latest
VALIDATION.md section for checks and limits.

The physical instrument remains on its previously installed revision. Remaining
P0/P1 acceptance and physical appearance acceptance stay open.
