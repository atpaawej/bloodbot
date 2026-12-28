---
name: "asana"
description: "Manage Asana tasks, projects, sections, and status updates via Asana MCP"
---
# Asana MCP

Use the `asana` MCP server tools (`mcp__asana__*`) to inspect and manage Asana tasks, subtasks, projects, sections, and status updates.

## Authentication (OAuth)

This plugin uses Asana's hosted HTTP MCP endpoint (`https://mcp.asana.com/v2/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login asana`
- From the TUI: run `/mcp` and complete OAuth sign-in for `asana`

## Common Workflows

1. **Task Lookup**: search or filter tasks by project, section, assignee, or due date and read descriptions/comments before acting.
2. **Project Tracking**: summarize project progress, overdue items, blockers, and upcoming milestones by section.
3. **Creating & Updating**: verify target workspace, project, section, assignee, and due date before creating or moving tasks.
4. **Status Updates**: draft concise status reports grounded in completed and blocked tasks.

## Safety

- Confirm with the user before deleting tasks/projects, bulk-closing items, or posting project-wide status updates.
- Double-check workspace and project IDs before any write operation.
