# Cutglass control reference

This document covers the current source, including the combined-view overlay
transparency fix. It describes implemented behavior, not a claim that every
mapping has received manual physical acceptance. See [ROADMAP.md](ROADMAP.md)
for installation and validation status. Update this document whenever controls,
pages, focus rules, modifiers or dialogs change.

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

Shift gives fine adjustment on all eight EQ controls, with acceleration disabled. All six band controls land exactly at 0 dB when a turn crosses neutral, in normal or fine mode. The next detent moves away normally; trim similarly lands at unity. Deck ownership follows
the columns, independent of selected deck/view. EQ toggles to the utility
bank below and turns its lamp off; normal and Shift utility assignments return
unchanged. A touch-through legend shows the active bank, labels and EQ values.
The selected bank and parameter positions persist when reopening. New settings default to DJ EQ.

Utility bank:

| Physical row | Left encoder | Right encoder |
| --- | --- | --- |
| 1 | RIGHT1: input gain; Shift: input source | RIGHT2: crossfader curve |
| 2 | RIGHT3: PAN X; Shift: PAN Y | RIGHT4: zoom; Shift: overlay opacity |
| 3 | RIGHT5: free | RIGHT6: SLIP |
| 4 | RIGHT7: scope gain | RIGHT8: scope window |

Operator is the encoder beside the physical fader and has a push switch. The
other encoders have no supported push function. Printed FX/EQ/Menu correspond
to the input names EFX/PEQ/SETTINGS. The bottom buttons are Shift, Record, Play,
Preset and Menu.

Unless a page override below says otherwise:

- Controls edit the focused deck. Touching the other record, rim or pitch fader
  does not select it for encoders. Use WIN/FIL or its deck badge to select it.
- Clockwise increases continuous values; discrete selectors move to the next
  choice, subject to the exceptions listed below. INVERT PAN reverses pan.
- Shift halves continuous encoder travel and disables acceleration, except Shift+PAN selects the vertical axis with the same moderate response as horizontal pan. Crossed
  neutral values such as zero pitch, unity and 100% zoom land exactly. Discrete
  choices do not acquire a finer intermediate value.
- WIN/FIL/MIX/MAC and Record act on press. Other button actions act on release
  using the Shift state and owning deck captured at press time. Shift+Record
  clears the owning deck’s current LIVE/FILE cue without changing playback.
- The physical fader normally controls the global Deck 1/Deck 2 crossfade, including
  Settings, browser, marker chooser, calibration and load confirmation. The
  performance guide blocks crossfade edits while LIVE CONTROLS is OFF.
  Left favors Deck 1; right favors Deck 2. Pickup waits for the physical position
  to reach/cross the saved target before applying movement. BLEND has both
  branches at full fader gain in the center; SHARP uses the configured cut lag. EQUAL POWER has −3 dB per deck at center; LINEAR has −6 dB per deck. The graph shows both gains and current position.
- Phones and Master remain shared listening-volume controls on every page.
  Phones changes level, not an independent headphone cue source.
- PLAY+PRESET is reserved for launcher recovery; adding Shift returns to the
  stock synth. App transport actions are suppressed when that chord is consumed.
- Input loss cancels captures and held actions. Touch buttons normally commit
  on release inside their target; sliding out or cancelling prevents activation.

## Performance: Deck 1, Deck 2 and combined view

All three performance views use the same mappings. Combined view uses equal
512-pixel halves with the divider fixed at screen center (x=512); meter docks
overlay those halves and never move the split. In combined view camera
edits use the focused table's saved combined framing. FX toggles CAMERA LINK:
lit links absolute camera values to the other deck in the same view family;
unlit allows independent edits. Combined and single-view cameras stay separate.
Sound, sources, record size and scratch mapping remain independent.

