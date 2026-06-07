#!/usr/bin/env python3
"""Quality gate for Thomas-Latex-Trans textbook chapters."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


FORBIDDEN_PREAMBLE = (
    r"\documentclass",
    r"\usepackage",
    r"\geometry",
    r"\title",
    r"\author",
    r"\date",
    r"\begin{document}",
    r"\end{document}",
)

PRESENTATION_ARTIFACTS = (
    "thank you",
    "谢谢",
    "questions?",
    "any questions",
    "end of lecture",
    "contact information",
    "due date",
    "upload to",
    "ai teaching platform",
    "blackboard",
)

LAYOUT_PATTERNS = (
    r"\\(?:section|subsection|subsubsection)\{(?:Page|Slide)\s+\d+",
    r"\bSlide\s+\d+\b",
    r"\bPage\s+\d+\b",
)

EXERCISE_WORDS = (
    "assignment",
    "quiz",
    "tutorial question",
    "exercise",
    "practice problem",
)

THOMAS_THEOREM_ENVS = ("De", "The", "Le", "Co", "Pro", "Exa", "Rmk")
SEMANTIC_ENVS = ("De", "The", "Le", "Co", "Pro", "Exa", "Rmk", "Proof", "Sol")


def chapter_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    chapters = path / "chapters"
    if chapters.exists():
        return sorted(chapters.glob("*.tex"))
    return sorted(path.glob("*.tex"))


def line_number(text: str, offset: int) -> int:
    return text[:offset].count("\n") + 1


def check_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lower = text.lower()
    errors: list[str] = []

    if "% TODO: GPT_TEXTBOOK_REWRITE_REQUIRED" in text:
        errors.append(f"{path}: chapter is still a rewrite placeholder")

    chapter_count = len(re.findall(r"\\chapter\{", text))
    if chapter_count != 1:
        errors.append(f"{path}: expected exactly one chapter, found {chapter_count}")

    for pattern in FORBIDDEN_PREAMBLE:
        if pattern in text:
            errors.append(f"{path}: forbidden preamble pattern {pattern}")

    for pattern in LAYOUT_PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            errors.append(
                f"{path}:{line_number(text, match.start())}: source layout artifact `{match.group(0)}`"
            )

    for artifact in PRESENTATION_ARTIFACTS:
        offset = lower.find(artifact)
        if offset >= 0:
            errors.append(f"{path}:{line_number(text, offset)}: presentation/admin artifact `{artifact}`")

    for env in THOMAS_THEOREM_ENVS:
        for match in re.finditer(rf"\\begin\{{{env}\}}", text):
            rest = text[match.end() : match.end() + 200]
            if not re.match(r"\{[^{}]*\}\{[^{}]*\}", rest):
                errors.append(f"{path}:{line_number(text, match.start())}: {env} missing two arguments")

    exercise_offsets = [lower.find(word) for word in EXERCISE_WORDS if lower.find(word) >= 0]
    if exercise_offsets and r"\begin{Exa}" not in text:
        errors.append(f"{path}: exercise-like content found without Exa environment")
    if exercise_offsets and r"\begin{Sol}" not in text:
        errors.append(f"{path}: exercise-like content found without Sol environment")

    table_words = ("\\toprule", "\\midrule", "\\bottomrule")
    if "\\begin{tabular}" in text and not all(word in text for word in table_words):
        errors.append(f"{path}: tabular environment should use booktabs top/mid/bottom rules")

    env_count = sum(text.count(rf"\begin{{{env}}}") for env in SEMANTIC_ENVS)
    word_count = len(re.findall(r"[A-Za-z]{2,}|[\u4e00-\u9fff]", text))
    if word_count > 500 and env_count == 0:
        errors.append(f"{path}: long chapter has no semantic Thomas environments")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Book project, chapters directory, or chapter .tex file")
    args = parser.parse_args()

    files = chapter_files(args.path)
    if not files:
        print(f"No chapter .tex files found under {args.path}", file=sys.stderr)
        return 2

    errors: list[str] = []
    for path in files:
        errors.extend(check_file(path))

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    print(f"quality gate passed: {len(files)} chapter(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
