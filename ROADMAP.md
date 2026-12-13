# Cutglass roadmap and priorities — 2026-12-13

**Current owner direction:** remaining audio checks are postponed. Read
[HANDOFF.md](HANDOFF.md) before continuing. The selected visual, Settings and rendering follow-ups are implemented and installed.
Focused physical UI/rendering checks are recorded below; do not automatically
resume the broader P0 audio or scratch-fidelity agenda from this table.

Priorities apply to the **remaining work**, including acceptance of implemented
features. They are not completion claims. Work from the top of the table down;
within a priority, the order reflects dependencies and performance risk.

- **P0 — Reliability blockers:** clean output, continuous capture and bounded memory must hold before fidelity results can be trusted.
- **P1 — Core performance and fidelity:** responsive two-deck operation, safe physical controls and convincing scratching are the main product goal.
- **P2 — Release readiness and sound research:** finish reproducibility checks and optional measured pickup refinements after the core is dependable.
- **P3 — Optional polish:** additional appearance and character effects follow clean, reliable audio.

Existing build, license, source-export and data-preservation requirements apply
to every change, regardless of the priority of the release review below.

## Prioritized work index

Item numbers are stable references; table position gives execution order.

| Item | Priority | Work | Current status and next completion evidence |
| --- | --- | --- | --- |
| 1 | P0 | Output deadlines and unintended crackles | Timing diagnostics, FIFO scheduling, native file validation, removal of zero-weight reconstruction work at unity/below and shared-bank source traversal are implemented. Reproduce remaining underruns under dual-deck rendering, source changes and cache loading; verify clean delivered and external audio. Resolve or explicitly bound over-budget paired rates and DIGITAL/PHONO transitions without weakening reconstruction silently. |
| 2 | P0 | USB endurance, interruption and source independence | The retained original driver passed a finite comparison; application mitigations alone previously failed. Extend physical endurance across mixed and shared analog/USB inputs, independent FILE playlists and both safe cross-deck directions. Check received frames, hardware progress, fresh known-source samples, isolation and underruns; exercise host interruption/recovery without silently changing system configuration. |
| 3 | P0 | Full cyclic history and memory pressure | The prior unity-optimized build crossed both full 42-minute histories on the physical 8-GiB unit with zero reported underruns; sampled raw/groove windows stayed unchanged afterward. One sampled deck was silent. Known-source retention on both decks, simultaneous decoder/cache replacement pressure and the 2-GiB tier still need evidence. The newer shared-bank build has update/reopen checks, not its own full-capacity pass. |
| 4 | P1 | Worst-case display and startup responsiveness | Completed: cached Silver artwork, bounded camera-transform caching and a single native atlas draw for colored record surfaces, with layered fallback. A controlled physical comparison improved two-colored-record rendering from 39.33 to 51.75 fps without increasing requested texture storage. Worst-case zoomed-out/combined views, held gestures, transitions and two file workers still need profiling with audio counters; finite averages do not establish continuous 60 fps. See the completed-work summary below. |
| 5 | P1 | Physical controls, menus and contact safety | View buttons/LEDs, combined-view focus chords, touch alignment and independent five-finger release have owner confirmation. Validate subsequent menu/camera/transport changes, both encoder directions/fine mode, fader pickup/slow travel/endpoints, press-time ownership and input-loss cancellation. Keep protocol-injected checks separate; preserve launcher recovery and shared Master/Phones. |
| 6 | P1 | Scratch distance, camera and record-size consistency | REAL MM and legacy DISPLAY mappings, calibrated zoom and inverse touch transforms are implemented. Compare equal physical gestures across zoom, radius and 7/10/12-inch records on the instrument; include combined-view clipping, camera reanchoring and signed release travel. Check the actual per-deck mapping before comparison. |
| 7 | P1 | Clean scratch input, release and end-to-end response | DIRECT/STABILIZED tracking and source-clock trajectories are implemented. After P0 gates, compare slow reversals, near-spindle motion, fast chirps, high-frequency material and stop-before-lift/fresh signed releases with known material and a reference turntable. Measure complete finger-to-sound delay separately from PCM buffer capacity. |
| 8 | P1 | Platter mechanics, rim and FWD/REV feel | Separate platter/record mechanics and direct rim/hold controls are implemented. Validate manual simultaneous record/rim gestures, signed pushes, slip transfer, startup/brake and recovery against reference behavior. Corner SLOW pads are retired; do not restore them as unfinished work. |
| 9 | P1 | Crossfader performance | Center-unity BLEND and optional SHARP/cut lag are implemented. Physically check pickup, center/headroom, both endpoints, cut-in and rapid articulation with two playing decks, including touch/external target changes. Nominal millimetres are not measured cut-in calibration. |
| 10 | P1 | Continuous playlists, repeat/order and transition cues | Per-deck files, continuous joins, OFF/SINGLE/ALL, deterministic shuffle and countdowns are implemented. Verify audible forward/reverse joins, rapid policy/cue changes while scratching, stopped new/restored loads, failure rollback, held adoption and per-deck warnings under sustained dual-deck load. |
| 11 | P2 | Release/build/install review | Completed for the current rendering/Settings revision: pinned native Debian 12 ARM64 build, 232 Python checks, native graphics/engine/session and decoder/file integration, data-preserving physical update/reopen and source-only export. Repeat relevant checks for later changes; broader release acceptance still depends on the open reliability and fidelity gates. Keep evidence scoped to the tested revision. |
| 12 | P2 | Measured cartridge/needle response | Optional PHONO velocity/RIAA processing exists; cartridge-specific accuracy is unverified. Research and measure a reference before refining pickup behavior or making physical-accuracy claims; preserve DIGITAL comparison and clean playback. |
| 14 | P2 | Theme-integrated deck labels and vinyl colors | Implemented: ten themes select 20 original deck-specific label designs and coordinated vinyl materials; all palettes share the selected Silver Reference chassis details and fixed lamp, with theme-colored panels and a touchable pitch fader; SILVER retains its Heritage pressing finish; separate label/target/material pickers are removed. Settings previews actual cached pressings. Source/build and software UI checks cover both decks, theme persistence, geometry and nonvisual-state preservation. Installed and inspected on the physical display, including 400% zoom and clipped combined views. Final hands-on appearance/readability acceptance across every palette remains open. See VALIDATION.md. |
| 13 | P3 | Coordinated themes and low-light readability | Ten palettes, including the selected SILVER default, are implemented; all share the refined chassis and lamp. Visual inspection is recorded in VALIDATION.md. Further palette work should address specific contrast/readability findings across deck, waveform, menu and playhead states. |
| 15 | P3 | Surface crackle, stylus character and wear | Surface noise/wear are future implementation work. Add independently controllable, default-off options only after clean scratch acceptance; research character behavior separately and never use effects to conceal playback defects. |

