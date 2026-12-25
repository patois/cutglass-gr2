<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Cutglass control reference

For a first mix, start with the [illustrated walkthrough](docs/manual/MANUAL.md).
Use this reference to check what a control does on each screen. See
[validation status](ROADMAP.md) for what has been tested on the instrument.

Updates keep your saved preferences. The optional [Starting point profile](PROFILE.md)
prepares a separate settings file. You choose whether to apply it.

## Panel layout and common rules

TOP1–TOP5 are the five encoders above the display, from left to right. The
eight top buttons are a separate group: WIN, FIL, MIX, ENV, MOD, FX, EQ, MAC.
The right encoders form four rows. EQ starts lit: the DJ EQ bank is active.

| Row | Deck 1, left column | Deck 2, right column |
| --- | --- | --- |
| 1 | RIGHT1: High | RIGHT2: High |
| 2 | RIGHT3: Mid | RIGHT4: Mid |
| 3 | RIGHT5: Low | RIGHT6: Low |
| 4 | RIGHT7: Trim | RIGHT8: Trim |

Shift gives fine adjustment on all eight EQ controls, with acceleration disabled. All six band controls land exactly at 0 dB when a turn crosses neutral, in normal or fine mode. The shared two-click hold below applies; trim holds at unity. Deck ownership follows
the columns, independent of selected deck/view. EQ toggles to the utility
bank below and turns its lamp off; normal and Shift utility assignments return
unchanged. A touch-through legend shows the active bank, labels and EQ values.
The selected bank and parameter positions persist when reopening. New settings default to DJ EQ.

In MIX, the focused deck has a filled badge and colored corners. The
corners stay visible when you zoom past the badge. With beat counters on,
the badges leave room for the BPM panel on either side, so changing focus
keeps both touch targets in place. The right-bank legend shows EQ bands
in dB and trim as a percentage. In utility, PHONES shows the headphone
source, WAVE shows waveform height and WINDOW shows the time span in ms.
Hold Shift to see PAN Y and the unused upper-left control.

Utility bank:

| Physical row | Left encoder | Right encoder |
| --- | --- | --- |
| 1 | RIGHT1 selects the global headphone cue source. Shift+RIGHT1 is unused. | RIGHT2: crossfader curve |
| 2 | RIGHT3: PAN X; Shift: PAN Y | RIGHT4: zoom; Shift: fine |
| 3 | RIGHT5: scope gain; Shift: fine | RIGHT6: scope window; Shift: fine |
| 4 | RIGHT7: overlay opacity; Shift: fine | RIGHT8: SLIP; Shift: fine |

Operator is the encoder beside the physical fader and has a push switch. The
other encoders have no supported push function. Printed FX/EQ/Menu correspond
to the input names EFX/PEQ/SETTINGS. The bottom buttons are Shift, Record, Play,
Preset and Menu.

### Adjust the last setting from the decks

Hold unshifted SETTINGS and turn Operator to adjust the Settings item used
last. Entering an item's edit mode or editing it by touch/encoder remembers
its name and deck/global scope; performance edits do not replace this target.
The target survives reopening the app; SCHEME is the initial default.
Holding SETTINGS for 400 ms shows its current value without changing it;
quick presses open/close Settings without flashing the hint. Turning before
the delay shows change feedback immediately. The shortcut popup stays hidden
inside Settings, including while editing. The next turn cycles choices (clockwise next, counterclockwise previous, wrapping),
toggles switches once per detent in either direction, or adjusts a numeric
value with normal encoder response. Each change shows its name, new value,
scope and type (CHOICE / TOGGLE / VALUE). Input routes retain ACTIVE/PREVIEW
cards, validation and timed application. Camera edits retain their chosen
single/combined family and deck target. Reset/copy/calibration actions are
never repeated by this shortcut. Operator push while holding SETTINGS is inert.
Release after the hold popup appears keeps the current view even without
turning Operator; releasing after an adjustment also preserves Settings/browser/
marker-picker context. Only a short SETTINGS click toggles Settings; Shift+SETTINGS
keeps its press-owned audio-export action. The shortcut is disabled in load
confirmation, display calibration and guide inspection with LIVE CONTROLS OFF.
Input loss cancels the chord. Master/Phones and launcher recovery are unchanged.

**Saving a passage.** Shift+Menu saves audio from the deck selected when
you pressed Menu. The recording ends when you release Menu. Cutglass writes
the WAV in the background. Press again while saving and ALREADY SAVING
appears without starting a second export.
The other deck can export independently. With BUTTON POPUPS visible, look
for the deck number and SAVED or a failure message. A successful export
replaces that deck’s previous WAV. A failed export keeps it.

SUGAR uses the same housing-to-spindle layout on both decks. FWD/REV have equal
dimensions and rim clearance, and both pitch sliders share the same rail/cap geometry.
Touch targets follow those positions. Label artwork remains distinct.

Unless a page override below says otherwise:

- Controls edit the focused deck. Touching the other record, rim or pitch fader
  does not select it for encoders. Use WIN/FIL or its deck badge to select it.
- Clockwise increases continuous values; discrete selectors move to the next
  choice, subject to the exceptions listed below. INVERT PAN reverses pan.
- Shift halves continuous encoder travel and disables acceleration, except Shift+PAN selects the vertical axis with the same moderate response as horizontal pan. Crossed
  zero/default values use the same sticky rule in normal and fine mode (below). Discrete
  choices do not acquire a finer intermediate value.
- WIN/FIL/MIX and Record act on press. MAC opens on press and closes on release unless used for deck selection. Other button actions act on release
  using the Shift state and owning deck captured at press time. Shift+Record
  clears the owning deck’s current LIVE/FILE cue without changing playback.
- The physical fader normally controls the global Deck 1/Deck 2 crossfade, including
  Settings, browser, marker chooser, calibration and load confirmation. The
  performance guide blocks crossfade edits while LIVE CONTROLS is OFF.
  Left favors Deck 1; right favors Deck 2. Pickup waits for the physical position
  to reach/cross the saved target before applying movement. BLEND has both
  branches at full fader gain in the center; SHARP uses the configured cut lag. EQUAL POWER has −3 dB per deck at center; LINEAR has −6 dB per deck. The graph shows both gains and current position.
- Phones and Master remain shared listening-volume controls on every page.
  Phones controls onboard headphone level and the selected USB cue level.
  Built-in Phones still follows main; independent cue is on the USB device.
  Master governs onboard main and does not attenuate USB cue.
- PLAY+PRESET is reserved for launcher recovery; adding Shift returns to the
  stock synth. App transport actions are suppressed when that chord is consumed.
- Input loss cancels captures and held actions. Touch buttons normally commit
  on release inside their target; sliding out or cancelling prevents activation.

## Performance: Deck 1, Deck 2 and combined view

All three performance views use the same mappings. Combined view uses equal
512-pixel halves with the divider fixed at screen center (x=512); meter docks
overlay those halves and never move the split. In combined view camera
edits use the focused table's saved combined framing. FX toggles CAMERA LINK:
enabling copies both saved camera families from the focused deck; later edits link absolute values within the edited family;
unlit allows independent edits. Combined and single-view cameras stay separate.
Sound, sources, record size and scratch mapping remain independent.

| Encoder | Function |
| --- | --- |
| TOP1 | PITCH: relative speed within this deck's ±8% or ±10% range. |
| TOP2 | BEND temporarily nudges the focused deck forward clockwise or back counterclockwise. Each turn renews a 160 ms motor request. A slow click requests 2%, accelerating up to 8%. Shift gives 1% per click without acceleration, capped at 4%. The motor returns to the saved pitch. Shift+ENV still toggles RPM. |
| TOP3 | STARTUP: motor startup time, 0.1–2 seconds. |
| TOP4 | BRAKE: stopping time, 0.05–2 seconds. |
| TOP5 | VINYL TRIM: playback level, 0–100%, before the global mix; Shift gives fine adjustment. |
| RIGHT1 (utility) | PHONES SOURCE: global MAIN / DECK 1 / DECK 2 selection, discrete with no acceleration. Deck cue is post-EQ/trim and pre-crossfader/Master. MAIN follows the protected crossfade before Master. Applies to a USB device selected in Global AUDIO; does not change deck recording inputs. TOP5 retains vinyl trim. Capture INPUT GAIN stays Settings → DECK 1 / DECK 2 → INPUT only. |
| Shift+RIGHT1 (utility) | Unassigned. It changes neither recording input nor headphone cue. Use Shift+Operator to choose recording input. |
| RIGHT2 (utility) | Cycle BLEND / SHARP / EQUAL POWER / LINEAR; Shift retains discrete selection. Shared across decks, with a gain-curve graph. |
| RIGHT3 | PAN: horizontal normally; Shift pans vertically. Both use moderate acceleration and 1.25–2.5% viewport steps. INVERT PAN reverses both axes. |
| RIGHT4 | VINYL ZOOM: 5–100%; 100% is calibrated actual size. Smaller proportional steps with acceleration capped at 2×. Shift gives fine zoom adjustment. |
| RIGHT5 | SCOPE GAIN: waveform display amplitude, 0.25–8×; Shift fine. No audio gain change. |
| RIGHT6 | SCOPE WINDOW: 128–65,536 frames; Shift fine. No audio-time or playback change. |
| RIGHT7 | Shared OVERLAY OPACITY, 0–100%; Shift fine. |
| RIGHT8 | SLIP: modeled slipmat friction, 0.01–0.35. Shift gives fine adjustment. Higher grip couples record and platter more strongly. |
| Operator turn, FILE | While any input chooser is visible, plain turn continues selecting inputs; it becomes persistent until confirmation. Otherwise select a track silently; turning does not seek. Five fading rows show neighbors and playing/queued tracks. Preset cancels. The preview shows its idle timeout (3, 5 or 8 seconds for SHORT, MEDIUM or LONG). Choices remain discrete without acceleration. In LIVE, plain turn does nothing. |
| Operator push, LIVE or FILE | Confirm a pending FILE track using Global FILES / TRACK SELECT ACTION: LOAD NOW or QUEUE NEXT. Shift+push opens input selection instead. With no preview, toggle LIVE/FILE and open the browser if needed. A visible input chooser owns plain push: confirm its press-time candidate without Shift. The latest accepted track choice replaces a pending seek or queue on that deck. Queueing preserves held records. Loading preserves motor state. |
| Shift+Operator turn, LIVE or FILE | Preview analog / USB / other deck / FILE for this deck. Waiting never applies it. Starting input selection cancels a track draft; release Shift and keep turning Operator while the input popup is visible. After it closes, plain FILE turning resumes track selection. |
| Shift+Operator push | Open this deck’s input selector at the current input without changing the route. Release Shift, turn Operator to select, then push to confirm. If the input chooser is already visible, confirm its press-time candidate on release. Opening cancels a pending track draft. |

