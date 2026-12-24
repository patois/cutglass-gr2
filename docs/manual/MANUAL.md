# Cutglass user manual

Source-verified edition, 20 December 2026. This manual describes the current
application source, including the hybrid automatic-BPM candidate. That candidate
still awaits final installation verification. The PDF build record identifies
the exact matching application revision and source hashes. Screens below are
drawn by the real UI with synthetic idle state; they are not instrument captures.
The physical walkthrough, recommended-profile feel and broader listening/latency
acceptance remain pending. Detailed historical checks are in VALIDATION.md.

## First five minutes

Start with a supported audio file for a repeatable first session. LIVE input
is available too; it needs a working, continuously advancing source.

1. Open Cutglass from the launcher. Begin with a comfortable Master level.
   Press WIN to focus Deck 1. Deck focus determines transport and top encoders;
   the crossfader and two-column DJ EQ remain shared.
2. Press MAC to open FILES. Turn Operator to a folder and push to enter.
   Turn to an audio file and push to select it. Press Preset to LOAD; answer
   YES to the replacement confirmation. A successful new load starts at the
   beginning with Play off. Failed loading keeps the previous record.
3. Press Play to start Deck 1's motor. Move the physical crossfader toward
   Deck 1. Its readout shows which deck gains are open; cross the saved pickup
   position if the fader has not taken control. Raise Master gradually.
4. Touch the visible vinyl away from the spindle. Keep contact and move around
   its center to scratch. Release to let it move with the modeled platter.
   The metal rim controls the platter separately. Start with one finger;
   additional contacts remain independently owned until each releases.
5. Press Record to mark a cue. Move elsewhere, then press Preset to recall
   that cue. Cue recall cancels that deck's current record/rim gestures;
   lift cancelled fingers before starting another scratch.
6. Press FIL and repeat the load for Deck 2. Press MIX to see both decks.
   Move the crossfader between them. Hold MIX and press WIN or FIL to focus
   Deck 1 or 2 while keeping both visible. MIX alone keeps focus.
7. Press Menu for Settings. Operator turns select; push enters; Shift+push
   returns one level. Press Shift+MIX for the illustrated guide in performance.
   It starts with LIVE CONTROLS OFF, so inspecting controls does not edit sound.

To start with LIVE instead: hold Shift and push Operator, release Shift, turn
to analog or USB and push to confirm. A preview is not the active source until
confirmed. Start the source, press Play and use Shift+Play to jump to fresh
LIVE history without changing motor state. Capture continues while scratching
or with the motor stopped; playback otherwise resumes from the scratched point.

Independent headphone cueing requires a USB-host audio output selected under
GLOBAL / AUDIO / USB PHONES OUTPUT. Onboard headphones follow main. USB phones
and main are not sample-synchronized and may sound delayed together. LIVE USB
input reliability still has an unresolved freeze history; use FILE for a
repeatable starting exercise. These limits matter before relying on cueing
for a performance.

## Find your way around

WIN shows Deck 1, FIL shows Deck 2, MIX shows both. The selected deck's badge
and outline identify encoder focus. Touching the other record does not change
focus: a scratch stays with the deck on which it began. Cameras for single
and combined views are saved separately. A smaller view does not change the
record's physical size setting.

The top five encoders follow the screen: PITCH, BEND, STARTUP, BRAKE, VINYL
TRIM. Hold Shift for fine continuous edits. Turn BEND clockwise to catch up or counterclockwise to slow down.
Each turn nudges the motor for 160 ms before it returns to your set pitch.
A slow click requests 2% or 1% with Shift.
ENV resets pitch; Shift+ENV toggles RPM. MOD toggles zoom-independent travel,
deferring a held-grip change until release. FX links camera zoom/pan, not sound.
EQ switches the right bank between DJ EQ and utility. MAC opens FILES;
Shift+MAC cycles PLAYBACK POLICY. Hold Menu and press WIN or FIL for Deck 1 or 2 settings. Menu opens Settings; Shift+Menu exports audio.
Preferences autosave; exporting is not a settings-save command.

