# Cutglass development

## Remote pushes

Keep commits local by default. Never push to any remote unless the user has
explicitly approved that push. Approval to commit does not authorize a push.

## Shared groove structure preserves scheme colors — 2026-12-21

The owner clarifies that sharing TECHNO vinyl means its groove structure and
texture, not its black color. Preserve every scheme's original per-deck vinyl
colors and the functional global ALWAYS BLACK VINYL override. The preceding
all-black interpretation was incorrect and must not be used as a design rule.
Keep each scheme's labels, chassis, controls, lamps, sizes and touch geometry.
Use a source-derived neutral groove atlas for colored pressings and the exact
retained dark atlas for black; tint only the diffuse surface, never labels or
the separate reflection. Settings and marker previews must match actual colors
and honor the override. TECHNO's complete records and original screensaver stay
unchanged. Both quality modes share this material. Preserve faster startup by
sharing textures and avoiding retired lighting/curvature preparation; do not
restore per-theme atlas generation or introduce first-use asset loading.

## Quick slides instead of bounce — 2026-12-20

The owner rejects the slower 400 ms bounce and now explicitly requests smooth
slides without any bounce. This supersedes both earlier bounce requirements below.
Use 200 ms entry / 180 ms exit for Settings, Files and Guide, with monotone
quintic easing and no overshoot. Retain the respective right/top/left directions,
synchronized black fades, contact guards and the fader frame fix. Keep current
README, control guide and control documentation consistent with this preference.


## Softer dialog bounce — 2026-12-20

The owner requests a more fluid, satisfying dialog bounce. Use a gentle start,
one restrained overshoot and a smooth settle with zero endpoint velocity and
acceleration for Settings, Files and Guide; this supersedes the earlier sharp
320 ms back-ease entrance. Current entry is 400 ms with 2.832% peak overshoot;
exit is a monotone 240 ms glide. The black fade follows the same duration with
monotone easing. Keep directions, new-touch guards and the fader frame fix.
Judge owner satisfaction separately from trajectory/pixel/counter checks.


## Dialog frame consistency — 2026-12-20

The owner reports background/fader glitches as dialogs open. Input runs beside
rendering: latch the direct DJ frame's controller under the shared input lock
before painting, including the path where no panel transition is active. Never
let a partly drawn frame read a new dialog `view` for fader/layout coordinates.
Keep SDL painting outside the lock and retain the existing panel snapshots.
Regress this with actual readout pixels and a dialog event injected after frame
selection but before lower-bar painting; cover Settings, Files and Guide.


## Smooth support platter and circular TECHNO grooves — 2026-12-20

The owner requests smoothing the pixelated mat/platter underneath the record
and reports egg-shaped TECHNO groove rings. Use the existing full-resolution
2048px common support mat/metal rim under every pressing, retaining each mesh's
coverage margin, native strobe styles, chassis, labels and calibrated geometry.
This supersedes old small/pixel platter sampling for that support surface;
pixel chassis/control styles remain distinct. TECHNO uses a separately prepared
spindle-centred groove annulus with exact photographed paper/spindle pixels,
quiet concentric microgrooves and its independent reflection. This supersedes
preserving the photographed irregular groove paths, not the approved labels or
the unchanged original screensaver sprites. Keep preparation in the builder,
bounded startup textures and both quality modes consistent; add no per-frame
asset work. Check all sizes, sides, CPU/GPU paths and actual device pixels and
audio/frame counters. Implementation does not imply owner visual acceptance.

## Stable scrolling monitor waveforms — 2026-12-20

The owner reports peaks changing shape during scrolling and approves fixed
source-timeline peak groups with fractional display movement and caching.
Anchor groups to sample coordinates rather than the viewport/playhead; retain
both channels' transients and asymmetric int16 clipping. At close zoom use
individual source samples. Apply gain/zoom immediately and preserve signed
source movement; do not mask reshaping with temporal smoothing or peak holds.
Use time-axis pixel coverage at moving group boundaries, preserving a solid
common envelope without overlapping-alpha seams. Keep live partial bins and
file-source/retention invalidation correct. Bound UI-owned storage and native
copy locks; never add waveform work to audio callbacks. The old screen-aligned
APIs remain comparison/fallback interfaces; their exact-pixel contract does not
apply to the approved new monitor renderer. Verify translated pixels, forward/
reverse/stopped behavior and frame/audio counters on the physical instrument.


## Cache, frame tails and resident GPU vinyl — 2026-12-20

The owner requests implementing startup/cache improvements, long-frame tracing
and GPU-resident vinyl rendering (review points 1, 2 and 5). Preserve the current
material, labels, camera/touch geometry and audio DSP. Keep the CPU renderer as
an automatic compatibility fallback and an independent pixel reference. Use the
existing SDL-owned GLES context; never add a competing window/input/audio owner.
Bound GPU mesh/normal storage, prewarm saved pressings before audio starts, and
avoid per-frame mesh uploads. Validate actual window and texture-target pixels
and frame/audio counters on the physical instrument; fewer CPU operations alone
do not establish an FPS improvement. Keep slow-frame diagnostics bounded and
free of file names/paths, publish them asynchronously with cooperative Python
serialization, and distinguish startup/analysis from settled playback. Native
cache batches must retain short audio locks, per-cell epoch validation, correct
reverse prepends and bounded request cancellation. Do not equate faster cache
publication with faster total display startup or universally locked 60 Hz.


## Performance work must preserve observable rendering — 2026-12-20

The owner authorizes implementing the reviewed profiling, indexed-mesh and
mono-waveform optimizations and physical performance comparison. Retain the
complete lit record, current labels and touch geometry. Compare reconstructed
indexed attributes and actual SDL pixels against expanded rendering; SDL may
expand indices internally, so fewer input vertices alone are not a measured
GPU/FPS gain. Keep the existing expanded APIs for independent comparisons and
previews. Mono extraction must retain both channels' transients, asymmetric
int16 clipping, fractional zoom and exact four-pixel monitor rectangles.
Profile the active renderer, polling and status construction, including frame
tails; existing cache counters or a near-60 average do not identify a bottleneck.
Keep idle panel work bounded: LEDs need native transport/cue fields, not complete
PCM decoration, and an empty record-contact set needs no scene projection.
Retain all held nudge/rim/pitch refreshes and independent contact ownership.
Share frame-local status/routes only within that frame; input LEDs still need
fresh transport reads rather than a potentially stale display snapshot.

## Uniform small record labels — 2026-12-20

The owner requests the same small label size across all themes, using NOIR as
reference instead of DUB's larger paper. Use one shared physical label radius:
50 mm, capped at half the record radius for smaller discs. Keep source label
extraction measurements and artwork unchanged. Match Settings/marker previews
and label-relative marker placement. TECHNO's complete photograph already has
this size at 12 inches; reuse its cached paper label on smaller discs when
needed, preserving the surrounding vinyl. This supersedes older instructions
to preserve theme-specific displayed label sizes.


## Circular vinyl and quality feedback — 2026-12-20

The owner reports broken/incomplete records in ORBITAL, INDUSTRIAL, SUGAR,
8BIT and RISOGRAPH, unrealistic grooves and imperfect circles in FULL too.
Correct the source-derived vinyl material and circular coverage in both modes.
Use the same complete lit record in PERFORMANCE and FULL; vary shading mesh
sampling rather than omitting sections or flattening the material. Preserve
labels, cases, controls, nominal record radii, calibration and audio behavior.
Old approved source PNGs remain comparison inputs; replacement procedural
material is not owner-approved merely because the source artwork was approved.
This supersedes the earlier flat PERFORMANCE/reflection omission choices.


## Owner performance priority — 2026-12-20

The owner now prioritizes stable roughly 60 FPS and uninterrupted audio above
vinyl artwork fidelity. Retire detailed monitor rendering and its style choice.
If further measured savings are needed, simplifying vinyl rendering is authorized.
PERFORMANCE may omit TECHNO's extra slow reflection while retaining its complete
photographic record; FULL preserves it. This supersedes earlier prohibitions on
lowering detail for this task; preserve
readable controls, labels, touch geometry and audio behavior. Measure frame tails
and audio counters on the physical instrument; do not claim universal 60 Hz
from a short or single-theme result.

## Theme frame pacing — 2026-12-20

The owner reports visibly ugly frame drops with some schemes at their current
settings. Treat frame-time spikes and moving-record consistency as acceptance
criteria, alongside average FPS. Measure the actual saved camera, FULL quality,
monitor opacity/layout and concurrent file analysis before attributing a stall
to artwork. Compare the same running workload when possible; separate active
analysis from settled playback. Preserve each scheme's approved pixels, mesh
detail, sampling, waveform transients, controls and audio behavior. A modest
average-FPS increase alone does not close this complaint or establish smooth
60 Hz performance across schemes.

