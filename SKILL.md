---
name: Thomas-Latex-Trans
description: Reconstruct PDF, PPT, PPTX, DOC-style lecture notes, slide decks, worksheets, or handouts into professionally written Thomas-Tufte-Style-Book-Template compatible LaTeX textbook chapters and book projects. Use this skill when the user asks to turn teaching files into Thomas-Latex-Book chapters, append new sources as book chapters, or convert course material into Thomas-Tufte bilingual book format. This skill is for textbook reconstruction, not slide transcription or OCR-to-LaTeX conversion.
---

# Thomas-Latex-Trans

Use this skill to reconstruct source documents into a complete Thomas-Latex-Book project or to append new sources to an existing project.

The target template is Thomas Shang's Tufte-style book template:
`Hatsuyuki017/Thomas-Tufte-Style-Book-Template`.

## Non-Negotiable Objective

The output must read like a professionally authored university textbook or lecture-note chapter. It must not read like lecture slides, OCR output, presentation notes, page-by-page transcription, or lightly edited PDF text.

The workflow is:

1. understand the educational content visually and structurally;
2. reconstruct the content as a coherent textbook chapter;
3. use Thomas template semantic environments aggressively and correctly;
4. validate the chapter before accepting it as final.

OCR or Marker output is only auxiliary source evidence. It is never the primary authoring method for the final chapter.

## Workflow

1. Identify the source files:
   - Accept `.pdf`, `.ppt`, `.pptx`, `.doc`, `.docx`, or already extracted `.md` / `.tex`.
   - For a directory request, scan only the requested directory root unless the user asks for recursive scanning.
   - Keep a stable course order using week/lecture numbers when present.
2. Prepare source evidence:
   - Prefer existing high-quality source Markdown or LaTeX when present.
   - Otherwise use Marker (`marker_single` / `marker`) for PDF/PPTX/DOCX extraction.
   - Render PDF/slides/pages to images when visual structure, formulas, tables, charts, or diagrams are present.
   - Keep source extracts in `sources/*.source.md` as faithful evidence, not final prose.
3. Reconstruct each chapter:
   - Follow `references/thomas-format.md`.
   - For slide-like or OCR-like material, also read `references/textbook-reconstruction.md`.
   - GPT visual understanding has priority over OCR. Use OCR only to cross-check details.
   - Create final chapter files under `chapters/NN_slug.tex` only after rewriting the material into complete academic prose with correct formulas, tables, examples, proofs, and solutions.
4. Create or update the book project:
   - Follow `references/book-project.md`.
   - Use `scripts/convert_to_book.py` to scaffold the project, extract source records, append manifest entries, and create rewrite placeholders. Its default output is not final chapter prose.
   - Use `scripts/build_project.py` only when chapter `.tex` files already exist and need to be assembled into a project.
5. Validate:
   - Chapter files must not contain a document preamble.
   - Theorem-like environments must keep both title and label arguments.
   - Run `scripts/quality_gate.py /path/to/project` before treating a book as final.
   - Compile with `latexmk -xelatex main.tex` when TeX is available.

## First Use vs Later Use

First use creates a complete project:

```text
project/
├── main.tex
├── Thomas-Tufte-bilingual-book.sty
├── chapters/
├── sources/
├── assets/
├── conversion_manifest.json
└── README.md
```

Later use appends chapter files to `chapters/`, adds source extracts to `sources/`, updates `conversion_manifest.json`, and regenerates the `\input{chapters/...}` block in `main.tex`.

## Commands

Create a new book project and source records from one PDF or a directory of PDFs/PPTs:

```bash
python Thomas-Latex-Trans/scripts/convert_to_book.py /path/to/source-or-directory \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --title "Book Title" \
  --author "Author" \
  --publisher "Publisher" \
  --date "Date"
```

Then rewrite each placeholder chapter using GPT visual understanding and the reconstruction rules. The deterministic script intentionally does not create final textbook prose from OCR.

Append later sources to the same project:

```bash
python Thomas-Latex-Trans/scripts/convert_to_book.py /path/to/new.pdf \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --append
```

Validate final chapters:

```bash
python Thomas-Latex-Trans/scripts/quality_gate.py /path/to/output-book
```

Assemble pre-existing chapter files:

```bash
python Thomas-Latex-Trans/scripts/build_project.py \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --chapters-dir /path/to/chapter-tex \
  --sources-dir /path/to/source-md
```

`scripts/generate_smi_chapters.py` is a course-specific helper for the local Statistical Modelling and Inference materials; do not use it as the generic conversion path.

## Output Rules

- Do not delete source PDFs/PPTs or older conversion outputs.
- If a target project directory exists, create a timestamped sibling unless the user explicitly asks to update it.
- Do not use recursive or bulk deletion commands.
- Do not write a chapter as a standalone article.
- Do not copy slide text directly except for exact problem statements, formal hypotheses, or named results where precision requires it.
- Remove presentation artifacts such as "Thank You", "Questions?", due dates, upload instructions, navigation pages, and contact slides.
- Do not summarize away mathematical content. Preserve educational meaning, assumptions, formulas, problem data, and logical order while rewriting into coherent book prose.
- Reconstruct tables as LaTeX `table` + `tabular` with `booktabs`; never flatten them into paragraphs.
- Convert assignments, quizzes, tutorials, exercises, and practice problems into `Exa` plus complete `Sol`; remove administrative metadata.
- Independently rebuild all formulas in correct LaTeX and standardize notation throughout the chapter.
