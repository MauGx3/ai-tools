#!/usr/bin/env python3
"""Run the same small tasks with and without a repository's instruction files.

An experiment is a folder holding ``experiment.json`` and check scripts. Each run
gets a fresh copy of the repository at a fixed commit, one headless Claude Code
session, and a pass or fail grade from the task's check. ``run`` uses your own
Claude plan or API key; ``plan``, ``check`` and ``report`` call no model.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Experiment:
    folder: Path
    name: str
    base: str
    model: str
    runs: int
    variants: Dict[str, Dict[str, List[str]]]
    tasks: Tuple[Dict[str, str], ...]
    fingerprint: str


SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _inside(value: object, field: str) -> str:
    path = Path(_text(value, field))
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"{field} must be a relative path without '..': {value}")
    return value


def _strings(value: object, field: str) -> List[str]:
    if not isinstance(value, list):
        raise ValueError(f"{field} must be a list")
    return [_text(item, field) for item in value]


def load_experiment(folder: Path) -> Experiment:
    folder = Path(folder).resolve()
    source = folder / "experiment.json"
    if not source.is_file():
        raise ValueError(f"no experiment.json in {folder}")
    raw = source.read_bytes()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("experiment.json must hold one object")

    base = _text(data.get("base"), "base")
    if not re.fullmatch(r"[0-9a-f]{40}", base):
        raise ValueError("base must be a 40-character hex commit id")
    runs = data.get("runs")
    if not isinstance(runs, int) or isinstance(runs, bool) or runs < 1:
        raise ValueError("runs must be a whole number of 1 or more")

    variants = data.get("variants")
    if not isinstance(variants, dict) or len(variants) != 2:
        raise ValueError("variants must hold exactly two variants")
    loaded = {}
    for name, variant in variants.items():
        if not SAFE_NAME.fullmatch(name) or not isinstance(variant, dict):
            raise ValueError(f"variants has a bad entry: {name}")
        loaded[name] = {
            "remove": [
                _inside(item, f"variants.{name}.remove")
                for item in _strings(variant.get("remove", []), f"variants.{name}.remove")
            ],
            "sees": _strings(variant.get("sees", []), f"variants.{name}.sees"),
        }

    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks must be a non-empty list")
    digest = hashlib.sha256(raw)
    seen = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("tasks must hold objects")
        task_id = _text(task.get("id"), "tasks.id")
        if not SAFE_NAME.fullmatch(task_id):
            raise ValueError(f"tasks.id may only use letters, digits, '-' and '_': {task_id}")
        if task_id in seen:
            raise ValueError(f"tasks.id is repeated: {task_id}")
        seen.add(task_id)
        _text(task.get("prompt"), "tasks.prompt")
        check = folder / _inside(task.get("check"), "tasks.check")
        if not check.is_file():
            raise ValueError(f"tasks.check does not exist: {task['check']}")
        digest.update(check.read_bytes())

    return Experiment(
        folder=folder,
        name=_text(data.get("name"), "name"),
        base=base,
        model=_text(data.get("model"), "model"),
        runs=runs,
        variants=loaded,
        tasks=tuple(tasks),
        fingerprint=digest.hexdigest()[:12],
    )


def schedule(exp: Experiment, runs: Optional[int] = None) -> List[Tuple[str, str, int]]:
    """Return (task, variant, run) in order, swapping the variant order on even runs."""
    order = []
    variants = list(exp.variants)
    for run in range(1, (exp.runs if runs is None else runs) + 1):
        for task in exp.tasks:
            for variant in variants if run % 2 else variants[::-1]:
                order.append((task["id"], variant, run))
    return order