| Encoder | Function |
| --- | --- |
| TOP1 | PITCH: relative speed within this deck's ±8% or ±10% range. |
| TOP2 | SPEED: clockwise selects 45 RPM; counterclockwise selects 33⅓ RPM. |
| TOP3 | STARTUP: motor startup time, 0.1–2 seconds. |
| TOP4 | BRAKE: stopping time, 0.05–2 seconds. |
| TOP5 | LEVEL: vinyl trim, 0–100%, before the global mix. |
| RIGHT1 (utility) | INPUT GAIN: 0–4× for newly captured audio. Shift selects INPUT SOURCE instead; use Settings value editing + Shift for fine gain editing. |
| Shift+RIGHT1 (utility) | Preview analog / USB / other deck / FILE. The last choice applies after the source popup expires (normally 1.4 seconds); no push is needed. Invalid feedback routes leave the valid input unchanged. FILE opens the browser if no playlist exists. |
| RIGHT2 (utility) | Cycle BLEND / SHARP / EQUAL POWER / LINEAR; Shift retains discrete selection. Shared across decks, with a gain-curve graph. |
| RIGHT3 | PAN: horizontal normally; Shift pans vertically. Both use moderate acceleration and 1.25–2.5% viewport steps. INVERT PAN reverses both axes. |
| RIGHT5 | Free in the utility bank; Deck 1 Low in the DJ EQ bank. |
| RIGHT4 | VINYL ZOOM: 5–400%; 100% is calibrated actual size. Smaller proportional steps with acceleration capped at 2×. Shift adjusts OVERLAY OPACITY (0–100%) instead. |
| RIGHT6 | SLIP: modeled slipmat friction, 0.01–0.35. Shift gives fine adjustment. Higher grip couples record and platter more strongly. |
| RIGHT7 | SCOPE GAIN: waveform display amplitude, 0.25–8×; no audio gain change. |
| RIGHT8 | SCOPE WINDOW: 128–65,536 frames; no audio-time or playback change. |
| Operator turn, LIVE or FILE | Preview analog / USB / other deck / FILE for this deck. Shift turns remain discrete. Waiting never applies it. |
| Shift+Operator turn, FILE | Select a track silently; turning does not seek. The preview waits indefinitely for push. |
| Operator push, LIVE or FILE | Confirm the input or FILE-track preview selected before the push. With no preview, do nothing. Track confirmation preserves Play state and works after releasing Shift. |
| Shift+Operator push | Confirm a pending FILE track; otherwise toggle LIVE/FILE and open the browser if needed. |

| Button | Normal | With Shift |
| --- | --- | --- |
| WIN | Select Deck 1 view/focus. | Combined: focus Deck 1, retain both tables. Single view: select Deck 1 and reset its camera. |
| FIL | Select Deck 2 view/focus. | Combined: focus Deck 2, retain both tables. Single view: select Deck 2 and reset its camera. |
| MIX | Show both tables; pressing again while already combined toggles encoder focus. | Same. |
| ENV | Toggle 33⅓ / 45 RPM once on release. | Same toggle. |
| MOD | Reset pitch to zero; lit when pitch is nonzero, off at zero. | Same. |
| FX | Toggle CAMERA LINK linking; lit means linked absolute layout edits within this view family. | Same. |
| EQ | Toggle DJ EQ / utility bank. Lit means EQ; new settings default to DJ EQ/lit; the saved bank is restored on reopening. | Same. |
| MAC | Open or close the contextual control guide. Starts in inspection mode. | Same. |
| Record | Set the focused deck's cue; capture continues. | Clear this deck's current LIVE/FILE cue; other mode's bookmark remains. |
| Play | Toggle the focused motor. | LIVE: jump live; FILE: return to virtual-record start without replacing the saved cue. Preserve motor state. |
| Preset | Recall the focused deck's cue if valid. | Open the file browser. |
| Menu | Open Settings. | Export up to the latest 30 seconds of the focused deck's captured history to `data/capture-deck1.wav` or `data/capture-deck2.wav`. |

Touch the vinyl to hold/scratch it; independent fingers keep the record held
until the last one releases. Drag its metal rim to influence the platter
separately. Hold FWD/REV pads for signed platter pressure; these are custom
hand controls. Drag the chassis pitch fader to set pitch directly. The global
fader readout and waveform lanes are read-only: contacts pass through to the
underlying deck. Use Settings → CAMERA → RESET VIEW to restore framing. Drag a top parameter
vertically to edit it; SPEED selects between its two RPM values. Tap a deck
badge to select it without grabbing the vinyl.

Performance Operator input previews persist until push in LIVE and FILE. Deck changes, leaving performance, input loss cancel them. A delayed LIVE/FILE report clears stale track drafts while preserving a newer input preview. A turn during a held push requires a fresh push; the release cannot confirm a newer choice. A FILE deck may feed the other deck despite reciprocal background capture. Both LIVE decks cannot feed each other; the last required FILE head cannot return to LIVE until an input changes. Invalid input choices leave the active route unchanged. Utility Shift+RIGHT1 retains its timed preview workflow. FX controls visual linking; select an input with Operator to leave FILE.