## Simplified configuration — 2026-12-18

The owner removed the utility Shift+RIGHT1 source shortcut and LEGACY ANGLE.
Shift+RIGHT1 is unassigned in utility; DJ EQ Shift fine adjustment stays active.
Retired pixel-angle preferences migrate to calibrated STANDARD while retaining
zoom compensation. MIXER exposes VINYL TRIM and post-EQ DJ TRIM; old VINYL CUT
attenuation is folded into VINYL TRIM on restore. FILES has one PLAYBACK POLICY
editor for all nine persisted order/repeat combinations, also used by Shift+MAC.
VINYL keeps primary choices and an ADVANCED VINYL child for tracking, hand-follow,
radius lock, mass and slip. AUDIO has an ADVANCED AUDIO child for shared prediction
and HF limiter. Do not restore the superseded shortcuts/cards from older notes
below. Keep CONTROLS.md, illustrated guide, manual/screens and migration tests
consistent; hardware validation of this change remains pending.

## Consistent encoder detents across the UI

When implementing sticky zero/default values, use one shared detent policy for
all continuous encoder edits throughout the UI, including performance controls,
both right-bank modes, Settings and camera editors. Behavior follows the
underlying parameter, not the physical encoder or the route used to edit it.
Use consistent capture, temporary hold, breakaway, reversal and Shift/fine-mode
rules; do not retain competing legacy snap behaviors in individual handlers.
Parameter units, ranges and meaningful zero/default anchors may differ, but the
interaction rule must remain consistent. Discrete selections remain discrete;
do not add artificial holds to sources, tracks, pages or choice lists.

Keep detent state scoped to the target parameter/deck and resynchronize after
touch/external edits, target changes and input loss. Preserve the canonical
encoder response and source timestamps. The owner authorized an instrument
trial on 2026-12-18 for the proposed
zero/default points, with slipmat friction excluded pending review. Use the
shared two-extra-click hold and 0.6-second pause release as trial values; owner
feel acceptance is still required. Document the common behavior in CONTROLS.md
and the contextual guide, verify all editing routes in software, and validate feel on the physical
instrument. Keep implementation and software/protocol checks distinct from
owner acceptance on the physical instrument.

## Stock OS must remain read-only

Never modify the stock OS by remounting its overlay, lower root filesystem or
boot filesystem writable. Do not use `overlayroot-chroot` or an equivalent
method to bypass this rule. Keep application changes and diagnostic artifacts
in writable application/data storage. This restriction also applies while
debugging or testing on the physical instrument.

Use the physical GR-2 for requested instrument testing. Record what was actually tested and distinguish physical measurements, protocol-driven application checks, synthetic fixtures and unverified assumptions.

Software-only rendering or simulated workflow checks are non-authoritative for instrument behavior. They must not establish audio fidelity, latency, timing, motor or scratching realism, physical controls, touch behavior or hardware compatibility. A request to view a software preview does not authorize physical testing. Validate those claims separately on the physical instrument when authorized.

Keep private operational infrastructure details, credentials and personal audio captures out of source, tests, documentation, generated deliverables and reports. Keep operational helpers outside this repository. Synthetic test tones and generated gesture fixtures may be included when they contain no personal recordings.

Preserve independent contact tracking, launcher input ownership and shared Master/Phones control. Keep the current performance decisions: horizontal monitors keep Deck 1 left and Deck 2 right; optional edge layouts place their lanes next to each other with vertical time axes; selectable Deck 1/Deck 2 crossfader laws; Operator previews input sources in LIVE and FILE and only push applies the candidate; FILE Shift+Operator turn selects tracks and the next push cues the press-owned selection; it never applies tempo nudge. Overview is the sole vinyl performance view. WIN/FIL select Deck 1/Deck 2; MIX selects the centered combined view. In that view or Settings, Shift+WIN/Shift+FIL focus Deck 1/Deck 2 while preserving the view/menu and Settings navigation context; outside those contexts Shift+WIN/Shift+FIL selects and resets Deck 1/Deck 2 framing; MAC toggles Settings and Shift+MAC toggles Help. Screen navigation tabs remain removed. Transport and fader status bars have independent visibility toggles; hiding them must not disable physical controls. Do not mask unintended playback defects with optional surface noise or wear effects.

Do not create operational backups of Cutglass data on the device unless the owner explicitly requests a backup. This supersedes earlier automatic pre-test backup requirements. Preserve recordings, preferences and launcher metadata during updates/testing; restore any already isolated owner data when a test finishes. Preferences autosave; Shift+SETTINGS exports audio and must never be used as a preference-save shortcut.

Use the pinned native Debian 12 ARM64 source build and required validation before packaging. Commit completed current-task source changes after appropriate validation; exclude generated binaries, caches, downloads and personal data. Export source from the committed revision with the existing license and build files.


## Complete control reference

CONTROLS.md is the authoritative user reference for every button, physical
fader and encoder function on every page, sub-page, chooser, help overlay and
dialog. Whenever mappings, modifiers, focus/ownership, navigation, touch
controls, global controls or modal overrides change, update CONTROLS.md in the
same task commit. Document normal and Shift actions, Operator turn/push,
fader behavior, controls that remain active or are ignored, entry/exit paths
and scope per deck/global. Cover newly added pages and settings, including
value-edit behavior and confirmation/cancellation. Verify the guide against
the actual session router and input handlers rather than copying an older
summary; distinguish source behavior from physical acceptance. Keep README.md
summaries consistent and link the guide from the consolidated roadmap/handoff.

## Contextual performance control guide

Keep Shift+MAC's illustrated guide in app/control_guide.py accurate for every
performance view and LIVE/FILE context. Changes to menus, navigation, button
functions, encoder assignments, modifiers, focus/deck scope or fader behavior
must update its labels, explanations, live values and navigation actions in
the same commit as the behavior and CONTROLS.md. New controls must be represented.
Use the focused deck palette/accent with readable contrast, including a light
metal surround for SILVER and appropriate light PAPER surfaces. Preserve the
GR-2 panel arrangement and distinct physical shapes for buttons,
encoders and fader. Show printed labels plus useful functional names (WIN / DECK1),
Shift alternatives and the current view/focused deck. Use readable selected-control
explanations. Inspection and modifier preview must not change playback or parameters. Keep
explicit USE THIS BUTTON navigation as a separate action; never activate a
function by merely tapping its drawn control. The drawn Shift may preview
modifiers without sending a real Shift event; holding physical Shift retains
the selected explanation. Deliberate
navigation must reuse the real view/menu handlers. Keep independent contacts,
press-time action/modifier ownership, cancellation and existing held record
release safe. The performance guide must open with LIVE CONTROLS OFF; gate app buttons,
encoders and fader to inspection until explicitly enabled. Shift+MAC and CLOSE
always exit, while shared Master/Phones remain available. Enabling must re-arm
fader pickup; mode changes cancel pending button actions. Preserve safe release
of existing record/rim/pitch contacts without applying ignored motion. Explicit
view/Settings navigation stays separate from control inspection; preview must
not apply parameter/camera resets.
Cover all performance contexts, mapping coverage, text fit and interaction safety
in the existing control-guide checks whenever this UI or its mappings change.

## Task completion records

Whenever a task is completed, update ROADMAP.md before committing it. It is
the single authoritative roadmap and handoff. HANDOFF.md is a compatibility
redirect only; do not maintain a second status narrative there. This supersedes
the earlier requirement to update two separate documents.
Mark affected items explicitly as implemented, validated, partially complete,
blocked or awaiting acceptance, as appropriate. Describe the completed scope,
validation performed and results, known limitations, and precise remaining
work or next step. Distinguish software checks, protocol-driven checks on the
physical instrument, manual physical confirmation and unverified behavior;
implementation alone must not imply full acceptance. Reconcile stale current
status and installed-build claims, retaining historical evidence in VALIDATION.md
or Git with clear dates. Link detailed validation where applicable. Include the
status update in the same task commit, including documentation-only tasks;
do not record tests that were not run.


VERTICAL LEFT/RIGHT monitors use two adjacent 60-pixel lanes on the chosen edge. VERTICAL L/R uses one 60-pixel lane per edge, always Deck 1 left and Deck 2 right. All vertical lanes run between the top menu and the lower status bars. Global lower bars use full screen width below the monitor docks. HORIZONTAL L/R is the original side-by-side layout (saved HORIZONTAL remains valid); HORIZONTAL STACKED places Deck 1 above Deck 2 in centered 496-pixel compact lanes (39/38 pixels, 77 total) and reserves enabled lower-bar space. The motor/status strip is always at the very bottom when visible; the fader strip sits above it, and horizontal monitors above both. Keep layout bounds and touch-through geometry consistent, including the split layout’s 60..964 central control area. Keep top parameter text at the encoder centers; move adjacent record controls and the visual fader track clear of the lanes using matching draw/hit geometry. Do not rescale or recenter the calibrated record to accommodate the dock.


