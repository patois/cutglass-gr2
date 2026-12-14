Original Cutglass theme artwork (MIT; see ../../LICENSES/MIT.txt).

reference/ contains the six approved concept images. The builder extracts each
case, label, pressing and moving pitch cap using per-deck coordinates in
app/theme_layouts.py. Each case/component retains its source proportions.
Display calibration and inverse record/touch transforms are preserved.

decks/ contains twelve independent background paintings used only where source
controls/platters or a reference UI panel conceal the underlying case artwork.
Occluded button edges are reconstructed from that deck's own matching control.
ORBITAL has no baked UI panel and is not reconstructed there.

controls/ contains corrected FWD/REV artwork retaining the original DUB,
BAUHAUS and RISOGRAPH finishes. The other three themes use their reference
buttons directly. Pressed faces reuse the same cached pixels without moving the lettering;
the type is never regenerated, rescaled or reweighted. The outer border and
alpha footprint are unchanged. Only the shallow inner shadow/depth changes.

Normal and pressed caps are packed inside the unused central hole of each
1024x600 chassis texture. Two control quads join its existing geometry batch,
using the same texture/filter/positions for both states. This avoids separate
sampling paths, additional GPU textures and additional playback draw calls.

The standard-library PNG decoder checks CRC/dimensions. A source-built C
helper crops/resamples and prepares transparency and control states. Prepared
pixel, source and generator hashes are recorded. Rebuilding needs no external
image library, network service or model. The PNGs are corresponding source
artwork; no personal recordings or third-party logos occur.

Twelve chassis textures use 29,491,200 GPU bytes; twelve 216x216 labels use
2,239,488; twelve 128x64 pitch caps use 393,216. Twelve 1056x352 material atlases
add 17,842,176 bytes (native platter, reference pressing and black override).
Total: 49,966,080 bytes (about 47.7 MiB), shared across record sizes. All asset
preparation precedes audio startup. Audio history/file-cache budgets and the
retained ten themes' deck materials remain intact.
