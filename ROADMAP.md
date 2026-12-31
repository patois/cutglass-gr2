# Cutglass roadmap and handoff

This file owns current status. See [controls](CONTROLS.md) for mappings,
[validation](VALIDATION.md) for measurements and [the documentation index](docs/README.md)
for specialist guides. Earlier task records remain in Git at `62795cd`
(`git show 62795cd:ROADMAP.md`).

## Beta 4 release candidate

Package the LIVE improvements with guided desktop setup. The release
includes matching setup source and uses the existing verified installer.
The installed development build below remains the physical reference.
Next verify the release archives and assess the new build on the instrument.

## LIVE beat counters — 2026-12-31

**Implemented and deployed.** Both LIVE inputs use Audio Station’s accent,
backbeat and continuity checks. Matching inputs at the same nonzero gain
share one analysis. Each deck still applies its own pitch and RPM. FILE
estimation, caching and playback are unchanged. The GR-2 followed sustained
tempo changes and held through a short fill and scripted scratching.
See [validation](VALIDATION.md#live-beat-counters--2026-12-31) for frame
times, CPU and audio results. Half- and double-time errors remain possible.
Next assess unfamiliar music, hands-on response and delivered sound.

## Installed and published builds

- **Installed development build** — `d5d5883`, runtime `c21d64f8`,
  verified on the GR-2 on 2026-12-31. Includes the LIVE changes above.
  The launcher entry and saved data survived the upgrade from `918d8dc6`.
- **Public Beta 3** — [v0.3.0-beta.3](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.3)
  at `bd9b3ca`, runtime `6f5b2af1`. Includes folder search, wrapping FILE
  previews and the chassis compiler fix. [Build and downloads verified](VALIDATION.md#beta-3-publication).
  Used as the physical playback baseline. Hands-on search, touch, Operator
  and playback during scanning remain open.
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
