# Scratch travel calibration

Task 6 currently uses a mathematical reference: calibrated screen distances,
circle geometry and the application's declared source-coordinate units.
A reference turntable is not required for these checks. This establishes
software consistency; it does not establish sensor accuracy or turntable feel.
See [validation](docs/validation/calibration.md#scratch-travel-calibration-audit--2026-12-14)
and the [roadmap](ROADMAP.md#remaining-work-index) for acceptance status.

## Scratch response and compensation

Open Settings → DECK 1/2 → VINYL. SCRATCH RESPONSE defaults to
STANDARD. SPINDLE GUARD adds protection for touches near or across the
center. Both use calibrated angles. ZOOM-INDEPENDENT TRAVEL defaults
to ON. MOD toggles it for the focused deck.

For STANDARD/SPINDLE GUARD, a circular screen arc of `s` calibrated millimetres
at record radius `r` millimetres and zoom `z` gives `s / (z × r)` radians when
compensation is OFF, or `s / r` when ON. These describe arcs, not straight chords.
Equal strokes nearer the spindle traverse more source audio. Pure radial motion
adds none. Use STANDARD with compensation OFF at 100% for a literal physical
distance comparison; 100% can show only part of a large record on this screen.

Old FIXED 100% and REAL MM settings become STANDARD with compensation
on and off respectively. RECORD ANGLE becomes SPINDLE GUARD. Retired
ANGLE and LEGACY ANGLE use STANDARD, preserving the compensation setting.
Travel can change for these old pixel-based angles when the X and Y scales
differ. See [controls](CONTROLS.md#scratch-response-and-zoom-compensation).

The controller converts mapped radians to source frames using
`48,000 × 1.8 / (2π)` frames per radian. Its release rate uses the same units.
The 33⅓/45 RPM choice changes motor speed rather than this hand-angle conversion.
These are application conventions, not measurements from a reference deck.

TOUCH TRACK (DIRECT/STABILIZED) is a separate position-estimation choice.
The numerical audit supplies exact coordinates without a sensor rounding cell;
it does not establish either estimator's physical accuracy or feel.

## Checks available without a turntable

Run the numerical audit from the source directory:

```sh
python3 -m unittest discover -s tests -p test_travel_calibration.py -v
python3 -m unittest discover -s tests -p test_scratch_response.py -v
```

It checks signed source displacement and release against independently generated
screen arcs across record sizes, zoom, radius, both RPM choices and the angular
wrap boundary. It also checks equal-distance scaling, radial cancellation and
stationary contacts during pan/zoom in Deck 1, Deck 2 and combined views.
No instrument, audio device or saved preferences are opened by these tests.

## Physical checks performed — 2026-12-14

The owner confirms the existing 50 mm horizontal and 20 mm vertical rulers,
and temporary on-screen markers at 30/60 mm from the spindle with 10 mm vertical
strokes. No display-calibration adjustment was needed. REAL MM / 100% up-and-back
strokes on 7/10/12-inch records followed in both directions without a reported
jump. The 7/12-inch strokes have valid native-position traces; the 10-inch stroke
has visual confirmation only. A stationary finger also remained steady while
zoom changed from 100% to about 232% and back. See the
[physical evidence](docs/validation/calibration.md#physical-travel-markers-and-finger-checks--2026-12-14).

Earlier 7-inch attempts hit the start of available history and could only move
forward on the return. Those attempts are excluded from travel acceptance.
Before each stroke, ensure recorded material exists on both sides of the head.
For LIVE, let capture accumulate, then use Shift+Play to jump near the newest
captured position while preserving the stopped motor state. For FILE, use a
position inside the playlist, away from its limits. Silent captured material is
sufficient for a visual geometry check; it supplies no listening evidence.

These are selected observations, not the full physical matrix. Finger placement
and reported touch centroids differ; coordinate-based agreement does not
independently measure sensor accuracy. Original data and settings were restored.

## Continuing physical calibration

Preserve the existing per-deck settings before adjusting them and restore them
afterwards; preferences save automatically. The normal application provides the
50/20 mm rulers; this session also used temporary spindle/stroke crosshairs.

1. In Settings → TOOLS → DISPLAY CALIBRATION, measure the horizontal 50 mm
   and vertical 20 mm rulers. Correct width and height independently if needed.
   The calibration is shared by both decks.
2. With STANDARD, compensation OFF and 100% zoom, check touch alignment and equal measured strokes
   at identified inner/outer radii, in both directions. Repeat for 7/10/12-inch
   records and both deck views. Record the actual contact radius and path;
   an equal stroke at an equal *fraction* of different records has a different
   physical radius and is not expected to produce identical rotation.
3. Broaden stationary holds, radial strokes, release, and camera changes while
   holding. Compare zoom levels using each mode's rule above. Keep physical
   sensor/gesture observations separate from exact-coordinate test results.

Reference-turntable friction, slip, release feel and listening comparison remain
unverified. Neither a ruler check nor these numerical passes establishes them.
