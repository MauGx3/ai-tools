#!/usr/bin/env python3
"""Preview and export repository instructions for planned edits."""

import fnmatch
import json
import re
from dataclasses import dataclass

from audit_agent_context import ContextFile, estimate_tokens


def _segments(path: str) -> list[str]:
    parts = path.split("/")
    if (
        re.match(r"[A-Za-z]:", path)
        or re.search(r"[\\\x00-\x1f\x7f-\x9f]", path)
        or any(part in ("", ".", "..") for part in parts)
    ):
        raise ValueError("invalid repository path")
    return parts


def targets(values: list[str]) -> tuple[str, ...]:
    for value in values:
        _segments(value)
    return tuple(sorted(set(values)))


def _pattern_segments(pattern: str) -> list[str]:
    parts = _segments(pattern)
    if any(char in pattern for char in "[]{}?,!") or any(
        "**" in part and part != "**" for part in parts
    ):
        raise ValueError("unsupported instruction pattern")
    return parts


def matches(pattern: str, target: str) -> bool:
    parts = _pattern_segments(pattern)
    names = _segments(target)

    # Track visited states explicitly so long planned paths need no recursion.
    pending = [(0, 0)]
    visited = set()
    while pending:
        i, j = pending.pop()
        if (i, j) in visited:
            continue
        visited.add((i, j))
        if i == len(parts):
            if j == len(names):
                return True
            continue
        if parts[i] == "**":
            pending.append((i + 1, j))
            if j < len(names):
                pending.append((i, j + 1))
        # Validation leaves only single stars as fnmatch metacharacters.
        elif j < len(names) and fnmatch.fnmatchcase(names[j], parts[i]):
            pending.append((i + 1, j + 1))
    return False


@dataclass(frozen=True)
class Row:
    source: ContextFile
    pattern: str | None
    matched: tuple[str, ...]


def select(files: list[ContextFile], paths: tuple[str, ...]) -> list[Row]:
    ordered = sorted(files, key=lambda source: source.path)
    rows = [Row(source, None, ()) for source in ordered if source.scope == "always-on"]
    for source in ordered:
        if source.scope != "scoped" or not source.path.startswith(".github/instructions/"):
            continue
        pattern = (source.front_matter or {}).get("applyTo")
        if not pattern:
            raise ValueError("missing instruction pattern")
        _pattern_segments(pattern)
        matched = tuple(path for path in paths if matches(pattern, path))
        rows.append(Row(source, pattern, matched))
    return rows


def render(rows: list[Row]) -> str:
    blocks = []
    for row in rows:
        if row.pattern is not None and not row.matched:
            continue
        block = f"## {row.source.path}\n\n{row.source.text}"
        blocks.append(block if block.endswith("\n") else block + "\n")
    return "\n".join(blocks)


def _bundle(rows: list[Row], budget: int) -> tuple[str, int]:
    if budget <= 0:
        raise ValueError("budget must be positive")
    text = render(rows)
    return text, estimate_tokens(text)


def _metadata(rows: list[Row], paths: tuple[str, ...], budget: int, tokens: int) -> str:
    data = {
        "targets": paths,
        "rows": [
            {"path": row.source.path, "pattern": row.pattern, "matched": row.matched}
            for row in rows
        ],
        "tokens": tokens,
        "budget": budget,
        "fits": tokens <= budget,
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"


def preview(rows: list[Row], paths: tuple[str, ...], budget: int) -> str:
    _, tokens = _bundle(rows, budget)
    return _metadata(rows, paths, budget, tokens)
