#!/usr/bin/env python3
"""Audit the repository files that provide context to coding agents."""

from __future__ import annotations
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


ALWAYS_ON_FILES = (".github/copilot-instructions.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md")
CONTEXT_DIRS = (".github/instructions", ".github/prompts", "_instructions", "_prompts", "_modes", "_agents")
SCOPED_PREFIXES = (".github/instructions/", ".github/prompts/")
FRONT_MATTER_ENTRY = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")


@dataclass(frozen=True)
class ContextFile:
    path: str
    text: str
    front_matter: Optional[Dict[str, str]]
    body: str
    scope: str


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    path: str
    message: str
    fingerprint: str


@dataclass
class AuditResult:
    files: List[ContextFile]
    findings: List[Finding]
    always_on_tokens: int
    always_on_budget: int
    new: Set[str]


def parse_front_matter(text: str) -> Tuple[Optional[Dict[str, str]], str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        return None, text

    front_matter = {}
    for index, line in enumerate(lines[1:], start=1):
        line = line.rstrip("\r\n")
        if line == "---":
            return front_matter, "".join(lines[index + 1:])
        entry = FRONT_MATTER_ENTRY.fullmatch(line)
        if entry:
            key, value = entry.groups()
            value = value.strip()
            if len(value) >= 2 and value[0] in "\"'" and value[0] == value[-1]:
                value = value[1:-1]
            front_matter[key] = value
    return None, text


def estimate_tokens(text: str) -> int:
    return (len(text.encode("utf-8")) + 3) // 4


def _resolved_inside(path: Path, root: Path) -> bool:
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError):
        return False
    return resolved == root or root in resolved.parents


def discover_files(root: Path) -> List[ContextFile]:
    root = root.resolve()
    paths = [root / name for name in ALWAYS_ON_FILES]
    for directory in CONTEXT_DIRS:
        scan_root = root / directory
        if _resolved_inside(scan_root, root):
            paths.extend(scan_root.rglob("*.md"))

    files = []
    for path in sorted(paths, key=lambda path: path.relative_to(root).as_posix()):
        if not _resolved_inside(path, root) or not path.is_file():
            continue
        relative_path = path.relative_to(root).as_posix()
        text = path.read_bytes().decode("utf-8")
        front_matter, body = parse_front_matter(text)
        apply_to = (front_matter or {}).get("applyTo")
        if relative_path in ALWAYS_ON_FILES or (
            relative_path.startswith(".github/instructions/") and apply_to in {"**", "**/*"}
        ):
            scope = "always-on"
        elif relative_path.startswith(SCOPED_PREFIXES):
            scope = "scoped"
        else:
            scope = "library"
        files.append(ContextFile(relative_path, text, front_matter, body, scope))
    return files
