---
layout: default
title: "Status of Common Prompting Rules"
type: "reference"
description: "Which common prompting and instruction-file habits still hold for current models, which changed, and which to avoid"
---

Look up a habit before you copy it from an older guide. The verdicts are about Claude models and Claude Code unless a row says otherwise. Other vendors' models were checked only where a row or its link names them.

- **Holds:** keep doing it.
- **Changed:** the advice is different now.
- **Narrower:** it helps in fewer cases than before.
- **Avoid:** it costs more than it gives, or no longer works.

The [field notes map](field-notes-map.md#outdated) has the source and the review date of each row.

| Habit | Verdict | What to do now |
| --- | --- | --- |
| "CRITICAL: You MUST…" and other all-caps rules | Changed | Write plain requests. See [Use a calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting). |
| "If in doubt, use [tool]" | Changed | Remove it. See [Use a calm tone](../guides/working-with-coding-agents-late-2026.md#use-a-calm-tone-not-shouting). |
| "Be thorough", "think hard", "don't be lazy", "keep going" | Changed | Reduce it, because Claude 4.6 and later are more proactive. If the model still does too much, lower the effort setting. To get extra work, ask for it explicitly. |
| "Think step by step" | Narrower | With thinking on, a general "think thoroughly" beats a hand-written step plan. With thinking off, asking the model to think before it answers still helps. OpenAI recommends direct prompts for its reasoning models. |
| "You are a…" role line | Holds | One sentence of role in the system prompt focuses behavior and tone. Keep it to a sentence, because the specifics still carry the task. |
| Tuning temperature or `top_p` by task | Avoid | Steer with the prompt. See [Sampling Settings](../guides/prompt-engineering-best-practices.md#sampling-settings-temperature-top_p-top_k). |
| Turning thinking off, or setting a thinking budget, to save tokens | Changed | On Opus 5.6 and Sonnet 5.6, `disabled` and `budget_tokens` return an error. Lower the effort setting instead. |
| "Sacrifice grammar for concision" and other drop-grammar rules | Avoid | Opus 5.6 already writes more concisely than Opus 5.5. Anthropic says removing such rules makes its writing easier to read. |
| Long repository overview in a context file | Avoid | Leave it out. See [Keep always-on context small](../guides/working-with-coding-agents-late-2026.md#keep-always-on-context-small). |
| Links to outside pages instead of the rule itself | Avoid | Keep the content in the file. See [Write instructions at the right altitude](../guides/working-with-coding-agents-late-2026.md#write-instructions-at-the-right-altitude). |
| Repeating all context in every new chat | Changed | Let memory and project files carry the facts, so instructions stay lean. |
| Being specific about task, audience, format and length | Holds | Every newer source agrees. |
| Showing an example of the output you want | Holds | A few relevant, varied examples, wrapped in `<example>` tags, beat a long list of edge cases. |
| Asking for citations, and letting the model say "I don't know" | Holds | Also ask it to mark facts it could not verify. |
| "NEVER do X" in `CLAUDE.md` as a safety measure | Changed | It is a request, not a lock. See [Enforce the rules that cannot bend](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend). |
| Approving every command by hand, or skipping all permissions | Changed | Use auto mode, and deny rules for what cannot be undone. See [Enforce the rules that cannot bend](../guides/working-with-coding-agents-late-2026.md#enforce-the-rules-that-cannot-bend). |
| Clicking "Yes, and don't ask again" | Avoid | Each click saves an allow rule. Review them with `/permissions`. |
| Step-by-step procedures in `CLAUDE.md` | Changed | State the goal, and move a real procedure to a skill. |
| Managing the context window aggressively | Narrower | Running out is rare on current models. Clearing between unrelated tasks still saves money. See [Watch the cost](../guides/working-with-coding-agents-late-2026.md#watch-the-cost). |

## Find these patterns in a file

The first command finds all-caps emphasis in one file. The second finds the other patterns. A short role line is fine, and "step by step" matters mostly when thinking is on.

```bash
grep -nwE 'MUST|ALWAYS|NEVER|CRITICAL|IMPORTANT|MANDATORY|REQUIRED' CLAUDE.md
grep -nEi 'if in doubt|be thorough|don.?t be lazy|do not be lazy|think hard|step[- ]by[- ]step|^ *you are an? |temperature|budget_tokens|thinking.{0,24}disabled|disable thinking|(sacrifice|drop|skip|ignore) (proper )?grammar|--dangerously-skip-permissions' CLAUDE.md
```

A match is a line to read, not an error. For the agent files in this repository, `scripts/audit_agent_context.py` also reports repeated all-caps emphasis.