![Source-rendered illustrated panel guide. Top buttons and five encoders are separate groups; the right bank has four paired rows.](assets/panel.png)

Read the drawing from top to bottom. The upper right LIVE CONTROLS switch
is an inspection gate; leave it off while learning. Tap a drawn control to
read its normal/Shift explanation. The separate USE THIS BUTTON action handles
explicit navigation. CLOSE or Shift+MIX exits. Phones and Master remain shared
listening controls. The complete reference at the end covers every modifier,
dialog and context; use it for details beyond this walkthrough.

## Load, order and cue files

Open FILES with MAC or Shift+Preset. Browsing stays within /media and mounted
drives below it. A folder opens with Operator push; a file push toggles its
pending selection. Record also toggles a highlighted file in the browser.
Select files in the order you want them appended; SELECT ALL uses displayed
order. CLEAR SELECTION clears only the pending draft, not the current playlist.

LOAD or Preset replaces the target playlist. Shift+LOAD, Shift+Preset, or
Shift+Operator push while LOAD is focused appends instead. ASK BEFORE LOAD
defaults ON and shows the frozen replacement/append selection. Check the target
deck and answer YES or NO. MAC closes the browser; CLOSE discards the draft.
Changing deck or losing input cancels a held confirmation safely.

Hold MAC and press WIN or FIL to change the browser target while keeping its folder,
cursor and pending selection. Plain WIN/FIL/MIX returns to performance.
The next LOAD/APPEND affects the displayed target only. FILES and BOOKMARKS
are separate browser views. ADD BOOKMARK saves the current folder; deleting
a bookmark always asks first and removes only its shortcut, never music files.
Unavailable folders can remain bookmarked for reconnection.

In performance FILE mode, plain Operator turn previews tracks without seeking.
Push applies LOAD NOW or QUEUE NEXT as selected under GLOBAL / FILES / TRACK
SELECT ACTION. Preset or the browsing timeout cancels a draft. If an input
chooser is visible, Operator edits that chooser instead. Shift+Operator opens
input selection; release Shift and turn, then push to confirm. Waiting never
confirms an Operator-owned input preview.

![Source-rendered Global Files settings. One PLAYBACK POLICY card covers order and repeat; the second card controls track confirmation behavior.](assets/files.png)

GLOBAL / FILES owns PLAYBACK POLICY and TRACK SELECT ACTION. Choose
forward/reverse/random order with play once, repeat current track or repeat
playlist: nine combinations in one card. Shift+MAC cycles the same list.
Changing repeat within RANDOM preserves its permutation. Each deck keeps its
own files, positions and queue. Policy changes preserve transport and wait
for held-record release. Shift+Play returns FILE to the virtual-record start
without replacing its cue.

Read the thin bar above each FILE waveform to see how far through the
track you are. The square moves with the record. A tick marks a cue in
this track. The larger clock shows elapsed playlist or loop time.

## Use LIVE history and sources

Each deck records its selected analog, USB or other-deck input into bounded
RAM history. Capture and playback heads are independent. Scratching does not
stop capture. Older material is eventually overwritten; reaching unavailable
history fades at the boundary. Export a wanted passage deliberately rather
than assuming RAM history survives closing the application.

Use Shift+Operator to choose inputs with explicit confirmation. The INPUT SOURCE
Settings card uses timed application unless Operator takes ownership. Utility
Shift+RIGHT1 is unassigned and changes neither recording input nor headphone cue. ACTIVE and PREVIEW identify the sounding and
proposed sources. An invalid feedback route leaves the previous route intact.
Both LIVE decks cannot audibly record each other. An actual FILE head can break
that dependency; returning it to LIVE is rejected until the routes are valid.

