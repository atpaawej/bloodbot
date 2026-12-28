---
name: "supermemory"
description: "Store and recall durable cross-session memories using the Supermemory remote MCP server."
---

# Supermemory

Use Supermemory MCP tools to keep durable context across sessions — user preferences, architectural decisions, recurring workflows, and key project facts.

## Authentication

Authenticate the remote MCP server before first use:

- CLI: `bloodbot mcp login supermemory`
- TUI slash command: `/mcp`

## Usage Guidelines

- **Search first:** Before asking the user to repeat context or re-discovering past decisions, query Supermemory for relevant memories.
- **Save durable facts only:** Store stable preferences, constraints, decisions, and verified facts. Avoid saving ephemeral debug output, one-off command logs, or secrets/credentials.
- **Keep entries concise:** Write short, self-contained statements with clear project or topic context so future searches retrieve them accurately.
- **Update rather than duplicate:** Check for existing related memories before adding new ones so stored knowledge stays current and unambiguous.
