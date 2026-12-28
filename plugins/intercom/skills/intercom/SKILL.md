---
name: "intercom"
description: "Search and manage Intercom conversations, contacts, and help articles via Intercom MCP"
---
# Intercom MCP

Use the `intercom` MCP server tools (`mcp__intercom__*`) to search and inspect Intercom conversations, contacts, companies, and Help Center articles.

## Authentication (OAuth)

This plugin uses Intercom's hosted HTTP MCP endpoint (`https://mcp.intercom.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login intercom`
- From the TUI: run `/mcp` and complete OAuth sign-in for `intercom`

## Common Workflows

1. **Conversation Triage**: search conversations by status, tag, date, or customer and read the full thread before summarizing.
2. **Customer Context**: inspect contact and company profiles alongside recent conversations to diagnose recurring issues.
3. **Help Center**: search existing help articles before drafting replies or proposing documentation updates.
4. **Support Insights**: aggregate common bugs, feature requests, or churn signals with direct conversation references.

## Safety

- Confirm with the user before sending customer-facing replies, closing/snoozing conversations in bulk, or publishing/deleting Help Center articles.
- Avoid exposing private customer contact details or sensitive messages outside the authorized task.
