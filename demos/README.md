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
