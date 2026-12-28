---
layout: default
title: "Working with Coding Agents in Late 2026"
type: "best-practices"
difficulty: "intermediate"
time_required: "30-40 minutes"
prerequisites: "You have used an AI coding agent such as GitHub Copilot, Claude Code or Codex CLI"
description: "What current research and vendor guidance say about context files, instructions, skills, enforcement, unattended runs and cost, and how to apply it in this repository"
---

This guide collects what is known, as of December 2026, about getting good work out of LLM coding agents. It focuses on the files this repository is full of: always-on context files, scoped instructions, prompts and skills.

Every claim below points to a numbered source in [Sources](#sources). Where something could not be confirmed, it is marked **Unconfirmed**. Where a point is this guide's own advice rather than a finding, it is marked **Recommendation**.

Three topics have their own pages: [token counts and lean prompts](token-counts-and-lean-prompts.md), [plans for coding agents](plans-for-coding-agents.md) and [model setups](model-setups-for-coding-agents.md). [Status of common prompting rules](../reference/prompting-rules-status.md) says which older habits still hold. The [field notes map](../reference/field-notes-map.md) lists each piece of advice with its label and its next review date.

## Contents

1. [The short version](#the-short-version)
2. [What the evidence says about context files](#what-the-evidence-says-about-context-files)
3. [Keep always-on context small](#keep-always-on-context-small)
4. [Write instructions at the right altitude](#write-instructions-at-the-right-altitude)
5. [Use a calm tone, not shouting](#use-a-calm-tone-not-shouting)
6. [Scope instructions to the right agent and files](#scope-instructions-to-the-right-agent-and-files)
7. [Package reusable know-how as skills](#package-reusable-know-how-as-skills)
8. [Give the agent ways to check its own work](#give-the-agent-ways-to-check-its-own-work)
9. [Enforce the rules that cannot bend](#enforce-the-rules-that-cannot-bend)
10. [Let an agent run without you](#let-an-agent-run-without-you)
11. [Watch the cost](#watch-the-cost)
12. [How this repository measures up](#how-this-repository-measures-up)
13. [Checklist](#checklist)
14. [What this guide could not confirm](#what-this-guide-could-not-confirm)
15. [Open questions and cheap experiments](#open-questions-and-cheap-experiments)
16. [Sources](#sources)

## The short version

- Repository context files (`AGENTS.md`, `CLAUDE.md`, `copilot-instructions.md`) do not reliably make agents solve more tasks, and they make every run more expensive \[1\]\[2\].
- Agents do follow what these files say \[1\]. So the files are worth writing only for things the agent cannot find on its own: non-standard commands, unusual conventions and known traps \[1\]\[2\].
- Load as little as possible up front and let the agent pull in detail when it needs it \[3\]\[7\].
- Write specific instructions in plain language, explain why they matter, and show examples \[3\]\[4\]\[5\].
- Newer models follow instructions closely, so all-caps "CRITICAL: you MUST" wording now causes overuse rather than fixing underuse \[4\]\[11\].
- A "never" in a context file is a request. If a rule cannot bend, enforce it with a deny rule, a hook or a CI check \[10\]\[11\].
- Before an agent runs unattended, decide what done means, what it may touch, what stops it and who approves the result \[11\].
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
- **Leave out:** repository tours, restated language basics, generic quality slogans, and anything the agent can read from the code itself \[1\]\[5\]\[11\]. A description of the code also goes out of date \[10\].
- **Load the rest just in time.** Keep detail in separate files the agent reads when the task touches that area, instead of front-loading it \[3\]. Claude Code loads `CLAUDE.md` at the start of a session and then uses tools to find the rest \[3\]. Agent Skills follow the same pattern (see [Package reusable know-how as skills](#package-reusable-know-how-as-skills)) \[7\].

- **Move procedures out.** State the goal and let the agent choose the steps. A real procedure, such as a release, fits better in a skill \[10\].
- **Separate instructions from memory. Recommendation.** Instructions say how to work. Memory holds facts about people and projects. What changes from week to week belongs in neither.
- **Cut what the tools already say. Recommendation.** A tool that explains its own procedure each time it loads does not need the same procedure in the always-on file.

**Recommendation.** Set a budget for always-on context, for example a few thousand tokens across all files that load into every session, and check it in CI so it does not grow by accident. This repository uses 2,500 tokens. Measure what loads in every session before you trim, because the largest file is not always the one you expect.

## Write instructions at the right altitude

Anthropic's guidance warns against two failure modes \[3\]:

- Instructions that are too low-level, such as hard-coded if-then logic for every case, become brittle.
- Instructions that are too high-level, such as "write good code", give the model nothing to act on.

The right altitude is specific enough to guide behavior and general enough to let the model use judgment \[3\]. Concretely:

- **Explain why.** Anthropic reports that giving the reason behind an instruction helps the model apply it to cases you did not list \[4\]. It also shows where the rule does not apply: "use the auth helper in API routes, because it refreshes expired tokens" keeps the helper out of other code \[10\].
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

Claude Code's documentation now lists capitals, "think hard" and "be thorough" under advice you can drop with current models. The effort setting does that job, although `ultrathink` still asks for deeper reasoning on one turn \[11\].

**Audit after a model change.** In Claude Code, `/doctor prompt-audit` checks instruction files, rules and skills for lines written for older models, dead references and contradictions. It proposes edits and changes nothing until you ask. It needs version 2.1.283 or later \[12\].

The 2025 post "Claude Code Best Practices", kept in `_thoughts/third-party/`, recommends adding emphasis such as "IMPORTANT". It also describes approving commands one by one and skipping permissions for long jobs. The December 2026 article \[10\] replaces that advice, so treat the older post as history.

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

The skill list is a cost of its own:

- **Turn off whole plugins to shrink it. Measured** in [claude-skills-kb](https://github.com/MauGx3/claude-skills-kb) on 2026-11-07: 367 enabled skills took about 30,000 characters. That overflowed the listing budget, 1% of context, so about 200 skills showed by name only. Skill overrides do not apply to plugin skills \[22\].
- **Keep routing small. Measured** in the same repository: its always-loaded `CLAUDE.md` is about 490 tokens and capped at 2,500 characters, while the full table of 88 routes loads on demand. A weekly check catches files that disagree with each other, though it cannot see which plugins are live \[22\].
- **List skills only to settle ties. Recommendation.** Each skill's description already says when to use it. Ask the agent to name the skill it used, so you can check that the right one ran.

**Before you install someone else's skill or plugin,** read every file and answer three questions: what runs on its own, what it reaches, and who keeps it up. Say what you did not check. **Recommendation.**

## Give the agent ways to check its own work

This section mixes findings with this guide's own advice; each point says which.

- Tell the agent the exact commands to run the tests, the linter and the build. This is the kind of non-obvious, repository-specific fact that context files are good for \[1\]\[2\].
- Warn the agent about slow or expensive steps. In one exploratory result, a single line saying the test suite is slow made an agent about 24% faster \[2\].
- **Recommendation.** Prefer checks that a machine can run, such as tests, `pre-commit` hooks and CI, over rules the agent must remember. A failing check is clearer feedback than a paragraph of instructions.
- **Write the acceptance tests first.** For a change that could look right and still be wrong, have the tests written before the code, read them yourself and commit them. Aim them at results that look fine and are still wrong. Then stop the agent from editing them \[10\].
- **Ask for evidence.** Request the command and its output, or a screenshot. "All tests pass" says little on its own \[11\].
- **Use a baseline.** List old problems without blocking, and fail only on new errors. This repository's [context audit](../how-to/audit-agent-context-files.md) works this way.
- **Use a fresh reviewer.** Give it the diff and the requirement, not the author's reasoning. Handing the same task to a subagent does not make the answer better, and it costs extra tokens \[11\].
- **Cap the nits.** Claude Code Review and `/code-review` read a root `REVIEW.md` \[18\]. Say what failure means in the repository, ask for a file and line as evidence, list what CI already covers, and allow five nits at most. An agent fixes every nit it receives, and each fix can start another review \[10\]. Code Review honors the cap only when the default branch counts as protected, for example through a ruleset that restricts updates or requires an approved pull request. The local `/code-review` needs version 2.1.333 or later \[18\].
- **Limit the rounds.** Hold one review round before the pull request, and have later rounds look only at what changed \[10\].
- **Keep three jobs apart.** A fresh agent finds problems, the builder fixes them, and rules written before the pull request decide whether it merges \[10\].

**Recommendation.** Four habits make reviews easier to trust. They come from private working sessions, not from a study:

- Judge each finding on its merits. The builder's stated reasons do not lower its severity.
- Have the reviewer read the diff once, and look outside it only for a risk it can name.
- Ask for a short report: the new commit, the edits and the warning count.
- Ask for an instruction check at the end of a session, with one line per standing rule and a pass or a warning.

```text
Review one change.
Requirement: <paste or link the requirement>
Diff: <base>..<head>. Read the diff once; it is your view of the change.
Judge each finding on its merits. The builder's stated reasons don't lower a finding's severity.
Check code outside the diff only for a risk you can name, one focused check per risk, and say what you checked.
Reply in under 6 lines: verdict, findings by severity, checks run.
```

## Enforce the rules that cannot bend

This section and the next one describe Claude Code. Other agents have their own settings, which were not checked for this guide.

The article's test for a hard rule is whether you could undo a single mistake \[10\]. Wrong code can be reverted, so guidance is enough. Lost uncommitted work or a leaked key cannot, so enforce those rules. Keep the enforced set small, because each rule will sometimes fire when it should not. The documentation adds that if you reach forty of them, most are probably preferences \[11\].

To sort existing rules, read every "never" and "always" line. If it cannot bend, make it a deny rule, a hook or a CI check, and keep one plain sentence in `CLAUDE.md` as well, because auto mode and project threads read it \[10\]\[11\]. If it needs judgment, plain text is enough.

| Layer | What it does | Where it stops |
| --- | --- | --- |
| `CLAUDE.md` | Guides the model | The model can decide that a line does not apply \[11\] |
| Auto mode | A second model reviews most actions other than reads and edits in the project. It is the starting mode in the terminal and VS Code \[14\] | It can be wrong. Narrow allow rules skip its review \[14\] |
| Deny rules | Block a matching tool call in every permission mode \[11\]\[13\] | They match the command text, so another spelling, or a script that opens the file, gets past. In some setups an installed mod can override them \[10\]\[13\] |
| Hooks | Run your script at a fixed point, such as when Claude tries to finish \[15\] | They run outside the sandbox \[16\] |
| Sandbox | Limits files and network for shell commands and everything they start. It applies your `Read` deny rules to them \[16\] | It is not a security boundary, and it does not cover file tools, MCP servers or hooks. By default commands can read most of your files \[10\]\[16\] |
| CI and branch rules | Run the same checks on every pull request | They block a merge only if the branch requires them \[10\] |

Typical deny rules cover reading secrets, throwing away uncommitted work, publishing, deploying and merging \[10\]. Blocking `git checkout -- *` does not block `git checkout .`, and a test script can still open `.env` \[10\]\[13\].

Five details are easy to miss:

- **A Stop hook must exit with code 2.** Claude Code treats exit code 1 as a broken hook and lets the agent finish. Test runners usually exit with 1, so convert it and send the reason to stderr \[10\]\[15\]. After eight blocks in a row with no tool call between them, Claude Code lets the turn end anyway, and the count restarts whenever Claude uses a tool \[15\]. Have the script give up after about three failed tries, then run the checks again before merging \[10\].
- **The start folder matters.** Claude Code reads the shared `.claude/settings.json` from the folder it starts in, so start it at the repository root \[10\].
- **Old approvals add up.** "Yes, and don't ask again" saves an allow rule. Auto mode drops very broad ones, but one like `Bash(git push *)` stays and also matches a force push. Review them with `/permissions` \[10\]\[14\].
- **A limit you state in chat can be lost.** Auto mode respects "don't push yet", but the message can disappear when a long session is summarized \[20\].
- **Auto mode has a version deadline.** Update Claude Code to 2.1.345 or later before 2027-02-16. After that date, older versions can prompt or refuse where auto mode would have checked \[21\].

## Let an agent run without you

When nobody watches a session, each job you used to do needs an owner, and some owners are firmer than others \[10\]. How firm each one is comes from this guide's reading, not from the article:

| Your old job | Who does it now | How firm it is |
| --- | --- | --- |
| Steering | The model, with a short `CLAUDE.md` | Judgment |
| Approving | Auto mode | Judgment |
| Saying no | Deny rules, then the sandbox or a cloud machine | Enforced, with known gaps |
| Checking | Acceptance tests, a Stop hook, CI and a fresh reviewer | Enforced only where a branch rule requires it |
| Starting work | You, or one main session that starts the others | Yours |

Claude Code's documentation suggests five questions before an unattended run \[11\]:

1. Does it know what done looks like?
2. Can it check its own work?
3. What may it touch?
4. What stops it, such as a limit on turns or spend?
5. Where does the result go, and who signs off? Keep a person on the merge, the deploy and anything else you cannot take back.

Where the session runs changes which protections apply:

| From the repository | Your machine | Cloud session, one repository | Project thread in the cloud |
| --- | --- | --- | --- |
| `CLAUDE.md` at the root | Yes | Yes | Yes |
| Deny rules and hooks in `.claude/settings.json` | Yes | Yes | No |
| CI on the pull request | Yes | Yes | Yes |

The table combines \[10\], \[17\] and \[19\]. A cloud session with several repositories does not load these rules and hooks either \[17\]. So for project threads, write what done means and what is off limits in the project instructions, and rely on CI for enforcement \[10\].

Before a long run:

- **Put the checks in one script,** such as `scripts/check.sh`, and call it from both the Stop hook and CI \[10\].
- **Block edits to what decides a pass:** the acceptance tests, the check script, the hooks and the settings files. A script can still change them, so compare those files with your commit before you merge \[10\]\[13\].
- **Protect the default branch.** Require a pull request and the CI job by name. To GitHub, the agent that pushes is you, so take yourself off the bypass list. If you work alone, you can skip the required approval when a merge does not deploy anything \[10\].
- **Use a cloud session for work that takes hours.** It starts from a fresh copy of the repository and has none of your computer's files, although what it pushes or sends still leaves the machine. Give it only the hosts it needs, and store keys as network secrets with the smallest scope. The key stays off the machine, but Claude can still see it if the API repeats it in a response \[10\]\[17\].
- **On your own computer, turn on `/sandbox`** before tests run code you did not write \[10\]\[16\].

This short Stop hook script shows the pattern. Its exit codes were tested in a shell, not inside Claude Code:

```bash
#!/bin/bash
# .claude/hooks/on-stop.sh, run by a Stop hook in .claude/settings.json
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0   # cloud only: hooks run outside the sandbox
cd "$CLAUDE_PROJECT_DIR" || exit 2
if bash scripts/check.sh >&2; then rm -f /tmp/check.tries; exit 0; fi
echo x >> /tmp/check.tries                     # give up after three failed tries
if [ "$(wc -l < /tmp/check.tries)" -gt 3 ]; then rm -f /tmp/check.tries; exit 0; fi
echo "checks failed"                           # keep this: blank stdout can read as a missing script
exit 2                                         # only 2 sends Claude back; 1 lets it finish
```

## Watch the cost

- Always-on context is paid for on every run. Context files raised inference cost by more than 20% on average in one study \[1\].
- On-demand files used fewer cache-creation tokens than an always-on file in another \[2\].
- Running out of context is now rare on most current Claude models, which have a 1M-token window and compact on their own. Clearing between unrelated tasks still saves money, because every request sends the whole conversation again \[11\].
- A rough estimate of tokens is the file size in bytes divided by 4. Use it to find big files and track growth, not for a budget: it can run 10 to 40% low on code and Portuguese. [Token counts and lean prompts](token-counts-and-lean-prompts.md) has the measurements, the free way to get a real count, and how to cut the cost of a prompt.
- **Recommendation.** Look up the price of a metered tool, such as a scraping or data service, before an agent calls it, and set a limit above which it must ask.

## How this repository measures up

Measured on 2026-12-28 at commit `4f939f2` with `python scripts/audit_agent_context.py --baseline .github/agent-context-baseline.json`, using the bytes-divided-by-4 estimate:

- **Always-on context for Copilot** is one file, `.github/copilot-instructions.md`, at 925 bytes or about 232 tokens. On 2026-12-17 it was three files, about 26,400 bytes or 6,600 tokens. Commit `6d47013` made the cut on 2026-12-20. Nobody has measured whether agents do better or worse since then.
- **Claude Code gets no project instructions.** The repository has no root `CLAUDE.md` or `AGENTS.md`, so Claude Code starts without the test and audit commands. [Pull request 57](https://github.com/MauGx3/ai-tools/pull/57) proposes an `AGENTS.md`.
- **The audit** reports 1 error and 18 warnings, none of them new.
- **All-caps emphasis** is heaviest in the `tasksync` file (44 words), `task-implementation` (16) and the accessibility instructions (10). The counts include acronyms, so they overstate shouting.
- **Largest instruction files:** the GitHub Actions CI/CD instructions (52,602 bytes, 607 lines) and the Docker containerization instructions (35,915 bytes). Neither is over GitHub's 1,000-line guidance \[5\].
- **Dead references:** the memory-bank instructions still point to `tasks/_index.md` and `tasks/TASKID-taskname.md`, which do not exist at those paths.
- **Near-duplicates:** the memory-bank instructions, the technical-documentation-writer prompt, the code-review instructions and the pytest instructions each exist in two almost identical copies. Duplicates cost tokens twice and can drift into conflict \[5\].
- **Good practice already in place:** the code-review instructions under `_instructions/review/` use `excludeAgent: "coding-agent"` to keep review-only rules away from the coding agent \[6\].

This guide does not change any of these files. They are listed so that future clean-up can start from evidence.

## Checklist

Use this before adding or changing a context, instruction, prompt or skill file:

- [ ] Does it tell the agent something it cannot discover from the code? \[1\]
- [ ] Does it need to load in every session, or could it load on demand? \[3\]\[7\]
- [ ] Is each instruction specific and actionable, with the reason given? \[4\]\[5\]
- [ ] Are there one or two examples instead of a long list of edge cases? \[3\]\[5\]
- [ ] Is the wording calm, without all-caps "MUST" and "CRITICAL"? \[4\]
- [ ] If a rule cannot bend, is it also a deny rule, a hook or a CI check? \[10\]\[11\]
- [ ] Is it scoped with `applyTo` and, where useful, `excludeAgent`? \[6\]
- [ ] Does it duplicate or contradict another file? \[5\]
- [ ] Do all paths and links in it exist?
- [ ] For a skill: is the name valid, the description clear about when to use it, and the body under 500 lines? \[7\]
- [ ] Have you checked, even informally, that the agent does better with it than without it? \[1\]\[2\]

## What this guide could not confirm

- **VS Code specifics.** How VS Code discovers and merges instruction files (load order, nested files, imports) was not read from its current documentation, so this guide makes no claims about it. Claude Code reads `CLAUDE.md`, or `AGENTS.md` when the project has no `CLAUDE.md` \[12\].
- **The Claude Code settings.** They were checked against the documentation, not tried in this repository. Defaults and version numbers change often, so check them again before you rely on them.
- **Other vendors and tone.** The calm-tone advice comes from Anthropic's guidance for Claude models \[4\]. It was not checked against other vendors' current guidance.
- **Small studies.** The Khatri study \[2\] is small and underpowered by the author's own account. Its 24% speed-up result is exploratory.
- **Token estimates.** Byte-based token counts in this guide are approximations, not tokenizer output.
- **Claims that rest on the article alone** \[10\]. **Unverified:** threads run on Opus by default, one pull request went through more than fifty rounds of review and fixes overnight, and in one test people caught about 14% of planted dangerous commands while auto mode blocked 89%. That study is Anthropic's own.

## Open questions and cheap experiments

The evidence behind this guide is one large study, one small one and vendor advice. These experiments are small enough for a weekend in this repository. Status as of 2026-12-28.

| Question | Experiment | Status |
| --- | --- | --- |
| Who maintains `AGENTS.md`? | Read the primary source | Settled 2026-12-17 \[9\] |
| Which instruction files do VS Code and Claude Code load? | Put a made-up word in each file and ask each agent to list them | Partly done. Claude Code is documented \[12\]; VS Code is open |
| Does trimming always-on context change results? | 10 to 15 past tasks, full set against trimmed set, 3 runs each | Open. The trim on 2026-12-20 makes a before-and-after comparison possible |
| Does a "slow tests" line make agents faster? | 5 site tasks with and without the line, counting full builds | Open |
| Does a calm tone help other vendors' models? | A calm copy of `tasksync`, 20 tool tasks on two vendors | Open |
| Do skills load when they should? | The memory-bank instructions as a skill, with 20 prompts that should load it and 20 that should not | Open |
| Does Copilot review read long files to the end? | Break one rule from the top and one from the bottom of the CI/CD file | Open |
| How do byte estimates compare with real token counts? | Count with each vendor's tokenizer and record the ratio to bytes | Partly done. See [token counts](token-counts-and-lean-prompts.md#how-far-off-an-estimate-is); a Claude 5.6 count is missing |
| Which model setup costs less per task? | Run one task under each setup | Open. See [model setups](model-setups-for-coding-agents.md#settle-it-with-a-test) |

Write each experiment's tasks and grading into the repository before you run it, keep the raw logs, and report null results too. The main finding of both studies was a null result.

## Sources

Sources 1 to 9 were read on 2026-12-17, sources 10 to 19 on 2026-12-27, and sources 20 to 22 on 2026-12-28.

1. Gloaguen, Mündler-Sasahara, Müller, Raychev and Vechev, "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", ICLR 2026, arXiv:2602.11988 (v1 February 2026, v3 September 2026). [arxiv.org/abs/2602.11988](https://arxiv.org/abs/2602.11988)
2. Khatri, "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", arXiv:2607.27250, July 2026. [arxiv.org/abs/2607.27250](https://arxiv.org/abs/2607.27250)
3. Anthropic Engineering, "Effective context engineering for AI agents", 2025-09-29. [anthropic.com/engineering/effective-context-engineering-for-ai-agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
4. Anthropic, "Prompting best practices", Claude Developer Platform documentation. [platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
5. GitHub Docs, "Using custom instructions to unlock the power of Copilot code review". [docs.github.com/en/copilot/tutorials/customize-code-review](https://docs.github.com/en/copilot/tutorials/customize-code-review)
6. The GitHub Blog, "Unlocking the full power of Copilot code review: Master your instructions files". [github.blog/ai-and-ml/unlocking-the-full-power-of-copilot-code-review-master-your-instructions-files](https://github.blog/ai-and-ml/unlocking-the-full-power-of-copilot-code-review-master-your-instructions-files/)
7. Agent Skills, "Specification". [agentskills.io/specification](https://agentskills.io/specification)
8. GitHub Changelog, "Copilot code review: New configurations and controls", 2026-06-12. [github.blog/changelog/2026-06-12-copilot-code-review-new-configurations-and-controls](https://github.blog/changelog/2026-06-12-copilot-code-review-new-configurations-and-controls/)
9. Linux Foundation, press release announcing the formation of the Agentic AI Foundation, 2025-12-09. [linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)
10. Lydia Hallie, "Rethinking Claude Code best practices", claude.dev, 2026-12-16. [claude.dev/blog/rethinking-claude-code-best-practices](https://claude.dev/blog/rethinking-claude-code-best-practices/)
11. Claude Code Docs, "Best practices for Claude Code". [code.claude.com/docs/en/best-practices](https://code.claude.com/docs/en/best-practices)
12. Claude Code Docs, "How Claude remembers your project". [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)
13. Claude Code Docs, "Configure permissions". [code.claude.com/docs/en/permissions](https://code.claude.com/docs/en/permissions)
14. Claude Code Docs, "Permission modes". [code.claude.com/docs/en/permission-modes](https://code.claude.com/docs/en/permission-modes)
15. Claude Code Docs, "Hooks reference". [code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)
16. Claude Code Docs, "Sandboxing". [code.claude.com/docs/en/sandboxing](https://code.claude.com/docs/en/sandboxing)
17. Claude Code Docs, "Cloud environments". [code.claude.com/docs/en/cloud-environments](https://code.claude.com/docs/en/cloud-environments)
18. Claude Code Docs, "Customize Code Review". [code.claude.com/docs/en/code-review-customize](https://code.claude.com/docs/en/code-review-customize)
19. Claude Code Docs, "Projects". [code.claude.com/docs/en/claude-projects](https://code.claude.com/docs/en/claude-projects)
20. Claude Code Docs, "Configure auto mode". [code.claude.com/docs/en/auto-mode-config](https://code.claude.com/docs/en/auto-mode-config)
21. Claude Code Docs, "Auto mode classifier request charges". [code.claude.com/docs/en/auto-mode-classifier-billing](https://code.claude.com/docs/en/auto-mode-classifier-billing)
22. MauGx3, "Claude Skills Knowledge Base", `README.md`, `CLAUDE.md` and `config/plugin-profile.yaml`. [github.com/MauGx3/claude-skills-kb](https://github.com/MauGx3/claude-skills-kb)
