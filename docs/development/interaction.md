# Interaction and display requirements

[Controls](../../CONTROLS.md) owns the complete current mapping. Check the
session router, input handlers and guide against it. Cover normal and Shift
actions, Operator turn/push, fader behavior, global and per-deck scope, active
and ignored controls, entry, edit, confirmation, cancellation and exit on
every page and modal. Update the manual and screenshots when behavior changes.

## Input ownership

- Respect launcher input ownership and recovery chords. Suppress conflicting
  actions. Clear held state on cancellation or input loss. Retain the deck,
  modifier and candidate from press time through release.
- Track contacts separately. Never let a hidden page capture a visible deck’s
  gesture. A scratch on the other deck keeps encoder focus. Reanchor on camera
  and focus changes without adding source travel. Keep projection and touch inverse.
- Keep the combined view split at x=512 even with monitor docks. Camera link
  and monitor links are independent. Preserve the single and combined camera
  families. Record size, sound and scratch settings stay per deck.
- Use one continuous detent policy across all routes, including Settings and
  camera editors. Preserve canonical response and event timestamps. Retain
  the two-extra-click hold and 0.6 s pause release, reversal and fine rules.
  Scope state by parameter and deck. Resync on touch, external changes, target
  change or input loss. Exclude slip friction and discrete choices. Verify all
  routes and distinguish owner feel from protocol checks.

## Overlays and transitions

| Monitor layout | Geometry |
| --- | --- |
| VERTICAL LEFT or RIGHT | Two adjacent 60 px lanes at the chosen edge |
| VERTICAL L/R | One 60 px lane at each edge, Deck 1 left, Deck 2 right, central controls at x=60…964 |
| HORIZONTAL L/R | Decks side by side, including saved HORIZONTAL |
| HORIZONTAL STACKED | Deck 1 above Deck 2, centered 496 px lanes, heights 39 and 38 px |

Vertical lanes run from the top menu to the lower bars. Use full-width
lower bars, motor status at the bottom, fader above it and horizontal
monitors above both. Reserve only the enabled bars. Keep top parameter
text centered under its encoders. Move controls and fader track clear
of docks with matching hit geometry. Never rescale or recenter the record.

Keep monitors, fader and value overlays touch-through. Hiding bars leaves
controls active. Fade a departing adjacent deck smoothly. Use full-screen
grouped Settings cards without performance bars or virtual encoders.

Slide Settings from the right, Files from above and Guide from the left.
Use monotone quintic easing, 200 ms in and 180 ms out, synchronized black
fades, no bounce and guards for new contacts. Latch direct performance frame
state under the shared input lock even outside transitions. Paint outside
the lock. Test readout pixels when each dialog opens between frame selection
and lower-bar drawing.

## Performance guide

Keep Shift+MIX's illustrated guide in app/control_guide.py accurate for every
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
encoders and fader to inspection until explicitly enabled. Shift+MIX and CLOSE
always exit, while shared Master/Phones remain available. Enabling must re-arm
fader pickup; mode changes cancel pending button actions. Preserve safe release
of existing record/rim/pitch contacts without applying ignored motion. Explicit
view/Settings navigation stays separate from control inspection; preview must
not apply parameter/camera resets.
Cover all performance contexts, mapping coverage, text fit and interaction safety
in the existing control-guide checks whenever this UI or its mappings change.

## Settings help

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

## Choice popup entry behavior

Every popup with multiple choices must open on the currently selected item.
The gesture that invokes the popup must not advance, cycle or apply an option;
only the next distinct deliberate press or turn may advance the selection.
Initialize the highlighted item from current application state whenever the
popup opens, rather than a stale cursor, prior cancelled draft or first item.
Keep active/applied and preview states distinguishable, and preserve the
popup's confirmation/cancellation and press-time ownership rules. Apply this
requirement to new and modified multi-choice popups and their input handlers.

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
