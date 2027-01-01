import json

import pytest

import context_ab

BASE = "a" * 40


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