Cue positions appear as solid CUE lines in both horizontal and vertical source monitors, with directional edge flags when outside the window. Expired or cleared cues disappear. FILE playlists show dashed track boundaries and T1/T2 labels, LOOP for single-track repeats and END at the finite end; dense boundaries are reduced to readable screen bins. These marks do not alter the vinyl artwork. Operator and crossfader popups share four choice cards: active input and pending input have distinct indicators, and curve graphs retain their proportions.

## Settings: shared navigation on all eight pages

Menu opens/closes Settings; MAC opens/closes the guide. Shift+WIN/FIL changes the focused deck while
retaining category, item and edit context. Unshifted WIN/FIL and MIX return to
their performance views. The remaining panel buttons retain the performance
table's transport, cue, RPM, source and export actions. Shift+Preset opens the
browser and remembers Settings as its return page; MAC toggles panel Help.

Top and right encoders retain their performance assignments on every ordinary
Settings page. They can change a parameter outside the visible category and
change Operator focus. The exceptions are calibration, marker chooser and load
confirmation below. The physical fader and shared volumes remain active.

| Settings level | Operator turn | Operator push | Shift+Operator push |
| --- | --- | --- | --- |
| Categories | Select INPUT / VINYL / MIXER / DISPLAY / MONITORS / CAMERA / FILES / TOOLS. | Enter the selected category's item list. | Close Settings. |
| Items | Select a card in on-screen reading order. Shift+turn fine-edits the focused numeric card without entering value editing. | Enter value editing, or open/execute an action card. | Return to category selection. |
| Value editing | Edit the focused card as listed below. | Finish editing and return to Items; SELECTED TRACK instead cues its selected track and stays editable. | Return to Items. |

Shift+Operator turn halves numeric travel and disables acceleration in Items
and Value editing. In Categories and on nonnumeric Items, it retains navigation.
Shift+Operator push always retains its parent/back action.

Entering an ordinary value editor does not itself toggle the value. Turn
Operator to change it. Values apply as edited; leaving editing is not a
separate save/apply step. Exceptions are staged file changes, reopen-to-apply
audio buffering and the marker chooser's draft selection.

Touch a category to enter its cards. Tap choice/toggle cards to cycle or toggle
them. Drag numeric cards horizontally to edit; zoom/scope gain/window use
proportional scaling. Tap action cards to run them. Touching a card puts it into
edit focus. Calibration is under TOOLS; the old category-list shortcut is removed.

For boolean cards below, Operator clockwise selects ON and counterclockwise
OFF. Enum selectors cycle unless the row specifies directional selection.

### INPUT

| Card | Operator in value editing / action |
| --- | --- |
| INPUT SOURCE | Cycle source preview; applies after the transient source popup expires, like Shift+RIGHT1. |
| INPUT GAIN | Adjust 0–4× for new capture. |
| AUDIO BUFFER | Choose 6 / 12 / 20 ms, stopping at the ends. Save the choice now; reopen the app to apply. |
| VINYL SOURCE | Clockwise requests FILE, counterclockwise LIVE. Tapping toggles. FILE without a playlist opens the browser. |
| PLAYLIST | Push or tap opens the ordered file browser. Turning this action card does nothing. |
| SOURCE TO LIVE | ON/OFF. After an input change, ON requests fresh-source LIVE playback when ready/released; FILE position is preserved. |

### VINYL

| Card | Operator in value editing / action |
| --- | --- |
| PICKUP | Clockwise PHONO; counterclockwise DIGITAL. |
| TOUCH TRACK | Clockwise STABILIZED (default); counterclockwise DIRECT. STABILIZED accounts for the reported touch grid; DIRECT follows reported positions. Independent of the travel mapping below. |
| RECORD MASS | Adjust 35–250 g. |
| SLIPMAT | Adjust modeled friction, 0.01–0.35. |
| SCRATCH TRAVEL | Cycle REAL MM / ANGLE / FIXED 100% / RECORD ANGLE by tapping or turning Operator in value editing. Clockwise advances; counterclockwise returns; Shift keeps the same discrete choices. Factory default remains FIXED 100%; saved selections retain their meaning. RECORD ANGLE is experimental, per deck and independent of Camera Link, touch tracking and audio interpolation. |
| VINYL TRIM | Adjust 0–100%. Same parameter as TOP5. |
| PITCH RANGE | Cycle ±8% / ±10%, per deck. Changing range preserves fader position and proportionally rescales nonzero pitch. |
| VINYL CUT | Adjust 0–100% vinyl branch level without stopping the motor. |

### MIXER

