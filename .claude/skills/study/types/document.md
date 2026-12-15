# Guide: document (.md, .pdf, .docx)

1. **Read:**
   - `.md`: Read it directly.
   - `.pdf`: `pdftotext -layout` for text; for diagrams, use the `anthropic-skills:pdf` skill or read the pages as images.
   - `.docx`: the `anthropic-skills:docx` skill.
2. **Move the original** from the inbox to `projects/<slug>/sources/`. For PDF or DOCX, also save the extracted text in `sources/source.md`.
3. **References:** use `§<section>` or `p.<page>`.
4. **The owner's own note** (a .md they wrote, not an external source): the study can be their file, improved. Ask first whether they prefer to keep their text intact in `sources/` and write the study separately.
5. **Language:** if the document is in Portuguese, the study is still written in English; quote the original only where the exact wording matters.
