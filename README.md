# md-check-progress

[![Tests](https://github.com/whgusgma/md-check-progress/actions/workflows/tests.yml/badge.svg)](https://github.com/whgusgma/md-check-progress/actions/workflows/tests.yml)

A small CLI for checking progress in GitHub Flavored Markdown (GFM) task lists.

GitHub Flavored Markdown (GFM) 체크리스트의 진행률을 확인하는 CLI입니다.

## Install

Python 3.10 or later is required.

```console
python -m pip install .
```

Or run it from a checkout without installing:

```console
python -m md_check_progress README.md
```

## Usage

Pass one or more Markdown files:

```console
md-check-progress README.md docs/plan.md
```

```text
README.md: 2/5 tasks complete (40%)
docs/plan.md: 3/3 tasks complete (100%)
Total: 5/8 tasks complete (63%)
```

Directories require `--recursive`; recursive scans include `.md` and
`.markdown` files and skip common generated directories such as `.git`,
`.venv`, `build`, `dist`, and `node_modules`.
Quote globs to let the tool expand them, and repeat `--exclude` to omit paths:

```console
md-check-progress --recursive docs --exclude 'docs/archive/**'
md-check-progress 'docs/**/*.md'
```

Read from standard input with `-`:

```console
cat README.md | md-check-progress -
```

Use JSON output for scripts, or fail a CI check when total progress is below a
threshold:

```console
md-check-progress --format json README.md
md-check-progress --fail-under 80 README.md
```

`--fail-under` accepts a percentage from 0 to 100 and returns exit status `1`
when the combined progress is lower. Read errors are reported to standard error
and also return `1`. A file with no tasks reports `0/0` and `0%`.

The parser recognizes unordered and ordered task-list items, nested lists, and
task lists inside blockquotes. The GFM parser ignores code and raw HTML blocks
instead of counting checkbox-looking examples as tasks.

## GitHub Action

The Composite Action runs the same CLI and exposes `completed`, `total`,
`percentage`, and a JSON `report` as step outputs. See
[examples/check-progress.yml](examples/check-progress.yml) for a workflow.
Its `files` and `excludes` inputs accept one path or glob per line; it does not
read from standard input. The example uses `@main` until a versioned release is
published; for production workflows, pin the Action to a release tag.

## Contributing

Bug reports, documentation fixes, and focused feature ideas are welcome. Please
read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.
See the [roadmap](ROADMAP.md), [community standards](CODE_OF_CONDUCT.md), and
[security policy](SECURITY.md) for more information.
