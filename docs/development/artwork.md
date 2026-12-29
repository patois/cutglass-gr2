# Scheme and artwork requirements

Use [the current build pipeline](../../BUILDING.md#shared-techno-surface-and-startup)
and [art sources](../../demos/README.md). Preserve the historical comparison
tag `gr2-retained-2026-12-16`. Ray tracing and curvature studies remain paused.
Do not restart or deploy them without a new owner request.

## Current material

- SCHEME applies to both decks independently of Camera Link. Preserve saved keys.
  SILVER defaults for new or invalid preferences. Retain brushed Silver Reference
  metal, NOIR charcoal/steel blue/copper and the original PAPER finish.
- Share TECHNO’s spindle-centred groove structure in both quality modes.
  Tint only the neutral diffuse atlas with each deck’s original color. Use
  the exact dark atlas for black pressings and ALWAYS BLACK VINYL. Keep
  labels, chassis, controls, lamps, separate reflection, TECHNO paper/spindle
  pixels and original screensaver intact. Match Settings and marker previews.
- Use 50 mm paper radius capped at half the disc radius. Preserve source crops
  and label-relative marker placement. Keep the 2048 px mat/rim, mesh margins,
  native strobe styles, rotating dots and fixed red lamp illumination.
- Check every size, side, quality, supported rendering path and camera for
  complete circular coverage, no missing sectors or double reflections.
  Preserve pixel-art sampling. Share prepared textures before audio starts.
  Never restore per-theme atlas generation, retired lighting preparation or
  first-use asset loading. Compare physical pixels, frame tails and audio
  counters during analysis and settled playback.
- Match paired hardware dimensions and spacing. Keep the shared light metal
  pitch cap, recessed rail, readable ticks and aligned hit geometry. Preserve
  proportional pitch position on range changes and focus on other-deck touches.

## New theme quality standard

Whenever the owner requests a new theme, use the imagegen image-creation skill
with high effort for original artwork, composition, material detail and
refinement. Read and follow that skill, use its built-in image-generation tool,
inspect the results and refine them against the theme references. Use the
highest effort/quality setting exposed by that tool; if no explicit setting is
available, require high-quality, carefully detailed output in the prompt and
perform a thorough visual review. Code-only recoloring or procedural decoration
does not substitute for this artwork workflow.

Use RISOGRAPH and ORBITAL as the mandatory references for polish, completeness
and design effort. Inspect both
implementations and their rendered appearance before designing the new theme.
Use the same vinyl record foundation and quality: preserve calibrated record
geometry, grooves, track bands, rim/strobe detail, rotating labels, material
response and lighting/reflections, with coordinated theme-specific pressings.
Give the deck layout, chassis material/artwork, lamp, buttons, pitch control,
typography and both decks the same care and completeness as those references.
Carry the design through the interface, monitors, Settings and previews with
readable contrast and consistent detail. A palette swap or a few decorative
motifs alone do not satisfy a new-theme request. Review the complete result
against RISOGRAPH and ORBITAL, including both decks and supported visual-quality
modes, while preserving control geometry, touch alignment and performance.

## New scratch marker artwork

Whenever the owner requests new scratch markers, use the imagegen
image-creation skill with high effort for original marker artwork and
refinement, following the same tool/quality rules as new themes. Do not
substitute code-only shapes or recoloring for the image-creation workflow.
Develop and inspect the artwork on the actual themed records at representative
sizes, zoom levels and rotation angles. Check contrast and legibility on light,
dark and colored vinyl, including OUTER / INNER / LABEL placement, and preserve
record-space rotation, calibrated geometry and touch-through behavior. Prepare
bounded transparent assets before playback; do not generate or load artwork
per frame. Preserve existing marker styles unless replacement is requested.

## Theme dimensions and implementation reference

Every theme must account for the DJ deck's actual dimensions from the outset.
Use existing themes as the knowledge base for building a theme: inspect their
source artwork, per-deck crops, calibrated world bounds, record/spindle/rim
geometry, controls, lamp, pitch rail/cap, texture preparation and rendering.
Design each deck's source art at its native proportions (453:360 for a new
standard deck composition); preserve approved per-deck component proportions
and uniform scale when mapping source pixels into world coordinates. Fit case,
record, lamp and controls deliberately within those bounds. Never stretch
square artwork into a rectangular deck or distort/crop controls to make art fit.
Validate the complete housing and matching draw/hit geometry on both decks,
including record sizes and single/combined views.

The owner-approved SUGAR redesign (demos/theme-concepts/sugar-v2.png) is also a
reference for quality, material feel and visual finish, alongside RISOGRAPH
and ORBITAL. It is not a requirement for other themes to copy its pink style,
illustrations or subject matter. Each theme must retain its own character.

## FWD/REV pressed artwork

Use the imagegen image-creation skill with high effort whenever creating or
redesigning FWD/REV pressed states. Design a convincing, restrained material
and depth response rather than applying a generic procedural darkening effect.
Inspect normal and pressed artwork together on the actual themed decks at
performance size. Preserve the correct FWD/REV lettering, alignment, legibility,
border and alpha footprint; pressing must not move or deform the control.
Both states must use the same texture/sampling and draw/hit geometry. Prepare
both states before playback and retain the existing shared chassis draw batch.

## Deck component clearance

Deck controls and other independent components must never overlap or touch.
Keep visible chassis clearance between the complete platter/strobe rim and
button bezels, including their held-state borders/shadows; separate buttons,
pitch rails/caps, lamps and case edges deliberately. Rework the composition
when clearance is insufficient rather than shrinking calibrated vinyl or
allowing touch regions to cover neighboring controls. Keep source artwork,
world coordinates, rendering and hit geometry aligned on both decks. Check
all record sizes, single/combined views, monitor docks and both button states.
Add geometry regression checks for any discovered collision.

## Approval and comparison

Show new schemes and changed controls in a browser before implementation.
Compare actual renders at performance size and in close-up with the approved
study, including released and held pairs. Match the silhouette, typography,
proportions, lighting, recess, bevel and depth. Approval of a study does not
establish acceptance of an implementation.

Preserve the [held controls study](../../demos/held-controls-preview.html)
and both v2 reference boards unchanged. Keep satin silver caps on SILVER,
CLUB, CLASSIC, EMBER, ARCTIC, PLUM, SIGNAL, DESERT and PAPER. NOIR uses
graphite and cream. Retain RISOGRAPH paper controls. Avoid generic dimming,
heavy black borders and lighting-only masks.
