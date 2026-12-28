---
name: "algolia"
description: "Inspect and manage Algolia search indices, queries, rules, and analytics via Algolia MCP"
---
# Algolia MCP

Use the `algolia` MCP server tools (`mcp__algolia__*`) to inspect Algolia applications, indices, settings, search queries, rules, synonyms, and search analytics.

## Authentication (OAuth)

This plugin uses Algolia's hosted HTTP MCP endpoint (`https://mcp.algolia.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login algolia`
- From the TUI: run `/mcp` and complete OAuth sign-in for `algolia`

## Common Workflows

1. **Indices & Settings**: list indices and inspect searchable attributes, faceting, custom ranking, and replica configuration.
2. **Query Debugging**: run test queries to verify ranking, typo tolerance, filters, and matching rules.
3. **Rules & Synonyms**: review active query rules and synonyms before proposing or applying relevance changes.
4. **Search Analytics**: check top searches, no-result queries, and click/conversion metrics over explicit date windows.

## Safety

- Confirm with the user before clearing/deleting indices, modifying production index settings, or pushing live rule/synonym changes.
- Verify the target application ID and index name (staging vs. production) before any write.