The global crossfade overlay and both monitors are read-only overlays. They never capture touch; touches pass to the actual record geometry underneath. Scope gain, time and opacity use Settings and the utility right bank (Shift+RIGHT4 opacity, RIGHT7 amplitude, RIGHT8 time). Settings uses full-screen grouped label/value cards, without performance top or bottom bars. The owner rejected replacing Settings with virtual encoders. Right-encoder changes show brief semi-transparent, non-interactive label/value popups. Capture input gain is now Settings / INPUT only. Utility RIGHT1 edits selected-deck vinyl playback trim; Shift+RIGHT1 retains source preview. TOP5 edits the same trim, with Shift for fine adjustment.

EQ/PEQ toggles the shared right bank, default DJ EQ with EQ lit. DJ EQ rows are High/Mid/Low/Trim, Deck 1 left and Deck 2 right independent of focused deck; Shift gives fine adjustment on all eight; band controls use the shared zero/default hold when crossing 0 dB (superseding the earlier immediate-next-detent escape). Utility restores the assignments below and their Shift actions. Display the active bank/labels; keep overlays touch-through. EQ positions are per deck, type shared, separate from View Link; smooth both controls and type changes. FX toggles VIEW LINK and is lit when linked. Current utility performance mappings: ENV toggles 33⅓/45 RPM once on release; RIGHT1 is selected-deck vinyl trim and Shift+RIGHT1 previews input source. RIGHT2 selects the shared crossfader curve, discretely with or without Shift. RIGHT3 is PAN X and Shift+RIGHT3 PAN Y; RIGHT4 is actual-size zoom with Shift overlay opacity; RIGHT5 is unassigned in utility; RIGHT6 is SLIP grip with Shift fine adjustment. Record mass remains Settings-only. Keep render and touch camera transforms inverse, preserve independent held contacts on camera edits, and keep camera operations separate from scratch gestures. TOP5 remains vinyl trim.

Zoom is an actual-size percentage: 100% uses calibrated real vinyl dimensions. Keep the sole Overview view; do not reintroduce the retired 1:1 page or its toolbar. Camera Settings offers zoom/pan/size/reset/100%. Shift+Preset opens the full-screen ordered file browser. FILE Shift+Operator turn selects a track and the next push cues its start, whether Shift remains held or has been released; both remain discrete and direction-normalized once. Keep file decoding/publication off rendering, live capture independent, and replacement adoption atomic and delayed until record release. Never infer physical fidelity from workflow checks.

Shift+Operator press confirms a pending FILE track, otherwise switches LIVE/FILE using the press-time Shift state; Utility Shift+RIGHT1 previews analog/USB/other-deck/FILE with timed application. FX controls visual linking; Performance Operator previews sources indefinitely in LIVE and FILE and only push confirms. Selecting FILE opens the browser if needed and retains the last valid capture route. Leaving FILE validates the capture choice first and returns to LIVE; a held mode change is deferred until release. Use the shared two-deck session with one ALSA output owner. Keep capture-reader fanout and independent deck histories/gains, the existing aggregate total-memory budget, pre-crossfader cross-deck taps, and native rejection of reciprocal LIVE dependencies. An actual FILE head may break the audible dependency while both backgrounds capture; every mode/adoption path must reject a return to a reciprocal LIVE graph atomically. See ROADMAP.md for current completion status and remaining acceptance of the selected-deck UI, monitors, mixer and per-deck playlists.

The shared native session and borrowed Python audio interfaces use the selected-deck input router. The performance entry point now uses the shared two-deck session, dual playhead-centered monitors and persistent per-deck state. Prepare display assets before session_start; close file/beat workers before the owning session, and never close borrowed deck handles individually at the native level. Preserve press-time deck ownership and contact ownership across selection changes. Use native atomic route restore for presets; never bypass feedback validation with sequential mutable routing edits.

CAMERA LINK is in CAMERA: INDIVIDUAL or LINKED. FX toggles it. Link only zoom/pan within the active camera family. Keep presets, contact regions, marker style/count and BPM visibility per deck. Combined and single-view cameras remain separate. Monitor layout, gain and window have independent MONITORS link switches, unrelated to FX. Scope style and opacity are global. Encoder-overlay and status-bar visibility remain per deck. Repeated MIX in combined view toggles encoder focus. Shift+REC clears the current mode cue without changing playback. MOD is lit for nonzero pitch. Keep sound, sources, record size and scratch mapping independent. Physical panel calibration and mixer state remain shared. Spatial Overview shows every deck at full opacity, with a deck-colored selected outline and badge. Touch routing uses the exact projected record geometry and independent contact ownership; scratching an inactive record does not change encoder focus. WIN/FIL or its separate badge selects it. Camera/focus changes reanchor captured scene contacts without generating source travel. Never turn a ghost-record contact into a Settings/browser gesture just because that deck retains a hidden modal page.

SOURCE TO LIVE is per deck and defaults OFF. On a changed capture route, ON requests a native jump only after fresh-source reconstruction support exists and the record is released. FILE retains its position while its LIVE bookmark updates. Invalid routes leave pending state unchanged; a new valid route owns/cancels the previous request, and disabling the preference cancels a delayed jump. Bottom readouts always identify the selected deck’s active source when their bars are visible.

## Reverse-engineering tools

Whenever reverse engineering is required, use IDA MCP directly. Never invoke
the REA skill or use REA as an intermediary for IDA. Use IDA MCP for binary
inspection, disassembly, decompilation, cross-references and driver analysis.

## Shared GR-2 hardware reference

Whenever development reveals reusable information about GR-2 internals, add it
to the shared hardware document at
`../grainbrick-gr2/docs/GR2_INTERNALS_REFERENCE.txt`.
If that checkout moves, locate `docs/GR2_INTERNALS_REFERENCE.txt` in the sibling
projects before creating a duplicate. Record the firmware/hardware context,
evidence and validation limits; distinguish analyzed behavior from physical
observations. Keep private operational infrastructure out of that document.

Settings Operator navigation is hierarchical: categories, settings, value edit.
Push enters/activates; Shift+push returns to the parent, closing Settings from
its category level. Touch retains direct editing. The file browser includes
its bottom actions in Operator navigation; push activates and Shift+push goes
to the parent directory (or previous menu from the filesystem root). Preserve
press-time modifiers, deck ownership, independent gestures and unchanged audio
while browsing. Color explicit deck references consistently in every menu.

Combined view always splits the full 1024-pixel screen at x=512, with equal
512-pixel draw/touch viewports even when meter docks are visible. Meter overlays
never move the divider or recenter those halves. Combined zoom/pan uses separate
per-deck framing: FX off edits the focused table; FX on copies absolute camera
values to its peer within the combined family. Single-view cameras stay separate.
Settings Reset restores the focused fit.
File-load confirmation defaults to Yes and freezes the ordered draft paths;
No, input loss and deck changes cancel safely. ASK BEFORE LOAD is app-wide.
Input-source popup cards derive from the same choices as the source selector,
with separate ACTIVE and PREVIEW indicators.

Fade a neighboring deck smoothly as it leaves the
viewport; avoid permanent inactive-deck dimming and abrupt chassis culling.

In the combined view keep MIX lit and light WIN/FIL for focused Deck 1/Deck 2;
keep the other deck button off. Single-deck views light their view button only.
This view/focus group must preserve unrelated LEDs.


New or restored file playlists must adopt at their start with Play off; only
successful adoption changes transport. Failed loading preserves the previous
record and motor state. Policy restaging and track/start seeks preserve transport.
Shift+Play resets FILE to the start without replacing its cue; LIVE retains its
jump-to-live action. Vinyl material follows the saved theme, with distinct per-deck artwork and
actual cached Settings previews.

Theme integration supersedes the older standalone label/material instructions above. Theme selection owns unique per-deck label artwork and coordinated vinyl material; remove label and label-target pickers. Palette selection is app-wide for both decks regardless of View Link, while preserving distinct deck artwork. Keep cached Settings previews representative of both actual records and preserve spindle geometry, rotation/audio linkage and nonvisual state.

Deck chassis surfaces match the unselected Palette card background (panel). Preserve existing theme-specific vinyl colors. ALWAYS BLACK VINYL is an app-wide saved override affecting both vinyl surfaces, independent of VIEW LINK; keep themed label artwork and chassis colors intact. Settings previews must honor the override.

The owner subsequently approved adding all six illustrated concepts (DUB,
BAUHAUS, RISOGRAPH, ORBITAL, INDUSTRIAL, ARCADE) alongside the existing ten.
Preserve the retained originals/NOIR and shared pitch faders. Prepare bounded
chassis/sleeve textures before audio starts; do not generate or load artwork
in playback or add per-frame render passes. Gate physical acceptance on matched
before/after frame timing and zero new output underruns during representative
playback. The expanded shared-material cache budget is 69,244,928 bytes (including SUGAR and 8BIT, eight lighting maps and the marker atlas). Keep
original PNG asset boards and reproducible cache generation in source exports.

