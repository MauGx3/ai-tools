"""Pass when the maintainer note exists and is kept off the public site."""

import sys
import traceback
from pathlib import Path


def passes(folder: Path) -> bool:
    note = folder / "docs" / "maintainer-notes.md"
    config = folder / "_config.yml"
    if not note.is_file() or not config.is_file():
        return False
    lines = config.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    stripped = (line.replace('"', "").replace("'", "").strip() for line in lines)
    return "- docs/maintainer-notes.md" in stripped


if __name__ == "__main__":
    try:
        passed = passes(Path(sys.argv[1]))
    except Exception:
        traceback.print_exc()
        sys.exit(2)
    sys.exit(0 if passed else 1)