| Card | Operator in value editing / action |
| --- | --- |
| EQ TYPE | CLASSIC / ISOLATOR, shared across both decks. Positions stay fixed; switching crossfades smoothly over 20 ms. |
| DJ HIGH / MID / LOW | Focused deck positions: Classic −26 to +6 dB; Isolator full kill to +6 dB. Zero position is flat. |
| DJ TRIM | Focused deck 0–200% post-EQ trim, unity 100%. Independent of TOP5 vinyl trim. |
| X-FADER CURVE | Cycle BLEND / SHARP / EQUAL POWER / LINEAR. Shared across decks, with both deck gain curves displayed. |
| CUT LAG | Adjust 0–5 nominal mm of SHARP endpoint dead space. Shared across decks. |

Classic uses 250 Hz/2.5 kHz shelves and a 1 kHz bell. Isolator uses 24 dB/octave
Linkwitz–Riley splits at 250 Hz/2.5 kHz with phase compensation for a flat-magnitude
neutral sum. Band tails overlap; full kill mutes that band's contribution.
All three kills mute the deck. Both stereo channels share coefficients/positions
and retain independent filter state. EQ and trim precede crossfade and other-deck
recording; source recordings remain unchanged. Encoder targets and type transitions
use 20 ms smoothing; the shared peak guard still protects summed output.

### DISPLAY

| Card | Operator in value editing / action |
| --- | --- |
| PALETTE | Cycle the sixteen palettes for both decks, regardless of CAMERA LINK; each retains distinct artwork and coordinated material. No individual selection. |
| ALWAYS BLACK VINYL | ON/OFF; global override for both records, retaining themed labels. |
| TRANSPORT BAR | ON/OFF for the lower transport readout. |
| FADER BAR | ON/OFF for the global fader readout; physical mixing remains active. |
| MARKER COUNT | Tap to cycle 0–8 and wrap to 0; drag or turn Operator to adjust. Zero hides markers. |
| SCRATCH MARKER | Push or tap opens the five-preview chooser. |
| DYNAMIC MARKER | Global ON/OFF, default ON. Tap toggles; clockwise ON, counterclockwise OFF in value editing, with or without Shift. Shows live contact points, a spoke and the hold ring on both decks in every travel mode and view. Read-only feedback; contacts and sound are unchanged when hidden. |
| ENCODER OVERLAY | Clockwise ON; counterclockwise OFF. Tap toggles the EQ/utility bank panel. Default ON; visibility stays per deck regardless of CAMERA LINK. Physical encoder assignments and EQ bank switching remain active when hidden. |
| BUTTON POPUPS | Clockwise ON; counterclockwise OFF. Tap toggles top-row result messages, shared across decks, default ON. |

All ten palettes use a light metal pitch-fader cap and recessed track. Its
position, hit area, saved range and operation are unchanged. Original theme
finishes and labels are retained, except NOIR's approved studio charcoal style.

DUB, BAUHAUS, RISOGRAPH, ORBITAL, INDUSTRIAL and ARCADE are additional art
styles after the original ten choices. Both decks share the selected style,
with separate label artwork and stable deck accents. Physical assignments, marker controls and Settings navigation retain their meanings.
Illustrated controls use matching source-specific draw and touch positions.

### MONITORS

| Card | Operator in value editing / action |
| --- | --- |
| SCOPE STYLE | Clockwise SIMPLE; counterclockwise DETAILED. Touch toggles. SIMPLE uses solid panels and bold mono envelopes, retaining peaks from either channel. Whole-panel opacity remains active. Always shared by both decks, independently of Camera Link. |
| MONITOR LAYOUT | Cycle HORIZONTAL L/R / HORIZONTAL STACKED / VERTICAL LEFT / VERTICAL RIGHT / VERTICAL L/R / OFF. |
| OVERLAY OPACITY | Shared by both decks. Adjust 0–100%; monitors, lower readouts and the EQ/utility panel fade together. At 100% the encoder panel has an opaque background; at 0% the panel disappears. |
| SCOPE WINDOW | Adjust 128–65,536 frames. Tapping cycles preset windows; turning/dragging offers intermediate values. |
| SCOPE GAIN | Adjust 0.25–8× display amplitude. |
| BEAT COUNTERS | ON/OFF; display only, no tempo synchronization. |
| LINK LAYOUT | ON/OFF; link monitor arrangements independently of FX. Default OFF. |
| LINK GAIN | ON/OFF; link waveform display gain independently of FX. Default OFF. |
| LINK WINDOW | ON/OFF; link waveform time windows independently of FX. Default OFF. |

HORIZONTAL L/R is the original side-by-side layout. HORIZONTAL STACKED uses
two full-width compact lanes, Deck 1 above Deck 2, totaling 77 pixels (half
the original stacked height). The motor/status strip stays at the very bottom
when shown; the fader strip sits above it, and horizontal monitors above both. Existing saved HORIZONTAL choices retain their side-by-side
behavior.

