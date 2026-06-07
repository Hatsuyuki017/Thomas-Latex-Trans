#!/usr/bin/env python3
"""Scaffold a Thomas-Latex-Book project from PDF/PPT-style sources.

This script extracts source evidence and creates rewrite placeholders. Final
chapters must be authored by GPT using the skill's textbook reconstruction rules.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    from pypdf import PdfReader
except Exception:  # pragma: no cover
    PdfReader = None

SOURCE_EXTENSIONS = {".pdf", ".ppt", ".pptx", ".doc", ".docx", ".md", ".tex"}
FORBIDDEN_CHAPTER_PATTERNS = (
    "\\documentclass",
    "\\usepackage",
    "\\geometry",
    "\\title",
    "\\author",
    "\\date",
    "\\begin{document}",
    "\\end{document}",
)


def slugify(text: str) -> str:
    text = text.replace("&", " and ")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text)
    return re.sub(r"_+", "_", text).strip("_") or "chapter"


def sort_key(path: Path) -> tuple[int, int, int, str]:
    name = path.stem.lower()
    intro = 0 if "intro" in name or "introduction" in name else 1
    week = re.search(r"week\s*(\d+)", name)
    lecture = re.search(r"lecture\s*(\d+)|\bl\s*(\d+)", name)
    week_no = int(week.group(1)) if week else 999
    lecture_no = int(next(g for g in lecture.groups() if g)) if lecture else 999
    return intro, week_no, lecture_no, name


def unique_project_dir(base: Path) -> Path:
    if not base.exists():
        return base
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return base.with_name(f"{base.name}-{stamp}")


def scan_inputs(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path] if input_path.suffix.lower() in SOURCE_EXTENSIONS else []
    files = [
        path
        for path in input_path.iterdir()
        if path.is_file() and path.suffix.lower() in SOURCE_EXTENSIONS
    ]
    return sorted(files, key=sort_key)


def latex_escape(text: str) -> str:
    text = text.replace("\\", r"\textbackslash{}")
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "^": r"\textasciicircum{}",
        "~": r"\textasciitilde{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def normalize_text(text: str) -> str:
    replacements = {
        "\u00a0": " ",
        "−": "-",
        "–": "-",
        "—": "-",
        "…": "...",
        "•": "-",
        "●": "-",
        "⚫": "-",
        "✓": "check",
        "≠": "!=",
        "≤": "<=",
        "≥": ">=",
        "∞": "infinity",
        "⇒": "=>",
        "⋅": ".",
        "ℒ": "L",
        "ℙ": "P",
        "∏": "prod",
        "Δ": "Delta",
        "μ": "mu",
        "σ": "sigma",
        "θ": "theta",
        "β": "beta",
        "α": "alpha",
        "χ": "chi",
        "ε": "epsilon",
        "ρ": "rho",
        "λ": "lambda",
        "መ": "hat",
        "ҧ": "bar",
        "ˆ": "hat",
        "ഥ": "bar",
        "ො": "hat",
        "෠": "hat",
        "ෝ": "hat",
        "ሜ": "bar",
        "ǉ": "bar",
        "ത": "bar",
        "ധ": "hat",
        "Ƹ": "E",
        "ℎ": "h",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"[\U0001D400-\U0001D7FF]", "", text)
    return text


def extract_pdf(path: Path) -> str:
    if PdfReader is None:
        raise RuntimeError("pypdf is not available; install pypdf or provide .md/.tex input")
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        pages.append(f"## Page {index}\n\n{page_text.strip()}")
    return "\n\n".join(pages).strip()


def extract_with_marker(path: Path, output_dir: Path) -> str:
    marker = shutil.which("marker_single")
    if not marker:
        return ""
    output_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [marker, str(path), "--output_dir", str(output_dir), "--output_format", "markdown"],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    candidates = sorted(output_dir.rglob("*.md"))
    return candidates[0].read_text(encoding="utf-8") if candidates else ""


def extract_source(path: Path, scratch_dir: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".md", ".tex"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        return extract_pdf(path)
    marker_text = extract_with_marker(path, scratch_dir / slugify(path.stem))
    if marker_text:
        return marker_text
    raise RuntimeError(f"Cannot extract {path.name}; Marker is required for {suffix}")


def title_from_source(path: Path, text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip("# ").strip()
        if stripped and not stripped.lower().startswith("page "):
            return stripped[:90]
    return path.stem.replace("_", " ")


def source_excerpt(markdown: str, max_lines: int = 18) -> list[str]:
    lines: list[str] = []
    for raw in normalize_text(markdown).splitlines():
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#+\s*Page\s+\d+", line, re.IGNORECASE):
            continue
        lines.append(line)
        if len(lines) >= max_lines:
            break
    return lines


def source_to_chapter(path: Path, markdown: str, title: str | None = None) -> str:
    """Create a non-final rewrite placeholder.

    The previous implementation converted OCR lines into LaTeX directly, which
    produced slide-like chapters. The skill now requires GPT-authored textbook
    reconstruction from visual evidence, so deterministic output is deliberately
    marked as not final.
    """
    chapter_title = title or title_from_source(path, markdown)
    excerpt = source_excerpt(markdown)
    excerpt_lines = "\n".join(f"% - {latex_escape(line[:160])}" for line in excerpt)
    if not excerpt_lines:
        excerpt_lines = "% - No reliable text was extracted. Render and inspect the source visually."
    return f"""% TODO: GPT_TEXTBOOK_REWRITE_REQUIRED