Two-deck routing, selected-deck/source controls, visual scope and SOURCE TO LIVE
are implemented foundations, not new feature projects. Their remaining audio
independence and safety work belongs to items 2 and 5; their render and gesture
acceptance belongs to items 4–8. File/camera work is covered by items 6 and 10.
This avoids treating the repeated historical descriptions below as extra tasks.

When the owner resumes the broader audio agenda, the recommended next investigation
is **item 1**, recording audio deadlines and
frame times together under the current two-deck workload. Item 2 then extends
the finite USB result, and item 3 completes the capacity gate. Do not mark the
core complete from an isolated pass, average frame rate or UI toggle. This
priority review adds no new physical-test or listening results.

## Completion-record maintenance — completed 2026-12-13

AGENTS.md now requires ROADMAP.md and HANDOFF.md updates for every completed
task, including documentation-only work. Each update must identify completion
and acceptance status, scope, validation results, limitations and remaining
steps, and reconcile stale current-status text. This rule and both status
records were reviewed together and passed `git diff --check`; no application
code changed and no new runtime or physical tests were needed or performed.

## Completed visual and Settings work — 2026-12-13

These tasks are implemented, installed and covered by the current source/build
checks. They are no longer feature implementation requests:

- **Silver Reference / Silver Heritage:** brushed aluminium, machined rim,
  refined buttons and metal caps, warm paper labels, realistic grooves and
  track bands, and fixed red strobe illumination reflected onto the rim. All
  ten themes share the improved deck layout, lamp and controls while retaining
  their coordinated panels, per-deck labels and vinyl colors. SILVER is the
  default for new/invalid preferences; valid saved themes are preserved.
- **Scratch markers:** the former vinyl-lines option is SCRATCH MARKER, with
  LINE, STRIPE, ARROW, DOT and TAPE choices and actual-record previews. MARKER
  COUNT remains 0–8, with zero hiding markers. Persistence and visual linking
  preserve marker phase and audio behavior.
- **Pitch controls:** each deck has a touchable pitch fader and saved ±8%/±10%
  PITCH RANGE. Changing range preserves normalized fader position and rescales
  nonzero pitch proportionally: +4% at ±8% becomes +5% at ±10%, and negative
  values follow the same ratio; zero stays zero. Touching the other deck’s
  pitch fader does not change encoder focus: the top bar/menu report the selected deck. The
  global crossfade overlay remains read-only. The stop-time label is BRAKE.
- **Settings help:** explicit ? opens and toggles help closed; there are no
  automatic popups or idle timers. The outlined 520×286 box uses 14-pixel main
  text and centers within the Settings content area, leaving categories clear.
  Help persists until interaction and explains function, current value, allowed
  values and meaningful defaults. Dismissal does not edit covered settings.
  It is confined to Settings and its choosers. AGENTS.md requires the same
  behavior and useful wording for future settings.
- **Rendering cost:** accelerated renderers use one native record-surface draw
  with a prebuilt 4096×2048 atlas, preserving original artwork pixels, spindle
  and filtered edges while reducing overdraw. Requested texture storage stays
  32 MiB per size / 96 MiB across the three record sizes; material preparation
  remains before audio starts, with no added audio-callback work. Smaller or
  software renderers and allocation failures retain the layered fallback.

Focused checks on the physical GR-2 used application-protocol input, display
captures and native telemetry. They covered help persistence/toggling and
layout, positive/negative proportional pitch changes with the other deck
unchanged, native motor-rate response, and 400% zoom/pan with half-screen
clipping. These do not establish manual touch feel, audio fidelity or latency.
The owner requested the final larger help size after reviewing the preceding
version; its latest manual reading comfort remains unconfirmed.

