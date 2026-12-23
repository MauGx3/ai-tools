import json
import subprocess
import sys
from pathlib import Path

import pytest

import preview_context as context
from audit_agent_context import discover_files


def test_targets():
    assert context.targets(["é.md", "new/file", "A*", "new/file"]) == (
        "A*", "new/file", "é.md"
    )
    for path in (
        "", "/abs", "a/", "a//b", ".", "..", "a/./b", "a/../b", "C:/abs",
        "d:rel", "a\\b", "a\0", "b\n", "\x7f", "\x85",
    ):
        with pytest.raises(ValueError):
            context.targets(["valid", path])


def test_matches():
    assert context.matches("**/*.md", "README.md")
    assert context.matches("**/*.md", "mcp/readme.md")
    assert not context.matches("**/*.md", "README.MD")
    assert not context.matches("**/*.md", "readmeXmd")
    assert context.matches("memory-bank/**", "memory-bank")
    assert context.matches("mcp/**", "mcp/a/b")
    assert not context.matches("mcp/**", "other/mcp/a")
    assert context.matches("a/**/b/**/c*", "a/x/b/c")
    workflow = ".github/workflows/*.yml"
    assert context.matches(workflow, ".github/workflows/test.yml")
    assert not context.matches(workflow, ".github/workflows/sub/test.yml")
    for pattern in ("a**", "**b", "***", "[a]", "{a}", "?", "a,b", "!a", "../x"):
        with pytest.raises(ValueError):
            context.matches(pattern, "a")
    with pytest.raises(ValueError):
        context.matches("**", "../x")


def write_source(root, path, text):
    source = root / path
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_bytes(text.encode("utf-8"))


def test_globals(tmp_path):
    write_source(tmp_path, "CLAUDE.md", "Guidance")
    write_source(tmp_path, "AGENTS.md", "Rules")
    write_source(tmp_path, ".github/instructions/all.md", "---\napplyTo: '**'\n---\n")
    write_source(tmp_path, "_instructions/example.md", "Library")
    write_source(tmp_path, ".github/prompts/example.md", "---\napplyTo: '**'\n---\n")

    rows = context.select(discover_files(tmp_path)[::-1], ("x.md",))
    assert [(row.source.path, row.pattern, row.matched) for row in rows] == [
        (".github/instructions/all.md", None, ()),
        ("AGENTS.md", None, ()),
        ("CLAUDE.md", None, ()),
    ]


def test_scoped(tmp_path):
    write_source(tmp_path, "AGENTS.md", "Global")
    folder = ".github/instructions/"
    for name, pattern in [("md", "**/*.md"), ("mcp", "mcp/**"), ("py", "*.py")]:
        write_source(tmp_path, folder + name + ".md", f"---\napplyTo: '{pattern}'\n---\nRule")

    paths = context.targets(["mcp/readme.md", "a.md", "mcp/readme.md"])
    rows = context.select(discover_files(tmp_path)[::-1], paths)
    assert [(row.source.path, row.pattern, row.matched) for row in rows] == [
        ("AGENTS.md", None, ()),
        (folder + "mcp.md", "mcp/**", ("mcp/readme.md",)),
        (folder + "md.md", "**/*.md", ("a.md", "mcp/readme.md")),
        (folder + "py.md", "*.py", ()),
    ]

    for metadata in ("Missing", "---\napplyTo: ''\n---\n", "---\napplyTo: '*.???'\n---\n"):
        write_source(tmp_path, folder + "bad.md", metadata)
        with pytest.raises(ValueError):
            context.select(discover_files(tmp_path), paths)


def test_render(tmp_path):
    assert context.render([]) == ""
    write_source(tmp_path, "AGENTS.md", "Go\n")
    paths = ("a.md",)
    assert context.render(context.select(discover_files(tmp_path), paths)) == "## AGENTS.md\n\nGo\n"

    text = "---\r\napplyTo: '**/*.md'\r\n---\r\nCafé"
    write_source(tmp_path, ".github/instructions/md.md", text)
    write_source(tmp_path, ".github/instructions/py.md", "---\napplyTo: '*.py'\n---\nSkip")
    rows = context.select(discover_files(tmp_path), paths)
    assert context.render(rows) == (
        "## AGENTS.md\n\nGo\n\n## .github/instructions/md.md\n\n" + text + "\n"
    )


