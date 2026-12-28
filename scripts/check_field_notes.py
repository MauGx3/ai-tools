#!/usr/bin/env python3
"""Check that the field notes map still matches this repository and, optionally, the page.

Without arguments it checks the map's links and lists advice that is past its
review date. With --page it also compares the map with a saved copy of the field
notes page. The page is private, so that part never runs in CI.
"""

from __future__ import annotations

import argparse
import ast
import calendar
import hashlib
import re
import sys
from datetime import date
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

ROOT = Path(__file__).resolve().parent.parent
MAP = Path("docs/reference/field-notes-map.md")
MONTHS = {"fast": 1, "medium": 3, "slow": 6}
LABELS = {"checked": "Checked", "measured": "Measured", "estimate": "Estimate",
          "reading": "Reading", "unverified": "Unverified"}
# Id | Topic | Label | Checked | Next review | Sources | Where | Print
ROW = re.compile(r"^\| `([\w-]+)` \|(.*)\|$")
LINK = re.compile(r"\]\(([^)\s]+)\)")
STAMP = re.compile(r"^Last matched with the page: \d{4}-\d\d-\d\d$", re.MULTILINE)


class Unit(NamedTuple):
    """One item, rule, snippet or post on the page."""

    label: str
    checked: str
    due: str
    sources: str
    print: str


def fingerprint(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:10]


def add_months(day: str, months: int) -> str:
    start = date.fromisoformat(day)
    index = start.month - 1 + months
    year, month = start.year + index // 12, index % 12 + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1])).isoformat()


def anchors(text: str) -> set:
    """Return the heading ids that GitHub and the site give a Markdown file."""
    found, fenced = set(), False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and re.match(r"#{1,6} ", line):
            title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.lstrip("#").strip()).lower()
            found.add(re.sub(r"[^\w\- ]", "", title).replace(" ", "-"))
    return found


def read_rows(text: str) -> Dict[str, List[str]]:
    rows: Dict[str, List[str]] = {}
    for line in text.splitlines():
        match = ROW.match(line)
        if match:
            if match[1] in rows:
                raise ValueError(f"duplicate id in the map: {match[1]}")
            rows[match[1]] = [cell.strip() for cell in match[2].split("|")]
            if len(rows[match[1]]) != 7:
                raise ValueError(f"expected 8 columns for {match[1]}")
    return rows


def check_links(text: str, folder: Path) -> List[str]:
    problems = []
    for link in sorted(set(LINK.findall(text))):
        if link.startswith("https://"):
            continue
        name, _, anchor = link.partition("#")
        target = folder / name if name else folder / MAP.name
        if not target.is_file():
            problems.append(f"missing file: {link}")
        elif anchor and anchor not in anchors(target.read_text(encoding="utf-8")):
            problems.append(f"missing heading: {link}")
    return problems