The controlled two-colored-record comparison improved average frame rate by
about 32% (39.33 → 51.75 fps). Finite production samples reached 59.06 fps
stopped and 51.81 fps with both colored records playing, with no reported output
xruns during those checks. These are scoped observations, not a continuous
60-fps or underrun-free guarantee. Remaining workload, endurance and listening
acceptance stays in items 1–10. See [VALIDATION.md](VALIDATION.md) for methods
and limits and [HANDOFF.md](HANDOFF.md) for the installed revision.

## Resumed investigation — 2026-12-12

Item 1 remains the first blocker. A controlled application-protocol run on the
physical instrument covered both single-deck views, the combined view, two
held records and two moving rims with independent FILE playlists. Reported
output/capture underruns stayed zero; parameters, cameras, transport, selection
and view were restored. Moving rims reduced sampled display windows to
24–49 fps with an 84.50 ms maximum frame interval while mean audio rendering
remained about 0.515 ms per 128-frame block. This separates a reproduced display
problem from an output-underrun reproduction; it establishes no listening or
touch-sensor acceptance. USB was inactive.

The new `tests/session_benchmark.c` measures the actual shared renderer with two
synthetic histories, rather than extrapolating the older single-deck probe.
Its physical CPU sweep exposes over-budget simultaneous signed rates in settled
DIGITAL and PHONO as well as pickup transitions. Keep item 1 open and profile
these cases without reducing reconstruction quality or silently capping source
travel. Investigate the moving-rim display cost under item 4 with audio counters
alongside it. See the latest VALIDATION.md section and BUILDING.md for scope,
measurements and reproduction. Items 2–3 still need their separate endurance,
interruption and full-capacity evidence.

A follow-up removes the zero-weight neighboring filter bank at unity speed and
below, preserving the original reconstruction kernel and conservative history
support. The complete native source build and physical compute checks pass;
the source-built update is installed with saved data preserved and both FILE
playlists reopened stopped. Physical shared-renderer unity means improved to
approximately 1.02/1.22/1.44 ms for DIGITAL/PHONO/midpoint, respectively. Faster
paired rates still exceed deadlines, so this is additional headroom rather than
completion of item 1. The moving-rim display problem remains open as well.

The shared-traversal source build retains the adjacent ARM64 banks’ separate
phase sums and scalar tails. It passes exact numerical comparisons and the full
native build; physical compute probes show lower above-unity costs, but paired
fast decks and pickup transitions can still miss deadlines. It is now installed,
with saved data preserved and both FILE playlists reopened READY and stopped.

Before that update, the prior unity-optimized build crossed both full 42-minute
histories on the physical 8-GiB unit with zero reported underruns. Sixteen sampled
raw/groove windows stayed identical during continued capture after wrapping;
eight were nonzero on Deck 2 and eight were silent on Deck 1. Peak observed app
RSS was about 4.25 GiB, with at least 2.39 GiB available memory in that finite run.
These observations do not cover the newer build at full capacity, known-source
retention on both decks, simultaneous cache replacement pressure or 2-GiB
hardware. Those parts of item 3 and the other P0 gates remain open.

## Output-CPU timing clarification — 2026-12-12

The earlier CPU-0 compute tables describe the system-work CPU, not the running
application's output worker on CPU 3. A direct same-binary comparison now pins
and reports affinity and scheduling; all seven DIGITAL PCM checksums match
across CPUs 0 and 3. On CPU 3, paired ±3.83x averaged 0.608/0.734/0.980 ms in
DIGITAL/PHONO/midpoint, with all 160 measured blocks per case below 2.667 ms.
Extreme rates still exceed budget: paired ±63.83x averaged 4.731/4.886/9.688 ms.
The normal-policy probe shares CPU 3 with the running FIFO output worker, so
its elapsed times also include that contention; these are not delivered-audio
or unconditional deadline results.

Use the updated `session_benchmark --cpu N` procedure and actual application
`audio_timing` for item 1. Do not interpret the historical CPU-0 tables as
production output-thread timings. A temporary concurrent-rendering prototype
matched serial PCM/transport in its finite compute checks, but adds overhead
at common rates and does not resolve every extreme case. It remains outside
the application pending evidence that its scheduling/capture tradeoffs are
needed. No new runtime worker or application update was introduced by this
diagnostic correction. The next acceptance work still needs actual output
counters and known material under dual playback, loading and source changes,
followed by the USB and cache-pressure gates.

## Detailed status and request history

The handoff below preserves earlier requests and finite observations. Its
historical “next” wording, mappings and pause point do not override the index
above, the current [README.md](README.md), [AGENTS.md](AGENTS.md), or the later
owner confirmations in [VALIDATION.md](VALIDATION.md). In particular, WIN/FIL
now select Deck 1/Deck 2, MIX selects both, labels use explicit deck targets,
and the corner SLOW pads have been removed.

# Historical handoff — 2026-12-12

The owner requested a handoff after resolving recurring USB recording freezes. The complete authentic-turntable goal remains active: implemented mechanics, finite numerical tests and near-60-fps samples do not establish reference-Technics scratch fidelity. Read this section first, then README.md, MODEL.md and the latest VALIDATION.md sections. Preserve AGENTS.md, including direct IDA MCP use for any reverse engineering; never use REA.

## USB capture: diagnosis and current implementation [P0, item 2]

