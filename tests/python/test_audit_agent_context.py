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


def test_size_rules(tmp_path):
    write_file(tmp_path, "_modes/too-long.md", "x\n" * 1001)
    write_file(tmp_path, "_modes/too-heavy.md", "é" * 10002)
    write_file(tmp_path, "_modes/at-line-limit.md", "abc\n" * 1000)
    write_file(tmp_path, "_modes/at-token-limit.md", "x" * 20000)

    files = checker.discover_files(tmp_path)
    assert checker.estimate_tokens("ééa") == 2
    assert {
        (finding.rule, finding.severity, finding.path)
        for finding in checker.check_sizes(files, budget=2500)
    } == {
        ("file-too-long", "error", "_modes/too-long.md"),
        ("file-heavy", "warning", "_modes/too-heavy.md"),
    }


def test_always_on_budget(tmp_path):
    write_file(tmp_path, "AGENTS.md", "a" * 4000)
    write_file(tmp_path, ".github/copilot-instructions.md", "b" * 8000)
    write_file(tmp_path, "_modes/example.md", "c" * 16000)
    write_file(tmp_path, ".github/instructions/example.instructions.md", "d" * 16000)
    files = checker.discover_files(tmp_path)

    findings = checker.check_sizes(files, budget=2500)
    assert len(findings) == 1
    assert findings[0].fingerprint == "always-on-heavy:*"
    assert findings[0].path == "(always-on set)"
    assert findings[0].severity == "warning"
    assert checker.check_sizes(files, budget=3000) == []


def test_front_matter_rules(tmp_path):
    write_file(tmp_path, "_instructions/a.instructions.md", "Body\n")
    write_file(tmp_path, "_instructions/b.instructions.md", "---\ntitle: Example\n---\n")
    write_file(tmp_path, "_instructions/c.instructions.md", "---\napplyTo: >\n  scripts/*.py\n---\n")
    write_file(tmp_path, "_prompts/b.prompt.md", "Body\n")

    files = checker.discover_files(tmp_path)
    assert {
        (finding.rule, finding.severity, finding.path)
        for finding in checker.check_front_matter(files)
    } == {
        ("frontmatter-missing", "error", "_instructions/a.instructions.md"),
        ("applyto-missing", "warning", "_instructions/b.instructions.md"),
    }


def test_exclude_agent_values(tmp_path):
    for path, value in {
        "_prompts/a.prompt.md": '"code-review"',
        "_modes/b.md": "'coding-agent'",
        "_agents/c.md": "review",
        "_agents/d.md": "cloud-agent",
    }.items():
        write_file(tmp_path, path, f"---\nexcludeAgent: {value}\n---\n")

    findings = checker.check_front_matter(checker.discover_files(tmp_path))
    assert len(findings) == 1
    assert findings[0].fingerprint == "exclude-agent-invalid:_agents/c.md"
    assert findings[0].severity == "error"


def test_shouting(tmp_path):
    emphasis = "MUST ALWAYS NEVER CRITICAL IMPORTANT MANDATORY REQUIRED MUST ALWAYS NEVER"
    write_file(tmp_path, "_modes/loud.md", emphasis + "\n")
    write_file(tmp_path, "_modes/quiet.md", " ".join(emphasis.split()[:9]) + " must MUSTER\n")
    write_file(tmp_path, "_modes/backticks.md", f"```text\n{emphasis}\n```\n")
    write_file(tmp_path, "_modes/tildes.md", f"~~~text\n{emphasis}\n~~~\n")
    write_file(tmp_path, "_modes/inline.md", f"Example ``{emphasis}`` and `{emphasis}`.\n")
    write_file(tmp_path, "_modes/frontmatter.md", f"---\ntitle: {emphasis}\n---\nBody\n")

    findings = checker.check_shouting(checker.discover_files(tmp_path))
    assert len(findings) == 1
    assert findings[0].fingerprint == "shouting:_modes/loud.md"
    assert findings[0].severity == "warning"
    assert "10" in findings[0].message


