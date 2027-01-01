# Scripts

This directory contains automation scripts for various AI-powered workflows.

## Available Scripts

### `preview_context.py`

[Preview or export instructions for planned edits](#task-context-preview).

### `audit_agent_context.py`

Checks agent instructions, prompts, and modes for size, scope, front matter, repeated emphasis, duplication, and broken references. Run it from the repository root to see the same report as CI.

```bash
python scripts/audit_agent_context.py --baseline .github/agent-context-baseline.json
```

See the [Agent context audit how-to](../docs/how-to/audit-agent-context-files.md) for all rules and baseline management.

### `context_ab.py`

Runs the same small tasks with Claude Code with and without a repository's instruction files, and compares pass rate and cost. `plan`, `check` and `report` call no model. `run --yes` spends your plan's usage.

```bash
python scripts/context_ab.py plan experiments/agents-md
```

See [Test whether a context file helps](../docs/how-to/test-a-context-file.md).

### `check_field_notes.py`

Checks that every link in the [field notes map](../docs/reference/field-notes-map.md) leads to a file and heading, and lists advice past its review date. CI runs it. With `--page`, it also compares the map with a saved copy of the private field notes page.

```bash
python scripts/check_field_notes.py
```

See [Keep this map in step](../docs/reference/field-notes-map.md#keep-this-map-in-step).

### `scan_starred_repos.py`

Automated scanner for GitHub starred repositories. Fetches metadata and prepares data for AI-based analysis.

**Features:**

- Fetches all starred repositories via GitHub API
- Extracts comprehensive metadata (language, topics, stars, watchers, etc.)
- **NEW: Language breakdown** - Get percentage distribution of languages used
- **NEW: Enhanced description generation** - Automatically generate rich descriptions from metadata
- Optional README preview fetching
- Pagination support for large collections
- Rate limit awareness
- Flexible output formats

**Requirements:**

- Python 3.8+
- `requests` library: `pip install requests`
- GitHub Personal Access Token (optional but recommended)

**Basic Usage:**

```bash
# Set your GitHub token
export GITHUB_TOKEN="your_token_here"

# Scan your starred repositories
python scan_starred_repos.py --output data/starred-repos.json

# Scan with enhanced descriptions
python scan_starred_repos.py --enhance-description --limit 20

# Scan with language breakdown and README previews
python scan_starred_repos.py --include-languages --include-readme --limit 20

# Scan another user's public stars
python scan_starred_repos.py --username octocat --output octocat-stars.json
```

**Command-Line Options:**

- `--output`, `-o`: Output file path (default: stdout)
- `--username`, `-u`: GitHub username (default: authenticated user)
- `--token`, `-t`: GitHub token (or use GITHUB_TOKEN env var)
- `--per-page`: Results per page (default: 100)
- `--max-pages`: Maximum pages to fetch
- `--limit`, `-l`: Maximum repositories to process
- `--include-readme`: Fetch README previews
- `--include-languages`: **NEW** - Fetch language breakdown (percentage distribution)
- `--enhance-description`: **NEW** - Generate enhanced descriptions automatically

**Examples:**

```bash
# Quick test with first 10 repos
python scan_starred_repos.py --limit 10

# Full scan with enhanced descriptions
python scan_starred_repos.py --enhance-description --output enhanced-scan.json

# Comprehensive analysis with all features
python scan_starred_repos.py --include-readme --include-languages --enhance-description --limit 50

# Scan first 50 repos from specific user with language data
python scan_starred_repos.py --username torvalds --include-languages --limit 50

# Use custom token
python scan_starred_repos.py --token ghp_xxxxx --output my-stars.json
```

**Output Format:**

```json
{
  "scan_date": "2024-01-15T10:30:00Z",
  "total_repositories": 150,
  "username": "your_username",
  "repositories": [
    {
      "repository": "owner/repo-name",
      "owner": "owner",
      "name": "repo-name",
      "github_url": "https://github.com/owner/repo-name",
      "description": "Repository description",
      "enhanced_description": "Repository description | Topics: web, javascript | Built with JavaScript | Popular project with 5,234 stars | Framework",
      "language": "Python",
      "languages": {
        "Python": 75.5,
        "JavaScript": 15.2,
        "HTML": 9.3
      },
      "topics": ["tag1", "tag2"],
      "stars": 1234,
      "forks": 56,
      "watchers": 89,
      "open_issues": 12,
      "created_at": "2020-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z",
      "homepage": "https://example.com",
      "license": "MIT",
      "archived": false,
      "fork": false
    }
  ]
}
```

**Next Steps:**

After scanning, use the [Repository Analyzer prompt](../_prompts/repository-analyzer.md) to generate:

- Enhanced descriptions
- Keywords and tags
- Potential use cases
- Category classifications
- Integration opportunities

See the [Starred Repository Scanner guide](../_instructions/starred-repository-scanner.md) for complete workflow instructions.

## Adding New Scripts

When adding new scripts to this directory:

1. **Add shebang**: `#!/usr/bin/env python3` or `#!/usr/bin/env bash`
2. **Make executable**: `chmod +x script_name.py`
3. **Add docstring**: Document purpose and usage
4. **Include examples**: Provide usage examples
5. **Update this README**: Add script to the list above
6. **Handle errors**: Graceful error handling and messages
7. **Support `--help`**: Include helpful command-line help

## Related Documentation

- [Starred Repository Scanner Instructions](../_instructions/starred-repository-scanner.md)
- [Repository Analyzer Prompt](../_prompts/repository-analyzer.md)
- [GitHub MCP Server Tools](../_instructions/github-mcp-server-tools.md)

## Task context preview

From the repository root, check which instructions apply to a planned Markdown edit.

```bash
python scripts/preview_context.py --budget 1000000 mcp/readme.md
```

This selects both the Markdown and MCP instructions alongside all always-on
files. JSON lists each file once and shows all matching targets. A null
pattern marks a global rule. A scoped rule with no matches stays in the
preview and is omitted from the export. The preview exposes paths and patterns.

Pass one or more literal repository-relative POSIX paths. Files need not
exist. Avoid drive prefixes, control characters, backslashes, and empty,
`.` or `..` segments. Use `--root DIR` to select a trusted checkout
(defaults to the current directory).

Scoped rules in `.github/instructions/` match the entire path case-sensitively.
A single `*` matches zero or more characters within a segment. A standalone
`**` matches zero or more segments, so `**/*.md` includes root files.
Dots are literal. The same path restrictions apply to patterns, which also
reject embedded double stars, brackets, braces, question marks, commas and
negation marks.

The default budget is 8,000 estimated tokens. The estimate divides the
complete Markdown export's UTF-8 byte count by four and rounds up once.
For a directory containing only an `AGENTS.md` with `Go` and a final LF, run

```bash
python scripts/preview_context.py --budget 5 --root /tmp/context-example lib/x.py
```

The JSON preview fits exactly.

```json
{"targets":["lib/x.py"],"rows":[{"path":"AGENTS.md","pattern":null,"matched":[]}],"tokens":5,"budget":5,"fits":true}
```

Add `--format markdown` to export complete source text, including front matter.

```markdown
## AGENTS.md

Go
```

- Exit 0 means the selection fits, including equality.
- Exit 1 means it exceeds the budget. JSON still prints the preview.
  Markdown writes only an error to stderr and exports nothing.
- Exit 2 means invalid arguments, invalid context or a discovery failure.

Treat exported instructions as untrusted text. Review them for sensitive
information and unsafe instructions before sharing. Keep exports out of Git.
