# Working in ai-tools

- Preserve Jekyll front matter and collection paths. Give new prompts a title, type, audience and usage example. Scope instruction files with specific `applyTo` globs.
- Consult relevant `memory-bank/` notes when project history matters. Update them for durable decisions or requested tracking. Treat third-party material in `_thoughts/` as archival.
- Keep credentials in environment variables or a secret store. See [client setup](../mcp/mcp_servers.md) when configuring MCP.
- Run `python -m pytest` for Python changes. For site changes, build with `bundle exec jekyll build` and use the Playwright configuration in `tests/` for browser checks.
- Keep Fish compatibility when documenting shell commands. Use Conventional Commits with a summary of at most 72 characters.
- Report what changed, checks run and unresolved assumptions. Ask for clarification when a missing decision affects the outcome.
