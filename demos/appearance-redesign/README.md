# Vinyl and held-control renderer candidate

New, isolated implementation for the owner's resumed 2026-12-16 redesign.
**Review prototype; production integration and owner acceptance pending.**
The isolated viewer leaves the application, installed build, control router,
saved scheme names, audio and user data unchanged. A later explicit owner request
authorizes the optional physical review package described in BUILDING.md; that
installation remains unapproved and reversible. The preserved studies are implementation
targets, not evidence that these rendered candidates have been accepted.

This directory contains original image-created full control assemblies,
reproducible offline asset preparation, a native C lighting candidate and an
SDL renderer review. It does not import the rejected pressed-face builder,
luminance mask or rejected cap atlas. Prepared control states contain complete
colored faces/recesses; state changes select their registered UV rectangles.

## Build and view

Use a workstation or a disposable native Debian 12 ARM64 builder. Install
`build-essential python3-venv libsdl2-2.0-0 binutils xz-utils ca-certificates`
in that builder. macOS additionally needs SDL2 and a C compiler. Python 3.11 is
the reference interpreter. No dependency installation belongs on the instrument.

```sh
python3 demos/appearance-redesign/build.py --serve
```

Open <http://127.0.0.1:8772>. Everything generated, including Python packages,
font downloads, raw pixel caches, shared libraries and review frames stays under
`build/appearance-prototype/`, excluded from source commits/exports. The script
pins NumPy 2.2.6 and Pillow 11.3.0 and verifies the Debian Liberation 2.1.5-1 font
package SHA-256 before extracting it. Its OFL notice remains in the extracted
`usr/share/doc/fonts-liberation2/copyright`. Fonts are downloaded by the builder;
font binaries are not distributed. SDL2 is the documented builder dependency.
PNG source artwork in `art/` is original generated project artwork, retained
with its prompts in [ARTWORK.md](ARTWORK.md).

The gallery contains all eighteen schemes and both identities. Review controls:

- Synchronized PERFORMANCE/FULL frames, same signed angle, exposure and camera.
- Stationary, forward, reverse and scratching angle sequences; a scrub slider.
- Both decks, individual decks, 7/10/12 inches, fit/zoom and black override.
- Released, FWD, REV and simultaneous held appearances.
- Enlarged released/held pairs per deck, native 1024×600 released/held pairs,
  chassis/rim context and unchanged approved study sheets.
- Monitor layout guides. These are explicitly illustrative layout overlays;
  production monitor routing/framing integration is still pending.

The server uses the application's SDL textured-triangle functions and chassis,
label, strobe and camera primitives with the new native surface candidate.
It does not open audio/input devices or deserialize owner preferences. Browser
animation cadence/software rendering cannot validate instrument timing or feel.

Optional browser checks, while the review server is running:

```sh
uv pip install --python build/appearance-prototype/review-venv/bin/python playwright==1.66.0
build/appearance-prototype/review-venv/bin/python -m playwright install chromium
build/appearance-prototype/review-venv/bin/python demos/appearance-redesign/browser_check.py
```

Screenshots/check summaries stay in ignored builder storage. Use pip inside that
same virtual environment if uv is unavailable. The build script also supports
plain pip and prefers uv when present.

## Material and lighting design

All 36 rotating surfaces contain grooves, seeded grain/scuffs and a bounded
high-pass residual from illustrated reference material. Broad directional
painted glare is discarded. Distinct pressing colors remain in albedo. Black
has an independently constructed, achromatic surface, never colored glare
converted to gray. Pixel surfaces retain discrete sampling and contours.

A single area lamp above/left of the deck pair supplies the same scene light to
both decks. Their ±250 mm scene positions change incident directions. Camera
framing does not rotate the light. Each scheme has its own groove-lobe width,
polish, diffuse return and microscopic slope response. The opposed weaker
reflection is the other flank of the concentric grooves under that same lamp.
PERFORMANCE already renders the complete light. FULL increases radial sampling
and adds tiny irregular record-attached slope responses, bounded to 1.6 color
units. It never adds an additive highlight or changes the broad lobe. Only the
actual signed record angle drives moving surface response. Stop/retrace is
deterministic. This is a material renderer, not a measured physical BRDF. The isolated material
atlases use 352-pixel tiles, matching the existing illustrated material cache.
Production integration must retain the native high-resolution original platter/
rim sampling and recheck fine detail at the actual cameras.

Control preparation retains generated colored relief, repairs generated ink
and stamps identical deterministic FWD/REV typography into both states. This
prevents FAD substitutions, changing glyph positions or generated label drift.
Each state includes its entire cap and recess, not a gain map. Existing satin
caps remain satin across the nine original silver-cap schemes; NOIR is graphite
with cream ink. Paper, ceramic, champagne metal, colored resin and pixel
assemblies remain separate materials. 8BIT Deck 2 remains blue.

Complete candidate button bounds are shared across identities within each
scheme. They include recess/edge/shadow, have at least 10 mm world clearance
from the 166 mm platter boundary, at least 4 mm case clearance and more than
8 mm inter-button clearance. These are software geometry measurements. Actual
hit geometry must be changed to these exact bounds during integration, including
minimum projected target checks and independent contact ownership tests.
Calibrated record radii, spindle anchors and source label centers are preserved.

## Cost and remaining integration

The candidate prepares all light/size/deck corners before rendering, with no
per-frame allocation, image processing or map generation. Native corner storage
is **11,523,600 bytes**. The existing eight-slot lighting/relief arrays occupy
5,359,680 bytes, so replacing those would add 6,163,920 bytes of native tables;
that is a planning estimate, not a measured installed memory change. The review
library includes the old graphics header as well as the candidate.

One surface batch per deck uses 5,214 PERFORMANCE or 13,854 FULL vertices,
compared with 3,486 / 9,246 in the existing separated-light path. There is no
additional reflection pass. Other former generic-sheen paths have different
baselines and need their own matched physical comparison. At one loaded scheme,
the review retains 8,327,680 bytes of texture pixels plus a 277,080-byte vertex
buffer. It drops a scheme's textures when changing schemes. Its HTTP frame cache
is bounded to 24 compressed images; the exported gallery is offline artwork.
Production keeps multiple schemes/sizes and requires a separately measured budget;
the review's smaller active set must not be presented as a production saving.

After owner direction approval: integrate the complete surfaces/controls, make
source assets/registered draw and hit coordinates agree, preserve fallback
rendering/Settings previews, verify all schemes/decks/sizes/cameras/monitor
layouts, then perform matched physical frame-time and output-underrun comparisons.
Physically verify FWD/REV hit alignment, independent release/cancellation,
simultaneous record/rim/held-control gestures, return/reopen and volume operation.
No physical acceptance of the candidate is claimed. Do not silently simplify an
approved candidate to meet a budget; investigate and present any necessary change.
