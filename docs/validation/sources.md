# Sources, USB cue, menus and tempo

[Validation index](../../VALIDATION.md) · [Current status](../../ROADMAP.md)

Historical evidence in original log order. Build identities, procedures and
open questions apply to the individual checkpoints. Use the current
[development rules](../../AGENTS.md) for all new work.

## Media browser and Settings cleanup — 2026-12-16

Installed release:
`7f9a94504ad2249212fd0de5259400e6fc3b0dfd47f6c8574c59ddb09e490a0d`.
PHONO remains available by owner choice. Scope badges are removed from Settings
cards; OVERLAY OPACITY is now in DISPLAY, with its saved/shared value and
RIGHT7 shortcut preserved. ZOOM-INDEPENDENT TRAVEL renames the existing switch;
its saved key and DSP/gesture law do not change.

The native Debian 12 ARM64 compile, C/audio/controller suites and worker/session
integration checks pass. After final Python-only hold/empty-state refinements,
all 561 Python tests and the file replacement/pipeline/queue/session integration
checks pass again before packaging. Native inputs remain unchanged from the
fully tested compile. The final package's Python modules and source provenance
are checked against the source tree. No existing scratch quality gate is relaxed.

Boundary fixtures cover a saved outside path, root-parent navigation, symlink
escapes and rejected outside selections. Independent held-contact fixtures
cover leaving/re-entering a button, cancellation, input loss and a modal dialog
cancelling underlying holds. Drawing checks cover held colors and new labels.
Native/worker cases cover held-clear rejection, an empty/silent FILE head,
stale publication rejection, LIVE-history/transport preservation, append playhead
retention, pending append accumulation, cancellation during decode and reload.

Protocol-driven checks on the real GR-2 confirm that both PARENT and
Shift+Operator remain at `/media`, Operator navigates directories, MAC opens
without a popup, LOAD appends one selected file to an existing one, CLOSE keeps
that playlist, CLEAR PLAYLIST empties the actual FILE head and LOAD works again.
The other deck is preserved and no audio underruns occur. A held SELECT ALL
button changes 8,496 pixels inside its native 180×50 rectangle; the action fires
on release, not press. Native frames were visually reviewed for that highlight,
the DISPLAY opacity card without scope badges and the empty-playlist caption.
This verifies application behavior through the instrument's input feed, not a
new human-finger sensor/alignment or USB hot-plug acceptance test.

Tests use an isolated synthetic playlist and restore the owner entry/preferences
with hash checks; no owner-data backups are created. A launcher startup failure
before app execution required restoring supervised startup. Final readiness is
verified from a fresh owner application with active audio, both decks stopped,
no held contacts, preserved playlists and zero underruns. Stock filesystems are
not remounted or modified. Retained vinyl artwork is preserved.

## Operator sampler and chooser ownership — 2026-12-16

Launcher commit `90d3909` moves sole panel reading/decoding to an independent
sampler. No decoder step multiplier, direction, four-transition threshold or
recovery mapping change. Launcher checks: 158 tests on host (14 platform skips)
and native Debian 12 ARM64 (one platform skip). Thread/order/timestamp, error,
overflow and handoff tests pass. Shared hardware reference records the measured
results separately in commit `f72021e`.

On the physical GR-2, the owner counted ten slow clicks clockwise, paused, then
ten counterclockwise. Before: nine clockwise and ten counterclockwise packets;
every received packet was handled by Cutglass. After: ten in each direction,
zero invalid Operator phase transitions and zero reported audio xruns. The
observed maximum sampler gap at Operator transitions was 2.659426 ms; the
run-wide maximum including startup was 7.093759 ms. These are finite observations,
not sampling-period or latency guarantees. Temporary phase tracing was disabled
after the count. Physical fast-turn/load coverage remains limited.

Cutglass adds visible-chooser ownership, ordinary turn/push after Shift opens it,
atomic timed-preview hold, press-time confirmation and rejected-route retention.
Its counters describe accepted packets, not physical detents. All 567 Python
tests and native two-deck session pipeline checks pass in the Debian 12 ARM64
build environment. Native/audio engine sources remain unchanged by this task;
the validated runtime's Python files and locked-source provenance were updated
and the resulting bundle verified before install.

Instrument protocol checks using the launcher's feed (not hand-operated knobs)
verified plain source selection, confirmation only on release, changed-candidate
invalidation, reciprocal-route rejection retaining the chooser, correction to
FILE, and a synthetic scratch gesture with zero reported xruns. Isolated fixture
preferences and entry were restored with owner preference hashes preserved.
On the final installed runtime, manual confirmation and a timed FILE preview
held past its 1.4-second deadline both passed; release applied the owned choice.
The original right-encoder bank was restored. Final state: both decks stopped,
no contacts, active output, zero reported xruns. This is workflow/protocol
validation, not post-DAC listening or complete scratch-fidelity acceptance.

Final runtime identity:
`2e6cca5d03eaa67890a3f900776bafe1f876879186343a5212d07a58f2626657`.
Installer hash/stat inventories verified owner data/preferences and launcher
metadata preservation; vinyl artwork files were unchanged. Stock filesystems
remained read-only.

## Shift input opening and browser deck targeting — 2026-12-16

Runtime `41af4ae2608c2a98f0d857bc7bc7a96423e22274c4139a505fa7c4ac1686e9c1`
contains both requested shortcuts. Shift+Operator push opens a persistent input
selector at the current source; release of that opening push does not apply the
choice. Shift+MAC toggles the target only while the browser is active, preserving
its folder, cursor and pending file selection. The destination deck owns later
LOAD/CLEAR PLAYLIST actions. Held actions are cancelled and load confirmation
blocks retargeting. Outside the browser, Shift+MAC opens it normally.

All 570 Python tests pass in the native Debian 12 ARM64 environment, including
source-selection ownership, cancelled push release, one-toggle-per-press,
selection transfer and destination-only load dispatch. Native two-deck session
pipeline integration also passes. Existing native engine and artwork inputs
were unchanged; locked-source provenance and changed Python runtime files were
updated, packed and verified before install. No new audio-fidelity claim follows
from these UI changes.

On the physical GR-2, an isolated synthetic playlist exercised the shortcuts
through the launcher's supported input feed. Shift+Operator push opened FILE
selection without applying on release; plain turn and push then selected and
confirmed. Shift+MAC outside the browser opened without changing deck. Three
browser target switches retained the selected file and folder depth; a repeated
held press did not toggle again, and releasing Shift before MAC caused no close.
LOAD confirmation blocked target changes. Confirming loaded the synthetic file
only into the target deck; the other playlist retained its one track. Ordinary
MAC open/close still worked. Reported audio xruns remained zero. These are
protocol-driven instrument workflow checks, not owner-operated button tests or
post-DAC audio measurements.

Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening the owner application. Retained vinyl
artwork files were unchanged. Stock filesystems remained read-only.

## Clear selection, replace and Shift append — 2026-12-16

The browser now labels CLEAR SELECTION accurately and only clears pending file
selection. It no longer calls file_clear or changes existing/pending playlists,
queues or transport. LOAD uses replacement; holding Shift displays APPEND and
uses FileDeck.append, retaining the existing append preparation/adoption rules.
Both operations target the selected browser deck and validate selected paths
against /media again. Confirmation explicitly names replacement or append and
freezes ordered paths and operation. Touch and panel load actions retain their
press-time Shift state. Preset/Shift+Preset loads/appends; focused LOAD also
supports Shift+Operator push to append, with parent navigation elsewhere.

All 573 Python tests pass in the native Debian 12 ARM64 environment, alongside
native two-deck session pipeline integration. Tests cover clear without a
playlist action, LOAD/APPEND labels, press-time modifier changes through touch
and panel release, confirmation ownership and replacement/append dispatch to
only the intended deck. Engine and artwork inputs are unchanged; changed Python
runtime files and locked-source provenance were packed and bundle-verified.

Physical GR-2 protocol checks used an isolated synthetic playlist and the
launcher's supported feed. SELECT ALL selected two files; CLEAR SELECTION
returned to zero pending files while the active one-track playlist remained.
A shifted touch load appended a second track; clearing selection afterwards
left both tracks intact. An ordinary touch load replaced those two tracks with
one. Reversing Shift state between down/up did not change either operation;
confirmation reported the owned operation. The other deck stayed empty and
reported audio xruns remained zero. These are protocol-driven instrument checks,
not manual button acceptance or post-DAC audio-fidelity measurements.

Runtime identity:
`5bf02c81349aed21e85808a7ea8fa3fc7015b47ef9600803c21eda241190f407`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening. Retained artwork was unchanged and
stock filesystems remained read-only.

## Shared folder bookmarks / favourites — 2026-12-16

The file-browser header has BOOKMARK and FAVOURITES. BOOKMARK adds the current
folder once; Shift with the same button removes its current/highlighted saved
path. FAVOURITES opens a shared ordered list; selecting a row opens the folder
without applying a playlist change. In the list the same quick-access key is
FILES normally (return to the previous folder) and REMOVE with Shift (delete
the highlighted bookmark). Shift+row/Shift+Operator push also removes a bookmark.
Header keys are reachable by Operator after the five footer actions. Shortcuts
are shared by both decks and persisted in browser_bookmarks in the normal
preferences; no new external file or user-data migration is needed.

All 589 Python tests pass on native Debian 12 ARM64. The sixteen bookmark tests
cover add/deduplicate, shared value roundtrip, quick-access navigation retaining
selected files, same-key/row/Operator deletion, Shift release ordering, changed
candidate cancellation, held feedback/text bounds, input-loss/mode cancellation,
missing paths, restored path filtering, changed symlink revalidation, scrolling,
shared target switching and an in-flight directory scan losing ownership to the
favourites list. Native two-deck session pipeline integration also passes; it
verifies both browser instances share one bookmark store, filters invalid saved
paths and writes/restores the sanitized bookmark list through real session
preferences. The native audio engine and retained artwork inputs are unchanged.
Only the validated Python runtime files and locked-source provenance were
updated before packing/verifying the bundle.

On the physical GR-2, protocol-driven input through the launcher's feed used
isolated synthetic folders/preferences. Adding the current folder saved one
bookmark; adding again left one. A second folder produced two. FAVOURITES opened
the list, and selecting each bookmark opened the appropriate folder. Pending
file selection remained at two. Changing browser target retained favourites
mode/cursor/selection and used the same bookmarks. Shift+the list's quick-access
button removed the highlighted entry while keeping the list open; releasing
Shift before touch-up preserved deletion intent. Adding the path again autosaved
both entries. Closing/reopening the actual application restored them and the
second path opened again. Shift+BOOKMARK removed that current saved folder;
Shift+Operator removed the remaining favourite without opening it. The saved
preference list became empty. Neither deck playlist changed and reported audio
xruns stayed zero. Captured instrument images showed the folder and favourites
headers/lists fully within 1024x600. These establish rendered fit and protocol
wiring, not manual finger alignment/button acceptance, storage-disconnection
hardware behavior or post-DAC audio fidelity. Missing-drive and symlink edge
cases above are software checks.

Installed runtime identity:
`e01973a1caf361f4ac6dd4f3d4d5d54e555af776cc84bd469be830a344e047c3`.
Installer hash/stat inventories verified owner data/preferences and launcher
metadata preservation. The isolated test restored the original application
entry and checked the owner preference hash before reopening the owner session.
Artwork files were unchanged and stock filesystems remained read-only.

## Grouped FILES / BOOKMARKS navigation — 2026-12-16

The former BOOKMARKED/FAVOURITES header is replaced by grouped FILES and
BOOKMARKS navigation buttons, with an accent underline for the selected view.
FILES is the default when opening the browser. Both buttons keep stable labels;
clicking an already-selected button retains the view and cursor. Opening a saved
path selects FILES at that folder. ADD BOOKMARK is a separate right-hand top-bar
action shown only in FILES; Shift changes it to REMOVE BOOKMARK. Its hidden
location in BOOKMARKS is excluded from drawing, touch and Operator action lists.
Shift+BOOKMARKS in its list retains removal of the highlighted shortcut.

All 591 Python tests pass in native Debian 12 ARM64, alongside the native
session pipeline integration. Tests cover idempotent navigation, selected-state
underline, header text bounds, separate add visibility/inertness, Operator access
and the existing bookmark, path-boundary, selection and modifier-ownership cases.
The engine and artwork inputs are unchanged; changed Python runtime files and
locked-source provenance were packed and bundle-verified before install.

On the physical GR-2, an isolated synthetic folder/playlist check used the
launcher's supported feed. FILES was selected by default; the separate add
button saved two folders. BOOKMARKS opened their list; selecting BOOKMARKS again
kept the list and second-row cursor. Touch at the hidden add-button location
left list mode and bookmark count unchanged. FILES returned to the folder view;
clicking FILES again retained the folder. Selecting a saved root path switched
to FILES at that path. Two pending selected files were retained across navigation.
Shift removal through the separate action and BOOKMARKS navigation key passed,
including Shift released before touch-up. Closing/reopening the browser selected
FILES again. Neither fixture playlist changed; reported audio xruns stayed zero.
Instrument screenshots showed the navigation group, selected underline and
file-only ADD BOOKMARK action within 1024x600. These are rendered-fit and
protocol-driven workflow checks, not manual finger alignment/button acceptance
or audio-fidelity measurements.

Installed runtime identity:
`bdf3668f9598efc06420cb0c6a166598a8e9c530504fe76283c9607733730b48`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and checked the
owner preference hash before reopening the owner application. Retained artwork
was unchanged; stock filesystems remained read-only.

## Bookmark actions, confirmed deletion and first parent row — 2026-12-17

BOOKMARKS now has only OPEN and DELETE BOOKMARK in its bottom bar. FILES retains
its existing five footer actions. OPEN uses the same saved-path activation as a
row tap. A retained bookmark focus keeps the last highlighted row targeted while
Operator navigates to a footer/header action. Empty-list actions do nothing and
hidden file actions cannot load from BOOKMARKS; Preset load/append is ignored
there. The list displays bookmark count instead of pending FILE selection count.

DELETE BOOKMARK and all existing Shift-removal shortcuts open a confirmation
with a frozen path, default NO, independently of ASK BEFORE LOAD. YES removes
only the saved shortcut and refreshes the list. NO, Menu, Shift+push, input loss
or view/deck changes cancel; the filesystem directory and playlists are never
deleted. The dialog labels the operation and states that only the shortcut is
removed. Bookmarks persist through the existing preferences path.

Every file folder has a synthetic directory entry named .. first. Constructor,
open/loading and successful/error scans all retain it. Its target matches
PARENT, clamped to /media. It is not a selectable audio file and never appears
in BOOKMARKS. Scan loading/error feedback is below the listing, clear of the row.

All 597 Python tests pass in native Debian 12 ARM64. Added/updated checks cover
only the two bookmark footer actions, no hidden load dispatch, OPEN from action
focus, retained/frozen deletion target, forced confirmation/default NO even with
load confirmation disabled, cancellation, empty lists, dialog content and
existing Shift shortcuts. Parent-row checks cover root/child/empty/loading/error
folders, first position, SELECT ALL exclusion and equality with PARENT. File
selection gesture tests were updated for the first parent row. Native two-deck
session pipeline integration also passes. Engine and artwork inputs are
unchanged; changed Python runtime files and locked-source provenance were packed
and verified before installation.