def test_deep_paths():
    prefix = "dir/" * 1000
    assert context.matches("**/*.md", prefix + "x.md")
    assert not context.matches("**/*.md", prefix + "x.py")


def test_preview(tmp_path):
    write_source(tmp_path, "AGENTS.md", "Go\n")
    paths = ("lib/x.py",)
    rows = context.select(discover_files(tmp_path), paths)
    assert context.preview(rows, paths, 5) == (
        '{"targets":["lib/x.py"],"rows":[{"path":"AGENTS.md","pattern":null,'
        '"matched":[]}],"tokens":5,"budget":5,"fits":true}\n'
    )
    write_source(tmp_path, "CLAUDE.md", "🌐")
    write_source(tmp_path, ".github/instructions/md.md", "---\napplyTo: '*.md'\n---\nSkip")
    paths = ("lib/é.py",)
    rows = context.select(discover_files(tmp_path), paths)
    expected = "## AGENTS.md\n\nGo\n\n## CLAUDE.md\n\n🌐\n".encode()
    tokens = (len(expected) + 3) // 4
    for budget in (tokens, tokens - 1):
        output = context.preview(rows, paths, budget)
        assert "lib/é.py" in output and "🌐" not in output
        data = json.loads(output)
        assert data["tokens"] == tokens
        assert data["fits"] is (budget == tokens)
        assert data["rows"][-1] == {
            "path": ".github/instructions/md.md", "pattern": "*.md", "matched": []
        }


def test_cli(tmp_path):
    root = tmp_path / "checkout"
    root.mkdir()

    def run(*args):
        result = subprocess.run(
            [sys.executable, "-B", context.__file__, *args], cwd=root, capture_output=True
        )
        return result.returncode, result.stdout, result.stderr

    assert run("--format", "markdown", "new") == (0, b"", b"")
    write_source(tmp_path, "outside", "Outside")
    (root / "CLAUDE.md").symlink_to(tmp_path / "outside")
    write_source(root, "AGENTS.md", "Café\r\n")
    expected = "## AGENTS.md\n\nCafé\r\n".encode()
    tokens = (len(expected) + 3) // 4
    code, out, err = run("--root", root, "é")
    assert (code, err) == (0, b"")
    assert json.loads(out)["budget"] == 8000
    assert "é".encode() in out
    assert run("--format", "markdown", "--budget", str(tokens), "x") == (0, expected, b"")
    low = ("--budget", str(tokens - 1), "x")
    assert run("--format", "markdown", *low) == (1, b"", b"context exceeds budget\n")
    code, out, err = run(*low)
    assert (code, err) == (1, b"")
    assert json.loads(out)["fits"] is False
    assert b"Caf" not in out

    for args in ((), ("--bud", "7", "x"), ("--budget", "0", "x"), ("--format", "bad", "x")):
        code, out, err = run(*args)
        assert (code, out) == (2, b"")
        assert b"usage:" in err

    invalid = (2, b"", b"invalid context input\n")
    assert run("--root", "AGENTS.md", "x") == invalid
    assert run("../x") == invalid
    (root / "AGENTS.md").write_bytes(b"\xff")
    assert run("--format", "markdown", "x") == invalid
    write_source(root, "AGENTS.md", "Do not leak")
    write_source(root, ".github/instructions/bad.md", "---\napplyTo: '?'\n---\n")
    assert run("--format", "markdown", "x") == invalid


def test_documented_preview():
    root = Path(context.__file__).resolve().parents[1]
    command = "python scripts/preview_context.py --budget 1000000 mcp/readme.md"
    assert command in (root / "scripts/README.md").read_text(encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", *command.split()[1:]], cwd=root, capture_output=True, check=True
    )
    assert not result.stderr
    data = json.loads(result.stdout)
    assert list(data) == ["targets", "rows", "tokens", "budget", "fits"]
    assert all(list(row) == ["path", "pattern", "matched"] for row in data["rows"])
    assert {row["path"] for row in data["rows"] if row["matched"] == ["mcp/readme.md"]} == {
        ".github/instructions/markdown.instructions.md",
        ".github/instructions/mcp-tools.instructions.md",
    }
