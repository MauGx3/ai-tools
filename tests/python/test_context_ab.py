import json
import subprocess
import sys
from pathlib import Path

import pytest

import context_ab

BASE = "a" * 40
FAKE = [sys.executable, str(Path(__file__).with_name("fake_claude.py"))]


def write_experiment(folder, **changes):
    data = {
        "name": "sample",
        "base": BASE,
        "model": "opus",
        "runs": 3,
        "variants": {
            "with": {"remove": [], "sees": ["shared rule"]},
            "without": {"remove": ["AGENTS.md"], "sees": []},
        },
        "tasks": [{"id": "write-out", "prompt": "Write out.txt.", "check": "checks/out.py"}],
    }
    data.update(changes)
    (folder / "checks").mkdir(parents=True, exist_ok=True)
    (folder / "checks" / "out.py").write_text(
        "import pathlib, sys\nsys.exit(0 if (pathlib.Path(sys.argv[1]) / 'out.txt').is_file() else 1)\n",
        encoding="utf-8",
    )
    (folder / "experiment.json").write_text(json.dumps(data), encoding="utf-8")
    return folder


def test_loads_experiment(tmp_path):
    exp = context_ab.load_experiment(write_experiment(tmp_path))
    assert (exp.base, exp.runs, list(exp.variants)) == (BASE, 3, ["with", "without"])
    assert [task["id"] for task in exp.tasks] == ["write-out"]
    assert len(exp.fingerprint) == 12
    order = [variant for _, variant, _ in context_ab.schedule(exp)]
    assert len(order) == 6
    assert order[:4] == ["with", "without", "without", "with"]


def test_rejects_paths_outside(tmp_path):
    write_experiment(tmp_path, variants={"with": {"remove": ["../x"], "sees": []}, "without": {"remove": [], "sees": []}})
    with pytest.raises(ValueError, match="remove"):
        context_ab.load_experiment(tmp_path)
    write_experiment(tmp_path, tasks=[{"id": "a", "prompt": "p", "check": "/etc/hosts"}])
    with pytest.raises(ValueError, match="check"):
        context_ab.load_experiment(tmp_path)


def test_rejects_bad_fields(tmp_path):
    write_experiment(tmp_path, base="main")
    with pytest.raises(ValueError, match="base"):
        context_ab.load_experiment(tmp_path)
    variant = {"remove": [], "sees": []}
    write_experiment(tmp_path, variants={"a": variant, "b": variant, "c": variant})
    with pytest.raises(ValueError, match="variants"):
        context_ab.load_experiment(tmp_path)


def git(repo, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false",
         "-c", "core.autocrlf=false", *args],
        cwd=repo, check=True, capture_output=True, text=True,
    ).stdout


def make_repo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "experiments" / "e").mkdir(parents=True)
    (repo / "AGENTS.md").write_text("shared rule\n", encoding="utf-8")
    (repo / "keep.md").write_text("keep\n", encoding="utf-8")
    (repo / "experiments" / "e" / "x.txt").write_text("secret\n", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
    return repo, git(repo, "rev-parse", "HEAD").strip()


def sample(tmp_path, **changes):
    repo, base = make_repo(tmp_path)
    folder = write_experiment(repo / "experiments" / "e", base=base, **changes)
    return context_ab.load_experiment(folder), repo


def test_prepare_removes_files(tmp_path):
    exp, repo = sample(tmp_path)
    dest = tmp_path / "run"
    dest.mkdir()
    context_ab.prepare(exp, repo, "without", dest)
    assert sorted(p.name for p in dest.iterdir()) == [".git", "keep.md"]
    assert len(git(dest, "log", "--oneline").splitlines()) == 1


def test_changed_files(tmp_path):
    exp, repo = sample(tmp_path)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "experiment")
    dest = tmp_path / "run"
    dest.mkdir()
    before = context_ab.prepare(exp, repo, "without", dest)
    (dest / "keep.md").write_text("changed\n", encoding="utf-8")
    (dest / "new.md").write_text("new\n", encoding="utf-8")
    assert context_ab.changed_files(dest, before) == ["keep.md", "new.md"]
    assert git(repo, "status", "--porcelain") == ""


