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
| Operator turn, FILE | While any input chooser is visible, plain turn continues selecting inputs; it becomes persistent until confirmation. Otherwise turn clockwise past the last track to preview the first, or counterclockwise past the first to preview the last. Selection wraps in playlist order regardless of repeat mode. Turning never seeks or queues a track. Up to five fading rows show neighbors and playing/queued tracks. Preset cancels. The preview shows its idle timeout (3, 5 or 8 seconds for SHORT, MEDIUM or LONG). Choices remain discrete without acceleration. In LIVE, plain turn does nothing. |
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

### View and panel transitions

WIN and FIL move to each deck's saved framing. MIX brings both decks into
equal halves of the screen. Each move takes 240 ms. Switch again mid-move
to continue from the current view. Changing focus alone is immediate.
Touches follow the visible record. Keeping a finger still while the camera
moves adds no scratch travel.

The guide slides from the left, Settings from the right and Files from above.
They open in 200 ms and close in 180 ms, with a matching fade to black behind
the panel. Switch panels and the background stays dark. Reverse a slide and
it continues smoothly from where it is.

**Wait for the panel to settle before tapping.** If you touch during a slide,
lift that finger and tap again. You can still use the panel buttons and
release an existing hold. Losing input clears all pending touches. On systems
without slide support, menus open immediately and accept touches right away.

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

## Shared encoder zero/default holds

Turn the pitch knob through zero. The pitch lands on 0% and stays there
for two more clicks in the same direction. **The third click moves on.**
To move away sooner, reverse direction or pause for more than 0.6 seconds.
If you start at zero, the first click moves immediately.

The same hold applies at the values below. It works in both encoder banks,
on the top row, in Settings and camera editors, and with SETTINGS + Operator.
Shift fine adjustment follows the same rule. Fast turns count every click.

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

Touching a value to edit it releases its hold. Other knobs keep their
own holds. Changing the target or deck, or losing input, clears stale holds.
At a range limit such as 100% zoom, turn back one click to move away.

These holds are on trial. They skip slipmat friction, other waveform window
sizes, tracks, sources, menu choices, Master, Phones and the physical fader.

## Tap Tempo and readable BPM field

Turn on GLOBAL / MONITORS / BEAT COUNTERS for Tap Tempo. The BPM card
sits below the top strip on the focused side and names the deck and mode
(AUTO or TAP). It stays visible with transparent or hidden monitors and
hidden bars. Each waveform shows its own deck’s tempo or status. Touch
passes through to the record. NO BPM means NO ESTIMATE and NO FEED
means CHECK INPUT.

**FILE** can scan with the motor off. Check the BPM card or Guide.

- **WAITING** means the scan is queued.
- **SCANNING** means Cutglass is still checking the track. Any BPM shown can change or disappear. The scan can pause briefly to protect playback.
- **RETRYING** means a scan failed. Cutglass tries again automatically.
- **NO ESTIMATE** means the scan finished without finding a clear beat. Tap the beat yourself.
- **TOO SHORT** means the track is under four seconds. Tap the beat or loop it with SINGLE repeat. ALL repeat also works with a one-track playlist.

**LIVE** shows LISTENING while checking the beat and CHECK INPUT if audio
stops arriving. A deck fed by the other deck follows its status and both
decks’ speeds. Pitch and RPM update BPM immediately. Bends and scratches
leave it alone.

### Set the BPM by ear

Tap and release the BPM card. This cancels source and track previews and
pending touches outside performance controls. Compare the active tempo,
the automatic estimate and your draft on the panel.

1. Tap the pad or push Operator on each beat. Two taps give a first estimate.
2. Keep tapping for at least four beats. If you see KEEP A STEADY BEAT, continue until READY TO USE appears.
3. Choose USE TAPPED BPM. Playback speed stays the same.

