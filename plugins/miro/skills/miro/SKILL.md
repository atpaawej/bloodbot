---
name: "miro"
description: "Work with Miro boards, diagrams, sticky notes, and collaborative planning via Miro MCP"
---
# Miro MCP

Use the `miro` MCP server tools (`mcp__miro__*`) to read, organize, and update Miro boards, diagrams, sticky notes, and frames.

## Authentication (OAuth)

This plugin uses Miro's hosted HTTP MCP endpoint (`https://mcp.miro.com/`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login miro`
- From the TUI: run `/mcp` and complete OAuth sign-in for `miro`

## Common Workflows

1. **Board Reading**: list boards and inspect frames, sticky notes, and shapes to extract requirements, specs, or architecture notes.
2. **Diagramming**: generate or update flowcharts, mind maps, and system diagrams from structured text or repo analysis.
3. **Workshop Synthesis**: cluster sticky notes by theme, summarize action items, and map owners or next steps.
4. **Updating Boards**: place new items in a clear frame without overlapping existing team content.

## Safety

- Confirm with the user before deleting frames, clearing boards, or bulk-moving shared items.
- Do not post sensitive credentials or private customer data onto shared boards.
