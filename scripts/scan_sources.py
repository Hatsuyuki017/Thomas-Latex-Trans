#!/usr/bin/env python3
"""Scan a directory for source files in stable lecture order."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SOURCE_EXTENSIONS = {".pdf", ".ppt", ".pptx", ".doc", ".docx"}


def sort_key(path: Path) -> tuple[int, int, int, str]:
    name = path.stem
    week_match = re.search(r"week\s*(\d+)", name, re.IGNORECASE)
    lecture_match = re.search(r"lecture\s*(\d+)", name, re.IGNORECASE)
    intro = 0 if "intro" in name.lower() or "introduction" in name.lower() else 1
    week = int(week_match.group(1)) if week_match else 999
    lecture = int(lecture_match.group(1)) if lecture_match else 999
    return intro, week, lecture, name.lower()


def scan_sources(source_dir: Path) -> list[dict[str, str | int]]:
    files = [
        path
        for path in source_dir.iterdir()
        if path.is_file() and path.suffix.lower() in SOURCE_EXTENSIONS
    ]
    files.sort(key=sort_key)
    return [
        {
            "index": index,
            "path": str(path.resolve()),
            "name": path.name,
            "stem": path.stem,
            "extension": path.suffix.lower(),
        }
        for index, path in enumerate(files, start=1)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()

    sources = scan_sources(args.source_dir)
    print(json.dumps(sources, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()