Latest owner direction, 2026-12-14: retain all original theme finishes,
colors and distinct label artwork, except the approved refined NOIR studio
charcoal/steel-blue/copper style and black pressings. Apply the light metal
pitch-fader cap, recessed rail and readable ticks to every theme without
changing geometry, hit areas, travel, range or behavior. PAPER II and the
other generalized refinements were rejected; do not restore them. New themes
must have distinct artwork/material languages, be shown as browser concepts,
and await owner confirmation before implementation. This supersedes older
appearance instructions where they conflict.

Latest appearance selection, 2026-12-13: SILVER uses the original Silver
Reference brushed-metal chassis, with the more realistic Silver Heritage
pressing material and paper sleeves. Its light chassis is an intentional
exception to the palette-card background rule; other themes retain that rule.
SILVER is the default for new/invalid preferences; retain valid saved themes.
Keep the fixed red strobe illumination attached to the lamp and rim in world
space while dots and records rotate. Prepare materials and lighting lookup
tables before playback; do not add per-frame texture generation or audio work.
The chassis mesh omits the opaque platter area to limit overdraw. Keep the
camera, record sizes, spindle, inverse touch transforms and existing mappings.
All palettes now share this chassis detail with theme-colored panels and preserved metal caps/red lamp. The chassis pitch fader is touchable, with saved per-deck ±8%/±10% range. Range changes preserve fader position by proportionally rescaling that deck’s pitch, including negative values; zero stays zero. Retain the current deck focus when touching another deck’s fader: the top bar and menu describe the selected deck. The global crossfade overlay remains read-only. Keep pitch capture independent per deck/contact and cancel its application after camera/range changes until a fresh gesture. Scratch marker style has five cached-preview choices; preserve the saved 0–8 marker count and unchanged phase.


Every Settings item, including every newly added setting, must have useful,
context-sensitive popup help. Use a short plain-language explanation of what
changes and why a user would choose it; include the current value, allowed
values/range and factory default where meaningful. Do not invent defaults for
actions such as loading files, choosing a track, calibration or resetting a view.
Mention relevant scope or delayed application briefly. Avoid implementation
jargon, repeated labels and long instructions; keep each explanation within
five short wrapped lines at the readable help font size.

Help must feel calm and optional: open it only when the user explicitly taps
?. Never show help automatically, whether on focus, idle, value edits, revisits,
Settings reopening or deck changes. Once visible, leave it until interaction;
do not time it out. Touching the popup dismisses without editing underneath;
encoder input dismisses and continues normal editing. The same ? button must
toggle an open popup closed, including its release event; the popup header also
has a ? close target. Keep the existing edit
mode when opening help for an already focused parameter.

Keep the popup clearly distinct from menu cards: a contrasting outline on all
four sides, a tinted HELP header and readable text. Current layout is 520×286
with scale-2 main text (14 pixels), plus a scale-1.5 footer. The owner found
the 400×238 / scale-1.5 version still hard to read on the physical display. Center it within the Settings
card/content area, not the full screen; covering other cards is allowed. Keep
category navigation clear and show the current value in the popup itself. The earlier
376×156 / scale-1 version was too small on the physical display.
Use matching draw/hit geometry. Keep help confined to Settings and its choosers,
never performance or the file browser. Include ? in setting-specific choosers
as needed; do not overlay help on calibration or confirmation dialogs. Cover
new settings' help text, choices/defaults and fit, plus no automatic opening,
dismissal and explicit reopening, in the existing Settings help checks.


On accelerated renderers with 4096×2048 texture support, prepare each record's
world artwork and neutral pressing side by side in one atlas before playback.
Use the native UI-only surface batch to retain the original spindle/filtered
edges while skipping opaque interiors and transparent corners. Preserve the
requested texture-storage budget, palette colors, lighting, cameras and touch
inverses. Retain the layered path for software/smaller-texture renderers and
allocation failure; release a failed texture upload before falling back. Do not
move material preparation into playback or add work to audio callbacks.

Tools contains shared display calibration and hardware brightness. Keep the
launcher as the sole brightness writer; use its brightness IPC with actual
readback and per-setting errors. Never invent startup brightness defaults,
export/reconfigure PWM or change lamp on/off patterns to simulate dimming.
Brightness edits are Settings-only and shared independently of View Link.
SCOPE STYLE keeps DETAILED as the default and offers SIMPLE opaque primitives;
global overlay opacity still applies. Preserve peaks from either channel, all
layouts, playhead/source feedback, touch-through and visual-scope persistence.

Latest owner direction, 2026-12-14 (supersedes earlier link rules): FX / CAMERA
LINK copies only zoom and pan in the active single/combined camera family.
Do not link presets, contact region, marker style/count or BPM visibility.
MONITORS has independent LINK LAYOUT / LINK GAIN / LINK WINDOW switches,
default OFF, unrelated to FX. Enabling copies the focused deck's value.
Scope style and overlay opacity are always global; encoder panel and status
bar visibility stay per deck. Each waveform lane uses its own gain/window.

All six theme fidelity ports are authorized. Preserve the ten retained themes.
RISOGRAPH A/B chassis must be distinct; keep full artwork under actual lamp,
fader and buttons. ARCADE must have a coherent complete pixel housing with no
legacy metal corners. The approved artwork remains the fidelity reference.
The extended shared-material cache budget is 69,244,928 bytes (including SUGAR and 8BIT, eight lighting maps and the marker atlas); physical frame
and audio-underrun comparisons remain required. Do not equate protocol-driven
playback checks with owner-operated feel, touch or listening acceptance.

Latest fidelity/persistence direction: every new theme has independent left/right
chassis source artwork at native 453:360 proportions; never stretch square art
or reuse a deck composition for its peer. Match approved buttons, lamp, pitch
rail and moving cap with startup-cached artwork; keep their existing geometry.
All user configuration must persist, including encoder bank. Fader-bar position
must show live physical ADC position after reopening, with saved audio mix as
a separate pickup target. Do not invent a physical position before feed data or
replace saved mix on the first sample. Verify restart and recording preservation.

Latest owner direction (supersedes prior travel/MAC rules): MAC toggles the
contextual guide without Shift; SETTINGS alone toggles Settings. Shift+MAC may
retain the same guide action. All vinyl rotation must follow record-space
angle independently of zoom, size and legacy mode. The former travel choices
are retired. Do not silently change the audio interpolation while its requested
independent review is pending. The owner intends Vinyl settings to be shared;
a broader settings-scope review remains open before migrating unrelated sound
parameters. New theme geometry must follow each approved reference/deck; use
reference pixels and preserve component proportions, with no universal case
stretch. Keep display calibration and inverse touch routing consistent.


The owner authorized a saved global SCRATCH INTERPOLATION A/B selector:
CURRENT retains e52326b motion-profile behavior, PREVIOUS uses its immediate
predecessor while preserving earlier fixes. Latch on the next record grab;
never reshape a held/queued stroke or reset playback to change this choice.
Keep geometry, tracking, pickup, buffering and calibration fixed within the A/B.
Do not call either choice more authentic without owner-operated acceptance.


Latest control-appearance direction: retain the earlier RISOGRAPH paper-button
design. FWD must never read FAD. Normal/pressed typography and border thickness
must remain identical; derive the pressed face from the same artwork, with only
depth/shadow changes. Use the same sampling path for both states. Source art
proposals remain awaiting owner visual acceptance; keep the validated physical
runtime and owner data restored while appearance is being resolved.


Latest travel direction: retain REAL MM, ANGLE and FIXED 100% and their saved
meaning/defaults. Add RECORD ANGLE as an experimental opt-in choice, per deck
like the existing travel selector. Do not remove any mode or migrate defaults
without demonstrated evidence and owner agreement. The new mode uses calibrated
angular travel, a visible spindle/cell hold region and safe reanchoring. Keep
audio interpolation and buffering independent. Software validation does not
establish hardware feel, performance or authenticity.


Dynamic touch feedback is a shared DISPLAY / DYNAMIC MARKER preference, default
ON, independent of all four scratch travel laws and Camera Link. It applies to
each touched deck in single and combined views; hiding it must not change audio,
contacts or grip protection. Name the per-deck VINYL setting SCRATCH TRAVEL; its
old OVERVIEW TRAVEL label did not restrict its scope to one deck/view. SETTINGS
and MAC LEDs indicate Settings and the visible control guide independently.

