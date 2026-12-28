---
title: "AI Prompt Engineering Best Practices"
type: "best-practices"
difficulty: "intermediate"
time_required: "45-60 minutes"
prerequisites: "Basic understanding of AI models and prompt usage"
description: "Comprehensive guide to writing effective AI prompts with proven techniques and optimization strategies"
---

This guide covers proven techniques for creating effective AI prompts that consistently produce high-quality results across different AI models and use cases.

## Core Principles

### 1. Clarity and Specificity

- Use clear, unambiguous language
- Be specific about desired outcomes
- Define the scope and constraints
- Avoid vague or open-ended instructions

### 2. Context and Role Setting

- Establish the AI's role and expertise level
- Provide relevant background information
- Set the appropriate tone and style
- Define the target audience

### 3. Structure and Format

- Use consistent formatting conventions
- Break complex requests into steps
- Specify desired output format
- Include examples when helpful

## Prompt Engineering Techniques

### Role-Based Prompting

One sentence of role in the system prompt focuses behavior and tone. Keep it
short, because the specifics of the task still do most of the work.

```
You are a [specific role] with experience in [skills or knowledge areas].
```

**Example:**

```
You are a senior software architect who designs distributed systems in the cloud.
```

### Ask for verifiable results

Specify the decision, constraints and evidence you need. For reasoning models,
[OpenAI recommends direct prompts](https://developers.openai.com/api/docs/guides/reasoning-best-practices/).
Let the model say it does not know, and ask it to mark facts it could not verify.
[Status of common prompting rules](../reference/prompting-rules-status.md) says which
older habits still hold and which changed, such as "think step by step".

```
Choose the lowest-cost plan that meets the uptime requirement.
Show the monthly total, cite the pricing terms and flag missing charges.
```

### Hand a coding agent a longer task

State the result and the limits, and let the agent choose the steps. Name the
check that proves the work is done, and say what to do if it gets stuck.

```text
Move the web app off the v1 API, because v1 shuts down next month.
Out of scope: the mobile routes.
Done when: nothing in the web app calls v1, and scripts/check.sh passes.
Do not edit tests/acceptance/. If a test looks wrong, stop and tell me why.
Open a draft pull request with the command you ran and its output.
```

With current Claude models, leave out "think hard", "be thorough" and all-caps
emphasis. Set the effort level instead. See
[Claude Code best practices](https://code.claude.com/docs/en/best-practices)
and [Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/),
both read on 2026-12-27.

### Few-Shot Learning

Provide a few varied examples of desired input/output pairs. For Claude, wrap
each one in `<example>` tags so the model can tell it from an instruction:

```
Here are some examples of the format I want:

Input: [example 1 input]
Output: [example 1 output]

Input: [example 2 input]
Output: [example 2 output]

Now please process: [your actual input]
```

### Constraint Setting

Define clear boundaries and requirements:

```
Requirements:
- Length: Between X and Y words
- Format: Use bullet points
- Tone: Professional but conversational
- Audience: Technical stakeholders
- Constraints: No jargon, include examples
```

## Advanced Techniques

### Sampling Settings (temperature, top_p, top_k)

Tuning temperature by task no longer fits current frontier models. Leave the
sampling settings at their defaults and steer the output with the prompt:
say how consistent or varied the answer should be, and show examples.

- **Claude**: Anthropic removed `temperature`, `top_p` and `top_k` in API
  version `2026-10-21`, and a request with any of them returns an error.
  Earlier API versions already rejected non-default values on Claude 4.7 and
  later. See [API deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations).
- **Gemini**: Google strongly recommends keeping the defaults on all Gemini 3.x
  models, because lower temperatures can cause looping or weaker reasoning.
  Gemini 4 and Gemini 3.6 and later ignore custom values and return a
  deprecation warning. See the [Gemini 3 guide](https://ai.google.dev/gemini-api/docs/gemini-3)
  and [troubleshooting](https://ai.google.dev/gemini-api/docs/troubleshooting).
- **OpenAI**: reasoning models don't support temperature changes. Non-reasoning
  models still accept `temperature` from 0 to 2, and OpenAI recommends changing
  it or `top_p`, not both. See the [graders guide](https://developers.openai.com/api/docs/guides/graders)
  and the [Responses API reference](https://developers.openai.com/api/reference/resources/responses/methods/create).

Checked against these pages on 2026-12-23.

### Context Window Management

- Prioritize most important information early
- Use summarization for large contexts
- Structure information hierarchically
- Remove redundant or outdated context

### Iterative Refinement

1. Start with a basic prompt
2. Test and evaluate results
3. Identify specific improvement areas
4. Refine and test again
5. Document successful patterns

## Prompt Optimization Strategies

### A/B Testing Prompts

Test different versions systematically:

- Vary one element at a time
- Test with consistent inputs
- Measure specific success criteria
- Document performance differences

### Prompt Versioning

Keep track of prompt evolution:

```
Version 1.0: Basic prompt
Version 1.1: Added role definition
Version 1.2: Improved output format
Version 2.0: Complete restructure
```

### Performance Metrics

Track these key indicators:

- **Accuracy**: Correctness of outputs
- **Relevance**: Alignment with requirements
- **Consistency**: Reproducibility across runs
- **Efficiency**: Time and tokens used
- **Usability**: Ease of implementation

## Common Pitfalls to Avoid

### Ambiguous Instructions

❌ "Make this better"
✅ "Improve the code's readability by adding comments and using descriptive variable names"

### Overcomplicating

❌ Complex, multi-paragraph instructions
✅ Clear, concise, structured requests

### Missing Context

❌ "Review this code"
✅ "Review this Python function for a web API that processes user authentication, focusing on security and performance"

### Inconsistent Format

❌ Mixed formatting and unclear structure
✅ Consistent headers, bullet points, and examples

## Testing and Validation

### Test Cases

Create a suite of test inputs:

- **Edge cases**: Boundary conditions
- **Typical cases**: Common scenarios
- **Stress tests**: Maximum complexity
- **Error cases**: Invalid inputs

### Evaluation Criteria

Define success metrics:

- **Functional**: Does it work correctly?
- **Quality**: Is the output high-quality?
- **Consistency**: Same input = same output?
- **Efficiency**: Optimal resource usage?

### Feedback Loops

Establish improvement processes:

1. Collect user feedback regularly
2. Monitor output quality trends
3. Identify recurring issues
4. Update prompts based on learnings
5. Document best practices

## Model-Specific Considerations

When moving a prompt between Opus and Astra, check which tools the client exposes.
In chat, supply excerpts if file access is unavailable. In a coding agent, name the
files and the checks to run. Ask for any checks skipped and why. Test both clients
on the same example and compare accuracy, citations and adherence to constraints.

## Documentation and Maintenance

### Prompt Libraries

Organize prompts systematically:

- **Category**: By use case or domain
- **Complexity**: Basic, intermediate, advanced
- **Model**: Optimized for specific models
- **Version**: Track improvements over time

### Best Practice Documentation

Document your learnings:

- **What works**: Successful patterns
- **What doesn't**: Failed approaches
- **Context**: When to use each technique
- **Examples**: Real-world applications

### Regular Reviews

Schedule prompt maintenance:

- **Monthly**: Review performance metrics
- **Quarterly**: Update based on new techniques
- **Annually**: Complete prompt library audit
- **As needed**: Address specific issues

## Next Steps

1. **Practice**: Try these techniques with your prompts
2. **Experiment**: Test different approaches systematically
3. **Measure**: Track performance and improvements
4. **Document**: Keep records of what works
5. **Share**: Contribute successful patterns to the community

Remember: Effective prompt engineering is an iterative process. Start simple, test thoroughly, and refine based on results.

## Using instruction files & VS Code agents

When you need repeatable, repository-scoped behavior (for example code review guidance, house conventions, or reusable workflows), prefer using instruction files or small custom VS Code agents instead of ad-hoc prompts.

- Instruction files live in `_instructions/` and should include concise frontmatter (title, `applyTo` globs) and short, imperative rules — keep them focused and example-driven.
- Use instruction files for guidance that should apply every time (e.g., a standardized code-review checklist) and prompts for exploratory or one-off generation tasks. A model still decides how to apply an instruction file. For a rule that must hold every time, use a linter, a hook or a CI check.
- VS Code custom agents (defined as `.agent.md` files, often placed in `.github/agents/`) let you compose agent behavior and handoffs; prefer small single-purpose agents that reference instruction files rather than embedding long prompt text.

Quick mapping:

- Use prompts when: quick prototyping, ad-hoc generation, or when you need highly interactive refinement.
- Use instruction files when: you want consistent guidance across PRs, or when multiple contributors rely on the same guidance.
- Use a custom VS Code agent when: you need an interactive persona (planner, reviewer, implementer) with specific tool access and optional handoffs between steps.

Further reading and repo references

- Practical agent design notes: `_thoughts/third-party/agents/Custom agents in VS Code.md`
- Copilot instruction best-practices: `_thoughts/third-party/instructions/Unlocking the full power of Copilot code review Master your instructions files - The GitHub Blog.md`

When adding instruction files, follow the guidance in `docs/how-to/add-a-prompt-or-instruction.md` and include at least one short example of expected input and expected feedback so automated workflows remain predictable.
