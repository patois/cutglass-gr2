# Cutglass development

Read the [roadmap](ROADMAP.md) for priorities, the last verified installation
and open acceptance work. Keep this file short. Update the relevant topic
guide in the same task when the owner changes a preference. Replace obsolete
instructions and leave the history in Git.

## Working rules

- Keep commits local. Never push without explicit approval for that push.
- Never remount the stock overlay, lower root or boot filesystem writable or
  bypass the restriction with overlayroot-chroot or equivalent. Use writable
  app/data storage only. Never install builder dependencies on the instrument.
- Preserve recordings, preferences, app ID, data paths and launcher metadata.
  Do not make operational backups on the instrument unless explicitly requested.
  Restore isolated owner data after testing. Preferences autosave.
  **Shift+Settings exports audio.**
- Keep credentials, private infrastructure, operational helpers and personal
  captures outside the repository, reports and releases. Use synthetic fixtures.
- Use IDA MCP directly for reverse engineering. Never use REA.
  Record reusable hardware findings with firmware, evidence and limits in
  `../grainbrick-gr2/docs/GR2_INTERNALS_REFERENCE.txt`. Locate a moved sibling
  copy before creating another.
- Use the physical GR-2 for requested instrument tests. A preview request
  grants no device access. Separate host checks, scripted device checks,
  physical measurements and hands-on acceptance. Software checks alone
  establish neither hardware behavior nor fidelity.

## Read before changing a subsystem

Follow these requirements for the affected areas. Verify behavior against
the current implementation and tests. Historical observations never override
current instructions.

- **Controls and Settings** — [control reference](CONTROLS.md) and
  [interaction rules](docs/development/interaction.md). Preserve independent
  contacts, press-time ownership, launcher recovery and shared Master/Phones.
  Never ask for a PLAY + PRESET recovery check.
- **Audio, scratch, sources and timing** — [runtime rules](docs/development/runtime.md),
  [technical reference](REFERENCE.md), [model](MODEL.md) and
  [scratch engineering](SCRATCH_ENGINEERING.md). Protect uninterrupted
  audio. Never hide defects with surface noise or wear.
- **Display, artwork and performance** — [design rules](docs/development/artwork.md)
  and [runtime rules](docs/development/runtime.md). Record reusable scheme
  preferences in the design guide. Preserve each deck’s vinyl color, the
  global black override, shared grooves and calibrated touch geometry.
  Show browser concepts and obtain owner approval before implementing new schemes.
- **Device work** — follow [diagnostic storage](BUILDING.md#physical-diagnostic-storage).
  Use only `/media/internal/apps/cutglass-gr2/data/work/<task>/` with
  `staging/`, `captures/` and `diagnostics/`. Runtime files use `work/runtime/`.
  Clean up completed task files. Preserve installed releases and restore
  uniquely saved recordings before cleaning any older isolated data.

## Finish every task

1. Run relevant checks. For control, modal, navigation, focus or gesture changes,
   update [CONTROLS.md](CONTROLS.md), `app/control_guide.py`, their checks,
   [README](README.md) and affected [manual](docs/manual/MANUAL.md) content together.
2. Update [ROADMAP.md](ROADMAP.md) even for documentation-only tasks. Give
   scope, implementation and validation status, limitations and the next step.
   Reconcile installed-build claims. Put detailed dated evidence in
   [VALIDATION.md](VALIDATION.md). Keep HANDOFF.md a redirect.
3. Refresh `python3 tools/lock-source.py`, verify the lock and run
   `git diff --check`. Commit completed task changes locally after checks pass.
   Preserve unrelated edits. Exclude generated binaries, downloads, caches
   and personal data.
4. Follow [BUILDING.md](BUILDING.md) and [RELEASE.md](RELEASE.md) for builds
   and releases. Use the pinned native Debian 12 ARM64 build and required
   validation before packaging. Export corresponding source from the committed
   revision with licenses and build files.