% Source file: {latex_escape(path.name)}
% This placeholder is not final. Rewrite this chapter from visual source evidence
% following Thomas-Latex-Trans/references/textbook-reconstruction.md.
% Source evidence excerpt:
{excerpt_lines}

\\chapter{{{latex_escape(chapter_title)}}}

\\section{{Textbook Reconstruction Required}}

This chapter is a scaffold generated from source evidence. Replace this section with a professionally written textbook-style reconstruction before compiling the final book.
"""


def patch_style_fonts(style_path: Path) -> None:
    text = style_path.read_text(encoding="utf-8")
    block = (
        "\\newcommand{\\book@setcjkfonts}{%\n"
        "  \\setCJKmainfont[AutoFakeBold=2,AutoFakeSlant=0.2]{Songti SC}%\n"
        "  \\setCJKsansfont[AutoFakeBold=2]{Songti SC}%\n"
        "  \\setCJKmonofont{Courier New}%\n"
        "  \\setCJKfamilyfont{bookkai}{Songti SC}%\n"
        "  \\def\\book@hasKai{1}%\n"
        "}\n\n"
    )
    text = re.sub(
        r"\\newcommand\{\\book@setcjkfonts\}\{.*?\\newcommand\{\\book@applynames\}",
        lambda _match: block + "\\newcommand{\\book@applynames}",
        text,
        flags=re.DOTALL,
    )
    style_path.write_text(text, encoding="utf-8")


def ensure_project(project_dir: Path, template_dir: Path, metadata: dict[str, str], update: bool) -> Path:
    if project_dir.exists():
        if not update:
            project_dir = unique_project_dir(project_dir)
            project_dir.mkdir(parents=True)
            (project_dir / "chapters").mkdir()
            (project_dir / "sources").mkdir()
            (project_dir / "assets").mkdir()
            style_src = template_dir.parent.parent / "Thomas-Tufte-bilingual-book.sty"
            if not style_src.exists():
                style_src = template_dir / "Thomas-Tufte-bilingual-book.sty"
            shutil.copy2(style_src, project_dir / "Thomas-Tufte-bilingual-book.sty")
            patch_style_fonts(project_dir / "Thomas-Tufte-bilingual-book.sty")
            bib_src = template_dir.parent.parent / "sample-handout.bib"
            if bib_src.exists():
                shutil.copy2(bib_src, project_dir / "sample-handout.bib")
            write_manifest(project_dir, [])
    else:
        project_dir.mkdir(parents=True)
        (project_dir / "chapters").mkdir()
        (project_dir / "sources").mkdir()
        (project_dir / "assets").mkdir()
        style_src = template_dir.parent.parent / "Thomas-Tufte-bilingual-book.sty"
        if not style_src.exists():
            style_src = template_dir / "Thomas-Tufte-bilingual-book.sty"
        shutil.copy2(style_src, project_dir / "Thomas-Tufte-bilingual-book.sty")
        patch_style_fonts(project_dir / "Thomas-Tufte-bilingual-book.sty")
        bib_src = template_dir.parent.parent / "sample-handout.bib"
        if bib_src.exists():
            shutil.copy2(bib_src, project_dir / "sample-handout.bib")
        write_manifest(project_dir, [])
    write_main(project_dir, metadata)
    return project_dir


def read_manifest(project_dir: Path) -> list[dict]:
    path = project_dir / "conversion_manifest.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8")).get("chapters", [])


def write_manifest(project_dir: Path, chapters: list[dict]) -> None:
    manifest = {
        "created_or_updated_at": datetime.now().isoformat(timespec="seconds"),
        "project": str(project_dir.resolve()),
        "chapter_count": len(chapters),
        "chapters": chapters,
    }
    (project_dir / "conversion_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_main(project_dir: Path, metadata: dict[str, str]) -> None:
    chapters = read_manifest(project_dir)
    inputs = "\n".join(
        f"% {item['index']:02d}: {latex_escape(item['source_name'])}\n"
        f"\\input{{{item['chapter_input']}}}\n"
        for item in chapters
    )
    main = rf"""% Auto-generated by Thomas-Latex-Trans. Compile with XeLaTeX.
