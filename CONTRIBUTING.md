# Contributing

Thanks for helping improve md-check-progress! Contributions of all sizes are
welcome, including bug reports, documentation fixes, tests, and focused code
changes.

## Before you start

- Search existing issues and pull requests to avoid duplicate work.
- For a large change, open an issue first to agree on the approach.
- Keep the tool dependency-free unless a new dependency is discussed in an issue.
- Include a Markdown example when reporting parser behavior.

## Development setup

Python 3.9 or later is required. Clone the repository and run the test suite
from its root:

```console
python -m unittest discover -s tests -v
```

The CLI can also be run directly from the checkout:

```console
python -m md_check_progress path/to/file.md
```

Add or update tests for behavior changes. Tests use only the Python standard
library.

## Pull requests

- Explain the user problem and the behavior your change introduces.
- Keep each pull request focused; update the README when CLI behavior changes.
- Confirm the test suite passes and include the command in your pull request.
- Be respectful and constructive in discussion and review.
