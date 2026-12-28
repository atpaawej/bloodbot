---
name: "notion"
description: "Search, read, create, and update Notion pages and databases via Notion MCP"
---
# Notion MCP

Use the `notion` MCP server tools (`mcp__notion__*`) to work with pages, specs, meeting notes, and databases in Notion.

## Authentication (OAuth)

This plugin connects to Notion's hosted HTTP MCP endpoint (`https://mcp.notion.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login notion`
- From the TUI: run `/mcp` and complete OAuth sign-in for `notion`

## Common Workflows

1. **Search first**: find the relevant page or database before creating duplicates.
2. **Read structure**: inspect database schemas and existing page formatting before writing updates.
3. **Update cleanly**: preserve existing headings, properties, and links when appending or editing content.
4. **Summarize with links**: cite exact page titles and URLs when reporting findings back to the user.

## Safety

- Confirm with the user before deleting/archiving pages, overwriting large sections, or changing database schemas.