The symptom was not an exhausted RAM history. On the physical 8-GiB instrument each deck has approximately 42 minutes of cyclic history; one captured freeze occurred after about 83 seconds of incoming USB samples. The native received-frame counter and ALSA hardware pointer stopped together while playback continued. The PCM still reported RUNNING with no available input and no reported xrun. Silent incoming samples are distinct from this failure: silence still advances the counters.

Closing/reopening the USB PCM did not recover that stalled endpoint. A controlled USB device reconnect recovered it without restarting the application or clearing RAM. Retaining the capture handle through route changes alone was insufficient: a subsequent finite switch run still stalled. Kernel observations caught an empty OUT completion with ENODATA after an approximately 4.16-ms completion gap; the audio OUT endpoint then had queued requests but no active request while feedback continued. This identifies a transport stall, not an application history limit or mutex deadlock. The gap does not by itself prove an interrupt-latency root cause. The installed driver uses buffer DMA; do not assume descriptor-DMA patches apply. No kernel/module/gadget/boot modification is part of this application change.

The production application now keeps USB capture open and drains it after its first subscription, including intervals when both decks select analog or FILE. Only subscribed deck histories receive those frames. Analog retains subscription-based opening. On Linux with at least four allowed CPUs, processing placement assigns display to the third allowed CPU, both capture workers to the second, and output to the fourth. On this instrument that is display 2, capture 1, output 3; USB interrupts were observed on CPU 0. Existing FIFO priorities remain unchanged. Background/input workers retain their original CPU allowance. Unsupported CPU sets or placement errors fall back safely; GR2_CPU_SEPARATION=0 opts out. Runtime processing_layout reports actual application placement.

**Application-only reliability gate FAILED; the subsequent original-driver comparison passed and the original driver is now retained.** The production placement passed two full source-switch cycles with fresh nonzero audio, but the subsequent ten-minute observation failed after about 251 seconds during rim/control workload. USB hardware progress stopped again after an empty ENODATA completion. A prior 600-second temporary-placement pass did not establish reliability. The switch run’s final all-values equality assertion was separately invalidated by the owner moving the physical fader; retain that new physical value rather than restoring it. Do not describe CPU placement or warm capture alone as fixing the USB issue. The successful original-driver comparison and retained remedy are described below.

Input health tracks actual received-frame progress and exposes WAITING FOR AUDIO after a coarse 1.5-second no-progress threshold between one-second status samples. Both the performance warning and monitor status remain distinct from RAM capacity. This warning never fills missing input with fabricated samples, moves a playhead or reconnects USB. No automatic USB-reset watchdog is installed. Investigate any recurrence using both hardware-pointer and application-counter evidence before changing ring-buffer arithmetic.

The final installed runtime bundle SHA-256 is b6df3d3184607bd332ad3da6d102436ac158ba4c4f971565120fc3d5bcfd8972. The pinned native Debian 12 ARM64 build passes 159 Python checks plus the required native mechanical, trajectory, controller, release, decoder, file and two-deck session suites. The source lock covers application/tests/build inputs. Physical results and their finite scope belong in VALIDATION.md; a ten-minute observation is not an unlimited reliability guarantee.

## Driver comparison follow-up [P0, item 2]

A reversible comparison loaded the original module already supplied with this exact kernel, leaving installed module files unchanged during the experiment. Its USB OUT synchronization interrupt remained enabled, unlike the failing override. A first source cycle delivered frames but had silent material because the USB reconnect stopped host playback; the owner confirmed and resumed playback. That first run failed its nonzero-audio assertion and must not be reported as a complete audio pass.

A subsequent two-cycle source run passed in 219.61 seconds with 10,576,320 additional USB frames, the same capture owner/start time, fresh recorded RMS 0.08914 and 0.04989, and zero reported underruns. It restored sources, motor states, sound values other than the independently operated physical fader, selected deck and saved playlist paths. Independent rim/five-contact and five Settings/deck-switch cycles also passed. The original driver then completed a 600.10-second hardware-pointer observation, adding 28,794,816 frames without a receive stall or reported underrun, including repeated rim/five-contact and Settings/deck-switch workloads. A separate 240-second trace reader observed 253,634 successful OUT completions and no ENODATA event; this does not prove recovery from a missed transfer. Steady display returned to about 59.94 fps; zoomed-out gesture workloads included lower rates around 42 fps, so all-view near-60-fps performance remains open.

The original module supplied with the exact installed kernel is now retained for future loads. The prior override was checksum-verified and saved at /var/lib/cutglass-usb-driver-backup/dwc2.ko with a manifest, removed from the module override directory, and the dependency index regenerated. The already-running original module and USB stream were preserved, without another reconnect. The temporary rollback service is stopped, and the isolated trace instance is removed. No kernel image, gadget descriptors, boot parameters or USB sync/interval configuration was changed. The app installer does not alter system drivers or distribute kernel binaries. See VALIDATION.md for rollback details and evidence limits. Longer endurance, host interruption/recovery and full buffer-capacity tests remain open; the observed finite comparison is the basis for this instrument’s remedy, not a universal USB reliability claim.

## Newly implemented platter control [P1, item 8]

