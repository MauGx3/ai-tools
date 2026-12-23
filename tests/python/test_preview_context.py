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
