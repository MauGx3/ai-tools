---
layout: default
title: "Field Notes Map"
type: "reference"
description: "Where each piece of agent advice lives in this repository, with its label, source and next review date"
---

The advice about coding agents in this repository also exists as a private page of field notes. This map lists every item on that page, says where to find it here, and shows when it needs another look.

Last matched with the page: 2026-12-28

## How to read it

- **Label** says how well a point is supported. *Checked*: the source was read. *Measured*: measured in a repository or setup, some of it private. *Estimate*: not measured. *Reading*: an inference or a personal working rule, not a finding. *Unverified*: nobody confirmed it. Rules show their verdict instead.
- **Next review** follows from the last check: one month for fast topics such as models, tools, prices and tone; three months for study results and limits; six months for principles.
- **Sources** uses the short keys in [Sources](#sources). Some are private, so nobody else can check those points. The guides say so where it matters.
- **Print** is a short hash of the item on the page. It lets a script notice a change.

## Instruction files

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `instructions-0` | Keep only what the agent cannot discover | Checked | 2026-12-17 | 2027-03-17 | gl, kh | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 65c232c959 |
| `instructions-1` | Leave out tours, basics and slogans | Checked | 2026-12-27 | 2027-03-27 | gl, gh, ccb | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 8a3a83cb56 |
| `instructions-2` | Move detail into files or skills | Checked | 2026-12-17 | 2027-03-17 | ce, sk | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small), [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 44e77932f4 |
| `instructions-3` | Plain instructions with the reason | Checked | 2026-12-27 | 2027-01-27 | pb, art | [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | 257708fac8 |
| `instructions-4` | Drop all-caps and "be thorough" lines | Checked | 2026-12-27 | 2027-01-27 | pb, ccb | [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting) | 43d07cd4c3 |
| `instructions-5` | Start with 10 to 20 short bullets | Checked | 2026-12-17 | 2027-03-17 | gh | [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | c71d5c3892 |
| `instructions-6` | Content in the file, no conflicting rules | Checked | 2026-12-17 | 2027-03-17 | gh | [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | ce5dedff56 |
| `instructions-7` | List skills only to settle ties | Reading | 2026-12-17 | 2027-06-17 | rw | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 51c7631e32 |
| `instructions-8` | Facts in memory, not in instructions | Reading | 2026-12-20 | 2027-06-20 | rw, inst | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 1e2c8b1fea |
| `instructions-9` | Measure before you trim | Measured | 2026-12-23 | 2027-03-23 | mem, meas, tc | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small), [Cost](../guides/working-with-coding-agents-late-2026.md#watch-the-cost) | 9d0c7cb342 |
| `instructions-10` | Budget for always-on context, checked in CI | Measured | 2026-12-23 | 2027-03-23 | ai | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small), [This repository](../guides/working-with-coding-agents-late-2026.md#how-this-repository-measures-up) | 27aac7db78 |
| `instructions-11` | Sort every "never" and "always" line | Checked | 2026-12-27 | 2027-03-27 | art, ccb | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 83708268d8 |
| `instructions-12` | `/doctor prompt-audit` after a model change | Checked | 2026-12-27 | 2027-01-27 | ccm, art | [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting), [Claude Code audit](../how-to/audit-agent-context-files.md#audit-claude-code-files-too) | f78bee7023 |
| `snip-instructions` | Audit command | | | | | [Run the audit](../how-to/audit-agent-context-files.md#run-the-audit) | e4facf0a14 |

## Tokens

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tokens-0` | Count with the free endpoint | Checked | 2026-12-23 | 2027-01-23 | tc, mig | [Counting](../guides/token-counts-and-lean-prompts.md#count-with-the-endpoint-not-with-a-guess) | a52fc0ca1d |
| `tokens-1` | Use bytes ÷ 4 only to compare | Measured | 2026-12-23 | 2027-03-23 | meas | [Counting](../guides/token-counts-and-lean-prompts.md#count-with-the-endpoint-not-with-a-guess), [Estimates](../guides/token-counts-and-lean-prompts.md#how-far-off-an-estimate-is) | 8ef1b1d2e0 |
| `tokens-2` | Write prompts in English | Measured | 2026-12-23 | 2027-03-23 | meas | [Trimming](../guides/token-counts-and-lean-prompts.md#trim-what-you-load), [Estimates](../guides/token-counts-and-lean-prompts.md#how-far-off-an-estimate-is) | 2b322f35b3 |
| `tokens-3` | Stable text first, then cache it | Checked | 2026-12-23 | 2027-01-23 | pcache, price | [Caching](../guides/token-counts-and-lean-prompts.md#cache-the-stable-part) | 40beebf0c3 |
| `tokens-4` | Keep the prefix byte for byte | Checked | 2026-12-23 | 2027-03-23 | pcache | [Caching](../guides/token-counts-and-lean-prompts.md#cache-the-stable-part) | ddb15db15a |
| `tokens-5` | Pick the cache length by the gap | Checked | 2026-12-23 | 2027-01-23 | pcache, p56 | [Caching](../guides/token-counts-and-lean-prompts.md#cache-the-stable-part) | 33974faf53 |
| `tokens-6` | Set effort on purpose | Checked | 2026-12-23 | 2027-01-23 | mig, p56 | [Effort](../guides/token-counts-and-lean-prompts.md#set-the-effort-level-on-purpose) | 233a214af0 |
| `tokens-7` | Watch output more than input | Checked | 2026-12-23 | 2027-01-23 | price | [Output](../guides/token-counts-and-lean-prompts.md#ask-for-less-output) | 9110fec234 |
| `tokens-8` | Load only the tools a task needs | Checked | 2026-12-23 | 2027-01-23 | price | [Trimming](../guides/token-counts-and-lean-prompts.md#trim-what-you-load) | 183b77560b |
| `tokens-9` | Keep research output small | Checked | 2026-12-23 | 2027-01-23 | p56 | [Trimming](../guides/token-counts-and-lean-prompts.md#trim-what-you-load) | 8db62368ab |
| `tokens-10` | Drop-grammar rules and full detail | Checked | 2026-12-23 | 2027-01-23 | p56 | [Output](../guides/token-counts-and-lean-prompts.md#ask-for-less-output), [Rules](prompting-rules-status.md) | e3d62d9bc9 |
| `tokens-11` | Batch what can wait | Checked | 2026-12-23 | 2027-01-23 | price | [Batch](../guides/token-counts-and-lean-prompts.md#send-work-that-can-wait-in-a-batch) | fbc3208359 |
| `snip-tokens` | Token counting command | | | | | [Counting](../guides/token-counts-and-lean-prompts.md#count-with-the-endpoint-not-with-a-guess) | d07ec3778c |

## Plans

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `plan-0` | Record the base commit | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | e33eed3873 |
| `plan-1` | State each fact once, by ID | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 84817c84b0 |
| `plan-2` | Decide every choice | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | b2852bd55b |
| `plan-3` | No "e.g.", no thinking aloud | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 983445d39d |
| `plan-4` | Tests first, full command and result | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 3f2ad28ebb |
| `plan-5` | Gates only check | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 748c2308ae |
| `plan-6` | Under 40 KB and 12 steps | Checked | 2026-12-16 | 2027-03-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 6de9fbddd9 |
| `plan-7` | Human work in the Q table | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 3c34018215 |
| `plan-8` | No secrets, dates in full | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | 1a064f5ffc |
| `plan-9` | Hand it over as a file | Estimate | 2026-12-16 | 2027-03-16 | ideas | [Hand-off](../guides/plans-for-coding-agents.md#hand-it-over-as-a-file) | 7ec0e15e06 |
| `plan-10` | Acceptance tests before the build | Checked | 2026-12-27 | 2027-06-27 | art | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan), [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | ab72e4ed57 |
| `snip-plan` | Plan hand-off prompt | | | | | [Hand-off](../guides/plans-for-coding-agents.md#hand-it-over-as-a-file) | 06923c6af5 |

## Skills

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `skills-0` | Read every file before you install | Checked | 2026-12-20 | 2027-06-20 | vet | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 8e20148814 |
| `skills-1` | `SKILL.md` size | Checked | 2026-12-17 | 2027-03-17 | sk | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 45d4090e75 |
| `skills-2` | Skill name | Checked | 2026-12-17 | 2027-03-17 | sk | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 1065d48cee |
| `skills-3` | Skill description and validation | Checked | 2026-12-17 | 2027-03-17 | sk | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 5f22f273e9 |
| `skills-4` | Turn off whole plugins | Measured | 2026-11-07 | 2027-02-07 | kb | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | dbe3ee2572 |
| `skills-5` | Compact routing | Measured | 2026-11-07 | 2027-05-07 | kbr | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 2c6fdcbb3a |
| `skills-6` | Name the skill used | Reading | 2026-12-20 | 2027-06-20 | inst | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | 2b96bfc543 |

## Review

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `review-0` | Machines check first | Checked | 2026-12-27 | 2027-06-27 | guide, ccb | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 00501216fb |
| `review-1` | Baseline for old problems | Measured | 2026-12-23 | 2027-06-23 | ai | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work), [Run the audit](../how-to/audit-agent-context-files.md#run-the-audit) | deb1502c6b |
| `review-2` | Fresh reviewer: diff and requirement | Checked | 2026-12-27 | 2027-06-27 | inst, ccb | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 0f3aaa9d42 |
| `review-3` | Judge findings on their merits | Reading | 2026-12-09 | 2027-06-09 | sdd | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | f53e5e6a89 |
| `review-4` | Read the diff once | Reading | 2026-12-09 | 2027-06-09 | sdd | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 1e5493e4a4 |
| `review-5` | Ask for a short report | Reading | 2026-12-09 | 2027-06-09 | sdd | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 67b4e639b2 |
| `review-6` | Instruction check | Reading | 2026-12-18 | 2027-06-18 | ic | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 3ad7ac614e |
| `review-7` | End a plan with a draft pull request | Checked | 2026-12-16 | 2027-06-16 | pg | [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan) | ed9c721911 |
| `review-8` | Short `REVIEW.md` with a nit cap | Checked | 2026-12-27 | 2027-01-27 | art, ccr | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | a303af7064 |
| `review-9` | One review round, then only changes | Checked | 2026-12-27 | 2027-03-27 | art | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 6cf8fe5356 |
| `review-10` | Keep three jobs apart | Checked | 2026-12-27 | 2027-06-27 | art | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 477aa5363e |
| `review-11` | Ask for the command and its output | Checked | 2026-12-27 | 2027-06-27 | ccb, art | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 6afde1c2f3 |
| `snip-review` | Reviewer brief | | | | | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | f4e3eb0545 |

## Long runs

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `longrun-0` | Acceptance tests first | Checked | 2026-12-27 | 2027-06-27 | art | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 52f550f70c |
| `longrun-1` | One check script for hook and CI | Checked | 2026-12-27 | 2027-06-27 | art | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | ee48b0c300 |
| `longrun-2` | Stop hook exits with 2 | Checked | 2026-12-27 | 2027-01-27 | cch, art | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 5f0e65e6c6 |
| `longrun-3` | The hook gives up after eight blocks | Checked | 2026-12-27 | 2027-01-27 | cch, ccb, art | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | aaaa457de2 |
| `longrun-4` | Block edits to what decides a pass | Checked | 2026-12-27 | 2027-03-27 | art, ccp | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | d22725bc22 |
| `longrun-5` | Deny rules for what cannot be undone | Checked | 2026-12-27 | 2027-03-27 | art, ccp, ccb | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 1f191048c5 |
| `longrun-6` | Clear old "don't ask again" rules | Checked | 2026-12-27 | 2027-01-27 | ccpm, art | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 65cd13ff7f |
| `longrun-7` | `/sandbox` on your computer | Checked | 2026-12-27 | 2027-01-27 | ccs, art | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you), [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 3775324c7a |
| `longrun-8` | Cloud session with network secrets | Checked | 2026-12-27 | 2027-01-27 | cce, art | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | d6c38b37e5 |
| `longrun-9` | Project threads load no hooks or deny rules | Checked | 2026-12-27 | 2027-01-27 | ccj, art | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | 11161c54d4 |
| `longrun-10` | Protect the default branch | Checked | 2026-12-27 | 2027-03-27 | art | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | faf3fb7a60 |
| `longrun-11` | Say what stops the run and who signs off | Checked | 2026-12-27 | 2027-06-27 | ccb | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | 84cf6012dc |
| `longrun-12` | Auto mode version deadline | Checked | 2026-12-27 | 2027-01-27 | ccq, ccpm | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 75de6f3462 |
| `snip-longrun` | Stop hook script | | | | | [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you) | d9210e3a46 |

## Models

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `models-0` | Python land check | Checked | 2026-12-20 | 2027-01-20 | vet | [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose) | c5b5545ec6 |
| `models-1` | 365-day transcripts | Checked | 2026-12-20 | 2027-01-20 | vet | [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose) | cf596278ed |
| `models-2` | Check current prices | Checked | 2026-12-23 | 2027-01-23 | price | [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose), [Prices](../guides/token-counts-and-lean-prompts.md#cut-cost-in-this-order) | e4901fb47f |
| `models-3` | Haiku searches, fresh review closes | Reading | 2026-12-20 | 2027-01-20 | inst, adv | [The two setups](../guides/model-setups-for-coding-agents.md#the-two-setups) | 851ee2c4ab |
| `models-4` | When a subagent helps | Checked | 2026-12-27 | 2027-01-27 | ccb | [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose), [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | 31dad0fcb7 |
| `models-5` | Threads model in project settings | Checked | 2026-12-27 | 2027-01-27 | art, ccj | [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose) | 4cc1adc564 |
| `compare` | Comparison of the two model setups | | | | | [The two setups](../guides/model-setups-for-coding-agents.md#the-two-setups) | d712b0ae35 |

## Outdated

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `rule-caps` | All-caps rules | Changed | 2026-12-27 | 2027-01-27 | pb, ccb, art | [Rules](prompting-rules-status.md), [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting) | 8019a0a63b |
| `rule-doubt` | "If in doubt, use" | Changed | 2026-12-23 | 2027-01-23 | pb | [Rules](prompting-rules-status.md), [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting) | 423713fa69 |
| `rule-thorough` | "Be thorough", "think hard" | Changed | 2026-12-27 | 2027-01-27 | pb, ccb | [Rules](prompting-rules-status.md), [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting) | 11d5c93883 |
| `rule-steps` | "Think step by step" | Narrower | 2026-12-23 | 2027-01-23 | pb, th | [Rules](prompting-rules-status.md) | d5e60b1ae9 |
| `rule-role` | Role line | Holds | 2026-12-23 | 2027-01-23 | pb, old | [Rules](prompting-rules-status.md), [Role prompting](../guides/prompt-engineering-best-practices.md#role-based-prompting) | 5c537b4baf |
| `rule-temp` | Temperature and `top_p` | Avoid | 2026-12-23 | 2027-01-23 | dep, th | [Rules](prompting-rules-status.md), [Sampling settings](../guides/prompt-engineering-best-practices.md#sampling-settings-temperature-top_p-top_k) | 8ed31bb5eb |
| `rule-tour` | Repository overview | Avoid | 2026-12-27 | 2027-03-27 | gl, ccb, art | [Rules](prompting-rules-status.md), [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 940ca4adf6 |
| `rule-links` | Links instead of the rule | Avoid | 2026-12-17 | 2027-03-17 | gh | [Rules](prompting-rules-status.md), [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | 3a418f7108 |
| `rule-context` | Repeating all context | Changed | 2026-11-06 | 2027-02-06 | old | [Rules](prompting-rules-status.md) | 563fef677f |
| `rule-n9` | Be specific | Holds | 2026-12-17 | 2027-03-17 | old, gh | [Rules](prompting-rules-status.md), [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | 98a96448fe |
| `rule-n10` | Show an example | Holds | 2026-12-23 | 2027-03-23 | pb, ce | [Rules](prompting-rules-status.md), [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude) | ad521d8b7b |
| `rule-nothink` | Turning thinking off | Changed | 2026-12-23 | 2027-01-23 | mig | [Rules](prompting-rules-status.md), [Effort](../guides/token-counts-and-lean-prompts.md#set-the-effort-level-on-purpose) | b0d75646b3 |
| `rule-grammar` | Drop-grammar rules | Avoid | 2026-12-23 | 2027-01-23 | p56 | [Rules](prompting-rules-status.md) | a5924ec206 |
| `rule-n13` | Citations and "I don't know" | Holds | 2026-12-20 | 2027-03-20 | old, inst | [Rules](prompting-rules-status.md) | e34ee2e1a3 |
| `rule-hard` | "NEVER" as a safety measure | Changed | 2026-12-27 | 2027-03-27 | ccb, ccm, art | [Rules](prompting-rules-status.md), [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 9b447ac5ef |
| `rule-approve` | Approving by hand or skipping permissions | Changed | 2026-12-27 | 2027-01-27 | ccpm, art | [Rules](prompting-rules-status.md), [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | 97a3f2bf00 |
| `rule-allow` | "Don't ask again" | Avoid | 2026-12-27 | 2027-01-27 | ccpm, art | [Rules](prompting-rules-status.md), [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend) | d0e7886060 |
| `rule-procedure` | Procedures in `CLAUDE.md` | Changed | 2026-12-27 | 2027-03-27 | art, ccb | [Rules](prompting-rules-status.md), [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 3889d5a392 |
| `rule-window` | Managing the context window | Narrower | 2026-12-27 | 2027-01-27 | ccb | [Rules](prompting-rules-status.md), [Cost](../guides/working-with-coding-agents-late-2026.md#watch-the-cost) | 7e9eb8899d |
| `lint` | Patterns for a prompt check | | | | | [Patterns](prompting-rules-status.md#find-these-patterns-in-a-file) | ca8a40ffb5 |

## Posts and other parts

| Id | Topic | Label | Checked | Next review | Sources | Where | Print |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sources` | Source keys | | | | | [Sources](#sources) | 14da647fa5 |
| `post-context-files` | Context files steer agents | | | 2027-03-23 | | [Evidence](../guides/working-with-coding-agents-late-2026.md#what-the-evidence-says-about-context-files), [This repository](../guides/working-with-coding-agents-late-2026.md#how-this-repository-measures-up) | 75c4705e36 |
| `post-writing-instructions` | Write instructions calmly | | | 2027-01-23 | | [Right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude), [Calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting), [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small) | 9ae4a88efd |
| `post-plans` | Plans an agent can carry out | | | 2027-03-23 | | [Plan reader](../guides/plans-for-coding-agents.md#write-for-a-reader-who-starts-cold), [Plan rules](../guides/plans-for-coding-agents.md#rules-for-the-plan), [Hand-off](../guides/plans-for-coding-agents.md#hand-it-over-as-a-file) | 4483c8fe26 |
| `post-orchestration` | Expensive models think, cheap models type | | | 2027-01-23 | | [The two setups](../guides/model-setups-for-coding-agents.md#the-two-setups), [Before you choose](../guides/model-setups-for-coding-agents.md#what-to-know-before-you-choose) | 402beccce0 |
| `post-context-budget` | What loads every turn is paid every turn | | | 2027-01-23 | | [Always-on context](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small), [Cost](../guides/working-with-coding-agents-late-2026.md#watch-the-cost), [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | e9f208c38d |
| `post-skills` | Load know-how on demand | | | 2027-03-23 | | [Skills](../guides/working-with-coding-agents-late-2026.md#package-reusable-know-how-as-skills) | b8109c1847 |
| `post-review` | Machines and a fresh pair of eyes | | | 2027-06-23 | | [Checking work](../guides/working-with-coding-agents-late-2026.md#give-the-agent-ways-to-check-its-own-work) | f491720455 |
| `post-long-runs` | The setup has to hold | | | 2027-01-27 | | [Enforcement](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend), [Unattended runs](../guides/working-with-coding-agents-late-2026.md#let-an-agent-run-without-you), [This repository](../guides/working-with-coding-agents-late-2026.md#how-this-repository-measures-up), [Not confirmed](../guides/working-with-coding-agents-late-2026.md#what-this-guide-could-not-confirm) | d4bc466590 |
| `post-older-advice` | What changed since older guides | | | 2027-01-23 | | [Rules](prompting-rules-status.md) | a3e14ee5bb |
| `post-open-questions` | Open questions | | | 2027-03-23 | | [Open questions](../guides/working-with-coding-agents-late-2026.md#open-questions-and-cheap-experiments) | 782a320659 |
| `post-token-estimates` | Token estimates | | | 2027-01-23 | | [Counting](../guides/token-counts-and-lean-prompts.md#count-with-the-endpoint-not-with-a-guess), [Estimates](../guides/token-counts-and-lean-prompts.md#how-far-off-an-estimate-is), [Prices](../guides/token-counts-and-lean-prompts.md#cut-cost-in-this-order) | 8bb035c413 |
| `post-shelf` | Saved articles | | | 2027-03-23 | | [Saved articles](https://github.com/MauGx3/ai-tools/tree/main/_thoughts/third-party) | bb3e773181 |
| `post-sources` | All sources | | | | | [Sources](#sources) | 4b2412e115 |
| `block-open-items` | Personal to-do list | | | | | Kept private | private |
| `block-maintenance` | Review dates and steps | | | | | [Keep in step](#keep-this-map-in-step) | 6daeaf5e0f |

## Where the repository differs on purpose

- **Advisor.** The page treats `claude --advisor` as a live, experimental option that must rank above the main model. The documentation read on 2026-12-28 says that it is deprecated, switches off from 2027-01-05, and must rank at or above the main model. [Model setups](../guides/model-setups-for-coding-agents.md#the-two-setups) follows the documentation.
- **Counting server tools.** The page marks this limit as unverified. The token counting documentation confirms it, so [the guide](../guides/token-counts-and-lean-prompts.md#count-with-the-endpoint-not-with-a-guess) cites it.
- **This repository's own numbers.** They were measured again on 2026-12-28 for [this section](../guides/working-with-coding-agents-late-2026.md#how-this-repository-measures-up).

The page also holds personal to-dos, personal instructions, and notes about private projects and conversations. Those stay out of this public repository.

## Keep this map in step

The checker runs on two levels:

```bash
python scripts/check_field_notes.py
python scripts/check_field_notes.py --page page.html
```

- **Anywhere, including CI:** the first command checks that every link in this map leads to a file and heading, and lists advice past its review date. Overdue advice is a reminder and does not fail the check.
- **Only where the private page can be read:** the second command compares the map with a saved copy of the page. It reports items that changed, appeared or disappeared, and exits with 1 if it finds any. Never commit the saved page.

After a change on the page:

1. Save the page's HTML outside the repository and run the second command.
2. For each item it reports, update the text at **Where** first. Check that it holds nothing private and sounds no surer than the page.
3. Record the item as matched. This copies its label, dates, sources and print from the page:

   ```bash
   python scripts/check_field_notes.py --page page.html --accept tokens-7 rule-caps
   ```

4. For a new item, add a row with its id, a topic and a link, leave the other cells empty, and accept it. For a removed item, delete its row and its text.
5. Run the second command again. Accepting the last drifted item moves the date at the top. If your last step was to delete a row, change the date by hand.

Ids count from the start of each list, so add new items at the end of a list on the page. If items moved, the script says so and refuses to accept anything until the ids in this map are corrected. The script cannot tell whether a guide says the same as the page, so step 2 needs a careful reader.

A post has one print for its whole text, so a small edit marks the whole post. Read the post and its **Where** links together.

### How to review an item

1. Take the items past their review date, oldest first. When a new frontier model ships, also take the ones about models, tone, tool flags, prices and limits.
2. Read today's official source for each claim that names a model, tool, flag, limit, price or vendor's advice. Read the page itself, not a search snippet.
3. Repeat any measurement instead of trusting the old number.
4. Keep the claim, update it with its source and date, or move it to [Status of common prompting rules](prompting-rules-status.md) as retired.

### Review log

- **2026-12-28:** map created, and all items matched. The advisor, the server-tool limit and this repository's numbers were checked again. Other items keep the dates of their last check.
- **2026-12-27:** advice on enforcement and unattended runs added from Lydia Hallie's article and the Claude Code documentation.
- **2026-12-23:** first review of the older prompting advice. Temperature tuning retired for Claude, role lines confirmed, "think step by step" narrowed. Token measurements and 5.6 prices added.

## Sources

| Key | Source |
| --- | --- |
| gl | [Gloaguen et al., Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) |
| kh | [Khatri, Do Context Files Help Coding Agents?](https://arxiv.org/abs/2607.27250) |
| ce | [Anthropic, Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| pb | [Anthropic, Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) |
| dep | [Anthropic, API deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| th | [Anthropic, Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking) |
| tc | [Anthropic, Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) |
| pcache | [Anthropic, Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| price | [Anthropic, Pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| mig | [Anthropic, Opus 5.6 migration guide](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide) |
| p56 | [Anthropic, Prompting Claude Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) |
| gh | [GitHub Docs, Copilot code review](https://docs.github.com/en/copilot/tutorials/customize-code-review) |
| sk | [Agent Skills specification](https://agentskills.io/specification) |
| art | [Lydia Hallie, Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) |
| adv | [Claude Code docs, advisor](https://code.claude.com/docs/en/advisor) |
| ccb | [Claude Code docs, best practices](https://code.claude.com/docs/en/best-practices) |
| ccm | [Claude Code docs, memory](https://code.claude.com/docs/en/memory) |
| ccp | [Claude Code docs, permissions](https://code.claude.com/docs/en/permissions) |
| ccpm | [Claude Code docs, permission modes](https://code.claude.com/docs/en/permission-modes) |
| ccs | [Claude Code docs, sandboxing](https://code.claude.com/docs/en/sandboxing) |
| cch | [Claude Code docs, hooks](https://code.claude.com/docs/en/hooks) |
| cce | [Claude Code docs, cloud environments](https://code.claude.com/docs/en/cloud-environments) |
| ccj | [Claude Code docs, projects](https://code.claude.com/docs/en/claude-projects) |
| ccr | [Claude Code docs, REVIEW.md](https://code.claude.com/docs/en/code-review-customize) |
| ccq | [Claude Code docs, auto mode checks](https://code.claude.com/docs/en/auto-mode-classifier-billing) |
| | [Claude Code docs, auto mode settings](https://code.claude.com/docs/en/auto-mode-config) and [settings](https://code.claude.com/docs/en/settings), used in the long-runs post |
| | [Linux Foundation, Agentic AI Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation), used in the context-files post |
| plug | [claude-orchestration-setup](https://github.com/lein-goedbloed/claude-orchestration-setup) |
| kb, kbr | [claude-skills-kb](https://github.com/MauGx3/claude-skills-kb), its plugin profile and its `CLAUDE.md` |
| ai | This repository and its audit |
| guide | [Working with Coding Agents in Late 2026](../guides/working-with-coding-agents-late-2026.md) |
| pe | [Prompt engineering guide](../guides/prompt-engineering-best-practices.md) |
| meas | The tokenizer comparison in [Token counts](../guides/token-counts-and-lean-prompts.md#how-far-off-an-estimate-is) |
| doc, ideas, inst, ic, mem, old, pg, rw, sdd, temp, vet | Private: personal notes, instructions, plans and conversations |
