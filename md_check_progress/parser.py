"""GFM task-list parsing."""

from typing import Any, Iterable

import mistune


def _checked_states(tokens: Iterable[dict[str, Any]]) -> Iterable[bool]:
    for token in tokens:
        if token.get("type") == "task_list_item":
            attributes = token.get("attrs", {})
            yield bool(attributes.get("checked", False))

        children = token.get("children")
        if isinstance(children, list):
            yield from _checked_states(children)


def count_tasks(markdown: str) -> tuple[int, int]:
    """Return completed and total GFM task-list item counts."""
    tokens = mistune.create_markdown(renderer="ast", plugins=["task_lists"])(markdown)
    if not isinstance(tokens, list):
        raise RuntimeError("Mistune's AST renderer did not return a token list")

    completed = 0
    total = 0
    for checked in _checked_states(tokens):
        total += 1
        completed += checked
    return completed, total
