# RISOGRAPH option 3: gentle per-deck curvature

Owner-assigned option names are stable in [options.json](options.json) and
AGENTS.md. Option 1 is the preceding build currently left on the GR-2; option 2
is the newer separated-pressing/shared-light candidate. This preview adds sparse
unevenness to option 2. **Option 3 is not installed or accepted.**

Following owner clarification, this preview uses gentle compound curvature
across each pressing, rather than the first interpretation of isolated patches.
Blue has a shallow cylindrical bow with an asymmetric outer curl. Red has a
different principal curvature, an opposite curl and a soft twist. An analytic
quadratic/cubic height profile is differentiated into a bounded normal map before
rendering. The centre remains seated. These are illustrative effective slopes,
not a measured physical scan. Further themes must receive individually designed
per-deck curvature profiles; this proposal explicitly supports only RISOGRAPH.

At the actual supplied record angle, native code samples the material normal,
rotates it into the deck frame and perturbs that deck's existing illumination
using its prepared spatial derivatives. Those derivatives come from option 2's
same per-deck response to the single scene emitter. No new bright lobe, additive
pass, timing source, geometry deformation or whole-record periodic warp is
introduced. Local response is capped at ±18/255 illumination units per channel;
that is before multiplication with the retained vinyl material, not 18 final
screen RGB levels. Curved regions passing quiet parts of the light field have little
response. Stop/reverse/scratch motion uses the actual signed input angle.

Both modes receive this material response. PERFORMANCE retains option 2's
coarser mesh; FULL retains its denser sampling. This preview does not claim that
FULL's extra cost is justified: the owner decides the visible result first.
Native arrays add 1,516,592 bytes, prepared once. Hardware rendering cost and
physical behavior have not been tested for option 3. Production source is
unchanged; all modifications live in this isolated demo.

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
