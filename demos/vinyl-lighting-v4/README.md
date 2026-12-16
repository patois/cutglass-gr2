# Option 3: researched lift across all 18 schemes and both decks

An isolated extension of option 3, not a fourth owner comparison option. Options
1 and 2 retain their established identities. The GR-2 remains on option 1;
this browser study is not installed or accepted.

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
The production renderer and installed builds are unchanged.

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
