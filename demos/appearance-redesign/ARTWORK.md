# Original full-face artwork

Created with the built-in **imagegen** tool, using the imagegen skill, on
2026-12-16. High effort requested in each prompt. These are source inputs for
complete colored control assemblies, not accepted runtime screenshots. Reference
studies remain unchanged. No proprietary font binaries are included. Generated
lettering is repaired/replaced offline with deterministic Liberation/bitmap ink.

## `art/study-materials-v1.png`

Reference images: `../theme-concepts/held-controls-v2.png` and
`../theme-concepts/held-controls-originals-v2.png`.

Prompt:

> Use case: ui-mockup. Production sprite artwork, high effort, utmost material fidelity.
> Create ONE precisely registered control-face atlas on a solid neutral middle gray background. This is new complete artwork to reproduce the provided approved studies faithfully in a real rendered turntable UI. Not a new design concept.
> Layout: 4 rows, 2 columns on a 1536 by 1024 board. Each cell has one complete wide horizontal rectangular switch assembly, face aspect ratio 2.2:1, including its restrained shallow mounting recess and narrow cast shadow. Same outer bounds and face placement in both columns, no perspective; perfectly orthographic top view. Left column released, right column held. Each assembly floats centrally in its cell with generous gray space. No record, chassis, platter, illustrations or sheet borders.
> Row 1: SUGAR pink glazed ceramic with burgundy serif FWD lettering; match reference row exactly, organic polished pink bevel, held state seated in shallow recess, less raised lower bevel, restrained upper/left occlusion. Absolutely keep lettering as F W D, never FAD.
> Row 2: RISOGRAPH ivory paper/printed composite, fine fibers, dark sans-serif FWD and small x1.0 underneath, like reference. Held state a convincing seated paper switch.
> Row 3: ORBITAL champagne/silver fine brushed metal, dark sans-serif FWD and small x1.0 underneath, fine highlights, precise shallow recess.
> Row 4: original SILVER satin-silver horizontally brushed cap, dark FWD and small HOLD underneath, exactly like original-schemes study. This is more neutral satin silver than ORBITAL champagne.
> Faces are the SAME material, proportions and typography between released and held. Only mechanical depth cues change. Held faces remain legible and do not become dark flat rectangles. Shadows narrow, no thick black frames, no glow, no swelling or label movement. Reproduce silhouette, bevels, finish and depth from studies with meticulous craft. Text is centered and stable. No headings, row names or annotations. The complete faces and recesses themselves are the deliverable.

The returned sheet includes surrounding reference context despite the requested
sprite-only background. Only explicitly registered face/recess rectangles are
consumed; none of those illustrated records is used as moving vinyl albedo.

## `art/additional-materials-v1.png`

Reference images: the first new source sheet, the preserved four-material study,
`../../app/theme_art/reference/arcade.png` and
`../../app/theme_art/reference/bauhaus.png`.

Prompt:

> Use case ui-mockup. High-effort production matched button sprites, precisely crafted complete faces and mounting recesses. Output a 1536 by 1536 atlas, eight rows and two columns, on solid middle gray. Each cell only ONE horizontal button assembly centered on gray, aspect ratio 2.2:1, orthographic top view, no surrounding chassis or records or illustrations. Column left released, column right held. Both columns exactly the same footprint and text placement.
> Match the shallow mechanical seating shown in first two references: held upper/left inner-edge occlusion and reduced raised lower bevel, material-specific glints. No dark flat overlays or thick black frames.
> Rows:
> 1 NOIR graphite satin brushed metal, cream uppercase FWD lettering, small HOLD.
> 2 DUB warm pale ivory resin with restrained brass-warm bevel, dark FWD, small HOLD.
> 3 BAUHAUS vermilion red solid molded cap, white FWD, small HOLD; rounded rectangular corners as source.
> 4 BAUHAUS cobalt blue solid molded cap, white REV, small HOLD; matches row3.
> 5 INDUSTRIAL graphite textured painted metal with narrow warm ivory printed FWD, small HOLD.
> 6 ARCADE deck1 mint-green crisp pixel-art stepped cap, deep charcoal FWD, no sublegend. Faithful source language.
> 7 ARCADE deck2 salmon-orange crisp pixel-art stepped cap, deep charcoal FWD, no sublegend. Same shape as row6.
> 8 8BIT wine-red crisp pixel-art stepped cap, warm cream pixel FWD, no sublegend. Match approved held-controls study's ruby red silhouette and engraved stepped highlights.
> No row names or headings. Exact text F W D not FAD. Released and held stay the SAME material, color, size, shape and label alignment; only mechanical depth changes. Render complete convincing surfaces and narrow recesses with no glow, no swelling, no giant black frame. Pixel rows have strict discrete hard-edged pixel contours, no rounded antialiasing. Keep all faces readable. Every row receives equal craft and full material texture. NO extra ornament, new legends, chassis, platter, record, illustrations or panels.

Preparation crops the actual returned 1254×1254 sheet using recorded coordinates.
The 8BIT blue identity applies a fixed blue-resin chromatic transform to the complete
ruby assembly while protecting cream print; it does not apply a held-state mask.

`prepare.py` records source SHA-256 values in generated provenance. It never
uses either rejected runtime held-cap implementation as its appearance source.

Preparation retains existing DUB `K.U.`, BAUHAUS `KILL` and INDUSTRIAL `x2`
sublegends (including its existing amber insert) instead of introducing the
generated generic HOLD legend on those materials. The original schemes retain
the study’s HOLD and RISOGRAPH/ORBITAL retain x1.0.