Physical GR-2 checks used the launcher's supported feed and isolated synthetic
folders/preferences. With ASK BEFORE LOAD disabled globally, OPEN activated the
last highlighted bookmark while Operator focused the footer, and touch OPEN
visited the surviving saved folder. Two pending FILE selections were retained.
DELETE from Operator focus asked first; pressing the default NO cancelled with
both bookmarks intact. Touch YES removed only the selected second shortcut,
kept its directory and saved the surviving first path. Touch NO and Menu cancel
of a Shift-removal prompt both retained that path. First-row .. navigation then
walked up each folder to /media; another .. and PARENT both stayed at /media.
Neither fixture playlist changed, and reported audio xruns stayed zero. Fresh
instrument images showed the first UP / .. row, only OPEN and DELETE BOOKMARK
at the bookmark footer, retained row highlight and the path-specific YES/NO
confirmation with NO selected. These establish protocol wiring and rendered
1024x600 fit, not manual finger alignment/button acceptance, physical storage
failure behavior or post-DAC fidelity.

Installed runtime identity:
`1cca608cee2571d86541ee1eac7f7a9d53f36834410d64552e0813be268cbe3c`.
Installer inventories verified data/preferences and launcher metadata
preservation. The isolated test restored the original entry and verified the
owner preference hash before reopening the owner application. Retained artwork
was unchanged; stock filesystems remained read-only.

## Five track modes, Shift+MAC and cue-recall residual motion — 2026-12-17

The owner selected the complete FORWARD → REVERSE → RANDOM → SINGLE REPEAT →
REPEAT ALL cycle. Settings TRACK ORDER and Shift+MAC use that same cycle. The
first three choose repeat OFF; SINGLE REPEAT/REPEAT ALL use forward order with
repeat SINGLE/ALL. The existing independent REPEAT card and saved combinations
remain compatible, including explicit display of legacy repeat+random/reverse.
The setting stays global; each deck keeps its track identity, playlist, seed and
transport. Shift+MAC replaces its former browser deck-toggle behavior, keeps the
view/folder/selection/target, acts once on press and remains owned if Shift is
released first. Normal MAC retains browser open/close. Browser mode feedback is
visible in its header; outside it the existing encoder popup gives brief order
feedback. Modal and inspection-only guide input cannot apply the shortcut.

The owner then reported cue recall failing after scratching/Play and clarified
LIVE input. A protocol probe tested LIVE and FILE independently. Before the fix,
all sampled cues stayed valid and immediate native recall positions matched,
but stopped playback subsequently drifted after scratching: the LIVE cue at
122843.46813036705 was later sampled at 128391.7409265764 after a 2x stroke
(5548.27279620935 source frames away). This is source-head movement at a later
status sample, not a physical touch/audio latency measurement. The code cleared
queued motion without clearing held/release state or residual mechanical speed.

Native case 15 now ignores invalid cues without disturbing a gesture; a valid
recall clears held/pending release/curved motion, seeks the saved cue and resets
record velocity to stopped or current platter speed. Stopped recalls also reset
residual platter speed/control integral/braking. The UI cancels captured
record/rim/nudge contacts before a valid recall so a later move/lift cannot
resubmit pre-recall motion. The cue coordinate is retained. Non-persistent status
metadata reports cue validity, cue/head position, retained bounds and the last
SET/CLEAR/RECALL result; it does not persist or fabricate cue bookmarks.

The new native cue_recall regression was compiled/run against the previous
engine and failed; it passes with the fix. It covers both signed old releases,
remaining/held/curved state, stable stopped position through 100 render blocks,
running-speed continuation and invalid-cue no-op. Controller checks cover
captured grip cancellation, later lift safety and invalid-cue contact retention.
The build script includes this regression in the standard native gate set.
The full native Debian 12 ARM64 build with --curvature-review passed its native
engine/audio/controller/decoder/cache/queue/session gates and all 606 Python
tests. Final help-caption refinement was followed by another 606-test Python
pass and native session pipeline pass before packing. Session integration also
exercises all five shortcut modes through real policy workers, verifies shared
adoption/transport and persists each requested repeat/order pair.

On the physical GR-2, isolated synthetic preferences and two two-second FILE
tracks exercised all five modes in the file browser, retaining two pending
selections, target and view. Duplicate MAC down and Shift-up-before-MAC-up
advanced once. SINGLE REPEAT retained the current second track across more than
one unit; REPEAT ALL traversed both tracks and crossed a complete playlist span.
Motor state remained running/stopped as selected. A held record retained its old
policy until release. Settings kept its view/focus during a full cycle, while a
load confirmation blocked the shortcut. The header image showed SINGLE REPEAT
within the existing 1024x600 layout.

The final cue probe checked LIVE after Stop, signed 0.5x/-0.5x/2x/-2x scratches,
Play and recall during an active held stroke. Every stopped head sampled exactly
the retained cue coordinate (zero source-frame drift); subsequent lift remained
at the cue. FILE stopped recalls after ±0.5x scratching likewise showed zero
drift. Running LIVE/FILE recalls landed at the native cue and continued playback.
All cue validity flags remained set in these cases. Reported audio xruns stayed
zero; neither fixture playlist changed. These protocol/native-coordinate checks
are distinct from manual performance acceptance and post-DAC listening/fidelity.
Existing FILE cue invalidation on record-timeline reconstruction is unchanged.

Installed runtime identity:
`e66840f052f63fdcc33ce8f8024d36e529caf55a6907c6da37631d612641c24c`.
The installer verified archive integrity and owner data/preferences/launcher
metadata preservation. The isolated test restored the original entry and
verified the owner preference hash before reopening; retained artwork files were
unchanged. Stock filesystems remained read-only.

## Brightness recovery and Screen Saver — 2026-12-17

Software-only validation: all 615 Python unit tests passed using display assets
regenerated from the current tracked source (including the existing approved
assemblies). The final expanded screen-saver navigation check also passed
(all seven saver tests). Six brightness tests cover IPC, shared settings,
read-only initial queries, delayed/stale/lost replies, capability recovery,
manual retries and delayed saved-level restoration. Saver checks cover all
nine choices, preference validation/projection, global touch/Operator editing,
bounds, inactivity deadlines, OFF/timeout changes, held controls, independent
wake contact cancellation, transport suppression, input reset and cumulative
analog motion/noise filtering. Existing help/layout and guide tests passed.

Initial suite attempts used missing or older generated artwork and failed its
asset checks; regenerating those assets resolved the failures without changing
renderer/artwork source. During the initial disconnected phase, no native runtime was packaged or
installed. The subsequent physical deployment below supersedes that installation
status. The source archive is exported from the task commit.

During those initial checks the physical instrument was disconnected. No hardware control, actual LED
brightness, screen blanking/wake, audio continuity or reopening acceptance is
claimed. The exact original supervisor LED error is unknown; the reproducible
application lockout is fixed, while diagnosis of a persistent hardware-side
failure awaits its actual error report on the instrument. No launcher PWM
configuration or stock OS was modified.

## Physical deployment: brightness recovery and Screen Saver — 2026-12-17

Built runtime source commit `9058c62` using the pinned native Debian 12 ARM64
workflow with `--curvature-review`, retaining the installed visual variant.
All 615 Python tests, 2,160 curvature cases and required native build gates
passed. Verified installer deployed release
`a85b4407c1d2856e18a8c45e6c936945bbf7ba3668c0b6443ace74b23b9a8144`
and preserved preferences, capture recordings and launcher metadata.

These are protocol-driven checks executing on the physical GR-2, firmware
1.8.4. They are separate from hand-operated panel/touch or audible acceptance.

- The original LED error did not reproduce after reopening. The launcher's
  existing query reported both brightness capabilities. Settings touch-value
  edits through the normal application input router produced PWM duty readbacks
  of 200000 (20%), 800000 (80%), 11765 (minimum, quantized to 3/255), and 1000000
  (maximum). An Operator edit from maximum read 980392. Screen brightness and
  the logical lamp-state map stayed unchanged; period/polarity/enable remained
  1000000/inversed/1. Original saved duty 70588 was restored. No PWM export or
  configuration change was made. This verifies hardware access and readback,
  without diagnosing the earlier failure or measuring illumination/flicker.
- SCREEN SAVER fits the complete native 1024x600 Settings frame, including its
  eighth category. Native capture inspection showed the ACTIVATE AFTER card
  and 30 SEC value fully visible. All nine choices were selected through the
  app router, shared by both decks, including wrap to OFF and Operator edits
  between 30 seconds and 1 minute.
- With 30 seconds selected, inactivity activated the saver. Observation started
  after status polling, approximately two seconds after the final input, and
  detected activation 28.31 seconds later. The captured 1024x600 RGB frame was
  entirely black. Both transport flags stayed unchanged, output frames
  continued advancing by over 20 seconds of audio, and no new xruns occurred.
  This is stream/counter evidence, not a listening or loopback fidelity test.
- A waking PLAY press/release did not change either deck's transport. A contact
  held beyond 30 seconds prevented blanking, cancel released it, and subsequent
  inactivity blanked the screen. A waking tap on the timeout card was consumed
  through release, leaving 30 seconds selected and no contact held.
- All choices were selectable; the 1-minute value autosaved and survived a
  controlled close/return to launcher/reopen. The complete original preferences
  were retained in memory and restored without creating a device data backup.
  LED level and Screen Saver OFF were restored, along with transport/focus.

Final reopen through the normal instrument launcher service also passed:
Cutglass was left running with Screen Saver OFF, both brightness values restored,
no brightness errors and zero reported xruns.

The initial screenshot probe exceeded its 10-second diagnostic deadline. A
repeat with a 30-second allowance captured the Settings and blank frames and
completed all checks. No application source workaround was needed.

Remaining acceptance: hand-operated touch/panel gestures, perceived LED
brightness/direction/flicker, and audible playback continuity. If the LED error
recurs, capture its launcher error from Settings help/status. No stock OS
filesystem was remounted or edited for this deployment.

## Display / Screen Saver subpage — 2026-12-17

All 618 Python tests passed with current prepared source artwork. New checks
cover touch entry/back without changing timeout, Operator entry/edit/parent
levels, parent focus restoration, category rotation skipping child pages,
exclusion of navigation from last-setting shortcuts and saved-page compatibility.
Existing global ownership, settings help/layout, guide and saver checks passed.
Native Debian 12 ARM64 source build of `a8e7287` with the retained curvature
variant passed all required gates. Verified installation deployed
`4e44ae5978c53dc7e6b6131fd817b90a45149b498e8848be9e511868c6cef5cd`
without changing preferences, recordings or launcher metadata.

Protocol-driven checks on the physical GR-2, firmware 1.8.4:

- Native 1024x600 captures show the compact Screen Saver entry above all fourteen
  existing Display cards, with seven sidebar categories. The child shows the
  Display back bar and unchanged timeout card. Both pages fit; Display remains
  highlighted while inside its child.
- Touch entry/back and Operator entry/edit/parent navigation passed. Entry
  preserved the selected timeout and last-setting binding. Returning focused
  the Display opener. Category rotation skipped the child page.
- Shift+WIN/Shift+FIL retained the subpage while selecting either focused deck;
  the timeout remained shared. No unimplemented Type selector was introduced.
- Actual 30-second inactivity activated blanking from the child. A waking tap
  on its timeout card was consumed, leaving the value unchanged and no held
  contacts. Both transport flags stayed unchanged, output frames advanced by
  more than 20 seconds of audio, and no new xruns were reported.

- The 30-second choice survived controlled close/return to launcher/reopen.
  The complete original preferences were retained in memory and restored without
  an on-device data backup. The owner's existing 30-second setting, brightness,
  transport and focus were restored. Cutglass was left open under the normal
  launcher service, reporting zero xruns and no brightness errors.

The first probes were revised to handle a pre-existing 30-second setting and
an already sleeping display: the fixture now wakes the app deliberately and
uses distinct OFF-to-30-second transitions before asserting edit results. This
avoids matching stale state or mistaking a consumed wake for a Settings click.
No application source workaround was needed. These are instrument-side protocol
and rendered-frame checks, not hand-operated touch/panel or listening acceptance.

## Historical saver prototype checks — 2026-12-17

Display Off was subsequently withdrawn by the owner. Its app choice and
backlight-control protocol are removed from the final implementation; retained
checks below describe the prototype, not the current shipped feature set.

Host suite: all 624 Python tests passed. New checks cover all Type/Dim LEDs
choices, validated global preference projection, Conway blinker/glider/wrapping
rules, bounded continuous reflections and speed, prepared pressing texture reuse,
black-frame behavior, bounded/reseeded Life and no catch-up bursts, and lighting
capability gating/lease renewal/wake transitions/stale replies. Existing timeout,
independent contact, navigation/help/layout and guide checks remain passing.
Native build and physical deployment checks follow when complete.

## Final three saver types and LED-only lighting — 2026-12-17

The owner withdrew Display Off. It is absent from both the app choices and the
launcher saver operation. All three modes keep the LCD backlight on. The API
rejects unknown fields, including the retired backlight-off field, before any
hardware write. Normal screen brightness retains its minimum/maximum bounds.

Native Debian 12 ARM64 build of app source `2acb5de` passed all 624 Python tests
and all required native gates with the retained curvature variant. Launcher
source `0ad5f01` passed its verified native bundle build: 166 tests, one ALSA
environment test skipped. Installed application release:
`0566c366955642eff3f53d334fab57d9d5b0fc66abb3e751beb3acac3e54f4cb`.
The hardware-owner update verified its installed baseline and source checksums,
preserved other launcher modules/configuration/favourites, and updated only the
lighting/supervisor sources and their documentation/checksum inventory.

Instrument-side protocol checks on the physical GR-2, firmware 1.8.4:

- Blank retained backlight brightness 56 and normal LED duty 70588, with a fully
  black captured frame. Bouncing Vinyl moved and rotated; a final native frame
  confirmed its existing printed label is overlaid, centred on the grooves.
  The initial material-only label omission was corrected without changing the
  performance renderer or artwork. Game of Life visibly populated its grid and
  advanced generations (generation 15 / 1320 live cells in the sampled frame).
- Low LED intensity read 17647 (25% of 70588) and Medium 35294 (50%). All normal
  saver checks retained backlight 56, normal saved brightness, logical lamp
  assignments and transport flags, advanced output frames and added zero xruns.
- A single valid LED Off request on the app's supported IPC endpoint, with no
  renewal, set duty to zero while retaining backlight 56. The app ignored the
  diagnostic request ID and kept running audio; the launcher independently
  expired and restored the LED level. This final test did not pause the app.

The earlier prototype freeze/backlight-off observations above are historical;
they are not features or faults of the final LED-only implementation. No wattage
or photometric savings measurement, manual LED visibility/flicker confirmation
or hand-operated touch/panel acceptance is inferred from these protocol checks.