| Button | Normal | With Shift |
| --- | --- | --- |
| WIN | Select Deck 1 view/focus. | Unused in combined view. Single view: select Deck 1 and reset its camera. |
| FIL | Select Deck 2 view/focus. | Unused in combined view. Single view: select Deck 2 and reset its camera. |
| MIX | Show both tables. Hold MIX and press WIN or FIL to focus Deck 1 or 2. MIX alone keeps focus. | Open/close the contextual guide; starts with LIVE CONTROLS off. |
| ENV | Reset focused-deck pitch to zero; lit when pitch is nonzero. | Toggle 33⅓ / 45 RPM on release, using the press-time modifier/deck. |
| MOD | Toggle focused-deck zoom compensation; lit when active. During a held grip, defer the change until release/next grab. A small fading message shows the active state and NEXT GRAB for a queued change. | Same. |
| FX | Toggle CAMERA LINK linking; lit means linked absolute layout edits within this view family. | Same. |
| EQ | Toggle DJ EQ / utility bank. Lit means EQ; new settings default to DJ EQ/lit; the saved bank is restored on reopening. | Same. |
| MAC | Open/close the focused deck’s file browser. | Cycle shared PLAYBACK POLICY in place: the same nine order/repeat combinations as GLOBAL FILES. |
| Record | Set the focused deck's cue; capture continues. With a finger on vinyl, also place the visual cue under the first remaining finger. | Clear this deck's current LIVE/FILE cue; other mode's bookmark remains. |
| Play | Toggle the focused motor. | LIVE: jump live; FILE: return to virtual-record start without replacing the saved cue. Preserve motor state. |
| Preset | Cancel a pending track preview; otherwise recall the focused deck cue, cancelling active record gestures and old scratch-release motion. A stopped motor stays exactly at the cue; running playback continues. A blocked finger must lift before a new scratch. | Cancel a pending track preview; otherwise open the browser. |
| Menu | Open Settings. | Export up to the latest 30 seconds of the focused deck's captured history to `data/capture-deck1.wav` or `data/capture-deck2.wav`. |

A valid cue recall cancels this deck's captured record/rim/nudge gestures and
native queued release motion before seeking. Stopped playback stays at the cue
instead of coasting off it; running playback continues at the platter speed.
The saved cue is not replaced. Lift a cancelled contact before scratching again.
An expired/unset cue is a no-op and does not interrupt an active gesture.

Touch the vinyl to hold or scratch it. Lift the last finger to release it.
If the touchscreen reuses a contact ID during a menu slide, only the old
touch with that ID is cancelled. Drag the metal rim to influence the platter
separately. Even with the motor off, scratching can set the platter turning.
Hold the rim still with a second finger to prevent that coast. The focused
deck’s transport bar shows HAND ON VINYL, HAND ON RIM or VINYL + RIM.
Hold FWD/REV to push the platter forward or back. Drag the chassis pitch fader to set pitch directly. The global
fader readout and waveform lanes are read-only: contacts pass through to the
underlying deck. Use Settings → CAMERA → RESET VIEW to restore framing. Drag a top parameter
vertically to edit it. Swipe up or down on BEND to nudge ahead or back. Each 8 pixels gives one step. Stopping the motor, grabbing the record or rim, or losing input cancels the bend. Tap a deck
badge to select it without grabbing the vinyl.

The transport bar shows the focused deck’s next Operator action. While a mode change waits for release, turning follows the current mode and pushing toggles the requested mode.

Performance Shift+Operator input previews persist until push in LIVE and FILE. Deck changes, leaving performance, input loss cancel them. A delayed LIVE/FILE report clears stale track drafts while preserving a newer input preview. A turn during a held push requires a fresh push; the release cannot confirm a newer choice. A FILE deck may feed the other deck despite reciprocal background capture. Both LIVE decks cannot feed each other; the last required FILE head cannot return to LIVE until an input changes. Invalid input choices leave the active route unchanged and keep the chooser open for another plain Operator selection. Settings INPUT SOURCE retains timed preview unless Operator takes over the chooser; Operator then keeps it open and plain push confirms. Utility Shift+RIGHT1 is unassigned. FX controls visual linking; select an input with Shift+Operator to leave FILE.

LIVE EDGE PROTECTION is a saved per-deck INPUT switch, default ON. It keeps
free-running LIVE playback continuous near the recording front by limiting
actual record speed to the incoming clock, with a filtered reserve and exit
hysteresis. Pitch/RPM requests remain saved; recorded history
retains normal requested speeds. The top BEND readout becomes LIVE LIMIT with
REQ/ACT speed offsets from 33⅓ RPM; lower-bar visibility/opacity does not hide
it. A visible limited-deck badge reads D1/D2 LIMIT; select that deck for exact
rates. The INPUT page and illustrated TOP1 guide report the same limit. This
is an application availability policy, separate from the platter mechanics.

Held record/platter gestures, reverse motion, stopped motors and FILE are
excluded. At unavailable past/future samples the existing boundary fade still
applies, including deliberate held scratches beyond captured material. OFF
restores normal boundary fades and can allow recurring fades when positive
pitch catches LIVE. Genuine source interruption is not concealed by a replay
or manufactured samples. ENV resets pitch; Shift+Play returns LIVE without
changing the request or motor. The touch pitch rail snaps within ±0.10% of
zero. Encoder turns use the shared sticky-zero rule below.
Shift+TOP1 retains fine settings inside the touch detent. No pitch/rpm control
is disabled or silently reset by protection.

Each FILE monitor has a read-only track progress bar. The square follows
the head through the current track, including backward motion. A tick marks
a cue within that track. The transport clock shows elapsed playlist or loop
time in minutes, seconds and tenths, switching to hours, minutes and seconds
for longer sessions. Neither indicator changes touch routing.

Cue positions appear as solid CUE lines in both horizontal and vertical source monitors, with directional edge flags when outside the window. Expired or cleared cues disappear. FILE playlists show dashed track boundaries and T1/T2 labels, LOOP for single-track repeats and END at the finite end; dense boundaries are reduced to readable screen bins. These marks do not alter the vinyl artwork. Input and crossfader popups use four choice cards; zoom compensation uses two. Active and pending choices have distinct indicators, and curve graphs retain their proportions. FILE track selection uses five fading rows. In FILE playback, the fader bar shows
the track number and filename. When NEXT appears, the filename belongs to the
queued track. Narrow layouts give the queued number priority. Shortened titles
keep both ends and may omit the extension.

## Shared encoder zero/default holds

All continuous encoder editing paths use the same rule, including performance,
DJ EQ, utility, Operator value editing in Settings, explicit camera editors and
SETTINGS + Operator. Crossing a listed interior point lands exactly on it and
absorbs two additional detents in that direction; the following detent moves
away. Reversing immediately leaves the point. A pause longer than 0.6 seconds
also releases the hold. Normal and Shift/fine edits use the same hold rule;
existing travel, fine adjustment and acceleration remain parameter-appropriate.
Grouped events count their actual detents. Starting an edit already at an
anchor moves immediately: a hold is armed by crossing it, not by opening a page.

| Parameter | Sticky point |
| --- | --- |
| Pitch | 0% |
| Startup / brake | 0.70 / 0.30 seconds |
| Vinyl trim | 80% |
| DJ EQ high / mid / low, both decks | 0 dB |
| DJ trim, both decks | 1X / 0 dB |
| Horizontal / vertical camera pan, both framing families | 0 mm |
| Scope gain / window | 1X / 2048 frames (42.7 ms at 48 kHz) |
| Input gain | 1X |
| Relative deck-mix value edits | Center (50%); physical fader remains direct with pickup |
| Record mass | 140 g (reference default for a 12-inch record) |
| Crossfader cut lag | 1 mm |
| Track-end warning lead | 15 seconds |

Slipmat friction has no sticky point during this trial. Other scope-window
landmarks are not enabled. Zoom and opacity already stop at their 100% upper
limits; all range endpoints clamp normally and move away on the next turn.
Discrete choices, tracks and sources keep their existing behavior. Touch edits
retain their own direct behavior and clear any encoder hold on the edited
parameter. Target/deck changes and input loss clear stale holds; unrelated
encoders retain independent holds. Shared Master/Phones and the physical
crossfader keep their existing operation. Physical owner acceptance of the
trial's hold strength is pending.

## Tap Tempo and readable BPM field

Turn on GLOBAL / MONITORS / BEAT COUNTERS for Tap Tempo. The BPM card
sits below the top strip on the focused side and names the deck and mode
(AUTO or TAP). It stays visible with transparent or hidden monitors and
hidden bars. Each waveform shows its own deck’s tempo or status. Touch
passes through to the record. NO BPM means NO ESTIMATE and NO FEED
means CHECK INPUT.