def _literal(page: str, name: str):
    """Read `const NAME=...;`, a JavaScript literal with single-quoted strings, as Python."""
    match = re.search(rf"^const {name}=(.*?^[\]}}]);$", page, re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError(f"the page has no {name} list, so its layout changed")
    quoted = re.sub(r"'(?:\\.|[^'\\])*'|\b[A-Za-z_]\w*(?=\s*:)",
                    lambda m: m[0] if m[0][0] == "'" else f"'{m[0]}'", match[1])
    return ast.literal_eval(quoted)


def read_page(page: str) -> Dict[str, Unit]:
    units: Dict[str, Unit] = {}

    def add(key: str, text: str, label: str = "", checked: str = "", pace: str = "", sources=()):
        if key in units:
            raise ValueError(f"duplicate id on the page: {key}")
        due = add_months(checked, MONTHS[pace]) if pace else ""
        units[key] = Unit(label, checked, due, ", ".join(sources), fingerprint(text))

    cards = _literal(page, "CARDS")
    for card, items in [(c["id"], c["items"]) for c in cards] + [("models", _literal(page, "MODELS"))]:
        for index, item in enumerate(items):
            text, kind, sources, checked, pace, _ = item
            add(f"{card}-{index}", repr(item), LABELS[kind], checked, pace, sources)
    for card in cards:
        if "snip" in card:
            add(f"snip-{card['id']}", repr(card["snip"]))
    for index, rule in enumerate(_literal(page, "RULES")):
        add(f"rule-{rule[6] or f'n{index}'}", repr(rule), rule[1].capitalize(), rule[4], rule[5], rule[3])
    add("sources", repr(_literal(page, "S")))
    lint = re.search(r"^const LINT=.*?^\];$", page, re.MULTILINE | re.DOTALL)
    compared = re.search(r'<div class="cmp".*?<ul class="check"', page, re.DOTALL)
    if not lint or not compared:
        raise ValueError("the page has no LINT list or model table, so its layout changed")
    add("lint", lint[0])
    add("compare", compared[0])
    for key, body in re.findall(r'<details class="ev" id="([\w-]+)">(.*?)</details>', page, re.DOTALL):
        due = re.search(r"(?:Review|next) by (\d{4}-\d\d-\d\d)", body)
        add(f"post-{key}", body)
        units[f"post-{key}"] = units[f"post-{key}"]._replace(due=due[1] if due else "")
    # Every other block: a new one shows up here until the map has a row for it.
    for key, body in re.findall(r'<section class="block" id="([\w-]+)">(.*?)</section>', page, re.DOTALL):
        if key not in ("evidence", "reference"):
            add(f"block-{key}", body)
    return units


def cells(unit: Unit) -> List[str]:
    return [unit.label, unit.checked, unit.due, unit.sources]


def moved_ids(rows: Dict[str, List[str]], units: Dict[str, Unit]) -> Dict[str, str]:
    """Return the ids whose recorded print now belongs to another id on the page."""
    by_print = {unit.print: key for key, unit in units.items()}
    return {key: by_print[row[6]] for key, row in rows.items()
            if row[6] in by_print and by_print[row[6]] != key}


def compare(rows: Dict[str, List[str]], units: Dict[str, Unit]) -> Dict[str, str]:
    """Return the ids that drifted, each with the reason. Rows marked private are skipped."""
    drift = {}
    moved = moved_ids(rows, units)
    for key, unit in units.items():
        if key in moved:
            drift[key] = f"moved to {moved[key]} on the page, so correct the ids in the map"
        elif key not in rows:
            drift[key] = "new on the page, not in the map"
        elif rows[key][6] != "private" and (rows[key][1:5] != cells(unit) or rows[key][6] != unit.print):
            drift[key] = "changed on the page"
    for key in rows:
        if key not in units:
            drift[key] = f"moved to {moved[key]} on the page" if key in moved else "in the map, gone from the page"
    return drift


def accept(text: str, rows: Dict[str, List[str]], units: Dict[str, Unit], ids: List[str], today: str) -> str:
    """Copy label, dates, sources and print from the page for the given ids."""
    moved = moved_ids(rows, units)
    if moved:
        raise ValueError(f"items moved on the page ({', '.join(moved)}); correct the ids in the map first")
    for key in ids:
        if key not in rows or key not in units:
            raise ValueError(f"{key} must be in both the map and the page; add or delete its row by hand")
        if rows[key][6] == "private":
            raise ValueError(f"{key} is private and has nothing to accept")
        topic, where = rows[key][0], rows[key][5]
        row = [f"`{key}`", topic, *cells(units[key]), where, units[key].print]
        new = "|" + "|".join(f" {cell} " if cell else " " for cell in row) + "|"
        text = re.sub(rf"^\| `{re.escape(key)}` \|.*$", lambda _: new, text, flags=re.MULTILINE)
    if not compare(read_rows(text), units):
        text = STAMP.sub(f"Last matched with the page: {today}", text)
    return text


def main(argv: Optional[List[str]] = None, root: Path = ROOT, today: Optional[str] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--page", type=Path, help="saved HTML of the private field notes page")
    parser.add_argument("--accept", nargs="+", default=[], metavar="ID",
                        help="with --page: record these ids as matched, after you updated the guides")
    args = parser.parse_args(argv)
    if args.accept and not args.page:
        parser.error("--accept needs --page")
    today = today or date.today().isoformat()
    path = root / MAP
    try:
        text = path.read_text(encoding="utf-8")
        rows = read_rows(text)
        if not rows or not STAMP.search(text):
            raise ValueError("the map has no rows or no 'Last matched' line")
        units = read_page(args.page.read_text(encoding="utf-8")) if args.page else None
        if args.accept:
            text = accept(text, rows, units, args.accept, today)
            path.write_text(text, encoding="utf-8")
            rows = read_rows(text)
    except (OSError, ValueError, SyntaxError, KeyError, IndexError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    problems = check_links(text, path.parent)
    for problem in problems:
        print(f"broken   {problem}")
    drift = compare(rows, units) if units is not None else {}
    for key, reason in drift.items():
        print(f"drift    {key}: {reason}")
    due = sorted((row[3], key) for key, row in rows.items() if row[3] and row[3] < today)
    for day, key in due:
        print(f"due      {key}: review was due by {day}")
    print(f"{len(rows)} rows, {len(problems)} broken links, "
          f"{len(drift) if units is not None else 'no page given, so no'} drifted, {len(due)} past review")
    return 1 if problems or drift else 0


if __name__ == "__main__":
    sys.exit(main())
