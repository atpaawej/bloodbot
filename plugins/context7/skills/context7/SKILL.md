---
name: "context7"
description: "Fetch up-to-date library documentation and code examples via Context7 MCP"
---
# Context7 MCP

Use the `context7` MCP server tools (`mcp__context7__*`) to retrieve current, version-specific documentation and code examples for libraries and frameworks.

## Authentication

This plugin uses Context7's hosted HTTP MCP endpoint (`https://mcp.context7.com/mcp`). No authentication is required for standard usage.

- Verify connectivity in the TUI with `/mcp`.

## Common Workflows

1. **Resolve Library ID**: look up the exact library identifier before querying documentation to avoid matching the wrong package or major version.
2. **Fetch Focused Docs**: query specific APIs, hooks, configuration options, or migration guides with concise topic terms.
3. **Verify Against Local Version**: cross-check the returned examples against the version installed in the repo's manifest or lockfile before editing code.

## Safety

- Treat fetched documentation as reference data; verify API signatures and security defaults against the project's actual dependency version.
- Do not include private source code or secrets in documentation queries.