Cutglass uses up to 12 intervals to reduce the effect of early or late
taps. It can ignore an isolated mistake or correct a missed beat. Taps
less than 160 ms apart count once. A gap over three seconds starts a new
run. The range is 30–300 BPM. After four taps, if all intervals are too
short or all are too long, the pad suggests tapping slower or faster.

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

### How AUTO follows the source

The counter takes the source tempo and adjusts it for pitch and RPM.
Scratching, braking or holding the record leaves that reading alone.
An input from the other deck follows its source, pitch and RPM.
The counter never synchronizes the decks.

**LIVE** needs at least 2.5 seconds of steady beats for its first reading.
After that, a brief dropout or a stray half-time beat rarely changes the number.

| What changes | When the reading changes |
| --- | --- |
| Small drift | After 8 steady seconds or more, by up to 0.08 BPM per second |
| Clear tempo change | After at least 5 steady seconds |
| Half or double tempo | After at least 16 steady seconds |
| Weak or missing beats | The last reading expires after 30 seconds |
| Different input or mode | The LIVE estimate resets |

**FILE** scans the track in 16-second sections. An early reading can change
as the scan progresses. Cutglass saves the final BPM
for next time. If the beat stays unclear, the field can remain blank.

## Settings: GLOBAL, DECK 1 and DECK 2

Press **Menu** to open Settings. Tap GLOBAL for shared preferences or DECK 1
or DECK 2 for that deck's categories. Each card shows what it affects.
GLOBAL keeps deck focus. Changing decks never copies settings.

Hold Menu and press WIN or FIL to open that deck's settings. From GLOBAL this
opens the deck area. From a deck page it keeps your cursor and edit level.
Release Menu to leave Settings open. Shift+WIN or Shift+FIL keeps the current
category, cursor and edit level, even in GLOBAL, where only encoder focus changes.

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

Preferences save automatically. Reopen Cutglass to apply AUDIO BUFFER.
Review COPY VINYL SETUP before applying it. Settings hides performance bars.
The top and right encoders keep their assignments and deck focus. The fader
keeps pickup and leaves the menu cursor alone. Master and Phones stay active.

### GLOBAL categories

| Category | Cards and actions |
| --- | --- |
| DISPLAY / Appearance | SCHEME changes both decks and keeps their separate labels. ALWAYS BLACK VINYL darkens both pressings without changing the labels or grooves. Turn it off to restore each deck's color. EMBER uses yellow for Deck 1 and red for Deck 2. |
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

Cutglass automatically saves both decks’ settings, playlists, source choices,
camera framing, presets, touch regions, markers, BPM visibility, palettes and
black vinyl override. It also saves monitor layout, gain, window and links,
overlays, bars, encoder bank, EQ type, mixer levels, fader curve and cut lag,
audio buffer, calibration and brightness. It checks input routes on startup.
Motor state, held gestures and guide inspection clear on exit.

**Lower Master before opening Cutglass.** Deck 1 starts with its motor on,
so a saved playlist can play as soon as it loads. Deck 2 starts stopped.
Play toggles the focused motor even while a file loads.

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

While **READING FOLDER** is visible, **PARENT** or **..** can take you back
without clearing your selection. If you see **FOLDER UNAVAILABLE**, check
the drive. For **FOLDER CHANGED**, go up and choose the folder again from
the refreshed list. **ACCESS DENIED** means you need a readable folder.

