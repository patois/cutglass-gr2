# Original cue sticker source

`cue-stickers-v1.png` is original artwork created with the built-in imagegen
tool using the imagegen skill with explicit high-effort requirements. It is
licensed under this project's MIT artwork license (../../LICENSES/MIT.txt).

Prompt: create five isolated, perfectly top-down markers on real transparency,
in equal columns: a very fine ivory index strip with a ruby tip; a rounded bold
strip with an inset graphite line; an upward arrow with a ruby head mark; a
circular ivory sticker with a thin double contour and ruby center; and torn
cream washi tape with a printed graphite index and ruby notch. Use precision
audiophile design, subtle paper texture, crisp silhouettes and dual light/dark
contrast. No background, lettering, borrowed logo, perspective or external
drop shadow. Inspect their appearance at actual record scale.

`tools/marker_art_build.py` extracts measured silhouettes and reproducibly
resamples them into a 640x256 transparent atlas with premultiplied filtering
and two-pixel gutters. Per-style world proportions restore the aspect ratio.
The runtime uploads 655,360 bytes once and reuses a 48-vertex buffer for up to
eight markers in one draw batch. Performance and Settings use the same artwork
and record-space transforms. Renderers without geometry support retain the
legacy compatibility path. No image service or extra library is needed to
rebuild from these source assets.
