#!/usr/bin/env python3
"""Preview and export repository instructions for planned edits."""

import re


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
