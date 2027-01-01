"""Stand-in for the claude command, so the tests spend no model usage."""

import json
import os
import sys
import time
import urllib.error
import urllib.request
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


def send(text: str) -> None:
    """Post text to the local server of the load check, as claude posts its context."""
    request = urllib.request.Request(
        os.environ["ANTHROPIC_BASE_URL"] + "/v1/messages",
        data=json.dumps({"messages": [{"role": "user", "content": text}]}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=10)
    except urllib.error.HTTPError:
        pass  # The server answers 400 on purpose.


def load(mode: str) -> int:
    """Act in a load check. The mode comes as an argument, because the check drops other variables."""
    if mode == "silent":
        return 1
    rules = Path("AGENTS.md")
    send(rules.read_text(encoding="utf-8") if rules.is_file() else "no rules")
    if mode == "leak":
        send((Path(os.environ["HOME"]) / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
    return 1


def main() -> int:
    if "ANTHROPIC_BASE_URL" in os.environ and os.environ.get("ANTHROPIC_API_KEY") == "dummy-key":
        return load(sys.argv[1] if sys.argv[1] != "-p" else "normal")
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