The owner selected both direct platter contact and FWD/REV hold controls. The metal rim is separately draggable at world radii 159–166 mm. It drives platter motion through a bounded audio-clock trajectory queue; the record still interacts through the slipmat and may be held independently by another finger. Camera changes reanchor and cancel old projected travel, release passes signed momentum after queued travel, and input loss/overflow cancels safely. Source timestamps, contact ownership and quantization bounds are retained. The native tests establish finite angle conservation and signed release handling; protocol-driven physical application checks bypass the touch sensor and cannot prove fingertip feel.

FWD/REV hold pads apply progressively built signed hand torque while the forward motor servo remains active. They do not edit pitch, move the playhead directly or claim factory reverse buttons. Multiple same-direction contacts do not multiply force; opposite pads request zero signed pressure. The existing corner SLOW pads remain passive braking. Operator must never become a nudge control. Details and intentional, unmeasured force constants are in MODEL.md.

## Performance and source contract at handoff [P0/P1, items 2–10]

- Overview is the sole performance view. WIN selects Deck 1/2; Shift+WIN resets its camera. MAC toggles full-screen grouped Settings; Shift+MAC opens Help. Preserve the slim encoder-aligned PCH/SPD/STP/BRK/LVL strip and shared Master/Phones.
- RIGHT1/2 are input gain/source; RIGHT3/4 pan; RIGHT5 common opacity including bottom readouts; RIGHT6 actual-size zoom; RIGHT7/8 waveform gain/time. Popups show parameter/value without encoder names. Mass/slipmat remain Settings-only. Settings must not return to the rejected virtual-encoder design.
- The physical fader mixes Deck 1/2 with both near unity at center. Its display and both monitors are read-only touch-through overlays. Deck 1 remains left, Deck 2 right. Vertical lanes are adjacent 60-pixel full-height edge lanes; horizontal lanes are adjacent rather than stacked. Lower status/fader bars have separate visibility toggles.
- Each deck has an independent LIVE/FILE mode, analog/USB/other-deck capture route, playhead, history, cue, motor, playlist and decoder worker. Two different saved playlists are already supported; the physical saved state was checked to contain two tracks on one deck and four on the other with different paths. Never replace this with a global playlist.
- Shift+Preset opens the ordered browser. FILE Operator turn silently selects a track; push cues it. Shift+Operator switches LIVE/FILE; RIGHT2/FX offer analog, USB, the other deck and FILE. Normalize Operator direction exactly once. Source changes during holds defer adoption safely. FILE replacement keeps live capture independent and preserves newer explicit mode intent on success/failure.
- Playlists are continuous virtual records across 1–N WAV/AIFF/FLAC/MP3 files. OFF/SINGLE/ALL repeat, FORWARD/REVERSE/RANDOM order, saved shuffle identity, per-deck countdown toggle/lead and lane warnings are implemented. Keep looping in the native source timeline, never UI-polled end seeks.
- Cross-deck sampling taps before the global fader. Permit either one-way route but reject reciprocal routes, including latent dependencies while FILE is selected. SOURCE TO LIVE is per deck and defaults OFF; fresh-source/release rules still apply.
- History/cache budgeting uses total installed RAM, not free memory. Two-deck histories are approximately 10.5/21/42 minutes each on 2/4/8-GiB tiers at 48 kHz with raw+groove planes. Aggregate file caches are 128/256/512 MiB split between decks. Actual full-capacity endurance and 2-GiB memory pressure remain unverified.
- Zoom 100% means calibrated actual record size. Inverse world transforms govern record/rim targeting and camera changes. Faded neighboring decks are independently touchable without changing encoder focus. Visual linking does not link sound, files, source or scratch settings. Five centered label styles are implemented, including default SEPIA.

## Historical renderer pause point [P1, item 4]

The owner explicitly stopped further work after the USB handoff. No renderer implementation changed after commit 1f3ed9f. The next investigation was the roughly 42-fps zoomed-out two-deck/gesture workload. Source inspection found that the faded neighboring deck currently uses separate full-screen opacity composites for artwork, controls and a held-rim highlight. Consolidating these is only a profiling hypothesis; visual compositing semantics must be checked before changing it.

A physical baseline measured approximately 59.93 fps and 8.93-ms mean draw time at the owner's current camera. The benchmark was interrupted at the owner's request while waiting for a camera adjustment, before obtaining its zoomed-out comparison. Its finally block reported restored geometry, selection and motor states, zero contacts, and unchanged zero underruns; subsequent status confirmed no held contacts. Do not treat this interrupted run as a performance comparison or a new scratch acceptance pass. No further test or code change is authorized until the owner resumes. The app remains running for the owner, with the original USB driver retained as described above.

## Next acceptance work [use prioritized index above]

The index separates the former bundled acceptance list into explicit tasks:
P0 output/capture/capacity (items 1–3), then P1 responsiveness, controls,
physical scratch geometry, reference fidelity, platter feel, fader and playlist
acceptance (items 4–10). Release review follows at P2; additional visual and
surface-character work is P3. Reference listening depends on clean, stable
audio, and new effects must not mask defects. Never ask the owner to test the
reserved launcher recovery chord.

The owner's saved record-travel mode retained the legacy display-angle option during this USB work; new-user REAL MM defaults and the metal-rim world transform are separate. Check the actual per-deck setting before comparing physical distance. Do not silently change unrelated sound settings to make a test pass.

# Later sound character options [P2 pickup research / P3 effects, items 12 and 15]

Owner request, 2026-12-12: add optional vinyl surface crackle, needle/cartridge character and record wear in a later phase.