DECK 1/2 / INPUT / INPUT GAIN affects newly captured material, not existing
history or FILE. VINYL TRIM changes playback level. SOURCE TO LIVE defaults OFF:
input changes append capture while keeping playback position. ON requests a
jump to new-source history once enough fresh data exists and any held record
is released. FILE keeps its position while its LIVE bookmark updates.

LIVE EDGE PROTECTION defaults ON. Near the recording front it limits actual
free-running speed to the advancing input clock while retaining your requested
pitch/RPM. LIVE LIMIT shows REQ/ACT. Pull back into history to use faster
playback. Protection does not invent missing input packets or repair a frozen
receiver. Held scratches, stopped motors and FILE retain their own behavior.

## Mix and listen independently

![Source-rendered GLOBAL AUDIO settings. The selected AUDIO BUFFER card is upper left; USB destination, source and buffer are the lower three cards.](assets/audio.png)

MIXER contains VINYL TRIM before EQ and DJ TRIM after EQ. The DJ EQ bank's
bottom row edits the same DJ TRIM. VINYL CUT has been removed: an old saved
cut value is multiplied into VINYL TRIM during restoration, preserving the
previous playback gain. A saved mute becomes a visible 0% VINYL TRIM; raising
that control can open it again. Capture gain stays in INPUT and affects only
newly captured material.

![Source-rendered Mixer settings. Vinyl trim is the playback control; DJ trim follows EQ and is also on the right-bank bottom row.](assets/mixer.png)

The physical fader crossfades Deck 1 on the left to Deck 2 on the right. Pickup
prevents the physical position overwriting a saved value until it catches it.
Touch/external edits re-arm pickup. Four global curves are available: BLEND,
SHARP, EQUAL POWER, LINEAR. CUT LAG affects SHARP's endpoint silent zones and
is a nominal setting, not a measured physical cut-in calibration.

With EQ lit, the right bank forms four rows, Deck 1 left and Deck 2 right:
HIGH, MID, LOW, TRIM. Shift gives fine adjustment. Zero is flat for the bands;
unity is neutral trim. CLASSIC uses shelves and a bell; ISOLATOR gives full
band kill. Changing EQ TYPE is global; knob values remain per deck.

With EQ off, utility RIGHT1 selects PHONES SOURCE; RIGHT2 changes crossfader
curve. RIGHT3 pans horizontally, or vertically with Shift. RIGHT4 zooms, Shift
fine. RIGHT5/RIGHT6 set display-only scope gain/window. RIGHT7 sets overlay
opacity; RIGHT8 sets modeled slipmat grip. Shift gives fine adjustment on
RIGHT5–RIGHT8. Shift+RIGHT1 is unassigned; Shift+Operator selects recording input.

Select a detected USB-host output under GLOBAL / AUDIO / USB PHONES OUTPUT.
PHONES SOURCE selects MAIN, DECK 1 or DECK 2. Deck cue is post-EQ/trim and
pre-crossfader/Master, so you can hear it with its main fader side closed.
Phones sets cue level through the launcher; Master controls main. A disconnected
saved device stays visible rather than silently switching elsewhere.

USB PHONES BUFFER FAST requests lower buffering; ROBUST adds buffering for
difficult devices. The outputs use independent clocks, so cue may lag main;
do not treat a software buffering estimate as measured analog latency. Cue
output and LIVE USB capture are separate paths: working cue does not prove
capture is advancing. See USB_HEADPHONE_CUE.md for detailed limitations.

## Recommended starting point

Use the Starting point profile as a reproducible diagnostic and learning
baseline. It retains the existing clean/default response rather than introducing
new compensation. This is a provisional recommendation; owner sound/feel,
complete physical latency and reference comparison have not been accepted.
An update does not apply the profile or replace your saved preferences.

