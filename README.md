# Thomas-Latex-Trans

Thomas-Latex-Trans is a Codex skill for reconstructing PDF/PPT/PPTX/DOC-style lecture materials into professionally written Thomas-Tufte-Style-Book-Template LaTeX book projects.

This is not an OCR-to-LaTeX transcription tool. Its core purpose is textbook reconstruction: understand the educational content, rewrite it into coherent academic prose, rebuild formulas and tables, and use the semantic environments provided by the Thomas book template.

## What It Does

- Creates or updates a Thomas-Tufte-style LaTeX book project.
- Scans PDF/PPT/PPTX/DOC/DOCX source files in stable course order.
- Keeps faithful source extracts in `sources/*.source.md`.
- Creates chapter scaffolds and manifest entries.
- Guides GPT-based textbook reconstruction from visual and textual evidence.
- Validates final chapters with a quality gate.
- Supports appending later source files as new chapters.

## What It Does Not Do

- It does not treat OCR output as final prose.
- It does not copy slide text into chapters.
- It does not accept page-by-page or slide-by-slide structure as final output.
- It does not flatten tables into paragraphs.
- It does not leave exercises without worked solutions.

## Repository Layout

```text
Thomas-Latex-Trans/
├── SKILL.md
├── references/
│   ├── book-project.md
│   ├── textbook-reconstruction.md
│   └── thomas-format.md
├── scripts/
│   ├── build_project.py
│   ├── convert_to_book.py
│   ├── quality_gate.py
│   └── scan_sources.py
├── examples/
│   └── build_rebuilt_smi_books.py
├── README.md
├── INSTALL.md
├── LICENSE
└── .gitignore
```

## Installation

Clone the repository into a Codex skills directory:

```bash
git clone https://github.com/<your-user>/Thomas-Latex-Trans.git ~/.agents/skills/Thomas-Latex-Trans
```

Or copy the repository directory into any Codex skill search path. The skill entry point is `SKILL.md`.

## Dependencies

Required:

- Python 3.10+
- `pypdf`
- A local copy of the Thomas-Tufte bilingual book template, especially `Thomas-Tufte-bilingual-book.sty`

Recommended for final book validation:

- TeX Live or MacTeX
- `latexmk`
- XeLaTeX

Optional extraction tools:

- Marker (`marker_single`) for richer PDF/PPT/DOC extraction
- PDF rendering tools or multimodal inspection workflows for visual formula/table reconstruction

## Basic Workflow

Create a scaffold project from one PDF or a directory:

```bash
python scripts/convert_to_book.py /path/to/source-or-directory \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --title "Book Title" \
  --author "Author" \
  --publisher "Publisher" \
  --date "Date"
```

Append a later source:

```bash
python scripts/convert_to_book.py /path/to/new.pdf \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --append
```

Then rewrite each placeholder chapter using GPT visual understanding and the rules in:

- `references/textbook-reconstruction.md`
- `references/thomas-format.md`
- `references/book-project.md`

Validate final chapters:

```bash
python scripts/quality_gate.py /path/to/output-book
```

Compile:

```bash
cd /path/to/output-book
latexmk -xelatex main.tex
```

## Quality Standard

A final chapter should read like university lecture notes or a textbook chapter. It must:

- have logical academic sections;
- introduce notation before use;
- use `De`, `The`, `Pro`, `Le`, `Co`, `Exa`, `Rmk`, `Proof`, and `Sol` where appropriate;
- reconstruct formulas manually in valid LaTeX;
- reconstruct tables as `table` + `tabular` with `booktabs`;
- convert assignments/exercises into examples with complete solutions;
- remove presentation artifacts such as "Thank You", due dates, upload instructions, and page navigation text.

## Notes

The `examples/build_rebuilt_smi_books.py` file is a course-specific example used to generate a Statistical Modelling and Inference book from a local set of course PDFs. It is included as a pattern, not as a generic converter.
