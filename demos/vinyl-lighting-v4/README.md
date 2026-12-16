# Option 3: researched lift across all 18 schemes and both decks

An isolated extension of option 3, not a fourth owner comparison option. Options
1 and 2 retain their established identities. The initial browser-only restriction was superseded by the owner-requested
physical option 3 review. See ROADMAP.md for the current installed identity;
appearance acceptance remains pending.

[Research and measurement limits](RESEARCH.md) explain the choice of a 1 mm
maximum mild lift rather than a 2 mm manufacturing allowance. No trustworthy
population distribution of common lift was found. The explicit distribution in
[profiles.json](profiles.json) contains 36 pressing identities and seven lift
levels, including flat records. Each nonflat profile has its own harmonic
balance, principal direction, secondary/third components and radial progression.
Changing only colors or phase is not the basis for distinct records.

The same physically scaled surface model as the revised RISOGRAPH study is
retained: millimetre heights, a flat seated inner 50 mm, a smooth monotonic
radial transition, nonnegative lift, shape-derived normals, and normalized
GGX/Smith response under the one fixed emitter. Actual albedo, flat illumination,
labels, chassis, released/held controls, material sampling and pixel contours
remain the original per-scheme sources. Black and themed variants use the same
physical shape with their own separate material/light fields. An assigned flat
profile returns option 2 exactly. The field has no elapsed-time input.

`profiles.py` prepares the source JSON/C parameter table. Native startup prepares
bounded per-identity/per-size height and normal maps before any frame is drawn.
The array payload is 84,934,944 bytes (81.0003 MiB), versus the earlier RISOGRAPH
study's 4,718,608 bytes. This is a real preview memory increase; it is not an
accepted instrument budget. Physical instrument FPS, driver/peak memory,
latency, audio, touch and stylus playability have not been tested or inferred.
This paragraph describes the original isolated study; the later optional
device package is described below.

Reproduce using the existing pinned review environment/theme caches, C compiler,
SDL2 and FFmpeg documented in the preceding studies:

```sh
python3 demos/vinyl-lighting-v4/profiles.py
cc -std=c11 -O2 -Wall -Wextra -Werror -shared -fPIC demos/vinyl-lighting-v4/lighting.c -o build/appearance-prototype/option4-lighting.dylib -lm
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v4/check.py
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v4/render.py --clips
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v4/render.py --port 8776
build/appearance-prototype/check-venv/bin/python demos/vinyl-lighting-v4/browser_check.py
```

Open <http://127.0.0.1:8776>. Scheme selection and the 18 paired gallery cards
show the assigned two lift values. Compare options 1/2/3, both qualities,
forward/reverse/scratch/stop, either deck/both, or an entirely flat reference.
Stationary requests use actual native frames. All 324 encoded clips use the same
54 angles per 1.8-second revolution at 30 frames/s (33⅓ RPM), or the same reversed
and scratch sequences. This encoded rate is for smooth viewing, not instrument
FPS evidence. Cropped deck views are labelled enlarged.

Native checks exercise 2,160 actual-map scheme/deck/size/black/quality/angle cases,
with exact geometry/UV/alpha and flat-reference comparisons, stopped stability,
wrap and reverse return-to-angle checks. Height/slope/45-RPM vertical-acceleration
sampling covers all 36 shapes and sizes. Largest observed height is 0.999984 mm,
slope 1.756275°, and vertical acceleration 14.839865 mm/s². These bounds are
geometric plausibility checks, not cartridge tracking certification.

Generated libraries/videos/images/results remain under ignored build storage.
Native library/function names use a revision number internally; the owner-facing
comparison remains **option 3**. Next step is owner review of this all-theme
proposal before any production integration or hardware budget acceptance.


## Lossless review and optional physical package

The default browser motion path now uses lossless native PNG images, predecoded
as ImageBitmaps, and two native-size canvases on a single 108-angle timeline.
It does not use H.264, chroma subsampling or compressed 30-frame/s video. Loading
shows progress and only begins motion once the complete matched sequence is
ready. At most one comparison pair of 108 frames is retained (up to 530,841,600
bytes of decoded RGBA pixels, plus browser overhead); switching inputs explicitly
closes replaced bitmaps. These are workstation preview resources, not allocations
inside the instrument. Stopped inspection remains a direct native PNG. Native
scene width shows original pixels; fitted/cropped browser presentation is labelled.
Pixel schemes retain pixelated presentation and native nearest sampling.

`lossless_check.py` verifies that the entire displayed native canvas has exactly
the SHA-256 of the corresponding native PNG and checks label/source agreement.
Matched label interiors for SILVER, CLUB, CLASSIC, PAPER and NOIR are identical
between options 1/3. The lower-rate/subsampled video path was a preview regression;
its generated clips remain historical artifacts and are no longer the default
motion display. This supersedes the earlier encoded-clip viewing description.

The owner subsequently requested this exact option 3 on the GR-2. Build with
`bash build.sh --curvature-review` in the documented native builder to explicitly
package the source-matched optional renderer and profiles; this does not change
normal builds or preferences. The optional module prepares before audio starts
and swaps only the existing record surface function. See ROADMAP.md/VALIDATION.md
for the actual installed review identity, checks, costs and owner feedback.

The new [image-created material study](art/ARTWORK.md) is illustrative visual
guidance from actual vinyl references, not this runtime's rendered result or a
baked reflection texture. Its prompt/provenance and source PNG are preserved.

## Revised reflection-contour study

`anisotropic-study.c` / `groove_viewer.py` / `groove-study.html` are a separate,
unaccepted extension of option 3, not another owner comparison identity. The
left scene is the preceding installed option 3 response; the right uses localized
edge lift and rotates the actual light/view half vector into the curved tangent
plane. It redirects the retained empirical groove-reflection field rather than
adding glare or applying a brightness-only GGX ratio. It is an artistic material
response calibrated to the retained sources, not a measured PVC BRDF. The same
stationary emitter and per-deck positions remain. No normal gain is used.

The assigned peaks stay unchanged, but most of each record can now be seated
while one gently raised edge sector and a smaller secondary component have
distinct directions and balances. Height and normals are from that same smooth
surface, with the inner 50 mm flat. Sampled maximum height is 0.9999994 mm,
maximum slope 1.756296°, and RISOGRAPH's sampled 45-RPM vertical accelerations
are 18.96373 / 10.86230 mm/s². These bounds do not certify stylus tracking.

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror -shared -fPIC demos/vinyl-lighting-v4/anisotropic-study.c -o build/appearance-prototype/groove-lighting.dylib -lm
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v4/check.py --groove-study
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v4/groove_viewer.py
build/appearance-prototype/check-venv/bin/python demos/vinyl-lighting-v4/groove_browser_check.py
```

Open <http://127.0.0.1:8777>. Both cameras use the same angle and exposure.
Choose new PERFORMANCE / new FULL to compare the revised response at the same
angle. Forward/reverse/scratch/stop, all 18 schemes, both decks, all three record
sizes and black vinyl are available. Motion is lossless 108-frame native playback;
the complete displayed canvas is checked against its PNG. The revised code is
not included by `--curvature-review` and has not been installed on the GR-2.
Its normal maps reuse the same bounded 84,934,944-byte storage; extra source
profile normalizers use 288 bytes. No performance claim follows from this viewer.
