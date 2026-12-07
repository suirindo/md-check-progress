"""Command-line interface for reporting Markdown task-list progress."""

import argparse
import re
import sys
from pathlib import Path

TASK_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[([ xX])\]")


def count_tasks(markdown: str) -> tuple[int, int]:
    """Return the number of completed and total Markdown task items."""
    completed = 0
    total = 0
    for line in markdown.splitlines():
        match = TASK_PATTERN.match(line)
        if match:
            total += 1
            completed += match.group(1).lower() == "x"
    return completed, total


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Report progress from a Markdown task list."
    )
    parser.add_argument("file", type=Path, help="Markdown file to inspect")
    args = parser.parse_args()

    try:
        markdown = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"md-check-progress: {error}", file=sys.stderr)
        return 1

    completed, total = count_tasks(markdown)
    percentage = round(completed / total * 100) if total else 0
    print(f"{completed}/{total} tasks complete ({percentage}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