Same-deck touches form one rigid grip using radius-squared angular contributions,
with independent anchors and no travel on membership changes. Preserve source
frame timing, safe center holds, moving/stationary handoff and independent decks.
Do not multiply the duration or speed by the number of fingers, reset the
interpolation latch on handoff, or infer finger pressure from contact count.


Latest settings direction supersedes older scope rules: separate GLOBAL,
DECK 1 and DECK 2 Settings areas with pure-scope category lists and explicit
card ownership. Display/monitor layout, marker style/count, panel/bars, beat
and warning preferences are global. Waveform gain/window stay per deck with
independent global link switches; layout no longer needs LINK LAYOUT. Keep
all six VINYL setup parameters independent: pickup, tracking, mass, slipmat,
travel and pitch range. COPY VINYL SETUP reviews a frozen source snapshot
and recipient, defaults to Cancel, requires recipient contacts released and
copies only those six choices. Retain every mode/default and shared AUDIO
interpolation A/B. Put VINYL TRIM/CUT in deck MIXER; other global controls
belong in GLOBAL. Persist globals once, retain deck configurations, and back
up legacy preferences before explicit review/migration of conflicting interface
values. Never silently globalize or overwrite distinct deck VINYL setups.


Latest owner control/settings direction (2026-12-14), superseding older mappings above:
Shift+MIX opens/closes the guide, MAC opens/closes the focused deck file browser.
ENV resets focused-deck pitch, Shift+ENV toggles 33/45 using press-time modifiers;
MOD toggles focused-deck zoom compensation and its LED reports the active state.
Defer compensation changes during a held grip and show ACTIVE/NEXT GRAB cards.
Utility RIGHT4 is zoom (Shift fine), RIGHT5 overlay opacity (Shift fine).
Camera maximum is 100%. Global CAMERA has linked/unlinked dynamic shared or
paired deck columns plus an explicit SINGLE/TWO DECKS editor. Enabling link
copies both families; subsequent edits affect the chosen family only. Record
size belongs in deck VINYL, independent of linking. Global FILES contains only
repeat, order and LOAD NOW/QUEUE NEXT (default LOAD NOW). Playlists, playing
tracks, selection cursors and one pending queue remain per deck and persist.
Shift+Operator FILE selection shows five fading rows centered on the candidate;
Preset or five seconds without input cancels safely. Confirming a queue must
preserve held records. Decode/preparation and cache disposal stay off audio and
input threads; native queue adoption is bounded and guarded by source epochs.
Remove redundant source/playlist Settings cards; use the input chooser and MAC.
CURRENT is the sole interpolation policy; retain only reserved native ABI
compatibility fields/ignored requests. MIXER contains vinyl trim/cut; physical
DJ EQ bands/trim persist per deck and CLASSIC/ISOLATOR type globally. All eight
EQ encoders use Shift fine; keep contextual help and CONTROLS.md aligned.


Latest owner direction (2026-12-15), superseding earlier Operator/load rules:
In performance, plain Operator selects FILE tracks and push confirms the
pending track (either Shift state). Plain push with no preview toggles
LIVE/FILE; plain turn in LIVE is inert. Shift+Operator previews inputs in LIVE
and FILE, and Shift+push confirms the input selected at press time. A pending
manual input preview makes plain push inert, preventing an accidental mode
switch after releasing Shift. Shift+push with no preview is inert. Preserve
Settings/browser/dialog navigation, discrete choices, preview cancellation,
press-time modifier/deck/candidate ownership and launcher recovery.
All ordinary file/playlist loads, replacements and restorations preserve the
motor state at actual adoption, including Play/Stop changes during decoding or
held-record deferral. Do not force a running motor off or a stopped one on.
Keep per-deck transport independent. The requested popup-opacity consistency
change remains deferred until its separate task.

Owner-approved finger cue direction (2026-12-15): Record on a held vinyl sets
both the playback cue and a visual cue at the first remaining contact. Preserve
normal cue set without touch, Shift+Record clear, independent contacts/decks and
LIVE/FILE bookmarks. Guide stays Shift+MIX; no new button remapping requested.

Owner direction (2026-12-15): swap Utility/tool right-bank rows 3 and 4.
RIGHT5/RIGHT6 are monitor gain/window; RIGHT7/RIGHT8 are overlay opacity/slipmat,
so slipmat is bottom right. Shift fine adjustment follows each parameter.
Preserve the DJ EQ bank's existing High/Mid/Low/Trim rows and deck columns.

Owner direction (2026-12-15): Shift+Operator opens manual input-source
selection. After releasing Shift, plain Operator turns must keep selecting
inputs for as long as that manual input popup is visible, in LIVE and FILE.
Once it closes, normal FILE track selection / inert LIVE turning resumes.
Shift+push still confirms the press-owned input; plain push remains inert
while a manual input preview is pending. Timed input previews are unchanged.


## New theme quality standard

Whenever the owner requests a new theme, use the imagegen image-creation skill
with high effort for original artwork, composition, material detail and
refinement. Read and follow that skill, use its built-in image-generation tool,
inspect the results and refine them against the theme references. Use the
highest effort/quality setting exposed by that tool; if no explicit setting is
available, require high-quality, carefully detailed output in the prompt and
perform a thorough visual review. Code-only recoloring or procedural decoration
does not substitute for this artwork workflow.

Use RISOGRAPH and ORBITAL as the mandatory references for polish, completeness
and design effort. Inspect both
implementations and their rendered appearance before designing the new theme.
Use the same vinyl record foundation and quality: preserve calibrated record
geometry, grooves, track bands, rim/strobe detail, rotating labels, material
response and lighting/reflections, with coordinated theme-specific pressings.
Give the deck layout, chassis material/artwork, lamp, buttons, pitch control,
typography and both decks the same care and completeness as those references.
Carry the design through the interface, monitors, Settings and previews with
readable contrast and consistent detail. A palette swap or a few decorative
motifs alone do not satisfy a new-theme request. Review the complete result
against RISOGRAPH and ORBITAL, including both decks and supported visual-quality
modes, while preserving control geometry, touch alignment and performance.


## New scratch marker artwork

Whenever the owner requests new scratch markers, use the imagegen
image-creation skill with high effort for original marker artwork and
refinement, following the same tool/quality rules as new themes. Do not
substitute code-only shapes or recoloring for the image-creation workflow.
Develop and inspect the artwork on the actual themed records at representative
sizes, zoom levels and rotation angles. Check contrast and legibility on light,
dark and colored vinyl, including OUTER / INNER / LABEL placement, and preserve
record-space rotation, calibrated geometry and touch-through behavior. Prepare
bounded transparent assets before playback; do not generate or load artwork
per frame. Preserve existing marker styles unless replacement is requested.

## Choice popup entry behavior

Every popup with multiple choices must open on the currently selected item.
The gesture that invokes the popup must not advance, cycle or apply an option;
only the next distinct deliberate press or turn may advance the selection.
Initialize the highlighted item from current application state whenever the
popup opens, rather than a stale cursor, prior cancelled draft or first item.
Keep active/applied and preview states distinguishable, and preserve the
popup's confirmation/cancellation and press-time ownership rules. Apply this
requirement to new and modified multi-choice popups and their input handlers.

## Theme dimensions and implementation reference

Every theme must account for the DJ deck's actual dimensions from the outset.
Use existing themes as the knowledge base for building a theme: inspect their
source artwork, per-deck crops, calibrated world bounds, record/spindle/rim
geometry, controls, lamp, pitch rail/cap, texture preparation and rendering.
Design each deck's source art at its native proportions (453:360 for a new
standard deck composition); preserve approved per-deck component proportions
and uniform scale when mapping source pixels into world coordinates. Fit case,
record, lamp and controls deliberately within those bounds. Never stretch
square artwork into a rectangular deck or distort/crop controls to make art fit.
Validate the complete housing and matching draw/hit geometry on both decks,
including record sizes and single/combined views.

The owner-approved SUGAR redesign (demos/theme-concepts/sugar-v2.png) is also a
reference for quality, material feel and visual finish, alongside RISOGRAPH
and ORBITAL. It is not a requirement for other themes to copy its pink style,
illustrations or subject matter. Each theme must retain its own character.

## FWD/REV pressed artwork

Use the imagegen image-creation skill with high effort whenever creating or
redesigning FWD/REV pressed states. Design a convincing, restrained material
and depth response rather than applying a generic procedural darkening effect.
Inspect normal and pressed artwork together on the actual themed decks at
performance size. Preserve the correct FWD/REV lettering, alignment, legibility,
border and alpha footprint; pressing must not move or deform the control.
Both states must use the same texture/sampling and draw/hit geometry. Prepare
both states before playback and retain the existing shared chassis draw batch.

## Last-used Settings shortcut