| Control | Function |
| --- | --- |
| Operator turn | Move through entries, then the visible footer/header actions: in FILES, PARENT / SELECT ALL / CLEAR SELECTION / LOAD / CLOSE / FILES / BOOKMARKS / ADD BOOKMARK / SEARCH. Results omit ADD BOOKMARK. In BOOKMARKS, OPEN / DELETE BOOKMARK / FILES / BOOKMARKS / SEARCH. Navigation stops at list ends. |
| Operator push | Enter a directory, open a bookmark, toggle a file in the pending selection, or execute the focused action. |
| Shift+Operator push | On a bookmark row, ask to delete the highlighted bookmark. On OPEN/DELETE BOOKMARK, execute that action. On focused FILES/BOOKMARKS/ADD BOOKMARK/SEARCH, use their action below; on LOAD, APPEND. Otherwise parent directory, stopping at `/media`. |
| Record | Toggle the highlighted file; no cue is set here. |
| Shift+Record | Clear the owning deck's current LIVE/FILE cue. |
| Preset | In FILES or search results, LOAD replaces the playlist; Shift+Preset appends. May open confirmation. Ignored in BOOKMARKS. |
| MAC | Release to close and return to the opening view. Hold MAC and press WIN or FIL to retarget the browser without closing. The folder, cursor and pending selection follow the deck as with Shift+WIN/FIL. |
| Shift+MAC | Cycle shared PLAYBACK POLICY through all nine order/repeat combinations, retaining view, folder, pending selection and target deck. The header shows the selected mode and WAIT/ERROR while applicable. Duplicate held presses do not advance twice; releasing Shift first cannot open/close the browser. Confirmations block it. This replaces the former target-deck toggle. |
| Menu | Open Settings; Shift+Menu exports capture. |
| WIN / FIL / MIX | Return to the respective performance view. |
| Shift+WIN / Shift+FIL | Target Deck 1 / Deck 2 while staying in the browser. Preserve the current folder, FILES/BOOKMARKS view, cursor/scroll and ordered pending selection; the pending files move to the new target. The next LOAD/APPEND affects that deck only. Selecting the already targeted deck is a no-op. Switching cancels confirmations and held browser actions; a stale release cannot load or toggle a source. Cameras, playback, playlists and parameters are not edited. |
| ENV / MOD / FX / EQ / Play | Retain normal performance actions and modifiers. |
| TOP1–TOP5 / RIGHT1–RIGHT8 / fader / Phones / Master | Retain normal assignments. |
| Touch directory/file/bookmark | Enter / toggle / open on release inside the row. Shift+touch a bookmark asks to delete its shortcut. Drag up or down to scroll by rows. Releasing a drag selects nothing. A tap also cancels if another finger or Operator has moved the entry out of that row. |
| Touch action | Highlight while held; activate on release inside. Leaving the button removes the highlight; re-entering restores it. Cancel never activates. |

**Search the current folder.** Choose SEARCH and type part of a filename
on the US QWERTY keyboard. The path above the keys shows where the search
starts. It includes that folder and its subfolders, skips hidden items and
symlinks, and matches supported audio filenames including extensions without
regard to case. From BOOKMARKS it uses the current FILES folder. Open a
bookmark first to search there.

Search from `/media` to include internal storage and all mounted USB drives.
From `/media/internal` only internal files appear. From a USB folder only that
folder and its descendants appear. Search again to refresh the list.

Tap either on-screen SHIFT for the next symbol, SPACE for a space, BACK to
erase one character or CLEAR to erase the query. ENTER, SEARCH or Operator
push runs a nonblank query (up to 80 characters). CANCEL or Shift+push
returns to the previous list without changing it. Operator turns, Record and
Preset with or without Shift are ignored while typing. Other panel controls
retain their browser actions above, including MAC to close. Changing the
target deck carries the draft, results and selection and cancels held keys.

During a scan, tap CANCEL SEARCH or turn Operator to the last action and
push with or without Shift. The browser returns to the original folder and
keeps your selection. A pending drive read may delay refreshing that folder.
Late results are discarded.

The temporary results folder shows each file's source folder. Select, load
and append as in FILES. SELECT ALL adds all matches to the pending selection.
SEARCH edits the query. FILES, PARENT, `..` or Shift+push on a result returns
to the original folder, even during a scan. Switching lists preserves the
pending selection. Results cannot be bookmarked and no folder is written.

