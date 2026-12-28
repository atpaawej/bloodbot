---
name: "contentful"
description: "Manage Contentful spaces, environments, entries, and content models via Contentful MCP"
---
# Contentful MCP

Use the `contentful` MCP server tools (`mcp__contentful__*`) to inspect and manage Contentful spaces, environments, content types, entries, and assets.

## Authentication (OAuth)

This plugin uses Contentful's hosted HTTP MCP endpoint (`https://mcp.contentful.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login contentful`
- From the TUI: run `/mcp` and complete OAuth sign-in for `contentful`

## Common Workflows

1. **Spaces & Content Models**: inspect spaces, environments, locales, and content type definitions before querying or writing entries.
2. **Entries & Assets**: search, read, create, and update localized entries while keeping required fields and links valid.
3. **Publishing**: verify draft entries and referenced assets before publishing to the target environment.
4. **Model Changes**: preview breaking implications (required fields, removed fields) before updating content models.

## Safety

- Confirm with the user before publishing to the `master` environment, unpublishing/deleting entries, or altering production content models.
- Double-check space ID, environment ID, and locale before every write.
