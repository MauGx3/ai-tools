from pathlib import Path

import pytest

import check_field_notes as notes

PAGE = r"""
<section class="block" id="todo">private</section>
<section class="block" id="evidence">
<details class="ev" id="one">Review by 2027-03-23 text</details>
</section>
<div class="cmp">x</div><ul class="check" id="list-models">
<script>
const S={
 a:['A, it\'s: here','https://example.com'],
 b:['B','']
};
const CARDS=[
 {id:'card',title:'T',items:[
  ['Do it: don\'t wait.','checked',['a','b'],'2026-12-27','fast','one']
 ],snip:['Name','line\n  \\\n end']}
];
const MODELS=[
 ['Pick one.','reading',['b'],'2026-08-31','slow','one']
];
const RULES=[
 ['Old habit','avoid','Because.',['a'],'2026-12-23','medium','habit'],
 ['Other','holds','Fine.',['b'],'2026-12-23','medium','']
];
const LINT=[
 ['habit',/old|'habit/g,'Old habit']
];
</script>
"""
IDS = ["card-0", "models-0", "snip-card", "rule-habit", "rule-n1", "sources", "lint", "compare", "post-one"]


@pytest.fixture
def repo(tmp_path):
    folder = tmp_path / notes.MAP.parent
    folder.mkdir(parents=True)
    (folder / "guide.md").write_text("# Guide\n\n```\n# not a heading\n```\n\n## Do it now\n", encoding="utf-8")
    rows = [f"| `{key}` | Topic | | | | | [Guide](guide.md#do-it-now) | |" for key in IDS]
    rows.append("| `block-todo` | To-dos | | | | | Kept private | private |")
    (tmp_path / notes.MAP).write_text(
        "Last matched with the page: 2026-01-01\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    (tmp_path / "page.html").write_text(PAGE, encoding="utf-8")
    return tmp_path


def run(repo, *args, today="2026-12-28"):
    return notes.main([str(arg) for arg in args], root=repo, today=today)


def replace(path: Path, old: str, new: str):
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_reads_dates_and_labels():
    units = notes.read_page(PAGE)
    assert units["card-0"][:4] == ("Checked", "2026-12-27", "2027-01-27", "a, b")
    assert units["models-0"][:3] == ("Reading", "2026-08-31", "2027-02-28")
    assert units["rule-habit"].label == "Avoid"
    assert units["post-one"].due == "2027-03-23"


def test_accept_then_no_drift(repo, capsys):
    page = repo / "page.html"
    assert run(repo, "--page", page) == 1
    assert run(repo, "--page", page, "--accept", *IDS[:-1]) == 1
    assert "2026-01-01" in (repo / notes.MAP).read_text(encoding="utf-8")
    assert run(repo, "--page", page, "--accept", IDS[-1]) == 0
    assert "Last matched with the page: 2026-12-28" in (repo / notes.MAP).read_text(encoding="utf-8")
    assert run(repo, "--page", page) == 0
    assert "0 drifted" in capsys.readouterr().out


@pytest.mark.parametrize("old, new, expected", [
    ("Do it: don", "Do that: don", "card-0: changed"),
    ("'2026-12-27','fast'", "'2026-12-28','fast'", "card-0: changed"),
    ("https://example.com", "https://example.org", "sources: changed"),
    ("<div class=\"cmp\">x", "<div class=\"cmp\">y", "compare: changed"),
    ("2027-03-23 text", "2027-03-23 other", "post-one: changed"),
    ("\n];\nconst RULES", ",\n ['New.','checked',['a'],'2026-12-27','fast','one']\n];\nconst RULES", "models-1: new"),
    ("</section>\n<div", "</section>\n<section class=\"block\" id=\"extra\">x</section>\n<div", "block-extra: new"),
    ("'medium','habit'", "'medium','renamed'", "rule-habit: in the map, gone"),
])
def test_reports_drift(repo, capsys, old, new, expected):
    page = repo / "page.html"
    run(repo, "--page", page, "--accept", *IDS)
    capsys.readouterr()
    replace(page, old, new)
    assert run(repo, "--page", page) == 1
    assert expected in capsys.readouterr().out


def test_refuses_to_accept_moved_items(repo, capsys):
    page = repo / "page.html"
    run(repo, "--page", page, "--accept", *IDS)
    before = (repo / notes.MAP).read_text(encoding="utf-8")
    replace(page, "const MODELS=[\n", "const MODELS=[\n ['First.','checked',['a'],'2026-12-27','fast','one'],\n")
    assert run(repo, "--page", page) == 1
    assert "models-0: moved to models-1" in capsys.readouterr().out
    assert run(repo, "--page", page, "--accept", "models-0") == 2
    assert (repo / notes.MAP).read_text(encoding="utf-8") == before


def test_private_rows_are_not_compared(repo):
    page = repo / "page.html"
    run(repo, "--page", page, "--accept", *IDS)
    replace(page, ">private<", ">changed<")
    assert run(repo, "--page", page) == 0
    assert run(repo, "--page", page, "--accept", "block-todo") == 2


def test_broken_links_fail_and_overdue_does_not(repo, capsys):
    run(repo, "--page", repo / "page.html", "--accept", *IDS)
    assert run(repo, today="2027-01-28") == 0
    assert "due      card-0" in capsys.readouterr().out
    replace(repo / "docs/reference/guide.md", "## Do it now", "## Later")
    assert run(repo) == 1
    assert "missing heading" in capsys.readouterr().out


def test_changed_page_layout_is_an_error(repo):
    replace(repo / "page.html", "const CARDS=", "const ITEMS=")
    assert run(repo, "--page", repo / "page.html") == 2


def test_repository_map_is_valid():
    assert notes.main([]) == 0