Final LED-only completion: the unrefreshed supported LED request restored duty
70588 after 2.995 seconds, with backlight retained at 56 and no added xruns.
Dim LEDs Off was also selected in the UI with Game of Life; actual LED duty
was zero and normal app exit restored 70588. Type, LED choice and 30-second
timeout survived reopening. The complete original preferences were retained in
memory and restored without an on-device data backup, including the owner's
Bouncing Vinyl selection, 30-second timeout, Disabled LED dimming, normal
brightness and transport/focus. PWM period/polarity/enable stayed unchanged.
The final reopened app reported zero xruns and was left under the normal
launcher service. Display Off remains excluded.

## 33 RPM, per-activation random pressing and LEDs Off wording — 2026-12-17

All 626 host Python tests passed. Rotation checks establish 198 degrees after
one second and a full turn after 60/33 seconds, with matching material/label
phase. Forced Deck 2 then Deck 1 choices use different atlas sources and the
correct label texture; selection is made once per session, snapshots theme/
black-vinyl state, and reselects for a new activation token even without an
observed awake frame. UI reads LEDS OFF while old saved OFF values still restore;
DISABLED stays distinct. Native build and physical deployment checks follow.

Native deployment completion: source `e769c5a` passed the full native Debian 12
ARM64 build (626 Python tests plus required native gates and retained curvature
variant). Verified installer deployed
`258288dc0ff19d5b8b0152062061ce8876d3c6da4af734dfe748f5399e167e2e`
without changing preferences, recordings or launcher metadata.

Protocol-driven physical GR-2 checks opened Settings and confirmed the visible
LEDS OFF caption in a native 1024x600 capture. Two separate 30-second idle
activations each reported a 33.0 RPM rotation from frame phase/elapsed deltas;
material and label use the same rendered angle. The copied theme/black-vinyl
state and selected deck stayed fixed within each activation, the record remained
in bounds, focus stayed unchanged and no added xruns occurred. Both random
activations selected SILVER Deck 2; this is a permitted repeat, not evidence
of alternating sides. Forced unit outcomes verified Deck 1/Deck 2 atlas and
label selection and a fresh random call per activation.

The complete original preferences were retained in memory and restored without
an on-device backup. Saver type/timeout/LED choices, brightness, transport and
focus were restored. The app remains open via the normal launcher with zero
reported xruns. These establish animation/protocol behavior, not mechanical
RPM, audio fidelity or new hand-operated acceptance. Display Off remains absent;
all saver types retain the backlight.

## USB headphone cue implementation — 2026-12-17

Source adds independent USB-host cue output, global device/source Settings,
Utility RIGHT1 cue selection, unchanged TOP5 trim and Shift+RIGHT1 recording
input preview. Shared Phones readings set cue gain; onboard/main routing stays
with the launcher. See [implementation/setup](../../USB_HEADPHONE_CUE.md).

Native cue checks establish unchanged main PCM when cue is enabled, exact
selected post-EQ deck stems despite zero main crossfader contribution, stereo
linkage, bounded queue fill and windowed-sinc reconstruction. Four independent
90-second simulated-clock runs at -500/+500/-1,500/+1,500 ppm settled near
640 queued frames after each 128-frame consumption, with no overflow/starvation
and normalized reconstruction RMS approximately 0.000000168. These are native
software fixtures, not real USB clock/analog measurements. Failure cases cover
absent output, partial writes, persistent EAGAIN/no-progress timeout,
disconnect/reopen and shutdown. Tests also prevent replay of stale queued audio
after producer starvation. Python checks cover discovery and stable connection
identity, missing-device persistence, global settings, discrete controls,
recording-input preservation and valid unchanged launcher volume state.

A source-built ARM64 benchmark was run on the physical GR-2, pinned to CPU 0
while the existing application continued running. Each mode measured 4,000
128-frame two-deck render blocks with synthetic audio; it opened no PCM device:

| Mode | Mean thread CPU/block | P95 | Maximum |
| --- | --- | --- | --- |
| Cue off | 0.364815 ms | 0.395666 ms | 0.500592 ms |
| Cue bus | 0.402807 ms | 0.434277 ms | 0.502593 ms |
| Cue bus plus resampling | 0.425356 ms | 0.461166 ms | 0.562889 ms |

The observed added mean compute cost was 0.060541 ms per block (about 2.27%
of one core at 48 kHz/128 frames). This finite computation test does not include
real USB scheduling, negotiated PCM conversion, sustained dual-device operation,
listening or end-to-end physical latency. It is not a streaming acceptance test.

The owner connected a Tonverk to the upper GR-2 USB-A socket. Initial physical
kernel diagnostics reported hub-port-2 enable/enumeration failures and suggested
a cable problem; no Tonverk USB audio endpoint appeared at that stage. No test
tone was sent without a positively identified separate output. A known data
cable/reconnection was requested. This is a connection blocker, not evidence
that the Tonverk driver or audio format is incompatible. The Tonverk manual's
USB AUDIO/MIDI and USB AUDIO IN → OUT EF settings are documented candidates.
Actual cue playback/isolation, knob behavior, moving-device selection,
unplug/reconnect, simultaneous USB-C input, sustained xruns and analog/physical
latency remain pending until an audio device enumerates and is tested.

Tonverk follow-up: replacing the cable established USB 1-1.2 on the owner-reported
upper socket. The existing snd-usb-audio driver autoloaded but initially exposed
only MIDI, with `bogus bTerminalLink` errors for audio interfaces 4/5. Physical
USB descriptors showed separate MIDI-control and UAC2 audio-control functions.
Rebinding only the Tonverk with UAC2 control first restored stereo playback
at 48 kHz / S24_3LE and four-channel capture. A quiet four-second synthetic
left 440 Hz, right 660 Hz, then both test completed through that PCM; the owner
confirmed hearing all three stages on Tonverk headphones. The initial unprivileged
open failed due to root-only device nodes; the existing launcher session runs
with the required access, and the successful test used that privilege.

The production selected-device workaround was then exercised on the physical
unit: rebinding MIDI control first reproduced the PCM-less failure; production
discovery identified the repair candidate; audio-control-first recovery restored
the same selected identity and playback PCM. No module installation, OS-file
write, stock remount, main PCM change or USB-C gadget rebind was performed.
This is a transient workaround; the installed driver was not replaced.
The earlier paragraph records the initial failed connection stage, not the
current compatibility state. Integrated cue performance and physical latency
still require the separate tests below.

Initial integrated run found a cue startup defect: the Tonverk hardware FIFO
consumed the primed software queue, leading to repeated cue starvation and
EPIPE/reopen. Main playback and both analog/USB-C capture streams retained zero
underruns. The run was stopped before the endurance gate; owner preferences,
recordings and launcher metadata were restored. This failed candidate is not
streaming acceptance. Cue was disabled while the fix was prepared.

The corrected priming window includes the negotiated hardware buffer before
starting cue consumption. A native regression drains hardware buffers of
288/576/1,152/2,048 frames before any producer progress, then verifies continued
bounded delivery without starvation. A subsequent explicit 15-second Tonverk
stream test on the physical GR-2 accepted 719,360 frames, with zero cue xruns,
queue resets and starvation, queue fill 682 frames and ratio 0.999914535; actual
PCM buffer/period were 576/144 frames. The existing main application kept running.
This finite standalone transport check precedes the integrated repeat below.

Accepted integrated release:
`9b92db10727bed7a2bcafa20651e54038f95630578ed22533c47c1492a79c628`.
The native Debian 12 ARM64 source build passed all 632 Python tests and required
native gates; the retained renderer variant was built explicitly. The optional
transport diagnostic also compiles with warnings treated as errors and opens
no device without an explicit PCM argument.

Physical application-feed checks passed MAIN / DECK 1 / DECK 2 selection on
Utility RIGHT1, unchanged recording inputs, global Settings output OFF/on and
source touch editing, main crossfade changes with cue retained, two simultaneous
12-second scratch gestures, independent cue/main operation during a controlled
USB-driver disconnect/reprobe and automatic Tonverk repair, and safe guide
inspection with LIVE CONTROLS OFF. The latter disconnect was a volatile sysfs
reprobe of the external device, not physical cable removal. Phones gain agreed
with the launcher's cubic ADC mapping within one count in the final run; the
monitor permits eight counts for sampling/noise. Manual knob travel/listening
acceptance is distinct. Physical Settings and guide captures were inspected
at 1024x600; new cards, status, labels and explanations fit.

The final endurance workload used two synthetic FILE decks, analog and USB-C
background capture, the Tonverk cue, and a fitted combined view. The screensaver
was disabled. Results over 180.224896 seconds (92 observation samples):

| Counter | Advance / result |
| --- | --- |
| Main accepted frames | 8,552,568 |
| Cue accepted frames | 8,551,168 |
| Analog captured frames | 8,552,556 |
| USB-C captured frames | 8,552,544 |
| Added main / cue / USB capture xruns | 0 / 0 / 0 |
| Added cue queue resets / starvation | 0 / 0 |
| Cue queued input frames | 542.264–933.369 |
| Cue resampling ratio | 0.999427381–1.001044714 |
| Cue negotiated buffer / period | 576 / 144 frames |
| Main negotiated buffer / period | 288 / 72 frames |

Observed fitted-view FPS was 29.21 mean in the preceding cue-OFF phase and
40.12 mean during the subsequent cue-ON endurance phase (minimum 37.05).
These sequential phases straddle gestures/warmup and are not an isolated FPS
A/B benchmark; no rendering improvement is attributed to cue. The finite CPU
comparison above is the separate compute-cost evidence.

Some monitoring attempts flagged repeated capture counters from application
JSON and were stopped/retried. Both input counters could repeat together while
a direct ALSA snapshot showed RUNNING capture, available data and hardware/
application pointers roughly one second ahead of the JSON counter. The final
input/output frame advances agree within a block over the complete window.
Those repeated telemetry samples do not establish a hardware USB receive stall;
those telemetry samples alone are not classified as receive failures. A later
LIVE test below separately checked the hardware pointers. The earlier, independently
documented USB receive-stall investigation remains open and was not repaired
or closed as part of cueing. Test-helper geometry/gain-sampling corrections did
not change runtime code or loosen waveform/audio gates.

The verified installer preserved preferences; recordings and launcher metadata
hashes remained unchanged. After test profiles, original playlists, settings,
transport, view/camera and last-setting shortcut were restored. Tonverk remains
selected with MAIN as the new cue choice. The original 30-second screensaver
setting was restored after the checks. No stock OS filesystems were made writable.
Delivered analog isolation, end-to-end headphone latency, manual knob operation,
actual cable removal and the lower USB socket still require their own evidence.

### Subsequent LIVE USB source check and receiver blocker

The owner enabled a host USB stream, so a separate LIVE source check followed
the FILE/background-capture endurance run. Deck 2 was temporarily set to USB
LIVE at normal pitch/RPM and reduced playback trim, Phones to DECK 2, and main
to Deck 1 (mix 0). The screensaver was disabled. The initial direct capture
pointer check stopped advancing. A positive control then used an explicit
continuous eight-channel 48 kHz float CoreAudio producer targeting the GR-2;
its callbacks and frame counter continued advancing.

A 45-second observation with that producer found 44 consecutive non-advancing
hardware/application-pointer intervals, zero source RMS/peak over 192,000
native diagnostic frames, and no USB capture progress. A controlled volatile
USB-C gadget reconnect completed successfully, followed by a fresh CoreAudio
producer and another 45-second LIVE check. That repeat again had zero capture
hardware/application-frame advance and zero LIVE source RMS/peak. The main
mix remained 0 (Deck 1), while cue accepted 2,090,880 frames and main/cue added
zero xruns. This is a confirmed receive freeze, unlike the repeated application
telemetry samples in the preceding endurance run. Zero xruns and RUNNING state
alone are not proof that capture is delivering data.

The symptoms match the previously documented USB receive problem; no new exact
root cause or installed-driver source provenance is claimed. The transient
reconnect did not fix it. No kernel module was replaced, no per-app driver
switch was introduced, and no stock OS file/remount was used. LIVE USB-C input
therefore remains blocked in this state even though USB-A cue output is healthy.
The successful three-minute FILE/background-capture window is retained as its
own finite result, not generalized into reliable LIVE USB acceptance.

Original preferences, playlists, view, transport, 30-second screensaver setting
and recordings were restored after both LIVE checks. The new Tonverk output
selection remains MAIN. Temporary native audio/transition diagnostics were
removed after computing scalar RMS/peak results; no personal audio or file
names are included in source or this report. Source build and cue-output gates
pass; receiver reliability, physical headphone latency and manual acceptance
remain open.

## USB headphone cue latency profiles — 2026-12-17

The owner reported main/USB phones misalignment with both LIVE USB and FILE.
The existing output paths explain source-independent lag: cue adds its own
software reserve, PCM/USB buffering and 64-frame peak-protection lookahead.
Main retains its existing 6 ms buffer. No stock OS/module/boot write or remount
was used, and this task does not change or diagnose the separate USB-C receiver.

Added saved global USB PHONES BUFFER: FAST defaults to a 384-frame (8 ms)
reserve, 4 ms PCM request and 64-frame writes. ROBUST retains 768 frames (16 ms),
12 ms and 128-frame writes. The cue thread requests FIFO priority 8 below
main/capture; failure is reported and GR2_AUDIO_REALTIME=0 is respected.
Queue-error smoothing separates producer/USB block phasing from clock drift.
Hardware startup primes with bounded silence before consuming fresh cue audio,
rather than assuming the reported PCM size covers all USB staging. Device and
profile changes reopen cue alone. Main PCM, capture, shared volume ownership
and routing stay intact. The Audio footer/help, guide and user documentation
warn that USB phones can lag main in LIVE and FILE and are not sample-synchronized.

The native Debian 12 ARM64 retained-renderer build passed 633 Python tests and
all required native gates. Cue tests exercise both profiles at +/-500 and
+/-1,500 ppm for 90 simulated seconds each, stereo/reconstruction, unchanged
main PCM, overflow/starvation, missing devices, partial writes, prolonged
EAGAIN, disconnect/reopen and shutdown. A finite independently timed fake PCM
with 192/576/1,536 frames of staging but a reported 192-frame buffer verifies
that startup does not drain the software reserve. Settings/help/guide checks
cover global persistence, invalid/default profiles, discrete selection and fit.

Physical Tonverk tests used the upper USB-A connection and synthetic audio.
The initial 256-frame-reserve experiment repeatedly starved and was rejected.
The revised 384-frame/silence-prime path passed a 15-second standalone stream
with zero xruns, starvation or resets (192/48-frame negotiated buffer/period).
A separate 45-second ROBUST stream passed with zero errors (576/144 frames).
These finite stream tests do not establish end-to-end analog latency.

Integrated physical comparison used two synthetic FILE decks, active analog/
USB-C reader ownership, normal rendering with screensaver OFF, and DECK 1 cue.
Each profile ran for 90 seconds with 90 consistent telemetry samples. Both
reported zero main/cue xruns, cue starvation or overflow resets; real-time cue
scheduling succeeded. USB-C reader ownership is not proof of fresh USB input.

