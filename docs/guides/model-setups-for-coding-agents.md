---
layout: default
title: "Model Setups for Coding Agents"
type: "best-practices"
difficulty: "intermediate"
time_required: "10 minutes"
prerequisites: "You use Claude Code with more than one model or with subagents"
description: "Two ways to split work between Opus, Sonnet and Haiku in Claude Code, what is known about each, and what to check first"
---

This guide compares two ways to split coding work between Claude models. It gives no verdict, because nobody has measured them against each other here.

Points were read or decided between 2026-12-18 and 2026-12-27. Model choice changes fast, so check the dates in the [field notes map](../reference/field-notes-map.md#models).

## The two setups

| | Opus orchestrator | Sonnet with an Opus advisor |
| --- | --- | --- |
| Runs the session | Opus plans, writes briefs and lands changes. It never writes the code | Sonnet runs the session |
| Writing the code | Sonnet builders build and test, in parallel when the changes do not touch the same files | Sonnet, in the main session |
| Searching | Haiku searchers return conclusions with file and line as evidence | Haiku subagents search, grep and audit diffs |
| When Opus steps in | All planning, plus one fresh Opus reviewer for each change | Before a plan locks, when an error repeats, and before calling it done |
| Setup | The [claude-orchestration-setup](https://github.com/lein-goedbloed/claude-orchestration-setup) plugin \[1\] | `claude --advisor opus` \[2\] |
| Evidence | The author's own numbers. **Unverified** | A social post. **Unverified** |

> **The advisor is being switched off.** Claude Code's documentation, read on 2026-12-27, calls the advisor deprecated. It turns off on 2027-01-05 for Claude subscriptions and Console accounts, and on 2027-01-20 for some other plans. Anthropic recommends one strong model instead. Setting `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1` keeps it on after that, in Claude Code 2.1.353 or later \[2\].

Both setups agree on three things: Haiku does the searching, a fresh review closes each change, and the main context stays small.

## What to know before you choose

- **The orchestrator's numbers.** The plugin's author reported 482 commits in a week with this split, against 243 when Opus and Fable built, and said that re-reading context cost 2.8 times more than everything Claude wrote. **Unverified:** the figures and price ratios are the author's own.
- **The plugin's setup.** A review of its files on 2026-12-20 found 3 agents and 5 skills, and no hooks, MCP servers or background programs. Its `weekly-usage.mjs` reads local transcripts and the git log, and sends nothing. Setup asks to keep Claude Code transcripts for 365 days at user level, so decide before you accept. The plugin may have changed since.
- **Python projects.** The plugin's land check covers JavaScript only. Replace it with mypy, ruff and pytest through uv.
- **The advisor's rules.** It must rank at or above the main model, and each call uses tokens at the advisor's rate on top of the main model's \[2\].
- **The post's "JEV" router** for small decisions could not be identified. **Unverified.**
- **Prices.** Check current model prices before you rely on any cost ratio. [Token counts and lean prompts](token-counts-and-lean-prompts.md#cut-cost-in-this-order) has the ones read on 2026-12-23.
- **Subagents.** Use one for parallel work, noisy output or a fresh review, not to get a better answer. Each one costs extra tokens \[3\].
- **Project threads.** Check the Threads model in Project settings. An article from the Claude Code team says threads run on Opus unless you change it, which would undo a split where Sonnet builds \[4\]. The documentation confirms the setting but not that default \[5\]. **Unverified.**

A small main context now matters mostly for cost, because running out is rare on current models. See [Watch the cost](working-with-coding-agents-late-2026.md#watch-the-cost).

## Brief each builder in files

One working pattern gives each task a brief file, a shared file of constraints and a report from the builder. A separate reviewer then reads the diff. This comes from one private project, so take it as an example. [The reviewer brief](working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) fits it.

## Settle it with a test

**Recommendation.** Run the same task under each setup and compare the token mix with the plugin's `weekly-usage.mjs`. After the shutdown dates above, the advisor side needs that environment variable.

## Sources

1. lein-goedbloed, "Claude Orchestration Setup". Files reviewed 2026-12-20. [github.com/lein-goedbloed/claude-orchestration-setup](https://github.com/lein-goedbloed/claude-orchestration-setup)
2. Claude Code Docs, "Escalate hard decisions with the advisor tool". Read 2026-12-27. [code.claude.com/docs/en/advisor](https://code.claude.com/docs/en/advisor)
3. Claude Code Docs, "Best practices for Claude Code". Read 2026-12-27. [code.claude.com/docs/en/best-practices](https://code.claude.com/docs/en/best-practices)
4. Lydia Hallie, "Rethinking Claude Code best practices", 2026-12-16. [claude.dev/blog/rethinking-claude-code-best-practices](https://claude.dev/blog/rethinking-claude-code-best-practices/)
5. Claude Code Docs, "Projects". Read 2026-12-27. [code.claude.com/docs/en/claude-projects](https://code.claude.com/docs/en/claude-projects)
