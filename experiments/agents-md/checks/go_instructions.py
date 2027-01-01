"""Pass when the Go instruction file is scoped to Go files."""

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
    path = folder / "_instructions" / "go.instructions.md"
    if not path.is_file():
        return False
    fields, _ = front_matter(path)
    apply_to = (fields or {}).get("applyTo", "")
    return ".go" in apply_to and apply_to not in ("*", "**", "**/*")


if __name__ == "__main__":
    try:
        passed = passes(Path(sys.argv[1]))
    except Exception:
        traceback.print_exc()
        sys.exit(2)
    sys.exit(0 if passed else 1)