| Profile | PCM buffer / period | Cue queue, min / mean / max | ALSA cue delay | Estimated extra cue delay, min / mean / max |
| --- | --- | --- | --- | --- |
| ROBUST | 576 / 144 frames | 559.7 / 700.7 / 842.7 frames | 1,024–1,152 frames | 28.7 / 32.8 / 36.3 ms |
| FAST | 192 / 48 frames | 265.5 / 355.3 / 470.5 frames | 352–384 frames | 8.5 / 10.6 / 13.0 ms |

The estimate is `(cue queued + reported cue PCM delay + 64-frame cue guard -
reported main PCM delay) / 48`, for 48 kHz audio. Driver telemetry is sampled,
not a simultaneous loopback measurement; pending writes, processing phase and
the interface's unreported internal conversion/processing add uncertainty.
The roughly 22 ms reduction supports reduced software/USB buffering, not a
claim of measured headphone-to-main analog alignment. Independent clocks remain
unsynchronized. No automatic main delay was introduced.

ROBUST/main counters advanced 4,294,400 / 4,295,680 frames between sampled
endpoints; FAST/main advanced 4,320,064 / 4,320,640. Sample endpoints follow
application telemetry publication, so they do not have exact 90-second phase.
Rendering remained active; this was not a controlled renderer benchmark.

Touch and both directions of injected Operator rotation selected FAST/ROBUST
through the production Settings router; these were protocol-driven checks,
not owner-operated knob acceptance. Fifteen seconds of simultaneous injected
scratching held both decks, released independently and added no main/cue xruns,
starvation or resets. The test release was
`741724ee6dff517cf4cc75187f054c099f50d3ab939160ec6179f75f90949edb`.
Original preference bytes were held only in RAM and restored after testing;
recording hashes and launcher metadata remained unchanged. Deck 1 returned to
LIVE USB, Deck 2 to its original FILE mode, phones to DECK 1, original transport/
view/focus, and the saved 30-second screensaver timeout. FAST remains the new
default. The physical screen capture confirmed the ninth Audio card and the
persistent warning fit the panel. It also exposed a wrapped USB-name/hint
collision; the final UI suppresses the redundant hint on compact multiline
cards while retaining the complete device label and help access.

Final UI release
`77af3e6aadf07551dcda7d1f1c777471d9fd1aba74ff301add7383e62e5606cd`
passed the complete 633-test Python/native build gates again, verified bundle
installation and reopening. Its native audio library and session/control/
routing Python files are byte-identical to the integrated-test release above;
only the compact-card hint drawing changed in runtime code. A final physical
screen capture confirmed the device name no longer overlaps its hint, all
nine cards fit and the warning remains visible. More than 15 seconds of final
main/cue progress added zero xruns, starvation or resets. Installer preference
bytes, recording hashes and launcher metadata checks passed. Original LIVE USB/
FILE modes, DECK 1 cue, transport/view/focus and 30-second saver were retained.
No analog loopback or new owner-operated listening/knob acceptance is claimed.

## LIVE USB receive recovery follow-up — 2026-12-17

On installed release
`77af3e6aadf07551dcda7d1f1c777471d9fd1aba74ff301add7383e62e5606cd`,
Deck 1 selected LIVE USB while native capture reported zero frames and direct
ALSA snapshots had RUNNING/hw_ptr=appl_ptr=0. Main/cue output continued with
zero xruns. The current launcher had no recovery worker; normal startup
integration remained present. Starting the existing version-checked helper
enabled its recovery mask but did not restore frames during a known positive
Mac CoreAudio test producer. This observation limits the helper-only remedy.

One controlled volatile USB-C gadget reconnect with the helper active restored
the existing Cutglass capture worker, with one recovery and zero capture xruns.
Seven two-second sample intervals advanced frames 90,528 -> 764,688 with input
waiting false, zero reported data age, and zero main/cue xruns. Mac default
output/system-output selections were preserved by UID. Two further host
producer stop/start trials added 144,768 and 144,816 frames over three-second
snapshots without another capture recovery or main/cue xrun. No app restart,
recording clear, saved preference overwrite, source/transport/fader command,
OS/driver write or gadget-descriptor change was used. Test tones were stopped
and no captured audio was exported. Idle host input then correctly waited for
another producer. The live-session helper remains active until launcher exit;
normal startup integration remains installed. This is finite receiver recovery
and does not establish continuous endurance or audible artifact-free reception.

## Periodic LIVE playback fade — 2026-12-17

The owner reported intermittent fading and apparent long-phrase repetition
on both main and USB headphones. Physical state: Deck 1 LIVE USB, 33⅓ RPM,
pitch +0.0009487126685471292 (+0.094871%), MAIN headphone cue and main crossfade
at Deck 1. USB capture advanced continuously, waiting false, with zero main/
cue xruns. A 45-second status observation showed playback lag repeatedly
shrinking to roughly 1–3 ms, then returning to roughly 20–22 ms at the native
LIVE boundary. Playback never sought backwards in those samples. This matches
the source's existing future-boundary fade/wait, not a capture stop.

A four-second/192,000-frame native diagnostic confirmed strong raw source
through the fade: consecutive half-second raw RMS values stayed 0.286–0.356
full scale, while output RMS fell from 0.0796 to 0.00000637. Playback gain
minimum was zero, maximum 0.896914, with 95.1927% of frames below 0.5. Every
source position advanced, with no backwards or stationary frames; maximum
step was 1.00094871223. Source inspection confirms the retained boundary
applies a 512-frame fade with reconstruction support and waits for 1,024 frames
of renewed headroom after catching the live frontier. A slight positive pitch
continually consumes that reserve. PHONO protection, source gain and other
processing were left enabled as selected by the owner.

ENV reset pitch to exactly zero; Shift+Play returned to fresh LIVE without
changing the motor/source/mix. A 44.61-second observation then advanced USB/
main by 2,169,936 / 2,169,944 frames, with no input waiting, no backwards heads,
zero pitch throughout and zero main/cue xruns. Lag stayed 19.6756–22.6756 ms.
The following 192,000-frame diagnostic had gain min=max=1, zero stationary/
backwards positions, raw RMS 0.467086 and output RMS 0.404757. These are native
application measurements on the physical GR-2, not analog loopback/listening
certification. No runtime/stock OS/module files were changed, no app restarted,
no recording exported and no source-player configuration was edited. Temporary
current-task diagnostic PCM was analyzed on-device and removed; only numeric
summaries are retained outside source.

A further 30.1-second status observation retained zero pitch, continuous input,
18.68–22.68 ms lag, no backwards heads and zero main/cue xruns.

This confirms the measured fade's cause and remedy. It does not establish
that the owner's longer repeated musical phrase was produced by Cutglass or
that it has stopped. That observation remains separate and awaiting listening
confirmation/further evidence. No repeated-phrase claim is inferred from the
short native diagnostic or from source-player repeat preferences.

## LIVE edge protection — 2026-12-17

The owner approved an automatic guard after +0.094871% LIVE playback repeatedly
caught the recording front. Added per-deck INPUT / LIVE EDGE PROTECTION, default
ON. It preserves requested pitch/RPM and limits only free-running LIVE record
speed near the capture front. A filtered 1,024-frame reserve follows the live-
monitor clock; 50 ms observation, 200 ms return, 2 ms ceiling smoothing and a
separate release threshold suppress capture-block phasing and chatter. A lower
request releases the guard only after actual velocity has also slowed, keeping
platter inertia from immediately driving the record back into unavailable audio.
The platter model still follows the request; this is a separately documented
application availability policy, not physical turntable certification.

FILE, held record/platter gestures, reverse and stopped transport retain their
original paths. Successive captures separated by rendering and a capture
within 40 ms are required. Missing input and unavailable deliberate gestures
retain the existing finite-boundary fades; the guard never rewinds the source,
replays a phrase or manufactures input. OFF restores the old behavior. Top
SPEED feedback shows LIVE LIMIT and requested/actual speed, with percentages
relative to 33⅓ RPM; the visible deck badge, INPUT page and illustrated guide
also report the limit. Feedback survives hidden lower bars. Touch pitch snaps
within ±0.10% of zero; encoder neutral crossing lands exactly while Shift fine
steps remain available inside that touch-only detent.

The new standalone native gate tests 40-second clock cases at -500/+1,500 ppm
and 128/240/480-frame capture publication, including 1.000949x, 1.1x and 1.485x
requests. Settled minimum reserve was about 959/903/783 frames respectively;
maximum settled per-frame rate step was 0.00000634, and gentle engagement's
maximum was 0.000068825. Real renderer fixtures at 1.000949x and 1.1x retained
unity digital/PHONO boundary gain for the 40-second runs. Bypass reproduced
zero boundary gain. Requested rates remained unchanged; held/reverse/bypass
exclusions and bit-identical FILE output with the guard ON/OFF passed. The
build includes this gate. Python checks cover per-deck defaults/restore/scope,
neutral/fine adjustment and bounded read-only requested/actual feedback.

The complete native Debian 12 ARM64 retained-renderer build passed all 636
Python tests and required native gates. Verified and installed release
`6a22fd56952358297d27a66233045909999a6108ce31433eab5187902a154809`.
The physical test used the real GR-2, its existing USB-C input and Tonverk USB-A
cue, plus a -60 dBFS Mac pilot to keep USB streaming across source-player pauses.
The pilot stopped after testing. No USB reset, driver/stock OS changes or
remount was used. Saved recordings and launcher metadata hashes were unchanged;
installer preference bytes matched, and temporary preferences were restored
from RAM after the checks. No operational user-data backup was created.

| Physical steady window | Requested speed | Samples | Main / USB capture / cue frame progress | Reported lag |
| --- | --- | --- | --- | --- |
| Small positive pitch, 60-second loop | 1.0009487x | 60 | 2,919,720 / 2,919,744 / 2,919,296 | 19.65–23.08 ms |
| +8% at 33⅓ RPM, 25-second loop | 1.08x | 25 | 1,213,568 / 1,213,536 / 1,214,096 | 19.69–23.08 ms |
| +8% at 45 RPM, 25-second loop | 1.458x | 25 | 1,259,904 / 1,259,904 / 1,260,032 | 21.08–22.82 ms |

Endpoint frame counts follow the application's telemetry publication and the
final fresh-status wait; they are not exact sample-phase wall-clock boundaries.
All windows had input waiting false, protection engaged throughout, and no
added main/cue xruns or cue starvation/queue resets. Actual sampled speed stayed
near 1x while the requested pitch/RPM values remained unchanged. Renderer FPS
minimums were 34.90 / 41.62 / 51.40 in these windows; this is not a matched
renderer benchmark or a claim that the guard caused their difference.

Seven four-second native diagnostic clips (192,000 frames each) were analyzed
on-device and immediately removed; only numeric summaries were retained:

| Physical diagnostic | Boundary gain min/max | Stationary / backwards source-position steps |
| --- | --- | --- |
| Small positive pitch, protected | 1 / 1 | 0 / 0 |
| +8% at 33⅓ RPM, protected | 1 / 1 | 0 / 0 |
| +8% at 45 RPM, protected | 1 / 1 | 0 / 0 |
| Protection OFF at 1.458x | 0 / 1 | 59,976 / 0 |
| Re-enabled without seeking | 1 / 1 | 0 / 0 |
| Recorded-history catch-up | 1 / 1 | 0 / 0 |
| After simultaneous scratch/release | 1 / 1 | 0 / 0 |

OFF reproduced the old fade, with 138,886 frames below 0.99 gain. ON recovered
without a seek. The protected 45 RPM clip had actual rate 0.999187–1.000838x
and maximum per-frame rate step 0.000002265; this is application reconstruction
telemetry, not an analog pitch/wow measurement. Native boundary gain is separate
from the owner's retained HF/peak protection. After scratching left recorded
headroom, actual playback ran at the requested 1.08x again. A separate negative-
then-positive pitch sequence also demonstrated full speed in history and
protection re-engagement at the front. No source rewind or manufactured phrase
was used to fill the frontier.

Production Settings touch toggled ON/OFF. Twelve seconds of simultaneous
injected scratches held both decks with protection inactive during the holds;
release regained valid full-gain playback. A pitch-rail touch at the former
+0.094871% accidental offset snapped to zero, then Shift+TOP1 produced +0.04%,
confirming fine steps remain available. The FILE peer stayed ungoverned. These
were protocol-driven checks on the physical instrument, not owner-operated
feel or contact-alignment acceptance. Physical screenshots confirmed the
persistent top requested/actual readout and INPUT switch/status fit the display.

Final reopening restored USB/analog capture choices, LIVE/FILE modes, both saved
zero pitch values, original motor/view/focus and MAIN cue, plus the 30-second
screensaver timeout; protection defaults ON on both decks. No audible
artifact-free, analog end-to-end, manual-control-feel or indefinite-endurance
acceptance is inferred. This implements the approved LIVE-front protection;
it does not diagnose independent source-player musical-phrase repetition.

## Startup delay profile — 2026-12-17

Physical GR-2, installed retained-renderer release
`6a22fd56952358297d27a66233045909999a6108ce31433eab5187902a154809`.
A temporary application-storage Python wrapper timed initialization functions
and removed its timing wrappers immediately after audio start. No stock OS,
driver, application source or rendering behavior was changed.

| Observation | Seconds |
| --- | ---: |
| Instrumented launch to first fresh status | 27.22 |
| Instrumented process to audio started | 25.80 |
| Artwork construction, all three record sizes | 24.94 |
| Pressings preparation, included in artwork | 12.56 |
| Curvature preparation, included in pressings | 10.47 |
| Label generation, included in artwork | 7.39 |
| Control assembly, included in artwork | 3.08 |
| All texture uploads, included in callers | 0.48 |
| Display initialization | 0.31 |
| Session initialization, including audio allocation | 0.21 |
| Audio allocation alone | 0.19 |
| Normal reopening to first fresh status | 28.43 |

Timings overlap where functions call one another; do not sum nested rows.
Both file decks were READY at the first fresh status on both launches. These
are two finite warm reopening observations, not cold-boot statistics or a
before/after release benchmark. Graphics initialization prepares all themes,
record sizes, labels and retained lighting/curvature profiles before audio
starts. Comparing the startup sequence before/after the LIVE protection commit
shows no change to that preparation path; the test does not establish when the
owner first experienced the delay.

The controller restored and byte-verified the normal launch entry, then
reopened the normal application. Original transport/view/focus were restored,
saved recording hashes remained unchanged and the saver was inactive at first
status. No runtime optimization was implemented or claimed. A prospective
build-time graphics cache must preserve exact renderer output and be validated
separately before deployment.

## Build-time startup graphics — 2026-12-17

Installed physical GR-2 release
`176373d4c3f8b4e293846e00c32b333b1973bedbec9022f5cbb6b272e10f347f`.
The source-built audio engine binary is byte-identical to the preceding
installed release. No stock OS/driver, saved control mappings, audio routing,
rendering math or approved source artwork was changed.