The optional PHONO velocity/equalization model is implemented; measured cartridge-specific behavior, surface noise and wear remain open. These character options are separate from fixing unintended playback crackles. Keep them disabled by default and independently controllable. First establish clean scratching and reliable capture/playback. Do not mask defects with simulated surface noise. Cartridge, stylus and wear behavior need their own reference research and validation before claiming physical accuracy.

# Visual themes [historical requests; current completion summary above]

Owner request, 2026-12-12: provide more visually pleasing color schemes. CLUB/CLASSIC/EMBER selection is implemented and installed; physical rendering has been inspected. Explore coordinated, selectable palettes for the deck, waveform channels, highlights and low-light use while retaining readable labels, useful contrast and clear playhead feedback. Treat these as a later visual design pass.

Five original record-label choices are implemented in DISPLAY → RECORD LABEL: SEPIA (default), DUB, ACID, WHITE and NIGHT. The choice is persistent per deck and follows the existing individual/both-decks visual scope. All label textures and the initial displayed scene are prepared before audio starts. These are appearance options, independent of motor and sound behavior.

## Accepted theme/label direction — P2, item 14 (2026-12-12)

Follow-up implemented: chassis surfaces use the unselected Palette card
background, preserving existing vinyl colors. DISPLAY → ALWAYS BLACK VINYL
adds a saved app-wide override for both records; labels remain themed.

The owner requests replacing the standalone record-label picker with theme
integration. Selecting a theme must choose coordinated, unique label artwork
for each deck. Latest owner revision: labels must fit the overall color theme
aesthetically, rather than matching each deck’s assigned color. This supersedes
the earlier blue-Deck-1/yellow-Deck-2 color-matching direction. Apply the overall
palette relationship to every available theme and make each theme/deck label
distinctive rather than using one generic label with a different tint.
Coordinate the vinyl colors aesthetically with the overall theme and label
artwork as well. Priority remains P2.

This supersedes the older request for five independently selectable labels;
the separate label-selection and target flow is removed in the theme-integrated
source. The integrated Silver Heritage implementation is now installed on the
physical instrument following the authorized update. Keep label previews representative of the
actual rendered records, preserve per-deck identity, saved theme state, spindle
alignment and rotation/audio linkage, and check both records across all themes
in performance and Settings. Theme changes must not change sound, source,
playlist, scratch mapping or record size. This is P2, after the P0/P1 reliability
and performance gates and ahead of P3 palette polish and surface effects.
Implementation, software visual checks and focused physical display inspection
are complete; final manual appearance acceptance across all palettes remains open. The theme-derived artwork/material migration replaces
older picker instructions; the saved theme is authoritative.

# Two-deck core: implemented; acceptance remains [P0/P1, items 1–10]

Owner expansion, 2026-12-12: implement two independent vinyl decks now, with higher priority than the remaining playlist features. Each deck needs its own playhead, motor, scratch state, cue, file playlist and source choice. Controls act on the selected deck; shared Master/Phones and the global fader remain global. The fader mixes Deck 1/Deck 2 with the established center-unity contour, replacing live/vinyl mixing. Default monitors show Deck 1 and Deck 2. Show the selected deck number at the very left of the compact top strip without moving the five encoder-aligned labels.

Implementation progress: the shared native renderer/mixer, subscription-driven I/O adapter, split-budget Python deck bindings, independent file workers and selected-deck input router are implemented. Synthetic checks cover pre-fader taps, reciprocal rejection, atomic restore, shared output accounting, held file adoption and retained contact/button ownership across deck switches. The performance entry point now uses the shared session: WIN deck selection, the leftmost deck number, dual playhead-centered monitors, persistent session/deck state, global deck mixing and recording-source selection are integrated. The initial update is running on the physical instrument, with capture/display and protocol-driven UI observations recorded in VALIDATION.md. Complete physical simultaneous-playback, controls, touch, source-independence and listening acceptance remain open.

The integrated quick, direct deck switch uses this mapping: WIN switches the selected deck and Shift+WIN resets its camera. Shift+Operator push switches the selected deck's LIVE/FILE source, and Operator retains stable FILE track selection. Captured fingers and press-time button ownership must remain safe across deck switches; releasing one contact must not release another deck's held record.

Each deck may use analog, USB, files/playlist, or the other deck as its input. Cross-deck sampling taps that deck's signal before the global crossfader/mixed output. Permit Deck 1→Deck 2 or Deck 2→Deck 1, but never both. Enforce this in native routing transactions as well as the UI, including restored presets and persistent background capture routes while FILE playback is selected. Reject an unsafe route without changing the existing valid routes. Never record the combined output back into either deck.

Use a single output/mixer owner and one capture reader per needed hardware input, with independent deck histories and gain processing. Budget combined history/cache memory from total installed RAM, not free memory. A conservative initial history allocation splits the existing total budget: approximately 10.5/21/42 minutes per deck on 2/4/8 GiB tiers at 48 kHz stereo float raw+groove planes. Split the existing aggregate file-cache allowance between decks too. Budget decoding/staging, waveform snapshots and worst-case two-deck DSP, and preserve the source-only native build workflow.