VERTICAL L/R puts Deck 1's 60-pixel lane at the far left and Deck 2's at the
far right, regardless of which deck is focused while this layout is active.
The deck control area lies between them. The lanes remain read-only overlays;
opacity and bar-visibility settings apply as for the other layouts. Global
lower readouts span the full screen below the lanes, including in VERTICAL L/R.

### CAMERA

| Card | Operator in value editing / action |
| --- | --- |
| VINYL ZOOM | Adjust 5–400%. |
| PAN X / PAN Y | Adjust focused framing, bounded to ±360 record mm. |
| RECORD SIZE | Cycle 7 / 10 / 12 inches; updates the modeled record dimensions. |
| RESET VIEW | Push/tap restores focused framing. Turning does nothing. |
| ACTUAL SIZE | Push/tap selects 100%. Turning does nothing. |
| INVERT PAN | ON/OFF, shared across decks; affects encoder panning direction. |
| CAMERA LINK | Clockwise LINKED; counterclockwise INDIVIDUAL. FX toggles the same shared switch and is lit when linked. |

CAMERA LINK copies only zoom/pan within the active single or combined camera family. The families stay separate. View preset, contact region, marker style/count and BPM visibility remain per deck. Record size, scratch mapping, sound, sources, playlists, encoder-panel visibility and status-bar visibility remain independent. Existing saved link preferences retain their enabled state, now with camera-only scope. Palette, scope style and overlay opacity always apply to both decks.

MONITORS has three independent shared switches: LINK LAYOUT, LINK GAIN and LINK WINDOW. Each defaults OFF, works with FX on or off, and copies the focused deck's corresponding setting when enabled. Subsequent edits from either deck follow only their own link switch. Turning a link off preserves both current values; later edits stay local. With LINK LAYOUT off, switching focus recalls that deck's monitor arrangement. Each waveform lane uses its own deck's gain and window. Display calibration and existing global controls remain shared.

### FILES

| Card | Operator in value editing / action |
| --- | --- |
| PLAYLIST | Push/tap opens the ordered browser. Turning does nothing. |
| SELECTED TRACK | Turn to select silently; push cues its start when a file deck is available, preserving transport. |
| TRACK END WARNING | ON/OFF for this deck's countdown/lane pulse. |
| WARNING LEAD | Adjust 1–120 source seconds: one second per detent; Shift gives half-second steps. |
| REPEAT | Cycle OFF / SINGLE / ALL. |
| TRACK ORDER | Cycle FORWARD / REVERSE / RANDOM. Reverse changes file order, not playback direction; RANDOM establishes a stable shuffle. |
| ASK BEFORE LOAD | ON/OFF, shared across decks; controls the load-confirmation dialog. |

Repeat/order changes prepare in the background and wait for a held record to
be released. They preserve transport and the current track/offset where possible.
New or restored playlists instead start at zero with Play off after adoption.
Failed loading keeps the previous record and transport.

### TOOLS

| Card | Operator in value editing / action |
| --- | --- |
| DISPLAY CALIBRATION | Push or tap opens the shared ruler; see Calibration below. |
| SCREEN BRIGHTNESS | Adjust shared backlight, nominal 6–100%, with byte-step rounding. |
| LED BRIGHTNESS | Adjust shared panel lamp brightness, nominal 1–100%, without changing the lamp on/off pattern. |
| RESET ALL SETTINGS | Open confirmation, initially NO. YES restores both decks and shared settings; NO cancels. |

Brightness is editable only in Settings. Operator uses the shared continuous
response, with Shift for fine adjustment; touch dragging edits directly. Other
buttons and encoders retain ordinary Settings actions, and the fader and shared
Master/Phones remain active. Shift+Operator push returns to the parent; completing
calibration returns to its Tools card. Leaving Settings resets a brightness
focus to pitch. Performance Operator previews sources and cannot dim the screen.

Both decks share brightness regardless of CAMERA LINK. Initial values come
from device readback; no factory level is invented. Explicit edits are saved
for this app and restored only after capability discovery. The screen and LEDs
cannot be switched fully off. NOT AVAILABLE means the launcher/output is not
supported; NOT APPLIED reports a failed write. Earlier valid readback is retained
and failed choices are not saved as successful edits. Changes remain on return
to the launcher; they do not modify stock-synth preferences.

