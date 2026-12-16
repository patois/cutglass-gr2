# Archived · rejected RISOGRAPH ray-tracing study

**Rejected and paused by the owner on 2026-12-16.** The bake and viewer were
stopped; the physical GR-2 build was left unchanged. Stronger motion frames
finished, but gentle/flat sequences and full browser validation are incomplete.
Do not resume rendering or integrate this study without a new owner request.
The instructions below preserve the experimental method, not an accepted design.

This was an isolated study requested after the owner could not see
an improvement in the preceding normal-field previews. It uses actual Mitsuba
3.9.1 path tracing in its native CPU `scalar_rgb` variant. It is not image
creation, a 2D highlight warp or a renderer installed on the instrument.

The mesh is a 150.8 mm radius record top at 2 mm above a supporting platter.
A smooth, supported inner 82 mm stays flat. Distinct blue/red angular profiles
raise an outer sector with a smaller secondary component. A C2 radial transition
and actual displaced vertices produce the shading normals. The 144 × 512-cell
polar mesh has 147,456 triangles per record. Polar UVs align an anisotropic
nonmetallic dielectric material with concentric grooves; original glare-free
RISOGRAPH albedo supplies the moving fine texture. No frozen illumination map
or extra glare layer is used in the ray-traced material. This is an artistic
PVC material calibration, not measured reflectance or an elastic/stylus model.

One stationary 600 × 160 mm area emitter is centred at (-220, -1800, 2200) mm.
The cameras/pressings use world spindle positions (-250, 0) and (250, 0) mm.
The same emitter transform/radiance is used for both deck cameras. Ray-traced
flat, 1 mm / 0.5 mm and 2 mm / 1 mm variants differ only in geometric lift.
Materials, exposure and light do not change between them. The 2 mm study is an
explicitly requested exaggeration above the preceding mild-lift ceiling; the
manufacturing-tolerance reference in ../vinyl-lighting-v4/RESEARCH.md is not
proof that it is typical or playable on every cartridge.

`path` integration traces surface/light intersections, visibility and reflection
with a four-interaction depth limit and MIS. It includes a real supporting
platter and no environment/second emitter. The record is modelled as a top
height surface, not a fully elastic solid or a complete ray-traced instrument.
Each disc is sampled at 384 × 384 pixels and 96 samples/pixel, covering more
pixels than its native registered footprint. All variants use the same fixed
seed and channel-wise Reinhard exposure mapping followed by sRGB conversion.
There is no temporal denoising, frame interpolation or video chroma subsampling.

The finished preview is deliberately hybrid: ray-traced vinyl replaces the
entire visible annulus in an actual 1024 × 600 native frame. Existing labels,
controls, strobe/rim and chassis are copied exactly, not resampled or relit.
Camera registration is taken from the actual native geometry. The label edge
has a 1.25 mm preservation margin; no additive highlight is composited over
old vinyl. Both deck identities remain visible. The native reference is a
qualitative comparison, not a physical photometric match to the path tracer.

## Reproduction

Use a separate asset-preparation environment; these packages are not application
or GR-2 runtime dependencies. The pinned NumPy/Pillow versions match the prepared
source review environment. Mitsuba/Dr.Jit are downloaded by the user from PyPI;
no engine binaries are redistributed in the source export.

```sh
python3 -m venv build/raytrace-venv
build/raytrace-venv/bin/python -m pip install -r demos/vinyl-raytrace/requirements.txt
```

Prepare/start the native comparison backend as documented in
[the preceding study](../vinyl-lighting-v4/README.md), listening locally on 8776.
It supplies actual RISOGRAPH reference frames with preserved labels, calibrated
geometry and the current original material. Then:

```sh
build/raytrace-venv/bin/python demos/vinyl-raytrace/check.py
build/raytrace-venv/bin/python demos/vinyl-raytrace/sequence.py
build/raytrace-venv/bin/python demos/vinyl-raytrace/serve.py
```

Open <http://127.0.0.1:8778>. The server only reads stored frames; it never runs
a ray tracer or contacts an instrument. While baking it displays genuine
completed stills and progress, enabling synchronized motion only when both
selected sequences have all 108 frames. First-bake order makes the stronger
comparison available before the gentle and entirely flat controls. The completed
sequence has 108 angles per 1.8 s revolution (33⅓ RPM / 60 source frames/s).
Reverse and scratch select the exact corresponding stored angle. Quarter-speed
inspection slows these same frames, while stationary mode selects a precise
stored angle. One selected comparison pair of decoded bitmaps is retained,
up to 530,841,600 bytes plus browser overhead; replaced bitmaps are closed.
These are host preview resources, not an instrument memory budget.

Generated PNGs, manifests and results are in ignored `build/vinyl-raytrace`.
The bake resumes existing completed frames. Delete that generated directory
before changing geometry/material/sampling settings; mixed bakes are invalid.
`check.py` verifies one fixed emitter, actual camera ray signs/scale, unchanged
record radius, bounded lift, supported label region, unit geometry normals,
signed-angle geometry and identical stopped renders, plus exact preservation
of native label/assembly pixels. Full browser/animation checks were not completed before cancellation.
None establishes hardware timing, physical scratching or stylus playability.

## Method references

- [Mitsuba installation and native variants](https://mitsuba.readthedocs.io/en/stable/)
- [Procedural mesh construction](https://mitsuba.readthedocs.io/en/stable/src/how_to_guides/mesh_io_and_manipulation.html)
- [Principled dielectric/anisotropic material](https://mitsuba.readthedocs.io/en/stable/src/generated/plugins_bsdfs.html)
- [Microfacet reflection and anisotropic roughness](https://www.pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory)
