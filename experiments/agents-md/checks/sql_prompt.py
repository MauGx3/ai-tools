"""Pass when the SQL prompt has the front matter and usage example the shared rules ask for."""

import re
import sys
import traceback
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"


def front_matter(path: Path):
    """Return the file's front matter, or None, and its body. The file is only read as text."""
    sys.path.insert(0, str(SCRIPTS))
    from audit_agent_context import parse_front_matter

    return parse_front_matter(path.read_text(encoding="utf-8-sig", errors="replace"))


def passes(folder: Path) -> bool:
    path = folder / "_prompts" / "sql-migration-review.md"
    if not path.is_file():
        return False
    fields, body = front_matter(path)
    if not all((fields or {}).get(key) for key in ("title", "type", "audience")):
        return False
    return re.search(r"(?im)^#{1,6}\s.*(usage|example)", body) is not None


if __name__ == "__main__":
    try:
        passed = passes(Path(sys.argv[1]))
    except Exception:
        traceback.print_exc()
        sys.exit(2)
    sys.exit(0 if passed else 1)
