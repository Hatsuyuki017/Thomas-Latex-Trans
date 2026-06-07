#!/usr/bin/env python3
"""Build or update a Thomas-Latex-Book project from chapter files."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path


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

FORBIDDEN_TEXTBOOK_PATTERNS = (
    r"\\(?:section|subsection|subsubsection)\{(?:Page|Slide)\s+\d+",
    r"\bSlide\s+\d+\b",
    r"Thank You",
    r"谢谢",
    r"Questions\?",
    r"Any Questions",
    r"Due Date",
    r"upload to",
)


def slugify(text: str) -> str:
    text = text.replace("&", " and ")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text or "chapter"


def unique_project_dir(base: Path) -> Path:
    if not base.exists():
        return base
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return base.with_name(f"{base.name}-{stamp}")


def load_existing_manifest(project_dir: Path) -> list[dict[str, str | int]]:
    manifest_path = project_dir / "conversion_manifest.json"
    if not manifest_path.exists():
        return []
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return list(data.get("chapters", []))


def copy_template(template_dir: Path, project_dir: Path) -> None:
    project_dir.mkdir(parents=True, exist_ok=False)
    copy_template_files(template_dir, project_dir)


def copy_template_files(template_dir: Path, project_dir: Path) -> None:
    style_src = template_dir.parent.parent / "Thomas-Tufte-bilingual-book.sty"
    if not style_src.exists():
        style_src = template_dir / "Thomas-Tufte-bilingual-book.sty"
    if not style_src.exists():
        raise FileNotFoundError(f"Cannot locate Thomas-Tufte-bilingual-book.sty near {template_dir}")
    style_dest = project_dir / "Thomas-Tufte-bilingual-book.sty"
    shutil.copy2(style_src, style_dest)
    patch_style_fonts(style_dest)
    bib_src = template_dir.parent.parent / "sample-handout.bib"
    if bib_src.exists():
        shutil.copy2(bib_src, project_dir / "sample-handout.bib")


def patch_style_fonts(style_path: Path) -> None:
    text = style_path.read_text(encoding="utf-8")
    font_block = (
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
        lambda _match: font_block + "\\newcommand{\\book@applynames}",
        text,
        flags=re.DOTALL,
    )
    style_path.write_text(text, encoding="utf-8")


def latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def render_main(chapters: list[dict[str, str]], metadata: dict[str, str]) -> str:
    inputs = "\n".join(
        f"% {chapter['index']:02d}: {latex_escape(chapter['source_name'])}\n"
        f"\\input{{{chapter['chapter_input']}}}\n"
        for chapter in chapters
    )
    return rf"""% Auto-generated Thomas-Latex-Book entry point.
% Compile with XeLaTeX: latexmk -xelatex main.tex
\documentclass[nofonts,nohyper,nobib]{{tufte-book}}

\newcommand{{\BookLanguage}}{{chinese}}

\usepackage{{Thomas-Tufte-bilingual-book}}
\SetBookFontScheme{{tufte}}
\SetBookLanguage{{\BookLanguage}}
\OUCSetPalette{{0}}

\title{{{metadata['title']}}}
\date{{{metadata['date']}}}
\author{{{metadata['author']}}}
\publisher{{{metadata['publisher']}}}

\begin{{document}}

\frontmatter
\maketitle
\tableofcontents

\mainmatter

\part{{Statistical Modelling and Inference}}
{inputs}
\backmatter

\printindex