A physical probe observed simultaneous analog and USB capture with both hardware pointers advancing. This supports concurrent-capture feasibility; distinct known-signal independence, sustained dual rendering, routing, touch/control ownership, crossfade and cross-deck recording still need physical verification. Mix both software decks to the existing stereo output; do not imply additional independent stereo physical outputs.

Follow-up physical validation completed 19 protocol-driven source/audio checks: per-deck USB/FILE/analog switching, shared USB and shared analog capture with both motors running, simultaneous independent playlists, both one-way cross-deck routes, and reciprocal-route rejection. See VALIDATION.md for measurement scope and limits. Sustained reliability, simultaneous distinct-source isolation, physical control/gesture acceptance and scratch listening remain open; the finite routing run added no output underruns but does not resolve earlier ones.

# Source and spatial performance controls [P0/P1, items 1–7]

Implemented: SOURCE TO LIVE per-deck preference, selectable individual/linked visual scope, a spatial overview revealing a faded neighboring deck, record-specific touch without changing encoder focus, explicit focus badges, persistent active-source readouts, and FILE in the RIGHT2/FX source list. Software/native checks and initial physical UI inspection are recorded in VALIDATION.md; full physical gesture/listening acceptance remains open. Link future label/color options through the visual-scope policy. Keep source-follow preferences, record size and sound settings independent.

Investigate output-thread deadline misses and startup contention on the physical instrument. Existing and new sessions have reported output underruns; neither passing numerical tests nor near-60-fps steady display samples resolve that audio requirement.

Output timing now separates render wall/CPU time, render lock waits and successful-write gaps, with the most recent underrun context in status JSON. The shared session requests modest FIFO audio-worker priorities with priority-inheritance locks and reports actual scheduling/fallback errors. Deck monitors skip the unused live-waveform calculation. Continue physical workload and listening validation; these changes do not establish unconditional underrun-free operation or reference-turntable fidelity.

Production file loading now validates decoded samples in native code while releasing Python execution. A physical startup observation reached roughly 57–60 fps during cache filling without the earlier 100+ ms regular-frame stalls; see VALIDATION.md for the finite measurements and remaining initial artwork-preparation cost. Preserve invalid-sample rejection and the standalone decoder fallback.

# Per-deck playlist options and transition cues [P1, item 10]

Owner requests, 2026-12-12: add an enable/disable toggle and configurable warning lead time for a playhead-following track countdown and flashing cue on the corresponding deck monitor lane. Track joins, holds, reverse scratching, seeks and the final record end must be handled correctly; each deck keeps its own state. Keep the indication compact and visual only.

Implemented: FILES Settings, independent warning toggle and 1–120-source-second lead, NEXT/END readout and a one-Hz lane pulse. Boundary metadata is captured in the same file-adoption epoch; the final countdown uses the native reachable playhead limit. Holds/reverse/stop/cache loading suppress the pulse. Playlist repeat and ordering below are now implemented; broader acceptance remains open.

Add Repeat Off / Single Track / All and track order Forward / Reverse / Random. Reverse changes file order, not sample playback direction. Random establishes a shuffled virtual record that remains consistent when scratching backward across joins. Implement looping at the source/render timeline, not by polling track ends and seeking from the UI; retain seamless interpolation and background capture. Build these on the two-deck core so source routing, mixer behavior and Settings scope remain coherent.

Implemented: immutable ordered/repeated file timelines, OFF/SINGLE/ALL and FORWARD/REVERSE/RANDOM choices, saved deterministic shuffle, per-deck policy, staged adoption after release, and logical track readouts over continuous native positions. Short repeated units use a bounded decoder memo to avoid a decoder process per tiny cycle; playback never performs per-cycle transport seeks. Native/decoder fixtures compare loop-join raw/groove samples and traverse both directions. Physical natural-wrap observations and their limits are recorded in VALIDATION.md. Complete scratch/listening and sustained-load acceptance remain separate work.

Resolved the older-record activation race during new FILE preparation while LIVE. Mode retries wait for preparation, failed requests restore the prior mode intent only if no newer explicit choice intervened, and superseding requests retain the proper fallback. Gated native fixtures and a physical browser/failure/LIVE-override workflow cover these paths; broader source/disconnection and endurance acceptance remain open.

# Scratch-distance normalization across view scales [P1, item 6]

Owner request, 2026-12-12: improve scratch-distance mapping by relating the size of the on-screen vinyl to a real vinyl record.

The calibrated 1:1 view works in physical millimetres. A REAL MM overview mapping is now implemented alongside the selectable original DISPLAY mapping. Deterministic checks cover the physical arc, contact radius, 7/10/12-inch sizes, anisotropic calibration, signed wrap and consistent release units. Complete physical gesture comparison remains open. The mapping must account for the displayed record's physical size, the selected real 7/10/12-inch record diameter, and the finger's radius from the spindle. Distinguish a cropped life-size view from a genuinely scaled view. Define and compare equal-distance gestures across views against a real record, including the resulting audio travel, pitch and release momentum. Do not equate pixel-angle consistency in the current overview with correct real-vinyl finger distance.

# Autonomous implementation status [priorities in index above]