The native source builder generates 26 complete chassis/control assemblies,
36 finished labels and the retained renderer's exact float height/normal arrays.
The 63 caches plus their manifest occupy 86,079,331 bytes before outer bundle
compression. Startup checks byte order, exact lengths, bounded decompression
and SHA256 before upload/native import. Native control/lighting registration
remains active before audio starts; no preparation is moved into playback.
Normal builds without the retained-curvature variant generate the 62 pixel
caches. Generated files remain absent from source commits/exports.

Validation:

- Full native Debian 12 ARM64 `bash build.sh --curvature-review` passed all
  required native/application gates and all 641 unit tests. New unit coverage
  checks source fallback, cache use without invoking generators, bounded
  decoding, corruption/truncation/trailing bytes, missing entries and required
  bundle payloads. Native checks clear/import the normal arrays, require exact
  bytes and reject invalid sizes/null pointers before the existing 2,160 cases.
- Build-time parity compares uncached/cached initialization in separate processes:
  all 82 complete uploaded textures, dimensions/sampling flags and 1,440 native
  record/control draw cases match byte for byte. Coverage includes all themes,
  both decks, all three record sizes, black/color variants, both qualities,
  stopped/forward/reverse angles and held-control states. An independent check
  against the preceding installed-source renderer also matched. A final check
  confirms this retained-renderer test is independent of the optional review
  environment override; it does not claim acceptance of that separate overlay.
- Physical first fresh status: 8.302, 7.700 and 7.888 seconds. Both file decks
  were READY each time; file/cue readiness was reached at 8.342, 7.775 and 7.923
  seconds. Compare the earlier normal reopening's 28.431 seconds: approximately
  72% less waiting. These are finite warm reopen measurements, not cold-boot
  statistics or an analog latency measurement.
- Fresh-process resident memory was 347,040 / 348,820 / 354,200 KiB; process
  high-water marks were 446,800 / 445,372 / 448,448 KiB at first status. This is
  finite startup telemetry, not full-capacity history acceptance on every RAM
  configuration. Large decoded normal buffers are released after native import;
  persistent normal/texture allocations retain the previous renderer sizes.
- During a 30-second physical run with the saver OFF, main advanced 1,464,704
  frames and Tonverk USB cue advanced 1,464,832 frames, with zero added main/cue
  xruns, drops or starvation. This is continuity telemetry, not an analog
  fidelity or indefinite-endurance claim. A physical screenshot was inspected.
- The installer preserved preferences byte for byte before testing. Original
  preferences/transport/view/focus and the 30-second saver were restored and
  reopening verified. Saved recording and launcher-entry hashes were unchanged.

The remaining startup includes neutral platter/atlas preparation, uploads,
necessary native registration and file/session initialization. No new visual
redesign or screensaver art/speed was included in this release; the five design
options and faster-bounce animation await the owner's choice before integration.

## Early loading and three-record saver — 2026-12-17

Validated installed release
`4ec31e66970bbb38a3f09a9a527af3d6944d052f2680adff365f70d7c8896e16`.
The original audio engine binary and routing/control code remain byte-identical.
The early bootstrap reuses the normal SDL display and reports completed setup
milestones. No stock OS/boot/driver modification, synthetic delay, time-driven
progress fill or background animation worker was added.

All 643 unit tests and required native/application gates passed in the native
Debian 12 ARM64 retained-renderer build. New checks cover monotonic work-driven
progress, throttled presentation, completion without post-startup loading draws,
text/rectangle bounds, selection lifetime independent of deck settings, 3x bounce
speed/continuity, and bounded independent light drift. The help-layout check
caught an overlong hint; it was shortened and the complete suite rerun to pass.
Existing uncached/cached renderer checks still match 82 complete textures and
1,440 native draw cases byte for byte.

Normal physical bootstrap timings: first frame 0.4217 / 0.3597 seconds, ready
8.0115 / 7.4452 seconds; launcher selection to first fresh status 9.7977 / 8.3939
seconds. Both file decks were READY at first status. The frame timings are from
bootstrap entry, not launcher selection. These are finite warm reopens, not
cold-boot or complete system-boot statistics. The pixel screen was captured and
inspected on the instrument. A separate capture-instrumented reopen is excluded
from normal timing comparisons.

Image-generation produced neutral diffuse art based on the chosen small-label
records. Only cream, silver and ivory/navy are extracted from the source board;
the rejected lower two designs are excluded from the runtime atlas. The atlas
and separate reflection field occupy 4 MiB total, uploaded before audio starts.
Physical screenshots of each selected design at 0 / 198 degrees confirmed a
whole circular record, small rotating label, and mostly stationary reflection.
The gallery used a controlled diagnostic in the actual application display;
it is distinct from normal idle activation and owner-operated acceptance.

The normal physical 30-second test timeout triggered the actual saver. Seven
status observations over approximately 13 seconds retained design 1, 33 RPM,
and the exact 66 / 42 px/s reflected paths within the 800x376 travel bounds,
including edge reversals. Main advanced 731,648 frames during the initial
15-second awake check and 2,085,304 during the saver wait/observation, with zero
added xruns. Wake consumed the Shift gesture without changing deck playing,
source, mode, view or focus. The external USB output was disconnected for this
initial test and is not claimed validated by it.

After the owner reconnected Tonverk, automatic cue reconnection reached ACTIVE.
Two further 15-second windows passed: saver main/cue frame advances 769,424 /
769,296; awake advances 779,008 / 777,728. Both windows added zero main/cue xruns,
starvation or drops. Saved timeout and cue source remained unchanged. This is
finite stream telemetry, not analog fidelity, lighting calibration or indefinite
endurance acceptance.

The temporary capture entry was removed and the normal entry byte-verified.
Original preference bytes were restored before normal reopening, including the
owner's then-current 60-second timeout and BOUNCING VINYL type. Saved recording
and launcher-entry hashes were unchanged. Native first-frame layout, per-style
rendering and protocol-driven activation/wake checks do not substitute for
broader owner-operated aesthetic/feel acceptance.

## Careware source policy integration — 2026-12-17

The owner-approved draft was integrated for newly marked original material
controlled by sdkboi. The full approved text is retained under LICENSES/ and the
root LICENSE points to the exact component boundaries in LICENSING.md and
licensing.json. The transition records the preceding source revision; earlier
MIT/GPL/other permissions remain valid. No restriction is claimed on separately
licensed components or on prior copies where commercial use/distribution was
already permitted. The policy is described as source-available, not OSI-defined
open source. Paid creative output is expressly allowed.

The source checker verified 309 explicitly covered source/art/document files,
byte-identical external MIT renderer/encoder modules, retained GPL markers on
independent builder/install programs, and unchanged full third-party license
texts. Native coefficient generators' --check modes reproduced the newly marked
headers. Three licensing unit tests exercise component relabeling, missing scope,
prior-grant guards, changed license texts and missing runtime payload rejection;
all pass, along with all ten bundle tests. Runtime packaging now copies the
boundary documents and complete licenses; source exports run the source check.
These source/package checks are not independent legal clearance. The installed
UI release predates this policy integration; its prior terms are not rewritten.
A subsequent complete build/deployment must be recorded before claiming its
runtime manifest contains the new documents. No public release was performed.

## TECHNO complete vinyl and BPM integration — 2026-12-17

Source implementation adds TECHNO alongside the retained eighteen schemes.
Image-generated graphite housing is shared between decks. Deck 1 uses the
complete cream saver record and Deck 2 the ivory/navy record, with their original
labels/grooves and a separate slow-drifting reflection. No rotating painted
highlight or replacement pressing is substituted. Label-marker radius scales
with the photographic record at 7/10/12 inches. Both quality modes use the full
512-pixel photo path; retained material/curvature slots stay unchanged.

The initial 659 unit checks pass; all 661 pass after the final sampler/cache
refinement. Cached and uncached rendering agree over 86 texture
uploads and 1,448 native draw cases; the retained curvature check covers 2,160
cases. Native paired frames were inspected for all record sizes, both qualities
and released/held controls. Lamp checks cover 912 assembly/phase/pixel cases
across all 38 profiles, including amber color and old red values. New housing /
control texture allocation is 2,863,616 bytes, reusing the 4-MiB saver atlas.
These layout and numerical checks do not establish physical timing or touch.

After the owner reconnected Tonverk, a 20-second physical baseline on the
preceding installed build advanced main by 973,960 frames, cue by 973,552 and
USB capture by 974,016, with zero added main/cue xruns, cue drops or starvation.
This finite counter check does not measure analog alignment or audible quality.

The complete source build passed and reference integration release
`c1d9af3b0e06d9b5b8f6bd421a9f6b5066b7772894f92ed81d5033e559fb8935`
was installed on the real instrument. Protocol-driven FWD/REV holds, independent
pitch touch/return to zero on both decks, the Settings quality toggle and actual
framebuffer captures pass. The 128/140-BPM generated FILE fixtures returned
127.913426 / 139.910626 BPM with zero spread during the measured window.
Main advanced 1,025,920 frames, cue 1,025,552 and USB capture 1,025,856 with
zero added stream xruns, cue drops or starvation.

A separate real USB source generated quiet 128-BPM percussion, changed to 140,
then went silent. The 24 / 26 / 44-second phases acquired 128.017416 BPM with
zero established-value spread, accepted the sustained change at 139.876038 BPM,
and held through weak evidence before expiring to unknown. USB capture remained
fresh throughout. Main / capture / cue advanced 4,628,040 / 4,628,016 / 4,627,136
frames with zero added xruns, cue drops or starvation. The second deck inherited
the source tempo independently of transport. Mac playback and original device
preferences/transport/view were restored. This is finite known-pattern evidence;
it does not guarantee every musical genre or resolve half/double ambiguity.

Both quality modes were exercised with two decks and detailed monitors. FULL
measured 31.19 FPS (p95 48.07 ms), PERFORMANCE 33.51 FPS (p95 44.18 ms) in these
finite windows. PERFORMANCE's separate 15-second run advanced main / capture /
cue 729,176 / 729,216 / 728,960 frames with zero added stream xruns, cue drops
or starvation. These workloads did not reach 60 FPS; source art is identical
between quality modes and finer FULL scopes add cost. Counters do not establish
analog alignment, audible fidelity or manual touch feel.

New-release first loading frames were 0.333–0.363 seconds after bootstrap entry;
ready was 7.50–8.31 seconds across these runs. SIGUSR1 captures and SIGUSR2
synthetic-output diagnostics were observed only below `data/work/runtime/`.
Saved WAVs, launcher entry and original preferences were preserved/restored.
The packaged license boundary files and careware text were checked on-device.

Final release `8ac9b00e0a225d28abaf0b6ab9304250bab7e2df32b661f102aec1a55381640c`
passed the complete native source build and all 661 unit checks. It excludes
Python bytecode/cache directories from packaging and disables bytecode writes
at bootstrap. On-device 8BIT → TECHNO Settings switching, smooth sampler
restoration, both-deck pad/pitch controls and both quality modes pass. No runtime
Python caches were created, including after a normal reopening. Native audio,
session and source-tempo modules were hash-identical to the preceding live-USB
test release. A final measured window advanced main / capture / cue by
1,021,824 / 1,021,824 / 1,023,088 frames, with zero added stream xruns, cue drops
or starvation. FILE BPM values/spread were unchanged. Bootstrap first-frame
measurements were 0.376 / 0.374 seconds and ready 8.098 / 7.938 seconds; launcher
selection to fresh status was 9.021 / 9.327 seconds. Settings, transport and saved
recordings were restored/preserved. The work directories were cleared afterward,
preserving installed releases and all ten saved WAVs by hash. Manual aesthetic /
touch acceptance, analog end-to-end delay, broad musical and endurance testing
remain separate. No stock OS or driver modifications were made.

## Multi-band source tempo rework — 2026-12-18

The owner reports inaccurate BPM for USB LIVE, analog LIVE and files. Earlier
click-pattern and stability checks did not establish musical accuracy. The new
native detector keeps separate stereo bass/mid/treble transient envelopes,
uses up to 16 seconds, scores fractional harmonic periods and checks a supported
beat grid before refining beat spacing across the window. Band votes and FILE
region consensus supplement the existing temporal lock. Details and method
references are in [TEMPO_ANALYSIS.md](../../TEMPO_ANALYSIS.md).

The native Debian 12 ARM64 source build with retained curvature passes all 668
unit checks and all required native gates, including the actual capture/output
beat pipeline and decoded-file/session checks. New tests cover 40–239 BPM,
fractional clocks, dominant offbeats, missing kicks, anti-phase stereo, sustained
harmony, tone rejection, invalid features, native/reference parity, loop tiling,
bounded eight-second decoder reads and 16–32-second file-tail coverage. Host
AddressSanitizer/UndefinedBehaviorSanitizer checks pass for 84 generated rhythm
cases and feature lengths 399 through 2048. These are software checks.

A separate run on the physical GR-2 analyzes 72 generated PCM cases (18 tempos
across four percussion/pad arrangements). All 72 are within 0.6 BPM, versus
34/72 for the previously installed detector on the same fixtures using its
eight-second limit. Maximum new error is 0.156879 BPM. Complete 16-second PCM
analysis, including feature extraction, costs mean 41.857 ms / maximum 42.068 ms
of CPU time in this finite standalone run. This does not measure continuous
worker cost, end-to-end latency or a representative music-corpus error rate.

The source-built application reports FILE estimates 123.450220 and 90.092499 BPM
for generated 123.45-BPM loud-offbeat/pad and 90-BPM missing-kick/pad tracks.
Twelve-second samples on both decks have zero measured spread, with main and
analog capture counters advancing and zero added xruns. USB LIVE initially locks
123.462565 BPM, then follows a sustained change to 160.006180 BPM; established
samples in both phases have zero spread. These are protocol-driven checks on
the physical instrument, not manual listening acceptance.

The first integration harness is **not an all-checks pass**: USB receive stops
advancing during the final all-zero-input phase while host callbacks, main
output and analog capture continue. Tempo expires correctly, but the harness's
receive-progress assertion fails. A subsequent run repeats FILE success but
receives no USB frames, so its LIVE assertion fails. Both runs restore the saved
preferences. This resembles the already documented receive-freeze symptom;
zero xruns alone is not evidence of healthy capture. No root cause or remedy
is inferred from changing the end-phase stimulus.

A follow-up uses the existing supported live-session receive-recovery helper
and a volatile rebind of the unchanged USB gadget. Stock OS, modules, boot files
and descriptors remain untouched. Host default output selections are preserved.
The follow-up passes its complete LIVE harness: 28 seconds at 123.45 BPM,
32 seconds after the sustained change to 160 BPM, and 43 seconds of steady
low-level 1 kHz input. Established readings are 123.458163 / 159.953064 BPM,
with zero measured spread in both established samples. The non-rhythmic phase
expires to unknown while 2,042,640 fresh USB frames arrive across its sampled
window. Across the measured LIVE sequence, main advances 5,052,856 frames and
analog/USB each advance 5,052,816, with zero added xruns on all three. Both decks
render/play during the check. Ten saved WAV hashes plus two launcher metadata
hashes match before/after; original preferences and transport/view are restored,
and Cutglass remains open through the launcher. Task staging, generated audio
and diagnostics are removed after scalar evidence collection. The existing
receive helper remains tied to this launcher's lifetime. This finite pass does
not resolve the underlying receiver issue or establish endurance.