\documentclass[nofonts,nohyper,nobib]{{tufte-book}}
\newcommand{{\BookLanguage}}{{chinese}}
\usepackage{{Thomas-Tufte-bilingual-book}}
\SetBookFontScheme{{tufte}}
\SetBookLanguage{{\BookLanguage}}
\OUCSetPalette{{0}}

\title{{{latex_escape(metadata['title'])}}}
\date{{{latex_escape(metadata['date'])}}}
\author{{{latex_escape(metadata['author'])}}}
\publisher{{{latex_escape(metadata['publisher'])}}}

\begin{{document}}
\frontmatter
\maketitle
\tableofcontents
\mainmatter
\part{{{latex_escape(metadata['part'])}}}
{inputs}
\backmatter
\printindex
\end{{document}}
"""
    (project_dir / "main.tex").write_text(main, encoding="utf-8")
    (project_dir / "README.md").write_text(
        f"# {metadata['title']}\n\nCompile with `latexmk -xelatex main.tex`.\n",
        encoding="utf-8",
    )


def validate_chapter(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors = [f"{path.name}: forbidden {p}" for p in FORBIDDEN_CHAPTER_PATTERNS if p in text]
    for env in ("De", "The", "Le", "Co", "Pro", "Exa", "Rmk"):
        if re.search(rf"\\begin\{{{env}\}}(?!\{{[^{{}}]*\}}\{{[^{{}}]*\}})", text):
            errors.append(f"{path.name}: {env} missing two args")
    return errors


def append_sources(project_dir: Path, sources: list[Path], scratch_dir: Path) -> list[str]:
    chapters = read_manifest(project_dir)
    existing_sources = {item.get("source_path") for item in chapters}
    errors: list[str] = []
    for source in sources:
        resolved = str(source.resolve())
        if resolved in existing_sources:
            continue
        index = len(chapters) + 1
        stem = slugify(source.stem)
        markdown = extract_source(source, scratch_dir)
        source_dest = project_dir / "sources" / f"{index:02d}_{stem}.source.md"
        source_dest.write_text(markdown, encoding="utf-8")
        chapter_dest = project_dir / "chapters" / f"{index:02d}_{stem}.tex"
        chapter_dest.write_text(source_to_chapter(source, markdown), encoding="utf-8")
        errors.extend(validate_chapter(chapter_dest))
        chapters.append(
            {
                "index": index,
                "source_name": source.name,
                "source_path": resolved,
                "source_markdown": source_dest.relative_to(project_dir).as_posix(),
                "chapter_path": chapter_dest.relative_to(project_dir).as_posix(),
                "chapter_input": chapter_dest.with_suffix("").relative_to(project_dir).as_posix(),
                "status": "needs_gpt_textbook_rewrite",
            }
        )
    write_manifest(project_dir, chapters)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="PDF/PPT/DOC/MD/TEX file or directory")
    parser.add_argument("--project-dir", type=Path, required=True)
    parser.add_argument("--template-dir", type=Path, required=True)
    parser.add_argument("--append", action="store_true", help="Append to an existing project")
    parser.add_argument("--title", default="Thomas LaTeX Trans Book")
    parser.add_argument("--author", default="Thomas-Latex-Trans")
    parser.add_argument("--publisher", default="")
    parser.add_argument("--date", default="")
    parser.add_argument("--part", default="Converted Sources")
    parser.add_argument("--scratch-dir", type=Path, default=Path(".thomas_latex_trans_tmp"))
    args = parser.parse_args()

    metadata = {
        "title": args.title,
        "author": args.author,
        "publisher": args.publisher,
        "date": args.date,
        "part": args.part,
    }
    sources = scan_inputs(args.input)
    if not sources:
        raise RuntimeError(f"No supported sources found in {args.input}")
    project_dir = ensure_project(args.project_dir, args.template_dir, metadata, args.append)
    errors = append_sources(project_dir, sources, args.scratch_dir)
    write_main(project_dir, metadata)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    print(project_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
