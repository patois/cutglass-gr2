# Rebuild and maintain the manual

The editable manual is MANUAL.md. CONTROLS.md is the complete reference and is
included directly as a PDF appendix. PROFILE.md supplies the baseline rationale;
profiles/starting-point.json is its precise patch. Source-rendered screenshots
and their source/pixel SHA-256 records are in assets/. They contain synthetic
settings, example filenames and simulated monitor values. Full screens and
close-ups come from the same 1024 × 600 SDL output. Each region is recorded
as x, y, width and height in pixels. No instrument capture is involved.

Use a dedicated authoring environment with Python 3.11 or later, SDL2 and a C compiler for
recapturing screens. Install authoring dependencies there, never on the GR-2:

```sh
python3 -m venv build/manual-venv
build/manual-venv/bin/pip install -r docs/manual/requirements.txt
build/manual-venv/bin/python tools/manual-screens.py
build/manual-venv/bin/python tools/build-manual.py
```

The capture script builds a temporary graphics library and prepares the
project artwork from source. It never opens audio devices. For repeated
captures, CUTGLASS_THEME_ART_PATH and CUTGLASS_SAVER_ART_PATH may point to
matching outputs from prepare-theme-art.py and prepare-saver-art.py.
Building the PDF from committed screenshots needs only the Python packages.

Outputs are dist/manual/cutglass-gr2-manual.pdf, manual-build.json, per-page
PNG renders, contact sheets and extracted text. The PDF has searchable embedded
text, contents, outline bookmarks and page numbers. Its generation is
deterministic for identical sources, authoring dependencies and app revision.
The build record includes input/source hashes, authoring versions and checks;
it distinguishes automated checks from visual review and physical acceptance.

Review every contact-sheet page, then inspect screenshot/table/dense pages at
readable scale. Check contents numbers, text, bookmarks, headers/footers,
proportions and annotations for clipping/overlap. The renderer automatically
checks text bounds, searchable content, bookmark headings and contents links.
It also checks each screenshot’s dimensions, embedded pixels and caption page.
The contents lists tasks and main reference topics. Additional reference
subsections remain available through the PDF outline. Automated review does not replace visual
review. Record the actual reviewed PDF hash and page count in VALIDATION.md.
Keep generated PDFs/renders out of source commits; recipients regenerate them.

Whenever labels, defaults, routes, controls, dialogs or workflows change, review
MANUAL.md, PROFILE.md and CONTROLS.md in the same task. Re-capture affected
screens, regenerate the PDF and inspect affected pages. Record the matching
application revision; keep physical walkthrough and sound/feel acceptance open
until they actually occur. Development/build instructions stay in BUILDING.md.

The reusable workflow lives in skills/user-manual/ and is installable by copying
that directory to the user's Codex skills directory. Its template and style/PDF
references intentionally contain no Cutglass-specific mappings. The PDF builder
is self-contained rather than requiring an unavailable PDF skill/plugin.
