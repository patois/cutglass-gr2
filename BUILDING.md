<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Build from source

See [RELEASE.md](RELEASE.md) for committed-source export, runtime packaging and
local installer/data-preservation audits, and [manual authoring](docs/manual/AUTHORING.md)
for the separate PDF toolchain. Source locks also cover root build/install
scripts, documentation, profiles, licenses and the reusable manual skill.

Cutglass is original application source and requires no proprietary input. Its automatic tempo worker uses the pinned MIT-licensed Beat This! small0 pretrained parameters and source-built ONNX Runtime CPU described below. This repository, its VERSION and checked `sources.sha256` are the default source revision. Compiler dependencies are selected from the signed Debian snapshot `20261201T000000Z`; the optional Docker base is pinned by digest in Dockerfile. Package versions and the source lock are recorded in each locally built bundle. Never distribute prebuilt container images. See [release requirements](RELEASE.md) for source and runtime distribution.

Use a dedicated native Debian 12 ARM64 builder. Dependency installation belongs only in that builder, never on the instrument:

```sh
sudo bash prepare-build.sh
bash build.sh
python3 install.py verify dist/cutglass-gr2.tar.gz
```

The build checks source hashes, compiles the original C audio engine, runs Python
control/motion tests and the native motor/read-head and resampler checks, and
creates a checksummed local bundle. Runtime uses the instrument's Python 3, ALSA
and SDL2. No downloaded application binary is repackaged. Build outputs, caches
and user data remain untracked.

## Release optimization

`bash build.sh` builds an optimized release. The native engine and its
directly compiled C checks use `-O2 -mtune=cortex-a72` for the GR-2. This
tunes instruction scheduling while retaining the compiler's standard ARM64
instruction set and floating-point checks. The GPU helper keeps `-O2` and the
C++ tempo worker keeps `-O3`. Runtime diagnostics stay off by default.

To compare the engine with the original generic ARM64 build, run
`bash build.sh --cpu-tune generic`. Use `bash build.sh --cpu-tune cortex-a72`
to select the instrument profile explicitly. Each build replaces the local
output bundle. The bundle records the engine flags in the
`engine_optimization` field of `build-provenance.json`. A selected source
archive or Git ref uses its own defaults unless you pass the option. Older
revisions may lack the option.

