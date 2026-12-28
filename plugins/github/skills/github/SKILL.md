---
name: "github"
description: "Work with GitHub issues, pull requests, repository search, and code review via GitHub MCP"
---
# GitHub MCP

Use the `github` MCP server tools (`mcp__github__*`) to inspect and manage repositories, issues, and pull requests.

## Authentication (OAuth)

This plugin uses GitHub's hosted HTTP MCP endpoint (`https://api.githubcopilot.com/mcp/`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login github`
- From the TUI: run `/mcp` and complete OAuth sign-in for `github`

## Common Workflows

1. **Issues**: search or list issues by repo/label/state, read full threads before drafting replies, and link related PRs.
2. **Pull Requests**: list open PRs, inspect diffs and changed files, review check status, and summarize findings with exact file/line references.
3. **Code & Repo Search**: locate definitions, recent commits, or usage patterns across repositories before editing local files.
4. **Creating/Updating**: verify target repo, branch, and title before creating issues, PRs, or comments.

## Safety

- Confirm with the user before merging PRs, closing issues in bulk, pushing tags, or modifying repository settings.
- Never paste secrets or tokens into issue or PR comments.
