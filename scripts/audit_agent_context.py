#!/usr/bin/env python3
"""Audit the repository files that provide context to coding agents."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from html import escape
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Dict, List, Optional, Set, Tuple


DEFAULT_ALWAYS_ON_BUDGET = 2500
MAX_FILE_LINES = 1000
HEAVY_FILE_TOKENS = 5000
MAX_SKILL_LINES = 500
SHOUTING_THRESHOLD = 10
MIN_DUPLICATE_WORDS = 50
SHINGLE_SIZE = 5
DUPLICATE_THRESHOLD = 0.90
ALWAYS_ON_FILES = (".github/copilot-instructions.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md")
CONTEXT_DIRS = (".github/instructions", ".github/prompts", "_instructions", "_prompts", "_modes", "_agents")
SCOPED_PREFIXES = (".github/instructions/", ".github/prompts/")
EXCLUDE_AGENTS = {"code-review", "coding-agent", "cloud-agent"}
FRONT_MATTER_ENTRY = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)", re.DOTALL)
EMPHASIS = re.compile(r"\b(?:MUST|ALWAYS|NEVER|CRITICAL|IMPORTANT|MANDATORY|REQUIRED)\b")
WORDS = re.compile(r"[a-z0-9]+")
LINK = re.compile(
    r"(?<!\\)\[(?:\\.|[^\[\]\\\n]|\[[^\]\n]*\])*\]"
    r"\([ \t]*(?:<([^<>\n]*)>|([^\s)]+))"
    r"(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*\)"
)
REPO_PATH = re.compile(r"[A-Za-z0-9_.\-/]+\.(?:md|py|yml|yaml|json|ts|js|toml|txt|rb|sh)")
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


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


def _always_on_tokens(files: List[ContextFile]) -> int:
    return sum(estimate_tokens(file.text) for file in files if file.scope == "always-on")


def _finding(rule: str, severity: str, path: str, message: str) -> Finding:
    return Finding(rule, severity, path, message, f"{rule}:{path}")


def check_sizes(files: List[ContextFile], budget: int) -> List[Finding]:
    findings = []
    for file in files:
        lines = len(file.text.splitlines())
        tokens = estimate_tokens(file.text)
        if lines > MAX_FILE_LINES:
            findings.append(_finding(
                "file-too-long", "error", file.path,
                f"{lines:,} lines exceed the {MAX_FILE_LINES:,}-line limit",
            ))
        if tokens > HEAVY_FILE_TOKENS:
            findings.append(_finding(
                "file-heavy", "warning", file.path,
                f"About {tokens:,} tokens exceed the {HEAVY_FILE_TOKENS:,}-token threshold",
            ))

    always_on = _always_on_tokens(files)
    if always_on > budget:
        findings.append(Finding(
            "always-on-heavy", "warning", "(always-on set)",
            f"About {always_on:,} tokens load on every request; budget is {budget:,}",
            "always-on-heavy:*",
        ))
    return findings


def check_front_matter(files: List[ContextFile]) -> List[Finding]:
    findings = []
    for file in files:
        fields = file.front_matter
        if file.path.endswith(".instructions.md"):
            if fields is None:
                findings.append(_finding(
                    "frontmatter-missing", "error", file.path,
                    "No front matter, so applyTo cannot scope this file",
                ))
            elif "applyTo" not in fields:
                findings.append(_finding(
                    "applyto-missing", "warning", file.path,
                    "Add an applyTo glob to scope this instruction file",
                ))
        if fields and "excludeAgent" in fields and fields["excludeAgent"] not in EXCLUDE_AGENTS:
            findings.append(_finding(
                "exclude-agent-invalid", "error", file.path,
                "Use code-review, cloud-agent or coding-agent for excludeAgent",
            ))
    return findings


def _without_fences(body: str) -> str:
    lines = []
    fence = ""
    for line in body.splitlines(keepends=True):
        match = FENCE.fullmatch(line.rstrip("\r\n"))
        if fence:
            if match:
                marker, rest = match.groups()
                if marker.startswith(fence) and not rest.strip():
                    fence = ""
            continue
        if match:
            marker, rest = match.groups()
            if marker[0] == "~" or "`" not in rest:
                fence = marker
                lines.append("\n")
                continue
        lines.append(line)
    return "".join(lines)


def check_shouting(files: List[ContextFile]) -> List[Finding]:
    findings = []
    for file in files:
        prose = INLINE_CODE.sub(" ", _without_fences(file.body))
        count = len(EMPHASIS.findall(prose))
        if count >= SHOUTING_THRESHOLD:
            findings.append(_finding(
                "shouting", "warning", file.path,
                f"{count} all-caps emphasis words; write plain instructions instead",
            ))
    return findings


def check_duplicates(files: List[ContextFile]) -> List[Finding]:
    shingles = {}
    for file in sorted(files, key=lambda file: file.path):
        words = WORDS.findall(file.body.lower())
        if len(words) >= MIN_DUPLICATE_WORDS:
            shingles[file.path] = {
                tuple(words[index:index + SHINGLE_SIZE])
                for index in range(len(words) - SHINGLE_SIZE + 1)
            }

    findings = []
    for (first, first_set), (second, second_set) in combinations(shingles.items(), 2):
        shared = len(first_set & second_set)
        similarity = shared / (len(first_set) + len(second_set) - shared)
        if similarity >= DUPLICATE_THRESHOLD:
            findings.append(Finding(
                "near-duplicate", "warning", first,
                f"Body is similar to {second} (Jaccard similarity {similarity:.2f})",
                f"near-duplicate:{first}|{second}",
            ))
    return findings


def check_paths(files: List[ContextFile], root: Path) -> List[Finding]:
    root = root.resolve()
    findings = []
    for file in files:
        if file.scope not in {"always-on", "scoped"}:
            continue
        body = _without_fences(file.body)
        references = [match.group(2) for match in INLINE_CODE.finditer(body)]
        prose = INLINE_CODE.sub(" ", body)
        references.extend(match.group(1) or match.group(2) or "" for match in LINK.finditer(prose))
        targets = {reference.strip().split("#", 1)[0] for reference in references}

        parent = (root / file.path).parent
        for target in sorted(targets):
            if "/" not in target or target.startswith(("/", "http")) or not REPO_PATH.fullmatch(target):
                continue
            if any(_resolved_inside(base / target, root) and (base / target).exists()
                   for base in (root, parent)):
                continue
            findings.append(Finding(
                "broken-path", "warning", file.path, f"Referenced path does not exist: {target}",
                f"broken-path:{file.path}:{target}",
            ))
    return findings


def check_skills(files: List[ContextFile]) -> List[Finding]:
    findings = []
    for file in files:
        path = Path(file.path)
        if path.name != "SKILL.md":
            continue
        fields = file.front_matter or {}
        name = fields.get("name", "")
        description = fields.get("description", "")
        valid_name = 1 <= len(name) <= 64 and SKILL_NAME.fullmatch(name) and name == path.parent.name
        if not valid_name or not 1 <= len(description) <= 1024:
            findings.append(_finding(
                "skill-frontmatter-invalid", "error", file.path,
                "Use a lowercase, hyphen-separated name matching the directory (1–64 characters) "
                "and a description (1–1,024 characters)",
            ))
        lines = len(file.body.splitlines())
        if lines > MAX_SKILL_LINES:
            findings.append(_finding(
                "skill-too-long", "warning", file.path,
                f"Body has {lines:,} lines; keep SKILL.md to {MAX_SKILL_LINES:,} body lines or fewer",
            ))
    return findings


def audit(
    root: Path, budget: int = DEFAULT_ALWAYS_ON_BUDGET, baseline: Optional[Set[str]] = None
) -> AuditResult:
    files = discover_files(root)
    findings = [
        *check_sizes(files, budget),
        *check_front_matter(files),
        *check_shouting(files),
        *check_duplicates(files),
        *check_paths(files, root),
        *check_skills(files),
    ]
    findings.sort(key=lambda item: (item.severity, item.rule, item.path))
    new = {finding.fingerprint for finding in findings} - (baseline or set())
    return AuditResult(files, findings, _always_on_tokens(files), budget, new)


def _summary(result: AuditResult) -> Dict[str, int]:
    summary = {"errors": 0, "warnings": 0, "new_errors": 0, "new_warnings": 0}
    for finding in result.findings:
        category = f"{finding.severity}s"
        summary[category] += 1
        if finding.fingerprint in result.new:
            summary[f"new_{category}"] += 1
    return summary


def _exit_code(summary: Dict[str, int], strict: bool) -> int:
    return int(bool(summary["new_errors"] or (strict and summary["new_warnings"])))


def _total_bytes(result: AuditResult) -> int:
    return sum(len(file.text.encode("utf-8")) for file in result.files)


def _markdown_cell(text: str) -> str:
    return escape(text, quote=False).replace("\\", "\\\\").replace("|", r"\|")


def render_summary(result: AuditResult, *, strict: bool = False) -> str:
    summary = _summary(result)
    return (
        f"files={len(result.files)} errors={summary['errors']} warnings={summary['warnings']} "
        f"new_errors={summary['new_errors']} new_warnings={summary['new_warnings']} "
        f"exit={_exit_code(summary, strict)}"
    )


def render_markdown(result: AuditResult, *, strict: bool = False) -> str:
    total_bytes = _total_bytes(result)
    always_on_count = sum(file.scope == "always-on" for file in result.files)
    always_on_file_label = "file" if always_on_count == 1 else "files"
    always_on_token_label = "token" if result.always_on_tokens == 1 else "tokens"
    summary = _summary(result)
    error_label = "error" if summary["errors"] == 1 else "errors"
    warning_label = "warning" if summary["warnings"] == 1 else "warnings"
    lines = [
        "## Agent context audit",
        "",
        f"Scanned {len(result.files):,} files ({total_bytes:,} bytes, about {(total_bytes + 3) // 4:,} tokens).",
        f"Always-on context: {always_on_count:,} {always_on_file_label}, "
        f"about {result.always_on_tokens:,} {always_on_token_label} (budget {result.always_on_budget:,}).",
        "",
        "| Severity | Rule | File | Finding |",
        "|---|---|---|---|",
    ]
    for finding in result.findings:
        rule = finding.rule + (" (new)" if finding.fingerprint in result.new else "")
        path = _markdown_cell(finding.path)
        message = _markdown_cell(finding.message)
        lines.append(f"| {finding.severity} | {rule} | {path} | {message} |")
    lines.extend([
        "",
        f"Result: {summary['errors']} {error_label} ({summary['new_errors']} new), "
        f"{summary['warnings']} {warning_label} ({summary['new_warnings']} new). "
        f"Exit code {_exit_code(summary, strict)}.",
    ])
    return "\n".join(lines)


def render_json(result: AuditResult, *, strict: bool = False) -> str:
    total_bytes = _total_bytes(result)
    summary = _summary(result)
    return json.dumps({
        "version": 1,
        "files_scanned": len(result.files),
        "bytes": total_bytes,
        "est_tokens": (total_bytes + 3) // 4,
        "always_on": {
            "files": [file.path for file in result.files if file.scope == "always-on"],
            "est_tokens": result.always_on_tokens,
            "budget": result.always_on_budget,
        },
        "findings": [
            {**asdict(finding), "new": finding.fingerprint in result.new}
            for finding in result.findings
        ],
        "summary": summary,
        "exit_code": _exit_code(summary, strict),
    }, indent=2)


def _load_baseline(path: Path) -> Set[str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or type(payload.get("version")) is not int or payload["version"] != 1:
        raise ValueError("expected a version 1 baseline object")
    fingerprints = payload.get("fingerprints")
    if not isinstance(fingerprints, list) or not all(isinstance(item, str) for item in fingerprints):
        raise ValueError("expected a list of fingerprint strings")
    return set(fingerprints)


def _write_baseline(path: Path, findings: List[Finding]) -> None:
    payload = {"version": 1, "fingerprints": sorted({finding.fingerprint for finding in findings})}
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            json.dump(payload, stream, indent=2)
            stream.write("\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv: Optional[List[str]] = None) -> int:
    renderers = {"markdown": render_markdown, "json": render_json, "summary": render_summary}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root (default: current directory)")
    parser.add_argument("--format", choices=renderers, default="markdown", help="report format")
    parser.add_argument("--baseline", type=Path, help="baseline JSON file")
    parser.add_argument("--write-baseline", type=Path, help="write all current findings to a baseline JSON file")
    parser.add_argument("--always-on-budget", type=int, default=DEFAULT_ALWAYS_ON_BUDGET,
                        help="estimated token budget for always-on context")
    parser.add_argument("--strict", action="store_true", help="fail on new warnings as well as errors")

    try:
        args = parser.parse_args(argv)
        if args.always_on_budget < 0:
            parser.error("--always-on-budget must be non-negative")
        if not args.root.is_dir():
            parser.error(f"repository root is not a directory: {args.root}")
    except SystemExit as error:
        return error.code

    try:
        baseline = _load_baseline(args.baseline) if args.baseline else None
    except (OSError, ValueError) as error:
        print(f"Cannot read baseline {args.baseline}: {error}", file=sys.stderr)
        return 2

    try:
        result = audit(args.root, args.always_on_budget, baseline)
        if args.write_baseline:
            _write_baseline(args.write_baseline, result.findings)
            return 0
    except (OSError, UnicodeError) as error:
        print(f"Cannot complete audit: {error}", file=sys.stderr)
        return 2

    render = renderers[args.format]
    print(render(result, strict=args.strict))
    return _exit_code(_summary(result), args.strict)


if __name__ == "__main__":
    sys.exit(main())