When AUTO has no number, check the card or Guide. FILE shows WAITING
before a scan or retry, SCANNING during analysis (including pauses for
playback) and NO ESTIMATE if no tempo was found. The motor can stay off.
TOO SHORT means the current track lasts less than four seconds. Tap
the beat yourself. AUTO can also analyze it as a loop with SINGLE
repeat or ALL repeat on a one-track playlist.
LIVE shows LISTENING while gathering evidence and CHECK INPUT if capture
stops advancing. A deck fed by its peer follows that source's status and
both decks' speed settings. Pitch and RPM update BPM immediately. Bends
and scratches leave it alone.

Tap and release inside the card for that deck. Opening cancels input and
track previews and pending non-performance touches. The panel compares
the active tempo, automatic estimate and draft. Start tapping after opening.
The second tap shows an estimate. The pad counts down to four taps.
If it says KEEP A STEADY BEAT, keep tapping until you see READY TO USE.
Choose USE TAPPED BPM to change the reading without changing playback speed.
Cutglass uses up to 12 intervals. For a steady run it fits the beat to all
your taps, reducing the effect of an early first tap or a late last one.
It rejects isolated bad taps and can correct a missed beat. Taps less than
160 ms apart count once. A gap longer than three seconds starts a new run.
The range is 30–300 BPM. If all the intervals are outside the same limit
after four taps, the pad suggests tapping faster or slower.

| Popup action | Behavior and ownership |
| --- | --- |
| Large TAP area | Each finger counts once at first contact. Holding, dragging, lifting or cancelling adds no taps. |
| USE TAPPED BPM | Apply the draft to this deck and close. Playback, cues and the other deck stay unchanged. |
| USE AUTO | Return to the automatic reading and close. Detection continues while TAP is active. |
| RESTART | Clear the draft and stay open. Keep the active reading. |
| CLOSE | Discard the draft. Taps outside the panel do nothing and cannot scratch the record. |
| Operator push | Count one tap on press. Holding and releasing add no taps. |
| Shift+Operator push | Close on release, even if you release Shift first. |
| Operator turn, with or without Shift | Ignored. Source and track previews stay closed. |
| Preset, with or without Shift | Close on release. Cue recall and Files stay off. Launcher recovery takes priority. |
| Play / Record, normal or Shift | Keep their usual transport and cue actions, fixed at press time. |
| Top/right encoders and physical fader | Keep normal and Shift functions, including both EQ columns and the crossfader. Changing pitch or RPM clears draft taps and scales an applied tempo. |
| WIN / FIL / MIX / MAC / SETTINGS | Discard the draft and close, then perform the usual normal or Shift action. |
| Master / Phones | Keep shared volume control. |

### When to tap again

A tapped reading stays with one deck and track, even on repeat. It clears
when you change source or track, choose USE AUTO, reset all settings or
restart Cutglass. On LIVE, if the music changes on the same input, tap
again or choose USE AUTO.

Camera and monitor links never copy a tapped reading. When one deck feeds
the other, a source, pitch or RPM change on the feeding deck clears the
receiving deck's manual reading. Tap at the speed you hear.

Existing record, rim, pitch and nudge touches continue until you lift each
finger. Leaving the panel, changing sources or losing input cancels pending
actions. Input loss closes the panel and discards the draft but keeps an
applied reading for the same source. Inspecting BPM in the Guide leaves
the panel closed and the reading unchanged.

## Settings: GLOBAL, DECK 1 and DECK 2

SETTINGS opens the full-screen settings menu. The three header tabs select
GLOBAL preferences or the explicit DECK 1 / DECK 2 editing target. Global
preferences have their own category list and cards; they never appear among
a deck's VINYL setup. Every card also identifies its scope. Changing the deck
target never copies settings. Hold SETTINGS and press WIN or FIL to open or
retarget Deck 1 or Deck 2 settings. Deck pages keep their cursor and edit level.
From GLOBAL this opens the deck area. Releasing SETTINGS leaves the menu open. Shift+WIN / Shift+FIL retains its existing focus
switch, keeping category/cursor/edit context; when viewing a global category
this changes encoder focus without changing global values. Header deck tabs
explicitly return to the deck category area. GLOBAL retains deck focus.

| Navigation | Action |
| --- | --- |
| Operator turn in Categories | Select a category within the current GLOBAL/deck area. No value changes. |
| Push in Categories | Enter its card list. |
| Operator turn in Items | Select a card; Shift+turn fine-edits a focused numeric card directly. |
| Push in Items | Enter value editing, or open an action/review. |
| Operator turn in Value editing | Edit the selected value; Shift halves numeric travel and disables acceleration. |
| Push in Value editing | Return to Items; no transport or pitch change. |
| Shift+push | Return one level: Value editing → Items → Categories → performance. |
| Touch | Tap header/category/choice/action cards; drag numeric cards horizontally. A card's ? opens help. |

Preferences autosave. Audio buffering applies on reopening; file adoption and
marker selection retain their existing staging. Copy setup has its own review.
Master/Phones remain shared listening controls. Existing physical performance
encoders retain their assignments and focused deck; hiding overlays or entering
Settings does not remap them. Physical fader pickup remains active and must not
steal menu focus. Performance bars are absent from Settings.

### GLOBAL categories

| Category | Cards and actions |
| --- | --- |
| DISPLAY / Appearance | SCHEME changes both decks and keeps their separate labels. ALWAYS BLACK VINYL darkens both pressings without changing the labels or grooves. Turn it off to restore each deck's color. |
| DISPLAY / VISUAL QUALITY | PERFORMANCE is the default. Tap to switch or turn clockwise in value editing for FULL and counterclockwise for PERFORMANCE. Shift keeps the same choices. Both show complete records, reflections and labels. Quality leaves touch geometry, waveform peaks and sound unchanged. |
| DISPLAY / Markers | MARKER COUNT sets 0–8. Tap to cycle or drag or turn Operator to adjust. SCRATCH MARKER opens the five-style chooser. MARKER POSITION moves the marks between OUTER (default), INNER and LABEL. Tap to cycle or turn clockwise toward LABEL and counterclockwise toward OUTER without wrapping. Shift keeps the same steps. Shift+push backs out. Changes apply immediately to both decks without moving the audio cue or the finger-placed cue ring. |
| DISPLAY / Feedback | TRANSPORT BAR, FADER BAR, ENCODER OVERLAY and BUTTON POPUPS control visibility. SCRATCH GUIDE shows finger positions. FADER CUT CUE highlights gain near a cut. OVERLAY OPACITY fades the shared overlays. POPUP TIME controls how long feedback lasts. SCREEN SAVER opens its own page. |
| MONITORS | MONITOR LAYOUT offers HORIZONTAL L/R, HORIZONTAL STACKED, VERTICAL LEFT, VERTICAL RIGHT, VERTICAL L/R and OFF. Both waveforms preserve peaks from either channel. BEAT COUNTERS shows tempo. LINK GAIN and LINK WINDOW start off. Enabling either copies the focused deck's corresponding waveform setting to the other deck. |
| CAMERA | CAMERA LINK selects UNLINKED / LINKED (also FX). Enabling copies the focused deck’s zoom/pan in both camera families. EDIT VIEW chooses SINGLE / TWO DECKS without leaving Settings. Linked shows one shared column; unlinked shows matching DECK 1 / DECK 2 columns. Each offers ZOOM 5–100%, PAN X/Y ±360 mm, RESET VIEW (fit and center), and ACTUAL SIZE (100%, retaining pan). INVERT PAN changes encoder direction. Sound, scratch response and record size stay independent. |
| FILES | PLAYBACK POLICY is the single order/repeat editor: FORWARD, REVERSE, RANDOM, SINGLE REPEAT, REPEAT ALL, SINGLE REPEAT / REVERSE, REPEAT ALL / REVERSE, SINGLE REPEAT / RANDOM, REPEAT ALL / RANDOM. TRACK SELECT ACTION selects LOAD NOW / QUEUE NEXT. Policy is global; files, queues, current tracks and shuffle permutations stay per deck. |
| AUDIO | ADVANCED AUDIO opens shared SCRATCH PREDICTION and HF ENERGY LIMITER (both default OFF). AUDIO BUFFER selects 6 / 12 / 20 ms, applied on reopening. EQ TYPE selects CLASSIC / ISOLATOR. X-FADER CURVE and CUT LAG edit shared crossfading. USB PHONES OUTPUT, PHONES SOURCE and USB PHONES BUFFER select cue destination, signal and FAST / ROBUST buffering. |
| WORKFLOW | TRACK END WARNING toggles remaining-track feedback on both lanes. WARNING LEAD adjusts 1–120 source seconds (Operator: 1 second, Shift: 0.5 seconds). ASK BEFORE LOAD toggles file-load confirmation, default ON. |
| TOOLS | DISPLAY CALIBRATION opens the ruler; SCREEN BRIGHTNESS and LED BRIGHTNESS use actual launcher readback and show errors/unavailable state. RESET ALL SETTINGS opens confirmation, default No, restoring both decks/mixer/views/calibration and 100% brightness while retaining recordings/playlists. |
| ABOUT | Read-only release, build, author, license, project home, last deck frame rate and main audio status. Tap ABOUT or turn Operator to it. Turning with or without Shift continues through categories. Push has no action. Shift+push closes Settings. Other Settings controls and the fader work as usual. |

For boolean cards Operator clockwise selects ON, counterclockwise OFF; tap
toggles. Enum choices remain discrete with or without Shift. Brightness is
Settings-only. Shared preferences are independent of Camera Link.

