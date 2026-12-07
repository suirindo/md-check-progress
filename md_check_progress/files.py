"""Input path expansion for the CLI and GitHub Action."""

import fnmatch
import glob
import os
from pathlib import Path
from typing import Sequence

MARKDOWN_EXTENSIONS = {".md", ".markdown"}
IGNORED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
}


class InputError(ValueError):
    """Raised when an input path cannot be expanded into Markdown files."""


def _matches_pattern(candidate: str, pattern: str) -> bool:
    if fnmatch.fnmatchcase(candidate, pattern):
        return True
    return pattern.endswith("/**") and fnmatch.fnmatchcase(candidate, pattern[:-3])


def _is_excluded(path: Path, patterns: Sequence[str], relative_to: Path | None = None) -> bool:
    base = relative_to or Path.cwd()
    current = path
    while True:
        try:
            relative = current.relative_to(base).as_posix()
        except ValueError:
            relative = current.as_posix()
        candidates = {current.as_posix(), current.name, relative}
        if any(
            _matches_pattern(candidate, pattern) for candidate in candidates for pattern in patterns
        ):
            return True
        if current.parent == current:
            return False
        current = current.parent


def _directory_files(directory: Path, excludes: Sequence[str]) -> list[Path]:
    matches: list[Path] = []
    errors: list[OSError] = []

    def collect_error(error: OSError) -> None:
        errors.append(error)

    for root, directories, filenames in os.walk(
        directory, onerror=collect_error, followlinks=False
    ):
        base = Path(root)
        directories[:] = sorted(
            name
            for name in directories
            if name not in IGNORED_DIRECTORIES
            and not _is_excluded(base / name, excludes, directory)
        )
        for name in sorted(filenames):
            path = base / name
            if path.suffix.lower() in MARKDOWN_EXTENSIONS and not _is_excluded(
                path, excludes, directory
            ):
                matches.append(path)

    if errors:
        detail = "; ".join(str(error) for error in errors)
        raise InputError(f"could not scan directory {directory}: {detail}")
    return sorted(matches)


def expand_inputs(
    inputs: Sequence[str],
    recursive: bool = False,
    excludes: Sequence[str] = (),
) -> list[str]:
    """Expand file paths, globs, and optionally directories into input labels."""
    expanded: list[str] = []
    seen: set[str] = set()

    for input_name in inputs:
        if input_name == "-":
            expanded.append(input_name)
            continue

        paths = (
            [Path(match) for match in sorted(glob.glob(input_name, recursive=True))]
            if glob.has_magic(input_name)
            else [Path(input_name)]
        )
        if not paths:
            raise InputError(f"no paths matched: {input_name}")

        for path in paths:
            if _is_excluded(path, excludes):
                continue
            if path.is_dir():
                if not recursive:
                    raise InputError(f"{path} is a directory; pass --recursive to scan it")
                matches = _directory_files(path, excludes)
                if not matches:
                    raise InputError(f"no Markdown files found in directory: {path}")
            elif path.is_file():
                matches = [path]
            else:
                raise InputError(f"not a readable file or directory: {path}")

            for match in matches:
                try:
                    key = os.path.normcase(str(match.resolve()))
                except OSError:
                    key = os.path.normcase(str(match))
                if key not in seen:
                    expanded.append(str(match))
                    seen.add(key)

    if not expanded:
        raise InputError("no Markdown files remain after applying the input patterns")
    return expanded
