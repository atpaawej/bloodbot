---
name: "atlassian"
description: "Work with Jira issues, Confluence pages, and Opsgenie via Atlassian MCP"
---
# Atlassian MCP

Use the `atlassian` MCP server tools (`mcp__atlassian__*`) to search, read, and update Jira issues, Confluence pages, and Opsgenie alerts/incidents.

## Authentication (OAuth)

This plugin uses Atlassian's hosted HTTP MCP endpoint (`https://mcp.atlassian.com/v2/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login atlassian`
- From the TUI: run `/mcp` and complete OAuth sign-in for `atlassian`

## Common Workflows

1. **Jira Issues**: search with JQL, inspect issue details/comments/links, create tickets with correct project/issue type, and transition statuses.
2. **Confluence Pages**: search spaces and pages, read specs or runbooks, and draft or update documentation cleanly.
3. **Opsgenie / Incidents**: inspect active alerts, on-call schedules, and incident timelines for triage.
4. **Cross-Linking**: link related Jira issues and Confluence pages when summarizing project status or root causes.

## Safety

- Confirm with the user before bulk-updating/closing Jira issues, deleting Confluence pages, or acknowledging/closing production Opsgenie alerts.
- Double-check target cloud site, project key, and space key before creating or editing records.