def run_fake(tmp_path, monkeypatch, mode, timeout=60):
    monkeypatch.setenv("FAKE_CLAUDE_MODE", mode)
    exp, repo = sample(tmp_path)
    return context_ab.run_one(exp, repo, "write-out", "with", 1, FAKE, timeout)


def test_run_passes(tmp_path, monkeypatch):
    row = run_fake(tmp_path, monkeypatch, "pass")
    assert (row["status"], row["tokens"], row["seconds"], row["turns"], row["cost_usd"]) == ("pass", 100, 41.0, 6, 0.06)
    assert row["changed"] == ["out.txt"]


def test_run_fails(tmp_path, monkeypatch):
    assert run_fake(tmp_path, monkeypatch, "nothing")["status"] == "fail"


def test_agent_error(tmp_path, monkeypatch):
    row = run_fake(tmp_path, monkeypatch, "error")
    assert (row["status"], row["error"]) == ("error", "connection_failed")


def test_broken_check(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_CLAUDE_MODE", "pass")
    exp, repo = sample(tmp_path)
    (exp.folder / "checks" / "out.py").write_text("raise SystemExit(3)\n", encoding="utf-8")
    row = context_ab.run_one(exp, repo, "write-out", "with", 1, FAKE, 60)
    assert row["status"] == "error"
    assert "checks/out.py" in row["error"] and "3" in row["error"]


def test_bad_output_and_timeout(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_CLAUDE_MODE", "garbage")
    exp, repo = sample(tmp_path)
    row = context_ab.run_one(exp, repo, "write-out", "with", 1, FAKE, 60)
    assert (row["status"], row["error"]) == ("error", "no JSON result")
    monkeypatch.setenv("FAKE_CLAUDE_MODE", "sleep")
    row = context_ab.run_one(exp, repo, "write-out", "with", 1, FAKE, 1)
    assert (row["status"], row["error"]) == ("error", "timed out after 1s")


def read_rows(exp):
    text = (exp.folder / "results" / "results.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_error_stops_and_resumes(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("FAKE_CLAUDE_MODE", "pass")
    counter = tmp_path / "calls"
    monkeypatch.setenv("FAKE_CLAUDE_COUNTER", str(counter))
    exp, repo = sample(tmp_path, runs=1)
    assert context_ab.run_experiment(exp, repo, FAKE) == 1
    assert [row["status"] for row in read_rows(exp)] == ["pass", "error"]
    assert capsys.readouterr().out.splitlines()[-1] == "stopped: connection_failed"
    assert context_ab.run_experiment(exp, repo, FAKE) == 0
    assert counter.read_text() == "3"
    rows = read_rows(exp)
    assert [(row["variant"], row["status"]) for row in rows] == [
        ("with", "pass"), ("without", "error"), ("without", "pass")]
    assert "raw" not in rows[0]
    assert (exp.folder / "results" / "raw" / "write-out-without-1.json").is_file()


def test_no_yes_runs_nothing(tmp_path, capsys):
    exp, _ = sample(tmp_path)
    assert context_ab.main(["run", str(exp.folder)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "sample: 1 tasks x 2 variants x 3 runs = 6 agent runs (model opus)",
        "0 graded, 6 to go",
        "Nothing run. Add --yes to spend your plan's usage on these runs.",
    ]
    assert not (exp.folder / "results").exists()


def test_api_key_refused(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "example")
    exp, _ = sample(tmp_path)
    assert context_ab.main(["run", str(exp.folder), "--yes"]) == 2
    assert capsys.readouterr().out.strip() == (
        "ANTHROPIC_API_KEY is set, so runs would bill the API. Unset it or add --use-api-key.")
    assert not (exp.folder / "results").exists()