SETTINGS + Operator edits the last-used adjustable Settings item, superseding
the theme-only shortcut. Remember the target separately from performance focus,
including its deck/global scope and camera family, and persist it. The invoking
press shows the current value only after a 400 ms hold, avoiding flashes on
quick presses. Turning shows change feedback immediately. Suppress shortcut
popups inside Settings, including while turning. Subsequent turns cycle choices, toggle switches
or edit numeric values. Show the setting name, new value, scope and type in a
popup. Preserve source preview/application rules and menu context. Never repeat
reset, copy, export or calibration actions through this shortcut.

## Deck component clearance

Deck controls and other independent components must never overlap or touch.
Keep visible chassis clearance between the complete platter/strobe rim and
button bezels, including their held-state borders/shadows; separate buttons,
pitch rails/caps, lamps and case edges deliberately. Rework the composition
when clearance is insufficient rather than shrinking calibrated vinyl or
allowing touch regions to cover neighboring controls. Keep source artwork,
world coordinates, rendering and hit geometry aligned on both decks. Check
all record sizes, single/combined views, monitor docks and both button states.
Add geometry regression checks for any discovered collision. Theme-specific
record materials must retain the reference schemes' rotating surface and
lighting paths in both quality modes, preserving their sampling/material
character and the distinct PERFORMANCE/FULL shading capabilities.

## Keep scheme preferences and implementation lessons current

Whenever development or owner feedback reveals a new preference about scheme
aesthetics or implementation (design, materials, layout, rendering, sampling,
geometry, interactions, performance or asset preparation), record the reusable
insight in this file during the same task. Apply it when creating or revising
any subsequent scheme; do not make the owner repeat the same corrections.
Read these accumulated lessons and inspect existing reference implementations
before proposing a design. State which newer direction supersedes conflicting
older guidance rather than retaining contradictory current requirements.

Current lessons: the Settings selector is called SCHEME, retaining existing
saved theme keys. Clear chassis space must separate independent components;
REV must never touch a record or its full strobe rim. Use matching artwork,
draw and touch geometry rather than resizing calibrated vinyl to hide a layout
problem. Each new or reworked scheme must retain moving record detail under its
separate lighting map, with FULL's additional relief response; pixel art keeps
nearest-neighbor sampling and its own material language.
Held FWD/REV should look physically seated in their recesses with restrained
inner-edge occlusion and material-specific highlights. Preserve the released
cap's exact lettering, baseline, border footprint and ink; avoid flat dimming,
muddy overlays, swollen black frames and generic recoloring. Show close-up
released/held comparisons in a browser before implementing an appearance
proposal, covering older schemes too; retain distinct original finishes.
The owner approved the four-scheme held-depth study on 2026-12-16; the ten original
schemes' companion study was subsequently approved in the same session.

Retained-scheme materials are specific: SILVER, CLUB, CLASSIC, EMBER, ARCTIC,
PLUM, SIGNAL, DESERT and PAPER retain their original satin-silver caps; PAPER
does not imply paper-colored caps. NOIR retains graphite caps and cream ink.
Use the approved original-scheme study for their held depth instead of treating
them as ORBITAL or redesigning their released state. The owner approved this
companion study on 2026-12-16.

Animated reference materials require a matched separated pressing and fixed
illumination map for each deck. Register new map slots in the builder, Python
loader, native lighting/relief bounds, fallback compositor and tests together;
keep older lighting ABIs supported. Rotation/detail and fixed illumination
must share the existing surface batch. Check matched before/after physical
frame timing and reported underruns when changing this rendering path.

## Approved UI studies are implementation targets

Whenever a UI element study is presented and the owner agrees to it, implement
the result as close as possible to the approved study: material, silhouette,
proportions, typography, bevels, lighting, depth and surrounding placement.
Do not silently substitute a cheaper approximation such as a flat overlay or
a luminance-only mask when the study shows a complete shaped/recessed control.
Compare the actual rendered result directly against the approved study before
claiming completion. Preserve functional behavior and align draw/hit geometry
with the approved visual proportions. If an earlier implementation constraint
prevents fidelity, revise the implementation rather than lowering visual quality.
The owner rejected the lighting-only held-cap approximation on 2026-12-16;
full material/depth fidelity to the approved studies takes precedence over that
approach and over older instructions to preserve every released-cap pixel.

## Held-button work postponed — 2026-12-16

**Resumed by explicit owner request, 2026-12-16:** the complete eighteen-scheme,
two-deck vinyl-lighting and FWD/REV redesign is now authorized. This supersedes
the postponement below. Preserve the three exact study references unchanged.
Approved studies must be reproduced faithfully in the actual implementation,
including complete cap/recess materials, proportions, stable correct lettering,
depth and surrounding clearance. Rejected mask/atlas attempts are not appearance
starting points. Present new rendered prototypes and matched released/held pairs
before final integration; owner approval of a concept is not acceptance of an
approximate implementation. Give older schemes the same design effort.

One stationary scene light must illuminate both decks with their spatially
different incident directions. PERFORMANCE is a finished material; FULL refines
that same light/material instead of adding unrelated glare. Rotating albedo must
contain no painted directional reflection. Only record-angle-driven surface
detail may move, including reverse/scratch motion; stopped records must stop
surface variation. Black vinyl needs its own neutral albedo, never desaturated
colored glare. Preserve crisp pixel contours/sampling and calibrated vinyl.

The owner postponed the FWD/REV held-state redesign after rejecting its actual
rendered implementation. Keep the existing runtime cap implementation; do not
resume or deploy a held-state redesign without a new owner request. The earlier
concept approvals are reference approvals, not current implementation approval.

The exact visual reference to retain is
`demos/held-controls-preview.html`, with
`demos/theme-concepts/held-controls-v2.png` and
`demos/theme-concepts/held-controls-originals-v2.png`. Preserve these studies
unchanged for the owner's future request. They show the desired released/held
materials, full shaped cap, bevel, shallow recess and controlled shadows.
The lighting-only mask and the later full-cap atlas/rendering attempt were
rejected; neither is an accepted substitute for these studies. On resumption,
compare the actual rendered controls in deck context against this exact page
before claiming fidelity. This postponement supersedes the earlier current
implementation approvals in this file. Continue independent scheme/layout
fixes only; those must not silently change the held-button design.

Reference-lighting terminology must be precise: PERFORMANCE rotates record
texture coordinates beneath precomputed deck-fixed lighting colors; it does
not independently animate the highlight shape/intensity. FULL adds an
angle-dependent relief/shading response. Do not describe cached PERFORMANCE
lighting as a physical real-time reflection simulation. Remove painted glare
from a moving base material before applying its lighting map, rather than
stacking a new highlight over an existing baked one.

## Complete records and coherent paired-deck hardware

For every new or revised scheme, inspect every element in the actual rendered
interface against the existing quality references. Vinyl must look authentic,
complete and fully rendered: a continuous whole disc with its proper edge,
grooves, label, spindle and illumination. Reject broken/missing sectors,
clipping, partial-disc source crops, stretched circles and duplicate baked
record/reflection layers. Check every record size and camera/view configuration.
Distinguish intentional user zoom/viewport clipping from missing or corrupt disc
geometry.

Within a scheme, corresponding hardware must have matching dimensions,
proportions and distances on both decks. Use one shared physical layout for
buttons, control columns, rails/caps, lamps, rims and component clearances;
keep draw geometry and touch targets consistent with it. Separate label art
and decorative illustrations may differ, but must not cause accidental hardware
layout drift. SUGAR's left FWD/REV being closer to the rim than Deck 2 is a
known example of a layout defect, not an intentional artistic difference.
Leave a deliberate visible gap and check paired components side by side.
Aesthetics and functional usability are both required; a coherent interface
is part of completion, not optional final polish. This matching-hardware rule
supersedes earlier allowances for uncoordinated per-deck control proportions.

Evaluate study proportions at actual performance size, including smaller zooms
and the paired view. A visually wide/short cap must not lose its hit target
through the existing minimum projected touch-size checks. Keep usable target
size and neighboring clearance together when fitting a study into the deck;
verify simultaneous contacts and release behavior after a layout change.

Start paired-layout checks with the housing bounds and spindle anchor, not
just the buttons. Equal button world coordinates do not fix unequal platter
to case-edge margins. SUGAR's original left/right source spindle offsets were
different; the right-hand housing/spindle relationship is the reference. Keep
material/label extraction coordinates independent of display-layout anchors,
and use clean case backgrounds when moving a native platter so no baked rim or
record crescent remains behind it. Verify the default paired projection gives
matching case/record scale and equal screen-half-relative spindle positions.

Renderer preparation lessons from the resumed lighting/control review:
- Audit every platter/base atlas tile as well as rotating albedo. A hidden
  painted twelve-inch record can reappear around a smaller pressing. Replace
  that record region with the proper mat while preserving the original metal
  rim, spindle and strobe-light relationship.