def test_near_duplicates(tmp_path):
    words = [f"sample{index}" for index in range(200)]
    body = " ".join(words)
    other_body = " ".join(f"separate{index}" for index in range(200))
    write_file(tmp_path, "_prompts/z.md", f"---\ntitle: Before\n---\n{body}")
    words[100] = "different"
    near_copy = write_file(tmp_path, "_prompts/a.md", " ".join(words))
    write_file(tmp_path, "_prompts/unrelated.md", other_body)
    write_file(tmp_path, "_prompts/short-a.md", " ".join(["short"] * 49))
    write_file(tmp_path, "_prompts/short-b.md", " ".join(["short"] * 49))

    fingerprint = "near-duplicate:_prompts/a.md|_prompts/z.md"
    findings = checker.check_duplicates(list(reversed(checker.discover_files(tmp_path))))
    assert [(finding.fingerprint, finding.path, finding.severity) for finding in findings] == [
        (fingerprint, "_prompts/a.md", "warning")
    ]

    near_copy.write_text(f"---\ntitle: After\n---\n{body.upper()}", encoding="utf-8")
    findings = checker.check_duplicates(checker.discover_files(tmp_path))
    assert [finding.fingerprint for finding in findings] == [fingerprint]


def test_broken_paths(tmp_path):
    root = tmp_path / "repo"
    active = ".github/copilot-instructions.md"
    references = """\
`memory-bank/progress.md` and `docs/missing.md`
[README](../README.md#guide) and [Missing](docs/missing.md#guide)
`../../etc/passwd.txt` and `**/*.py`
`/etc/passwd.txt` and [web](https://example.com/read/me.md)

```text
`docs/in-a-fence.md`
```
"""
    write_file(root, active, references)
    write_file(root, "_instructions/example.md", references)
    write_file(root, "memory-bank/progress.md", "Exists\n")
    write_file(root, "README.md", "Exists\n")
    write_file(tmp_path, "etc/passwd.txt", "Outside the root\n")

    findings = checker.check_paths(checker.discover_files(root), root)
    assert sorted((finding.fingerprint, finding.severity) for finding in findings) == [
        (f"broken-path:{active}:../../etc/passwd.txt", "warning"),
        (f"broken-path:{active}:docs/missing.md", "warning"),
    ]


def test_skill_frontmatter(tmp_path):
    skills = {
        "pdf-tools": ("pdf-tools", "Use this skill to read PDFs."),
        "uppercase": ("PDF-Tools", "Description"),
        "repeated-hyphens": ("pdf--tools", "Description"),
        "different-directory": ("other-name", "Description"),
        "a" * 65: ("a" * 65, "Description"),
        "empty-description": ("empty-description", ""),
        "long-description": ("long-description", "a" * 1025),
        "a" * 64: ("a" * 64, "a" * 1024),
    }
    for directory, (name, description) in skills.items():
        write_file(
            tmp_path,
            f"_instructions/skills/{directory}/SKILL.md",
            f"---\nname: {name}\ndescription: '{description}'\n---\nBody\n",
        )
    missing = "_instructions/skills/missing/SKILL.md"
    write_file(tmp_path, missing, "Missing front matter\n")

    findings = checker.check_skills(checker.discover_files(tmp_path))
    invalid = set(skills) - {"pdf-tools", "a" * 64}
    expected_paths = {f"_instructions/skills/{directory}/SKILL.md" for directory in invalid}
    assert sorted((finding.rule, finding.severity, finding.path) for finding in findings) == sorted(
        ("skill-frontmatter-invalid", "error", path) for path in expected_paths | {missing}
    )


def test_skill_too_long(tmp_path):
    too_long = "_instructions/skills/long/SKILL.md"
    write_file(tmp_path, too_long, "---\nname: long\ndescription: Long example\n---\n" + "x\n" * 501)
    write_file(
        tmp_path,
        "_instructions/skills/boundary/SKILL.md",
        "---\nname: boundary\ndescription: Boundary example\n---\n" + "x\n" * 500,
    )

    findings = checker.check_skills(checker.discover_files(tmp_path))
    assert [(finding.rule, finding.severity, finding.path) for finding in findings] == [
        ("skill-too-long", "warning", too_long)
    ]


