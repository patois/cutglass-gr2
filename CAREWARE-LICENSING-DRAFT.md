# Cutglass careware licensing proposal

Status: HISTORICAL APPROVED DRAFT — integrated into LICENSE, LICENSING.md,
licensing.json and LICENSES/Cutglass-Careware-Source-Available-1.0.txt on
2026-12-17. This proposal is retained as history; those operative files and
per-file notices govern current copies. Earlier grants are preserved.
No external legal review or public publication is claimed by this integration.

## Confirmed policy

- Attribution for original material controlled by the owner: sdkboi.
- Voluntary careware appeal; no compulsory donations or good deeds.
- People may use Cutglass for paid performances, commercial recordings,
  monetized videos and other creative work.
- Selling Cutglass or a fork, charging for access to it, and including it in
  paid software or hardware products requires sdkboi's separate permission.
- Shared derivatives must include corresponding source and carry the same
  source-sharing and software-commercialization restrictions.
- Private modifications need not be published merely because they exist.
- This is source-available software; the commercial restriction means it must
  not be represented as OSI-defined open source.

## Proposed public careware message

Cutglass is careware by sdkboi. If it brings you joy, please consider supporting
a charity you trust or doing something kind for someone. This request is
entirely voluntary and creates no license condition. Paid performances,
commercial recordings and monetized creative work are welcome. Selling the
software or bundling it into paid products requires separate permission.

## Proposed license text — version 1.0

Suggested identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0.
Do not apply this identifier until the scope and integration below are resolved.

### 1. Copyright and scope

Copyright (c) 2026 sdkboi. All rights not expressly granted are reserved.

“Covered Material” means original Cutglass code, documentation or artwork for
which sdkboi holds the necessary licensing rights and which is expressly marked
as subject to this license. “Derivative” means a modification or derivative
work of Covered Material to the extent recognized by applicable copyright law.
“Software” means Covered Material and its Derivatives, including source and
executable forms. Merely using the Software to create or process audio does
not make that audio a Derivative.

This license does not apply to third-party material identified under a separate
license, and grants no rights that sdkboi does not hold. Preserve the applicable
third-party copyright notices, licenses and permissions.

### 2. Permission

Subject to these conditions, you receive a worldwide, nonexclusive,
royalty-free license under sdkboi's applicable copyright to use, reproduce,
study, modify and distribute the Software, in source or executable form.

Your own contributions remain yours. You must possess the rights needed to
license any contributions you distribute under the terms required here.
This license does not assign another contributor's copyright to sdkboi.

### 3. Commercial use of creative output is allowed

You may use the Software in paid DJ sets, performances, studios, teaching,
commercial recording and production, monetized videos and streams, and other
professional or commercial creative activities. You may sell, license and
otherwise commercialize your audio, recordings and audiovisual output.

Such output is not subject to this license merely because the Software was
used to make it. These permissions do not convey rights to third-party samples,
recordings or other material you use.

### 4. Commercial exploitation of the Software is restricted

Without separate written permission from sdkboi, you must not:

- Sell, rent, sublicense for a fee, or charge for obtaining or accessing the
  Software, a copy, a modification or a fork, including paid hosted access.
- Supply the Software as part of a paid software product, subscription,
  commercial software bundle, or hardware product sold with the Software
  preinstalled or included as part of the purchase.
- Use a nominally free download, compulsory donation, membership, activation
  charge or other arrangement to evade those restrictions.

Using the Software on equipment you own for the activities allowed in section 3
is not prohibited bundling. Independently paid teaching or support is allowed
if it does not require purchasing access to the Software. Donations must be
optional, must not unlock software access or features, and must not purchase
an exemption from this license.

These restrictions apply only to Covered Material and its Derivatives. They
must not be imposed on independently licensed third-party components.

### 5. Source sharing and preservation of terms

Whenever you distribute the Software, modified or unmodified, provide its full
corresponding source to recipients at no charge, with the same version as the
distributed copy. Include the preferred form for modification, your changes,
required build and installation scripts, and information identifying and
obtaining required dependencies. Include editable artwork source where it is
part of Covered Material. Do not require disclosure of credentials, personal
recordings or unrelated confidential data.

