# md-check-progress

[![Tests](https://github.com/whgusgma/md-check-progress/actions/workflows/tests.yml/badge.svg)](https://github.com/whgusgma/md-check-progress/actions/workflows/tests.yml)

A small, dependency-free CLI for checking progress in Markdown task lists.

Markdown 체크리스트의 진행률을 확인하는 가벼운 커맨드라인 도구입니다. 외부
패키지 없이 Python 표준 라이브러리만 사용합니다.

## Install

Python 3.9 or later is required.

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
task lists inside blockquotes. It ignores fenced code examples using backticks
or tildes.

## Contributing

Bug reports, documentation fixes, and focused feature ideas are welcome. Please
read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.
