# RISOGRAPH option 3: gentle per-deck curvature

Owner-assigned option names are stable in [options.json](options.json) and
AGENTS.md. Option 1 is the preceding build currently left on the GR-2; option 2
is the newer separated-pressing/shared-light candidate. This preview adds physically scaled gentle
curvature to option 2. **Option 3 is not installed or accepted.**

This revision applies the playable-curvature constraint in physical units.
Blue/red have different broad smooth profiles. Their centre and inner 50 mm
remain flat on the support plane; outer regions rise smoothly and never pass
below that plane. Height is bounded by 0.30 / 0.22 mm for 12-inch blue/red vinyl
and scales down for smaller records. The quintic radial transition has zero
slope at its endpoints, avoiding abrupt bends. Actual sampled maxima across
supported sizes are 0.293 / 0.192 mm, slopes 0.488 / 0.320 degrees, and vertical
acceleration at 45 RPM below 4.44 mm/s². These conservative geometric checks
support a shallow playable-looking pressing; they are not universal cartridge
tracking certification or physical testing of a manufactured record.

The cached normals are derivatives of that same millimetre-scale height surface.
They rotate with the actual record angle. A normalized GGX/Smith response compares
the curved and flat surface under the same point emitter at (-220,-1800,2200) mm
and an overhead orthographic view, using the original paired spindle positions.
There is no arbitrary slope gain, shifted painted-light map, second glare pass
or time input. Flat reference returns option 2 exactly. The retained material
and original illumination remain art-directed, not a measured PVC BRDF; this is
physically scaled surface geometry with a standard microfacet response, rather
than a complete measured-material/dynamic stylus simulation. Reflection geometry
follows [PBRT's specular reflection conventions](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission).

Both modes receive this material response. PERFORMANCE and FULL retain option
2's respective mesh densities. This preview does not claim that FULL's extra
cost is justified. Native shape arrays add 4,718,608 bytes, prepared once. Hardware
cost/behavior remain untested. All changes remain in the isolated demo; the
production renderer and physical option 1 installation remain unchanged.

The viewer calls actual `PhysicalArtwork.draw` for all three options, using
identical camera, exposure, artwork, buttons and angle sequences. Option 1 uses
the unchanged preceding native artwork paths while hiding the new pressing ABI;
option 2 uses the current production atlas; option 3 replaces only its native
surface color response. The original source caches and approved controls remain.
Labels, geometry, material UVs, spindle and strobe positions are unchanged.

Use the existing pinned Python 3.11 review environment and prepared theme caches
from `demos/vinyl-lighting-v2`. A workstation C compiler, SDL2 and FFmpeg are
needed to reproduce the optional smooth visual clips:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror -shared -fPIC demos/vinyl-lighting-v3/lighting.c -o build/appearance-prototype/option3-lighting.dylib -lm
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v3/check.py
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v3/render.py --clips
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v3/render.py --port 8775
```

Open <http://127.0.0.1:8775>. Compare option 3 against either preceding option,
switch quality, inspect blue/red/both decks, and choose forward/reverse/scratch
or a stationary angle. Enlarged deck crops are labelled explicitly. Native
scene width is available. The viewer's H.264 clips encode 108 native frames per
revolution at 60 frames/s, corresponding to 33⅓ RPM. These are prerecorded
angle studies for smooth viewing, **not evidence of instrument FPS or timing**.
Reverse uses the same reversed frame sequence; scratch uses the same signed
oscillating angle input for every option. Stop/angle requests render live native
frames and remain stationary until a new explicit angle is supplied.

Native checks exercise 120 actual-map cases: both identities, all three sizes,
black/themed vinyl, both qualities and five signed angles. They compare option 2
and 3 geometry, material UVs and alpha exactly, check response bounds, stopped
repeatability, wrap and return-to-angle reversibility. Optional Playwright
checks use the existing check environment:

```sh
build/appearance-prototype/check-venv/bin/python demos/vinyl-lighting-v3/browser_check.py
```

Generated libraries, maps, videos, screenshots and check results remain under
ignored `build/` storage. No physical GR-2 action is part of these commands.
