Cutglass original application material controlled by sdkboi is Copyright (c)
2026 sdkboi and, when expressly marked/listed in licensing.json, uses the
Cutglass Careware Source-Available License 1.0. This is source-available,
not OSI-defined open source. The voluntary careware appeal is not a condition.
Paid performances, commercial recordings and monetized creative work are allowed;
covered software sales/access fees/paid-product bundling require permission.
Corresponding-source and same-terms conditions are in the complete license.
Earlier MIT, GPL and other grants remain valid, including any earlier permission
to sell copies. Neither new headers nor this index withdraws those permissions.

app/display.py is adapted from audio-station-gr2 (MIT) and remains MIT.
Its local ordered-draw batching changes and app/ui_batch.py also remain MIT.
app/encoder_response.py is the complete canonical gr2-launcher API 2 (MIT),
including its embedded copyright/license. tools/provenance.json retains exact
upstream revisions/hashes. No careware restriction applies to these components.

Build/install programs adapted from audio-station-gr2 and dragonfly-reverb-gr2
remain GPL-3.0-or-later, including tools/build.py, tools/bundle.py,
tools/build-decoder.py, tools/configure-build-apt.sh and Dockerfile. They are
separate builder/installer programs, not code linked into the original runtime.
Other tools/tests retain their existing file-specific MIT/GPL grants. The source
archive collects these independent components; it is not uniformly relicensed.
Python, ALSA and SDL2 remain separately licensed system dependencies. Complete
MIT/GPL texts are retained unmodified in LICENSES/.

The optional file-decoding tools are source-built from FFmpeg 9.1 with the
recorded audio-only LGPL-2.1-or-later configuration, without GPL/nonfree features
or external codec libraries. FFmpeg belongs to its contributors. Preserve
LICENSES/FFmpeg-LGPL-2.1.txt and the runtime decoder licenses/provenance. The
pinned source URL/checksum, source build, feature selection and update path remain
in tools/decoder-source.json, tools/build-decoder.py and BUILDING.md. FFmpeg is
an independent command-line dependency; its LGPL rights are not restricted by
the careware policy. No upstream archive or prebuilt tool is distributed in the
source export. LAME remains a builder-only synthetic fixture dependency.

Original artwork under app/theme_art and app/saver_art is source material for
the marked application; its applicable terms are identified in licensing.json.
It includes original image-generated PNG boards. Older MIT artwork grants are
preserved. Runtime pixel caches and source/pixel checksums are generated from
these corresponding source inputs; they contain no personal recordings.

See LICENSING.md for component boundaries and distribution requirements.

The LIVE pulse matcher in app/live_tempo.py and app/live_pulse.h adapts
Audio Station's pulse worker at 6870304 (2026, Audio Station contributors)
under the Cutglass Careware Source-Available License 1.0. The adaptations
of its backbeat and continuity tests and synthetic impulse generator retain
their MIT terms. See LICENSES/Audio-Station-MIT.txt.

Source-tempo analysis also uses Beat This! small0, by Francesco Foscarin,
Jan Schlüter and Gerhard Widmer (CPJKU), and ONNX Runtime (Microsoft and
contributors). Their upstream code and the published Beat This! model weights
are MIT licensed. The builder downloads the pinned source archives and
pretrained checkpoint listed in tools/tempo-model-source.json, converts the
parameters locally and compiles ONNX Runtime plus the original worker/frontend
from source. It does not reproduce model training. No PyTorch runtime is used
on the instrument. Retain LICENSES/BeatThis-MIT.txt, LICENSES/ONNXRuntime-MIT.txt
and the complete runtime model-licenses/ notices. The source export includes
no parameters, runtime binaries or source music. These independent components
retain their own rights; the careware terms do not restrict their MIT grants.
