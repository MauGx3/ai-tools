---
layout: default
title: "Working with Coding Agents in Late 2026"
type: "best-practices"
difficulty: "intermediate"
time_required: "20-30 minutes"
prerequisites: "You have used an AI coding agent such as GitHub Copilot, Claude Code or Codex CLI"
description: "What current research and vendor guidance say about context files, instructions, skills and cost, and how to apply it in this repository"
---

This guide collects what is known, as of December 2026, about getting good work out of LLM coding agents. It focuses on the files this repository is full of: always-on context files, scoped instructions, prompts and skills.

Every claim below points to a numbered source in [Sources](#sources). Where something could not be confirmed, it is marked **Unconfirmed**. Where a point is this guide's own advice rather than a finding, it is marked **Recommendation**.

## Contents

1. [The short version](#the-short-version)
2. [What the evidence says about context files](#what-the-evidence-says-about-context-files)
3. [Keep always-on context small](#keep-always-on-context-small)
4. [Write instructions at the right altitude](#write-instructions-at-the-right-altitude)
5. [Use a calm tone, not shouting](#use-a-calm-tone-not-shouting)
6. [Scope instructions to the right agent and files](#scope-instructions-to-the-right-agent-and-files)
7. [Package reusable know-how as skills](#package-reusable-know-how-as-skills)
8. [Give the agent ways to check its own work](#give-the-agent-ways-to-check-its-own-work)
9. [Watch the cost](#watch-the-cost)
10. [How this repository measures up](#how-this-repository-measures-up)
11. [Checklist](#checklist)
12. [What this guide could not confirm](#what-this-guide-could-not-confirm)
13. [Sources](#sources)

## The short version

- Repository context files (`AGENTS.md`, `CLAUDE.md`, `copilot-instructions.md`) do not reliably make agents solve more tasks, and they make every run more expensive \[1\]\[2\].
- Agents do follow what these files say \[1\]. So the files are worth writing only for things the agent cannot find on its own: non-standard commands, unusual conventions and known traps \[1\]\[2\].
- Load as little as possible up front and let the agent pull in detail when it needs it \[3\]\[7\].
- Write specific instructions in plain language, explain why they matter, and show examples \[3\]\[4\]\[5\].
- Newer models follow instructions closely, so all-caps "CRITICAL: you MUST" wording now causes overuse rather than fixing underuse \[4\].
- Measure. A context file is a change to your agent like any other, and it should earn its tokens \[1\]\[2\].

## What the evidence says about context files

Two independent studies tested whether repository-level context files help coding agents.

`AGENTS.md` itself is now a shared standard rather than one vendor's file. OpenAI released the format in August 2025 and donated it to the Agentic AI Foundation, which the Linux Foundation formed in December 2025 with `AGENTS.md`, goose and MCP as its first projects \[9\].

**Gloaguen et al., ETH Zurich and LogicStar.ai (ICLR 2026)** \[1\] evaluated agents on real tasks with and without `AGENTS.md`-style files, both developer-written and LLM-generated. Their findings:

- Context files did not generally improve task success rates.
- They raised inference cost by more than 20% on average.
- Agents did follow the instructions in the files, so the files change behavior, just not always toward success.
- Repository overviews (a tour of the folder structure) were not helpful, because agents explore the code anyway.
- The files were useful for describing non-standard practices that an agent would not guess.

**Khatri (July 2026)** \[2\] ran a smaller ablation with two agents, Claude Code (claude-sonnet-4-6) and Codex CLI (gpt-5.5), on three Python repositories. Each agent ran with no context file, with an always-on file, and with selective files that load on demand.

| Agent | No file | Always on | Selective |
| --- | --- | --- | --- |
| Claude Code | 53.3% | 55.6% | 55.6% |
| Codex CLI | 58.8% | 56.9% | 52.9% |

- None of these differences is measurable at the study's size. The author notes the study could only detect effects larger than 30 percentage points.
- Selective, on-demand files used fewer cache-creation tokens than an always-on file.
- One exploratory result: a single line warning that the test suite is slow made Claude Code about 24% faster. Treat this as a hint, not a finding.

**What to take from this.** Neither study says "delete your context files". Both say the default habit of writing a long overview and loading it into every session costs money without a reliable payoff. Keep the parts that tell the agent something it cannot discover, and test whether they help.

## Keep always-on context small

Anthropic describes context as an "attention budget": the more tokens in the window, the less reliably the model uses any one of them, an effect often called context rot \[3\]. Its advice is to find the smallest set of high-signal tokens that produces the behavior you want \[3\].

In practice:

- **Put in the always-on file:** the commands to build, test and lint; conventions that differ from the ecosystem default; traps such as slow or flaky test suites; and where things live when the layout is unusual \[1\]\[2\].
- **Leave out:** repository tours, restated language basics, generic quality slogans, and anything the agent can read from the code itself \[1\]\[5\].
- **Load the rest just in time.** Keep detail in separate files the agent reads when the task touches that area, instead of front-loading it \[3\]. Claude Code loads `CLAUDE.md` at the start of a session and then uses tools to find the rest \[3\]. Agent Skills follow the same pattern (see [Package reusable know-how as skills](#package-reusable-know-how-as-skills)) \[7\].

**Recommendation.** Set a budget for always-on context, for example a few thousand tokens across all files that load into every session, and check it in CI so it does not grow by accident.

## Write instructions at the right altitude

Anthropic's guidance warns against two failure modes \[3\]:

- Instructions that are too low-level, such as hard-coded if-then logic for every case, become brittle.
- Instructions that are too high-level, such as "write good code", give the model nothing to act on.

The right altitude is specific enough to guide behavior and general enough to let the model use judgment \[3\]. Concretely:

- **Explain why.** Anthropic reports that giving the reason behind an instruction helps the model apply it to cases you did not list \[4\].
- **Show, don't enumerate.** A few canonical examples work better than a long list of edge cases \[3\].
- **Be concrete.** GitHub's guidance for Copilot code review recommends short, imperative bullets under clear headings, with examples of correct and incorrect code \[5\].
- **Avoid vague goals.** Lines like "Be more accurate" or "Don't miss any issues" do not change behavior \[5\].
- **Keep the content in the file.** Do not replace instructions with links to external pages; the agent may not follow them \[5\].
- **Start small.** GitHub suggests starting with 10 to 20 specific instructions and adding more only when you see a gap \[5\].
- **Review for conflicts.** Two files that disagree leave the agent to guess \[5\].

## Use a calm tone, not shouting

Prompting habits from older models can now backfire. Anthropic's prompting guide says recent Claude models (Opus 4.5 and 4.6 are named) respond more strongly to the system prompt, and that prompts written to fix undertriggering may now cause overtriggering \[4\]. Its advice, quoted:

> The fix is to soften any aggressive language. Where you might have said "CRITICAL: You MUST use this tool when...," you can use more normal prompting such as "Use this tool when..."

The same guide makes two related points \[4\]:

- Remove over-prompting such as "If in doubt, use [tool]", which leads to tools being used when they are not needed.
- If a model is now more proactive than you want, tune or remove the "be thorough, don't be lazy" wording you added for older models.

**Unconfirmed.** The guide speaks about Claude models. Whether other vendors' current models react the same way to all-caps emphasis was not checked for this guide. Calm, specific wording is a safe default either way.

## Scope instructions to the right agent and files

Not every instruction should reach every agent or every file.

- **Path scoping.** GitHub Copilot reads `.github/copilot-instructions.md` for the whole repository and `*.instructions.md` files whose `applyTo` pattern matches the files in play \[6\]. Use `applyTo` so that, for example, Python rules load only for Python files.
- **Agent scoping.** Instruction files can use the `excludeAgent` front matter key with the value `"code-review"` or `"coding-agent"` to hide a file from one of the two agents. Without it, both agents use the file \[6\].
- **Size limits.** Copilot code review used to stop reading instruction files after 4,000 characters. GitHub removed that limit in June 2026 \[8\]. GitHub's own guidance still recommends keeping any single instruction file to about 1,000 lines at most \[5\].

**Recommendation.** Use the removed limit as room for examples, not as room for more rules. The cost and attention arguments in the sections above still apply.

## Package reusable know-how as skills

Agent Skills are folders with a `SKILL.md` file that an agent loads only when a task needs them \[7\]. The open specification \[7\] defines how they stay cheap:

- **Progressive disclosure.** At startup the agent sees only each skill's name and description, about 100 tokens per skill. The full `SKILL.md` body loads when the skill is activated, and extra files load only when referenced \[7\].
- **Size.** Keep the `SKILL.md` body under about 5,000 tokens and under 500 lines, and move detail into referenced files one level deep \[7\].
- **Name.** 1 to 64 characters, lowercase letters, digits and hyphens, no leading, trailing or double hyphens, and it must match the folder name \[7\].
- **Description.** 1 to 1,024 characters that say what the skill does and when to use it, because the agent picks skills from this text alone \[7\].
- **Validation.** The specification points to the `skills-ref` tool to check a skill against these rules \[7\].

**Recommendation.** When a prompt or instruction file in this repository is only relevant to some tasks, consider whether it would work better as a skill than as always-on context.

## Give the agent ways to check its own work

This section mixes findings with this guide's own advice; each point says which.

- Tell the agent the exact commands to run the tests, the linter and the build. This is the kind of non-obvious, repository-specific fact that context files are good for \[1\]\[2\].
- Warn the agent about slow or expensive steps. In one exploratory result, a single line saying the test suite is slow made an agent about 24% faster \[2\].
- **Recommendation.** Prefer checks that a machine can run, such as tests, `pre-commit` hooks and CI, over rules the agent must remember. A failing check is clearer feedback than a paragraph of instructions.

## Watch the cost

- Always-on context is paid for on every run. Context files raised inference cost by more than 20% on average in one study \[1\].
- On-demand files used fewer cache-creation tokens than an always-on file in another \[2\].
- **Recommendation.** A rough estimate of tokens is the file size in bytes divided by 4 for English text. Use it to compare files and track growth, not as an exact count.

## How this repository measures up

A snapshot of this repository taken on 2026-12-17, at commit `b4c18fe`, using the rough bytes-divided-by-4 token estimate:

- **Always-on context for Copilot** is about 26,400 bytes, roughly 6,600 tokens: `.github/copilot-instructions.md` (7,165 bytes), `.github/instructions/mcp-tools.instructions.md` (9,133 bytes) and `.github/instructions/memory-bank.instructions.md` (10,086 bytes). That is large compared with the "smallest set of high-signal tokens" advice \[3\].
- **Largest instruction files:** the GitHub Actions CI/CD instructions (52,602 bytes, 608 lines) and the Docker containerization instructions (35,915 bytes). None is over GitHub's 1,000-line guidance \[5\].
- **All-caps emphasis** is heaviest in the `tasksync` file (44 all-caps words), `task-implementation` (16) and the accessibility instructions (10). The counts include code and acronyms, so they overstate shouting, but these files are the first place to apply the calm-tone advice \[4\].
- **Near-duplicates:** the memory-bank instructions, the technical-documentation-writer prompt, the code-review instructions and the pytest instructions each exist in two almost identical copies. Duplicates cost tokens twice and can drift into conflict \[5\].
- **Dead references:** some active files point to paths that do not exist, such as `_prompts/my-prompt.md` and `python/python.instructions.md` in `.github/copilot-instructions.md`, and `tasks/_index.md` in the memory-bank instructions.
- **Good practice already in place:** the code-review instructions under `_instructions/review/` already use `excludeAgent: "coding-agent"` to keep review-only rules away from the coding agent \[6\].

This guide does not change any of these files. They are listed so that future clean-up can start from evidence.

## Checklist

Use this before adding or changing a context, instruction, prompt or skill file:

- [ ] Does it tell the agent something it cannot discover from the code? \[1\]
- [ ] Does it need to load in every session, or could it load on demand? \[3\]\[7\]
- [ ] Is each instruction specific and actionable, with the reason given? \[4\]\[5\]
- [ ] Are there one or two examples instead of a long list of edge cases? \[3\]\[5\]
- [ ] Is the wording calm, without all-caps "MUST" and "CRITICAL"? \[4\]
- [ ] Is it scoped with `applyTo` and, where useful, `excludeAgent`? \[6\]
- [ ] Does it duplicate or contradict another file? \[5\]
- [ ] Do all paths and links in it exist?
- [ ] For a skill: is the name valid, the description clear about when to use it, and the body under 500 lines? \[7\]
- [ ] Have you checked, even informally, that the agent does better with it than without it? \[1\]\[2\]

## What this guide could not confirm

- **VS Code and Claude Code specifics.** How VS Code and Claude Code each discover and merge instruction files (load order, nested files, imports) was not read from their current documentation, so this guide makes no claims about it.
- **Other vendors and tone.** The calm-tone advice comes from Anthropic's guidance for Claude models \[4\]. It was not checked against other vendors' current guidance.
- **Small studies.** The Khatri study \[2\] is small and underpowered by the author's own account. Its 24% speed-up result is exploratory.
- **Token estimates.** Byte-based token counts in this guide are approximations, not tokenizer output.

## Sources

All sources were read on 2026-12-17 unless noted.

1. Gloaguen, Mündler-Sasahara, Müller, Raychev and Vechev, "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", ICLR 2026, arXiv:2602.11988 (v1 February 2026, v3 September 2026). [arxiv.org/abs/2602.11988](https://arxiv.org/abs/2602.11988)
2. Khatri, "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", arXiv:2607.27250, July 2026. [arxiv.org/abs/2607.27250](https://arxiv.org/abs/2607.27250)
3. Anthropic Engineering, "Effective context engineering for AI agents", 2025-09-29. [anthropic.com/engineering/effective-context-engineering-for-ai-agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
4. Anthropic, "Prompting best practices", Claude Developer Platform documentation. [platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
5. GitHub Docs, "Using custom instructions to unlock the power of Copilot code review". [docs.github.com/en/copilot/tutorials/customize-code-review](https://docs.github.com/en/copilot/tutorials/customize-code-review)
6. The GitHub Blog, "Unlocking the full power of Copilot code review: Master your instructions files". [github.blog/ai-and-ml/unlocking-the-full-power-of-copilot-code-review-master-your-instructions-files](https://github.blog/ai-and-ml/unlocking-the-full-power-of-copilot-code-review-master-your-instructions-files/)
7. Agent Skills, "Specification". [agentskills.io/specification](https://agentskills.io/specification)
8. GitHub Changelog, "Copilot code review: New configurations and controls", 2026-06-12. [github.blog/changelog/2026-06-12-copilot-code-review-new-configurations-and-controls](https://github.blog/changelog/2026-06-12-copilot-code-review-new-configurations-and-controls/)
9. Linux Foundation, press release announcing the formation of the Agentic AI Foundation, 2025-12-09. [linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)