Shift+MAC works from performance, Settings and the browser and cycles the same
nine PLAYBACK POLICY choices. FORWARD, REVERSE and RANDOM play once. SINGLE
REPEAT loops each deck's current track, and REPEAT ALL loops each playlist;
reverse/random variants retain that order. Changing repeat within RANDOM keeps
its existing saved permutation; entering RANDOM from another order creates a
new one for the edited deck. Saved order/repeat pairs restore without collapsing
into a forward-only preset. Policy preparation stays off-thread, preserves
transport and waits for held-record release. Confirmation dialogs and the guide's
inspection gate block the shortcut. Duplicate downs do not advance twice, and
releasing Shift first cannot open the browser.

ADVANCED VINYL is a per-deck child of VINYL; ADVANCED AUDIO is a global child
of AUDIO. Touch the narrow OPEN bar or select it with Operator and push. Entering
starts in Items without changing values. Operator edits and Shift fine behavior
match other Settings. Shift+push leaves Value editing first; from child Items it
returns to the parent with the OPEN bar selected. The touch BACK bar does the
same. Selecting another category or header scope exits normally. Input loss
cancels pending gestures; these pages retain normal shared Master/Phones and
physical performance controls. They do not create an alternate scratch engine.

### Reading performance in GLOBAL / ABOUT

After playing, press Menu and open GLOBAL / ABOUT. Both decks share the
same screen and main audio output.

- LAST DECK VIEW shows the average FPS and how many intervals exceeded
  20 ms in the last stretch of deck view. It counts up to 240 intervals,
  including idle decks, and needs at least 30. Menus, their slides and the
  screen saver end the sample. This reading stays fixed in Settings.
- MAIN BUFFER shows the actual buffer reported by the main output in
  milliseconds. UNKNOWN means the size is unavailable. INACTIVE means the
  output is closed. This value can differ from the requested AUDIO BUFFER.
- XRUNS counts underruns and stream suspensions reported by the main
  output since launch. It updates about once a second. USB headphones and
  inputs have separate streams. A zero count cannot rule out every click.

### DECK 1 / DECK 2 categories

| Category | Cards and actions |
| --- | --- |
| INPUT | INPUT SOURCE previews analog/USB/other deck/FILE, applying after the transient popup as before. INPUT GAIN adjusts 0–4× for new capture. SOURCE TO LIVE toggles the fresh-source LIVE return policy, default OFF. LIVE EDGE PROTECTION is per deck, default ON; tap to toggle, or turn Operator in value edit (clockwise ON, counterclockwise OFF, including Shift). Push finishes editing; Shift+push follows normal Settings back navigation. It applies immediately, remains available in LIVE/FILE, and only limits free-running LIVE near the recording front. |
| VINYL | PICKUP selects DIGITAL / PHONO / PHONO II / PHONO III; SCRATCH RESPONSE selects STANDARD / SPINDLE GUARD; ZOOM-INDEPENDENT TRAVEL toggles compensation. PITCH RANGE selects ±8% / ±10%; RECORD SIZE selects 7/10/12 inches; COPY VINYL SETUP reviews a copy. ADVANCED VINYL opens TOUCH TRACK, HAND FOLLOW, RADIUS LOCK, RECORD MASS and SLIPMAT for this deck. Defaults work without opening Advanced. |
| MIXER | VINYL TRIM adjusts playback before EQ, also TOP5. DJ TRIM adjusts post-EQ gain, also the bottom row of the DJ EQ bank. VINYL CUT is removed: saved attenuation is folded into VINYL TRIM on restore, retaining the old audible product and leaving the internal compatibility gain at unity. Existing full mutes remain visible as 0% VINYL TRIM. |
| MONITORS | SCOPE WINDOW adjusts 128–65,536 frames (tap cycles presets; drag/Operator supports intermediate values). SCOPE GAIN adjusts 0.25–8× waveform height. Both remain independently editable unless their respective global link switch is ON. These controls affect display only. |


The Settings separation does not change physical two-column DJ EQ ownership:
each right-bank row remains Deck 1 left / Deck 2 right. Sources, gain,
playlists, live histories, transport, cues, pitch, speed, startup/brake, deck
mixer values and camera state remain independent.

### Copy vinyl setup

COPY VINYL SETUP reviews the nine setup choices from the explicitly selected
deck to the other deck: pickup, tracking, hand-follow, mass, slipmat, scratch response,
zoom compensation, radius lock and pitch range. The review shows the recipient's current value and the proposed
value for each. The source values and recipient are frozen when opening it.
APPLY/CANCEL use touch or Operator selection/push; Cancel is initially selected.
Shift+push or SETTINGS cancels. Selecting the other deck, leaving the view or
losing input also cancels. No copy happens just by opening the card.

The recipient's record/rim/pitch/pad contacts must be released before Apply;
otherwise the review stays open with a release instruction. No deferred copy
fires later. Pitch-range changes retain that deck's pitch-fader fraction, so
its numeric pitch scales proportionally; no source pitch value is copied.
Mixer levels, vinyl cut, sources, playlists, transport/cues, record size,
cameras remain untouched. CURRENT is the sole scratch interpolation policy.

### Saved preferences and first upgrade

Global values are stored once in schema 4, with separate deck records.
Factory defaults do not change. Legacy deck VINYL choices stay independent.
If interface preferences newly becoming global differ, a first-upgrade review
lists those existing values and asks which deck supplies the shared interface
preferences. WIN/FIL choose the candidate, Operator turn reviews pages and
push applies; touch USE DECK 1 / USE DECK 2 also applies. Until a choice is
made, the original preferences file is not overwritten; closing the app leaves
it intact. The original complete preferences are backed up in app data before
conversion. Older per-deck FILE policies use the previously focused deck’s repeat/order globally; ordered track indices are remapped to retain track identity. Playlists, playing-track index and selection cursor are saved per deck; loading/restoring them preserves the current motor state. Queue choices also restore per deck. Shared fields on legacy deck copies cannot override the canonical
global record after migration.

## Settings contextual help

Tap a card's ? to open its explanation; tap the same ? again, the popup's
header ? or its body to close it. It stays until interaction and never opens
automatically. A popup-body tap does not edit the covered card. Other input
dismisses it and proceeds through the normal control path: encoder turns can
therefore edit or navigate immediately. Top/right encoders, buttons and fader
retain the underlying Settings assignments. Existing edit mode is preserved
when opening help for the already-focused card. Help is available in the
scratch-marker chooser too; it is absent from performance and the browser.

## Scratch-marker chooser

| Control | Function |
| --- | --- |
| Operator turn | Move draft selection through LINE / STRIPE / ARROW / DOT / TAPE. |
| Operator push | Apply the draft and return to DISPLAY item selection. |
| Shift+Operator push | Cancel the draft and return to DISPLAY item selection. |
| Top/right encoder turns | Ignored while the chooser is open. |
| Physical fader / Phones / Master | Remain active. |
| Other panel buttons | Retain Settings button behavior; this chooser does not suspend transport/source shortcuts. View/menu changes close it without applying its draft. |
| Touch a preview card | Apply that style immediately on release inside the card and close. |
| Touch BACK | Cancel and close. |
| Touch ? | Toggle contextual help; a popup-body tap dismisses without choosing a style. |

## Hand-follow comparison

Settings → focused DECK → VINYL → ADVANCED VINYL → HAND FOLLOW selects CURRENT (default) or
OBSERVER (experimental), independently per deck and independently of PICKUP.
Touch cycles the choice; Operator turn selects it, push uses the normal Settings
navigation and Shift retains the same discrete choices. A change during a grab
shows NEXT GRAB and takes effect on the next touch-down. It autosaves and is
included in COPY VINYL SETUP. Other controls retain their Settings functions.

CURRENT uses the DIRECT/STABILIZED tracking choice. OBSERVER fits source-time
angular coordinate intervals to estimate slow movement and curvature; it retains
the bounded playback trajectory and sparse-stop safeguards. Its fast-stroke
results are mixed. Compare with the same pickup/material and PREDICTION OFF.
This does not increase the touchscreen report rate. Release behavior retains
the existing release estimator. PICKUP is per deck. Tap to cycle or turn Operator to step between the choices
with end stops. With PICKUP remembered, hold SETTINGS and turn Operator to
cycle in either direction on the remembered deck. PHONO III adds experimental
arm and stylus damping and soft overload to II. COPY VINYL SETUP includes it.
Saved ACCURATE selections restore as PHONO II.

## Display calibration ruler

Opened from TOOLS → DISPLAY CALIBRATION. Width/height are
shared physical display calibration, not independent deck parameters.

| Control | Function |
| --- | --- |
| TOP1 / TOP2 | Adjust displayed physical width / height in mm. |
| TOP3 / TOP4 / TOP5 | Ignored while calibrating. |
| Operator turn | Adjust focused parameter; initially DISPLAY WIDTH. Tap the height value or turn TOP2 to focus DISPLAY HEIGHT. Nominal width/height step is 0.1 mm; Shift gives finer movement. |
| Operator push / Preset / Menu | Finish calibration; shifted versions also finish, rather than invoke their ordinary actions. |
| RIGHT1–RIGHT8 | Retain their normal assignments and can change Operator focus. |
| MAC | Finish calibration and open the focused deck file browser. Shift finishes calibration and cycles shared PLAYBACK POLICY instead. |
| WIN / FIL / MIX and other buttons | Retain session view-selection and normal panel actions; they are not calibration confirmation buttons. |
| Physical fader / Phones / Master | Remain active. |
| Touch width/height | Choose which measurement Operator edits. |
| Touch − / + | Change that dimension by 0.1 mm. |
| Touch DONE | Finish calibration. |

OVERLAY OPACITY lives in GLOBAL / DISPLAY; it remains shared and keeps the
utility RIGHT7 / Shift-fine shortcut. Settings cards omit per-card scope badges;
area navigation and focused-setting details still identify context.

