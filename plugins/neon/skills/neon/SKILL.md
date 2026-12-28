---
name: "neon"
description: "Manage Neon serverless Postgres projects, branches, SQL queries, and migrations via Neon MCP"
---
# Neon MCP

Use the `neon` MCP server tools (`mcp__neon__*`) for serverless Postgres projects, branching, SQL queries, and migrations.

## Authentication (OAuth)

This plugin connects to Neon's hosted HTTP MCP endpoint (`https://mcp.neon.tech/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login neon`
- From the TUI: run `/mcp` and complete OAuth sign-in for `neon`

## Common Workflows

1. **Discover projects & branches**: list projects and branches to verify the exact target database before running queries.
2. **Branch-first changes**: create a temporary branch when testing schema migrations, seed scripts, or destructive SQL.
3. **Inspect schema & run SQL**: examine tables, indexes, and constraints before executing read/write SQL queries.
4. **Apply & tune migrations**: prepare migrations safely, check query plans (`EXPLAIN`), and verify row counts after changes.

## Safety

- Confirm with the user before running `DROP`, `TRUNCATE`, broad `DELETE`/`UPDATE`, or deleting Neon projects/branches.
- Never run unreviewed migrations directly against the primary production branch; test on a branch first.
