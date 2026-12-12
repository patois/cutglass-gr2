Cutglass is an original application; no upstream application patches are required.

0001-touch-source-timestamps.patch targets the launcher base recorded in tools/provenance.json. It preserves legacy contact tuples and adds source timestamps to the optional multitouch feed. Build/install the launcher independently using its own documented process; the app build does not modify another repository. Check the patch with git apply --check before applying. See BUILDING.md.

0002-touch-source-fractions.patch adds optional unrounded display coordinates to the source-timed contact feed. Apply it after 0001; its launcher base is also recorded in tools/provenance.json. Existing integer event coordinates and timestamps remain available. It retains sensor fractions rather than predicting additional resolution. Cutglass accepts this field for record geometry and falls back to the original event coordinates on older feeds.
