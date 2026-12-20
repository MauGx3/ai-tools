# MCP setup by client

Choose the application that runs the model. Selecting Opus or Astra alone does
not enable file access or MCP. In a chat without connectors, paste relevant
redacted excerpts and ask the assistant to identify gaps.

The examples enable Context7 for library documentation and DeepWiki for public
repositories. Remove any unused server entry before installing. Queries go to
external services, so keep private code and credentials out of requests.

| Client | Installation | Context7 authentication |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/mcp) | Merge [claude.mcp.json](claude.mcp.json) into the project's `.mcp.json`. Review the project server prompt. | Set `CONTEXT7_API_KEY` in the launching environment. |
| [Codex](https://developers.openai.com/codex/mcp/) | Merge [codex.toml](codex.toml) into `~/.codex/config.toml`. Avoid duplicate tables. | Set `CONTEXT7_API_KEY` before starting Codex. |
| [GitHub Copilot cloud agent](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers) | Merge [copilot.servers.json](copilot.servers.json) into repository agent MCP settings. | Add the Agents secret `COPILOT_MCP_CONTEXT7_API_KEY` with the raw key. |

Obtain a key from [Context7](https://context7.com/). Restart the session and
inspect the server list with `claude mcp list`, `codex mcp list` or the Copilot
session logs. Try resolving a public library and querying its documentation.
Ask DeepWiki for the wiki structure of a public repository. Verify which tools
ran before relying on the answer.

## Migrating local tools

The previous Smithery example contained a credential. Revoke it in the issuing
account if still active. Removing the example leaves earlier Git revisions intact.

These optional local servers use stdio. Add only the ones needed in a client
that supports local processes. Review and pin package versions before running.

| Purpose | Command | Arguments |
| --- | --- | --- |
| Persistent notes | `npx` | `-y @modelcontextprotocol/server-memory` |
| Structured problem solving | `npx` | `-y @modelcontextprotocol/server-sequential-thinking` |
| Code navigation | `uvx` | `--from git+https://github.com/oraios/serena serena start-mcp-server` |
| Document conversion | `uvx` | `markitdown-mcp` |

For memory, set `MEMORY_FILE_PATH` to a private absolute path outside the
checkout. Decide what may persist across sessions before enabling it.
