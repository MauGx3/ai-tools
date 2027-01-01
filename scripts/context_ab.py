#!/usr/bin/env python3
"""Run the same small tasks with and without a repository's instruction files.

An experiment is a folder holding ``experiment.json`` and check scripts. Each run
gets a fresh copy of the repository at a fixed commit, one headless Claude Code
session, and a pass or fail grade from the task's check. ``run`` uses your own
Claude plan or API key; ``plan``, ``check`` and ``report`` call no model.
"""

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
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


GIT_SETTINGS = (
    "core.hooksPath=" + os.devnull,
    "commit.gpgsign=false",
    "core.autocrlf=false",
    "user.name=context-ab",
    "user.email=context-ab@example.com",
)


def _git(folder: Path, *args: str) -> bytes:
    command = ["git"]
    for setting in GIT_SETTINGS:
        command += ["-c", setting]
    return subprocess.run(command + list(args), cwd=folder, check=True, capture_output=True).stdout


def _snapshot(folder: Path) -> Dict[str, str]:
    """Map each file below folder, except Git's own, to its SHA-256."""
    hashes = {}
    for current, folders, files in os.walk(folder):
        links = [name for name in folders if os.path.islink(os.path.join(current, name))]
        if Path(current) == folder and ".git" in folders:
            folders.remove(".git")
        for name in files + links:
            path = Path(current) / name
            if path.is_symlink():
                content = os.fsencode(os.readlink(path))
            else:
                content = path.read_bytes()
            hashes[path.relative_to(folder).as_posix()] = hashlib.sha256(content).hexdigest()
    return hashes


def prepare(exp: Experiment, root: Path, variant: str, dest: Path) -> Dict[str, str]:
    """Fill dest with the base commit as one variant sees it and return its file hashes."""
    archive = _git(root, "archive", "--format=tar", exp.base)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(dest, filter="data")
    for relative in ["experiments", *exp.variants[variant]["remove"]]:
        target = dest / relative
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink(missing_ok=True)
    _git(dest, "init", "-q")
    _git(dest, "add", "-A", "-f")
    _git(dest, "commit", "-q", "--allow-empty", "-m", "base")
    return _snapshot(dest)


def changed_files(dest: Path, before: Dict[str, str]) -> List[str]:
    """List files added, edited or removed since prepare. Runs no Git command."""
    after = _snapshot(dest)
    return sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))


CHECK_TIMEOUT = 60
USAGE_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def agent_command(claude: List[str], model: str, prompt: str) -> List[str]:
    """Build the headless call. The agent gets file tools only: no shell and no MCP server."""
    return claude + [
        "-p", prompt,
        "--output-format", "json",
        "--model", model,
        "--setting-sources", "project",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--permission-mode", "acceptEdits",
        "--tools", "Read,Glob,Grep,Edit,Write",
    ]


def _read_result(stdout: str) -> Tuple[Optional[Dict[str, object]], Optional[str]]:
    """Return the row figures from claude's JSON result, or why there are none."""
    try:
        data = json.loads(stdout)
    except ValueError:
        data = None
    if not isinstance(data, dict):
        return None, "no JSON result"
    if "is_error" not in data:
        return None, "result has no is_error"
    if data["is_error"]:
        reason = data.get("api_error") or data.get("terminal_reason")
        return None, str(reason) if reason else "result has no terminal_reason"
    for key in ("total_cost_usd", "num_turns", "duration_ms"):
        if not isinstance(data.get(key), (int, float)):
            return None, f"result has no {key}"
    if not isinstance(data.get("permission_denials"), list):
        return None, "result has no permission_denials"
    usage = data.get("usage")
    if not isinstance(usage, dict) or not all(isinstance(usage.get(key), int) for key in USAGE_KEYS):
        return None, "result has no usage"
    return {
        "seconds": data["duration_ms"] / 1000,
        "turns": data["num_turns"],
        "cost_usd": data["total_cost_usd"],
        "tokens": sum(usage[key] for key in USAGE_KEYS),
        "denials": len(data["permission_denials"]),
    }, None


def run_one(
    exp: Experiment, root: Path, task_id: str, variant: str, run: int, claude: List[str], timeout: int
) -> Dict[str, object]:
    """Run one task in a fresh folder and grade it. The row's "raw" key holds claude's output."""
    task = next(task for task in exp.tasks if task["id"] == task_id)
    row: Dict[str, object] = {
        "task": task_id, "variant": variant, "run": run, "status": "error",
        "seconds": None, "turns": None, "cost_usd": None, "tokens": None, "denials": None,
        "changed": [], "error": None, "fingerprint": exp.fingerprint, "raw": "",
    }
    with tempfile.TemporaryDirectory(prefix="context-ab-", ignore_cleanup_errors=True) as temporary:
        dest = Path(temporary)
        before = prepare(exp, root, variant, dest)
        try:
            agent = subprocess.run(
                agent_command(claude, exp.model, task["prompt"]),
                cwd=dest,
                env=dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"),
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            row["error"] = f"timed out after {timeout}s"
            return row
        row["raw"] = agent.stdout.decode("utf-8", errors="replace")
        figures, problem = _read_result(row["raw"])
        if figures is None:
            row["error"] = problem
            return row
        row.update(figures)
        row["changed"] = changed_files(dest, before)
        # -I keeps the run folder and the caller's Python settings off the check's import path.
        try:
            code = subprocess.run(
                [sys.executable, "-I", str(exp.folder / task["check"]), str(dest)],
                cwd=exp.folder, stdin=subprocess.DEVNULL, capture_output=True, timeout=CHECK_TIMEOUT,
            ).returncode
        except subprocess.TimeoutExpired:
            row["error"] = f"check {task['check']} timed out"
            return row
    if code in (0, 1):
        row["status"] = "pass" if code == 0 else "fail"
    else:
        row["error"] = f"check {task['check']} exited {code}"
    return row