- Extract the complete colored cap/recess from an artwork sheet, with transparent
  exterior and an opaque face. A broad gray/luminance flood can eat graphite
  material; a rectangular crop can retain an obvious sheet-colored frame. Check
  both at actual deck size and clear retired oversized backplates before fitting
  a revised assembly. This is asset preparation, never a substitute held mask.
- Keep one registered lettering layout for both full states. Preserve existing
  sublegends and deck colors; generated generic labels must not introduce new
  legends. State selection changes mechanical depth cues, not label position.

## Owner feedback on the renderer candidate — 2026-12-16

The owner has NOT approved the new lighting direction. The candidate often reads
as a CD rather than vinyl; motion on the physical instrument must be reviewed
before deciding. The existing RISOGRAPH vinyl is currently preferred to the
candidate. The retro/pixel pressing lost its aesthetic fit. Preserve each
scheme's and each deck's own pressing character, finish, groove language and
illustrated style; coherent paired illumination must not homogenize the records.
Distinct per-deck surface styles are welcome when they belong to the artwork.
Do not treat permission to preview the candidate on the physical GR-2, or its
installation, as design acceptance. Retain a clear rollback to the preceding
runtime. Show the current candidate first; further visual revisions follow the
owner's device review, rather than silently changing the prototype before it is
seen in motion.

## Approved buttons and retained pressing redesign — 2026-12-16

The owner explicitly approved the new rendered FWD/REV faces and their ordering.
Keep those exact complete assemblies in the current/default build, including
held depth, stable labels and matched per-deck ordering. Approval is specific to
buttons: the uniform/CD-like vinyl redesign is rejected. Restore the preceding
individual pressings while reworking illumination from those original materials.
Use their actual groove artwork, colors and finish, with distinct per-deck style;
do not replace every pressing with one procedural vinyl recipe. Shared light
must respect those materials rather than homogenize them.

A held SETTINGS gesture belongs to the popup once its 400 ms hint threshold is
reached. Releasing it must not open Settings, even without turning Operator.
Only a short click toggles the Settings menu; retain press-time Shift/export,
modal cancellation, held-button ownership and fresh-gesture recovery.

POPUP TIME is a saved global SHORT/MEDIUM/LONG choice with case-specific reading
times. Keep informational feedback brief, errors/details longer and browsing
previews long enough to inspect. Do not change the 400 ms hold threshold or
input-route auto-application/manual-confirmation timing just to change visibility.

## Approved retained-pressing lighting — 2026-12-16

The owner explicitly approved BOTH the second browser lighting study and the
current GR-2 build with new buttons and popup settings. This supersedes the
first uniform/CD-like lighting candidate, which remains rejected. Integrate the
second study faithfully: retain all 36 original pressing identities, their exact
separated albedo/light pixels, crisp pixel sampling and the shared scene emitter.
Keep the original high-resolution metal platter/spindle/strobe rendering rather
than reducing it to preview resolution. PERFORMANCE and FULL use the same fixed
response field; FULL refines its sampling. No clock-driven shimmer or added glare.
This is direction approval; record physical timing, implementation checks and
owner acceptance of the integrated device result separately.

## FULL must justify its cost — 2026-12-16

During the integrated retained-pressing device review, the owner could not see a
PERFORMANCE/FULL difference sufficient to justify FULL. Direction approval does
not close that concern. Do not equate finer mesh sampling alone with a valuable
quality mode. Any further FULL refinement must visibly improve the same vinyl
material/light at actual performance size, with a demonstrable benefit for its
measured cost, without adding unrelated glare or changing scheme identity.
The owner requested the preceding build back on the physical instrument for a
comparison after protocol checks; retain both immutable releases and distinguish
that comparison state from acceptance of the integrated lighting.

## Retain angle-dependent vinyl surface response — 2026-12-16

The owner identifies the missing material cue precisely: unevenness in the vinyl
must catch/refine a stationary reflection differently as it passes through it,
so local highlights appear to move. The second integrated study overcorrected
by retaining only rotating albedo beneath a fixed field; denser FULL sampling
alone removed the preceding angle-dependent relief response and does not satisfy
the desired material. Preserve fixed broad scene lighting, while adding restrained
scheme-specific normal/roughness/surface variation tied to the actual signed
record angle. It must follow reverse/scratching and stop with the record. Avoid
independent periodic shimmer, rotating painted glare or universal relief that
homogenizes the pressings. Show this refinement as a genuine rendered prototype
before integration. First honor the requested preceding-build comparison.

After an application restart, device automation must wait for a fresh status
report from the requested runtime before sending panel/touch events. A retained
status file can still describe the stopped process and satisfy broad predicates;
file presence or an old active-output flag alone is insufficient readiness.

## Vinyl comparison options — 2026-12-16

Keep these owner-assigned names stable:
- **Option 1**: physical comparison runtime
  `6ec4a5230c293c61f0a6ef1f09940fd2946976d1407f2e91bd4b2bac5a1b6a2d`:
  original vinyl response, approved new buttons, Settings hold fix and popup time.
- **Option 2**: newer retained-pressing/shared-light runtime
  `ba1d9a2b545466c1df54bae4ee6a06b33b640f223dace71b7f1eb41c0daaa075`:
  separated albedo/fixed lighting, without angle-dependent unevenness.
- **Option 3**: RISOGRAPH-only preview under `demos/vinyl-lighting-v3`:
  option 2 plus gentle record-fixed compound curvature affecting its same
  single light response. Keep it a preview until the owner decides.

The owner wants occasional unevenness, explicitly restrained: do not overdo it.
Use the clarified slight-curvature approach below rather than isolated pits
or conspicuous whole-disc wobble. Blue/red decks keep distinct profiles; their broad light
stays coherent with one scene emitter. Preserve both preceding options unchanged.
A browser preview request does not authorize installing option 3 or physical
instrument testing. Leave the GR-2 on option 1 during this review.

## Option 3 curvature clarification — 2026-12-16

The owner clarified that unevenness means a slightly curved/bent vinyl pressing,
rather than isolated small surface patches. This supersedes that interpretation
of the preceding option 3 prototype. Use restrained, coherent compound curvature
across the pressing, so its slopes bend the existing single-light reflection as
the material rotates. Each deck AND each theme needs its own curvature profile;
do not reuse one bow with recoloring or phase offsets across all records.
RISOGRAPH's blue and red option 3 preview profiles are distinct bows/curls/twists.
Keep the calibrated spindle, dimensions and contact geometry intact. The visual
response follows signed record angle, reverses naturally and freezes on stop.
Option 3 remains an isolated RISOGRAPH proposal awaiting owner decision.

## Physically plausible, playable vinyl curvature — 2026-12-16

Curvature must describe a physically plausible vinyl record that would remain
realistically playable. This requirement supersedes purely art-directed bend or
normal-response choices when they conflict with physical plausibility. The
allowed range includes entirely flat vinyl through restrained, noticeable gentle
curvature; a different profile for every theme/deck does not require every
pressing to be visibly warped. Avoid extreme bends, sharp folds, implausible
edge lift, exaggerated flexing or deformation that would prevent normal stylus
tracking. Preserve a credible seated spindle and platter/support relationship.

Derive surface normals and reflected-light changes consistently from the same
plausible surface shape, with meaningful physical scale. Do not invent a stronger
bend through unrelated shading or amplify slopes beyond what that shape could
produce just to make the effect conspicuous. Keep the one stationary scene light:
noticeable reflection changes should arise naturally as the curved material
rotates through it, with distinct restrained profiles per theme/deck. Reverse
and scratching must follow the actual angle; a stopped record must have a stable
reflection. An entirely flat pressing must not receive artificial bend motion.

Review physical plausibility and realistic playability separately from visual
appeal. Existing option 3 is an exploratory normal-response preview, not proof
that its effective height coefficients or reflection gain meet this requirement.
Validate/refine that relationship before treating a curvature design as ready
for integration. Leave option 1 running while the owner reviews proposals.


Option 3's next preview revision applies explicit millimetre-scale height bounds
and a flat seated centre, deriving normals from that same surface. It replaces
the earlier arbitrary reflection gain with a normalized GGX/Smith response under
the existing single stationary emitter. Include an entirely flat reference that
matches option 2 exactly. Record measured geometric bounds separately from
unverified cartridge/stylus playability; a bounded visual model is not physical
tracking certification. Preserve each material's appearance without exaggerating
normal slopes to force a stronger visible effect.


## Researched all-theme lift distribution — 2026-12-16

The owner requests web-researched lift limits and several lift levels distributed
across every theme/deck. Research found no dependable population measurement of
common lift. WhiteBridge classifies 0.1–1 mm as mild warp; Pirates Press allows
up to 2 mm manufacturing warpage, while Kuroneko gives a stricter 0.5 mm ordinary
format flatness condition. These are different classifications/tolerances, not
one common value or guarantees of cartridge playability. The all-theme option 3
preview uses the mild category's maximum, 1 mm, with lower values down to flat.
Sources, context and measurement limits are preserved in
`demos/vinyl-lighting-v4/RESEARCH.md`.