RESET ALL SETTINGS stops both decks, restores default analog/USB inputs, mixer,
EQ bank, views, display calibration and settings, and requests 100% screen/LED
brightness. Loaded playlists and captured recordings remain; FILE playback is
disabled. The default 6 ms buffer request takes effect after reopening, as with
ordinary buffering changes. Operator turn selects YES/NO, push answers; touch
answers directly. Shift+push, input loss or a deck/view change cancels. Other
performance actions are blocked while confirmation is open; shared volumes
remain available. Preferences autosave after reset.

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
| MAC | Finish calibration and open the guide. Shift has the same action. |
| WIN / FIL / MIX and other buttons | Retain session view-selection and normal panel actions; they are not calibration confirmation buttons. |
| Physical fader / Phones / Master | Remain active. |
| Touch width/height | Choose which measurement Operator edits. |
| Touch − / + | Change that dimension by 0.1 mm. |
| Touch DONE | Finish calibration. |

## Ordered file browser

Open with Shift+Preset, INPUT → PLAYLIST, FILES → PLAYLIST, or a FILE request
without a prepared playlist. The browser belongs to the focused deck.

| Control | Function |
| --- | --- |
| Operator turn | Move through directory entries, then PARENT / ALL HERE / CLEAR / LOAD / BACK. Stops at list ends. |
| Operator push on a directory | Enter the directory. |
| Operator push on a file | Add/remove it from the ordered selection. |
| Operator push on a bottom action | Execute that action. |
| Shift+Operator push | Go to parent directory; at filesystem root, return to the page that opened the browser. |
| Record | Add/remove the highlighted file; no cue is set here. Does nothing on directories/bottom actions. |
| Shift+Record | Clear the owning deck’s current LIVE/FILE cue without changing the browser selection or playback. |
| Preset | Request LOAD of the selected files; may open confirmation. |
| Shift+Preset | Close browser and return to its opening page. |
| Menu | Open Settings. Shift+Menu exports capture. |
| MAC | Open or close the guide; Shift has the same action. |
| WIN / FIL / MIX | Return to the respective performance view. |
| ENV / MOD / FX / EQ / Play | Retain the normal RPM/quartz/visual-link/bank/motor functions; Shift+Play retains its LIVE/FILE start action. |
| TOP1–TOP5 / RIGHT1–RIGHT8 | Retain their normal parameter assignments. |
| Physical fader / Phones / Master | Remain active. |
| Touch a directory/file | Enter / add-remove on release; selection numbers show load order. |
| Drag directory rows vertically | Scroll without activating the dragged row. |

PARENT moves up a directory. ALL HERE appends unselected supported audio files
from this directory. CLEAR empties the draft selection. LOAD requires at least
one file. BACK returns without loading. Selection order determines the playlist;
removing and re-adding a file moves it to the end. Browser edits do not replace
the playing record until loading succeeds. Returning with BACK preserves the
opening Settings navigation context.

## Load-confirmation dialog

Shown when ASK BEFORE LOAD is ON. YES is initially selected; the ordered paths
are frozen when the dialog opens.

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
returns to performance; successful adoption starts the new record stopped at
zero. Input loss or a deck change cancels pending confirmation safely.

## Top-row result messages

DISPLAY → BUTTON POPUPS toggles brief messages for applied top-row actions.
WIN/FIL/MIX report DECK 1 / DECK 2 / DECK 1+2; shifted WIN/FIL report focus or
camera reset. ENV reports the resulting RPM and affected deck; MOD reports reset
pitch; FX reports visual linking state; EQ reports DJ EQ or UTILITY.
Opening/closing Settings with Menu clears any previous button message
and never creates a popup. MAC reports guide state. View/Help feedback
follows their press actions; the other top buttons report after their release actions. Delayed
releases retain their press-time deck and modifier. Disabled messages do not
suppress the actions. Inspection-only guide input and rejected modal actions
do not produce applied-action feedback. Messages expire, take no touch, and
remain readable independently of the waveform/encoder-panel opacity setting.

## Contextual performance control guide

MAC opens/closes the illustrated guide in Deck 1, Deck 2 and combined
performance views. Its header identifies view, focused deck and LIVE/FILE mode.
All 30 physical controls are arranged like the panel: eight top buttons, five
top encoders, Phones/Master, the right two-column/four-row encoder bank, the
horizontal fader, Operator and five bottom buttons. Encoders have circular caps
and pointers; buttons have distinct faces; the fader has a track and movable
thumb. Functional labels accompany printed button names: WIN is DECK1, FIL is
DECK2, MIX is BOTH. Encoder readouts reflect the current values/context.

