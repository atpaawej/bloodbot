---
name: "webflow"
description: "Manage Webflow sites, CMS collections, pages, and SEO metadata via Webflow MCP"
---
# Webflow MCP

Use the `webflow` MCP server tools (`mcp__webflow__*`) to inspect and manage Webflow sites, CMS collections, items, pages, and SEO settings.

## Authentication (OAuth)

This plugin uses Webflow's hosted HTTP MCP endpoint (`https://mcp.webflow.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login webflow`
- From the TUI: run `/mcp` and complete OAuth sign-in for `webflow`

## Common Workflows

1. **Sites & Pages**: list sites, inspect page structure, and check metadata/SEO fields (titles, descriptions, Open Graph tags).
2. **CMS Collections**: inspect collection schemas before creating, updating, or querying items so field slugs and types match.
3. **Draft Updates**: stage content updates as drafts and verify slugs, references, and image URLs before publishing.
4. **Site Publishing**: inspect pending changes before triggering a publish to staging or production domains.

## Safety

- Confirm with the user before publishing to production domains, deleting CMS items/collections, or overwriting live page SEO metadata.
- Double-check target site ID and collection ID before any write operation.