**Switch lists.** The browser opens in FILES. The underline marks the active
list. Tap BOOKMARKS for saved folders or FILES for the current folder.
Tapping the active tab keeps your place. Holding Shift leaves both labels
unchanged. Turn Operator past the bottom actions to reach the top buttons.

**Save a folder.** In FILES, choose ADD BOOKMARK. Each folder appears once.
Both decks share the list in the order you added folders. Cutglass saves it
automatically and keeps it when you reset sound or display settings.

**Return to a folder.** In BOOKMARKS, tap a row or choose OPEN to return to
FILES with your selection intact. Check the path if two folders have the same
name. The highlighted folder stays visible while you turn to an action.
Release Operator on the same action and bookmark or the push cancels.
The only bottom actions here are OPEN and DELETE BOOKMARK. Both do nothing
on an empty list. MAC closes the browser.

**Remove a shortcut.** Choose DELETE BOOKMARK, hold Shift and tap a row or
BOOKMARKS, or press Shift+Operator on a row. In FILES, Shift changes ADD BOOKMARK
to REMOVE BOOKMARK for the current folder. Cutglass always asks first, even
with ASK BEFORE LOAD off. Check the path. Turn Operator from NO to YES and
push, or tap YES. Only the shortcut disappears. Files and playlists stay intact.
NO, Menu, Shift+push, input loss or a view or deck change cancels. The path
stays fixed during confirmation. The list refreshes after removal.

**Missing drive.** An unavailable folder stays listed. Reconnect and retry or
remove the shortcut. Each open checks that the folder is still inside
`/media`, even if a link changed. Switching the target deck keeps the list,
cursor and pending selection. Switching lists or removing a shortcut cancels
other pending gestures. Cutglass remembers the row and Shift state from
press time, even if you release Shift first.

The stripe on the left marks the row under Operator control. Read the hint
below the list before pushing. Hold Shift to see what the next Shift+push
will do. A number beside a file shows when you selected it. REVERSE and
RANDOM can play those files in a different order.

Long names show both ends so you can distinguish takes and mixes. Links
to the same file or folder appear once per folder under the target name.
If you move to a footer action while a folder loads, it stays focused when
the rows appear.

SELECT ALL keeps your existing choices and adds the remaining supported files
in this folder in the order shown. CLEAR SELECTION deselects pending files without changing the existing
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

### File loading and motor state

Loading a file or playlist, replacing it, restoring it or applying a prepared
track preserves the motor's current running/stopped state. A running motor
keeps running and a stopped motor stays stopped. The adoption uses the state
at that moment, so Play/Stop changes made during decoding or a held-record
wait are retained. The other deck is unaffected. Failed or superseded loads
do not restore an older transport state. A new playlist still cues its start;
repeat/order restaging and track selection retain their existing position rules.

## Display feedback and fader pickup

### Top-row result messages

GLOBAL → DISPLAY → BUTTON POPUPS shows brief results for top-row actions
and audio exports. Turn it off to hide these messages. The controls still work.

| Action | Feedback |
| --- | --- |
| WIN, FIL or MIX | New view. MIX+WIN or MIX+FIL shows focus. Shift+WIN or Shift+FIL in a single view shows the camera reset. |
| ENV or Shift+ENV | Pitch reset or new RPM, with the affected deck |
| MOD | Zoom compensation and any pending change. This message has its own timer and works even with BUTTON POPUPS off. |
| FX or EQ | Camera link or the active encoder bank (DJ EQ or UTILITY) |
| Shift+MAC | Playback policy in the browser header or a brief value elsewhere |
| Shift+MIX | Guide state |

Menu clears the previous message. Menu and plain MAC open or close their
panels without a popup. View and guide changes report on press. Release
actions report on release, using the deck and modifier from the press.
Inspecting the guide or attempting an unavailable action gives no result
message. Touches pass through the messages.

### Panel lights

WIN and FIL show the focused deck. MIX lights in combined view or with the
guide open. Menu lights in Settings. MAC and Preset light in Files.

