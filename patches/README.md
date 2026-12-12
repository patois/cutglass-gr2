Cutglass is an original application; no upstream application patches are required.

0001-touch-source-timestamps.patch targets the launcher base recorded in tools/provenance.json. It preserves legacy contact tuples and adds source timestamps to the optional multitouch feed. Build/install the launcher independently using its own documented process; the app build does not modify another repository. Check the patch with git apply --check before applying. See BUILDING.md.