## Ordered file browser

Open with MAC, Shift+Preset, or a FILE request without a prepared playlist.
The focused deck owns the browser. Opening it creates no popup and starts an
empty pending selection. Browsing is confined to `/media` and its descendants,
including drives mounted there. Saved outside paths return to `/media`;
symlinks resolving outside it are hidden and rejected. PARENT at `/media`
stays there. Every file folder also starts with a `..` directory row that does
exactly the same thing as PARENT, including at `/media`. It stays first even in
empty, loading or unreadable folders; it is never selected by SELECT ALL and
does not appear in BOOKMARKS. This is the application's browser boundary, not an
OS sandbox.

| Control | Function |
| --- | --- |
| Operator turn | Move through entries, then the visible footer/header actions: in FILES, PARENT / SELECT ALL / CLEAR SELECTION / LOAD / CLOSE / FILES / BOOKMARKS / ADD BOOKMARK; in BOOKMARKS, OPEN / DELETE BOOKMARK / FILES / BOOKMARKS; stop at list ends. |
| Operator push | Enter a directory, open a bookmark, toggle a file in the pending selection, or execute the focused action. |
| Shift+Operator push | On a bookmark row, ask to delete the highlighted bookmark. On OPEN/DELETE BOOKMARK, execute that action. On focused FILES/BOOKMARKS/ADD BOOKMARK, use their action below; on LOAD, APPEND. Otherwise parent directory, stopping at `/media`. |
| Record | Toggle the highlighted file; no cue is set here. |
| Shift+Record | Clear the owning deck's current LIVE/FILE cue. |
| Preset | In FILES, LOAD replaces the playlist; Shift+Preset appends. May open confirmation. Ignored in BOOKMARKS. |
| MAC | Release to close and return to the opening view. Hold MAC and press WIN or FIL to retarget the browser without closing. The folder, cursor and pending selection follow the deck as with Shift+WIN/FIL. |
| Shift+MAC | Cycle shared PLAYBACK POLICY through all nine order/repeat combinations, retaining view, folder, pending selection and target deck. The header shows the selected mode and WAIT/ERROR while applicable. Duplicate held presses do not advance twice; releasing Shift first cannot open/close the browser. Confirmations block it. This replaces the former target-deck toggle. |
| Menu | Open Settings; Shift+Menu exports capture. |
| WIN / FIL / MIX | Return to the respective performance view. |
| Shift+WIN / Shift+FIL | Target Deck 1 / Deck 2 while staying in the browser. Preserve the current folder, FILES/BOOKMARKS view, cursor/scroll and ordered pending selection; the pending files move to the new target. The next LOAD/APPEND affects that deck only. Selecting the already targeted deck is a no-op. Switching cancels confirmations and held browser actions; a stale release cannot load or toggle a source. Cameras, playback, playlists and parameters are not edited. |
| ENV / MOD / FX / EQ / Play | Retain normal performance actions and modifiers. |
| TOP1–TOP5 / RIGHT1–RIGHT8 / fader / Phones / Master | Retain normal assignments. |
| Touch directory/file/bookmark | Enter / toggle / open on release inside the row. Shift+touch a bookmark asks to delete its shortcut. Drag vertically to scroll. |
| Touch action | Highlight while held; activate on release inside. Leaving the button removes the highlight; re-entering restores it. Cancel never activates. |

The top bar groups FILES and BOOKMARKS as navigation buttons. FILES is selected
by default when the browser opens; the active view has an accent underline.
FILES opens the file view at the current folder. BOOKMARKS opens the saved-path
list. Clicking an already-selected navigation button retains its view/cursor.
Both labels stay fixed while Shift is held. In BOOKMARKS, Shift+BOOKMARKS asks to remove
the highlighted bookmark, and Shift+row/Shift+Operator push asks to remove rather
than opens. Selecting a bookmark normally opens its folder and selects FILES.

ADD BOOKMARK is a separate action on the right of the file view's top bar; it
is hidden in BOOKMARKS. It saves the current folder once. Hold Shift to change
its label to REMOVE BOOKMARK and ask to remove that folder's saved shortcut. Deleting
a bookmark never deletes the directory or its contents. All visible header
buttons are reachable with Operator after the visible footer actions.

BOOKMARKS shows only OPEN and DELETE BOOKMARK on its bottom bar; the file
selection/loading/close footer is exclusive to FILES. OPEN visits the current
highlighted folder, exactly like tapping its row. Operator remembers the last
highlighted bookmark while focusing footer/header actions and keeps that row
highlighted. Empty-list OPEN/DELETE actions do nothing. MAC remains available
to close the browser, and FILES returns to file navigation.

Every bookmark deletion, including Shift shortcuts and REMOVE BOOKMARK in FILES,
opens a confirmation independent of ASK BEFORE LOAD. It defaults to NO and shows
the frozen path plus "Only the shortcut is removed." YES removes only that saved
path; NO, Menu, Shift+push, input loss or changing view/deck cancels. Confirmation
never deletes the directory or changes a playlist, and returns to the same
browser view. Operator turns choose YES/NO; push or touch confirms the chosen
answer, using the existing confirmation controls below. The saved target cannot
change while confirming. The bookmarks list refreshes after successful deletion.

Bookmarks are global to both decks, keep insertion order and autosave with the
normal preferences; reopening retains them. Resetting sound/display settings
keeps bookmarks, like playlists. Duplicate folder names show their paths for
identification. Missing/disconnected drive paths remain saved: opening an
unavailable path keeps the list open with a message, so it can be removed or
retried after reconnecting. Every open rechecks the `/media` boundary; a changed
symlink cannot bypass it. Browser target switching retains the bookmarks view,
cursor and pending file selection. Opening a favourite preserves the pending
file selection. Header buttons highlight while held; switching list mode or
removing a bookmark cancels other pending browser gestures. Shift action and
row ownership are captured at press time, including if Shift is released first.
These controls only act while the browser is active; performance panel mappings
and the load-confirmation modal retain their existing rules.

Long names show both ends so you can distinguish takes and mixes. Links
to the same file or folder appear once per folder under the target name.
If you move to a footer action while a folder loads, it stays focused when
the rows appear.

SELECT ALL selects supported files in the current folder in their displayed
order. CLEAR SELECTION deselects pending files without changing the existing
playlist, its pending decode/queue, playback or captured history. LOAD replaces
this deck's playlist with the selected files. Hold Shift to change the button
label to APPEND and add the selected files to the existing playlist instead,
including additions still decoding. Append preserves current track position
and motor state on successful adoption; failed preparation keeps the old
playlist. Selecting an existing file adds another occurrence when appending.

Touch LOAD/APPEND and the physical Preset action retain the Shift state from
press time. The focused LOAD button also supports Shift+Operator push to append;
elsewhere Shift+Operator push remains parent navigation. Confirmation freezes
both the ordered files and replacement/append choice, and explicitly asks
"Replace playlist?" or "Append files?". CLOSE discards only pending selections.
LOAD/APPEND needs at least one selected file.

Rows and action buttons highlight independently while held by touch or the
corresponding physical action button. Releasing/cancelling one contact leaves
others active. View changes and input loss clear held feedback.

## Load-confirmation dialog

For load/append, shown when ASK BEFORE LOAD is ON; YES is initially selected.
Bookmark deletion always uses these controls and starts at NO. The target paths
and operation are frozen when each dialog opens.

| Control | Function |
| --- | --- |
| Operator turn | Select YES/NO; clockwise toward NO, counterclockwise toward YES; stops at the two ends. |
| Operator push / Preset | Confirm the selected answer. |
| Shift+Operator push / Shift+Preset | Cancel, regardless of selected answer. |
| Menu, with or without Shift | Cancel; Shift+Menu does not export here. |
| WIN / FIL / MIX | Session view/focus routing remains active; changing page/deck cancels the pending confirmation. |
| Other panel buttons | Ignored, apart from Shift state and reserved recovery handling. |
| TOP1–TOP5 / RIGHT1–RIGHT8 | Turns ignored. |
| Physical fader / Phones / Master | Remain active; confirmation does not pause mixing. |
| Touch YES / NO | Choose and execute that answer on release inside the button. |

Cancel keeps the current record/transport. YES requests preparation, then
returns to performance; successful adoption cues the new record at zero while preserving the motor
state at adoption, including Play/Stop changes made during preparation. Input loss or a deck change cancels pending confirmation safely.

## Top-row result messages

DISPLAY → BUTTON POPUPS toggles brief messages for applied top-row actions and audio exports.
WIN/FIL/MIX report DECK 1 / DECK 2 / DECK 1+2; MIX+WIN/FIL report focus. In single views Shift+WIN/FIL report
camera reset. ENV reports reset pitch or the shifted RPM and affected deck; MOD shows a compact fading compensation message; FX reports visual linking state; EQ reports DJ EQ or UTILITY.
Opening/closing Settings with Menu clears any previous button message
and never creates a popup. Plain MAC opens/closes the browser without a popup. Shift+MAC shows PLAYBACK POLICY in the browser header, or a brief encoder-style result outside the browser; Shift+MIX reports guide state. View/Help feedback
follows their press actions; the other top buttons report after their release actions. Delayed
releases retain their press-time deck and modifier. Disabled messages do not
suppress the actions. Inspection-only guide input and rejected modal actions
do not produce applied-action feedback. Messages expire, take no touch, and
remain readable independently of the waveform/encoder-panel opacity setting.

## Contextual performance control guide

