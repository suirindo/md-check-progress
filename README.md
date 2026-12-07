# md-check-progress

A small command-line tool that reports progress from Markdown task lists.

## Usage

```console
python -m md_check_progress README.md
```

Example output:

```text
2/5 tasks complete (40%)
```

The tool counts Markdown checklist items such as `- [ ]` and `- [x]`, including
nested lists. It uses only the Python standard library.

## Development

Run the test suite with:

```console
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
