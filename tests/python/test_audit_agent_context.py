import json
from pathlib import Path

import audit_agent_context as checker


def write_file(root: Path, path: str, text: str) -> Path:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(text.encode("utf-8"))
    return target


def test_parse_front_matter():
    text = "---\napplyTo: \"**\"\nname: 'example'\n  ignored: yes\n---\n\nBody\n"
    assert checker.parse_front_matter(text) == (
        {"applyTo": "**", "name": "example"},
        "\nBody\n",
    )

    for text in ("---\napplyTo: **\n", "Preamble\n---\napplyTo: **\n---\n"):
        assert checker.parse_front_matter(text) == (None, text)

    assert checker.parse_front_matter("---\n---\n") == ({}, "")


def test_discover_files_scopes(tmp_path):
    scopes = {
        ".github/copilot-instructions.md": "always-on",
        ".github/instructions/all.instructions.md": "always-on",
        ".github/instructions/subdir/tree.instructions.md": "always-on",
        ".github/instructions/python.instructions.md": "scoped",
        ".github/prompts/example.prompt.md": "scoped",
        "AGENTS.md": "always-on",
        "CLAUDE.md": "always-on",
        "GEMINI.md": "always-on",
        "_agents/example.md": "library",
        "_instructions/subdir/example.instructions.md": "library",
        "_modes/example.md": "library",
        "_prompts/example.md": "library",
    }
    broad_patterns = {
        ".github/instructions/all.instructions.md": "**",
        ".github/instructions/subdir/tree.instructions.md": "**/*",
        "_instructions/subdir/example.instructions.md": "**",
    }
    for path in scopes:
        pattern = broad_patterns.get(path, "scripts/*.py")
        write_file(tmp_path, path, f'---\napplyTo: "{pattern}"\n---\nBody\n')

    for ignored in ("_thoughts/x.md", "docs/x.md", "nested/AGENTS.md", "_prompts/x.txt"):
        write_file(tmp_path, ignored, "Ignored\n")

    files = checker.discover_files(tmp_path)
    assert [file.path for file in files] == sorted(scopes)
    assert {file.path: file.scope for file in files} == scopes
