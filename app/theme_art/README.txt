Original Cutglass theme artwork (MIT; see ../../LICENSES/MIT.txt).

The six top-level PNG boards supply two unique sleeve paintings each. Their
former square chassis panels are not used in the runtime. decks/ contains twelve
independent chassis paintings: one per theme and deck, composed at native
453:360 world proportions. Deck 2 is never a mirrored/recolored Deck 1 chassis.
controls/ contains seven transparent 3x2 sprite sheets: FWD/REV, lamp, moving
fader cap and recessed rail (ARCADE has separate mint/coral sets).

These are original project source assets, not screenshots/application binaries.
No external logos, recordings or third-party application assets are included.
The corresponding build needs no image library, network service or model:
Python's standard-library PNG decoder checks CRC/dimensions; a source-built C
helper resamples sleeves, checks chassis proportions and extracts controls from
fixed cells by alpha bounds. Sprite fitting preserves aspect ratio. Source and
prepared-pixel SHA-256 values are recorded in runtime provenance.

All loading, composition and uploads precede audio startup. Chassis artwork
continues under opaque controls. Static FWD/REV/lamp/rail sprites are composed
into existing chassis slots; moving caps use seven shared small textures.
Raw added GPU storage: twelve 1024x600 chassis (29,491,200 bytes), twelve 216x216
sleeves (2,239,488), seven 144x88 caps (354,816), a 1024x512 pixel material
(2,097,152) and two 2048x1024 smooth/observatory materials (16,777,216).
Total: 50,959,872 bytes (about 48.6 MiB), shared across record sizes.
There is no per-frame artwork preparation and no change to audio-history or
file-cache budgets. Original theme materials remain on their prior path.