Play shows the motor state and Record shows a valid cue. ENV lights for
nonzero pitch, MOD for active zoom compensation, FX for linked cameras and
EQ for the DJ EQ bank. Shift lights while held.

### Physical fader and pickup

**FADER** and the handle show where the physical fader is. **PICKUP** and
a thin mark show the saved mix. Move the fader to or across the mark to take
control. Until then, the saved mix stays in effect, even when Cutglass first
reads the fader after opening. Small fluctuations are filtered out.
**FADER --** means there is no position yet, so the handle stays hidden.

### Fader cut cue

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

### Overlay opacity and popup time

**OVERLAY OPACITY** fades the monitors, bars and encoder panel together with button messages, encoder readouts,
source/route/curve previews, track previews, zoom-compensation feedback and file
loading banners. Text, borders and backing fade together: 100% is opaque and
0% hides these performance popups. Timed zoom feedback also retains its exit
fade. Track-neighbor rows retain their relative fading. Settings, browsers,
help and confirmation dialogs keep their normal readable appearance. Utility
RIGHT7 adjusts the shared opacity (Shift fine), including its own popup;
physical controls and preview/confirmation actions remain active when hidden.

Global DISPLAY / POPUP TIME selects SHORT, MEDIUM (default) or LONG for both decks.
Tap to cycle the choice. Operator changes it discretely in edit mode. It is also
eligible as the remembered Settings shortcut. The table shows seconds.

| Popup use | SHORT | MEDIUM | LONG |
| --- | ---: | ---: | ---: |
| Brief zoom-compensation feedback | 0.6 | 1.1 | 2 |
| Encoder values and button results | 0.8 | 1.4 | 2.5 |
| Detailed Settings value / queued-track feedback | 1.2 | 2 | 3.5 |
| Errors needing explanation | 2 | 3 | 5 |
| FILE track browsing preview | 3 | 5 | 8 |

The 400 ms Settings hold threshold stays fixed. Source-route timed application The popup setting
leaves source changes and Operator confirmation timing alone.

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

## Scratch response and zoom compensation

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

With compensation OFF, Cutglass checks for a sudden jump as you lift.
If you spin forward, pull back briefly and lift, a stray forward jump can
otherwise send the record spinning forward again. Cutglass ignores an
unsupported jump at lift and excludes recent spikes from the release speed.
Only movement since the last clear reversal or stop can support a fast flick.
A sustained fast spin still works. A very short flick can resemble touch noise.

This check applies to a single finger and to the final lift of a shared grip.
Other fingers stay active when you lift one. Compensation ON keeps its
usual release behavior.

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

### Scratch guide and zoom feedback

GLOBAL → DISPLAY → SCRATCH GUIDE (default ON) controls read-only feedback for
both decks. Held fingers show contact squares, spindle spokes and center holds,
including beyond the rim. A faint circular arc at each active contact's radius
shows its rotational path, with the same appearance whether zoom compensation
is ON or OFF. Changing compensation shows a message beneath the top
bar for 0.6, 1.1 or 2 seconds, depending on POPUP TIME. It fades over the
last 0.25 seconds. It identifies the deck
and active ON/OFF state; a held grip adds the requested state and NEXT GRAB.
MOD's LED continues to show the active state. Repeated toggles replace the
message and restart its timer. This feedback remains available with SCRATCH
GUIDE or BUTTON POPUPS hidden. Settings uses the value card; no delayed hint
appears on returning to performance. These overlays never capture touch.

### Radius lock and spindle guard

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
grip remain independent.

### At the ends of a file

At the beginning/end of FILE content, outward motion holds the audio head at
that limit. The held curve uses the reachable point to calculate speed, avoiding
false speed spikes at a clipped boundary. Moving inward resumes immediately.
A captured finger may still move beyond the drawn record rim; screen capture
and the available audio timeline are independent limits.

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

