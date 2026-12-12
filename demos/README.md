# Cutglass appearance studies

`visual-directions.html` is an isolated, original Canvas illustration of three
proposed directions. It does not import or modify the performance application.
It is an HTML fragment intended for the visualization preview renderer, whose
variant carousel selects each complete study.

For a standalone browser gallery, run `python3 demos/preview.py` and open
`http://127.0.0.1:8769`. This uses the Python standard library and no external
assets or dependencies; all three studies are shown in sequence. Stop the
local server with Ctrl+C. A different port can be supplied with `--port`.

- **Silver Reference:** brushed aluminium, alternating polished strobe dots,
  warm paper labels and restrained red illumination. Closest to the classic
  SL-1200 visual vocabulary.
- **Afterhours:** black anodised chassis, warmer illumination and graphic,
  striped underground labels.
- **Precision Studio:** graphite, technical label grids and a more prominent
  source/time hierarchy in the single-deck composition.

Each direction includes single-deck, combined and magnified material views,
plus a record-angle control. Labels rotate around the spindle while lighting
remains stationary. All artwork is drawn from source, without image downloads.
The two records have distinct labels. Framing controls are preview controls;
drawn deck controls and waveforms are illustrations, not live application UI.

The study uses a 1024×600 canvas, the existing five parameter-column centers,
453×360 chassis proportions, platter position and right-side FWD/REV locations.
It proposes additional chassis detail and an optional single-deck information
composition. It does not establish calibrated display fit, touch alignment,
rendering cost or physical behavior. The application still owns those concerns.

Reference: [Technics SL-1200 features](https://us.technics.com/pages/technics-sl-1200-features)
for the strobe and pitch-control design vocabulary. These are Cutglass studies,
not Technics branding or reproductions of manufacturer artwork.

Choose a direction before integrating it. A subsequent implementation should
retain the existing geometry and inverse touch transforms, theme/deck identity,
independent scope, black-vinyl override, source and transport behavior. Prepare
static material textures before playback and profile the actual renderer before
making performance claims. Existing postponed acceptance work remains separate.

Browser inspection on 2026-12-12 covered all three rendered studies, each
framing choice and record-angle changes. The standalone gallery and embedded
carousel produced no script errors; both fitted a 360-pixel browser viewport
without horizontal page overflow. Combined and material-detail renders were
visually inspected. These are browser appearance and interaction checks only.

## Further Silver Reference directions

Open `/silver` on the same local server for three additional studies in
`silver-studies.html`. The original gallery is retained at `/`.

- **Silver Heritage:** satin aluminium, ribbed plinth, polished four-row platter
  machining, knurled strobe/power assembly and sculpted satin switch caps.
  Archival paper sleeves use warm ink bands and curved catalogue lettering.
- **Silver Broadcast:** cooler pearl silver, aligned instrument engraving,
  squared switch caps, geometric sleeve typography and pale monitor panels.
  The platter includes a fine printed index ring.
- **Silver Atelier:** warm silver with polished facets, a recessed graphite
  control strip and dark green/burgundy letterpress sleeves. Serif typography,
  fine concentric rules and restrained print create a quieter composition.

Each study retains single and combined views and offers three close-up targets:
platter/metal, control strip and record label. These are crops of the same
illustrated surfaces. Material assets are cached in the browser; the pressing
rotates independently of the stationary lighting. The illustration has no
continuous animation, and controls and waveforms remain illustrative.

The higher-resolution materials are design references, not an implementation
or evidence of rendering cost on the instrument. A later integration should
bake the chosen detail into appropriately sized cached textures, preserve the
camera/touch transforms and measure performance separately.

Browser inspection on 2026-12-12 verified distinct single, combined and all
three close-up renderings for each new study, plus independent record-angle
changes. No script errors or horizontal page overflow were observed at browser
widths of 320, 360, 736 and 1180 pixels. All combined scenes and representative
close-up materials were visually inspected; the control close-up was revised to include
the complete switch pair, pitch scale and power/transport detailing together.
The original three-study gallery still renders separately.

## Selected combination

The owner selected the original Silver Reference chassis and the more realistic
Silver Heritage vinyl on 2026-12-13. The original gallery's Silver Reference
now combines those surfaces. Its strobe light has a fixed, cached rim reflection,
normal-dependent dot highlights and a faint chassis spill aligned to the lamp.
Strobe detail and a light on/off toggle make the change inspectable. This remains
an illustration; the application's actual integration is the SILVER palette.
