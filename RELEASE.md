# Release engineering and acceptance

Item 11 has a repeatable local audit that complements the required native source
build. Engineering checks do not mark the instrument accepted. Source, generated
artifacts and physical/owner evidence have separate identities and scopes.
The installed release, current source-built candidate and pending physical
validation remain recorded in ROADMAP.md. Building/auditing does not install a runtime.

## Build and validate

Use the native Debian 12 ARM64 environment and pinned inputs in [BUILDING.md](BUILDING.md).
Run the normal build and required gates. Reserve `--curvature-review` for
[historical renderer comparisons](docs/development/rendering-studies.md).
Record source revision, build provenance and package identity. A packaging
reproducibility check alone does not reproduce compilation.

For host control/workflow checks with prepared source-derived artwork:

```sh
python3 tools/prepare-theme-art.py --output build/release-theme-art
CUTGLASS_THEME_ART_PATH=build/release-theme-art python3 -m unittest discover -s tests
python3 tools/check-licenses.py
git diff --check
```

The required clean native build remains the release gate for runtime changes.
Host suites do not replace it. Build the manual with its dedicated authoring
environment and inspect every page as described in docs/manual/AUTHORING.md.
An accepted default profile and physically verified quick start remain explicit
acceptance gates; provisional documentation can be reviewed and exported now.

## Commit and export corresponding source

Update ROADMAP.md and VALIDATION.md with checks actually run and any pending
gates. Regenerate `python3 tools/lock-source.py`, check it, then commit only
current-task source. `tools/export-source.py` refuses a dirty checkout so an
uncommitted source file cannot silently disappear from the export.

```sh
python3 tools/export-source.py
python3 tools/release-audit.py --source dist/cutglass-gr2-source.tar.gz --output dist/release-source-audit.json
python3 tools/release-audit.py --bundle dist/cutglass-gr2.tar.gz --output dist/release-runtime-audit.json
```

The source audit requires exact committed HEAD contents, rejects generated
runtime/data/cache members, and checks corresponding licenses/build files,
manual source, profile and reusable skill. The source export includes no PDF,
runtime binary, model weights, downloaded dependency or container image.
Recipients build their own artifacts and regenerate the PDF from editable source.

The supplied-runtime audit verifies manifest/checksums, installs/reinstalls it
into temporary local storage, preserves synthetic recording/preference and
custom launcher metadata sentinels, and repacks its exact runtime inputs twice.
Both archives must be byte-identical with the same bundle identity. Modules
present under app/ must match their supplied-runtime hashes. This audits the
supplied package; it does not claim a fresh native compilation, on-device install,
different-version upgrade, physical audio or hardware acceptance. Different-version
upgrade behavior and malformed/archive rejection also have existing unit gates.
Reports are generated outside source commits and contain no user data or paths.

## Installer and rollback

Follow BUILDING.md to verify before installing into the existing marked app
directory. Close the app first, preserve data/userdata/custom launcher metadata,
and retain immutable releases. No OS filesystem is remounted. Keep all physical
staging/captures/diagnostics in the dedicated app-data work folder and clean
completed task files. Never create operational data backups as part of this audit.

For rollback, close the app and atomically repoint current to a verified retained
release within the same app directory; reopen via the launcher. Keep the same app
ID, entry and saved data. Do not delete the retained comparison release or copy
old preferences over newer deliberate changes. Reopening/data-preservation on
the physical instrument must be recorded separately from local fixture checks.

## Release status

The audit always reports `release_accepted: false` while these gates remain open:
delivered-output listening and scratch feel, complete physical touch latency,
LIVE USB receiver reliability, full-capacity/sustained load, manual controls/
detent/default-profile acceptance and the manual's physical walkthrough. Item 11
is implemented as engineering tooling and documentation, not closed as overall
product acceptance. USB independent cueing exists but has unsynchronized-output
latency and unresolved LIVE capture reliability limits; onboarding states them.
Use ROADMAP.md to track actual acceptance; do not turn a green local report into
a release-approval claim.

## Runtime distribution

For a redistributable runtime, verify the bundle against the same revision
as its installer and corresponding source. Include checksums, required
notices and dependency sources. Follow [licensing](LICENSING.md) and
[component notices](NOTICES.md). Keep generated binaries out of source
commits. Never distribute builder images. See the [Beta 2 audit](VALIDATION.md#beta-2-binary-publication)
for the manually added assets.

## GitHub releases

Before tagging, update VERSION and RELEASE_NOTES.md together. Regenerate
sources.sha256, run the checks above and commit. Keep commits local unless the owner explicitly approves the push.
After approval, push the reviewed commit and annotated tag together from
a clean main branch.

```sh
tag="v$(cat VERSION)"
git tag -a "$tag" -m "Cutglass $tag"
git push --atomic origin main "refs/tags/$tag"
```

The tag workflow accepts vMAJOR.MINOR.PATCH and optional -alpha.N, -beta.N
or -rc.N suffixes starting at 1. It checks the source lock, runs host tests,
audits the export and attaches the source archive and checksum.
Pushing v0.3.0-beta.1 publishes that beta immediately after checks pass and
keeps it out of Latest. All other versions create review drafts.
Suffixed versions set the pre-release flag. The workflow needs Actions enabled
and contents write access for the repository token. Review the draft, attached
files and outstanding acceptance checks before publishing. The workflow does
not perform a native build or certify physical behavior. For a failed run,
check Actions and any existing draft before retrying. Use a fresh version for
changed source and leave existing published tags in place.
