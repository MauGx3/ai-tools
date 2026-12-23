import pytest

import preview_context as context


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
