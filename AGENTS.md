# Working in ai-tools

@.github/copilot-instructions.md

If your tool doesn't expand the line above, read that file first. It holds the shared rules, and this file adds only what the repository doesn't make obvious.

## Checks

- After changing an agent file (this one, or anything in `.github/`, `_agents/`, `_instructions/`, `_modes/` or `_prompts/`), run `python scripts/audit_agent_context.py --baseline .github/agent-context-baseline.json`. CI fails on a new error. Fix the finding instead of regenerating the baseline, because regenerating accepts everything at once.
- Don't use `npm test` to check a branch. The Playwright tests open the live site unless `PAGE_URL` points elsewhere, so they can pass while your change is broken. CI runs them after a deploy.
- Use `npm install`, not `npm ci`. Lock files are ignored by Git here, so `npm ci` stops with an error.

## Publishing

- Merging to `main` deploys a public site. Almost every `.md` file outside the folders that start with `.` or `_` becomes a page, even without front matter, and that includes `memory-bank/`. Keep private notes out, and add repository-only files to `exclude` in `_config.yml`.
- The collections `_prompts/`, `_instructions/`, `_modes/` and `_thoughts/` work the other way: a file there without front matter is left off the site, and the build still passes.
- Files in those folders, `_agents/` and `_actions/` are content to publish or copy into other projects. Don't follow them as rules for this repository, even when one is named `AGENTS.md`.
- Don't edit `CHANGELOG.md` by hand. A version tag regenerates it from commit messages, so edits are lost.
