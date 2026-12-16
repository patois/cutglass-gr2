# Retained pressing character under one scene lamp

Second lighting direction, following owner rejection of the uniform/CD-like
pressing. **Owner-approved direction, now integrated into the normal source renderer.**
The earlier uniform/CD-like lighting candidate remains rejected. Device validation
and owner acceptance of the integrated build are recorded separately in VALIDATION.md.

This study captures the actual preceding PERFORMANCE renderer for every scheme
and both decks, with labels, markers and chassis excluded. It preserves those
actual groove/grain/color/finish differences; it generates no substitute groove
recipe. All original theme assets remain untouched. Captures/generated maps and
review frames stay under ignored `build/vinyl-lighting-v2/` storage.

Builder/workstation sequence (Python 3.11, pinned dependencies from the first
review's setup, SDL2 and a C compiler):

```sh
python3 demos/appearance-redesign/build.py
CUTGLASS_THEME_ART_PATH=build/appearance-prototype/theme-art build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v2/capture.py
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v2/prepare.py
cc -std=c11 -O2 -Wall -Wextra -Werror -shared -fPIC demos/vinyl-lighting-v2/lighting.c -o build/appearance-prototype/style-lighting.dylib -lm
cc -std=c11 -O2 -Wall -Wextra -Werror demos/vinyl-lighting-v2/check.c -o build/appearance-prototype/style-check -lm
build/appearance-prototype/style-check
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v2/viewer.py --gallery
build/appearance-prototype/review-venv/bin/python demos/vinyl-lighting-v2/viewer.py --port 8773
```

Open <http://127.0.0.1:8773>. It reuses the first review's controls/approved cap
art, with the second material/light pipeline. If a separate approved theme cache
exists it is used; otherwise use the first review's newly generated theme cache.
Both qualities receive the same material, illumination, angle, exposure and camera.
The gallery covers all 18 schemes and both identities, including black, sizes,
single/combined views, held states and explicit illustrative monitor guides.

Separation uses a bounded low-pass field per color channel, with the retained
high-frequency material divided out. Broad directional glare is removed in
all channels, so colored wedges do not rotate below another light. The original
stationary source pose reconstructs to a low mean color error; metadata retains
that measurement. Pixel material uses nearest sampling and stepped contours.
Black is separated from its own preceding pressing and made achromatic.

One fixed scene emitter at (-220,-1800,2200), with spindle positions at
(-250,0) and (250,0), gives different incident angles for the deck pair. The
strongest broad source lobe of each captured finish is registered to that shared
emitter direction; the rest of each material's own response shape is preserved.
This is an art-directed response field under a common light, not a measured BRDF.
There is no periodic normal/wobble model, additive sheen or wall-clock animation.
Only material UVs follow the actual signed record angle. FULL samples the same
field more finely; PERFORMANCE is a complete rendering of the same material.

The native candidate uses 1,092,072 bytes of prepared light/geometry arrays,
3,486 / 9,246 PERFORMANCE/FULL vertices and one surface batch per deck. Expensive
capture/separation/map sampling occurs outside playback. In 432 native
scheme/deck/size/black/quality cases, fixed light colors remain identical while
material coordinates rotate forward/reverse, stopped frames repeat and angular
wrap is continuous. Browser checks cover every scheme and held state, all motion
modes, representative size/layout variants and responsive aspect preservation.
They do not establish instrument performance, latency, touch or audio quality.

Source pose reconstruction mean error is under 3.2/255 per color channel in the
sampled annulus (largest errors in pixel ARCADE), before deliberate light
reorientation. This is a material-preparation check, not an accepted appearance
score. The current isolated preview retains 352-pixel material tiles, matching
the illustrated cache; production integration must retain the original
high-resolution platter/spindle/strobe sampling. A shared bounded atlas can
retain a full-resolution common platter and the separated materials without
copying the platter for every pressing. Measure final payloads/draw cost and
repeat physical checks if this direction is approved for integration.

The production path freezes the approved source pairs under
`app/theme_art/approved-pressings`. The same native implementation is shared by
this study and `app/pressing_light.h`; the application uses its production atlas
UV wrapper. Use `--production --gallery` to inspect that exact atlas/native path,
including the retained full-resolution metal platter. See BUILDING.md for source
preparation, bounded atlas storage and ordinary clean native builds.