| Guide interaction | Result |
| --- | --- |
| Tap any drawn control | Select/highlight it and read its function and Shift action in the central explanation panel. Inspection never operates transport, edits audio or grabs vinyl. |
| SHOW SHIFT or the drawn SHIFT button | Preview alternate labels/fine adjustment. This is a label preview, not a held physical Shift event. Tap again to return. |
| Hold physical Shift | Show actual Shift-layer functions while keeping the selected explanation visible. |
| LIVE CONTROLS OFF/ON, beside SHOW SHIFT | Default OFF each time the guide opens. OFF makes app buttons, encoders and fader inspect only; ON restores their normal actions. The crossfader remains global; Master/Phones volume always remains available. |
| Tap WIN/FIL/MIX/MAC illustration, then USE THIS BUTTON | Explicitly run that navigation action through the same view/menu handlers as the real buttons, using the modifier context captured when USE was pressed. With Shift shown, WIN/FIL focus the respective deck in combined view; Shift+WIN/FIL select and reset Deck 1/Deck 2 in single views. MAC's action closes help. |
| CLOSE or physical MAC | Close the guide without altering playback. Closing cancels a pending guide navigation tap. |
| Touch elsewhere | Leave the guide open. New guide contacts do not operate the deck beneath it. |
| Physical encoders, buttons and fader | With LIVE OFF, select their explanation without editing values, cues, transport, sources or camera. With LIVE ON, normal actions apply to the active deck (crossfader global). MAC always closes the guide. |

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

From Settings or the browser, MAC returns to the performance view and opens
the full contextual guide. Shift has the same action. Load confirmation
suppresses MAC. MENU remains the Settings entry/exit control.

Right-encoder label/value popups are brief, read-only feedback and do not capture
touch or change mappings. The source popup is special: its expiry applies the
previewed input as described above; the performance guide shows pending source
selection rather than drawing a popup over its map. File-loading/warning/error
messages add no alternative button, fader or encoder page; retain the enclosing
page's mappings unless a listed modal dialog is open.

## Evidence and maintenance

This reference was checked against `app/session_controls.py`, `app/controls.py`,
`app/file_browser.py`, `app/geometry.py`, `app/session_app.py`,
`app/control_guide.py` and the Settings
labels. Source behavior can be more permissive than a modal-looking screen;
retain the documented global controls unless implementing an explicit change.
Manual physical confirmation remains scoped to the observations in
[VALIDATION.md](VALIDATION.md). Page and mapping changes must update this
reference and the consolidated [roadmap/handoff](ROADMAP.md) in the same commit.

## View switching and source BPM

WIN/FIL slide between single-deck views over 240 ms, easing both world position
and zoom into the destination deck's saved camera. Saved per-deck zoom/pan stays
unchanged. A second switch starts at the currently visible pose. Touch geometry
follows the displayed pose; stationary held contacts are reanchored without
adding scratch travel. Combined-view entry/focus stays immediate, with its
fixed x=512 split and independent camera settings.

BEAT COUNTER uses original input/source tempo, scaled by nominal RPM and pitch.
Scratching, reverse gestures, holding and braking do not alter this estimate or
synchronize playback. FILE analysis uses up to the first eight seconds of the
original current track and caches the result; a silent or beatless intro can
remain unknown. Other-deck input follows that deck's original source tempo and
nominal pitch/RPM. The counter is informational.

EMBER uses yellow vinyl for Deck 1 and red vinyl for Deck 2, matching their
accents. ALWAYS BLACK VINYL still overrides both surfaces.


### Saved settings and physical fader readout

User configuration saves automatically and restores on reopening: both decks'
parameters, camera geometry, preset/contact region, marker style/count, BPM
visibility, monitor arrangement/gain/window, the three independent monitor
links, global scope style/opacity, palettes/black-vinyl override, source and
playlist choices, input and EQ settings/type, selected encoder bank, fader
curve/lag/saved mix, output buffer, display/bar visibility, calibration and
brightness preferences. Existing asynchronous FILE restoration still validates
inputs and preserves safe routing. Transport, held gestures and temporary
help/inspection state are not settings; reopening does not auto-play a file.

The global fader-bar handle and FADER percentage use the actual measured
physical position, including the initial launcher-feed sample after reopening.
While pickup is armed, a separate thin target mark and PICKUP percentage show
the saved audio mix. The initial ADC sample does not overwrite that saved mix;
normal crossing/near-target pickup and noise filtering remain active. Until
position is received the handle is hidden and the readout says FADER --.


### Scratch travel modes

