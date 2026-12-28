---
name: "slack"
description: "Search and interact with Slack channels, messages, and threads via Slack MCP"
---
# Slack MCP

Use the `slack` MCP server tools (`mcp__slack__*`) to search Slack messages, read channels and threads, and post updates.

## Authentication (OAuth)

This plugin uses Slack's hosted HTTP MCP endpoint (`https://mcp.slack.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login slack`
- From the TUI: run `/mcp` and complete OAuth sign-in for `slack`

## Common Workflows

1. **Search & Context**: search messages and threads by keyword, channel, or date to gather decisions, incident context, or status updates.
2. **Reading Threads**: fetch full thread replies before summarizing or drafting a response.
3. **Channel Summaries**: summarize recent channel activity with concrete links, authors, and open action items.
4. **Posting Messages**: draft clear, concise messages and confirm destination channel or thread before sending.

## Safety

- Confirm with the user before posting to public/high-visibility channels, sending DMs, using `@channel`/`@here`, or editing/deleting messages.
- Never post secrets, tokens, or sensitive customer PII into Slack channels.
