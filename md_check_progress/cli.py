"""Command-line interface for reporting Markdown task-list progress."""

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, Union

TASK_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[([ xX])\](?:\s|$)")
FENCE_PATTERN = re.compile(r"^\s*(`{3,}|~{3,})")
BLOCKQUOTE_PATTERN = re.compile(r"^\s{0,3}>\s?")


@dataclass(frozen=True)
class Progress:
    path: str
    completed: int
    total: int

    @property
    def percentage(self) -> int:
        return int(self.completed / self.total * 100 + 0.5) if self.total else 0


def _strip_blockquote_prefix(line: str) -> str:
    while match := BLOCKQUOTE_PATTERN.match(line):
        line = line[match.end() :]
    return line


def count_tasks(markdown: str) -> tuple[int, int]:
    """Return completed and total task counts, ignoring fenced code examples."""
    completed = 0
    total = 0
    fence: Optional[str] = None

    for raw_line in markdown.splitlines():
        line = _strip_blockquote_prefix(raw_line)

        if fence:
            closing_fence = re.match(
                rf"^\s*{re.escape(fence[0])}{{{len(fence)},}}\s*$", line
            )
            if closing_fence:
                fence = None
            continue

        opening_fence = FENCE_PATTERN.match(line)
        if opening_fence:
            fence = opening_fence.group(1)
            continue

        match = TASK_PATTERN.match(line)
        if match:
            total += 1
            completed += match.group(1).lower() == "x"

    return completed, total


def _percentage(value: str) -> int:
    try:
        percentage = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer from 0 to 100") from error
    if not 0 <= percentage <= 100:
        raise argparse.ArgumentTypeError("must be an integer from 0 to 100")
    return percentage


def _as_dict(progress: Progress) -> dict[str, Union[int, str]]:
    return {
        "path": progress.path,
        "completed": progress.completed,
        "total": progress.total,
        "percentage": progress.percentage,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report progress from Markdown task lists."
    )
    parser.add_argument(
        "files",
        nargs="+",
        metavar="FILE",
        help="Markdown file(s) to inspect; use '-' to read from standard input",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--fail-under",
        metavar="PERCENT",
        type=_percentage,
        help="exit with status 1 when total progress is below PERCENT",
    )
    args = parser.parse_args(argv)

    if args.files.count("-") > 1:
        parser.error("standard input ('-') can only be used once")

    results: list[Progress] = []
    errors: list[tuple[str, Exception]] = []
    for name in args.files:
        try:
            if name == "-":
                content = sys.stdin.read()
            else:
                content = Path(name).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            errors.append((name, error))
            continue
        completed, total = count_tasks(content)
        results.append(Progress(name, completed, total))

    if errors:
        for name, error in errors:
            print(f"md-check-progress: could not read {name}: {error}", file=sys.stderr)
        return 1

    overall = Progress(
        "Total",
        sum(result.completed for result in results),
        sum(result.total for result in results),
    )
    if args.format == "json":
        json.dump(
            {
                "files": [_as_dict(result) for result in results],
                "total": _as_dict(overall),
            },
            sys.stdout,
            indent=2,
        )
        print()
    else:
        for result in results:
            print(
                f"{result.path}: {result.completed}/{result.total} tasks complete "
                f"({result.percentage}%)"
            )
        if len(results) > 1:
            print(
                f"Total: {overall.completed}/{overall.total} tasks complete "
                f"({overall.percentage}%)"
            )

    if args.fail_under is not None and overall.percentage < args.fail_under:
        print(
            f"md-check-progress: total progress {overall.percentage}% is below "
            f"the required {args.fail_under}%",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