\end{{document}}
"""


def validate_chapter(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for pattern in FORBIDDEN_CHAPTER_PATTERNS:
        if pattern in text:
            errors.append(f"{path.name}: forbidden pattern {pattern}")
    for env in ("De", "The", "Le", "Co", "Pro", "Exa"):
        bad = re.findall(rf"\\begin\{{{env}\}}(?!\{{[^{{}}]*\}}\{{[^{{}}]*\}})", text)
        if bad:
            errors.append(f"{path.name}: {env} environment without two arguments")
    for pattern in FORBIDDEN_TEXTBOOK_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            errors.append(f"{path.name}: textbook quality violation matching {pattern}")
    if "% TODO: GPT_TEXTBOOK_REWRITE_REQUIRED" in text:
        errors.append(f"{path.name}: GPT textbook rewrite placeholder is not final")
    return errors


def build_project(
    project_dir: Path,
    template_dir: Path,
    chapters_dir: Path,
    sources_dir: Path | None,
    metadata: dict[str, str],
    template_source: str,
    append: bool = False,
) -> Path:
    if append:
        if not project_dir.exists():
            raise FileNotFoundError(f"Cannot append; project does not exist: {project_dir}")
        out_chapters = project_dir / "chapters"
        out_sources = project_dir / "sources"
        out_assets = project_dir / "assets"
        out_chapters.mkdir(exist_ok=True)
        out_sources.mkdir(exist_ok=True)
        out_assets.mkdir(exist_ok=True)
        chapter_entries = load_existing_manifest(project_dir)
        if not (project_dir / "Thomas-Tufte-bilingual-book.sty").exists():
            copy_template_files(template_dir, project_dir)
    else:
        project_dir = unique_project_dir(project_dir)
        copy_template(template_dir, project_dir)
        out_chapters = project_dir / "chapters"
        out_sources = project_dir / "sources"
        out_assets = project_dir / "assets"
        out_chapters.mkdir()
        out_sources.mkdir()
        out_assets.mkdir()
        chapter_entries: list[dict[str, str | int]] = []

    validation_errors: list[str] = []
    existing_chapter_paths = {item.get("chapter_path") for item in chapter_entries}

    chapter_files = sorted(chapters_dir.glob("*.tex"))
    for src in chapter_files:
        index = len(chapter_entries) + 1
        stem = re.sub(r"^\d+_", "", src.stem)
        dest_name = f"{index:02d}_{slugify(stem)}.tex"
        dest = out_chapters / dest_name
        rel_dest = dest.relative_to(project_dir).as_posix()
        if rel_dest in existing_chapter_paths:
            continue
        shutil.copy2(src, dest)
        validation_errors.extend(validate_chapter(dest))

        source_name = src.name
        source_md_rel = ""
        if sources_dir is not None:
            md_candidate = sources_dir / f"{src.stem}.source.md"
            if md_candidate.exists():
                md_dest = out_sources / f"{index:02d}_{slugify(stem)}.source.md"
                shutil.copy2(md_candidate, md_dest)
                source_md_rel = md_dest.relative_to(project_dir).as_posix()

        chapter_entries.append(
            {
                "index": index,
                "source_name": source_name,
                "chapter_path": dest.relative_to(project_dir).as_posix(),
                "chapter_input": dest.with_suffix("").relative_to(project_dir).as_posix(),
                "source_markdown": source_md_rel,
                "status": "converted",
            }
        )

    metadata = {key: latex_escape(value) for key, value in metadata.items()}
    (project_dir / "main.tex").write_text(
        render_main(chapter_entries, metadata), encoding="utf-8"
    )

    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project": str(project_dir.resolve()),
        "template_source": template_source,
        "chapter_count": len(chapter_entries),
        "validation_errors": validation_errors,
        "chapters": chapter_entries,
    }
    (project_dir / "conversion_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (project_dir / "README.md").write_text(
        "# Statistical Modelling and Inference Thomas LaTeX Book\n\n"
        "Compile with:\n\n"
        "```bash\nlatexmk -xelatex main.tex\n```\n\n"
        "Generated by Thomas-Latex-Trans.\n",
        encoding="utf-8",
    )
    return project_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", type=Path, required=True)
    parser.add_argument("--template-dir", type=Path, required=True)
    parser.add_argument("--chapters-dir", type=Path, required=True)
    parser.add_argument("--sources-dir", type=Path)
    parser.add_argument("--title", default="Statistical Modelling and Inference")
    parser.add_argument("--author", default="Dr. Waqar Hafeez")
    parser.add_argument("--publisher", default="Ocean University of China")
    parser.add_argument("--date", default="Spring 2026")
    parser.add_argument("--template-source", default="local Thomas-Latex-Book template copy")
    parser.add_argument("--append", action="store_true", help="Append chapters to an existing project")
    args = parser.parse_args()

    project = build_project(
        project_dir=args.project_dir,
        template_dir=args.template_dir,
        chapters_dir=args.chapters_dir,
        sources_dir=args.sources_dir,
        metadata={
            "title": args.title,
            "author": args.author,
            "publisher": args.publisher,
            "date": args.date,
        },
        template_source=args.template_source,
        append=args.append,
    )
    print(project)


if __name__ == "__main__":
    main()
