# Thomas Book Project Rules

## Project Layout

Create or update:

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

The project should compile with XeLaTeX.

## Main File

Use:

```latex
\documentclass[nofonts,nohyper,nobib]{tufte-book}
\newcommand{\BookLanguage}{chinese}
\usepackage{Thomas-Tufte-bilingual-book}
\SetBookFontScheme{tufte}
\SetBookLanguage{\BookLanguage}
\OUCSetPalette{0}
```

Then set course metadata and include generated chapters under `\mainmatter`.

## Manifest

`conversion_manifest.json` records:

- source path
- extracted source Markdown path
- chapter path
- source file type
- conversion status
- creation timestamp
- template source

Use status values deliberately:

- `needs_gpt_textbook_rewrite`: deterministic extraction/scaffolding is complete, but the chapter is not final.
- `textbook_reconstructed`: GPT has rewritten the chapter from visual and textual evidence into textbook form.
- `validated`: the chapter passed `scripts/quality_gate.py` and LaTeX compilation.

Do not call OCR-derived placeholder chapters "converted" or "final".

## Append Behavior

When appending:

- Preserve existing chapters unless the user asks to regenerate.
- Add new chapter files using the next available numeric prefix.
- Regenerate only the chapter input block in `main.tex`.
- Keep relative paths in LaTeX: `\input{chapters/NN_slug}`.
- If appended chapters are placeholders, keep their manifest status as `needs_gpt_textbook_rewrite` until GPT reconstructs and validates them.

## Finalization

A project is final only after:

1. each chapter is reconstructed as textbook prose;
2. source-layout artifacts are removed;
3. definitions/results/examples/proofs/solutions use semantic Thomas environments;
4. tables are real LaTeX tables;
5. exercises have complete solutions;
6. `scripts/quality_gate.py project/` passes;
7. `latexmk -xelatex main.tex` succeeds.

## Safety

- Never delete existing source files.
- If replacing a generated chapter is required, write the new file directly to the exact target path only when the user asked to regenerate.
- If a bulk cleanup seems useful, stop and ask the user to do it manually.
