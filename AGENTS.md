# Working in ai-tools

@.github/copilot-instructions.md

If your tool doesn't expand the line above, read that file first. It holds the shared rules, and this file adds only what the repository doesn't make obvious.

## Checks

- After changing an agent file (this one, `.github/copilot-instructions.md`, or anything in `.github/instructions/`, `.github/prompts/`, `_agents/`, `_instructions/`, `_modes/` or `_prompts/`), run `python scripts/audit_agent_context.py --baseline .github/agent-context-baseline.json`. CI fails on a new error. Fix the finding rather than regenerate the baseline, because regenerating accepts everything at once. If you accept one on purpose, explain it in the pull request.
- The Playwright tests open the live site by default, so they can pass while your branch is broken. Set `PAGE_URL` to a locally served build before you rely on them. CI runs them only after a deploy.
- Use `npm install`, not `npm ci`. Git ignores the lock file here, so `npm ci` fails on a fresh clone.

## Publishing

- Merging to `main` deploys a public site. Files outside the folders that start with `.` or `_` are published, scripts and `memory-bank/` included, and most `.md` files become pages even without front matter. Keep private notes out, and add repository-only files to `exclude` in `_config.yml`.
- The collections `_prompts/`, `_instructions/`, `_modes/` and `_thoughts/` work the other way: a file there without front matter gets no page and no listing, but its raw text is still public, and the build passes.
- Files in those folders, `_agents/` and `_actions/` are content to publish or copy into other projects. Don't follow them as rules for this repository, even when one is named `AGENTS.md`.
- Don't edit `CHANGELOG.md` by hand. A version tag regenerates it from commit messages, so edits are lost.