The owner subsequently authorized implementing the goal and the roadmap autonomously, followed by continued authenticity improvements. The withdrawn POD nudge and withdrawn monitor-position swap are excluded: POD edits the focused value, the initial monitor-position swap remained withdrawn; the subsequent explicit two-deck design now places Deck 1 left and Deck 2 right. Current work preserves clean signal/control behavior while integrating independent decks, DJ-style mixing and near-60-fps responsiveness. BLEND mixing now has an optional SHARP contour with adjustable cut lag; physical cut-in/rapid-articulation acceptance remains open. Scale-normalized scratch travel is implemented with physical acceptance still open. An optional linear velocity/RIAA pickup model is implemented for DIGITAL/PHONO comparison; cartridge-specific reference accuracy remains open. Surface noise and wear remain implementation work; the integrated two-deck system still needs its complete physical acceptance gates. Do not mark the roadmap complete based on a UI toggle or a narrow software test.

# Scratch input fidelity [P1, item 7]

## Progressive corner nudging [retired; current platter work is P1, item 8]

Owner request, 2026-12-12: add touch nudge zones at the corners of the vinyl player. Holding a corner progressively slows the selected deck: a longer hold applies more braking, with a bounded slowdown and smooth motor recovery on release. Keep this separate from record scratching and Operator control; Operator must not become a tempo-nudge control. Make the zones visually discoverable and track each contact independently, including cancellation and deck changes. Tune the progression and recovery on the physical instrument rather than claiming a particular turntable response from a software check.

Source-clock continuity and sparse-report recovery are implemented. Optional sensor-aware STABILIZED tracking now reduces modeled quantization error in the checked complete-path scenarios; DIRECT remains available. The mode uses encoded grid metadata and calibrated geometry without a larger startup reserve. Fine movement near the spindle, high-frequency material, unmeasured touch centroid noise, end-to-end delay, reference recordings and physical listening/gesture acceptance remain open. Do not equate finite software improvements or installed integration checks with completion of authentic scratching.

# Accepted continuous file playlist and camera work [P1, items 6 and 10]

The owner selected a LIVE / FILE source switch with a playlist of 1–N WAV, FLAC, AIFF and MP3 files acting as one continuous virtual record. Scratching must cross file boundaries in either direction. Keep live capture and monitoring independent. Use a bounded RAM cache, preserving the total-memory history policy; never block the audio renderer on disk I/O. In file performance mode Operator should have a stable track-selection role rather than following touched parameters: turn selects a track and push seeks to its start. The source-built audio decoder and bounded raw/groove cache primitives are implemented, with synthetic decoding and cache checks. The native engine source context is implemented and has synthetic signed DIGITAL/PHONO comparison checks. The cache worker, application bindings/browser and stable Operator track selection are implemented. Physical integration checks are in progress; listening and gesture acceptance remain open.

Free camera pan/zoom is implemented using RIGHT3/RIGHT4/RIGHT6, with a CAMERA Settings group and reset. The latest owner direction retains Overview as the sole performance view, removes the 1:1 page, and makes zoom an actual-size percentage with 100% life-size. Physical gesture acceptance remains open. Rendering and touch must use inverse transforms of the same camera: at 2× zoom the same screen distance corresponds to half the real-record travel. Preserve calibrated 1:1 behavior at unit zoom, contact-radius dependence, rotation signs and source-frame travel. Ordinary touch remains scratching; view manipulation must be explicit.

Latest UI direction: the virtual fader and monitors are read-only overlays; their contacts pass to the vinyl beneath them. Monitor opacity belongs in Settings and on a right encoder. Settings occupies the complete screen with readable grouped cards; the owner rejected the virtual-encoder prototype. Right-encoder adjustments should show semi-transparent, touch-through popups with the actual parameter label and current value. Input gain remains on RIGHT1 after the owner withdrew the proposed Settings-only restriction. Performance top and bottom bars do not belong on Settings. Keep Master/Phones shared. The owner asked whether performance LVL is necessary; retain per-deck premix trim for headroom, and keep TOP5 trim; RIGHT6 now provides zoom.

# Five selectable vinyl labels [historical implementation; replacement is P2, item 14]

Owner revision, 2026-12-12: provide five distinct record-label designs selectable in Settings, including a warm sepia paper/ink design. Save the selected label across launches and show it throughout the vinyl Overview. Keep lettering readable and preserve the label's physical alignment, record-size relationship and rotation timing. The previous request for a sepia-only label is superseded by this five-label selection.

Implemented and installed with per-deck persistence and visual-scope linking. A follow-up correction aligns label/record rendering to the spindle, removes the fixed pale backing and centers visible lettering. Software and physical display/Settings validation are recorded in VALIDATION.md; these appearance changes make no new scratch-fidelity claim.

Review any perceived rotation-speed issue against selected RPM, pitch and source travel before altering animation timing; the visual record and audio must stay linked. The measured normal-speed telemetry check is recorded in VALIDATION.md.

Progress: progressive corner braking is implemented as an audio-clock external platter load with independent contact ownership and cancellation. The native suites and a finite physical application-event/display run pass; manual feel and listening tuning remain open. Both the direct metal-rim gesture and forward/reverse hold pads are now implemented, as requested by the owner. These apply hand influence to the platter while retaining the forward motor servo and separate record/slip mechanics; manual physical feel and reference listening remain open.


Settings appearance follow-up, 2026-12-13: completed scratch-marker choices,
per-deck proportional pitch ranges and explicit Settings help are summarized
above. Focused physical protocol/display checks are recorded in VALIDATION.md;
manual touch feel and final reading comfort remain separate acceptance work.
