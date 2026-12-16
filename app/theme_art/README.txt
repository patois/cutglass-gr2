Original Cutglass theme artwork (MIT; see ../../LICENSES/MIT.txt).

reference/ contains the seven approved concept images and the 8BIT source board. The builder extracts each
case, label, pressing and moving pitch cap using per-deck coordinates in
app/theme_layouts.py. Each case/component retains its source proportions.
Display calibration and inverse record/touch transforms are preserved.

decks/ contains twelve independent background paintings used only where source
controls/platters or a reference UI panel conceal the underlying case artwork.
Occluded button edges are reconstructed from that deck's own matching control.
ORBITAL has no baked UI panel and is not reconstructed there.

controls/ contains the approved normal cap sources and the image-created
pressed-faces-v1.png board. The builder derives restrained bounded relief from
that board and applies it to each deck's own cap material, preserving its
original letters, border and alpha exactly. It also prepares a steel relief
field for the retained ten housings; their pressed caps are packed into the
unused texture center and join the same chassis batch. No per-frame artwork
preparation, extra GPU textures or extra draw passes are added.

Normal and pressed caps are packed inside the unused central hole of each
1024x600 chassis texture. Two control quads join its existing geometry batch,
using the same texture/filter/positions for both states. This avoids separate
sampling paths, additional GPU textures and additional playback draw calls.

The standard-library PNG decoder checks CRC/dimensions. A source-built C
helper crops/resamples and prepares transparency and control states. Prepared
pixel, source and generator hashes are recorded. Rebuilding needs no external
image library, network service or model. The PNGs are corresponding source
artwork; no personal recordings or third-party logos occur.

Sixteen chassis textures, labels, pitch caps and material atlases, eight fixed
lighting maps and the shared cue-sticker atlas use 69,244,928 GPU bytes (about
66.0 MiB), shared across record sizes. This includes the approved SUGAR pair and the separate 8BIT pair;
the original six illustrated themes retain their artwork and material paths. All asset
preparation precedes audio startup. Audio history/file-cache budgets and the
retained ten themes' deck materials remain intact.

SUGAR uses its exact approved source board for both independent crops. It has
no obscuring overlay; its source crop also supplies the control underlay.
Original PITCH typography is retained; colored source scale numerals are removed
before dynamic range ticks are drawn. Its own separated lighting maps share
the fixed 496-pixel stride in a third 248-pixel row. Older four-map native APIs
remain supported. Audio history/cache allowances are unchanged.

8BIT uses its own original console pixel-art board and independent measured
crops with nearest-neighbor sampling, like ARCADE. It has no obscuring overlay;
the source crops supply their own control underlays. Preserve PITCH source
lettering and replace its source numeral column with dynamic range ticks. Its
pressed-cap lighting is derived from the image-created pixel-control field,
while retaining its own normal pixels, colors, print and alpha footprint.

SUGAR uses the right-hand reference housing and spindle relationship on both
decks, with shared cap dimensions, rim clearance, pitch rail/thumb geometry and
label diameter. `sugar-case-underlay-v2.png` is an image-created clean case plate
with baked records/rims and old caps removed. Native records render above it;
record materials, lighting and label art are extracted independently from their
original source coordinates. The left pitch/control-column print reuses the
right column in world space. Decorative artwork remains distinct. Original cap
and state artwork is reused on both decks; the held redesign is postponed.
See `tools/sugar_layout_build.py` and the SUGAR prompt record.
