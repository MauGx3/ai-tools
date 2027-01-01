"""Stand-in for the claude command, so the tests spend no model usage."""

import json
import os
import time
from pathlib import Path

RESULT = {
    "type": "result",
    "subtype": "success",
    "is_error": False,
    "result": "done",
    "total_cost_usd": 0.06,
    "num_turns": 6,
    "duration_ms": 41000,
    "permission_denials": [],
    "usage": {
        "input_tokens": 10,
        "cache_creation_input_tokens": 20,
        "cache_read_input_tokens": 30,
        "output_tokens": 40,
    },
}


def count_call() -> int:
    """Count calls in the file named by FAKE_CLAUDE_COUNTER."""
    counter = os.environ.get("FAKE_CLAUDE_COUNTER")
    if not counter:
        return 0
    calls = int(Path(counter).read_text() or 0) + 1 if Path(counter).exists() else 1
    Path(counter).write_text(str(calls))
    return calls


def main() -> int:
    mode = os.environ.get("FAKE_CLAUDE_MODE", "pass")
    if count_call() == 2:
        mode = "error"
    if mode == "sleep":
        time.sleep(10)
    if mode == "garbage":
        print("not json")
        return 0
    if mode == "pass":
        Path("out.txt").write_text("done\n", encoding="utf-8")
    if mode == "error":
        failed = dict(RESULT, is_error=True, terminal_reason="api_error", api_error="connection_failed")
        print(json.dumps(failed))
        return 1
    print(json.dumps(RESULT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
