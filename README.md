<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Cutglass for GR-2

Scratch live input or audio files on two independent turntables. Press **MIX** to see both decks and use the fader to blend them.

[![RISOGRAPH with blue and red vinyl, both decks playing and the crossfader centred](docs/screenshots/risograph.png)](docs/screenshots/risograph.png)

Press **WIN** or **FIL** to focus on one deck. Move the waveforms to the sides to keep both inputs in view while scratching. These screenshots use synthetic drum and bass loops.

| Both decks · **MIX** | Deck 1 · **WIN** |
| --- | --- |
| [![ORBITAL with blue and violet records and horizontal waveforms](docs/screenshots/orbital.png)](docs/screenshots/orbital.png) **ORBITAL** | [![DUB with a wood surround, black record and vertical waveforms](docs/screenshots/dub.png)](docs/screenshots/dub.png) **DUB** |
| [![8BIT with matching red and blue decks and pixel art labels](docs/screenshots/8bit.png)](docs/screenshots/8bit.png) **8BIT** | [![SUGAR with pink vinyl, a rose label and the pitch slider on the right](docs/screenshots/sugar.png)](docs/screenshots/sugar.png) **SUGAR** |

Start with the [user manual and first-five-minutes guide](docs/manual/MANUAL.md).
The [starting-point profile](PROFILE.md) explains the provisional recommended
setup without replacing saved preferences. The [complete control reference](CONTROLS.md)
covers every context; [release engineering](RELEASE.md) separates reproducible
build/package checks from pending physical acceptance. Regenerate the searchable
PDF with [the authoring instructions](docs/manual/AUTHORING.md).

