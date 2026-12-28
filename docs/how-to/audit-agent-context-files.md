---
title: "Audit agent context files"
type: "how-to"
layout: "default"
---

## Why this matters

Gloaguen et al. found that repository context files generally raised inference costs by more than 20%. Task success did not generally improve, and the most useful instructions covered practices specific to the repository [1].

In a small study of Claude Code and Codex CLI, Khatri found no measurable correctness change from context files. Agents used fewer tokens when they could load files on demand [2].

Keep routinely loaded instructions short and specific. A representative example can replace a long list of rules, and scoped files let agents load detailed guidance when their task calls for it [3, 5].

## Run the audit

From the repository root, run the checker with Python. It scans root agent files, GitHub Copilot instructions and prompts, and the published instructions, prompts, modes, and agents. The report estimates about one token per four UTF-8 bytes.

```bash
python scripts/audit_agent_context.py
python scripts/audit_agent_context.py --format json
```

For a single line with the file count, total and new findings by severity, and the exit code, use `--format summary`. To see the output for an empty scan, run the audit against the tests directory.

```bash
python scripts/audit_agent_context.py --root tests --format summary
```

```text
files=0 errors=0 warnings=0 new_errors=0 new_warnings=0 exit=0
```

The default report marks every finding as new. To match CI, supply the committed baseline. CI includes the report in the job summary and fails when it finds a new error. Use `--strict` to fail on new warnings too.

```bash
python scripts/audit_agent_context.py --baseline .github/agent-context-baseline.json
```

## Rules

The token budgets, emphasis count, and duplicate threshold are local audit settings derived from the guidance below.

| Rule | Severity | What to do | Sources |
| --- | --- | --- | --- |
| `frontmatter-missing` | Error | Add a closed front matter block at the start of each `*.instructions.md` so you can declare its scope. | 5 |
| `applyto-missing` | Warning | Add an `applyTo` glob that matches the files the instruction should govern. | 5 |
| `exclude-agent-invalid` | Error | Use `code-review` or `cloud-agent` for `excludeAgent`, or remove the field to include both. The audit also accepts the legacy spelling `coding-agent`. | 6 |
| `file-too-long` | Error | Trim or split files longer than 1,000 lines into focused instructions. | 5 |
| `file-heavy` | Warning | Shorten files estimated at more than 5,000 tokens and put detail in focused references. | 3, 5 |
| `always-on-heavy` | Warning | Scope guidance that applies only to some tasks. The shared budget defaults to about 2,500 tokens and can be set with `--always-on-budget`. | 1, 2, 3 |
| `shouting` | Warning | Replace repeated all-caps emphasis with plain instructions and explain why they matter. The check flags 10 or more emphasis words outside code. | 4 |
| `near-duplicate` | Warning | Consolidate copies or clarify their different use cases. The check compares bodies with at least 50 words and flags a five-word shingle similarity of 0.90 or more. | 3 |
| `broken-path` | Warning | Fix or remove unresolved local paths in active instructions and prompts. Paths can resolve from the repository root or from the file's directory. | 3 |
| `skill-frontmatter-invalid` | Error | In `SKILL.md`, set a 1–64 character name that matches the parent directory and uses lowercase letters, digits, and single hyphens between words. Provide a description of 1–1,024 characters. | 7 |
| `skill-too-long` | Warning | Move optional details to referenced files when the `SKILL.md` body exceeds 500 lines. | 7 |

GitHub's current repository instructions guide documents the `cloud-agent` spelling. [GitHub Docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)

## Audit Claude Code files too

This checker looks at structure: size, scope, duplicates, broken paths and repeated emphasis. It cannot tell whether a model still needs an instruction. In Claude Code 2.1.283 or later, `/doctor prompt-audit` covers that side. It reads `CLAUDE.md`, `AGENTS.md`, and the rules, skills, commands and subagents under `.claude/`, then proposes edits without applying them [8]. Pass a path to audit one file or folder.

```text
/doctor prompt-audit .claude/skills/deploy
```

Run it when you move to a new model, because that is when instructions go out of date [9]. The documentation does not list `.github/copilot-instructions.md` among the files it covers, so keep using this checker for Copilot files.

Neither audit enforces anything. If a rule cannot bend, use a deny rule, a hook or a CI check. See [Enforce the rules that cannot bend](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend).

## Accept or fix findings

Fix the file and rerun the audit. If you intentionally accept a finding, regenerate the baseline and review the diff before committing it. Regeneration records all current findings, so review each addition and explain in the pull request why you accepted it.

```bash
python scripts/audit_agent_context.py --write-baseline .github/agent-context-baseline.json
```

## Sources

<!-- markdownlint-disable MD034 -->

1. Gloaguen et al., "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", arXiv:2602.11988, 2026. https://arxiv.org/abs/2602.11988 (context files did not generally raise task success and raised inference cost by over 20%; repository overviews did not help; files help most for non-standard practices).
2. Khatri, "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", arXiv:2607.27250, 2026. https://arxiv.org/abs/2607.27250 (no measurable correctness effect for Claude Code or Codex CLI; on-demand files used fewer tokens; small sample).
3. Anthropic, "Effective context engineering for AI agents", 2025-09-29. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (smallest set of high-signal tokens; right altitude; canonical examples over long rule lists; just-in-time context).
4. Anthropic, "Prompting best practices". https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices (soften aggressive language; explain why an instruction matters).
5. GitHub Docs, "Using custom instructions to unlock the power of Copilot code review". https://docs.github.com/en/copilot/tutorials/customize-code-review (keep a file to about 1,000 lines at most; short, specific, imperative bullets; no vague quality goals; no external links in place of content).
6. GitHub Blog, "Unlocking the full power of Copilot code review: Master your instructions files". https://github.blog/ai-and-ml/unlocking-the-full-power-of-copilot-code-review-master-your-instructions-files/ (`excludeAgent` with `code-review` or `coding-agent`).
7. Agent Skills specification. https://agentskills.io/specification (`name` and `description` limits; keep `SKILL.md` under 500 lines and move detail to referenced files).
8. Claude Code Docs, "How Claude remembers your project", read 2026-12-27. https://code.claude.com/docs/en/memory (`/doctor prompt-audit`, the files it covers and its minimum version).
9. Lydia Hallie, "Rethinking Claude Code best practices", 2026-12-16. https://claude.dev/blog/rethinking-claude-code-best-practices/ (repeat the audit when you change models).

<!-- markdownlint-enable MD034 -->
