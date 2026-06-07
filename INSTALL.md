# Installation

## Install as a Codex Skill

Clone this repository into a Codex skill directory:

```bash
git clone https://github.com/<your-user>/Thomas-Latex-Trans.git ~/.agents/skills/Thomas-Latex-Trans
```

The skill is ready when `SKILL.md` is at:

```text
~/.agents/skills/Thomas-Latex-Trans/SKILL.md
```

## Python Dependencies

Install `pypdf` if it is not already available:

```bash
python3 -m pip install pypdf
```

Marker is optional but useful for richer extraction from PDFs, slides, and documents.

## LaTeX Dependencies

To compile generated projects, install a TeX distribution with XeLaTeX and latexmk, such as MacTeX or TeX Live.

Generated projects expect a Thomas-Tufte bilingual book template file:

```text
Thomas-Tufte-bilingual-book.sty
```

Pass the template directory to scripts using `--template-dir`.

## Smoke Test

Run:

```bash
python scripts/scan_sources.py /path/to/source-directory --pretty
python scripts/quality_gate.py /path/to/book-project
```

If final chapters are still placeholders, `quality_gate.py` should fail. That is expected until GPT textbook reconstruction has been completed.
