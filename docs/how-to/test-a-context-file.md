---
title: "Test whether a context file helps"
type: "how-to"
layout: "default"
---

`scripts/context_ab.py` runs the same small tasks with Claude Code twice, once with a repository's instruction files and once without them. A check script grades each run, and the report compares pass rate, cost, tokens, turns and time.

## What it answers

It answers one question: on these tasks, with this model, at this commit, did the files change the result or what it cost?

It does not tell you whether the files help on other tasks or with another agent or model, or which line of a file made the difference.

## Before you start

- Python 3.12 or later and Git.
- Claude Code 2.1.277 or later on your `PATH`, signed in. That is the first version that reads `AGENTS.md` on its own.
- The experiment's `base` commit in your clone. In a shallow clone, fetch it first.

The first experiment, [`experiments/agents-md`](https://github.com/MauGx3/ai-tools/tree/main/experiments/agents-md), compares this repository with and without `AGENTS.md` and the shared rules it imports. It is 3 tasks, 2 variants and 3 runs each, so 18 agent runs.

## Run it

Run these from the repository root, in this order:

```bash
python scripts/context_ab.py plan experiments/agents-md              # count the runs, start none
python scripts/context_ab.py check experiments/agents-md             # no model call
python scripts/context_ab.py run experiments/agents-md --yes --runs 1   # 6 runs, as a trial
python scripts/context_ab.py run experiments/agents-md --yes         # the remaining 12
python scripts/context_ab.py report experiments/agents-md
```

`check` starts Claude Code with a dummy key and a server on your own computer, then looks at what it tried to send. It passes when each variant sends the lines it should and nothing else it was told to look for. Run it again after upgrading Claude Code.

**`run` spends your Claude plan's usage.** Without `--yes` it starts nothing. If `ANTHROPIC_API_KEY` is set, it refuses unless you add `--use-api-key`, which bills the API instead. It does not look for other ways of billing, such as `ANTHROPIC_AUTH_TOKEN` or a cloud provider setting, so unset those first if you use them.

The first run that errors, for example at a usage limit, stops everything. Errors are not counted as failed tasks. Run the same command again later and it skips the runs that already passed or failed. `--timeout` sets the seconds allowed per run (default 900).

Results go to `results/` inside the experiment folder, which Git ignores. The raw output there holds session IDs and the agent's replies.

## Safety limits

Each run gets a new temporary copy of the repository, without the `experiments/` folder or any history. The agent gets the Read, Glob, Grep, Edit and Write tools, no shell and no MCP server.

The run folder is not a sandbox. It is an ordinary folder on your computer. The project's own Claude Code settings from the base commit are loaded too, including any hooks, so only use a commit you trust.

Check scripts read the files the agent wrote as text. Never make a check import or run them.

## Add a task

1. Add an entry to `tasks` in `experiment.json` with an `id`, a `prompt` and the path of its `check`.
2. Write the check. It gets the run folder as its only argument and exits 0 for pass and 1 for fail. Any other exit code is an error, so make a crash in the check exit 2, as the existing checks do.
3. Try the check on an untouched copy of the repository (it should fail) and on a hand-made good answer (it should pass).

To test an edited instruction file, commit it, put that commit in `base` and update the `sees` lines. Any change to `experiment.json` or a check starts a new set of results, and the report says how many older rows it ignored.

## Read the result

The verdict names a side only when a two-sided Fisher exact test gives p below 0.05. With 9 runs a side, only large gaps get there: 9 of 9 against 5 of 9 does not. "No measurable difference" means this experiment could not tell, not that the files do nothing. The cost column is the figure Claude Code reports, which on a subscription is an estimate and not a charge.

The three first tasks each test a rule that is written in the instruction files. A gap shows that the files deliver those rules, not that the agent codes better with them.