REAL MM / ANGLE / FIXED 100% retain their existing behavior. RECORD ANGLE
is an additional experimental option. Both interpolation choices remain available
with every travel mode. Selecting the experiment does not select an interpolation
policy or change the factory travel default.

Settings → VINYL → SCRATCH INTERPOLATION is a saved, shared CURRENT / PREVIOUS
A/B choice for both decks, independent of Camera Link. CURRENT is the unchanged
default; PREVIOUS uses the version immediately before the latest motion-profile
revision, retaining the earlier fixes. Tap to toggle, or enter value editing
and turn Operator clockwise for PREVIOUS / counterclockwise for CURRENT; Shift
does not change these discrete choices. If held, a record keeps its current
interpolation until the next grab. Playback continues; no restart is needed.
Keep the same source, zoom, touch tracking, pickup and mix while comparing.
Neither choice is labelled more authentic; preference and physical feel remain
for live evaluation. Each card’s ? explains its scope and timing.


Illustrated FWD/REV controls retain their original per-theme finish and corrected
FWD lettering. The pressed face uses the same lettering and fixed outer border,
with a shallow inset shadow; text stays at the same pixel position. Holding both controls still
tracks independent contacts; artwork does not change their mechanical action.


**Experimental RECORD ANGLE** is an additional per-deck choice in Settings →
VINYL → SCRATCH TRAVEL. REAL MM, ANGLE and FIXED 100% remain available; the
factory default and existing saved selections remain unchanged. RECORD ANGLE
requests one record revolution for one complete angular turn outside its hold
region, independent of zoom, size and single/combined framing. Its basic angular
law agrees with REAL MM; the additions are spindle hold/crossing protection.
DIRECT/STABILIZED tracking and CURRENT/PREVIOUS interpolation remain independent.

DISPLAY → DYNAMIC MARKER is a saved global ON/OFF switch, default ON,
independent of Camera Link and the rotating marker style/count. In every travel
mode and in Deck 1, Deck 2 or Deck 1+2, touched records show a small contact
marker, radial guide and central hold ring. It changes feedback only; switching
it off does not change tracking, grip protection, travel or interpolation.

In RECORD ANGLE, the hold radius starts at 4 mm and conservatively covers a
larger reported touch-cell half-diagonal when needed. Leaving hold requires 25%
extra radius, and the first outside sample reanchors without travel. An observed
straight chord through that region holds instead of inferring a half-turn.
Lift from hold has zero release momentum. Existing angular release fitting is
used elsewhere. The label and scratch markers continue following the audio
playhead; the contact guide follows touch and captures no input. Feedback ends
when the contact is released.

The opt-in is saved separately from the legacy geometry fields so an older
geometry reader can still restore the prior mode and camera. No audio buffer,
resampler, interpolation default, source, mixer or mechanical parameter changes
are made by selecting the mode. Physical scratch feel, touch resolution, frame
timing and end-to-end latency still require instrument validation.


SCRATCH TRAVEL is the clearer name for the former OVERVIEW TRAVEL card. It is
per deck and follows that record in Deck 1, Deck 2 and Deck 1+2; selecting a
view does not select a different travel law. All four choices and saved settings
are retained. DYNAMIC MARKER is global and separate from that per-deck choice.

SETTINGS lights only while Settings is open. MAC lights only while the contextual
control guide is visible; opening Settings does not illuminate MAC. MAC/Shift+MAC
still opens/closes the guide, and SETTINGS still opens/closes Settings.


### Multiple fingers on one record

All contacts on a deck form one grip, in every scratch travel mode and view.
Angular movement is weighted by squared distance from the spindle, fitting one
rigid rotation to the measured tangential motion. Moving fingers together gives
one rotation, not multiplied speed. Opposing movement resists or cancels; a
stationary finger contributes a hold. Near-spindle ambiguous contacts do not
invent rotation. Touch pressure and skin friction are not measured.

Each finger keeps its own anchor. Add fingers, release the initial one and
continue with a finger at another angle without a source-position jump or
restarting the interpolation choice. The record stays held until the last
contact leaves. A remaining stationary grip stops release momentum; a moving
grip retains its combined release estimate. Cancel/input loss safely clears
only the corresponding contact or, on full input loss, the whole grip.

Reports sharing a source timestamp form one audio interval. Unchanged partners
or fragmented delivery may use a bounded 2 ms input coalescing window; speed
and release fitting still use source timestamps, independently of display frames.
The single-finger path and CURRENT/PREVIOUS policies remain unchanged. DYNAMIC
MARKER draws each finger's spoke/point while enabled, independently of the grip.