def test_render_markdown_and_json(tmp_path):
    bad = "_instructions/bad.instructions.md"
    warning = ".github/instructions/warning.instructions.md"
    write_file(tmp_path, bad, "Body\n")
    write_file(tmp_path, warning, "---\n---\n")
    write_file(tmp_path, "AGENTS.md", "Tip\n")

    result = checker.audit(tmp_path)
    report = checker.render_markdown(result)
    assert report.startswith("## Agent context audit\n")
    assert "Scanned 3 files (17 bytes, about 5 tokens)." in report
    assert "Always-on context: 1 file, about 1 token (budget 2,500)." in report
    assert "| Severity | Rule | File | Finding |" in report
    error_row = f"| error | frontmatter-missing (new) | {bad} |"
    warning_row = f"| warning | applyto-missing (new) | {warning} |"
    assert report.index(error_row) < report.index(warning_row)
    assert "Result: 1 error (1 new), 1 warning (1 new). Exit code 1." in report

    parsed = json.loads(checker.render_json(result))
    assert {
        key: parsed[key]
        for key in ("version", "files_scanned", "bytes", "est_tokens", "always_on", "summary", "exit_code")
    } == {
        "version": 1,
        "files_scanned": 3,
        "bytes": 17,
        "est_tokens": 5,
        "always_on": {"files": ["AGENTS.md"], "est_tokens": 1, "budget": 2500},
        "summary": {"errors": 1, "warnings": 1, "new_errors": 1, "new_warnings": 1},
        "exit_code": 1,
    }
    assert [finding["fingerprint"] for finding in parsed["findings"]] == [
        f"frontmatter-missing:{bad}",
        f"applyto-missing:{warning}",
    ]
    assert all(finding["new"] and finding["message"] for finding in parsed["findings"])


def test_render_summary(tmp_path):
    assert checker.render_summary(checker.audit(tmp_path)) == (
        "files=0 errors=0 warnings=0 new_errors=0 new_warnings=0 exit=0"
    )

    write_file(tmp_path, "_instructions/a.instructions.md", "Body\n")
    write_file(tmp_path, "_instructions/b.instructions.md", "---\n---\n")
    assert checker.render_summary(checker.audit(tmp_path)) == (
        "files=2 errors=1 warnings=1 new_errors=1 new_warnings=1 exit=1"
    )


def test_summary_cli(tmp_path, capsys):
    args = ["--root", str(tmp_path), "--format", "summary"]
    baseline = str(tmp_path / "baseline.json")
    bad = write_file(tmp_path, "_instructions/a.instructions.md", "Body\n")
    write_file(tmp_path, "_instructions/b.instructions.md", "---\n---\n")

    def check_report(options, counts, expected_exit):
        status = checker.main(args + options)
        assert status == expected_exit
        assert capsys.readouterr() == (f"{counts} exit={status}\n", "")

    check_report([], "files=2 errors=1 warnings=1 new_errors=1 new_warnings=1", 1)
    assert checker.main(args + ["--write-baseline", baseline]) == 0
    assert capsys.readouterr() == ("", "")
    check_report(
        ["--baseline", baseline, "--strict"],
        "files=2 errors=1 warnings=1 new_errors=0 new_warnings=0",
        0,
    )

    bad.unlink()
    warning_only = "files=1 errors=0 warnings=1 new_errors=0 new_warnings=1"
    check_report([], warning_only, 0)
    check_report(["--strict"], warning_only, 1)


def test_exit_codes(tmp_path, capsys):
    root = ["--root", str(tmp_path)]
    baseline_path = tmp_path / ".github/agent-context-baseline.json"
    baseline = ["--baseline", str(baseline_path)]
    bad = write_file(tmp_path, "_instructions/a.instructions.md", "Body\n")
    warning = write_file(tmp_path, "_instructions/b.instructions.md", "---\n---\n")

    assert checker.main(root) == 1
    assert checker.main(root + baseline) == 2
    assert checker.main(root + ["--write-baseline", str(baseline_path)]) == 0
    assert json.loads(baseline_path.read_text(encoding="utf-8")) == {
        "version": 1,
        "fingerprints": [
            "applyto-missing:_instructions/b.instructions.md",
            "frontmatter-missing:_instructions/a.instructions.md",
        ],
    }
    capsys.readouterr()
    assert checker.main(root + baseline + ["--strict", "--format", "json"]) == 0
    assert all(not finding["new"] for finding in json.loads(capsys.readouterr().out)["findings"])
    write_file(tmp_path, "_instructions/added.instructions.md", "New error\n")
    assert checker.main(root + baseline) == 1
    (tmp_path / "_instructions/added.instructions.md").unlink()

    bad.unlink()
    assert checker.main(root) == 0
    capsys.readouterr()
    assert checker.main(root + ["--strict", "--format", "json"]) == 1
    assert json.loads(capsys.readouterr().out)["exit_code"] == 1
    assert checker.main(root + baseline + ["--strict"]) == 0
    warning.unlink()
    baseline_path.write_text('{"version": 1, "fingerprints": [42]}', encoding="utf-8")
    assert checker.main(root + baseline) == 2


def test_repo_has_no_new_errors():
    root = Path(__file__).resolve().parents[2]
    baseline = root / ".github/agent-context-baseline.json"
    assert checker.main(["--root", str(root), "--baseline", str(baseline)]) == 0
