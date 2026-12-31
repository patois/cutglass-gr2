# Cutglass roadmap and handoff

This file owns current status. See [controls](CONTROLS.md) for mappings,
[validation](VALIDATION.md) for measurements and [the documentation index](docs/README.md)
for specialist guides. Earlier task records remain in Git at `62795cd`
(`git show 62795cd:ROADMAP.md`).

## LIVE beat counters — 2026-12-31

Cutglass now applies Audio Station’s accent, backbeat and continuity checks
to both LIVE inputs. The change reuses each deck’s background analyzer and
keeps the existing FILE cache and playback path. Clear, regular drums
can skip a model request. The first GR-2 comparison identified a short
fill that could double the reading. Tests now vary the start of the fill
and the polling phase. Matching LIVE feeds now share a single observation
so a busy frame cannot defer only one of two identical analyses. Separate
routes, different gains and FILE retain independent readings. Next verify
the shared input and compare frame times and audio against Beta 3 on the
instrument.
See [validation](VALIDATION.md#live-beat-counters--2026-12-31).

## Installed and published builds

- **Public Beta 3** — [v0.3.0-beta.3](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.3)
  at `bd9b3ca`, runtime `6f5b2af1`. Includes folder search, wrapping FILE
  previews and the chassis compiler fix. [Build and downloads verified](VALIDATION.md#beta-3-publication).
  Next verify this package on the instrument and complete hands-on checks.
- **Installed development build** — `c6894a5`, runtime `918d8dc6`, verified
  on the GR-2 on 2026-12-29. SEARCH starts at the open folder and FILE
  track previews wrap. [Scripted checks](VALIDATION.md#folder-search-and-file-track-selection--2026-12-29)
  passed. Next check live startup, touch, Operator and uninterrupted playback
  while scanning. An intermittent synthetic USB FIFO assertion passed on reruns.
- **Public Beta 2** — [v0.3.0-beta.2](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.2)
  at `17fdc99`, runtime `aac8b2d2`. [Launch verified](VALIDATION.md#beta-2-deployment-and-draft)
  before the search update. [Source and ARM64 downloads verified](VALIDATION.md#beta-2-binary-publication).
  Keep the published tag fixed.
  Repeat grouped playback, scratch and Files tests before attributing performance gains.

## Documentation cleanup — 2026-12-29

**Implemented and checked locally.** Separated project rules, specialist
requirements, build diagnostics and historical evidence. Reconciled current
control and release guidance. Checked local Markdown links and fragments,
source hashes, licensing and whitespace. Rebuilt the [manual](docs/manual/MANUAL.md)
and refreshed the browser illustration. See [documentation checks](VALIDATION.md#documentation-checks--2026-12-29).
No runtime, device or release change.
Keep dated measurements in the evidence log and refresh the affected status
here when acceptance changes.

## Remaining work index

Unattended roadmap work is authorized. Keep the stable item numbers.
Prioritize delivered-output quality, timing and everyday mixing under load.
Defer discretionary features and polish until the core audio, latency and feel
checks pass. Correctness, legibility and accessibility fixes remain eligible.

| Item | Priority | Status and next check |
| --- | --- | --- |
| 1 | P0 | Cue and scratch transitions passed finite tests. Listen to known material at delivered output and compare reversals, releases and seams under load. |
| 7 | P0 | Measure finger-to-sound delay and reference feel. The [coordination benchmark](SCRATCH_REFERENCE_BENCHMARK.md) exposed a 23.083 ms gap in one synthetic cut. Broaden the cases and test lower record delay without adding blanket fader latency. |
| 10 | P0 | Exercise source switching, held adoption, failure rollback, cues and both decks in representative mixes. Finite checks passed. |
| 2 | P0 | Resolve the confirmed LIVE USB receive freeze with a continuous verified host source. Test capture separately from headphone output. |
| 3 | P0 | Scaled retention passed. Check full-size history, memory pressure, wrap and sustained playback with known signals. |
| 4 | P1 | Frame spikes remain. Compare matched theme, camera, analysis and settled workloads with audio counters. |
| 5 | P1 | Check current mappings, guide, dialogs, detents and simultaneous contact ownership by hand after scripted passes. |
| 6 | P1 | Follow the [calibration plan](TRAVEL_CALIBRATION.md#continuing-physical-calibration). Capture the missing 10-inch trace, then vary radius, deck, zoom and grip. |
| 8 | P1 | Compare platter, rim, nudges, slip, holds and release feel against a reference deck. |
| 9 | P1 | Check all four fader curves, pickup, endpoints, headroom and EQ during rapid cuts. |
| 17 | P1 | Evaluate the [starting profile](PROFILE.md) in ordinary musical use before recommending defaults. |
| 18 | P1 | Walk through the [manual](docs/manual/MANUAL.md) on hardware. Keep USB limitations visible and [rebuild the PDF](docs/manual/AUTHORING.md) after edits. |
| 11 | P2 | [Release tooling](RELEASE.md) passed local audits. Repeat clean dependency build and CI. Product acceptance remains open. |
| 12 | P2 | Measure a reference cartridge before claiming that [PHONO](PHONO_RESEARCH.md) matches it. |
| 14 | Requested | Approved button work integrated. Preserve study references and the later shared groove material. Further visual experiments remain paused. |
| 13 | P3 | Nineteen schemes implemented. Address specific readability issues as reported. |
| 15 | P3 | Optional wear and crackle deferred. Keep disabled by default and never mask playback problems. |
| 16 | Requested | [USB cue](USB_HEADPHONE_CUE.md) passed finite output tests. Check analog alignment, isolation, controls, cable removal and lower socket. LIVE capture remains open under item 2. |