| Setting | Starting point and reason |
| --- | --- |
| PICKUP | DIGITAL: assess source/playback without pickup coloration. Compare PHONO, PHONO II and experimental PHONO III with matched source and levels. III adds damping and soft overload. |
| TOUCH TRACK / HAND FOLLOW | STABILIZED / CURRENT: retain the existing default path. DIRECT and OBSERVER remain comparison choices; change one at a time. |
| SCRATCH RESPONSE | STANDARD: calibrated angular travel; SPINDLE GUARD adds center-crossing protection. The old pixel-angle mode has been removed. |
| ZOOM-INDEPENDENT TRAVEL / RADIUS LOCK | ON / OFF: retain the default calibrated travel; do not combine radius/zoom experiments during the first comparison. |
| RECORD SIZE / MASS / SLIPMAT | 12 inches / 140 g / 0.160: explicit model baseline, not a measured reference-turntable identification. |
| SPEED / PITCH / STARTUP / BRAKE | 33⅓ RPM / 0% / 0.70 s / 0.30 s: repeatable nominal transport. |
| VINYL TRIM / DJ TRIM / INPUT GAIN | 80% / 100% / 1X: known playback, post-EQ and capture settings; check actual source peaks. |
| DJ EQ / DJ TRIM | Flat / unity, CLASSIC type: no intentional EQ boost. |
| AUDIO BUFFER / SCRATCH PREDICTION / HF ENERGY LIMITER | 6 ms requested / OFF / OFF: preserve the existing request and clean comparison. Requested buffering is not physical latency. Try 12/20 ms only as a recorded comparison if underruns occur, then reopen. |
| LIVE EDGE PROTECTION / SOURCE TO LIVE | ON / OFF: prevent free-running boundary catch-up while retaining deliberate playback position. |
| X-FADER CURVE / CUT LAG | BLEND / 1 nominal mm: begin with mixing; select SHARP deliberately for cut practice. |
| Files / display | LOAD NOW, FORWARD (play once), ASK BEFORE LOAD ON; PERFORMANCE quality and SCRATCH GUIDE ON. Keep useful feedback visible. |

Set these in GLOBAL / AUDIO, GLOBAL / FILES and each deck's INPUT, VINYL and
MIXER cards. Advanced settings are grouped below. STARTUP/BRAKE and PITCH/SPEED also have direct top encoders.
Changing record size changes the modeled geometry; do this between gestures.
Do not use RESET ALL SETTINGS merely to change a sound profile: it also resets
calibration, views, routing and brightness. It asks for confirmation, default NO.

For maintainers, tools/performance-profile.py can compare offline schema 4
preferences and write a separate candidate file. It never writes to the input
or talks to a running app. See PROFILE.md for exact commands, preserved fields
and the full diagnostic comparison procedure. It intentionally retains source
routes, playlists, bookmarks, cue-output choice, camera and calibration.

## Adjust response without losing your reference

