Cutglass is an original application; no upstream application patches are required.

0001-touch-source-timestamps.patch targets the launcher base recorded in tools/provenance.json. It preserves legacy contact tuples and adds source timestamps to the optional multitouch feed. Build/install the launcher independently using its own documented process; the app build does not modify another repository. Check the patch with git apply --check before applying. See BUILDING.md.

0002-touch-source-fractions.patch adds optional unrounded display coordinates to the source-timed contact feed. Apply it after 0001; its launcher base is also recorded in tools/provenance.json. Existing integer event coordinates and timestamps remain available. It retains sensor fractions rather than predicting additional resolution. Cutglass accepts this field for record geometry and falls back to the original event coordinates on older feeds.

0005-launcher-brightness.patch adds supervisor-owned screen and panel brightness
IPC, readback/error replies and filesystem tests. It has its own later base
revision in tools/provenance.json; do not apply it to the old touch-patch base.
Use the independent launcher build/update workflow in BUILDING.md. Older
launchers leave Tools brightness unavailable rather than giving Cutglass direct
backlight/PWM ownership.