### Slow scratching

All four pickups follow the timing of individual touch steps, even when
they arrive more than 50 ms apart. On a slow, steady stroke with sparse
updates, Cutglass starts smoothing speed after 300 ms in one direction.
This can make acceleration feel slightly slower. When the reports stop,
the record can coast only to the edge of the last reported touch cell.
A step in the opposite direction reverses the stroke.

DIRECT and STABILIZED both respect that limit. STABILIZED adds filtering
to reduce low-speed jitter. The smoothing interval is about 100 ms.
DIGITAL fades to silence near a stop, reaching full response at 0.2% speed.
PHONO, PHONO II and PHONO III respond to both speed and direction.

### Hand-follow comparison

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

## Advanced audio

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

The 6 ms limit describes how far playback can lead a stroke. Actual touch
latency depends on the instrument. Compare the sound and feel of the same
stroke with prediction off and on. There is no dedicated panel shortcut.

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

Wake the screen by touching it, pressing a button, turning an encoder or
moving the fader or a volume control. Release the waking button or finger
before trying again. The first turn wakes the screen without editing.
Master and Phones still adjust shared volume. The mix stays fixed while
asleep. If the fader wakes the screen, cross the saved mix to take control
again on either deck.

Held touches and buttons prevent sleep. Small analog fluctuations and brightness
replies leave the timer alone. Changing the timeout restarts it. Losing input
clears held controls and wake gestures.

If brightness readback fails, Tools keeps the last value editable. Tap **?**
for the launcher's reason. Error cards distinguish a failed edit from missing
readback. Status also lists errors. Edit again to retry a write. While idle,
Cutglass checks for missing capabilities or replies at most every two seconds.
When support returns, it restores saved brightness once unless you edited it.

[Instrument checks](VALIDATION.md) covered LED duty, readback, timeout, wake
and persistence. Hand operation, visible brightness, flicker and listening
still need confirmation.

## USB headphone cue

To hear a deck before bringing it into the mix, start it with its crossfader
gain at zero. In GLOBAL → AUDIO, choose your **USB PHONES OUTPUT**, then
set **PHONES SOURCE** to that deck. Turn Phones to set the listening level.
Check the AUDIO footer for connection status.

| Setting | What to choose |
| --- | --- |
| USB PHONES OUTPUT | OFF (default) or a detected USB output. Match the device name and USB port. A disconnected choice stays selected. Reconnect it or select another output. |
| PHONES SOURCE | MAIN (default) follows the crossfade before Master. DECK 1 and DECK 2 let you hear that deck after EQ and trim, even with its fader gain at zero. A stopped deck stays stopped. |
| USB PHONES BUFFER | Start with FAST (default) for less delay. Try ROBUST for dropouts. Changing this briefly restarts USB monitoring while main output and capture continue. |

All three settings are shared and saved. Tap to cycle, or push Operator,
turn either way and push again to finish. Shift keeps the same choices.
Shift+push goes back. The Settings hold shortcut works for all three.

**While mixing**, turn Utility RIGHT1 to change PHONES SOURCE independently
of focus or Camera Link. Shift+RIGHT1 is unused. Shift+Operator selects
recording input. DJ EQ keeps its usual controls and TOP5 still trims the
focused deck, with Shift for fine adjustment.

Phones controls USB cue level even in menus and with LIVE CONTROLS off.
Master changes the onboard main mix. The onboard headphones still follow
that mix. The USB device's own volume also matters. If Cutglass loses the
launcher's volume reading, USB cue mutes.

Cutglass checks USB ports every second. A different port creates a new choice.
Hubs can add outputs. Reconnecting fades audio in. Source changes blend with
peak protection active. USB audio can lag main in LIVE and FILE. Hearing both
can produce an echo. See [USB cue setup](USB_HEADPHONE_CUE.md) and [physical checks](VALIDATION.md).
