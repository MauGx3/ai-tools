---
layout: default
title: "Token Counts and Lean Prompts"
type: "best-practices"
difficulty: "intermediate"
time_required: "15-20 minutes"
prerequisites: "You send prompts or instruction files to Claude through Claude Code or the API"
description: "How far off a token estimate is, how to get a real count, and how to cut the cost of prompts for Claude Opus 5.6 and Sonnet 5.6"
---

Use this guide before you budget, cut or price a prompt, an instruction file or an agent for Claude Opus 5.6 or Sonnet 5.6. The habits here depend on current models and prices, so check the dates before you rely on them.

Vendor claims point to a numbered source in [Sources](#sources), read on 2026-12-23. Other points are marked **Measured**, **Estimate**, **Unverified** or **Recommendation**.

## Count with the endpoint, not with a guess

A client-side estimate, such as the file size in bytes divided by 4, is free and instant. It is good enough to find the file that fills your context. It is not good enough for a budget or a bill.

Claude's own count comes from the token counting endpoint:

- **Free, with its own limit.** Counting costs nothing. Its rate limit is separate from sending messages: 5,000, 10,000 or 20,000 requests a minute by usage tier \[1\].
- **Still an estimate.** The count can differ from the billed input by a small amount. It may include tokens that Anthropic adds itself, which you are not billed for \[1\].
- **Per model.** Claude 4.7 and later use a newer tokenizer that turns the same text into about 30% more tokens \[1\]\[2\]. The Opus 5.6 migration guide says up to about 35% when you come from Opus 4.6 or older, and tells you to check client-side estimates against token counting \[4\].
- **Not for every request.** A request with server tools, such as web search, returns an error, so read those tokens from the usage of a real response \[1\]. The advisor tool is the exception. This point was read on 2026-12-28.

```bash
ant messages count-tokens --model claude-opus-5-6 \
  --message '{role: user, content: "@./CLAUDE.md"}' \
  --transform input_tokens -r
```

The command needs a Console sign-in or an API key. **Unverified:** it was not run for this guide.

## How far off an estimate is

**Measured** on 2026-12-23 with files from this repository at commit `cefc4e7`. The table compares bytes divided by 4, which is what `scripts/audit_agent_context.py` reports, with two OpenAI tokenizers from the `gpt-tokenizer` package and with Anthropic's old public npm tokenizer, `@anthropic-ai/tokenizer` 0.0.4.

| Text | Bytes | Bytes ÷ 4 | o200k | cl100k | Anthropic npm |
| --- | --- | --- | --- | --- | --- |
| Always-on Copilot file, English | 925 | 232 | 192 | 192 | 210 |
| Prompt engineering guide, English | 9,421 | 2,356 | 2,022 | 2,000 | 2,224 |
| One paragraph, English | 577 | 145 | 116 | 115 | 122 |
| Same paragraph, Portuguese | 642 | 161 | 151 | 175 | 201 |
| Python audit script | 17,280 | 4,320 | 4,215 | 4,173 | 4,707 |
| JSON baseline file | 1,753 | 439 | 380 | 377 | 473 |

- **English prose:** bytes divided by 4 came out 6 to 26% above the public tokenizers.
- **Portuguese:** the same paragraph took 30 to 65% more tokens than in English, while its bytes grew only 11%. Bytes divided by 4 hides most of that gap.
- **Code and JSON:** Anthropic's old tokenizer counted 8 to 9% more than bytes divided by 4.
- **Projected for Claude 5.6. Estimate:** if 5.6 counts 0 to 35% more than the old npm tokenizer, bytes divided by 4 would be about 10 to 30% low on code and 20 to 40% low on Portuguese.

None of these is Claude 5.6's tokenizer. The npm package does not say which Claude models it matches, and it predates the Claude 4.7 tokenizer, so treat it as a reference point. The Portuguese text is a translation of one opening paragraph, not a sample of real writing.

## Cut cost in this order

US dollars per million tokens, read from Anthropic's pricing page on 2026-12-23 \[2\]:

| Model | Input | 5-minute cache write | 1-hour cache write | Cache read | Output | Batch in / out |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.6 | $4 | $5 | $8 | $0.20 | $20 | $2 / $10 |
| Claude Sonnet 5.6 | $2 | $2.50 | $4 | $0.10 | $10 | $1 / $5 |

### Cache the stable part

Caching is the largest saving with no quality cost.

- Put tools first, then the system prompt, then history, with the part that changes last. On the 5.6 models a prefix as short as 512 tokens caches \[3\], and a cache read costs 5% of the input price \[2\].
- Keep that prefix identical byte for byte. Changing the tools, the thinking setting or the effort level, or adding an image, breaks the cache from that point \[3\].
- Pick the cache length by the gap between requests. A 5-minute write costs 1.25 times the input price and a 1-hour write costs twice \[3\]. Anthropic saw savings of 20 to 25% from the 1-hour cache on tasks with commands over 5 minutes \[5\].

### Set the effort level on purpose

The 5.6 models default to medium \[4\]. Test low as well, and compare the cost per finished task. Thinking cannot be turned off, and it is billed as output even when you do not see it \[4\]\[5\].

### Ask for less output

- Output costs five times as much as input on both models \[2\]. On Opus 5.6 it costs a hundred times as much as a cache read. Cut what you ask the model to write before you cut what you send.
- Add the prompting guide's "full detail" text only where you need it. It made replies to legal and research tasks 25 to 35% longer \[5\].

### Trim what you load

- Load only the tools a task needs. On the 5.6 models any tools add a 285-token tool prompt, the text editor tool adds 974 more, and the computer-use toolset adds about 4,500 \[2\].
- For research agents outside coding, add the prompting guide's "Keep each tool output small" text. It cut cost by 10 to 33% in Anthropic's tests, with slightly lower scores on web research \[5\].
- If you work in another language, write prompts and instruction files in English where you can, and ask for the reply in your language. The table above shows why for Portuguese. **Unverified:** whether this keeps the quality of the replies was not tested.
- Keep a prompt that works, and add a line only where you see the behavior. A prompt written for an older model usually loses lines \[5\]. [Status of common prompting rules](../reference/prompting-rules-status.md) lists the ones to look for.

### Send work that can wait in a batch

The Batch API halves the price. Fast mode doubles the Opus 5.6 price and cannot be batched \[2\].

## What this guide could not confirm

- **A real Claude 5.6 count** of the six texts. It needs one free call with a sign-in or an API key.
- **The exact 5.6 tokenizer.** The documentation says "Claude 4.7 and later models" and does not name 5.6.
- **Sonnet 5.6 prompting advice.** Only the Opus 5.6 prompting guide was read. The savings are Anthropic's tests on Opus 5.6, not results from this repository.
- **Message threads.** Anthropic's `claude-api` skill also says the endpoint cannot count a message thread. The documentation was not checked for that.

## Sources

1. Anthropic, "Token counting". [platform.claude.com/docs/en/build-with-claude/token-counting](https://platform.claude.com/docs/en/build-with-claude/token-counting)
2. Anthropic, "Pricing". [platform.claude.com/docs/en/about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing)
3. Anthropic, "Prompt caching". [platform.claude.com/docs/en/build-with-claude/prompt-caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
4. Anthropic, "Migrating to Claude Opus 5.6". [platform.claude.com/docs/en/models/opus-5-6/migration-guide](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide)
5. Anthropic, "Prompting Claude Opus 5.6". [platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)
