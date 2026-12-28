---
name: "deepwiki"
description: "Explore public GitHub repository docs and ask architecture questions via DeepWiki MCP"
---
# DeepWiki MCP

Use the `deepwiki` MCP server tools (`mcp__deepwiki__*`) to browse generated documentation and ask architecture questions about public GitHub repositories.

## Authentication

This plugin uses DeepWiki's hosted HTTP MCP endpoint (`https://mcp.deepwiki.com/mcp`). No authentication is required.

- Verify connectivity in the TUI with `/mcp`.

## Common Workflows

1. **Repo Overview**: read the wiki structure of a public `owner/repo` to understand its modules, entrypoints, and key abstractions.
2. **Deep-Dive Reading**: fetch specific wiki pages covering subsystems, protocols, or configuration details.
3. **Architecture Q&A**: ask targeted questions about how a feature or data flow works in an upstream open-source library before integrating with it.

## Safety

- DeepWiki applies to public repositories only; never send private repository URLs, proprietary code, or secrets in questions.
- Double-check critical claims against the upstream source or installed package version when implementing fixes.
