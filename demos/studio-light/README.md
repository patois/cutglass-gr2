# Studio light comparison

From the repository root, use the [manual build environment](../../docs/manual/AUTHORING.md)
with SDL2, a C compiler and Pillow. Run the following command and open
`dist/studio-light/compare.html` in a browser.

```sh
python3 demos/studio-light/render.py
```

Add `--gallery` to also render both decks in all schemes. Open
`dist/studio-light/gallery.html` beside its PNG files.

**Both decks** and **Close-up** use Cutglass's software renderer at the
same instant. Drag the divider or use the slider's arrow keys.
**Watch it spin** uses the SILVER texture layers on a browser canvas.
Stop the record to isolate the slow light drift. Freeze the light to see
how the paper moves beneath it. Drag the angle slider to inspect a fixed
position. The two close-ups show the full range. Default timing matches
the app at 33⅓ RPM. The 10× switch speeds up only the preview light.
Browser frame timing has no bearing on the physical display.

The studio 512 × 512 reflection combines a cool directional highlight,
a weaker return, a warm fill and concentric changes in groove contrast.
The bands suggest track spacing and do not locate actual audio tracks.
The preview compares the previous and studio finishes. Performance decks
use the studio light in every scheme. The screensaver keeps its original
reflection. Neither finish changes audio processing.