Shift+MIX opens/closes the illustrated guide in Deck 1, Deck 2 and combined
performance views. Its header identifies view, focused deck and LIVE/FILE mode.
All 30 physical controls are arranged like the panel: eight top buttons, five
top encoders, Phones/Master, the right two-column/four-row encoder bank, the
horizontal fader, Operator and five bottom buttons. Encoders have circular caps
and pointers; buttons have distinct faces; the fader has a track and movable
thumb. Functional labels accompany printed button names: WIN is DECK1, FIL is
DECK2, MIX is BOTH. Encoder readouts show current values. Above the
explanation, check the view, focused deck, LIVE or FILE mode and right
encoder bank. Tap this strip to read how to set the tempo.

| Guide interaction | Result |
| --- | --- |
| Tap any drawn control | Select/highlight it and read its function and Shift action in the central explanation panel. Inspection never operates transport, edits audio or grabs vinyl. |
| SHOW SHIFT or the drawn SHIFT button | Preview alternate labels/fine adjustment. This is a label preview, not a held physical Shift event. Tap again to return. |
| Hold physical Shift | Show actual Shift-layer functions while keeping the selected explanation visible. |
| LIVE CONTROLS OFF/ON, beside SHOW SHIFT | Default OFF each time the guide opens. OFF makes app buttons, encoders and fader inspect only; ON restores their normal actions. The crossfader remains global; Master/Phones volume always remains available. |
| Tap WIN/FIL/MIX/MAC illustration, then USE THIS BUTTON | Explicitly run that navigation action through the same view/menu handlers as the real buttons, using the modifier context captured when USE was pressed. With Shift shown, WIN/FIL are inactive in combined view. Shift+WIN/FIL select and reset Deck 1/Deck 2 in single views. Plain MAC closes help and opens the focused deck file browser; shifted MAC cycles PLAYBACK POLICY and requires LIVE CONTROLS on. |
| CLOSE or physical Shift+MIX | Close the guide without altering playback. Closing cancels a pending guide navigation tap. |
| Touch elsewhere | Leave the guide open. New guide contacts do not operate the deck beneath it. |
| Physical encoders, buttons and fader | With LIVE OFF, select their explanation without editing values, cues, transport, sources or camera. With LIVE ON, normal actions apply to the active deck (crossfader global). Shift+MIX always closes the guide; unshifted MIX retains its view action only when LIVE CONTROLS is ON. |

An existing held record contact can still release safely while the guide is
open. With LIVE OFF, existing record/rim/pitch motion is ignored and release
cancels safely; with LIVE ON the original interaction continues. New contacts
always inspect help. Cancelled or slid-away guide taps do
not activate. Enabling LIVE re-arms fader pickup, so its physical position cannot suddenly
overwrite the mix. Changing modes cancels pending button actions. Shared
Master/Phones always remain available. Preview mode blocks Shift+WIN/FIL camera
resets even through USE THIS BUTTON; enable LIVE to apply that reset. Explicit
view/Settings navigation through USE THIS BUTTON remains available.
The guide replaces scene/waveform drawing while visible; it adds no artwork
textures or audio processing. When closed it is not drawn.

From Settings or the browser, Shift+MIX returns to the performance view and opens
the full contextual guide. Unshifted MIX retains its view action. Load confirmation
suppresses Shift+MIX. MENU remains the Settings entry/exit control.

Right-encoder label/value popups are brief, read-only feedback and do not capture
touch or change mappings. The source popup is special: its expiry applies the
previewed input as described above; the performance guide shows pending source
selection rather than drawing a popup over its map. File-loading/warning/error
messages add no alternative button, fader or encoder page; retain the enclosing
page's mappings unless a listed modal dialog is open.

## View switching and source BPM

WIN/FIL slide between single-deck views over 240 ms, easing both world position
and zoom into the destination deck's saved camera. Saved per-deck zoom/pan stays
unchanged. A second switch starts at the currently visible pose. Touch geometry
follows the displayed pose; stationary held contacts are reanchored without
adding scratch travel. MIX zooms out to the two-deck view; WIN/FIL zoom back
into the chosen deck, also over 240 ms. Each deck eases into its independent
camera and clipping boundary; the settled combined view retains its x=512 split.
Focus-only changes in the combined view remain immediate and preserve any
ongoing zoom.

Opening the guide, Settings or file browser fades the underlying DJ view to
black over the entry animation. Closing the last panel fades the DJ view back
in over the exit animation. The panels keep their normal brightness. Switching
between panels keeps the DJ background dark; rapidly reversing a transition
continues from its current brightness.

The guide slides in from the left over 200 ms and back left over 180 ms when
closed. Its inspection mode, LIVE CONTROLS switch and physical navigation keep
their existing behavior.

Settings slides in from the right over 200 ms and back right over 180 ms when
closed. The file browser slides down from the top and back up using the same
timings. The slides start and stop gently without bounce or overshoot. Switching
between them animates both
panels; reversing a switch starts from the current panel position. Physical
navigation remains active. New touches during movement are ignored until their
individual release/cancel, so landing beneath a finger cannot activate a row.
Existing captured releases/cancels still finish safely; fresh touches work once
the panels settle. Input loss clears pending contact guards. Unsupported render
targets use immediate menus and normal touch handling.

BEAT COUNTER uses original input/source tempo, scaled by nominal RPM and pitch.
Scratching, reverse gestures, holding and braking do not alter this estimate or
synchronize playback. Strong consistent LIVE observations establish a lock after
at least 2.5 seconds; ordinary jitter and brief weak/octave readings retain it.
Small offsets require at least eight seconds of coherent evidence and retune at
no more than 0.08 BPM/s. Larger genuine changes require at least five seconds of
consistent evidence; half/double-time replacements require sixteen seconds.
A known tempo can survive missing/weak evidence for up to thirty seconds, then
expires. Input/mode changes reset the live lock; a stalled capture cannot keep
it fresh forever.

