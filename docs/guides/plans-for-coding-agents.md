---
layout: default
title: "Plans for Coding Agents"
type: "best-practices"
difficulty: "intermediate"
time_required: "10-15 minutes"
prerequisites: "You hand implementation plans to a coding agent"
description: "Rules for writing an implementation plan that an agent can carry out without the conversation behind it, and how to hand it over"
---

Use this guide before you hand an implementation plan to Claude Code or another coding agent.

The rules below are house rules, taken on 2026-12-16 from a private plan-writing guide. They came out of reviewing real plans, not out of a study. Points that rest on something else say so.

## Write for a reader who starts cold

The building agent has never seen the conversation. It takes words literally, forgets details when its context is summarized, and trusts the plan over its own judgment. So the plan has to tell it that the repository wins whenever the two disagree.

## Rules for the plan

- **Record the base commit**, and have the agent compare it with the current one before building.
- **State each fact once** and refer to it by ID everywhere else. Otherwise the plan can say four fields in one place and five in another. The IDs are AC (acceptance criteria), Q (questions), F, A, DEC (decisions), STEP, TEST and R, numbered without gaps.
- **Decide every choice** as a DEC. Only a question for a human stays open, as a Q with a safe default.
- **Leave no "e.g.", "maybe" or "consider"**, and no thinking aloud such as "Wait" or "Actually".
- **Write tests first in every step**, and end the step with a full command and its expected result.
- **Make gates check only**, like `ruff check .` or `black --check .`. A gate should never rewrite files.
- **Keep it short:** under about 40 KB and about 12 steps. Split a bigger idea into phases.
- **Put human work in the Q table**, never in a step: accounts, devices, money and product calls.
- **Leave out secrets and personal data**, and write dates in full.
- **Finish with a draft pull request** that lists where the repository and the plan disagreed and which defaults were used.

For a change that could look right and still be wrong, also have the acceptance tests written before the build starts, and name them as files the builder may not edit. See [Give the agent ways to check its own work](working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work).

## Hand it over as a file

The cheapest hand-off is a file in the repository, such as `docs/plans/`, because the agent can read it in parts. Pasting fills the context up front, and the text gets summarized away in a long session. **Estimate:** reading the plan through a cloud-drive connector costs about 10 to 13% more. None of the hand-off costs were measured.

```text
Read the plan at docs/plans/<repo>-idea-<n>.md, in parts. If it isn't there, read it from Google Drive; if neither works, ask me to paste it.
Run its "Before you start" checks first: compare HEAD with the Base commit, and where the repo and the plan disagree, follow the repo and list each difference in the pull request.
When done, open a draft pull request that lists what each step did, anything skipped, and the defaults used for each Q.
```

## An example from this repository

The agent context audit was planned on 2026-12-17 with 11 steps. It landed on 2026-12-20 as 11 commits whose messages match the steps, merged as [pull request 51](https://github.com/MauGx3/ai-tools/pull/51). One case shows that the approach can work, not that it always does.
