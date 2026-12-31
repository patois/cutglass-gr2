<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
# Cutglass careware and component licenses

Original Cutglass material controlled by **sdkboi**, explicitly marked or listed
in [licensing.json](licensing.json), uses the [Cutglass Careware Source-Available
License 1.0](LICENSES/Cutglass-Careware-Source-Available-1.0.txt). The careware appeal
is voluntary: consider a charity you trust or an act of kindness. No donation,
reporting, activation fee or good deed is a prerequisite.

Paid DJ sets, performances, studios, teaching, commercial recordings, monetized
videos/streams and other creative work are allowed. Your audio/output does not
inherit this software license merely because you used Cutglass. Selling covered
Cutglass copies/forks, charging for access or including them in paid products
requires sdkboi's separate written permission. Independent support/teaching and
truly optional donations are allowed under the full terms.

Distributed covered material and derivatives must provide the matching complete
corresponding source under the same terms. Include editable artwork, changes,
build/install scripts and dependency provenance. Public distribution requires a
free public source URL while distributing and for three years afterward; private
transfers supply source directly to recipients. Network deployment also provides
users a clear free source-access path. Private modifications alone need not be
published. These precise obligations come from the full license, not a summary.

The software-sales restriction means the covered application is **source-available,
not OSI-defined open source**. [The OSI definition](https://opensource.org/osd)
requires freedom to redistribute/sell software. Do not describe this policy as
MIT, GPL or an OSI-approved license.

## Independent components retain their rights

| Component | Terms and boundary |
| --- | --- |
| Listed original application code, documentation and art | Careware source-available, to the extent of sdkboi's rights; previous grants preserved |
| `app/display.py`, `app/ui_batch.py`, `app/gpu_vinyl.vert`, `app/gpu_vinyl.frag` | MIT-derived renderer and local batching support; remain MIT |
| `app/encoder_response.py` | Canonical launcher MIT module, embedded license retained unchanged |
| Adapted build/install tools and `Dockerfile` | GPL-3.0-or-later; separate executables used to build/install the application |
| Other tests and tools | Their existing file-specific MIT/GPL terms; unmarked earlier GPL-covered files retain that grant |
| FFmpeg command-line decoder | Separate LGPL-2.1-or-later configuration/source provenance, no new restrictions |
| Audio Station drum evidence, continuity and impulse fixtures | The pulse worker uses the same careware license. The backbeat, continuity and impulse fixture portions retain [their MIT license](LICENSES/Audio-Station-MIT.txt). |
| Beat This! small0 pretrained parameters and upstream model code | MIT; downloaded by the builder, parameters converted locally; training is not reproduced |
| ONNX Runtime and its dependencies | Source-built separate CPU worker dependency; upstream MIT and third-party notices retained |
| Python, ALSA, SDL2 and other system dependencies | Their own licenses; not relicensed by this project |

The application does not import/link the GPL builder or installer into its
runtime. Those standalone programs exchange commands/files with the application
build process. Keeping them beside the application is an aggregate, not a claim
that their GPL code has become noncommercial. The careware restrictions apply
only to Covered Material; do not impose them on GPL/MIT/LGPL components. A future
combination that makes GPL copyleft applicable must respect that license rather
than claim this index authorizes incompatible restrictions. See GPLv3 section 5
in [the retained full text](LICENSES/GPL-3.0.txt).

## Earlier permissions and the transition

[licensing.json](licensing.json) records the preceding source revision. Earlier
MIT, GPL and other grants remain valid for earlier copies and material already
provided under those terms. These rights can include commercial redistribution.
New headers cannot revoke them, including for unchanged material reused from an
earlier version. This policy does not promise to prevent sales of a prior version
where the recipient already has permission. [The retained MIT terms](LICENSES/MIT.txt)
and [OSI's MIT text](https://opensource.org/license/mit) include sale permissions.
No third-party copyright is assigned to sdkboi by this license.

The source export retains all full licenses, per-file notices, original source
artwork and reproducible build instructions. Build/packaging checks require the
license boundary documents in new runtime bundles.
The [earlier proposal](https://github.com/patois/cutglass-gr2/blob/c9fe22228982377980d0c64ebd002fc7689580d3/CAREWARE-LICENSING-DRAFT.md)
remains in Git history. See [LICENSE](LICENSE) for the applicable terms.
