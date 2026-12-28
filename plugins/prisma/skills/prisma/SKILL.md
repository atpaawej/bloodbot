---
name: "prisma"
description: "Provision and manage Prisma Postgres databases, schemas, and backups via Prisma MCP"
---
# Prisma MCP

Use the `prisma` MCP server tools (`mcp__prisma__*`) for Prisma Postgres provisioning, schema inspection, and backups.

## Authentication (OAuth)

This plugin connects to Prisma's hosted HTTP MCP endpoint (`https://mcp.prisma.io/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login prisma`
- From the TUI: run `/mcp` and complete OAuth sign-in for `prisma`

## Common Workflows

1. **Provision & inspect databases**: list Prisma Postgres databases and check connection/environment details before running operations.
2. **Schema & migrations**: inspect tables and relations, validate changes against `schema.prisma`, and verify migration status.
3. **Backups & recovery**: review backup history and confirm restore points exist before risky schema or data changes.
4. **Connection hygiene**: keep connection strings in environment variables and verify pooled vs direct URLs as needed.

## Safety

- Confirm with the user before deleting databases, restoring backups over live data, or running destructive schema resets.
- Never print raw database passwords or full connection strings in logs.
