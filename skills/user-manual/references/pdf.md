# PDF production

Use a dedicated authoring environment, never install PDF dependencies on the
target instrument. `scripts/manual_pdf.py` uses ReportLab and markdown-it-py;
PyMuPDF renders pages for inspection and checks searchable text/geometry.
Pin the versions in the consuming project's authoring requirements.

Run the generator with `--manual`, optional `--appendix`, `--output` and
`--revision`. Images resolve relative to each Markdown file. The document uses
A4, embedded package fonts, repeatable margins, table header repetition,
contents, PDF outline bookmarks and page footers. Short command blocks wrap.
Generate with deterministic PDF metadata; revision/provenance belongs in text.
The bundled font's missing one-third and arrow symbols are spelled out as
`1/3` and `->`; unknown unsupported characters stop generation instead of
silently producing boxes. Choose an appropriately licensed font for additional
scripts/languages and retain its corresponding licensing.

Render every page to PNG using PyMuPDF at 110–150 DPI. Make contact sheets for
overall review and inspect dense/screenshot pages individually at readable size.
Check text extraction, contents page numbers, links, outline, margins, table
splits and image proportions. Do not claim inspection if only generation passed.
Keep generated PDFs/renders in ignored output storage; preserve editable source,
source screenshots, evidence and generation scripts in the source export.