The initially tested runtime is
`5e47ba683a824ca6165dc3ad5ed1f157f28f01115b91710e0944966f2fcfaf0e`.
Final installed runtime is
`d847d27786120f144fd9381bf5c7e9a0cd152bc9fdf3950a993f2518bc96014c`:
manifest comparison finds only `build-provenance.json` changed, adding checksums
for the new test sources; every executable, Python module and visual asset is
byte-identical. Both bundles pass installer verification. This metadata-only
repack does not substitute a binary-repackaging workflow for the source build.

Known limits: generated fixtures are not representative annotated music;
known-tempo analog accuracy has not been measured. Analog capture operation is
checked concurrently. Bass weighting is a musical heuristic, confidence is not
a probability, and octave/metre ambiguity and variable tempo remain possible.
Further acceptance needs the owner's problem tracks and a diverse annotated
corpus, with exact and octave-tolerant accuracy reported separately.

## Selected-deck Tap Tempo and BPM readability — 2026-12-18

Implemented a source-scoped manual counter and explicit AUTO/TAP ownership,
separately per deck. The selected-deck BPM field uses opaque dark backing and
21-pixel-high white numerals, independently of waveform opacity and monitor
layout. Its popup has 42-pixel-high draft numerals, an automatic comparison,
large touch-down tap target and explicit Use/Auto/Restart/Close actions. The
first interval supplies a preview; three consistent intervals enable Apply.
No tap changes playback speed. Source/FILE-track changes invalidate manual
state; nominal pitch/RPM scales an applied value. This state is not serialized.

The native Debian 12 ARM64 source build passes all required native gates. After
final UI ownership refinements, the complete 688-unit suite passes again; all
native C/header source hashes remain unchanged from that build. The final
runtime's native audio/graphics library is byte-identical to the preceding
installed source-BPM release. Packaging validates the new module pair and
updated original-source license coverage; external component grants remain
unchanged. This remains a source build, with Python UI changes copied from the
checked source and a complete source-lock provenance record.

New checks cover two-/four-tap state, fractional BPM, bounce and missed beats,
bounded history, rough timing rejection, source/track reset, independent manual
values, nominal-speed scaling, source-preview cancellation, pending UI/open/
Apply cancellation, old record contacts, Operator press-time Shift, aborted
recovery chords, reset behavior, non-persistence, guide inspection and every
palette/monitor layout's bounds. A first full-suite run caught a tooltip longer
than the existing help card; the final help text passes that same fit check.

Installed runtime:
`c9c648c54c256137d2d66f47ed62824f52417f1236b2a37b410451ff9ff766e3`.
The verified installer preserves preferences and launcher metadata. Two
synthetic 128/140-BPM FILE fixtures support fourteen finite protocol-driven
checks on the physical GR-2:

- Two taps preview approximately 120 BPM while the active value stays AUTO.
  Four consistent taps enable Apply; the measured applied value is
  119.996165 BPM. The other deck remains on its independent reading.
- Turning TOP2 to 45 RPM scales the manual value by exactly 1.35; returning
  to 33.33 restores it. A native capture shows the large manual field still
  visible when waveform opacity is zero. Another fresh native capture shows
  ACTIVE AUTO 128.0 alongside the 120.0 draft and its four-tap Ready state.
- One previously held record contact and four new popup contacts coexist.
  Releasing one popup contact leaves the other four contacts, including the
  record hold, active. Subsequent independent cancellation/release clears them.
  Play toggles while the popup remains open.
- Close discards a different draft and preserves the prior manual reading.
  Both decks can retain different manual values; Use Auto clears only its owner.
  Loading the other actual FILE track clears only that deck's override.
  Deck navigation closes/discards the previous owner's draft.
- Operator push supplies taps; Shift captured at its press closes on release
  even after Shift is released first. Preset closes without cue navigation.
  An invalid feed message exercises the existing reset path with Apply held:
  the popup/capture cancels and the subsequent old release cannot commit.
  This is protocol reset validation, not a physical kernel-disconnection test.
- Reopening starts both decks in AUTO with no popup. Original settings,
  transport/view, ten saved WAV hashes and two launcher metadata hashes match
  after restoration. Temporary fixtures/staging/captures/diagnostics are removed
  after evidence collection; installed releases and saved recordings remain.

During the measured UI sequence, main advances 3,060,528 frames and analog
capture 3,060,532, with zero added xruns. USB receives no generated input here;
this test does not extend the earlier USB receive-reliability evidence. These
are finite functional/application checks, not listening acceptance or endurance.
The contacts and panel events were delivered through the launcher input API.
Actual human tap precision/feel and manual acceptance of the new physical
screen targets remain unverified. The fresh native frames establish rendered
text fit/readability for the tested SILVER layout, not all-theme aesthetic
acceptance or a touch-sensor calibration measurement.

## Browser deck targeting — 2026-12-18

Shift+WIN / Shift+FIL now select Deck 1 / Deck 2 while remaining in the file
browser, just as their Settings targeting retains its menu. Folder, FILES/
BOOKMARKS view, cursor/scroll and ordered pending files follow the selected
target; the old pending selection clears without changing either playlist.
The next Load/Append belongs to the new deck. Same-target presses are no-ops.
Confirmation and held browser actions cancel, including old recipient pushes;
a cancelled Menu hold cannot intercept later browser Operator movement.
Shared-bookmark version preservation prevents refresh from clamping a copied
footer-action cursor back into the bookmark rows. Plain WIN/FIL/MIX still
leave the browser for the corresponding performance view.

The pinned native Debian 12 ARM64 source build passes required native gates.
The final Python payload passes all 698 unit checks, including ten focused
browser regressions, existing bookmarks, guide/text-fit and button-feedback
checks. Native C/header source hashes remain unchanged through the final UI
ownership refinement; the installed native library is byte-identical to the
prior runtime. License and complete source-lock checks pass.

Installed runtime:
`8c5ca9f52bbc82475d04ad86307791e3e599a9f72b638d2fdb0c2698aed9d9d8`.
The verified installer preserves preferences and existing entry metadata.
Eight finite checks use the launcher input API on the physical GR-2:

- Shift+FIL transfers a scrolled file cursor and two selected synthetic files,
  retaining browser view, camera values and unchanged playlists.
- Selecting Deck 2 again retains the exact navigation state.
- Shift+WIN transfers the same context directly back to Deck 1.
- Holding Menu through the switch cancels its old shortcut ownership; Operator
  then moves the visible browser cursor, and Menu release does not leave it.
- Switching with a load confirmation and held Operator push cancels them; the
  subsequent release neither loads a playlist nor opens another confirmation.
- Explicit confirmation afterward loads the two temporary WAVs on Deck 2 only;
  Deck 1's playlist/frame count is unchanged.
- BOOKMARKS retains its DELETE BOOKMARK footer focus on a deck switch. No
  bookmark is deleted or added by this test.
- The same shortcuts retain browser and camera context over combined view.

During the measured sequence, main advances 1,063,040 frames and analog capture
1,063,032, with zero added xruns. USB receives no test stream. Original
preferences, transport/view and browser-open state are restored; ten saved WAV
hashes and two launcher metadata hashes match. Temporary task files are removed
after collecting scalar evidence. Installed releases and saved recordings are
preserved. These are protocol-driven application checks on physical hardware,
not a new panel-wiring or manual chord-feel measurement. Existing audio and
USB-receive acceptance limits are unchanged.

## Shared encoder detent trial — 2026-12-18

Implemented one encoder zero/default policy across performance, both right
banks, Settings, explicit camera targets and the last-used-setting shortcut.
Two additional same-direction detents are absorbed after crossing an interior
anchor. Reversal or a pause longer than 0.6 seconds leaves immediately; ordinary
range limits and an edit beginning at an anchor do not add holds. Slipmat has
no sticky point during this owner trial. Source timestamps, the canonical
acceleration API, Operator direction normalization and shared volume/fader
ownership remain in their existing paths. CONTROLS.md lists the exact anchors;
AGENTS.md requires consistent behavior across routes.

Software validation:

- Nine new integration regressions cover every interior anchor from both
  directions in normal/fine mode, actual grouped/fractional event counts,
  independent simultaneous holds, reversal/pause, external same-value edits,
  target/deck switches, input loss, both camera families, both DJ EQ columns,
  last-used Settings and the slipmat/endpoint exceptions.
- An initial host-wide run used an obsolete artwork cache and the old
  immediate-next-click pitch assertion. The pitch assertion now checks the
  intended hold; the clean native build regenerates artwork from source.
- The complete pinned native Debian 12 ARM64 build with `--curvature-review`
  passes all 707 Python checks and all required native, gesture/controller,
  decoder/file, routing/session and packaging gates. License and source-lock
  checks pass; bundle verification checks 489 members.
- Comparing the new and preceding installed bundle manifests finds only
  `controls.py`, `camera_settings.py`, `session_controls.py`, `control_guide.py`
  and build provenance changed. Native audio/graphics, decoder and rendering
  assets are byte-identical. Automatic BPM modules are unchanged.

Instrument installation and finite checks:

- Verified and installed release
  `fa7f1741696c956de33622e704b47fbd26087d1d53222a6cfad2fd9ab2573684`.
  Graceful application shutdown leaves the launcher running. The installer
  preserves the saved preferences, launcher metadata and both checked saved
  capture files byte-for-byte (four checked files). Existing releases remain.
- The launcher reopens the new runtime and it reaches ready state. All nine
  focused regressions pass against its installed Python modules with stub
  audio. These are on-device software checks, not operated physical encoders.
- A separate protocol-driven smoke check opens the contextual guide with live
  controls off, sends TOP1/RIGHT1 reports and verifies both decks' parameter
  dictionaries remain unchanged. It closes the guide, retains Deck 2 focus and
  its performance view, restores both prior running motors, and observes output
  frame progression with zero added reported xruns. This is finite protocol
  evidence, not a physical-switch, finger, audio-fidelity or latency test.
- Completed task staging/diagnostics are removed from the dedicated work area.
  Settings and deliberately saved recordings remain in place. No operational
  user-data backup or stock filesystem modification is performed.

Owner-operated assessment of the two-click hold, 0.6-second pause, breakaway,
fine mode and consistency across the physical encoders remains pending. Software
checks and installation do not establish that the hold strength feels right.

## BPM detector improvement research — 2026-12-18

