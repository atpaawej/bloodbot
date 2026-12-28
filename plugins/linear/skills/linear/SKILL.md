---
name: "linear"
description: "Manage Linear issues, projects, cycles, and triage workflows via Linear MCP"
---
# Linear MCP

Use the `linear` MCP server tools (`mcp__linear__*`) to search, triage, create, and update Linear issues and projects.

## Authentication (OAuth)

This plugin connects to Linear's hosted HTTP MCP endpoint (`https://mcp.linear.app/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login linear`
- From the TUI: run `/mcp` and complete OAuth sign-in for `linear`

## Common Workflows

1. **Triage & lookup**: query issues by team, cycle, status, assignee, or label before taking action.
2. **Read context**: fetch full issue descriptions, comments, and parent/sub-issue links before changing status or drafting updates.
3. **Create & update**: include a clear title, reproduction steps or acceptance criteria, priority, and appropriate team/labels.
4. **Link engineering work**: reference exact issue identifiers (e.g., `ENG-123`) when summarizing plans or PRs.

## Safety

- Confirm with the user before bulk-closing issues, reassigning across teams, or modifying cycles/projects.
