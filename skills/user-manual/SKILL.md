---
name: user-manual
description: Write or maintain a task-oriented application manual with a quick start, verified control reference, annotated screens, editable source and an inspected searchable PDF.
---

# User manual

Keep the manual focused on the person's tasks. Inspect the application's current
UI, handlers, defaults, persistence and existing control reference before drafting.
Use the outline in [assets/manual-template.md](assets/manual-template.md) and
the [style and evidence rules](references/style.md) as a starting point.
Do not carry an example application's mappings or hardware assumptions into a new manual.

Establish a matching application revision and record source hashes for captured
screens. Mark software-rendered examples and synthetic content. Never describe
them as physical-device evidence. Keep personal files, paths, credentials and
operational infrastructure out of screenshots and exports. Use existing
authorization for device access; a writing request does not override an explicit
device-access restriction.

Start with a short first-use walkthrough, then common tasks, settings/tradeoffs,
troubleshooting and the complete reference. Separate user instructions from
build/developer documentation. Explain defaults, scope, modal overrides,
confirmation/cancellation and side effects at the point of use. Preserve
existing preferences; distinguish recommended choices from accepted measurements.

Use the [PDF workflow](references/pdf.md) to generate contents, bookmarks, page
numbers and searchable text from editable Markdown. The bundled
`scripts/manual_pdf.py` accepts a manual and optional authoritative appendix;
it avoids maintaining a second copy of the complete reference. Inspect every
rendered page and fix clipped text, small labels, broken tables and annotations.
Automated geometry checks supplement visual inspection.

Deliver source, reproducible generation instructions and PDF. Record verification
scope and remaining acceptance separately. On changes to controls, defaults,
menus or workflows, update the affected chapters, screens and reference in the
same task, regenerate the PDF and inspect affected pages. Do not mark physical
walkthrough, sound, latency or feel accepted without corresponding evidence.