[Physical compiler comparison](docs/validation/playback.md#cortex-a72-release-tuning)
describes the synthetic workloads and remaining limits.

For identical runtime file contents and executable flags, packaging produces
byte-identical archives: gzip timestamps/filenames are omitted, and file modes
are normalized to 0644 (data/modules) or 0755 (executable inputs). This also
keeps packages built under a restrictive umask readable by the instrument's
application user. Reproducing compilation still requires the pinned compiler,
dependencies and source inputs recorded in the build provenance.

## Alternative builds and updates

The optional Docker workflow runs the same native scripts:

```sh
docker build --platform linux/arm64 -t cutglass-gr2 .
docker run --rm --platform linux/arm64 -v "$PWD/dist:/src/dist" cutglass-gr2
```

Choose a different application Git revision or a checksummed user-supplied source export:

```sh
bash build.sh --ref YOUR_REF
bash build.sh --source /path/cutglass-gr2-source.tar.gz --sha256 YOUR_SHA256
```

Selecting a ref or source archive runs that revision's build script and required
checks. Compatible revisions share the caller's build/output directories and
caches. Older scripts that build inside their source tree are supported by
copying their completed bundle back. A failed build restores the preceding
runtime archive and its checksum; returning success without producing a bundle
is rejected. Successful builds write a fresh checksum for the canonical output.
A runtime archive embedded in an input source tree cannot substitute for fresh
build output.

For an update, review the new source, integration changes and licenses; update VERSION, run `python3 tools/lock-source.py`, run the complete build and relevant checks, then commit the source. Use `--ref` to select the resulting commit/tag. To change dependency revisions explicitly, rebuild the builder with `DEBIAN_SNAPSHOT=YYYYMMDDTHHMMSSZ`; review the resulting package provenance and revalidate. Do not change dependencies on the instrument.

## Install a locally built artifact

Copy the locally built archive, `install.py` and `tools/bundle.py` to
`/media/internal/apps/cutglass-gr2/data/work/<task>/staging/` on the GR-2 for updates. From that directory, with Cutglass closed:

```sh
python3 install.py verify cutglass-gr2.tar.gz
sudo python3 install.py install cutglass-gr2.tar.gz /media/internal/apps/cutglass-gr2
```

The installer verifies every member, rejects unsafe archives and unmarked existing installations, installs an immutable versioned runtime, and switches `current` atomically. It preserves `data`, `userdata` and customized launcher settings. The canonical app ID is `cutglass-gr2`. No system package installation is needed on the GR-2. Keep the staging `tools/bundle.py` in a `tools` subdirectory next to install.py.

New installs mark compressed artwork, graphics caches and the tempo model
read-only. An update can hard-link these files from the active release when
the path, owner, permissions, size and SHA-256 match. Older writable files,
changed content and filesystems without hard links get independent copies.
The first update from a writable release therefore needs space for a full
installation. Allow room for the archive and a complete runtime when staging.
Keep installed releases intact. A privileged in-place edit to a shared file
would affect every release using it. Build a new bundle to change assets.
The installer leaves previous release directories in place.

Input names default to `hw:audioinjectorpi` for analog and `plughw:UAC2Gadget` for USB. Supported custom ALSA routes can be supplied with `GR2_ANALOG_CAPTURE_DEVICE` and `GR2_USB_CAPTURE_DEVICE`; output always uses `default` to retain the launcher volume path. Cutglass uses the compatible encoder API selected by `GR2_ENCODER_RESPONSE_PATH` and includes its complete MIT fallback.

## Launcher compatibility

Build Cutglass independently. To run it on the instrument, install
[GR-2 Launcher](https://github.com/patois/gr2-launcher) using its own instructions. Use
[revision `27d3822`](https://github.com/patois/gr2-launcher/tree/27d38225c87b04f1158852e3f1bfaf91985ead5a) or a compatible version.
The [launcher interface](https://github.com/patois/gr2-launcher/blob/27d38225c87b04f1158852e3f1bfaf91985ead5a/APP_FORMAT.txt) describes the
messages exchanged over the input socket. Cutglass neither builds nor
updates the launcher.

- Touch timestamps, fractional coordinates and grid widths preserve the
  timing and precision of scratch gestures. Older feeds can supply integer
  coordinates without grid metadata.
- The launcher handles partial panel LED updates. Older versions can ignore
  them while controls remain usable.
- The launcher owns the backlight and panel brightness controls. Unsupported
  brightness settings stay unavailable. Screen saver dimming requires the
  launcher's separate LED dimming support.

## Source-only export

After committing validated changes:

```sh
python3 tools/export-source.py
```

The canonical `dist/cutglass-gr2-source.tar.gz` includes tracked source, complete licenses, source checksums and corresponding build/install scripts. It excludes generated binaries, downloads, caches and saved audio. Recipients build their own artifacts. The source archive is a license-documented aggregate: marked original application material uses the careware source-available terms; independent GPL build/install programs and MIT/LGPL components retain their own licenses. Earlier grants remain valid. See LICENSING.md.

## File decoder source build

The build now also compiles an audio-only FFmpeg and ffprobe from the upstream
source release pinned in `tools/decoder-source.json` (FFmpeg 9.1, SHA-256
`1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433`).
The release signature was checked against the FFmpeg release key fingerprint
`FCF986EA15E6E293A5644F10B4322F04D67658D8`; ordinary builds verify the pinned
archive checksum. Source provenance records the URL, version, checksum, selected
features and compiler. No upstream integration patch is required for this build.

`prepare-build.sh` installs pkg-config and LAME in the builder. LAME generates
synthetic MP3 test fixtures only; it is not included in the application. The
packaged decoder executables are compiled from the checked source, with their
internal FFmpeg libraries linked statically, and use only the system C/math
runtime. No external codec library, networking, video decoder or device backend
is enabled. The ordinary build verifies required capabilities and runs decoding
checks against generated WAV, AIFF, FLAC and MP3 files. Generated files, source
downloads and compiler caches remain under ignored build paths or temporary
folders. No personal recordings are used.

FILE playback and tempo workers can read 48 kHz signed 16-bit mono and
stereo PCM WAV files directly on little-endian systems. For .wav and .wave
files, the standard PCM format must come first. Up to four JUNK or LIST INFO
chunks (64 KiB total including headers and padding) may precede the final
data chunk. Exact RIFF and sample lengths give the frame count without
launching ffprobe. The worker checks file identity during the probe and
verifies the layout again before converting samples in slices of at most
one second. Other layouts keep the FFmpeg path. Short reads, cancellation and source replacements
abort the window. The audio callback never reads the file.

To rebuild only the decoder in the documented native builder:

```sh
python3 tools/build-decoder.py --output build/decoder
python3 tests/playlist_decode.py build/decoder /usr/bin/lame
```

To use a reviewed alternative FFmpeg source archive in the complete build:

```sh
CUTGLASS_DECODER_SOURCE=/path/ffmpeg-source.tar.xz \
CUTGLASS_DECODER_SHA256=YOUR_ARCHIVE_SHA256 bash build.sh
```

The override requires its checksum, records it as user-supplied provenance and
still runs the capability and decode checks. For a new default upstream release,
review its release notes, licenses and signature; update the URL, release and
SHA-256 in `tools/decoder-source.json`; cleanly rebuild and validate. No prebuilt
FFmpeg download or system-package repackaging substitutes for compilation. The
source export contains these scripts, the dependency pin and LGPL text; each
recipient downloads and builds the pinned upstream source.

The source build also checks the actual decoder/worker/native-cache pipeline
without opening audio or input devices. FILE mode, the background cache worker,
ordered browser and Operator track selection are connected. Physical integration
and listening/gesture acceptance must be recorded separately in VALIDATION.md.

## Automatic tempo model build

The normal build compiles `app/tempo_model.cpp` and ONNX Runtime 1.23.2 from
source, then converts the official Beat This! small0 checkpoint to a fixed
16-second ONNX graph. `tools/tempo-model-source.json` pins upstream revisions,
archive/checkpoint checksums and download URLs; `tools/tempo-model-requirements.txt`
pins the builder-only conversion environment. PyTorch is used only in that
builder. The instrument runs one CPU inference process with one compute thread.
Allow several GB of builder disk space for sources, compiler outputs and the
conversion environment. No dependencies are installed on the instrument.

This reproduces conversion and runtime compilation from the checked pretrained
parameters; it does not reproduce model training. The checkpoint is a required
upstream binary data input, downloaded by the builder rather than included in
the source export. MIT notices for the model, runtime and runtime third-party
components accompany each locally built bundle. Source exports contain the
integration, licenses and scripts, without weights or compiled runtime files.

For upstream updates, review licenses and architecture compatibility, update
`tools/tempo-model-source.json` and the converter requirements, increment
`MODEL_REVISION` in `app/tempo_model.py`, regenerate the source lock, then run
the complete source build and music/physical acceptance checks. A compatible
alternative checkpoint must retain the small model architecture checked by the
converter. Explicit input overrides require checksums:

```sh
CUTGLASS_BEAT_REF=COMMIT CUTGLASS_BEAT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_BEAT_SOURCE=/path/beat-source.tar.gz CUTGLASS_BEAT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_BEAT_CHECKPOINT=/path/small.ckpt CUTGLASS_BEAT_CHECKPOINT_SHA256=CHECKPOINT_SHA256 bash build.sh
CUTGLASS_TEMPO_ORT_REF=COMMIT CUTGLASS_TEMPO_ORT_SHA256=ARCHIVE_SHA256 bash build.sh
CUTGLASS_TEMPO_ORT_SOURCE=/path/ort-source.tar.gz CUTGLASS_TEMPO_ORT_SHA256=ARCHIVE_SHA256 bash build.sh
```

The builder records actual selected inputs, converter packages, compiler,
runtime flags and resulting artifact hashes in `tempo-model-provenance.json`.
Changing a model input also requires changing `MODEL_REVISION` before building,
so FILE cache identities describe the selected model. Original application
sources remain selected through `--ref` or `--source` as described above.

## Shared TECHNO surface and startup

Normal builds use `app/shared_vinyl.py` through the existing SDL renderer on both
accelerated and software paths. They share the TECHNO circular groove annulus
across all schemes, with original per-deck colors and labels.
`tools/prepare-saver-art.py` writes a separate `shared-vinyl` asset with the photo
paper removed; `records`, `reflection` and `techno-records` remain unchanged.
The screensaver still uses its original assets. A second `shared-vinyl-color`
atlas normalizes the source groove luminance for the original palette RGB tint;
black pressings retain the exact dark atlas. Both preserve circular alpha and
use an untinted light layer. The screensaver keeps its original reflection.
Both decks in every scheme share one 512 × 512 studio light texture built by
`tools/studio_light_build.py` and loaded before playback (1 MiB extra).
It uses the existing reflection pass and ±2.6° drift over a 30-second cycle.
The bundle verifier requires both shared atlases and the studio texture for
this renderer. Runtime decoders verify bounded sizes and SHA256 hashes.

`tools/prepare-startup-cache.py` extracts the exact original neutral 2048-pixel
mat/rim into `support-platter`, including isolated white lamp texels. Runtime
loads that 16 MiB texture once, rather than packing identical grooves in the
old 64 MiB atlas. Mesh UVs address the same support pixels and registered lamp
reflections. Normal startup does not prepare the 72 legacy lighting variants,
load the optional curvature normals/library, compile the legacy vinyl shader,
or prepare reference/print surface buffers. All schemes' chassis, controls and
labels still preload before audio; no disk work moves into scheme switching.

Both saved visual-quality choices use this shared structure. The black-vinyl
override retains its original function: ON uses the dark atlas; OFF uses each
scheme/side's original palette color, including naturally black pressings. No DSP, input
or camera geometry is changed. See [rendering studies](docs/development/rendering-studies.md) for
optional legacy inputs. Leave `--curvature-review` off for normal builds.

The required build runs `tests/shared_vinyl_pixels.py` with software and GLES2 SDL
renderers, checking the exact TECHNO annulus, both quality choices, original scheme colors and black override, both
render targets, record sizes, sides and all schemes, plus complete assemblies.
`tests/startup_graphics.py` compares full cached/generated texture pixels and
native draw data. The older `tests/gpu_pixels.py` explicitly instantiates the
legacy renderer to keep its independent compatibility comparison meaningful.
Software rendering subdivides large clipped quads into bounded triangles; the
GLES path retains six vertices per quad. Shared Settings previews use a stable
light phase to preserve exact menu caching; performance reflections still drift.
For source-only test runs, `CUTGLASS_SAVER_ART_PATH` can select prepared saver
assets; otherwise an explicit `CUTGLASS_THEME_ART_PATH` selects its sibling
`saver-art` directory, matching the native builder layout.
All generated assets stay in build outputs and source exports retain their
corresponding artwork, preparation scripts, license and build files.

## Illustrated theme source assets

The six approved reference PNGs, twelve independent reconstruction backgrounds and one transparent control repair sheet in `app/theme_art/` are corresponding source
artwork under the project careware terms, with earlier grants preserved. The normal native build automatically
runs `tools/prepare-theme-art.py`: Python's standard-library PNG decoder checks
CRC/dimensions, and a source-built C helper resamples the chassis and circular
sleeves into fixed-size compressed pixel caches. No image library, network
service or model is required to rebuild them. Runtime provenance records both
source-PNG and prepared-pixel SHA-256 values. Generated caches stay in the
build output and are not source-export inputs.

For host-side source/UI checks, prepare a cache first:

```sh
python3 tools/prepare-theme-art.py --output /tmp/cutglass-theme-art
CUTGLASS_THEME_ART_PATH=/tmp/cutglass-theme-art python3 -m unittest discover -s tests -v
```

The packaged runtime finds its prepared `theme-art/` directory automatically.
Artwork loading/upload finishes before audio starts. The rotating PVC material
uses an analytical circular coverage mask and low-contrast concentric detail,
with no platter pixels or reconstructed angular wedges. Theme colors come from
the existing palette; labels, chassis and controls keep their source artwork.
The old approved pressing PNGs remain comparison inputs, rather than evidence
of owner approval for the replacement material. TECHNO retains its complete
photographic paper and uses the same slow studio reflection as every other
scheme in both quality modes. The [studio gallery](demos/studio-light/README.md)
shows both decks in all 19 schemes.

## Build-time startup graphics

Every source build runs `tools/prepare-startup-cache.py` after compiling the
native libraries. It uses the original chassis/control composition and finished
label generators and stores losslessly compressed ARGB pixels under the runtime's
`startup-cache/` directory. The retained `--curvature-review` variant also exports
the exact native float height/normal arrays. Generate these inputs only in the
native little-endian Debian 12 ARM64 builder, with the same compiler/libm used
for the renderer. No audio devices or audio sessions are opened for generation.

The cache manifest records the byte order, exact byte counts and SHA256 of each
uncompressed asset. Runtime decoding is bounded and verifies those hashes before
upload/import. Native geometry/control/lighting registration still happens before
audio starts, without repeating expensive pixel composition or trigonometric
normal generation. Bundle verification rejects missing packaged caches; a present cache directory
with missing/corrupt entries fails explicitly at load. Source-only experiments
without a cache directory retain their original generation path.
No cache is generated, modified or rebuilt on the instrument or during playback.

`tests/startup_graphics.py` runs uncached and cached initialization in separate
processes, requiring identical complete texture pixels/sampling flags and native
record/control vertices across every theme, deck, record size, black/color
variant, quality, forward/reverse angle and held-control state. Normal unit/native
gates also run, including bounded decoding, corruption/missing-cache rejection
and native array export/import checks. Bundle verification requires all startup
cache members; the ordinary install manifest covers their hashes with the app.
Updating any source/artwork regenerates and revalidates the caches as part of the
clean build. Generated graphics/native arrays belong only in runtime artifacts,
not source commits or source-only exports; the corresponding generators, assets,
licenses and build/check scripts remain in the source export.

## Early loading screen and dedicated saver artwork

`cutglass.py` enters the lightweight `loading.py` bootstrap before importing
performance modules. It creates the normal SDL display once, presents original
pixel artwork immediately, then reuses that display for the performance session.
Weighted progress advances only at completed initialization milestones; it has
no elapsed-time fill, fixed delay or animation worker. Draws are throttled during
setup and progress reporting is detached when startup completes. Main/Phones and
the launcher retain their ownership paths. No stock OS or boot files are used.

The native builder also runs `tools/prepare-saver-art.py`. It decodes the original
image-generated board and crop registration under `app/saver_art/`, selecting
only the first three owner-chosen designs. It creates a 1536x512 ARGB record
atlas and separate 512x512 reflection field, with 4 MiB total texture storage.
Both are uploaded before audio starts. The runtime verifies exact byte counts,
bounded decompression and SHA256. The builder uses the existing stdlib PNG
reader; no new dependencies or downloads are needed. Source exports retain the
original board, registration, license notice and generator, excluding generated
runtime caches.

Vinyl material is neutral diffuse artwork; the separately rendered broad groove
reflection excludes the paper label. Record/label phase follows 33 RPM while
the light frame only drifts ±2.6 degrees over a slow cycle. This is an aesthetic
lighting approximation, not measured optical/wobble simulation. Each activation
randomly picks one of the three preloaded sprites. Playback allocates no new
textures and the faster bounce uses a bounded triangle path independent of
rotation. Source tests cover independent light motion, selection lifetime,
bounds/speed, help text fit and unchanged wake/lighting protocol behavior.

## Approved FWD/REV artwork in normal builds

Normal builds include the approved complete control assemblies. The 36 per-deck PNG boards
in `app/theme_art/approved-controls` are corresponding source artwork, with
stable FWD/REV lettering, exact released/held pixels and provenance. The native
standard-library PNG reader converts them to startup caches without resampling
or font/model dependencies. They occupy the existing unused chassis texture
hole and reuse its native control batch. Draw and hit rectangles share
`app/cap_art.py`; no additional runtime texture is allocated for cap states.
Original image-created boards and full preparation/freeze scripts remain in
source for deliberate future artwork revisions. `tools/freeze-approved-controls.py`
regenerates these source boards from the exact reviewed cache; native users do
not need to run that editorial step for a normal clean build.

## Physical diagnostic storage

Keep diagnostics off in normal use. For an authorized test only, create an
empty regular file at `data/work/runtime/diagnostics/status.request` under the
application root immediately before starting Cutglass. A normal launch checks
once and never polls for new requests. A test launch enables local status and
frame reports, input history, render and audio timing, a rolling audio history
and the screenshot and diagnostic signals. Treat these files as private.
Only a test session polls ALSA for main, input and cue queue delays. Ordinary
playback still tracks delivered frames, stream failures and recoveries for
transport and input health.

Remove the request as soon as the test finishes, including on failure. The
worker checks for removal about once a second during the test. Allow queued
writes to finish and verify that `data/status.json` and any `slow-frames.json`
stop changing while the app runs. Removing the request ends collection for
that run. The request also expires after 15 minutes. A missing, future-dated,
expired or symlinked request leaves diagnostics off. Existing reports remain
on disk and can be stale. Use a fresh launch for the next test.

Use the application's writable `data/work/<task>/` directory for all physical
staging, captures and diagnostics, with separate subfolders. Clean up completed
tasks. Runtime screenshot and diagnostic signals use `data/work/runtime/captures`
and `data/work/runtime/diagnostics`. These are temporary artifacts; saved capture
WAVs, preferences and installed releases remain outside cleanup scope.

## Further checks

- [Diagnostics and benchmarks](docs/development/diagnostics.md) covers native
  checks, audio scheduling, cache behavior, frame counters and graphics tests.
- [Rendering studies](docs/development/rendering-studies.md) separates earlier
  lighting and GPU comparisons from optional visual-review packages.
- [Release audits](RELEASE.md) covers committed source and runtime verification.