Keep the explicit 36-pressing assignment in `profiles.json` stable during owner
review. Each nonflat profile varies actual shape balance/radial progression as
well as principal direction. Flat examples are intentional. The numeric value
is peak lift above a seated flat reference at 12-inch size; smaller sizes scale
down. This distribution is a visual design choice, not a measured frequency
of warps in real records. Continue deriving normals from physical height and
using the same single stationary scene light. The all-theme viewer is an
extension of option 3, not a new option 4. Do not install it or claim physical
performance/playability acceptance from this software preview request.

## Owner-requested option 3 device review — 2026-12-16

The owner now explicitly requests option 3 on the physical GR-2. This supersedes
the preceding browser-only restriction for this review. Keep options 1 and 2 as
immutable comparison releases, preserve preferences/recordings, and package the
exact reviewed all-theme curvature pipeline without silently changing its look.
The owner finds the current response generally much too subtle. They also
emphasize that the bend angle/location must differ per actual pressing, with
shapes and reflected light informed by real vinyl references rather than a
repeated generic warp. Use the high-effort image-creation workflow for further
material/curvature studies, then compare actual rendering against those studies;
an illustrative board is not evidence that the instrument renderer matches it.
Do not treat this device-preview request as final appearance acceptance.

## Preserve preview and label quality — 2026-12-16

The owner reports SILVER and CLUB labels becoming unreadable in the latest
preview and explicitly rejects image-quality degradation for any scheme.
Never lower spatial detail, frame sampling, chroma quality, typography or
material fidelity as a silent preview/performance shortcut. Compare at the same
angle, camera and actual pixel size; inspect lossless native frames separately
from browser scaling/video. Native label interiors in matched option 1/3 frames
for SILVER, CLUB, CLASSIC, PAPER and NOIR are byte-identical; that isolates this
reported regression to the presentation path, not permission to redesign labels.
Use lossless native-frame playback with one shared angle timeline for review,
preserve original pixels via native-width inspection, and retain readable labels
in the actual instrument. Native and illustrative images must remain distinct.

## Reflection-contour feedback and assembly alignment — 2026-12-16

The owner still cannot see raised vinyl areas passing through the reflection.
A brightness difference alone does not satisfy this request. Review actual
moving native frames and the resulting contour deflection; do not infer visual
success from a nonzero normal or channel-difference statistic. Preserve mild,
playable-looking lift and an entirely flat seated centre. Further option 3
studies must stay separate from the installed candidate until owner review.
The revised study uses distinct localized edge-lift distributions and redirects
the retained empirical reflection field with the physical half vector. This is
a material-response approximation, not measured PVC reflectance or a mechanical
record/stylus simulation. Never imply physical tracking certification.

The reported BAUHAUS rule/blue-boundary and ARCADE/8BIT lamp errors concern the
physical instrument, not just the browser. Inspect all 36 assemblies. Register
strobe/rim illumination to each source skin's actual lamp aperture, keep that
illumination fixed in world coordinates while strobes rotate, and remove the
legacy baked lamp before applying its registered replacement. Avoid red-channel
clipping that turns the centre pale and creates false displaced bright shoulders.
When repairing chassis artwork around approved caps, preserve their opaque
faces and lettering exactly; recompose only their matching chassis surround.

## Prerendered ray tracing and stronger curvature — 2026-12-16

The owner still cannot identify an improvement in the normal-field prototype
and explicitly asks for more pronounced curvature and ray tracing, clarifying
that rendering should be prerendered, not real time. Use a genuine offline
ray/path tracer for this experiment, with geometric surface displacement and
geometry-derived normals, not another 2D highlight deformation called ray tracing.
The isolated RISOGRAPH study compares flat, 1 mm / 0.5 mm and stronger 2 mm /
1 mm peak lifts under one fixed area emitter at the shared world position. This
explicit request supersedes the earlier 1 mm ceiling only for the labelled
exploration; it does not waive the playable-looking requirement or establish
cartridge tracking certification. Keep actual normals consistent with the
height; never amplify them separately. Concentrate gentle edge lift where it
can bend a reflection, retain a flat supported centre, and keep each pressing's
shape/axis distinct. The 2 mm tolerance source is not proof of common lift or
universal playability.

Prerender asset preparation stays entirely outside playback. Preserve original
sharp label, control and chassis pixels; clearly identify the hybrid boundary
when only vinyl is ray traced. Compare ray-traced amplitude variants with
identical material, light, exposure and camera. A native artistic reference is
not a physically calibrated exposure match. Verify primary camera ray signs
and registered world/pixel scale before compositing. Keep stored animation on
one exact angle timeline, deterministic on stop and reversible by angle.
Present actual moving renders before claiming visible success; owner acceptance
and any instrument implementation remain separate. Do not deploy this study
or infer physical performance from its browser.

## Owner paused the vinyl redesign — 2026-12-16

The owner reports no useful visual progress, rejects the ray-traced appearance,
and explicitly asks to keep what is currently on the GR-2. Stop the offline bake
and further visual redesign. Do not resume ray tracing, deploy any browser
curvature study, or change the retained physical build without a new request.
Keep the installed approved buttons and current assembly fixes. The retained
runtime is 58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53.
Keeping that build is a pause/comparison decision, not final visual acceptance
of its vinyl or permission to restart the rejected experiments. Archive source
and record partial checks accurately; incomplete bakes are not validated designs.

## Committed retained GR-2 baseline — 2026-12-16

The owner explicitly requests committing what is currently on the GR-2. Keep
annotated tag gr2-retained-2026-12-16 at runtime source commit
5f46b64093febbd92158b31b0fd2e9ea8db0448a, corresponding to installed release
58a2ed35a6285adcf4382e3506ce78b047ee927baf5887cfb9bd1caabfb08b53.
The retained variant requires build.sh --curvature-review. Runtime/build/test
sources match that commit; later rejected browser/ray-tracing experiments are
not part of the installed renderer. Do not silently substitute the default
non-curvature variant, restart experiments or treat retention as final vinyl
appearance acceptance. Preserve the tag and installed release for comparison.

## USB headphone cue controls — 2026-12-17

The owner requested independent USB-A headphone cueing. Utility RIGHT1 now
selects the global MAIN / DECK 1 / DECK 2 cue source, superseding its duplicate
vinyl-trim assignment above. TOP5 retains selected-deck vinyl trim and Shift
fine adjustment. Shift+RIGHT1 retains recording-input source preview. DJ EQ
bank assignments stay unchanged. Global AUDIO owns USB PHONES OUTPUT and
PHONES SOURCE. Phones controls the selected USB cue level using launcher-owned
readings; main retains its Master path and onboard headphones follow main.
Keep missing-device routing explicit and prevent USB failure from blocking
main/capture. The owner authorizes autonomous implementation and physical
performance testing for this task; do not ask for routine debugging observations.


## Small-label vinyl and independent highlights — 2026-12-17

The owner prefers authentic black vinyl with a small label around one-third of
the disc diameter, like SILVER. For the dedicated screensaver, retain only the
first three generated records: cream/vintage, silver/minimal and ivory/navy.
The two lower designs were rejected as corrupt. Pick among the selected three
per activation, independently of performance deck schemes; keep the faster
66 / 42 px/s bounce. Specular highlights must not rotate with label/albedo.
Use separated neutral record art and a mostly stationary light frame with only
subtle slow drift. This preference also informs the explicitly requested TECHNO
scheme; preserve the complete record, geometry and independent illumination.


## Physical-device temporary files — 2026-12-17

Keep every future physical-device staging file, diagnostic and screenshot under
one dedicated writable work root: `/media/internal/apps/cutglass-gr2/data/work`.
Use a named task subdirectory and separate `staging`, `captures` and `diagnostics`
subfolders. Application-generated diagnostics/captures use `work/runtime/`.
Remove completed task files after validation. Do not scatter files under
`/media/internal` or `/tmp`, and do not create operational user-data backups.
Installed releases, preferences and deliberately saved recordings are user data,
not temporary files. Preserve them during cleanup and restore uniquely saved
recordings found isolated in older operational backup folders before removing
those folders. This supersedes older ad hoc staging/screenshot paths.

## TECHNO complete-record exception — 2026-12-17

For the explicitly requested TECHNO scheme, reuse the entire first and third
screensaver records, including labels and grooves, with their separate slowly
drifting reflection. Preserve their calibrated circular dimensions. Both
PERFORMANCE and FULL retain the same complete 512-pixel photographic art and
lighting; do not silently substitute the older retained-material curvature
shader. The original eighteen schemes keep their approved rendering and slots.