![Source-rendered Deck 1 VINYL settings. The header names the editing scope; each card's question mark opens specific help.](assets/vinyl.png)

VINYL keeps PICKUP, SCRATCH RESPONSE, ZOOM-INDEPENDENT TRAVEL, PITCH RANGE,
RECORD SIZE and COPY VINYL SETUP. Its narrow ADVANCED VINYL bar opens TOUCH
TRACK, HAND FOLLOW, RADIUS LOCK, RECORD MASS and SLIPMAT for the selected deck.
GLOBAL / AUDIO / ADVANCED AUDIO contains shared SCRATCH PREDICTION and HF ENERGY
LIMITER. Defaults work without opening either Advanced page. Select the bar and
push Operator, or tap OPEN; use the BACK bar or Shift+push to return. From value
editing, Shift+push first returns to the card list, then to the parent.

![Source-rendered Advanced Vinyl settings. Tracking and hand-follow are the upper pair; radius lock and the mechanical model stay scoped to the named deck.](assets/vinyl-advanced.png)

The header chooses GLOBAL, DECK 1 or DECK 2. In Categories, turn Operator and
push to enter. In Items, turn to a card and push to edit. Turn in Value editing
to change it; Shift halves continuous travel and disables acceleration. Push
returns to Items; Shift+push backs out. Touch directly selects/drags a card.
Preferences autosave. Audio-buffer requests take effect after reopening.
The ? explains the selected parameter, its range and default.

STANDARD uses calibrated angle with the normal center dead zone. SPINDLE GUARD
adds touch-cell-aware center protection/reanchoring. LEGACY ANGLE is removed;
old pixel-angle preferences migrate to calibrated STANDARD while retaining their
zoom-compensation choice. With unequal X/Y calibration, travel can change from
that retired mode. With ZOOM-INDEPENDENT TRAVEL ON, the same calibrated
screen arc at the same relative radius retains audio travel across zoom. OFF
follows the displayed record: one full circle away from center is one revolution.
ADVANCED VINYL / RADIUS LOCK keeps the first contact's sensitivity for that grip. Purely radial
movement adds no rotation. These are geometric laws, not sensor-accuracy claims.

Shorter tangential strokes near the center rotate farther. Avoid the spindle
when learning. Captured motion can continue beyond the rim or across the center
divider while staying owned by the original deck. Releasing one finger does not
release others. Response changes cancel affected captures; compensation/hand
follow changes that show NEXT GRAB wait for the next grip.

COPY VINYL SETUP reviews the source and destination values before applying to
the other deck. It copies setup, not its audio, playlist, transport or cue.
Read the comparison before confirming and wait until the recipient is unheld.
The complete reference lists every copied field and cancellation route.

Compare using the same build, source passage, gains, camera/radius and gesture
sequence: slow strokes, reversals, stop-before-lift, moving releases, then two
decks. Change one parameter and log the audible result. Keep protocol counters
and listening notes separate. No helper can replace the missing physical
latency/reference comparison or declare a preferred hand feel on your behalf.

## Tempo, display and saved work

Source BPM describes the music before playback pitch/RPM scaling. Automatic
detectors can choose half/double time or remain unknown; a confident-looking
number does not guarantee the intended musical beat. FILE scans the track off
the audio path. LIVE needs sustained fresh evidence and can take tens of seconds
to lock or change. No beat-grid synchronization is added by the BPM display.

Tap the large BPM field to open Tap Tempo. Tap a steady pulse, then choose
USE TAPPED BPM for this deck. USE AUTO restores automatic detection. A new
track/input clears the manual override. Tapping does not change playback pitch.
Do not use a guessed tempo as evidence that capture is healthy: check advancing
audio and meters as well.

GLOBAL / CAMERA offers separate SINGLE and TWO DECKS framing, zoom, pan,
RESET VIEW and ACTUAL SIZE. Actual size uses display calibration. FX links
cameras only. GLOBAL / MONITORS chooses horizontal, stacked, vertical or OFF;
scope gain/window links are independent. Monitors use solid mono envelopes that retain peaks from either channel; the former SCOPE STYLE selector is retired. Monitor/fader overlays do not capture
touch: a finger can reach the record underneath. Hiding bars leaves controls
working. PERFORMANCE uses fewer curved shading samples on complete circular vinyl
with sharp separate labels and calibrated touch geometry. FULL retains curved
shading at a higher rendering cost. TECHNO keeps its complete photographic record
and its separate slow reflection in both modes. Audio processing is unchanged.

Every scheme uses the same small NOIR-sized paper label, with its own artwork.
Label-positioned markers and Settings previews follow that size.

GLOBAL / DISPLAY selects scheme, black-vinyl override, feedback and SCREEN
SAVER. Saver time/type/DIM LEDS are independent saved choices. The first waking
gesture is consumed. DISPLAY CALIBRATION and brightness are in GLOBAL / TOOLS.
GLOBAL / ABOUT shows the release, build number, author, license and project home.
Use calibration only with a physical measurement; copying a visual screenshot
cannot establish panel dimensions or touch alignment.

Shift+Menu exports up to the latest 30 seconds of the focused deck's captured
history to capture-deck1.wav or capture-deck2.wav in app data. These are fixed
names: move wanted exports elsewhere before exporting again to that deck.
Preferences, per-deck playlists and shared bookmarks autosave; RAM history is
not a saved recording. Close/reopen through the launcher for buffer changes.
Installation preserves app data and custom launcher settings; build/installation
instructions are maintained separately in BUILDING.md.

## Troubleshooting

| Symptom | Check and next action |
| --- | --- |
| No main sound | Confirm a loaded/advancing source, Play on, open crossfader side, nonzero vinyl trim/DJ trim and Master. Flat EQ avoids accidental kills. Check the source actually contains audio. |
| No USB cue | Choose the connected USB PHONES OUTPUT, PHONES SOURCE and Phones level. Re-select the correct connection after changing ports. A missing saved endpoint does not redirect automatically. Onboard phones follow main. |
| Echo between main and USB phones | They have separate clocks/buffers. Try FAST and listen to one copy at a time. No sample-alignment guarantee is provided. |
| LIVE fades periodically | Check LIVE EDGE PROTECTION and REQ/ACT. Pull back into captured history or use Shift+Play for the fresh edge. Protection cannot repair missing input. |
| LIVE USB stops advancing | Check the external source and connection. Preserve wanted audio/settings, then close/reopen the app or reselect a valid source. Receiver reliability remains unresolved; do not assume working cue proves healthy capture. |
| Scratch response changed | Check selected deck, profile values, record size, camera zoom, MOD compensation, radius lock and held NEXT GRAB state. Compare from the same passage before changing more options. |
| Cue recall leaves a finger inactive | Valid recall deliberately cancels that deck's held gestures. Lift the cancelled finger before a fresh grab. |
| Fader does not immediately move the mix | Pickup waits for the physical position to cross the current saved target. Move gently through it. |
| Operator selects inputs instead of files | An input chooser owns Operator until confirmed/cancelled. Confirm the intended source or cancel/leave the chooser before selecting tracks. |
| Wrong half/double BPM | Use Tap Tempo for a manual override; retain AUTO for comparison. Broad metrical correctness remains incomplete. |
| Clicks/dropouts or slow loading | Reproduce in DIGITAL with the baseline, note source/load/gesture and counters. Compare a larger buffer after reopening. Do not mask defects with coloration, limiting or optional noise. |
| Unexpected menu action | Check the current modal view and Shift ownership. Shift+push backs out hierarchically. Use the complete context reference rather than performance shortcuts inside a confirmation. |

For a reproducible issue report, record application/build identity, changed
settings, source type, a short gesture sequence and whether it is audible,
visible or counter-only. Share no personal music or recordings by default.
Keep diagnostic files in the app's dedicated work folder; preserve deliberate
recordings and settings. The engineering release audit cannot close sound,
latency, receiver or physical-control acceptance gates.

## Complete reference and verification

The PDF includes CONTROLS.md verbatim in meaning as its complete control
reference, generated directly from that editable source rather than maintained
as a separate copy. It covers performance, both banks, fader pickup, Settings,
browser/bookmarks, load/copy/reset confirmations, marker chooser, calibration,
Tap Tempo, help/inspection, screen saver and all context-dependent modifiers.

The manual is verified against the source router, handlers, settings names,
persistence schema and current control reference. Screens use real drawing code
with synthetic state and carry source-file hashes. They establish labels/layout
only. Software profile round-trip and packaging/data-preservation tests do not
establish physical sound, touch latency, control feel or a completed walkthrough.
The exact generation inputs, PDF hash and page/text checks are in the generated
manual-build.json. See AUTHORING.md for rebuilding and maintenance.