For installation, see the [build guide](BUILDING.md) and
[launcher requirements](BUILDING.md#launcher-compatibility). The current
[GR-2 Launcher](https://github.com/patois/gr2-launcher) already supplies
the touch, panel LED and brightness interfaces Cutglass uses.

## Feature tour

Press **Menu** for settings or **Shift + MIX** for the [interactive control guide](docs/screenshots/guide.png). Select any screenshot to view it full size.

### Choose a source for each deck

| File browser | Live USB-C input |
| --- | --- |
| [![Three files numbered in playback order, starting with Drum break.flac](docs/screenshots/browser.png)](docs/screenshots/browser.png) | [![Input selector with analog active and USB highlighted for preview](docs/screenshots/usb-input.png)](docs/screenshots/usb-input.png) |
| Press **MAC** and tap files in playback order. **LOAD** joins them into one record you can scratch across track boundaries. Hold **Shift** to append instead. The example uses sample filenames. | Hold **Shift** and turn **Operator** to preview a source. Push **Operator** to confirm USB. Here analog is still active. You can also feed one deck from the other. |

### Adjust the feel and sound of the record

| Slipmat and record mass | Pickup types |
| --- | --- |
| [![Advanced Vinyl with slipmat friction at 0.220 and record mass at 140 grams](docs/screenshots/slipmat.png)](docs/screenshots/slipmat.png) | [![Deck 1 Vinyl settings with PHONO III selected](docs/screenshots/pickup.png)](docs/screenshots/pickup.png) |
| Open **Deck → Vinyl → Advanced Vinyl**. Lower **Slipmat** for more slip under your hand or raise it for a firmer grip on the platter. Adjust **Record Mass** separately to change inertia. | In **Deck → Vinyl → Pickup**, try **Digital** for clean playback or **Phono** for a speed-sensitive sound with RIAA equalization. **Phono II** adds cartridge loading and a 20 Hz low cut. Experimental **Phono III** adds arm and stylus damping and soft overload. |

### Shape the mix

| Three-band DJ EQ | Crossfader curves |
| --- | --- |
| [![Control guide showing Deck 1 bass fully cut in Isolator mode](docs/screenshots/eq.png)](docs/screenshots/eq.png) | [![Crossfader selector comparing four gain curves with Equal Power active](docs/screenshots/curves.png)](docs/screenshots/curves.png) |
| With **EQ** lit, the left encoder column controls Deck 1 and the right controls Deck 2. From top to bottom, adjust highs, mids, lows and trim. Under **Global → Audio → EQ Type**, switch from **Classic** to **Isolator** to cut a band completely. | With **EQ** unlit, turn the top-right encoder. **Blend** keeps both decks at full gain in the centre. **Sharp** gives quick cuts with adjustable cut lag. At the centre, **Equal Power** drops each deck by 3 dB and **Linear** by 6 dB. |

### Monitor a deck or leave the mix running

| USB-A headphone cueing | Screen saver |
| --- | --- |
| [![Global Audio with Phones Source set to Deck 2 and USB Phones Output off](docs/screenshots/usb-cue.png)](docs/screenshots/usb-cue.png) | [![Screen saver set to Bouncing Vinyl after three minutes with low LED brightness](docs/screenshots/saver.png)](docs/screenshots/saver.png) |
| In **Global → Audio → USB Phones Output**, choose a USB-A audio device. Set **Phones Source** to **Deck 2** to hear it after EQ even with the fader fully on Deck 1. Plug headphones into the USB device. The example shows output still **OFF**. | In **Global → Display → Screen Saver**, set the idle time and LED brightness. Choose **Blank**, [**Bouncing Vinyl**](docs/screenshots/vinyl-saver.png) or [**Game of Life**](docs/screenshots/life.png). Audio keeps playing. Touch the screen or use a panel control to wake it. |

USB headphones can lag the main mix. Some instruments can also experience a [USB-C input stall](VALIDATION.md#usb-headphone-cue-implementation--2026-12-17).

## Settings overview

VINYL now keeps primary setup together and opens tracking, hand-follow, radius
lock, mass and slip under ADVANCED VINYL. Shared prediction and HF limiter live
under AUDIO / ADVANCED AUDIO. MIXER has VINYL TRIM and post-EQ DJ TRIM; saved
VINYL CUT attenuation migrates into VINYL TRIM. FILES uses one PLAYBACK POLICY
editor for all nine order/repeat combinations. Utility Shift+RIGHT1 and the
pixel-angle scratch mode are removed; Shift+Operator selects recording input.
Physical acceptance of this update remains pending.

Open **Settings → Global → About** for the release, build, author, license and project home. The build number is the first 12 characters of the bundle identity. Source runs show UNPACKAGED.

Cutglass is source-available careware by **sdkboi**. If it brings you joy,
consider supporting a charity you trust or doing something kind; this is entirely
voluntary. Paid DJ sets, performances, commercial recordings and monetized
creative work are welcome. Selling the covered software, charging for access or
including it in paid products requires separate permission. Shared derivatives
must provide corresponding source under the same terms. Earlier grants and
separately licensed components retain their rights. See [licensing](LICENSING.md).

An original stereo scratch sampler with two independent virtual turntables. Each deck continuously records its selected input into a cyclic RAM history, or plays a playlist as one continuous virtual record. Touch the record to hold it, move around its spindle to scratch, and release with estimated hand momentum. Each deck retains its own playhead, cue, motor, camera, pickup model, input gain and playlist. The physical fader mixes Deck 1 and Deck 2.

The target is the Technics SL-1200MK2. Published constraints inform an averaged motor/slipmat model; this is not measured identification of the original electronics or a claim of reference-deck equivalence. See [MODEL.md](MODEL.md), [SCRATCH_ENGINEERING.md](SCRATCH_ENGINEERING.md) and [VALIDATION.md](VALIDATION.md) for the model, research, evidence and remaining limits. Scratch fidelity and physical acceptance remain work in progress.

Every scheme now shares TECHNO's circular groove structure and independent slow
reflection while keeping its original Deck 1/Deck 2 vinyl colors, paper labels,
housing, controls and lamps. TECHNO retains its complete original records. The other schemes use
a label-free version of the same groove surface, so another design's paper never
shows through. The original screensaver records remain unchanged.

PERFORMANCE and FULL currently display this same shared material. ALWAYS BLACK
VINYL makes colored pressings black while keeping their groove structure and
labels. Turn it off to restore each scheme's original vinyl colors. Labels,
markers, cues, record sizes, touch geometry, monitors and audio remain unchanged.
All graphics are prepared before audio starts, including every scheme's controls,
so changing schemes does not trigger first-use asset loading. Actual frame rate
depends on the view and workload.

Global DISPLAY → MARKER POSITION places rotating scratch markers on OUTER
grooves (default), INNER grooves or the LABEL. It is saved for both decks and
works with every marker style. Marker count, rotation phase and audio cues stay
independent.

Capture input gain is Settings → DECK 1 / DECK 2 → INPUT only. TOP5 controls
that deck's VINYL TRIM; Shift+TOP5 gives fine trim. Utility RIGHT1 selects the
global headphone cue; Shift+RIGHT1 is unassigned.

## Decks and sources

WIN selects Deck 1, FIL selects Deck 2, and MIX shows both decks. Its number appears at the far left of the compact top strip, and the corresponding monitor lane is highlighted. Controls act on the selected deck. A finger already holding a record remains attached to that deck when selection changes; releasing another deck's contact does not release it. Operator never applies tempo nudge.

In LIVE or FILE, Shift+Operator push (or Shift+turn) opens this deck’s input popup; release Shift and keep turning Operator while it remains visible; Plain push confirms the input selected when pressed; Shift is only needed to open it. Waiting never applies a source. Settings → INPUT → INPUT SOURCE retains its timed selection; utility Shift+RIGHT1 is unassigned. With no visible input popup, plain Operator turn selects tracks in FILE, and push loads or queues the selected track using GLOBAL FILES. Without a preview, plain push toggles LIVE/FILE and opens the browser if needed; plain turn in LIVE does nothing. A visible input chooser owns plain Operator turn and push, including one opened with another control. Touching a timed chooser with Operator makes it wait for confirmation. Sources remain analog, USB, the other deck and FILE. Reciprocal background capture is allowed while at least one actual FILE head breaks the audible dependency; returning both decks to LIVE is rejected until an input changes. Background capture continues, and the combined output is never a recording source.

**Settings → DECK 1/2 → INPUT → SOURCE TO LIVE** is a per-deck toggle, default OFF. OFF preserves the playhead when changing recording input. ON moves LIVE playback to the newest captured position once enough samples from the new input exist for reconstruction; a held record waits for release. Turning it off cancels a delayed jump. FILE playback keeps its position; a source change updates its saved LIVE bookmark instead. Unavailable inputs do not trigger a jump into old-source samples.

Capture and playback have independent absolute heads. Recording continues while scratching, with a stopped motor and after release. Playback resumes from the scratched position; it does not automatically jump live. Input switching appends the new source to retained history. Oldest material is overwritten when the history fills; unavailable past/future material is bounded and faded. Shift + Play returns LIVE playback to the newest captured position; in FILE mode it resets to the start without overwriting the cue. Select a LIVE input with Shift+Operator and plain push to confirm. These actions preserve motor state.

**LIVE edge protection:** Deck Settings → INPUT → LIVE EDGE PROTECTION defaults
ON. Free-running playback can use the requested pitch/RPM while there is
recorded headroom. Near the recording front, protection smoothly limits actual
record speed to the input clock, keeping audio continuous. It preserves the
saved pitch/RPM request and never seeks backwards or repeats audio to make
room. The top BEND readout shows **LIVE LIMIT / REQ / ACT**, even when lower
bars are hidden; percentages are speed offsets from normal 33⅓ RPM. A limited
deck also shows LIMIT in its visible deck badge. The INPUT page reports the
same requested/actual speed. Pull back into history to use faster playback;
FILE and held record/platter gestures retain their original paths.

Each deck saves its own protection switch; it is independent of camera links,
recording source, EQ and USB phones. OFF restores the previous boundary fades.
Protection requires an advancing input; missing USB packets still require input
recovery. Touch pitch has a ±0.10% neutral detent; Shift+TOP1 retains finer
values. ENV resets requested pitch to zero and Shift+Play returns fresh LIVE
without changing pitch or motor state. At 45 RPM, requested speed is +35% at
zero pitch; protection may still limit actual playback at the LIVE front.

The application owns one stereo output and at most one capture reader per subscribed hardware input. Two decks can subscribe to the same hardware reader while retaining independent histories and input gains. Output uses the launcher's shared Master/Phones volume path through ALSA `default`; this does not add independent physical stereo outputs. A physical observation supports simultaneous analog/USB capture; known-signal independence and complete sustained two-deck performance acceptance remain separate checks.

**USB headphone cue output:** Global Settings → AUDIO → USB PHONES OUTPUT
selects a detected class-compliant USB playback device on either USB-A port.
The device name and USB connection path identify it. Default OFF keeps the
existing onboard-only route; a missing selected device stays disconnected
instead of falling back to main. Moving it to the other port requires selecting
its new connection. USB-C audio input remains separate. The optional launcher USB
recovery worker addresses a known USB-C receive stall on affected instruments.
USB-A cue output can keep working during a USB-C input stall.
See [validation](VALIDATION.md#usb-headphone-cue-implementation--2026-12-17);
LIVE USB input is not accepted as reliable by this change.

PHONES SOURCE selects MAIN / DECK 1 / DECK 2, also on Utility RIGHT1. Deck cue
is after playback trim and DJ EQ, before crossfade and Master, so a deck can be
heard while excluded from the audience mix. MAIN is the actual protected
crossfaded mix before Master. The physical Phones knob controls USB cue level;
Master continues controlling the onboard main path. Built-in headphones still
follow main, with their existing volume control. Use headphones on the selected
USB device for independent cueing. Device-side volume controls still apply.
USB phones can lag main in LIVE and FILE. USB PHONES BUFFER defaults FAST;
choose ROBUST for devices needing more buffering. Switching briefly restarts
cue only. Separate outputs are not sample-synchronized; device processing
adds further delay. See [latency and setup](USB_HEADPHONE_CUE.md#latency).

Cue runs through a bounded separate queue and playback worker with clock-drift
resampling, peak protection and smooth source/volume changes. Disconnects,
failed opens and stalled writes cannot wait on main audio. Cue state exposes
frames, underruns, queue resets, starvation, queue fill, resampling ratio and
actual PCM buffering where available. Hardware compatibility, delivered sound
and full physical latency require device-specific validation; see
[cue routing, setup and validation](USB_HEADPHONE_CUE.md) and the
[codec feasibility evidence](HEADPHONE_CUE_FEASIBILITY.md).

## RAM and files

Capacity uses **total installed memory**, never free memory. The two decks split the existing combined history/cache allowance rather than doubling it. Raw stereo and pre-emphasized groove histories both use float samples, totaling 16 bytes per source frame at 48 kHz.

| Total RAM tier | History per deck | Combined raw + groove history | File cache per deck |
| --- | --- | --- | --- |
| 2 GiB | 10.5 minutes | 967,680,000 bytes / 923 MiB | 64 MiB |
| 4 GiB | 21 minutes | 1,935,360,000 bytes / 1.80 GiB | 128 MiB |
| 8 GiB or more | 42 minutes | 3,870,720,000 bytes / 3.60 GiB | 256 MiB |

Kernel-reserved memory is accounted for when selecting a tier. Hardware capture is 16-bit stereo PCM converted to float; float storage does not add capture resolution. Both raw/groove histories remain allocated even with DIGITAL pickup. File caches are allocated when needed. Replacement staging, decoder processes, graphics, diagnostics and the operating system require additional memory. Enabled model-based BPM analysis adds a shared worker measured near 356 MiB RSS in the finite physical workload, plus bounded source snapshots/requests. Allocation failure is explicit; there is no silent resizing based on free RAM. RAM histories are temporary and disappear when the app exits.

The browser stays within `/media`, including drives mounted below it. Every file folder starts with a `..` row equivalent to PARENT; at `/media` it stays there. The grouped FILES and BOOKMARKS buttons select the file or bookmark browser; FILES is selected by default. ADD BOOKMARK sits separately on the file browser's top bar and saves the current folder. Select a saved path in BOOKMARKS to open it in FILES. BOOKMARKS has OPEN and DELETE BOOKMARK as its only bottom buttons. OPEN visits the highlighted path, just like tapping it. DELETE BOOKMARK asks for confirmation, defaulting to NO, and removes only the shortcut. Shift deletion shortcuts also ask first. Saved paths are shared by both decks, autosave with preferences and retain disconnected USB paths. SELECT ALL selects the current folder; CLEAR SELECTION deselects pending files. LOAD replaces the playlist; holding Shift changes its label to APPEND, which adds to the existing playlist. CLOSE discards pending selections. Buttons and rows highlight while held; MAC opens without a popup. Shift+MAC cycles the shared track mode in place: FORWARD → REVERSE → RANDOM → SINGLE REPEAT → REPEAT ALL. It keeps browser view, folder, selection and target deck. The current mode is shown in the browser header; this replaces the former browser deck-toggle shortcut. Plain MAC still opens/closes the browser. Shift+WIN / Shift+FIL target Deck 1 / Deck 2 while keeping the browser folder, cursor/scroll, FILES/BOOKMARKS view and ordered pending files. Pending files move with the target; the next LOAD/APPEND applies only to that deck. Switching cancels confirmations and held browser actions, and never resets the camera or changes playback.

WAV, AIFF, FLAC and MP3 files form one continuous 48 kHz stereo virtual record, allowing scratches across track joins in either direction. Decoder/resampling/cache work runs outside the audio renderer. Replacement adoption is atomic and waits for release of the held record; failed loading preserves the previous playlist. In FILE performance mode Operator turn selects a track silently and the next push loads it now or queues it according to GLOBAL FILES. Each deck remembers LIVE/FILE positions and cues while switching; reopening restores each playlist and its remembered track/cursor without forcing a motor-state change. Source decoding is built from pinned FFmpeg source; see [BUILDING.md](BUILDING.md) and [NOTICES.md](NOTICES.md).

See [ROADMAP.md](ROADMAP.md) for the consolidated roadmap, handoff and current validation limits.

## Physical controls

This is a quick summary. See [CONTROLS.md](CONTROLS.md) for all page/sub-page
mappings, Shift actions, Settings editing and modal exceptions.

| Control | Action |
| --- | --- |
| Top five encoders | PITCH / temporary BEND / STARTUP / BRAKE / LEVEL deck trim |
| Right row 1 | EQ bank: Deck 1 High / Deck 2 High; utility: selected-deck vinyl trim / crossfader curve |
| Right row 2 | EQ: Deck 1 Mid / Deck 2 Mid; utility: PAN (Shift: vertical) / zoom (Shift: fine) |
| Right row 3 | EQ: Deck 1 Low / Deck 2 Low; utility: monitor amplitude / time |
| Right row 4 | EQ: Deck 1 Trim / Deck 2 Trim; utility: overlay opacity / SLIP grip |
| Fader | Left: Deck 1; right: Deck 2; pickup after a saved target change |
| Operator turn | FILE: select track; LIVE: no action; Shift: preview input source; Settings/browser: navigate or edit |
| Operator push | Confirm FILE track; without a preview, toggle LIVE/FILE; Settings/browser: enter/activate |
| WIN / FIL / MIX / ENV | Deck 1 / Deck 2 / Both decks / Pitch reset (Shift: 33⅓–45 RPM) |
| MOD / FX / EQ / MAC | Zoom compensation / Camera link / EQ–utility bank / File browser |
| Play / Record | Start/stop selected motor / Set cue |
| Preset / Menu | Recall cue / Settings |
| Hold MIX, SETTINGS or MAC + WIN / FIL | Select Deck 1 / Deck 2 in combined view, Settings or Files respectively |
| Shift + WIN / FIL in Settings or Files | Keep menu context and change focus. In combined performance view this shortcut is inactive. |
| Shift + WIN / FIL in single performance views | Select and reset Deck 1 / Deck 2 camera |
| Shift + MIX | Contextual control guide |
| Shift + Record | Clear the current mode cue without moving playback |
| Shift + Play / Preset | LIVE: jump live; FILE: reset to start / Open files |
| Shift + Operator push | Performance: open input selector; if already visible, confirm its input preview. Settings/browser: parent |
| Shift + Menu | Save latest input history for selected deck, up to 30 seconds |
| Shift + continuous encoder | Half travel, no acceleration; shared zero/default holds. Utility PAN selects vertical with moderate acceleration; utility ZOOM retains fine zoom. |

EQ starts lit, with a stereo DJ EQ per deck on the right bank: Deck 1 left,
Deck 2 right, High / Mid / Low / Trim from top to bottom. Press EQ to restore
the utility bank with EQ unlit. Utility Shift functions follow the table;
Shift gives fine adjustment on every DJ EQ control. Each band holds exactly at crossed 0 dB for two extra clicks, in normal or fine mode; reversal or a pause longer than 0.6 seconds releases it. The bank legend and guide
show the active assignments. FX toggles visual linking (lit means linked); Operator
turn previews its source and only push confirms.

GLOBAL → AUDIO → EQ TYPE applies to both decks. CLASSIC uses 250 Hz/2.5 kHz shelves and a 1 kHz bell
(−26 to +6 dB); ISOLATOR uses three overlapping bands split at 250 Hz/2.5 kHz,
with full kill and +6 dB boost. All kills mute the deck. Positions are saved per
deck and preserved across types; adjustments and type changes smooth over 20 ms.
DJ TRIM is a separate 0–200% post-EQ level, unity 100%. Processing precedes
crossfade and other-deck recording; source history stays unchanged. The isolator
has a flat-magnitude neutral sum with crossover phase response. Cutglass restores
the saved encoder bank, EQ type and sound settings when reopened.

MAC opens on press and closes on release unless used to choose a deck. Record, WIN, FIL and MIX act once on press; held duplicate view/menu presses do not retrigger. Other panel actions fire on release with press-time Shift and deck ownership retained. The transport recovery chord suppresses conflicting Play/Preset actions even across deck selection changes. The launcher retains exclusive panel/touch/ADC ownership and shared Master/Phones operation. No other encoder push actions are assumed. Logical control positions follow the measured instrument reference; changed mappings still need their own physical step/fine/gesture acceptance.

Continuous encoders use the canonical API 2 response with a complete licensed fallback, source timestamps, smooth acceleration and fractional travel. Shift disables acceleration and lands exactly on crossed zero/unity/center/standard-window detents. Discrete source/track choices are not accelerated. The absolute fader retains endpoint tolerance, applied-value noise filtering and pickup independent of deck selection.

Shift + Menu saves stereo 48 kHz 16-bit WAV to `data/capture-deck1.wav` or `data/capture-deck2.wav`, using bounded reads while recording continues. Existing `data/capture.wav` is preserved. Installation preserves the data directory; saved/personal audio is excluded from source exports.

Shift+MIX opens an interactive panel-shaped control guide in every performance
view. Tap a drawn control for its function and Shift action, use SHOW SHIFT to
preview modifiers, or select a view/menu button and USE THIS BUTTON to navigate.
The guide shows encoder values, deck focus and LIVE/FILE context. LIVE CONTROLS
defaults OFF: app controls only select explanations. Enable it to edit the active
deck; the crossfader remains global and shared Master/Phones always work. CLOSE or Shift+MIX returns to the deck.

## Camera, monitors and Settings

Overview is the sole performance view. In the utility bank, RIGHT4 zooms from 5% to 100%; **100% is the selected record at real size**, using saved X/Y display calibration. RIGHT3 pans horizontally in record millimetres; Shift+RIGHT3 pans vertically. Outside the combined view and Settings, Shift + WIN/FIL selects and resets the corresponding deck camera; Settings → GLOBAL → CAMERA → RESET VIEW also restores framing. ACTUAL SIZE selects 100%. Deck VINYL selects 7/10/12-inch records. GLOBAL CAMERA offers explicit SINGLE / TWO DECKS editing and dynamically shows one linked column or matching Deck 1 / Deck 2 columns. Labels remain centered beneath the five top encoders.

Zooming out reveals the neighboring deck at full opacity. A deck-colored outline and filled badge identify encoder focus. Its record and platter animate from its own engine state. Touch either visible vinyl to scratch that deck without changing encoder focus; simultaneous contacts can control both. WIN/FIL or a deliberate tap on the deck badge changes the active deck. Switching single-deck views uses a short eased camera slide into the destination deck's saved zoom/pan; MIX smoothly zooms out to both decks, and WIN/FIL zoom back in over 240 ms. Combined-view cameras remain independent, with a centered split when settled. The badge sits outside the vinyl. Render and touch share the same spatial projection, including the inactive record’s actual size and the active overview zoom.

The guide slides in from the left and back left when closed. Settings slides in
from the right and back right; the file browser slides down from the top and
back up. Entry takes 200 ms and closing takes 180 ms, with gentle starts/stops
and no bounce or overshoot. New touches become active after movement; physical
navigation remains available throughout. All three panels fade the underlying
DJ view to black on entry and reveal it again on closing. Switching between
panels keeps that background dark.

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

Supported saved choices retain their behavior. The removed pixel-angle choice
migrates to calibrated STANDARD, preserving its zoom-compensation choice:

| Previous choice | Scratch response | Zoom compensation |
| --- | --- | --- |
| FIXED 100% | STANDARD | ON |
| REAL MM | STANDARD | OFF |
| ANGLE (retired) | STANDARD, calibrated angular law | OFF |
| RECORD ANGLE | SPINDLE GUARD | OFF |

Changing response preserves compensation; changing compensation preserves
response. Response edits cancel scratch captures safely. Compensation edits wait for the current grip to end, preserving the sounding stroke. They do not change audio interpolation, buffering, sources, mixer, mass
or slipmat. COPY VINYL SETUP includes both choices in its frozen review.

A scratch must start on a visible record. Once captured, it continues beyond
the rim, across the combined-view divider and over other controls until that
finger releases or cancels; it stays owned by the original deck. Starting
outside the record does not grab it. Input loss cancels captures safely.

GLOBAL → DISPLAY → SCRATCH GUIDE (default ON) controls read-only feedback for
both decks. Held fingers show contact squares, spindle spokes and center holds,
including beyond the rim. A faint circular arc at each active contact's radius
shows its rotational path, with the same appearance whether zoom compensation
is ON or OFF. A small fading message shows the deck and active
compensation state, adding the requested state and NEXT GRAB when held. It lasts
1.1 seconds; MOD's LED continues to show the active state. Hiding SCRATCH GUIDE
hides touch feedback but keeps compensation messages. Audio and input stay active. These overlays never capture touch.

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
grip remain independent. Physical launcher-feed checks pass, and the owner reports fast FILE scratching
sounds consistently good. Broader reference-feel/latency acceptance remains open.

The FILE boundary fix prevents false speed spikes and muting after a fast scratch
or jump reaches the beginning/end of available audio. It preserves interior
curves and the sole CURRENT interpolation. Separate PHONO headroom/limiting findings
on loud, very fast uncompensated passages remain under review; see
[physical validation](VALIDATION.md#physical-installation-fast-file-scratches-and-boundary-fix--2026-12-14).


See [scratch travel calibration](TRAVEL_CALIBRATION.md) for the numerical
reference, repeatable checks and remaining ruler/finger measurements. No
reference turntable is needed for the geometric checks.

The lower transport/fader readouts identify the selected deck’s active source: ANALOG, USB, the other deck, or FILE.

The two stereo monitor lanes show **Deck 1** and **Deck 2**, each centered on its vinyl playhead. Their source waveforms follow scratching, holds and reverse movement rather than showing the resampled output or cut envelope. A fixed center marker and translucent past area identify position; unavailable material is shaded. The lanes remain visible during a silent hold, with distinct colors and a selected-deck highlight.

Settings → TOOLS contains display calibration plus shared SCREEN BRIGHTNESS
and LED BRIGHTNESS, plus RESET ALL SETTINGS. Reset requires confirmation
(initially NO), stops playback and restores both decks, calibration and shared
settings, requesting 100% brightness. Recordings and loaded playlists remain;
FILE playback returns to LIVE. Push or tap calibration to open the ruler. Brightness cards
support Operator editing (Shift for fine adjustment) and touch dragging. They
start from the instrument's current levels; explicit edits are saved for this
app and restored after the launcher reports support. The minimum keeps the
screen and lamps visible. Hardware settings are shared across decks, independent
of CAMERA LINK. They do not change Master/Phones or which buttons are lit.
Unsupported launcher/hardware combinations show NOT AVAILABLE; failed writes
show NOT APPLIED. The instrument keeps explicit changes on returning to the
launcher. See [launcher compatibility](BUILDING.md#launcher-compatibility).

Settings → GLOBAL → MONITORS selects HORIZONTAL L/R, HORIZONTAL STACKED, VERTICAL LEFT, VERTICAL RIGHT, VERTICAL L/R or OFF. HORIZONTAL L/R places the lanes next to each other; HORIZONTAL STACKED puts Deck 1 above Deck 2 in centered 496-pixel-wide lanes (the same width as each HORIZONTAL L/R lane), retaining half-heights of 39/38 pixels and 77 pixels total height. The motor/status strip stays at the very bottom when shown, with the optional fader strip above it and horizontal monitors above the strips. Vertical lanes sit side by side, flush to the chosen screen border, each 60 pixels wide, bounded by the top menu and enabled lower status bars, with time flowing vertically. RIGHT5 adjusts amplitude (0.25–8×), RIGHT6 the focused deck window (128–65,536 frames) and RIGHT7 common opacity; Shift gives fine adjustment on all three. Peak-preserving min/max aggregation retains short transients when zooming out. Monitors always use solid panels and bold mono envelopes, retaining peaks from either channel and source/playhead/time/BPM/warning feedback. The detailed stereo/grid renderer and its style selector have been retired to reduce rendering cost. Both visual-quality settings use the native envelope renderer. Whole-panel opacity still applies. These are display controls and do not alter sound.

Monitor waveforms keep their peak groups fixed to audio-sample positions and
slide those groups past the playhead. Fractional movement uses pixel coverage
at the edges, so scrolling does not repeatedly regroup samples and reshape the
peaks. Both channels' transients remain visible; zoom/gain respond immediately,
without temporal peak smoothing. Horizontal and vertical monitors use the same
source-aligned envelope.

Monitors and the visual fader are read-only overlays. They never capture touch: contacts pass through to the actual record geometry underneath. Opacity also affects the lower readouts and the EQ/utility encoder panel, including its labels and values. The panel is opaque at 100% and disappears at 0%. DISPLAY → ENCODER OVERLAY separately shows/hides it; physical controls remain active. DISPLAY → BUTTON POPUPS independently toggles brief top-row result messages (default ON, shared across decks). These messages show the actual selected view, RPM, reset pitch, input or bank and do not capture touch. Opening or closing Settings clears messages and creates no popup. Settings → GLOBAL → DISPLAY independently shows/hides TRANSPORT BAR and FADER BAR; hiding them preserves physical controls. **Settings → GLOBAL → WORKFLOW → CAMERA LINK** selects INDIVIDUAL or LINKED; FX toggles the same switch and lights when linked. It copies only zoom/pan within the active camera family. Single and combined cameras stay separate. View preset and contact region stay per deck; markers and BPM visibility are global. MONITORS has **LINK GAIN** and **LINK WINDOW** switches (default OFF), independent of FX; enabling copies the focused deck's value. Monitor layout is global. Scope style and opacity always apply to both decks. Each monitor lane uses its own gain/window while unlinked. Encoder panel and status-bar visibility are global. Existing grips are reanchored without a scratch. Record size, scratch mapping, sound, sources and playlists remain independent; display calibration and the mixer remain shared.

Menu opens full-screen Settings with GLOBAL / DECK 1 / DECK 2 tabs. Global preferences and deck configuration have separate category lists. Operator selects categories, then cards, then values; push enters and Shift+push returns one level. Shift+turn fine-edits numeric values. Header tabs select the editing scope; Shift+WIN/FIL retains its focus/context behavior. Physical controls retain their performance mappings. Right-encoder popups remain non-interactive; Master/Phones are shared. Record mass is Settings-only; RIGHT8 edits the focused deck's slipmat friction.

GLOBAL → WORKFLOW → TRACK END WARNING enables a compact remaining-track countdown on that deck's monitor lane. NEXT marks the following track; END marks the end of the record. The lane pulses once per second near the boundary during forward playback, and at the final end while the motor remains on. Holds, reverse movement, stopped transport and cache loading suppress the pulse. The readout follows source-track time: it freezes during a hold and winds back while reversing. It is not a wall-clock arrival estimate. Default is ON with a 15-second warning lead, adjustable from 1–120 source seconds in half-second steps. Operator changes the lead by one second per detent, or half a second with Shift. These shared warning preferences are independent of per-deck playlist policies and Camera Link. Turning the feature off hides both readout and pulse. Monitors remain read-only.

MAC opens the focused deck file browser. In FILE, plain Operator shows five fading track rows centered on the selection. Push loads or queues it according to GLOBAL FILES / TRACK SELECT ACTION (LOAD NOW default / QUEUE NEXT). Preset cancels the preview; five seconds without input also cancels it. Each deck has its own queue. Selecting a replacement changes that deck’s next choice; queueing preserves a held scratch. Selection does not move the playhead until confirmed. Operator push finishes a numeric edit without changing transport or pitch.

Shift+MAC and GLOBAL FILES → PLAYBACK POLICY use one editor for all nine
combinations of forward/reverse/random order and once/track-loop/playlist-loop.
The cycle is FORWARD, REVERSE, RANDOM, SINGLE REPEAT, REPEAT ALL, SINGLE REPEAT /
REVERSE, REPEAT ALL / REVERSE, SINGLE REPEAT / RANDOM, REPEAT ALL / RANDOM.
There is no separate REPEAT card. Saved pairs and per-deck playlists, shuffle
seeds, positions and queues persist. Changing repeat within RANDOM preserves
its permutation; entering RANDOM from another order creates a new permutation
for the edited deck. Policy work stays off-thread, preserves transport and
waits for held-record release. The shortcut keeps press-time Shift ownership
and is blocked by confirmations and inspection-only help.


Policy changes prepare a cache window in the background and wait for record release. They preserve the playing track and its offset where possible, remap silent selection by track identity, and clear the file cue when changing the record timeline. Settings shows WAIT until a changed policy is adopted, or ERROR if preparation fails; the previous record remains available on failure. Saved state retains the requested global policy; track identities are remapped if native preparation is still pending. Repeating records use a bounded, long virtual timeline with backward scratch room; this does not allocate audio in proportion to its duration or increase the existing cache/history budgets.

Loading a replacement while LIVE stays on LIVE until the new record is ready. A failed preparation restores the prior mode choice, while a newer LIVE/FILE choice made during loading takes precedence. Failure produces a brief, touch-through FILE NOT READY popup and an ERROR marker on the Playlist card. Starting a successful replacement clears the stale error feedback.

Settings → GLOBAL → DISPLAY → SCHEME selects the interface palette, original deck-specific label artwork and coordinated vinyl materials together. SILVER combines the original brushed-aluminium Silver Reference chassis with the finer grooves, track bands and paper sleeves of Silver Heritage. A fixed red strobe lamp lights the machined rim while the dots rotate through it. The retained palettes use the refined native chassis, lamp and shared metal pitch control; the eight illustrated additions use their own artwork and controls. Vinyl colors remain theme-specific. DISPLAY → ALWAYS BLACK VINYL is a saved, app-wide override for both records, independent of CAMERA LINK. It changes only the vinyl surface; labels and chassis retain their theme. Each palette has two distinct pressings. SILVER is the default for new or invalid preferences. Older differing saved palettes use the selected deck’s valid palette for both decks (then the other valid palette, otherwise SILVER). Select SILVER explicitly to change both decks.

The original ten palettes retain their individual finishes and label artwork.
NOIR keeps the studio charcoal finish, steel-blue/copper accents, cream labels
and black pressings. Every deck now uses the same light metal pitch-fader cap,
recessed track and clear ticks. This changes appearance only: pitch range,
fader travel, touch geometry, focus and saved values are unchanged. The earlier
PAPER II candidate is not included; PAPER retains its original look apart from
the shared pitch-fader styling.


Eight additional illustrated themes sit alongside the original ten: **DUB**
(walnut/brass and botanical/sunset labels), **BAUHAUS** (flat primary geometry),
**RISOGRAPH** (paper, ink and collage), **ORBITAL** (star maps and celestial
art), **INDUSTRIAL** (road-case hardware and stencil labels), **ARCADE**
(pixel hardware and landscape/city labels), and **SUGAR** (pink enamel, silk
ribbons, ceramic buttons and SOFT POWER / HARD FEELINGS labels), and **8BIT**
(gray console housings, red/blue controller caps and original spacecraft/castle
pixel labels). Each has separate Deck 1/Deck 2
artwork. Existing saved themes retain their names and appearance. Those eighteen
choices apply to both decks together. Their original source artwork is included;
the builder prepares bounded caches before playback. Chassis and label artwork come from the approved reference images. Vinyl uses
TECHNO's circular grooves and separate reflection across all schemes. The old
per-scheme material sources remain available as historical comparison inputs.
Theme-specific native FWD/REV caps correct the lettering and use restrained finishes; the depressed face reuses the same artwork, type and border through the same chassis-texture batch. Each deck uses its own measured case bounds and control positions. All themes share NOIR's small paper-label size: a 50 mm radius, capped at half the record radius on smaller discs. Label artwork stays theme-specific; previews and label-positioned markers use the same sizing. Regions hidden by the reference EQ overlay are reconstructed from that deck's independent background, including the background beneath independently rendered FWD/REV controls. Moving fader caps are extracted from the reference at their natural proportions. Static source platters are removed beneath the native rotating surfaces; RISOGRAPH, ORBITAL, SUGAR and 8BIT rotate the concentric surface detail with the record while keeping illumination fixed through cached colors in the existing surface batch. Every retained theme keeps one base record-surface pass. PERFORMANCE and FULL use the same complete circular material and curved lighting, with fewer radial shading samples in PERFORMANCE. Lighting and material separation are prepared during the build; playback performs no asset preparation. Software renderers without geometry drawing retain a startup-composited static reference surface. BAUHAUS keeps its source grid outside the platter, including the reconstructed lines behind the right deck’s concealed panel. The verified display calibration is preserved.


**TECHNO** is a nineteenth choice: matched graphite housings, silver controls,
amber lamps and the cream / ivory-navy photographed record labels. Their
grooves and small labels rotate beneath a separate, slowly drifting reflection.
Both quality settings use complete 512-pixel records with spindle-centred concentric
grooves and unchanged photographed paper labels. Both retain the separate moving reflection.
No scheme loads the older FULL curvature shader during normal startup.
It adds 2,863,616 bytes of chassis/control textures and a 3,145,728-byte circular
record atlas, reusing the existing reflection. Original screensaver sprites stay
unchanged. Settings previews use the corrected circular art. Every scheme's
support mat and metal platter use the existing smooth 2048-pixel common base;
pixel-style schemes retain their own chassis, controls and strobe treatment.

Drag the chassis pitch fader to change that deck’s pitch. VINYL → PITCH RANGE selects a saved per-deck ±8% or ±10% limit; changing the maximum preserves the fader position and scales the current pitch proportionally (+4% at ±8% becomes +5% at ±10%). Touch and encoder edits share the limit. Palette is app-wide and always applies to both decks, regardless of CAMERA LINK; each palette retains distinct Deck 1/Deck 2 artwork. Settings previews both actual records. Older standalone label/material preferences are replaced by the saved theme.

In Settings, tap a card's ? button to read help in a distinct outlined popup. It explains the function, current value, allowed choices/range and factory default where useful. Help never appears automatically. It stays until interaction and centers within the Settings content area. Tapping the popup dismisses it without editing underneath; encoder input dismisses it and continues normal navigation or editing. The same ? toggles help open or closed. Help stays confined to Settings.

DISPLAY → SCRATCH MARKER offers LINE, STRIPE, ARROW, DOT and TAPE with actual record previews; MARKER COUNT controls 0–8 repetitions. Operator browses, push applies and Shift+push cancels. Textures are prepared before audio starts and reused during playback. Theme changes affect appearance only.

Optional source-BPM estimates appear on both deck lanes; the toggle is in MONITORS. Confidence locking resists brief weak, jittering or half/double-time readings once a tempo is established. Estimates do not synchronize the motors; silence, ambiguous rhythm or insufficient evidence can still yield no reliable result.

## Sound and mixing

Settings → VINYL → PICKUP selects DIGITAL, original PHONO, PHONO II or experimental PHONO III with a 50 ms transition. DIGITAL uses band-limited variable-rate reconstruction. PHONO adds a linear signed velocity pickup and record/replay equalization: slow strokes change level/tone, reversal changes pickup polarity, and a stopped record supplies no new pickup signal. PHONO II adds an eight-times oversampled loaded moving-magnet circuit based on published classic Concorde Scratch electrical values and 20 Hz IEC replay coupling. PHONO III adds arm and stylus damping through reversals and soft overload for loud strokes. Choices autosave per deck. Compare II and III at the same trim on the same passage. These models have no matched turntable validation. Touch quantization and control delay remain. See [research and model limits](PHONO_RESEARCH.md). Optional surface noise, needle effects and wear remain future work; they must never mask unintended playback crackles.

Settings → GLOBAL → AUDIO → X-FADER CURVE or utility RIGHT2 selects BLEND, SHARP, EQUAL POWER or LINEAR. The popup, setting and fader strip show both gain curves plus the active position. BLEND preserves the existing center-unity overlap. SHARP is the fast-cut overlap with 0–5 mm nominal cut lag. EQUAL POWER uses sine/cosine gains (−3 dB per deck at center); LINEAR uses straight fades (−6 dB per deck). Equal-power mixing assumes unrelated signals; identical in-phase material can still sum above unity. SHARP opens each branch close to its end, with short gain ramps to bound transitions. The global linked sample-peak guard can reduce the sum when necessary to prevent digital overload. Its fixed transport budget remains four alignment frames plus 60 guard frames, not a measurement of total latency. Configured cut-lag millimetres describe nominal 100 mm fader travel, not measured cut-in calibration.

The source-clock trajectory queue, sensor-aware STABILIZED tracking and DIRECT alternative are described in [MODEL.md](MODEL.md). Reference recordings, fine near-spindle gestures, high-frequency material, complete latency and manual release/scratch acceptance remain unverified. Sampled near-60-fps rendering and narrow numerical checks do not establish authentic turntable behavior under every workload.

Settings → VINYL → ADVANCED VINYL → HAND FOLLOW offers CURRENT (default) and experimental OBSERVER per deck. OBSERVER estimates motion from source-time coordinate intervals; it reduces ripple in slow steady fixtures but is not uniformly better on fast strokes. Changes apply on the next grab. Compare with the same pickup and PREDICTION OFF. Saved ACCURATE pickup selections migrate to PHONO II.

For audition material, `python3 tools/make-scratch-playlist.py DIRECTORY` generates original dry 90/110/130 BPM breaks and isolated kick/snare/hat tracks.

Continuous encoder edits share [zero/default holds](CONTROLS.md#shared-encoder-zerodefault-holds) across performance and Settings. Slipmat friction is excluded during the owner trial.

## Build and installation

Startup graphics are generated during the source build and packaged as lossless caches, including the original 2048-pixel neutral support mat. Normal startup skips retired per-theme vinyl lighting and curvature preparation. One 16 MiB support texture replaces the old 64 MiB atlas, with two 3 MiB shared groove textures for black and colored pressings; labels and control artwork retain their original resolution.

Use the source-first native Debian 12 ARM64 workflow in [BUILDING.md](BUILDING.md). It documents pinned inputs/checksums, builder-only dependency installation, optional Docker, selecting another revision/archive, validation, packaging, verified installation preserving user data, and source-only export. Users build runtime artifacts themselves; generated binaries, caches, downloaded upstream sources and personal recordings are excluded from source commits/exports. Existing application ID and data paths remain unchanged.

The chassis corner SLOW pads are removed. Use the metal rim and FWD/REV controls for direct platter interaction.

Drag the **metal strobe rim** to push the platter forward or backward. The vinyl follows through the slipmat; touching the vinyl itself still controls the record separately. **FWD / REV** pads beside the platter provide a hold-to-push alternative, with gradually increasing force and motor recovery on release. Both directions together cancel the push request. Pan/zoom to bring the rim or pads into view; Operator's mapping is unchanged.

USB capture stays open after first use when changing deck sources, with unused samples drained rather than recorded into another source. **USB WAITING FOR AUDIO** and the monitor's **USB WAIT** label indicate missing received frames, independently of RAM capacity. Normal silent USB samples still count as received input. History remains cyclic. An absent USB stream cannot supply new recorded samples.

In `data/status.json`, `input_health.usb` reports `stalled` when an active stream
previously advanced and has shown no progress for at least 1.5 seconds.
The once-per-second snapshots count `stalls` and `resumptions` and retain
`last_gap_seconds` between observed frame advances. These are session counters.
Stopping playback on the host can also cause a gap. The counters alone cannot
identify a driver fault. Monitoring never reopens capture or clears history.

BPM detection yields to playback and gestures. During scratching, file refills or slow frames, new estimates can take longer or stay blank. Completed file estimates remain available. See [playback priority](TEMPO_ANALYSIS.md#playback-priority).

On supported four-CPU Linux systems, display and audio workers use separate CPUs. File loading, prefetch and their decoder children use the first allowed CPU alongside analysis work, reducing competition during cache filling. The decks take turns filling distant parts of the cache and pause new speculative work during touch gestures. Loads, seeks and short reserves take priority. Filling the entire cache can take longer. Its capacity is unchanged. `GR2_CPU_SEPARATION=0` restores OS-selected placement. The runtime status includes the applied processing layout; unsupported CPU sets or affinity errors fall back automatically.

The tested instrument’s recurring USB receive freeze persisted with application mitigations alone. A finite physical comparison passed after restoring its original kernel-supplied USB driver; the prior override was retained for rollback. See [VALIDATION.md](VALIDATION.md) for the evidence and version-specific limits. Application installation does not change system drivers.

### Overview views and panel indicators

WIN selects Deck 1, FIL selects Deck 2, and MIX opens a centered view of both
turntables. Deck 1 stays on the left. Touch either deck badge, or hold MIX and press WIN / FIL in the combined
view, to focus Deck 1 / Deck 2 encoders and transport while keeping both visible.
Deck-colored badges, monitor headers and the top-left 1 / 2 / 1+2 indicator
share their colors; a filled badge and platter outline mark encoder focus.
Both records retain full opacity. The corner SLOW pads have been removed;
metal-rim dragging and the FWD/REV pads remain available.

Settings > Display > MARKER COUNT selects 0–8 evenly spaced rotating scratch markers; SCRATCH MARKER chooses their style with previews.
Marker style/count are global preferences, independent of Camera Link.
Vertical monitors stop below the top menu and above enabled lower bars.
The top row reads PITCH, BEND, STARTUP, BRAKE, VINYL TRIM. Turn BEND clockwise to catch up or back to slow down. Each turn renews a 160 ms nudge. Shift halves the step and disables acceleration. Shift+ENV toggles RPM.

STARTUP controls motor start-up time.

The launcher LED extension accepts named partial `leds` messages over the
existing input socket. A single-deck view lights WIN or FIL alone. In the combined view MIX stays lit and WIN/FIL indicates the focused deck. Changes to this group preserve other indicators. SETTINGS lights in Settings; MAC lights in the browser; MIX also lights in the guide; PRESET lights in the file browser. PLAY follows the
focused deck motor, REC its valid cue, ENV nonzero pitch, MOD active zoom compensation, EFX camera linking, PEQ the DJ EQ bank, and SHIFT the modifier. No recording light is
claimed for the continuous background capture. App exit clears its lamps.
See [launcher compatibility](BUILDING.md#launcher-compatibility).

Settings and browser text use the same Deck 1/Deck 2 colors as the monitors,
including headers, input-source values, help and status readouts. Combined
references use both deck colors. Active-deck badges keep colored lettering on
a dark tinted background, with the selected platter outline retained.

Active parameter labels, menu selection, edit feedback and encoder popups use
the focused deck color. In the combined view, touching/controlling either
record still uses that record's own color. Palettes retain distinct deck colors.

The top row always colors parameter names for the focused deck; values retain
the palette's neutral text color. Settings > DISPLAY > SCHEME adds ARCTIC
(ice blue/amber), PLUM (mint/orchid), SIGNAL (citron/coral), DESERT
(turquoise/sand), PAPER (petrol/rust on warm light surfaces), and NOIR
(steel blue/champagne). Monitor backgrounds and selected cards adapt to the
palette so the light theme keeps dark, readable waveform and label ink.

In the combined view, RIGHT4 zooms and RIGHT3 pans horizontally (Shift: vertically).
FX links absolute camera values between decks within the active view family.
Combined-view cameras remain separate from individual-view framing. With FX
unlit, each deck edits independently. RIGHT7 controls overlay opacity; Shift+RIGHT4 gives fine zoom.
Pan and zoom use smaller direct steps with moderate acceleration. Settings → GLOBAL →
CAMERA → RESET VIEW fits the focused table back into its half. Touch follows the same clipped projection,
so an enlarged Deck 1 cannot capture Deck 2 touches across the center divider.

The input-source popup uses four cards for Analog, USB, the other deck and FILE.
ACTIVE identifies the current source; PREVIEW identifies the pending choice.
Only Operator push applies it. The crossfader popup uses the same card layout
with proportional curve graphs. Shift+REC clears the current LIVE/FILE cue.
Source monitors show cue lines and offscreen cue flags, plus FILE track and loop
separators; vinyl cue artwork is unchanged. Hold MIX and press WIN or FIL to change focus.

Loading from the file chooser asks **Deck N: Load?**, with **Yes** selected.
Turn Operator to choose Yes/No, push to confirm, or Shift+push to cancel. Touch
Yes/No also works. The chosen ordered file list is frozen until answered;
No/cancel leaves the active playlist intact. SETTINGS > FILES > ASK BEFORE LOAD
is an app-wide toggle, enabled by default. It affects both Load and Preset.

The palette card previews both decks with their current theme-derived label and vinyl material. Neighboring decks
remain fully opaque away from display edges, then fade progressively across
the final visible portion of their chassis instead of being abruptly culled.

Source selection is a preview until its popup closes. Each turn restarts the
short timeout. Feedback-loop choices remain browsable and show a warning;
choosing an invalid route retains the current input when the popup closes.
The selector cursor advances independently of the active route, so a rejected
choice cannot trap the menu. Lane headers show the active source as ANLG, USB,
FILE or DECK1/DECK2 throughout the preview. Camera > INVERT PAN reverses both
pan encoders and Operator pan edits; direct numeric touch edits stay literal.

The combined view retains separate half-screen viewports, marked by a subtle
one-pixel vertical divider fixed at x=512, the center of the whole display.
Meter layouts never shift this divider or the equal 512-pixel viewports.
Focused zoom/pan stays inside its deck's half.

Vinyl colors follow the shared palette and deck-specific pressing; ALWAYS BLACK VINYL overrides both surfaces while retaining label artwork.

A loaded file or playlist is cued at its start while preserving the motor state at adoption: running stays running and stopped stays stopped. Play/Stop changes during decoding or a held-record wait remain effective. Reopening restores the remembered track/cursor without forcing transport, and loading does not affect the other deck. Failed/superseded loads, repeat/order changes and track seeks retain the current motor state.

The large, high-contrast selected-deck BPM field opens **Tap Tempo**. Tap each
beat: the draft updates after two taps and **USE TAPPED BPM** becomes available
after four consistent taps. Applying overrides only that deck; **USE AUTO**
restores automatic detection. **CLOSE** preserves the active reading and
cancels the draft. Operator push also taps; Shift+push or Preset closes.
Source/track changes and app restart restore AUTO. Applied values follow the
deck's pitch/RPM; they never change playback speed. See the
[complete popup controls](CONTROLS.md#tap-tempo-and-readable-bpm-field).

BEAT COUNTERS estimate original-source tempo, scaled by nominal RPM/pitch.
Scratching, holding and braking do not change the estimate or synchronize
playback. LIVE locks after consistent strong evidence, resists brief
conflicting readings, and only retunes small offsets after sustained evidence.
A genuine new tempo can replace the lock; octave changes require longer
confirmation. A known value can survive a break for up to 30 seconds; stale
capture cannot refresh it forever. Changing input or track resets the relevant
state. Both LIVE inputs use up to 16 seconds of recent source audio, without
buffering playback for analysis. The current source combines native spectral
pulse candidates with a bounded background beat-model worker to distinguish
quarter notes from repeating accents and subdivisions. Clear native pulses
remain supported; ambiguous music may need a full model window before locking.
FILE scans the whole track in separate background workers and combines weighted
rhythmic regions while ignoring silence. Reads, model requests and memory stay
bounded; short explicitly looped sources are tiled. Strongly conflicting levels
can remain unknown. Analyzer-versioned results are cached by source identity.
Automatic metre selection remains fallible; Tap Tempo provides manual correction.
Version 4 source passes its native build and finite physical application tests.
Final package installation/reopening and owner listening/feel acceptance remain
pending; see ROADMAP.md for the installed version and remaining checks.
See [tempo analysis](TEMPO_ANALYSIS.md) for methods, benchmark instructions and
unverified music/physical acceptance. EMBER uses
yellow Deck 1 and red Deck 2 vinyl, matching the deck accents unless ALWAYS
BLACK VINYL is enabled.


Settings save automatically and restore when reopening, including the selected
EQ/utility encoder bank, per-deck camera and waveform adjustments, shared marker/layout choices and all monitor
link switches. The fader bar handle and FADER percentage show current physical
position from the launcher feed. During pickup a thin target mark and PICKUP
percentage identify the saved audio mix; the first physical sample never
silently overwrites that saved mix. Before a sample arrives the handle is hidden
and FADER -- is shown. Pressed buttons, contacts, diagnostic overlays and active
transport are transient rather than saved settings.


CURRENT is the only scratch interpolation policy; the selector and PREVIOUS path have been removed. Older saved preferences cannot reactivate it. Per-deck EQ bands/trim and global CLASSIC/ISOLATOR type persist even though MIXER no longer duplicates the physical EQ bank. Global FILES saves repeat, order and track-selection action once; each deck restores its own playlist, playing track and selection cursor without a forced motor stop.

DISPLAY → SCRATCH GUIDE switches the live touch marker, spoke and spindle ring
on or off for both decks in every scratch travel mode and single/combined view.
It defaults ON and is saved globally, independently of Camera Link and the
rotating marker style/count. It only changes drawing. VINYL / SCRATCH RESPONSE
and ZOOM-INDEPENDENT TRAVEL apply per deck in Deck 1, Deck 2 and Deck 1+2 alike.
SETTINGS indicates Settings; MAC indicates the browser; MIX also indicates the guide.


Multiple fingers on one deck now form one grip. Their radius-weighted angular
motion rotates the record once, with resistance/cancellation for conflicting
motion. You can start with one finger, add others, release it and continue at
another angle without jumping the source position. A stationary remaining grip
holds the record; a moving grip supplies the release velocity. This is a fit
to touch positions, not pressure sensing. See [the complete controls](CONTROLS.md).


Settings has separate GLOBAL, DECK 1 and DECK 2 header tabs. GLOBAL contains
DISPLAY, MONITORS, AUDIO, WORKFLOW and TOOLS. Each deck has INPUT, VINYL,
MIXER, MONITORS, CAMERA and FILES. Global preferences never appear inside a
deck's VINYL setup. Every card identifies its scope. See [the complete control
reference](CONTROLS.md#settings-global-deck-1-and-deck-2) for every category.

Deck VINYL configurations remain independent, including pickup, tracking,
mass, slipmat, scratch response, zoom compensation, radius lock and pitch range.
COPY VINYL SETUP previews nine setup choices, including hand-follow,
for the other deck before applying, defaulting to Cancel. It requires
the recipient's held contacts to be released and preserves sources, playlists,
transport/cues, record size, cameras and mixer levels. Changing pitch range
preserves the recipient's fader fraction, scaling its numeric pitch accordingly.
CURRENT is the sole interpolation policy. Supported travel choices retain their behavior; retired ANGLE/LEGACY ANGLE preferences migrate to calibrated STANDARD while retaining zoom compensation.
MIXER shows VINYL TRIM and post-EQ DJ TRIM. The retired VINYL CUT is folded
into saved VINYL TRIM during restoration; its effective playback gain is preserved.

Schema 4 stores globals once and the two deck configurations separately.
Factory defaults stay unchanged. Legacy conflicting interface preferences are
reviewed explicitly on first upgrade; vinyl differences are preserved. No
preferences are saved until that choice, and the complete original preferences
are backed up before conversion. Closing the review leaves the old file intact.

When zoom compensation is OFF, release detection rejects isolated fast lift
spikes while retaining sustained spins and independent multi-finger grips.
See [the touch reference](CONTROLS.md) for scope and limitations.

Global → Audio → Advanced Audio → HF Energy Limiter adds optional stereo-linked treble reduction
above 4 kHz after mixing. It defaults OFF and is saved globally. The low band
and recorded sources retain their level; output peak protection stays active.
See [the full control reference](CONTROLS.md#global-audio-hf-energy-limiter).

Global → Audio → Advanced Audio → Scratch Prediction adds an experimental, saved OFF/ON choice
(default OFF). It can lead established scratching by up to 6 ms without seeking
on first touch or changing the measured cue/gesture. Each deck latches the
choice on its next grab. Prediction is bounded at track and sample-window
edges; it cannot advance a queue by itself. Physical feel remains to be tested.
See [the full reference](CONTROLS.md#global-audio-scratch-prediction).

Press Record while touching vinyl to set both the playback cue and a visual cue
under that finger. With several fingers, the first remaining contact sets the
location. Preset recalls that cue, cancels captured record gestures and discards old scratch-release motion. With playback stopped the head stays exactly at the cue; with playback running it resumes at the platter speed. A cancelled finger must lift before starting a fresh scratch. An invalid/expired cue leaves the current gesture alone; Shift+Record clears it. Without a vinyl touch,
Record keeps its normal cue-set action. Placement is independent per deck and
LIVE/FILE mode, and lasts for the current session.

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

8BIT keeps its pixel-art labels and controls around a complete circular PVC
record. Concentric grooves rotate beneath fixed scene lighting. PERFORMANCE
and FULL share the material; FULL samples the curved shading more densely.
This is cached material rendering, not a physical reflection simulation.

SUGAR reproduces the owner-approved illustrated concept with separate pink A/B
housings, satin ribbons, blossoms, ceramic FWD/REV caps, silver pitch sliders,
ruby lamps and cream SOFT POWER / HARD FEELINGS labels. The original source
board is included; its measured crops and uniform world scale preserve each
deck's proportions. Its ROSE / SUGAR INK surfaces share the reference record
material/lighting path; ALWAYS BLACK VINYL remains available. Select it with
Settings → GLOBAL → DISPLAY → SCHEME. Hold SETTINGS and turn Operator to
adjust the Settings item used last, with a popup showing its name, new value,
scope and type. Hold for 400 ms to show the current value; quick presses do
not flash the popup. Turning shows changes immediately. Shortcut popups are
hidden inside Settings, where the cards already show the values.
Choices wrap, switches toggle per detent, and numeric settings use the normal
encoder response. The remembered deck/global target survives reopening the app;
performance edits do not replace it. Release after editing keeps the view/menu.
An ordinary SETTINGS press toggles Settings; Shift+SETTINGS retains audio export.
The shortcut is inactive in load confirmation, calibration and guide inspection.
Reset/copy/calibration actions are excluded. No character or third-party logo is included.

LINE, STRIPE, ARROW, DOT and TAPE now use original image-created cue stickers:
ivory paper, graphite edges and ruby index details. Settings previews and the
record share one startup-cached transparent atlas and one draw batch for up to
eight markers. Existing names, placement, count and record-space rotation are
preserved. See [artwork source](app/marker_art/README.md).

FWD/REV pressed faces use image-created material relief while retaining each
normal cap's lettering, outline and color. The retained ten housings use the
same image-derived lighting field with their own printed metal caps. Both states
share the existing chassis texture and geometry batch; there is no colored
rectangle or generic dark overlay on held buttons. Their hit areas and nudge
behavior are unchanged.

8BIT is a separate retro-console theme alongside ARCADE. It uses original
pixel-art housings, PLAYER 1 spacecraft / PLAYER 2 castle labels, red/blue
controller caps, stepped rims and ruby lamps. Artwork and Settings previews use
nearest-neighbor sampling; measured independent deck bounds preserve the record
calibration and matched touch geometry. Pressed relief comes from the same
image-created pixel-control artwork with its own print/colors retained. Select
8BIT in SCHEME (then SETTINGS + Operator can keep cycling it). Existing saved themes are retained.

OVERLAY OPACITY is in GLOBAL / DISPLAY and keeps its shared scope and utility
RIGHT7 shortcut. Settings cards omit repeated DECK/GLOBAL scope badges.
ZOOM-INDEPENDENT TRAVEL is the clearer name for the former zoom compensation
switch; saved values, MOD and its behavior are unchanged. PHONO remains an
additional tone choice beside DIGITAL, PHONO II and PHONO III.


Global Settings / DISPLAY / SCREEN SAVER offers OFF (default), 30 seconds, or 1, 3, 5,
10, 15, 20 and 30 minutes of inactivity. Audio continues during the saver. Touch or panel input wakes it; use a fresh gesture to operate the app.
The setting is shared and autosaved. Tools brightness edits remain retryable
after launcher errors; ? help reports the error reason. See [CONTROLS.md](CONTROLS.md)
for wake handling and the full settings controls. Instrument-side protocol
checks passed; hand-operated controls, visible LED behavior and audible
continuity remain outside those checks. See [VALIDATION.md](VALIDATION.md).


Screen Saver TYPE offers **Blank**, **Bouncing Vinyl** and **Game of Life**.
All types leave the LCD backlight on and keep audio running. DIM LEDS offers
Disabled, LEDs Off, Low (25%) and Medium (50%) relative to normal LED brightness.
The launcher restores the normal LED level on wake, app exit/disconnection or
expired requests. LED dimming needs the updated launcher. Types and LED choices
are shared and autosaved; defaults retain Blank with LED dimming disabled.
Power savings have not been measured. See [CONTROLS.md](CONTROLS.md).

Bouncing Vinyl randomly selects one of three dedicated small-label records per
activation, independent of the deck themes, and spins it at 33 RPM. It travels
three times faster than the preceding saver (66 horizontal / 42 vertical pixels
per second), with mostly fixed reflections that drift gently without following
the label rotation. Sprites and the reflection field are preloaded before audio
starts; the record stays selected until the next saver activation.

An early arcade-style loading screen appears before the main app imports and
shows completed initialization stages in its progress bar. It uses the same
display as the performance view and adds no startup animation worker.

## Menu rendering and state publication

Routine preference autosaves and diagnostic status publication use one background
JSON writer. It retains one active job and only the latest pending snapshot for
each file, publishes through an atomic replacement, retries failed preference
saves and drains queued work on shutdown. Snapshot capture still runs on the
application thread; explicit synchronous saves wait for publication. The existing
one-time migration backup remains a synchronous safety check before adoption.
`status.json` includes `snapshot_monotonic` and bounded `state_writer` diagnostics
so a reader can distinguish the sampled time from delayed publication.

Unchanged Settings and browser content reuses one preallocated 1024×600 render
target (2,457,600 bytes). Visible values, focus, scope, theme, directory rows,
selection and loading state invalidate it. Popups and confirmations redraw every
frame. AUDIO's live fader graph, contextual help, marker chooser and animated
TECHNO Settings previews draw directly; unsupported render targets also use the
direct path. Performance artwork, resolution and audio processing are unchanged.
Software RGB comparisons and timing evidence are in [VALIDATION.md](VALIDATION.md#menu-and-persistence-optimizations--2026-12-19).
The current build also caches the stable encoder legend, composites only visible
monitor/bar regions and reduces waveform columns with a stereo ARM64 SIMD path.
Pixel comparisons retain the existing artwork, detail, opacity and waveform
samples. [Latest physical comparisons](VALIDATION.md#frame-pacing-physical-comparison-and-deployment--2026-12-20)
typically improve FPS 8–10% in the tested schemes, but frame spikes remain;
this is not a locked-60-Hz guarantee. See [ROADMAP.md](ROADMAP.md) for the installed
release and remaining frame-pacing work.
Owner listening and control-feel acceptance remain open.