Reviewed current feature extraction, per-band candidate selection/fusion, FILE
window consensus/cache and the separate LIVE TempoLock, then searched primary
Queen Mary, Mixxx, Essentia and FMP references. Findings, links, an implementation
experiment and acceptance metrics are in
[TEMPO_ANALYSIS.md](../../TEMPO_ANALYSIS.md#detector-improvement-research--2026-12-18).
No replacement library, model or algorithm is integrated. The owner-reported
wrong musical tempo remains unresolved; a plausible half-tempo interpretation
and a public catalogue estimate do not constitute an independent annotated
beat-grid measurement. Keep personal audio and operational paths outside source.

## Multi-hypothesis source BPM implementation — 2026-12-18

Initial implementation checkpoint (`5ed5bfc`): no installation or physical
test at that checkpoint. The subsequent physical-installation entry below
supersedes its deployment status; ROADMAP.md records the installed release.

- All **720** Python checks pass on the development host using freshly prepared
  source artwork. The native tempo fixture compiles the actual engine with
  `-std=c11 -O2 -Wall -Wextra -Werror`. Existing single-envelope C/Python parity
  and 72-case energy-front-end regressions remain intact. Added coverage includes
  competing half/full candidates, arbitrary spectral chunk boundaries, atomic
  invalid-chunk rejection, silence expiry, incremental LIVE capture, source-epoch
  reset and overwritten history.
- The 72-case spectral stream sweep also passes with the Debian 12 ARM64
  compiler: **72/72** within 0.6 BPM, no unknowns, maximum error
  **0.108642 BPM**. Inputs are generated kick/snare/hat/pad mixtures across
  40–239 BPM, dominant offbeats, omitted kicks and anti-phase stereo. This is
  synthetic regression evidence, not a held-out music corpus.
- A finite Debian 12 ARM64 software benchmark feeds two independent analyzers
  16 seconds of generated 128-BPM PCM in half-second chunks. Combined
  push/analysis takes **0.246445 seconds process CPU**, with **7.7006 ms** mean
  and **11.4621 ms** maximum poll wall time. It excludes synthesis and decoding,
  includes FFT and periodicity work, and runs without an audio device. These
  figures do not establish physical callback deadlines or playback load.
- Source-router regressions cover complete sequential bounded reads, silence,
  short explicit loops, tail coverage, analyzer-version invalidation, failure
  retries without poisoning the cache, stale-track cancellation, concurrent
  per-deck FILE jobs, FILE/LIVE independence and shutdown cancellation. Existing
  original-source routing and exactly-once RPM/pitch tests continue to pass.
- Whole-track evidence tests reject equal metrical alternatives and incompatible
  region votes, ignore silent/invalid candidates and bound the voting table.
  Benchmark metric tests count unknowns in coverage and separate strict from
  half/double-tempo accuracy. License checks and source-whitespace checks pass.

The complete pinned Debian 12 ARM64 source build (`build.sh --curvature-review`)
passes all 720 Python checks and every required native audio/graphics, input,
controller-motion, decoder, file/cache/publication and two-deck workflow gate.
The resulting local package passes `install.py verify`. Cached upstream decoder
**source** is checksum-verified and compiled by the normal build scripts.
The end-to-end corpus command also passes in FILE and causal-replay modes using
a generated 120-BPM WAV and the source-built decoder: 120.0444 and 120.2891 BPM,
respectively. This is a command/pipeline smoke check, not music acceptance.

No representative annotated music/owner problem-track or Queen Mary/Essentia
comparison was performed.
The benchmark runner makes these comparisons repeatable without bundling music
or external analyzer code. Complex-domain comparison, whitening selection,
beat alignment/drift, changing-tempo behavior, real-input acquisition and
physical dual-playback/scratch load, listening and metrical acceptance remain
open. No stock OS or installed application/data was modified.

## Physical multi-hypothesis BPM installation — 2026-12-18

Release `ce982b4e1d734e18828c116cf447b8a4fbf407d85db14c48ed6f6563bc3411ac`
from runtime source `5ed5bfc` is installed on the physical GR-2. A second native
Debian 12 ARM64 build from the committed source export passes all 720 Python
checks and required native/workflow gates, producing the **same package
identity** as the first build. Package verification passes before installation.
Only audio/source-tempo Python integration, the new worker binding, the native
library, licensing and provenance differ from the preceding installed release;
all decoder, artwork, retained rendering helpers and control modules retain
their hashes.

Music spot checks use existing material in place; no source files/paths,
recordings or operational logs are included in project deliverables:

- The owner manually confirms **144 BPM** for one example. Complete-track
  background analysis returns **143.997668 BPM**; the previous three-region
  detector returns **143.994528 BPM** on the same input. This confirms agreement
  for that example; it does not demonstrate a general accuracy improvement.
- Another example returns **75.013689 BPM**, against **75.001190 BPM** previously.
  A store reference uses 150 BPM while another tempo catalogue uses 75. The
  faster metrical interpretation is still unresolved; there is no blanket
  doubling/range correction. These references and two spot checks are not a
  diverse annotated held-out corpus or independent-analyzer benchmark.
- The separate background music scan runs alongside playback/capture on the
  physical instrument: output/analog advance 2,390,656/2,390,668 frames with
  zero added xruns. This preflight uses the then-running previous application
  and the new worker analyzer; it is separate from the installed-app tests.

Installed-app checks use generated sources and an isolated writable task
session, through the launcher input feed and the real native audio session:

- Concurrent complete-track FILE analysis of 120-second 123.45/90-BPM sources
  returns **123.452366/90.038434 BPM**. Protocol gestures hold/move both records,
  release only one while the other remains controlled, re-grab and release.
  The FILE interval advances **926,928 output frames**, with zero added xruns
  or recoveries. The observed low-priority file-worker interval consumes
  **4.02 process CPU seconds** across its two threads; it excludes earlier
  startup and decoder-child CPU, and is not total per-file processing cost.
- Both USB LIVE analyzers lock at **123.445241/123.447254 BPM**. Sustained source
  change reacquires **160.008276/160.008294 BPM**. The checked established
  Deck 1 values have zero measured spread in each finite stable interval.
- Forty-four seconds of continuously received low-level non-rhythmic tone
  expires both readings to unknown. USB continues advancing; this is not a
  stalled/disconnected-input substitute for silence expiry.
- LIVE output/USB advance **5,279,688/5,279,664 frames**, with **zero** added
  xruns or recoveries. Analog is inactive in this isolated two-USB-deck test;
  it must not be reported as a known-tempo analog validation. No USB gadget
  rebind or driver modification is needed in this session.
- Return/reopening succeeds. Owner preferences and launcher metadata compare
  equal, and **ten saved recording hashes** are preserved. The temporary
  launcher entry is restored; both original transports, view and selected deck
  are restored. Final owner-session output is active with zero xruns. The
  dedicated task staging, generated sources, isolated session and diagnostics
  are removed; installed releases and saved user data remain in place.

These are finite protocol-driven tests on the physical instrument, not manual
encoder/touch/scratching, audio listening, analog accuracy, calibrated latency,
physical disconnection or broad musical acceptance. The initial scratch harness
needed its status-to-geometry adapter corrected before the successful gesture
run; no application change was needed. General metrical accuracy, the remaining
75/150 case, external-method/held-out corpus comparison and owner listening
remain open. Stock filesystems remain read-only throughout.

## Alternating-accent source tempo correction — 2026-12-18

Implementation checkpoint; final installation/physical workflow evidence follows.
The owner reports Deck 2 reading approximately 74 BPM and taps 148 BPM. Read-only
inspection identifies the actual playing file at that moment and confirms normal
RPM/zero pitch. Comparisons pin that file identity while the playlist continues.
Later playback is checked independently, rather than assuming one tempo across
the playlist. No source material or private file paths form part of this record.

- The version 2 spectral pulse profile uses resolved bass-power novelty, 2048
  FFT samples, Fourier pulse coherence before accent compression, metrical
  proposals including anti-correlation from alternating accents, overtone
  checks and strength-weighted FILE regions. The energy-only reference path
  retains its numerical behavior. No audio reconstruction/control change.
- All **725** host checks pass, as does the pinned native Debian 12 ARM64 source
  build with required native/workflow gates. Existing 72-case energy and
  spectral sweeps retain their 0.6-BPM checks. Fifteen generated accent/missing-
  beat cases cover 110–208 BPM and genuine half-rate pulses, plus nonperiodic,
  weak-region and actual FileTimeline advancement/reverse/wrap regressions.
- On the physical GR-2, complete-file preflight on the owner's tapped 148-BPM
  case changes from **73.9984** to **148.006867 BPM**. The earlier 75/150 case
  returns **150.005171**, and the tapped 144-BPM control returns **143.988195**.
  These are development spot checks, not held-out or general music acceptance.

Independent genre checks use music, not generated drum fixtures, without
changing the frozen revision to fit those examples:

- Two 170-BPM drum-and-bass previews are selected by stable ID order from the
  [GiantSteps Tempo dataset](https://github.com/GiantSteps/giantsteps-tempo-dataset),
  metadata revision `d51ab2422e76abacfaa86616a57054bc222ec9fd`, v2 tempo/genre
  annotations. IDs `1240669.LOFI` and `1676961.LOFI` match the dataset's published
  audio MD5s. Complete-file preflight returns **170.954585/169.973564 BPM**
  (prior implementation **42.734170/170.005337**). The first differs from the
  annotation by about 0.95 BPM; it must not be described as within 0.6 BPM.
  Dataset reference: Knees et al., *Two Data Sets for Tempo Estimation and Key
  Detection in Electronic Dance Music Annotated from User Corrections*, ISMIR
  2015, [dataset overview](https://www.cp.jku.at/datasets/giantsteps/).
- Kevin MacLeod's **Griphop** is described by its creator as a 90-BPM hip-hop/
  rap beat. Complete-file preflight remains **179.999783 BPM** (prior
  **180.002985**): a double-time failure against the creator's intended tempo,
  not exact-level success. [Creator tempo/credit reference](https://incompetech.com/music/royalty-free/index.html?Search=Search&isrc=USUAN1100413).
  Credit: “Griphop” Kevin MacLeod (incompetech.com),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- **Trend** by Alex-Productions is published as 90-BPM lo-fi hip-hop.
  Complete-file preflight returns **180.027250 BPM** (prior **180.018150**),
  a second double-time failure. [Track/tempo reference](https://www.free-stock-music.com/alex-productions-trend.html).
  Credit: Trend by Alex-Productions, <https://onsound.eu/>, promoted by
  free-stock-music.com, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

These preflights execute the new worker on the physical instrument alongside
the existing app. Installed-app FILE/LIVE and playback-load results remain
separate. Music, derived features and operational logs are kept out of source
exports; public test audio is not bundled. Held-out genre spot checks are small,
include a known hip-hop failure, and do not establish universal metrical accuracy.

## Installed alternating-accent correction and genre workflows — 2026-12-18

The verified source-built bundle
`33112454bfd8957edf102622dde909636f2b45138c8a2926bd92ee584eefe52e`
is installed on the physical GR-2. Runtime sources match `a059d7c`. Compared
with the preceding `ce982b4e…` package, only `libcutglass.so`,
`tempo_analysis.py` and build provenance differ. Decoder, renderer/art and
control modules are identical. The prior release remains installed for comparison.

Tests use an isolated application session in writable application data storage;
owner preferences are not replaced with test preferences. Two decks play while
FILE analysis runs. Each music pair and the tapped owner case is observed for
42 seconds; the Deck 2 playlist check runs for 46 seconds.

| Installed FILE case | Reference BPM | Final automatic BPM |
| --- | ---: | ---: |
| Owner's reported Deck 2 half-time case | manually tapped 148 | 148.006867 |
| GiantSteps `1240669.LOFI` | 170 | 170.954585 |
| GiantSteps `1676961.LOFI` | 170 | 169.973564 |
| Griphop | published 90 | 179.999783 |
| Trend | published 90 | 180.027250 |

The first DnB example is approximately 0.95 BPM above its annotation, outside
the generated fixtures' 0.6-BPM tolerance. Both hip-hop examples are double-time
failures. They are recorded as failures; no frozen-source tuning follows these
four independent music checks.

- A generated 148→90→74 playlist advances and wraps automatically on Deck 2
  with repeat ALL. The browser remains selected at index zero throughout;
  automatic readings follow the audio-head track and return approximately
  147.9998, 89.9949 and 73.9967 BPM. This exercises the installed app's automatic
  track changes, not just a selected browser row.
- While the tapped owner case is analyzed and both decks play, a separate
  six-second protocol-driven scratch run captures both records, releases one
  while retaining the other, regrabs it, then clears both contacts. Both-held
  and independent-release states are observed; final contact count and output
  xrun delta are zero. This is a finite software-protocol load test on physical
  hardware, not owner-operated touch/encoder or listening acceptance.
- All FILE runs report zero output xruns. Observed full-quality render rates
  range roughly 25–36 FPS across these windows; no before/after frame-rate
  comparison or manual responsiveness acceptance is established.

USB LIVE uses the four full music files decoded at 48 kHz stereo without time
stretching, played at their original rate into the physical instrument's USB
input. Both decks subscribe to that reader with independent analysis. The
sequence observes the first 48 seconds of DnB1, DnB2, Griphop and Trend, followed
by 44 seconds of a low-level continuous 1-kHz tone. These are excerpt windows,
not full-song LIVE evaluations, and the continuous sequence retains lock state
between music changes.

| LIVE excerpt | Observed automatic behavior on the two decks |
| --- | --- |
| DnB1, annotated 170 | Intermittent incorrect ~128.28–128.36; no confident lock; finishes unknown |
| DnB2, annotated 170 | Intermittent ~170.08–171.16; no confident lock; finishes unknown |
| Griphop, published 90 | Acquires a wrong double-time lock near 180.01/180.00 |
| Trend, published 90 | Retains the wrong ~180-BPM level through the next excerpt |
| Nonrhythmic tone | Both stale locks clear; final observations remain unknown |

LIVE genre acquisition is **not accepted**. The first excerpt's spurious
provisional readings also prevent describing the limitation merely as a missing
lock. The final tone still advances over 2.0 million captured frames, proving
that cleared BPM is not caused by a stalled input. Each music window advances
over 2.27 million captured frames. USB and output counters report zero xruns,
and the final LIVE capture status reports zero recoveries. Analog capture is
inactive in this isolated test; these results make no analog-accuracy claim.
Observed LIVE rendering is roughly 48–51 FPS in this finite run.

After testing, the launcher entry and original owner session are restored with
both original transports, combined view and Deck 2 focus. Owner preferences
compare byte-equal before reopening; launcher metadata compares equal; all ten
saved recording hashes are preserved. The reopened owner output is active with
zero xruns. Temporary task staging, music, fixtures, isolated session and device
diagnostics are removed; installed releases and saved user data remain. Stock
filesystems remain read-only. Source exports include no music or derived features.

The correction resolves the privately pinned 74/148 and earlier 75/150 examples,
but slow hip-hop metrical selection, LIVE confidence/acquisition, representative
held-out/external-method comparison, manual feel and listening acceptance remain
open. Whole-file spot checks and generated regressions do not establish general
musical accuracy, audio fidelity, calibrated timing or physical disconnect safety.

## Candidate-distribution LIVE tracking checkpoint — 2026-12-18

Development source only; installed release remains `33112454…`. The complete
native candidate list now feeds a bounded, time-decayed distribution before
scalar lock hysteresis. It preserves competing levels, caps duplicate votes,
requires a consistent lead and current source support, and resets for native
capture epoch changes. The causal benchmark follows this actual application
path and reports lock state. Capture/output/reconstruction code is unchanged.

All **732 host tests pass** with `CUTGLASS_THEME_ART_PATH` pointing to the
source-prepared artwork cache. The first bare test invocation lacked that
required cache; rerunning with the documented environment resolves its asset
errors. Seven added behavioral regressions exercise candidate ambiguity,
duplicate hypotheses, short rank reversals, unsupported old evidence, sustained
changes, capture epochs/stalls and clock reversal. Native source build, physical
workload and real-music acquisition acceptance remain pending. No new build is
installed at this checkpoint.

Offline research freezes 28 development/24 reserved public tracks before
algorithm comparisons, then selects eight further hip-hop examples with artists
reserved for evaluation before inspecting their results. The initial development
subset yields 12/28 strict beat-level results within 4% for the installed method,
15/28 for Librosa 1.1.0, and 10/28 for source-built Queen Mary (14/28 with
whitening), using the respective default settings. These are small-sample
configuration-specific comparisons, not general rankings. Queen Mary is built
and run solely as a separate offline research baseline; its GPL code is not
linked, copied or packaged into Cutglass.

The original experimental percussion-role scorer reaches 23/28 on development
and resolves the two published 90-BPM cases while retaining the two known DnB
cases near 171/170 BPM. It remains outside production pending synthetic/negative,
additional music, reserved evaluation and physical tests. Development accuracy
must not be described as held-out accuracy or installed behavior. Source audio,
derived feature caches, research programs and raw results remain outside exports.
Dataset and initial track attribution remain in the preceding validation record;
final public selection/provenance and independent results follow when frozen.

## Percussion-role and context-aware LIVE prototype — 2026-12-18

Development source only; installed release remains `33112454…`. Adds the
version 3 percussion-role scorer described in TEMPO_ANALYSIS.md, native
available-context reporting, context-gated temporal acquisition and retained
supported-level behavior. No capture/output callback, buffering, playback or
scratch reconstruction code changes.

With the source-prepared artwork cache, `python3 -m unittest discover -s tests`
passes **742 tests** in 54.4 seconds. The generated full spectral sweep retains
72/72 known tempos across 40–239 BPM. Added checks cover isolated kick/noise
pulses, percussion roles, dense subdivisions, actual context/reset duration,
source cache invalidation and LIVE acquisition/retention. These are host
software checks, not new physical audio or control validation.

The frozen complete-file public-music comparison yields **25/31 development**
against installed 12/31, and **18/29 first reserved evaluation** against
installed 15/29, at the annotated beat level within 4%. Unknown counts as a miss.
The two published 90-BPM development examples now read approximately 90, while
some other slow tracks still double. The reserved gain is insufficient to
establish general musical reliability. That 29-track split has now been
inspected and is research material for subsequent candidates.

Causal half-second replays expose a further limitation: retaining credible old
metrical support can preserve an initially wrong level; increasing acquisition
contrast can instead delay a correct 90-BPM lock. Current thresholds remain
experimental. No new physical build is installed and no real-time performance
claim follows from the host replay. A new 32-track stratified public selection
is frozen before the next method is selected. External beat-model experiments
remain separate research: no learned weights or external code are linked or
packaged. Source audio, private examples, features and operational reports stay
outside source exports.

## Hybrid beat model and capture continuity — 2026-12-18

**Implemented in development source; complete application acceptance pending.**
Version 4 combines the original percussion-role candidate scorer with the
MIT-licensed Beat This! small0 pretrained model, a new original C++ feature
frontend and separately source-built ONNX Runtime CPU. BUILDING.md records
pinned inputs, source build/conversion, license notices and update procedure.
No external analyzer code enters capture/output callbacks or reconstruction.

The full host suite passes **767 tests in 56.305 seconds** using the prepared
artwork cache. License checks and `git diff --check` pass. New gates cover exact
frontend shape/normalization, anti-phase stereo, protocol/process reuse, queue
bounds and cancellation, failure/close behavior, native pulse guards, model
expiry, model-ring ordering/reset, capture-discard generation, capture-stall
resume, semantic regional conflict, cancellation after blocking inference,
checksummed build inputs, safe extraction and required bundle/model notices.
The original generated 72-case 40–239 BPM pulse sweep remains correct with the
hybrid enabled. These are software fixtures, not physical scratch acceptance.

The integrated source frontend/model/native-policy comparison gives **85/92**
strict annotated beat levels within 4%, **five wrong levels and two unknowns**.
The installed method yields 44/92 and the percussion-only prototype 68/92.
Unknown counts as a miss. This set includes published slow hip-hop and DnB,
but all 92 have now been inspected during development. Earlier reserved splits
must not be described as untouched tests for this policy. A further 24-track
selection (three per eight genre/tempo groups) is frozen with source/model
hashes before evaluation, excluding all 92. The frozen policy returns **20/24** correct (two wrong levels, two unknowns),
versus 12/24 installed and 17/24 percussion-only. DnB, techno, house, breaks
and trance each pass 3/3; slow and other each pass 2/3; dubstep passes 1/3.
The slow failure doubles 87 BPM; another track halves 179 BPM. Source/model
hashes remain unchanged through evaluation, and all 24 IDs are disjoint from
the preceding 92. This small, stratified public set does not establish general
accuracy or independence from the pretrained model's training music.
Dataset provenance remains GiantSteps annotations revision
`d51ab2422e76abacfaa86616a57054bc222ec9fd`, checked preview MD5s and the published
hip-hop references described in preceding entries. Audio, feature caches,
weights and detailed operational reports remain outside source deliverables.

A standalone source-built backend was exercised on the physical GR-2 while
the preceding installed application continued playback. Three 16-second regions
of the owner's 148-BPM example return 148.148; the 150-BPM control returns 150
in its middle region and unknown in its intro/tail; the 144-BPM control returns
144, 144.231 and 144. Application output advances about 78 seconds with zero
output/analog xruns or recoveries. USB capture did not advance, so that route
was not exercised. This is inference-load and pinned-file evidence only: the
new complete application was not installed, no touch/scratch workload ran, and
no delivered-audio/listening conclusion follows. Installed release remains
`33112454bfd8957edf102622dde909636f2b45138c8a2926bd92ee584eefe52e`.

Remaining gates are the complete native application build/package verification,
additional frozen music results, and physical application FILE/LIVE acquisition,
playlist/source changes, stalled-input recovery and simultaneous scratch/load
checks with saved data preserved. Model CPU cost, queue progress and memory
must be checked with the actual application; backend inference alone does not
establish these. The owner currently has the physical instrument for use.

### Causal model replay correction

The benchmark now explicitly selects asynchronous LIVE analysis, advances its
source cursor on pushed chunks, and paces model-enabled input in real time.
Otherwise a fast offline loop would exercise blocking FILE model semantics
and produce misleading acquisition evidence. Native-only replay still runs
without pacing. A targeted regression verifies half-second pacing, source
cursor progression and LIVE mode selection. The complete application's source
policy is unchanged. Earlier neural-only cached/replayed estimates are research
results, not measurements of this integrated request scheduling.

Two integrated model-enabled host replays now run at actual source cadence,
each for 48 seconds through Analyzer/ModelSlot/ModelPool and TempoLock. The
published 90-BPM hip-hop reference first locks at 17 source seconds and ends
at 89.9945 BPM. The 170-BPM DnB reference first locks at 18 seconds and ends
at 171.1023 BPM. Neither contains a wrong locked observation under the 4%
criterion. Each first publishes a provisional reading at eight seconds;
provisional display is distinct from a lock. Wall durations are 48.020 and
48.019 seconds. This is host scheduling evidence, not physical input latency
or instrument performance. Four complete-file integrated host checks also
retain three correct DnB results and one unresolved DnB track, consistent
with the prior batch comparison. No policy thresholds changed for these runs.

### Complete native hybrid build

The complete native Debian 12 ARM64 build from committed revision `3e227d0`
passes with `bash build.sh --curvature-review`: **768 unit tests**, required
native audio/motor/controller/multitouch/cache/file/workflow checks, complete
startup-graphics parity and the retained curvature renderer gate. The source
model/runtime builder and converter run as part of this normal build. Package
verification accepts all **500 members**, identity
`e4f93cc1a289f3bb0c37fe8532f035ac1a2cfe63e96fad1e3f90993f9db1af0f`.
The preceding `b106d0c` candidate also passes its full build and verification;
all 76 Python/native application components compare byte-identical between
the two builds. Later changes add benchmark pacing/tests and documentation.

The committed source export is checked against every source-lock entry and
required integration/build/license member; it contains no music, model weights,
compiled runtimes, build caches or user data. These are build/package checks;
they do not replace the physical application workload gates below.

### Physical hybrid FILE application and dual-deck protocol load

The verified candidate runs on the physical GR-2 with isolated writable test
configuration, leaving the installed release in place. Complete DnB/hip-hop
FILE scans finish with **170.8997 and 90.0459 BPM**, respectively. Fourteen
model requests complete with zero failed requests; the queue drains and remains
idle. Initial simultaneous protocol-driven record gestures capture both decks;
releasing Deck 1 leaves Deck 2 held, then releasing Deck 2 clears both contacts.
This establishes delivered application/protocol behavior, not manual touch feel.

Across **8,561,864 output frames (178.37 seconds)** and 8,561,816 analog input
frames, output/analog xrun and recovery deltas remain zero. USB does not advance
in this FILE phase, so it is not exercised here. The passing run verifies all
ten saved recording hashes and owner settings unchanged, then restores the
normal entry/session. Eleven sampled load observations show maximum app RSS
958.55 MiB and model-worker RSS 355.79 MiB. The two-record combined scene has
median 28.60 FPS over nine model-active observations and 34.05 over two inactive
observations. That small, non-paired sample is not a controlled renderer-cost
comparison or listening/latency acceptance; further LIVE/load checks follow.

Initial automation attempts do not count as passing workload tests: a camera
helper rejected the status-only `physical_zoom` field, then a short SSH wrapper
timeout interrupted a long scan before its cleanup. The helper is corrected,
the installed launcher template/owner session restored, and the complete FILE
run uses a detached controller with persistent task-local logs. No stock OS
filesystem changes or operational user-data backups are made.

### Physical LIVE, source changes and PCM evidence

On the physical GR-2, two LIVE decks subscribe independently to the same USB
music input. Both lock near 90 BPM, then follow a controlled 90→170-BPM change
at approximately 171 BPM. A seven-second host stream pause produces a genuine
capture-counter stall. Both locks clear on resumed capture instead of using
pre-gap history, then reacquire 170-BPM material. A steady 1-kHz tone expires to
unknown on both decks. **13,141,192 output frames (273.77 seconds)** and
12,794,352 USB frames advance with zero output/USB xruns or recoveries, and
23 model requests finish with zero failures. Analog capture is inactive in this
LIVE phase; this does not establish known-reference analog tempo acquisition.

Measured from each phase's first sample, initial locks take 22.34/30.44 seconds;
new 170-BPM locks take 44.65/41.55 seconds after the music change. The old reading
can remain visible until approximately 34.44 seconds into that transition.
Following the interruption, fresh locks take 33.38/20.20 seconds from the
reacquisition phase's first sample. Tone-phase last known readings occur at
22.30/30.34 seconds. These are sample-relative observations with polling and
shared-worker delay, not input-to-output latency guarantees. Conservative
windowing/holding remains a visible acquisition tradeoff. An earlier run used
an incorrect RPM gesture; another test player stopped its input early. Those
incomplete runs do not count as passing transition tests. The corrected test
verifies continued capture progress and restores host playback/audio routes.

An isolated application FILE check pins the owner's original tapped 148-BPM
file independently of the active playlist and reads **148.0505 BPM**. It cues
to a DnB file, waits for pending inference, then returns to the original source.
No wrong-source DnB estimate appears after the allowed polling interval; the
original source reacquires near 148.0263 BPM. During pending analysis, a
screen-quantized protocol scratch drives a separate, channel-isolated 1-kHz
DIGITAL source. All **192,000 retained PCM frames** pass the continuous-window
reference, including 85,537 positive, 82,246 negative and 23,058 reduced-gain
frames. RMS error is **1.1704e-5**, peak error **3.4143e-5**, maximum absolute
rate 0.78572. Across 3,482,368 output frames (72.55 seconds), output/analog
xrun/recovery deltas remain zero. These are PCM accepted by the output API,
not post-DAC capture or manual scratching/listening acceptance.

Automatic playlist checking follows 148/90/170-BPM sources through indices
**0→1→2→0→1→2→0** while browser selection remains zero. Every source obtains a
correct estimate; FILE→LIVE→FILE changes reset tracking and recover the cached
FILE estimate. A +0.0064 nominal pitch change scales 147.9976516 to
148.9448366 BPM exactly once. A separate physical LIVE check scales about
90.1139 to 121.6537 at 45 RPM, then returns to the original value at 33⅓ RPM.
The successful playlist run advances 7,579,560 output frames (157.91 seconds)
with zero output/analog xruns or recoveries. Owner settings and ten saved
recording hashes remain unchanged through the passing runs.

Separate production-analyzer checks on the physical instrument use pinned
intro/middle/tail windows of the owner's three reference files, including the
native scorer, model and fusion guard. Regional consensus returns **147.9596,
143.9073 and 150.0171 BPM** for the 148/144/150 controls. Nine model requests
complete without failures while the normal app advances 3,042,416 output frames
(63.38 seconds), with zero output/analog xruns/recoveries. This checks production
analysis on selected regions; it is not a full GUI scan of all three files.

### Startup resource ordering

One exploratory mixed LIVE/FILE session remains at 288 accepted output frames
while analog input progresses, so it cannot establish playlist advancement or
audio stability. Controlled reopening restores progress. A matching installed
build startup subsequently advances normally, and the repeated hybrid playlist
run above also starts and passes. No kernel audio error is logged in the
observed failure interval. The cause of that isolated startup stall is not
established, and it must not be described as fixed by the following ordering
change.

Optional FILE analysis now waits until accepted output passes 24,000 frames
(half a second at 48 kHz), beyond the instrument's initial playback buffer,
before creating its tempo decoder/loading inference. This keeps optional work
out of audio initialization without changing audio callbacks, buffering,
reconstruction or classifier rules. Cancellation/close still work while waiting.
All **770 host tests pass in 57.000 seconds**, including two startup-ordering and
cancellation regressions. The final native rebuild and physical startup/FILE
recheck for this ordering change are pending.

### Final startup-ordered build and shutdown handoff

The complete native source build from **`4716ffe`** passes all **770 unit tests
in 58.988 seconds** and every required native audio/controller/cache/workflow,
startup-graphics and retained-curvature gate. Verification accepts **500 files**,
identity `80c722e29e8bbbd43e477620cc47b324e2511f16ea44b6ed62e95b92377fda8f`;
archive SHA-256
`60cb7df929d2bd622ea94d242362678c674f82ca5a6ae22ecefc1b1560d08258`.
Against the preceding fully tested hybrid package, only `source_tempo.py` and
build provenance differ. All native/model/artwork files are byte-identical.

Physical preflight layers the committed startup-ordering Python module over
those verified native/model/artwork inputs. The source module hash is
`9f6c8d2474fa03a3590937d7b3bbb204bbf587e5ee478816fd433ce0ec7ab7c6`, matching the
final archive. Complete simultaneous FILE scans and initial independent
protocol scratching pass again: **170.8997/90.0459 BPM**, fourteen successful
model requests, **8,356,448 output frames (174.09 seconds)**, and zero
output/analog xruns or recoveries. Three subsequent cold-start checks each
advance output (194,816, 195,600 and 195,584 frames over their measured windows),
with zero xrun/recovery deltas, and restore the owner session. Settings and ten
saved recordings remain preserved. These checks do not establish the cause
or permanent resolution of the earlier isolated startup failure.

The owner then ends physical access for the day. No test/controller remains
running and no further device access is made. The normal preceding installed
release remains `33112454…`; **the final package is staged but not installed**.
Final installed-release/reopening verification and physical task-directory
cleanup must wait for the next authorized hardware session. Source/docs/export
completion continues locally. Owner listening/scratch-feel acceptance also
remains open; accepted-output PCM/protocol checks must not be relabeled as
post-DAC listening or manual feel approval.

## Items 17, 11 and 18 — source profile, release audit and manual — 2026-12-18

No physical hardware was used and no runtime was installed. App/DSP/control
sources remain unchanged; matching application revision is `4716ffe`.

- All **775 host tests pass** with the complete source-derived artwork cache;
  its 327 compressed artwork payloads also match their declared pixel digests.
  The initial 773-test attempt used an older cache missing TECHNO and failed one
  artwork load; rerunning the full current 775-test suite with complete artwork
  passes. No runtime workaround or source quality reduction was introduced.
- Profile regressions verify actual Controls/Geometry/scope restoration,
  non-mutating/idempotent scoped merging, preservation of personal session fields
  and rejection of old/malformed schemas. CLI smoke confirms input unchanged,
  separate candidate creation and refusal to overwrite it. There are no physical
  baseline, latency, feel or listening observations in this task.
- Release archive tests reject unsafe paths, links, duplicate/generated members
  and changed source content. The actual final previously native-built package
  `80c722e29e8bbbd43e477620cc47b324e2511f16ea44b6ed62e95b92377fda8f`
  verifies all 500 runtime files; two fresh repacks have identical archive bytes
  and the original bundle identity. Temporary local installation/reinstallation
  preserves synthetic saved-audio/settings/userdata and custom launcher metadata.
  Modules present in app/ match this package. The older canonical local archive
  was rejected for four mismatching modules; the verified final candidate is the
  runtime audit input. This is packaging/local reinstallation evidence, not a
  new native compilation, on-device upgrade, audio or physical test.
- The reusable manual skill validates with skill-creator's validator and is
  installed for reuse, retaining its portable source/template/style/PDF workflow
  in the project. Its PDF pipeline was exercised on the actual manual and full
  control reference. No suitable installed PDF/writing skill was available; the
  workflow is self-contained with pinned authoring dependencies.
- The source-rendered panel/VINYL/AUDIO screens use actual UI drawing with
  synthetic idle state and module/pixel SHA-256 provenance. They establish UI
  labels/layout only. No operational details or personal audio/files appear.
- The final manual PDF has **42 pages**, **40 outline entries**, linked contents,
  page numbers and searchable embedded text. All page contact sheets were
  inspected, with readable-scale inspection of the guide, settings screenshots
  and dense/split control/settings tables. Automated text bounds pass on every
  page. Review caught absent Vera glyphs for one-third and arrows; explicit text
  equivalents replace boxes, and unknown absent glyphs now stop generation.
  Two complete generations produce byte-identical PDF bytes. Reviewed PDF SHA-256:
  `35f69cddd7d1d694d9e3a6b699fef7ed4bb1ca411abd44467023b57636f5640a`.

Generated PDF/renders, package/audit reports and archives remain outside source
commits. The 670-file committed-source export passes exact-HEAD content comparison,
generated/private-member rejection and corresponding license/build/manual checks.
The generated source-audit report records the concrete exported revision.
The current installed runtime and pending hybrid deployment remain unchanged.
Physical manual walkthrough, profile listening/feel and all previously open
product release gates remain pending. A green engineering audit always retains
`release_accepted: false` while these gates are open.