In FILE, Cutglass scans the track in 16-second sections. An early BPM can
change as more sections contribute. Cutglass saves the final estimate for
next time. If the beat stays unclear, the reading can remain blank.
Other-deck input follows that deck's original source and nominal pitch/RPM.
The counter does not synchronize the decks. The selected-deck
field also offers the explicit manual override described in
[Tap Tempo](#tap-tempo-and-readable-bpm-field).

EMBER uses yellow vinyl for Deck 1 and red vinyl for Deck 2, matching their
accents. ALWAYS BLACK VINYL still overrides both surfaces.


### Saved settings and physical fader readout

Cutglass automatically saves both decks’ settings, playlists, source choices,
camera framing, presets, touch regions, markers, BPM visibility, palettes and
black vinyl override. It also saves monitor layout, gain, window and links,
overlays, bars, encoder bank, EQ type, mixer levels, fader curve and cut lag,
audio buffer, calibration and brightness. It checks input routes on startup.
Motor state, held gestures and guide inspection clear on exit.

**Lower Master before opening Cutglass.** Deck 1 starts with its motor on,
so a saved playlist can play as soon as it loads. Deck 2 starts stopped.
Play toggles the focused motor even while a file loads.

The global fader-bar handle and FADER percentage use the actual measured
physical position, including the initial launcher-feed sample after reopening.
While pickup is armed, a separate thin target mark and PICKUP percentage show
the saved audio mix. The initial ADC sample does not overwrite that saved mix;
normal crossing/near-target pickup and noise filtering remain active. Until
position is received the handle is hidden and the readout says FADER --.


### Scratch response and zoom compensation

Each deck has independent VINYL settings for **SCRATCH RESPONSE** and
**ZOOM-INDEPENDENT TRAVEL**. Tap a card to cycle/toggle, or push Operator to enter
value editing and turn it to choose. Shift retains the same discrete choices;
push finishes editing and Shift+push goes back. Each card has explicit ? help.
These settings apply in Deck 1, Deck 2 and combined views, independently of
Camera Link and TOUCH TRACK.

| Scratch response | Behavior |
| --- | --- |
| STANDARD (default) | Calibrated angular motion, with the existing basic center dead zone. |
| SPINDLE GUARD | The same angular law, with touch-cell-aware center protection, crossing rejection and safe reanchoring. |

**ZOOM-INDEPENDENT TRAVEL ON (default)** preserves audio travel for the same calibrated
screen arc at the same relative record radius across zoom levels. A smaller
record circle therefore produces less than one revolution. **OFF** follows the
displayed record: one complete circle outside the center hold produces one
revolution, and the same short screen stroke produces more travel when zoomed
out. In both cases, shorter-radius tangential strokes turn farther and purely
radial movement adds no rotation. These statements describe geometric travel,
not measured touch accuracy, latency or scratch authenticity.

With compensation OFF, lifting a finger checks for an isolated fast terminal
jump against the preceding stroke. An unsupported lift coordinate is ignored;
fast outliers already reported immediately before lift are excluded from the
release-speed fit. Sustained fast spins remain available. This applies to one
finger and the final release of a multi-finger grip; lifting one finger leaves
the others independently active. Compensation ON retains its existing release
behavior. This is a release heuristic, not a guaranteed distinction between an
intentional flick and touch noise.

Saved supported choices retain their behavior. The removed ANGLE/LEGACY ANGLE
pixel-angle law migrates to calibrated STANDARD, preserving its zoom-compensation
choice. Unequal X/Y calibration can therefore change travel for this retired mode:

| Previous choice | Scratch response | Zoom compensation |
| --- | --- | --- |
| FIXED 100% | STANDARD | ON |
| REAL MM | STANDARD | OFF |
| ANGLE (retired) | STANDARD, calibrated angular law | OFF |
| RECORD ANGLE | SPINDLE GUARD | OFF |

Changing response preserves compensation; changing compensation preserves
response. Response edits cancel affected scratch captures safely. Compensation edits defer until the current grip ends, preserving the sounding stroke. They do not change audio interpolation, buffering, sources, mixer, mass
or slipmat. COPY VINYL SETUP includes both choices in its frozen review.

A scratch must start on a visible record. Once captured, it continues beyond
the rim, across the combined-view divider and over other controls until that
finger releases or cancels; it stays owned by the original deck. Starting
outside the record does not grab it. Input loss cancels captures safely.

GLOBAL → DISPLAY → SCRATCH GUIDE (default ON) controls read-only feedback for
both decks. Held fingers show contact squares, spindle spokes and center holds,
including beyond the rim. A faint circular arc at each active contact's radius
shows its rotational path, with the same appearance whether zoom compensation
is ON or OFF. Changing compensation shows a single 30-pixel-high message beneath the top
bar for 1.1 seconds, fading over the final 0.25 seconds. It identifies the deck
and active ON/OFF state; a held grip adds the requested state and NEXT GRAB.
MOD's LED continues to show the active state. Repeated toggles replace the
message and restart its timer. This feedback remains available with SCRATCH
GUIDE or BUTTON POPUPS hidden. Settings uses the value card; no delayed hint
appears on returning to performance. These overlays never capture touch.

VINYL → ADVANCED VINYL → RADIUS LOCK (default OFF, per deck) uses the first finger's radius for
scratch sensitivity and every Scratch Guide arc until all record contacts end.
Moving inward/outward keeps the same sensitivity to tangential finger travel;
pure radial motion adds no rotation. Additional fingers share this reference,
and lifting the first finger does not reset it. The next grab chooses a new
radius. Spindle holds retain their protection and the reference has a safe
minimum hold radius. Changing the setting while held shows NEXT GRAB and takes
effect on the next grip. Input loss cancels the grip; no radius is restored
from a saved session. COPY VINYL SETUP includes the setting, not a held radius.

SPINDLE GUARD starts with a 4 mm hold radius, enlarged to cover a reported
touch-cell half-diagonal when needed. Leaving hold requires 25% extra radius;
the first outside sample reanchors without travel. An observed chord crossing
the hold region suspends motion rather than inferring a half-turn. Lift from
hold has zero release momentum. Tracking, interpolation and the multi-contact
grip remain independent. Physical launcher-feed checks cover the new combinations; the owner confirms
consistently good fast FILE sound. Broader reference-feel/latency acceptance
remains open.

At the beginning/end of FILE content, outward motion holds the audio head at
that limit. The held curve uses the reachable point to calculate speed, avoiding
false speed spikes at a clipped boundary. Moving inward resumes immediately.
A captured finger may still move beyond the drawn record rim; screen capture
and the available audio timeline are independent limits.

CURRENT is the sole scratch interpolation policy. The selector and older motion path are removed; stale saved PREVIOUS requests cannot reactivate it.

SETTINGS lights in Settings. MAC lights in the file browser. MIX lights in combined view or while the guide is open. MOD lights for active focused-deck zoom compensation; pending changes are identified in its popup.

### Multiple fingers on one record

All contacts on a deck form one grip, in every scratch travel mode and view.
Angular movement is weighted by squared distance from the spindle, fitting one
rigid rotation to the measured tangential motion. Moving fingers together gives
one rotation, not multiplied speed. Opposing movement resists or cancels; a
stationary finger contributes a hold. Each touch report uses the latest radius
of each finger, including its position at lift. With RADIUS LOCK on, all
fingers use the first finger’s lever arm. A finger entering the center hold
stops contributing, even if it lifts there. Its first
point outside the hold sets a new anchor. The other fingers keep control
throughout. Touch pressure and skin friction are not measured.

Each finger keeps its own anchor. Add fingers, release the initial one and
continue with a finger at another angle without a source-position jump or
restarting the interpolation choice. The record stays held until the last
contact leaves. A remaining stationary grip stops release momentum; a moving
grip retains its combined release estimate. Cancel/input loss safely clears
only the corresponding contact or, on full input loss, the whole grip.

After a pause, the combined movement of your fingers determines when a new
stroke starts. Contacts sharing a source timestamp form one audio interval.
Cutglass waits up to 2 ms for the other fingers. Speed and release estimates
use the original touch timestamps and are independent of display frames.
The single-finger path retains the CURRENT policy. SCRATCH
GUIDE draws each finger's spoke/point while enabled, independently of the grip.


### Global Audio: HF energy limiter

GLOBAL → AUDIO → ADVANCED AUDIO → HF ENERGY LIMITER is a saved global OFF/ON choice, default
OFF. Tap its card to toggle. Operator push enters value edit; turn clockwise
for ON, counterclockwise for OFF, with the same choices under Shift. Shift+push
returns to item navigation; normal Settings exit paths are unchanged. The ?
button opens optional help without changing the value.

ON reduces strong high-frequency energy above a 4 kHz crossover in the shared
stereo output, after both decks' EQ and crossfade and before existing peak
protection. Both channels share reduction; the low band retains its amplitude.
It applies in LIVE and FILE, independent of focused deck or camera linking.
It does not change sources, captured recordings, other-deck recording taps,
transport, scratch controls or shared Master/Phones operation. Enabling or
disabling fades over 10 ms. The high-band detector uses a fixed -18 dBFS RMS
reference; attack/recovery are automatic. This is not a calibrated safe-volume
limit. Native status exposes high-band reduction separately from the existing
output-peak LIMIT indication. Physical listening acceptance remains pending.


### Slow scratching

All three pickups share the repaired change-only touch path. Single-cell steps
retain their real source intervals, including gaps above 50 ms. Sparse slow
strokes use a damped rate controller after a confirmed 300 ms same-direction
run. Regular reports and reversals retain the responsive queued trajectory. The slow controller never
extrapolates beyond the leading edge of the latest reported coordinate cell.
It can lag while accelerating, and coasts within that bound when reports stop.
Its rate estimate uses a 100 ms smoothing scale; this is a resolution/response
tradeoff, not a measured touchscreen latency or perfect finger reconstruction.
A new opposite report changes direction; a missing report does not.
DIRECT and STABILIZED both retain this cell-bound safety; STABILIZED keeps its
additional tracker on the regular trajectory, with less model noise at low
speeds. DIGITAL's near-zero fade now
finishes at 0.2% speed, instead of suppressing slow strokes up to 2% speed.
PHONO, PHONO II and PHONO III retain their signed, speed-dependent pickup response.

### Global Audio: scratch prediction

GLOBAL → AUDIO → ADVANCED AUDIO → SCRATCH PREDICTION is a saved global OFF/ON choice, default
OFF. Tap the card to toggle. Operator push enters value edit; clockwise selects
ON and counterclockwise OFF. Shift retains the same two choices. Shift+push
returns to item navigation; normal Settings exit paths remain available. The ?
button opens optional help without changing the choice. A change during a held
grip is shown as NEXT GRAB and takes effect on that deck's next initial contact;
adding or removing another finger does not relatch it.

ON is experimental: after three coherent, timely movement reports above 0.5x
speed, playback
can lead the rendered measured trajectory by up to 6 ms. The temporary offset
is capped at 20 ms of source audio, so very fast strokes can receive less than
6 ms of lead. No seek occurs on first touch. Measured travel, cues, transport,
release-speed fitting and queue timing are unchanged. Prediction withdraws at
stops/reversals and is reset on cancellation, input loss, camera reanchor or
source/head changes. Brief correction while the lead withdraws can change the
sound; physical feel has not yet been accepted.

FILE prediction stays in the current logical track and retained sample window,
including the first/last track and repeat instances. It cannot consume a queued
selection, advance tracks or wrap the playlist by itself. Actual measured
scratching retains normal traversal behavior. Missing track metadata disables
FILE prediction safely. LIVE prediction stays within retained/captured audio.
The setting applies to both independent decks and multi-finger grips, with
DIGITAL, PHONO, PHONO II or PHONO III pickup; shared Master/Phones and launcher recovery are unchanged.
Other-deck capture records the resulting rendered deck signal as before.

The 6 ms preset is an engineering choice, not a measured touchscreen delay or
a promise of 6 ms lower physical latency. Compare OFF and ON on the instrument
before drawing conclusions about feel. Native diagnostics expose the temporary
source-frame offset and requested/active policy separately from the measured
head position. No new physical shortcut is assigned.


### File loading and motor state

Loading a file or playlist, replacing it, restoring it or applying a prepared
track preserves the motor's current running/stopped state. A running motor
keeps running and a stopped motor stays stopped. The adoption uses the state
at that moment, so Play/Stop changes made during decoding or a held-record
wait are retained. The other deck is unaffected. Failed or superseded loads
do not restore an older transport state. A new playlist still cues its start;
repeat/order restaging and track selection retain their existing position rules.

### Finger-position cue placement

Press Record while touching the focused deck's vinyl to set the playback cue
and place its visual cue at that finger. A small ring marks the exact touched
radius even with RADIUS LOCK on. The first scratch marker aligns with
its angle. The marker follows the
source in both directions and returns to that angle when Preset recalls the cue.
The selected marker style/count stay unchanged; the cue ring is visible even
when decorative markers are hidden. With several contacts, the first finger
still touching that deck owns placement. Other fingers and the held grip stay
active. A suspended spindle contact sets the audio cue without placing a visual
marker because its angle is ambiguous.

With no vinyl contact, Record retains ordinary cue-set behavior. Shift+Record
clears both the audio cue and its visual placement for the active LIVE/FILE mode.
Each deck and mode has its own runtime cue placement; it is not saved across
reopening. Expired cues and replaced files invalidate the old marker. Browser
Record selection and guide preview retain their existing actions.

GLOBAL → DISPLAY → **FADER CUT CUE** (default ON, saved for both decks)
shows thick, outlined gain strips. Each strip uses its full width to show the
last 20% of crossfader gain: it shrinks toward silence and shifts through amber
and red. At zero, a bright **0% CUT** badge replaces the low-gain percentage.
Tiny nonzero gains read **<1%**. Contrast plates keep the feedback visible over
artwork when semi-transparent. Both strips follow the selected crossfader curve,
including SHARP cut lag. Physical-position/pickup markers stay above the strips.
OFF restores the original thin rails and constant-color percentages. Audio,
controls and touch-through are unchanged. Tap the card to toggle, or use
Operator value editing; ? explains the choice. Hiding FADER BAR hides the cue.

**OVERLAY OPACITY** now also controls button messages, encoder readouts,
source/route/curve previews, track previews, zoom-compensation feedback and file
loading banners. Text, borders and backing fade together: 100% is opaque and
0% hides these performance popups. Timed zoom feedback also retains its exit
fade. Track-neighbor rows retain their relative fading. Settings, browsers,
help and confirmation dialogs keep their normal readable appearance. Utility
RIGHT7 adjusts the shared opacity (Shift fine), including its own popup;
physical controls and preview/confirmation actions remain active when hidden.

Global DISPLAY / POPUP TIME selects SHORT, MEDIUM (default) or LONG for both decks.
Tap cycles the choice; Operator changes it discretely in edit mode. It is also
eligible as the remembered Settings shortcut. Durations, in seconds:

| Popup use | SHORT | MEDIUM | LONG |
| --- | ---: | ---: | ---: |
| Brief zoom-compensation feedback | 0.6 | 1.1 | 2 |
| Encoder values and button results | 0.8 | 1.4 | 2.5 |
| Detailed Settings value / queued-track feedback | 1.2 | 2 | 3.5 |
| Errors needing explanation | 2 | 3 | 5 |
| FILE track browsing preview | 3 | 5 | 8 |

The 400 ms Settings hold threshold stays fixed. Source-route timed application
and explicit Operator confirmation keep their existing timing. The DISPLAY
cards fit in seven compact rows while retaining the existing label/value font
sizes; hold hints remain suppressed inside Settings.


## Screen saver and brightness

Global Settings / DISPLAY opens a SCREEN SAVER subpage with ACTIVATE AFTER: OFF (default),
30 seconds, 1, 3, 5, 10, 15, 20 or 30 minutes. The choice is shared by both decks
and autosaved. Tap the card to cycle (wrapping to OFF). Operator push enters value editing;
turn Operator to choose a bounded earlier/later timeout; push again returns to
item navigation. Shift+push backs up one navigation level. Shift does not
change the discrete choices. Normal Settings category/item navigation,
exit paths and the last-setting shortcut apply. The fader retains its shared
mix/pickup role; other controls retain their existing Settings roles. No
confirmation dialog is needed. Reset All restores OFF. The Display page has a compact
SCREEN SAVER / current-timeout entry above its existing cards. Tap it or select
it with Operator and push to open the subpage; no timeout changes on entry.
The Display category remains highlighted. Tap < DISPLAY / BACK to return to
that entry. Shift+Operator push from timeout editing first returns to subpage
item navigation; another returns to Display with its Screen Saver entry focused.
Normal category navigation skips the subpage. Opening the subpage is not an
adjustable last-setting shortcut; ACTIVATE AFTER remains eligible. Existing
saved timeouts and previously saved Screen Saver page positions remain valid.
TYPE selects BLANK (default), BOUNCING VINYL or GAME OF LIFE. Tap or turn
Operator to cycle discretely, with or without Shift. Push enters/leaves editing;
Shift+push uses the parent navigation above. Type is global, autosaved, works
with the last-setting shortcut, and Reset All restores BLANK. The existing
timeout is independent of Type.

BLANK paints black. BOUNCING VINYL randomly selects one of three dedicated
small-label records per activation, independently of the decks, and spins at
exactly 33 RPM. It keeps that design until the saver next starts; consecutive
activations can pick the same design. The bounce is three times faster than
before: 66 horizontal / 42 vertical pixels per second. Reflections drift slowly
within ±2.6 degrees independently of record rotation. All sprites and the
reflection field are uploaded before audio starts; activation allocates no new
textures. GAME OF LIFE uses Conway
B3/S23 on a wrapping grid, refreshing dead or repeating patterns. Every type
leaves the LCD backlight on. Audio/capture and shared Master/Phones continue.
This saver does not power down the display or instrument; power savings have
not been measured. The Type description is visible below the cards and in ? help.

DIM LEDS applies during every saver: DISABLED (default) leaves normal brightness,
LEDS OFF sets the panel LED PWM duty to zero, LOW INTENSITY uses 25% of the normal
level and MEDIUM INTENSITY uses 50%. The normal level is retained; these choices
never brighten it or alter which lamps are logically lit. Tap or turn Operator
to cycle, with or without Shift. Push/Shift+push use normal subpage navigation.
Dim LEDs is global, autosaved and eligible for the last-setting shortcut;
Reset All restores DISABLED. The displayed LEDS OFF label distinguishes it
from DISABLED, which leaves normal brightness unchanged. Existing saved OFF
values remain compatible.

LED dimming requires the updated launcher capability. Cutglass requests a
temporary LED level through its existing input socket; it never writes PWM.
The launcher retains the normal raw duty, restores it on physical wake input,
app exit/disconnection and normal cleanup, and expires an unrefreshed request
after three seconds. Stale requests cannot undo a newer hardware wake. Persistent
brightness queries/preferences retain the normal level. Hardware errors appear
in Settings/status; unsupported launchers keep the normal LED brightness.
The saver lighting API controls LEDs only and cannot switch off the backlight.

Touch, a panel button/encoder or
meaningful fader/volume movement wakes the screen. The waking app input is
consumed; a waking touch/button stays blocked through its own release/cancel.
Use a fresh gesture to operate the app. Master/Phones continue to adjust shared
volume through the launcher, including while waking. Held touches/buttons
prevent sleep. Small ADC fluctuations and periodic brightness replies do not
reset the timer. Changing the timeout restarts the timer. Input loss cancels
wake captures and held-control tracking.

Tools brightness controls remain editable after failed/missing LED readback.
Failures retain the last known edit position; a retry is an explicit new edit,
not an automatic repeated hardware write. Failed/missing capabilities and lost
replies are queried again at most once every two seconds while idle. Saved
brightness is restored once each capability becomes available; a newer manual
edit takes precedence. Error cards distinguish unavailable readback from a
failed edit; the ? help Values line gives the launcher's reason. Status output
also includes brightness errors. Instrument-side protocol checks verified LED
PWM writes/readback, timeout, wake handling and persistence. Hand-operated
controls, visible LED illumination/flicker and audible continuity remain
unverified; see VALIDATION.md for the precise scope.


## USB headphone cue

USB PHONES OUTPUT defaults OFF. Tap to cycle OFF and detected USB playback
endpoints; the device name and USB connection path identify each choice.
Operator push enters value edit; turns cycle choices discretely in either
direction, with or without Shift. Push leaves edit; Shift+push goes back through
the standard Settings hierarchy. A saved disconnected device remains shown,
without redirecting cue to main or another device. Discovery refreshes once
per second outside rendering/audio. Moving an interface to another physical
port produces a new selectable connection. A hub can expose further devices.

PHONES SOURCE defaults MAIN; tap or turn Operator in value edit to cycle MAIN,
DECK 1 and DECK 2. Utility RIGHT1 edits this same saved global choice directly
and shows feedback. Shift+RIGHT1 is unassigned; use Shift+Operator for recording input.
The DJ EQ bank remains High/Mid/Low/Trim in deck columns. TOP5 remains the
focused deck vinyl trim, with Shift fine adjustment. Cue selection and output
are independent of deck focus and CAMERA LINK. A deck can cue while its main
crossfader gain is zero; stopped playback still produces the deck's stopped
signal. Cueing an arbitrary unloaded file is not added by this feature.

The Phones knob uses the launcher's shared ADC readings to control USB cue
level with its existing cubic taper; no competing panel/mixer owner is added.
Onboard headphones retain their shared-main behavior. The Master knob changes
onboard main; USB cue bypasses its attenuation. Device-side headphone volume
still applies. Missing launcher volume state mutes USB cue. Settings, browsers,
dialogs, the guide and its LIVE CONTROLS OFF gate leave Phones/Master available.
The settings-hold shortcut can edit all three cue choices through the same handlers.
Normal modal encoder overrides remain in force; recovery gestures are unchanged.

USB PHONES BUFFER defaults FAST; tap or turn Operator in value edit to cycle
FAST / ROBUST, discretely in either direction with or without Shift. Push
leaves edit; Shift+push follows the normal Settings back path. This saved global
choice briefly reopens cue only; main/capture continue. FAST requests smaller
buffers to reduce latency. ROBUST adds buffering for difficult USB devices.
The Audio footer and help warn that USB phones can lag main in LIVE and FILE.
Independent outputs are not sample-synchronized, and device processing can add
delay; listening to both copies together may sound like an echo or comb filter.

The Global AUDIO footer/help shows USB cue connection status. Separate native
status counters cover delivered frames, xruns, queue overflow resets,
starvation, queue fill, drift ratio and actual PCM buffer/period/delay where
available. Source changes are blended, cue peaks protected and volume ramped;
reconnect reprimes/fades fresh audio. These mechanisms do not certify physical
latency, analog isolation or listening quality. See [USB cue setup and evidence](USB_HEADPHONE_CUE.md).

## Evidence and maintenance

This reference was checked against `app/session_controls.py`, `app/controls.py`,
`app/file_browser.py`, `app/geometry.py`, `app/session_app.py`,
`app/control_guide.py` and the Settings
labels. Source behavior can be more permissive than a modal-looking screen;
retain the documented global controls unless implementing an explicit change.
Manual physical confirmation remains scoped to the observations in
[VALIDATION.md](VALIDATION.md). Page and mapping changes must update this
reference and the consolidated [roadmap/handoff](ROADMAP.md) in the same commit.
