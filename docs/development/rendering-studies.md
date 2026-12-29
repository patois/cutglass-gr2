# Rendering studies and optional builds

These notes describe particular comparison implementations. References to
production, default builds and measurements below apply to their original
checkpoints. See [shared TECHNO rendering](../../BUILDING.md#shared-techno-surface-and-startup)
for normal builds today. Keep review builds separate from release artifacts.
Deployment requires a new owner request.

## Retained curved renderer for comparison

Both modes use the same 4096-pixel atlas (67,108,864 bytes) and fixed scene light.
PERFORMANCE uses a reduced curved mesh (3,486 surface vertices); FULL uses 9,246.
The existing lamp contribution adds 1,152 vertices per record in either mode.
Coverage stays circular in normalized record coordinates, with unchanged nominal
record radii and calibrated physical pixel aspect. Linear sampling applies to
the vinyl edge, including schemes whose labels/controls use pixel art.
No per-frame texture generation or additional surface draw pass is introduced.
The retained curvature variant keeps its existing bounded normal cache and
profiles; only material preparation and duplicate shading work change.

The fused curvature renderer evaluates each shared corner once. The performance
view submits shared corners with an immutable index stream while preserving the
existing triangle order and attributes. With the fixed lamp contribution this
uses 1,832 / 2,807 unique vertices instead of 4,638 / 10,398 expanded vertices
for PERFORMANCE / FULL. Index storage is bounded at 88,000 bytes, shared by both
decks. Existing expanded APIs remain available for previews, comparison and
compatible libraries. SDL may internally expand indices, so these counts do not
establish a GPU bandwidth reduction or a frame-rate gain.

The default GLES2 path now keeps vinyl mesh corners, two index streams and a
bounded six-entry mesh/normal-field cache on the GPU. Its vertex shader evaluates
the retained rotating-material lighting at the original corners; its fragment
shader samples the same atlas. Camera, rotation and material choices use uniforms.
The original CPU renderer remains available automatically for missing GLES2
capabilities, shader/allocation errors and other SDL backends, and explicitly
with `CUTGLASS_GPU_VINYL=0`. TECHNO retains its independent photographic path.
Saved pressings are prewarmed before audio starts; theme/size/material changes
can upload on a cache miss. Normal rotation uploads no mesh/normal texture.
The cache retains at most six 1,625-corner, 40-byte VBOs, 25,344 shared index bytes,
and six RGB32F normal fields (256² for curvature; 1² for flat). Driver allocation
may exceed the nominal RGB storage. Existing CPU caches remain for fallback.

`libcutglass-gpu.so` is built from original C source using builder-only SDL2/GLES2
headers. It resolves SDL from the application's loaded library and GLES functions
through that SDL context; it does not install drivers or libraries on the
instrument. `prepare-build.sh` installs development headers and Mesa offscreen
runtime dependencies inside the builder. The required `tests/gpu_pixels.py` gate
compares CPU/GPU RGB output for all retained pressings, both qualities, three
record sizes, clipping, following SDL commands and both window/texture targets.
Software Mesa checks verify functional pixels, never instrument performance.
Telemetry reports GPU uploads/draws and `gpu_upload_ms`; surface timings remain
CPU submission times, not GPU timer queries.

The native `pressing_light` and `curvature_exact` gates reconstruct every indexed
triangle and compare its complete attributes with the expanded references. The
`waveforms` gate compares native mono peaks and final monitor rectangles with the
stereo reference across LIVE/FILE history, missing data and fractional zoom. The
new mono path retains the four-pixel grouping, both-channel transients, asymmetric
int16 clipping, interpolation, gain and rectangle rounding; it reuses bounded
per-deck buffers. It still takes a coherent source snapshot under the existing
short lock and reduces peaks after releasing that lock.

## Earlier fallback and gloss experiments

The no-atlas fallback procedural pressing for the ten original themes bakes fine
concentric grooves, four track divisions, runout and dark outer lead-in into
the same atlas/legacy textures. Texture dimensions, upload count and steady-
state Performance rendering remain unchanged. Fine-groove contrast is reduced
for coarse startup samples and tinted material stays below saturation.
MARKER POSITION reuses the bounded native marker buffer, transforming each
style into an outer-groove, inner-groove or label annulus before projection.
LINE remains a one-pixel stroke. Markers draw above labels; source-anchored cue
phase and the independent finger cue ring keep their original meaning.

The shared renderer also retains bounded caches for immutable line-point arrays
(256 entries) and deck-colored text spans (1,024 entries), plus the current SDL
draw color. Alpha rectangles and transparent-layer clears update the same color
state. Opaque opacity contexts do not force a redundant batch flush. These
caches apply in both quality modes without changing textures, audio, input or
pixel output; they reduce repeated Python/SDL preparation rather than lowering
artwork resolution.

The accelerated heritage path now resamples RISOGRAPH's separated material
into the existing neutral 2048-pixel pressing tile at startup. The second
material tile supplies the static BLACK fallback; the platter/spindle remain
unchanged. No additional GPU texture is allocated. Native heritage vertices
reuse RISOGRAPH's cached lighting, neutralize its illumination hue and apply
the original palette RGB (neutral dark tint for BLACK). Texture coordinates
rotate with record angle. PERFORMANCE submits 3,486 vertices; FULL uses 9,246
and its existing additional gloss pass. A preallocated 184,920-byte vertex
buffer per deck and one shared 1,486,848-byte source material support this path.
Software/no-atlas fallback retains legacy rendering.

The shared Full gloss is now sampled from 128 startup-cached normal phases
with interpolation, rather than a first-order low-contrast perturbation.
The 3,072-vertex pass remains unchanged. One broad counter-rotating slope bends the stationary
specular fan; alpha is bounded at 48/255 and both outer bands receive no gloss.
Normalized points and phase samples total 80,145 bytes, replacing the earlier
11,700-byte coefficient table. Playback performs no asset work or trigonometric
lighting evaluation. RISOGRAPH/ORBITAL's colored reference materials retain
their normal-response path with its angle reversed to give the same counter-rotation.

## Optional physical visual-review build

The eighteen-scheme candidate is unapproved. Normal builds retain the preceding
appearance. To build the exact candidate for an owner-requested physical review,
first prepare its source-derived pixels in a workstation/native builder (Python
3.11, SDL2, a C compiler, binutils/xz and python3-venv; install dependencies only
in that builder):

```sh
python3 demos/appearance-redesign/build.py
build/appearance-prototype/review-venv/bin/python tools/prepare-visual-review.py --output build/visual-review-art
bash build.sh --visual-review-assets build/visual-review-art
```

The first command creates a dedicated virtual environment and pins NumPy 2.2.6,
Pillow 11.3.0 and the checksummed Liberation font input. Native Debian 12 ARM64
builds remain the primary runtime workflow. Prepared pixel caches may be reused
from that preparation step on another builder: copy the `visual-review-art`
directory and pass its location explicitly. The native build verifies every
prepared file and the source-generator/artwork hashes against the selected source;
it compiles both the unchanged audio engine and the review renderer from source
and runs all normal gates plus the 432 native candidate cases. No compiled runtime
input is substituted. Caches, downloads, compiler outputs and runtime bundles
are excluded from source exports.

The optional package contains a `review-art/ENABLED` marker, a separately
source-built renderer library and complete precomputed control/material caches.
It does not add a saved preference or change saved scheme identities. Surface
and control preparation completes before audio starts; button hit rectangles
use the same registered candidate bounds as drawing. Settings previews use the
same candidate. Default builds without these inputs retain the original renderer
and hit regions. `CUTGLASS_VISUAL_REVIEW=0` explicitly disables the optional path.

Install using the usual verified installer and preserve the preceding immutable
release. For rollback, close the application, atomically restore `current` to
that preceding release and reopen through the launcher. Keep the existing app
ID, data directory and launcher entry. No OS filesystem needs to become writable.
Permission to preview/install this candidate is not visual or physical acceptance.

## Approved retained-pressing lighting

`app/theme_art/approved-pressings` contains the exact second study's separated
PNG albedo/light pairs for all 36 deck identities and their own black variants.
The ordinary standard-library artwork builder checks dimensions and converts
those source pixels to bounded startup caches; Pillow/NumPy are needed only
for deliberate editorial regeneration using the preserved study/freeze scripts.
Source/pixel provenance records the approved capture/separation direction.

`app/pressing_light.h` prepares 1,092,072 bytes of fixed light/geometry arrays.
The Python startup packs 72 guarded 352px albedos, two illustrated platter tiles
and the original generated 2048px metal platter into one shared 4096px RGBA atlas
(67,108,864 bytes). The hidden old 12-inch record is replaced with the proper mat.
All three record sizes share it. Native geometry remaps UVs in the existing
surface batch; PERFORMANCE/FULL submit 3,486/9,246 vertices per deck. Filtering
switches only when changing between pixel and nonpixel schemes. No texture
creation, map loading, decomposition or image-generation work occurs in playback.
The original procedural renderer/optional rejected review remain historical
compatibility paths, not the normal approved pressing path.

Run `tests/pressing_light.c` for 432 native combinations and the full standard
suite with `CUTGLASS_THEME_ART_PATH` pointing at prepared caches. Exact source
pixel digests, achromatic black pairs, atlas gutters and platter separation
are checked by `tests/test_pressing_light.py`. The production atlas can be viewed
without audio using `demos/vinyl-lighting-v2/viewer.py --production --gallery`.

Measured tracked startup texture payloads with the same chassis/labels/caps and
all three size caches: preceding surface path 196,379,648 bytes; integrated path
139,035,648 bytes (54.69 MiB less). This excludes fonts/driver/framebuffer overhead
and does not establish physical-device peak memory. See VALIDATION.md for the
finite physical rendering-cost comparison and remaining owner acceptance.

## Option 3 physical curvature review package

`bash build.sh --curvature-review` explicitly includes the exact owner-requested
all-theme option 3 native pipeline. It compiles the corresponding demo source,
checks 2,160 native combinations, packages its immutable profile JSON and a
`curvature-review/ENABLED` marker, and runs all normal source-build gates.
`app/curvature_review.py` prepares its maps before audio starts and substitutes
only the existing single-batch record surface function. No preference or saved
scheme identity enables this review. Normal builds retain the preceding path.
The audio/core library is compiled unchanged; the optional renderer is separate.
Source studies, generated-art provenance and rejected/reference designs remain
separate from instrument appearance acceptance. See ROADMAP.md and VALIDATION.md.