For a public distribution, publish that source at a publicly accessible URL
without payment or registration while distributing the Software and for at
least three years after your final distribution of that version. For a private
transfer, give the source directly to every recipient. Recipients retain the
same redistribution rights under this license.

If you make a modified version available for others to use over a network,
provide those users with a clear, free means to obtain its corresponding
source under these same terms, whether or not you distribute an executable.

License the Covered Material in your distributed Derivatives, together with
your modifications to that material, under this exact license. Do not replace
these terms with a closed-source license, remove the source obligation, or
remove the commercial-software restrictions. Independently licensed components
retain their own licenses and obligations. This condition cannot authorize a
combination that violates those licenses.

Preserve this license and applicable attribution, including sdkboi's copyright
notice. Clearly identify substantive modifications and their authors. Do not
suggest that sdkboi endorses your fork or product. Independently created works
that are not Derivatives do not become Covered Material merely through
aggregation or ordinary use of the Software.

### 6. Careware request

Please consider supporting a charity you trust or doing something kind for
someone if the Software is useful to you. This is a voluntary request, not a
legal condition, fee, reporting duty or prerequisite for exercising permission.

### 7. Earlier licenses and separate permissions

This license does not withdraw permissions already granted for earlier copies
under MIT, GPL or any other license. A recipient may continue exercising those
permissions subject to their original conditions. This license cannot prevent
someone from using or commercially distributing an earlier version where its
existing license permits that activity.

sdkboi may offer separate permissions for rights sdkboi controls. Such permission
does not alter independently licensed third-party rights. No rights to
third-party trademarks or endorsement are granted. A later license version
does not automatically replace this version for an existing copy.

### 8. Warranty, liability and termination

To the extent permitted by applicable law, the Software is provided “AS IS”,
without warranties of any kind, express or implied, including merchantability,
fitness for a particular purpose and noninfringement. To that extent, authors
and copyright holders are not liable for claims, damages or other liability
arising from the Software or its use, whether in contract, tort or otherwise.
Nothing here excludes liability that applicable law does not allow excluding.

The permissions granted here terminate upon material breach of these conditions.
Termination does not cancel rights granted by another applicable license or
require recipients who remain compliant to surrender their own permissions.

## Repository integration still required

The existing notices describe original application code as MIT and the combined
source distribution as GPL-3.0-or-later. Existing SPDX identifiers and license
grants remain operative. A second, contradictory file cannot simply override
those grants.

Inspection found GPL notices on build/install tooling, including tools/bundle.py,
tools/build-decoder.py, tools/configure-build-apt.sh and Dockerfile. Application
files examined carry MIT identifiers; app/display.py and app/encoder_response.py
have explicitly recorded external provenance. The source-built FFmpeg tools
have separate LGPL terms. This is an initial source/provenance inspection, not
a complete copyright or dependency clearance.

Before activating this proposal for a future release:

1. Inventory original material that sdkboi can relicense; retain external MIT,
   GPL and LGPL notices and any corresponding-source obligations.
2. Establish/document whether the GPL build/install programs are independent
   components in an aggregate. Do not claim that a blanket noncommercial license
   covers the GPL programs, and do not assume that merely shipping GPL build
   tools makes all independently authored application code GPL.
3. Reconcile LICENSE, NOTICES.md, per-file identifiers, generated-header license
   templates, artwork provenance, packaging checks and exported license files
   in one deliberate change. Preserve prior released permissions explicitly.
4. Check that release/install/source-export packaging keeps these boundaries
   clear. Do not represent an MIT-marked copy as commercially restricted.
5. Obtain legal review of the custom terms, particularly the distribution,
   network-use, bundling and source-availability clauses, before publication.

This draft was added separately because application, documentation, build and
source-lock files currently contain ongoing work. No existing source, notices,
source lock, Git index, installed application or hardware configuration was
changed for this proposal.
